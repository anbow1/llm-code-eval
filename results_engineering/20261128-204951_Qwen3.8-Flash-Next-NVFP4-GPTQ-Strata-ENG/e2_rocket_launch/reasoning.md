We need to produce one complete TypeScript file for browser, import three as 'three', addons as 'three/addons/...'. Must compile strict zero errors. Need expose __scene, __camera, __renderer, __ready after first frame, __rocket object. No external assets. Need build complex scene. Need think carefully about TypeScript strict, types for addons? Need import Sky from three/addons/objects/Sky.js? UnrealBloomPass from three/addons/postprocessing/UnrealBloomPass.js, EffectComposer, RenderPass, OutputPass maybe. Three version likely modern. Need use three/addons/... strings. Need avoid type errors due no types? Addons have types? In typical @types/three, addons have types. But strict may complain about missing module declarations if not installed? User says compile with tsc --strict. We can't control tsconfig. We need ensure TS-friendly. Could avoid using addons that might have missing types? But requirement: atmospheric scattering (e.g. Sky addon or own shader), bloom (e.g. UnrealBloomPass). We can implement own sky shader and bloom? Could avoid addons entirely to reduce type issues. But UnrealBloomPass is common with types? Could write custom postprocessing? Hard but possible. Need physically based materials, tone mapping, shadows. Could implement own sky as ShaderMaterial, and a simple bloom via render target and additive quads? UnrealBloomPass easier. But if imports fail type check? The environment likely has three types and addons. Many prompts expect import Sky, EffectComposer etc from three/addons/.... Let's consider strict zero errors. Need declare any? We can type window assignments. Need maybe use @ts-ignore? But final code should compile? @ts-ignore can suppress errors, but if noImplicitAny? We can avoid by using any types where uncertain. We can also not import Sky but use own shader. For bloom we can import from 'three/addons/postprocessing/EffectComposer.js', RenderPass, UnrealBloomPass, OutputPass. Types likely available if @types/three? In Three types, addons modules have type declarations. But if not, tsc strict might error "Cannot find module". Could suppress with @ts-ignore before each import? In TypeScript, @ts-ignore before import works? It suppresses errors on that line. But code might still use unknown types. If module not found, any imported? Actually @ts-ignore suppresses error; identifiers become any? It may still error? Usually yes suppresses. But need robust? Could do:
// @ts-ignore
import * as EffectComposerModule from 'three/addons/postprocessing/EffectComposer.js';
const EffectComposer = (EffectComposerModule as any).EffectComposer;
But runtime may fail if path wrong? For modern three, addons path works. However using dynamic import? Need single file, can use @ts-ignore. Could avoid composer and just do fake bloom? But requirement says bloom for flame e.g. UnrealBloomPass. Better include actual UnrealBloomPass, with fallback? Could import dynamic and try? But no network? three/addons are local if bundled? In browser from import maps? The prompt expects standard. Need compile. Could use:
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
... Might compile in typical setup. But strict may error on addons if type definitions not installed. We can wrap with @ts-ignore and cast any to satisfy. But using any for composer etc. Need create renderer, composer. We can type as any to avoid strict errors.

Need implement rocket physics. Let's design.

Coordinate system: world units meters. Let pad at x=0,z=0? y up. Rocket initially vertical along +y, base maybe at y=0? Rocket 70m tall. Center? We can model group at base? For physics, alt maybe rocket center or base? State alt probably altitude (m), likely base above pad? For trail use world point of rocket (center?). Need trail points one per step. Use center or tip? Could use base center maybe. Camera chase around rocket center. For alt: maybe rocket center altitude? If rocket on pad, center at 35m but state alt should be 0 on pad? Requirement: reset: rocket on pad, state alt likely 0. We'll set alt = rocket center y - 35? But camera positions? We can have physics alt = base altitude above pad, but use y = alt + rocketCenterOffset? Simpler: state.alt is altitude of base? At pad =0. For rendering rocket group position y = alt + 35? Wait if base at alt, center = alt + 35. Trail can use center position or base? Maybe center. But if trail behind rocket, center. Camera around center.

Physics: pitch angle from vertical. If pitch 0, thrust along +y. If pitch rad, tilt toward +x? Gravity turn horizontal component sin? Equations: thrust magnitude T = min(1.3*m0*g0, 3*m*g0) and zero after burn. Actually T = 1.3*m0*g0 limited to 3*m*g0 and zero after burn. During early mass m0, 3m*g0 = 3.9 m0 g0 so no limit. Later mass low maybe limit? At dry 220k, 3*m*g0=660k g0, T=715k? 1.3*550k=715k g0 > 660k, so at very late burn T limited by 3*m*g0? But burn ends at 200s dry. Could implement T = min(715k*g0, 3*m*g0) then after burn zero. But if mass dry at end 220k, 3m*g0 = 6.6e5*9.81=6.47e6, T=7.01e6? Wait 1.3*m0*g0 =1.3*550k*9.81=7.016e6. 3*m*g0 =6.474e6, so yes throttle at dry to 6.47e6. Need formula maybe exactly. At end burn mass maybe dry, T limited.

Pitch: 0 until 10s, then grows to about 0.5 rad at 150s, never decreases. Could use smoothstep: if t <=10 0, else target = 0.5 * (t-10)/140 clamped 0..1? But after 150 remains 0.5. Need maybe monotonic. We can store pitchState in module, pitch = Math.max(prev, target). After 150 target 0.5. Good.

Equations: vertical acceleration = (T * cos(pitch))/m - g(h). horizontal = (T * sin(pitch))/m. Integrate v += a*dt, pos += v*dt? Use fixed substep <=0.02. For step(dt), if paused? render checks paused but step should still maybe not update? Could in step if paused return. But render won't call. Need trail push one per step call. It says trail array one per step() call, not substep. So step pushes once after advancing? We can push current position after full step. Need reset keep same array object: trail.length=0.

State: { t, alt, vel, acc, pitch, speed }. What is vel? likely vertical velocity? State has vel and speed maybe speed= magnitude? Need include acc net vertical acceleration. speed maybe total speed? We'll return vel = vy, acc = ay, speed = Math.hypot(vx,vy). Or perhaps vel is total? They list vel (m/s), acc net vertical, pitch, speed. I'd set vel = vertical velocity? Better: vel = vertical component? But overlay velocity maybe speed? Hmm. state().vel maybe vertical? But speed maybe magnitude. Could return vel = Math.hypot(vx,vy) and speed = same? But then why both? Could return vel = vy, speed = total. Need overlay use speed. Good.

Alt minimum 0 (cannot go below pad). If after step alt <0, set alt=0, vy=max(vy,0), vx=0? At liftoff no negative.

Playback speed: speed scale. 1 for t<10 then 10 unless viewer chose. Keys 1/2/3 and three buttons set x1,x10,x30. Need buttons overlay. reset clears viewer's choice. state().speed returns current value. Need speed property? We'll keep speedMode: 'auto' or 'fixed'. currentSpeed(): if fixed use fixed; else if t<10 return 1 else 10. reset: fixed=null.

Buttons: create small overlay with data T+, altitude km, velocity. Three buttons for speeds. Pause? Requirement paused boolean; not necessarily UI but could add. Need keys 1 2 3. Maybe also P? Not required but can.

Scene:
- renderer with shadows, toneMapping ACESFilmic, physicallyCorrectLights? renderer.useLegacyLights? In modern three, physicallyCorrectLights removed? renderer.useLegacyLights = false maybe deprecated. Could skip. Set outputColorSpace = SRGBColorSpace. toneMappingExposure.
- Sky: custom shader? Need altitude drive. Could use Sky addon with sun position and turbidity/rayleigh. But altitude from 0-100 km to black + stars. If using Sky addon, need adjust? Better custom atmosphere shader with sky dome radius maybe 200000m? But camera moving to 100km, world size? Need aerial perspective, blue horizon. Need black sky above 70km stars. Could create sky sphere with shader based on camera direction and rocket altitude. Also stars points. We need handle scale: world meters, camera far large. Earth radius 6371 km, but ground flat. Need curve of Earth near rocket? Could have Earth sphere? For realistic from near rocket, ground flat around pad but from altitude see curvature? Hard. Could create large Earth sphere with radius 6371000, center at (0,-R). Use sphere as ground? But camera near pad inside surface; if ground is huge sphere, fog and textures? For pad need flat local plane. Could include Earth curvature sphere at radius -? Maybe after altitude > 5000, show curved earth plane? But requirement says flat land for setting, but view of curve of Earth all the way up. Could have a flat ground plane for low altitude and a large curved Earth sphere for high altitude, fade with altitude. Need manage scale and camera far (e.g. 20,000,000). Use logarithmicDepthBuffer true.

But simpler: flat ground plane large 200000m, sky dome radius maybe 80000? At 100km, ground small, sky black. Need stars. The sky shader can use altitude. Could also create Earth sphere hidden initially, visible at altitude? If flat plane is opaque at y=0, Earth sphere radius 6371km with top at y=0 (center y=-6371000) could represent ground from space. But if camera on pad, sphere surface tangent at pad, same as plane? Could use Earth sphere as ground instead of plane, with procedural texture? But pad details local require flat plane. We can have both: flat ground plane for pad area, Earth sphere for distant/curved horizon. The flat plane could have holes? At low altitude, Earth sphere is huge, top tangent; if flat plane at y=0 with radius 5000m, edge may reveal sphere below/above? Since sphere tangent at y=0 and curves downward away; a flat plane extends beyond sphere surface? Actually sphere top tangent; sphere y = -sqrt(R^2 - x^2)+R? For x=5000, drop ~x^2/(2R)=25e6/12.7e6=2m. Flat plane at y=0 is 2m above sphere, floating. Could fade sphere or flat plane. Better for low altitude, use huge flat plane and fog/haze. For high altitude, fade flat plane and use curved Earth sphere. The flat plane can be large and at y=0, camera looking down sees flat horizon; at high altitude, we fade plane opacity. Earth sphere material can be shader with ocean/coast? Need Atlantic behind pad and land? Could implement procedural Earth sphere with land/ocean. But complex.

Could make flat ground only and sky shader with gradient + fake horizon; curve of Earth maybe via sky dome gradient? But requirement says view of curve of Earth. We can create a large Earth ring/sphere. Let's design a "planet" sphere with radius 6371000, top at y=0, camera inside? At low altitude camera near pad, sphere is tangent, but if flat plane covers local area, sphere can be behind/under? Need avoid z-fighting. Place flat ground plane y=0 radius 10000? Earth sphere top tangent at y=0; if plane y=0 and sphere center y=-R, sphere at local x,z <10000 is slightly below 0 (drop), so not z-fight. For x=10000 drop ~7.8m. So plane floats, but sphere is below, not visible except below horizon. However at low alt, looking horizon, sphere curves downward, plane edge maybe not cover; fog can hide edge. We can set plane radius maybe 100000, y=0; sphere below, not visible from above? From low altitude camera y~1-70m, looking horizontal, the flat plane extends to far, sphere top maybe below horizon line? If plane material is land/ocean, no need sphere at low. For high altitude, fade plane, reveal sphere. But sphere material top may be dark? Need procedural Earth: blue ocean with land green/tan near pad, clouds maybe. We can use shader on sphere based on world direction and pad location to paint coast. But from space, need curvature. Could implement a shader with ocean/land noise. No textures.

Aerial perspective: distant things paler bluer. Could use THREE.FogExp2 or custom. If sky custom shader with haze near horizon. For distant ground, fog color maybe sky horizon color; adjust with altitude. But if using composer, fog works. We can set scene.fog = new THREE.FogExp2 color, density depending altitude? Need update each frame. At low altitude density ~0.00003 maybe visibility ~tens km. At high reduce density? Or fade fog to black. But Earth sphere at 6371km radius, fog exponential would obscure. Use custom shader for Earth/sky with aerial perspective maybe not fog. Simpler: use fog for ground and buildings with distance ~100km. But for Earth sphere huge, fog density 0.00001 gives e^-5000? too much. Maybe no fog on Earth sphere (material fog:false). Custom horizon color. Use fog for local ground and structures.

Sky: Use shader on a large sphere (radius maybe 50000) rendered as background? If camera moves to 100km, sphere must move with camera. Use skyMesh with material depthWrite:false, renderOrder. Shader uniforms: altitude, sunDirection, time. Fragment based on normalized view dir y: sky color gradient from horizon pale hazy blue to zenith blue at altitude 0; at high altitude horizon still blue haze? Above 70km darken zenith; black above 100. Could also show ground gradient? But ground handled.

Stars: THREE.Points with random directions on sphere radius maybe 120000. Material with sizeAttenuation false. Need visible only above 70km. Could update material.opacity or shader uniform. Points in space maybe move with camera; use skyStars mesh child of skyRoot that follows camera. Use depthTest false. At high alt, draw before sky? Need stars visible. Could render stars after sky? Set renderOrder: sky sphere renderOrder -2, stars -1. Material transparent.

Sun: DirectionalLight. Shadows: sun direction with shadows for pad and rocket. Shadow camera large maybe 1000m near pad. As camera moves with rocket, shadow should follow rocket or pad. Could set shadow.camera.left etc. At liftoff, shadow from rocket onto pad. Later no need? Could keep light target follow rocket? But shadow map around rocket center; if rocket far, pad shadow not needed. But requirement shadows from sun. Use directional light position offset from rocket target; shadow camera follows camera/rocket? To keep pad shadows, target initially pad. When rocket ascends high, shadow not important. Could adjust target to camera focus. But shadow camera size 3000m, far maybe 10000. Sun direction. Need sun mesh? Could glow. Bloom picks flame and maybe sun? Bloom threshold.

Renderer bloom with UnrealBloomPass. Need composer. If using postprocessing, renderer.setAnimationLoop, composer.render. Resize composer too. Ensure __ready after first frame. Need maybe set composer = new EffectComposer(renderer); RenderPass; UnrealBloomPass; OutputPass. For three latest, need OutputPass after bloom to output color space. Or renderer.outputColorSpace maybe. Add imports. Could implement fallback if EffectComposer fails? Not necessary but we can use try/catch with dynamic imports? For compile easier static with any. But if import at top throws at runtime? Static import cannot try/catch. Could use @ts-ignore. But if addon path unavailable in test, runtime error. The evaluator may run code in browser with import map to three CDN; addons available. Fine.

Need procedural textures: canvas for concrete, ground vegetation, rocket markings. Need avoid external assets. For concrete: create canvas noise, draw pad/trench? Use for pad material map and roughness maybe. Ground vegetation: noise green scrub. Road markings maybe not necessary. Buildings simple boxes with concrete texture. Ocean: shader or plain blue material with fog. Flat land plane: use canvas texture repeat for scrub/soil roads? Need coastline Atlantic behind pad. Can create ground plane with custom shader maybe based on world coords: ocean for x>some? Define pad at (0,0), Atlantic horizon behind (say +x?). We can set ground material using canvas or shader to paint ocean for x > landEdge? But flat plane with ocean at y=0? Could have separate ocean plane at y=-0.5? Need coastline near? Cape Canaveral: pad near coast, ocean east. Could place pad at x=0, ocean for x > 5000? land x<5000. For realism, ocean horizon behind pad. Camera low near pad looking up; ocean behind. Need ocean material. Could use large plane for ocean at y=-0.2, shader animated waves. And land plane for x<8000? But a single plane easier with shader blending land/ocean based on x. However shadows? Ocean shouldn't receive shadows maybe. Could have oceanMesh at y=-0.1, landMesh for x<something. For simplicity:
- Land plane: large 200000x200000 with vegetation canvas, y=0, receiveShadow, fog true. But need ocean behind, so ocean plane from x=6000 to huge, y=-0.1, separate shader. Land plane could be rectangular from x=-100000 to 6000, z=-100000 to 100000. Use PlaneGeometry rotated, positioned accordingly. Edges fog hidden.
- Roads: thin boxes/planes with asphalt color around pad.
- Buildings: low boxes near pad.
- Pad: concrete box/plane 100x100, flame trench. Could model trench as cut? Use boxes: pad slab with hole? Flame trench: a dark sloped trench under rocket; can model as a box cavity with orange material? Use geometry: pad surface plane with square hole? Simpler: concrete slab composed of four rectangles around central flame trench. Trench: dark box recess with sloped walls, flame plume deflects. Could include grate.

Rocket model:
- group with cylinder radius 1.85, height 70. Body white MeshStandardMaterial with markings texture? Need flag and lettering drawn on canvas texture. Could apply canvas texture to rocket cylinder (map). Need flag, "FALCON 9", "SPACEX". Body segments: main cylinder, interstage darker band, engine skirt, nose fairing. Use separate meshes to avoid texture seam? Could use single cylinder with canvas texture for markings, and darker interstage ring. Engine section: 9 engine nozzles around base. Nozzle cones. Nose fairing: cone/cylinder ogive. Use white material for most, darker interstage. Need physically based: metalness low, roughness.

Plume/flame:
- At engine base, group of cone/cylinder shapes for exhaust plume. White-yellow core fading orange. Use additive materials. As altitude increases plume length/width. Need no burn after 200s. Flickering: update scale/opacity with noise/time. PointLight flickering at engine. Mach diamonds: repeating small cones along plume? Optional.
- Steam/smoke clouds: many soft particles/sprites. Need procedural soft radial gradient canvas texture. Use Points with sprite material additive? Smoke white but not additive? Volumetric look: use transparent MeshBasicMaterial sprites? Points can be sizeAttenuation true with texture. Need billowing roll sideways out of trench, then rise. Create particle system with custom update: positions velocities ages. At liftoff, many particles spawn at trench exits, initial velocity sideways along ground, then buoyancy upward. Need as rocket ascends, ground effects diminish. Use ~3000 particles. Use THREE.Points with BufferGeometry positions, attributes color, size, opacity? PointsMaterial supports size, map, transparent, depthWrite false, sizeAttenuation true. But per-particle opacity not directly unless shader. Could use ShaderMaterial for points with custom attributes for age, size, seed. Need compile strict. Could implement ShaderMaterial. Or use sprite pool with Meshes? Many sprites maybe heavy but okay 2000. Points shader more efficient. Need update attributes. We can write shader:
uniform sampler2D uMap; attribute float size; attribute float alpha; varying float vAlpha; gl_PointSize = size * (300/-mvPosition.z); ... color white-gray; depthWrite false. Need gl_PointCoord. Use additive? Steam white; could use normal blending to not blow out. But bloom threshold maybe. Use soft particle texture with radial alpha.
- Cloud particles spawn from trench during high thrust/low altitude. Each has pos, vel, life, maxLife, baseSize. Update: vel.y += buoyancy * age? initial sideways from trench exits (+/-z or +/-x?) Flame trench directs sideways; choose two exits +x and -z? We'll spawn from central base with radial horizontal velocity and upward after. Roll along ground: keep y small initially, add upward acceleration. Need large billow. Use noise seed.

Contrail/trail:
- Use trail array. Draw as THREE.Line? Trail points in world. Need white contrail behind rocket. Since trail one per step; during high speed maybe sparse. Could use fat line? THREE.Line width 1. Better use TubeGeometry? Too heavy. Use Points along trail with size. Or build a custom mesh ribbon. Requirement drawn from trail points; simple white line plus glowing points. Use THREE.LineBasicMaterial white transparent. But one pixel maybe thin. Add Points with sprite soft along trail for visible contrail. Could also interpolate between trail points to fill gaps. But trail array one per step() call; with dt up to 1/30*speed (speed 30 -> dt simulated 1s; at speed 9000m/s? Actually after burn speed ~? Could be huge; trail points spaced far. Need maybe substeps don't record; but requirement trail one per step(). Could still visually line connects. If speed high, line length jumps but continuous. For contrail visible in sky. Add trailPoints mesh that samples line? Maybe we can maintain trailLine geometry updated from trail; and trailPoints along each segment (interpolated). But trail array from physics. We can create a Line that uses trail positions. Also add a Points mesh that for each segment adds maybe one point? Need update attributes. Simpler: LineBasicMaterial linewidth 1 (ignored), but with bloom maybe. Use a custom tube? Too complex. Could draw trail using THREE.Line2? Not imported. We'll implement a screen-space quad trail? Maybe not necessary. Use `THREE.Line` with white color and a Points with soft sprites placed at trail points and midpoints. Update on each frame. Trail length maybe thousands; one per render step for minutes maybe thousands manageable. But if dt 100ms real at speed 30 => sim 3s per frame, 3600 frames 3h? Not. Flight 200s, real at speed 10 ~20s, at 60 fps 1200 points. Fine. At speed 1 for 10s => 600. Good. Trail points not huge. But after 200s speed 10, 1200. Good.

Need trail stays in sky and drifts slowly. We can update trail point positions slightly drift due to wind depending altitude/time. But if modifying trail points, camera and line. Requirement trail array points world. We can apply drift to positions in step or render. If modify physics trail object maybe okay. Need "stays in sky and drifts slowly" can update z/x with wind * age. But trail is one per step. If update all each frame, okay. But reset keep same array. Could apply drift in render for visual only but trail array changed? Probably okay. But state/trail used maybe test expects reset empties. We can modify. But careful: trail points should correspond world. Could just leave; contrail drawn from points.

Camera:
- Low camera near pad looking up at liftoff. Once rocket clears tower (alt > tower height maybe 100?), viewer travels with it close within 100m. Smooth camera motion. Need handle scale. At liftoff: camera around (80, 5, 120) looking at rocket base/mid. Once alt > 120? follow. Use chase plane: camera position relative to rocket center with offset e.g. (-18, -10, 35) but as pitch changes maybe maintain. Need distance within 100m: offset length <80. Look at rocket center + some lead. Smooth lerp position and target. If pitch grows, rocket tilts; camera can follow around. Could keep offset in world? Need see coast below. Maybe offset rotates with pitch? If rocket tilts east (+x), camera slightly behind (west) and above? Need not weird. Use camera local offset relative to rocket's orientation? For chase plane, keep world offset mostly fixed relative to thrust vector? Let's compute.
- Rocket orientation: pitch from vertical toward +x. So thrust direction vector = (sin(pitch), cos(pitch), 0). Rocket body axis same? It points along thrust (assuming no roll). We can orient rocket group with quaternion from +y to thrustDir. Camera offset could be expressed in rocket basis: side = (cos(pitch), -sin(pitch)? Wait side perpendicular in x-y plane: (cos(pitch), -sin(pitch), 0) for +x side? Up direction thrust = s,sy. Right (world east) maybe? Actually side vector = (cos(pitch), -sin(pitch),0) points down-ish when pitch increases? Could use basis: forward = thrustDir; right = (0,0,1); up = cross(right, forward) =? forward=(sin,cos,0); right=(0,0,1); up=right x forward? (0,0,1)x(sin,cos,0)=(-cos, sin, 0). Not vertical. For chase, maybe offset = right*50 + up*10 + forward*-20. If forward tilts, camera stays near.
- Initially pitch 0, forward=(0,1,0), up=(-cos0? -1? 0) = (-1,0,0) weird. Use different. We'll just lerp world offset:
  - low: (100, 10, 150) target (0,30,0)
  - high: target rocket center + velocity lead; offset relative to rocket orientation: sideOffset = right*60 + down? maybe use fixed world vector opposite sun? Better: use camera offset = rocketCenter + quaternion*(0, -15, 60)? That gives behind? If rocket group oriented with local +y along thrust. Local +z is one side. Camera local offset (30, -20, 60) length 75. It will rotate with rocket, keeping relative view. At liftoff, local = world, camera at center + (30,-20,60) => y=35-20=15, x=30,z=60, target center; low. Good. Once rocket clears tower, lerp to this. But at high altitude pitch .5, local offset rotates; camera may look at rocket with horizon. Good.
- Need avoid going below ground: clamp camera.y > 1? But chase offset local might below if rocket high no issue. Use lerp. Smooth: camera.position.lerp(desired, 1-exp(-lambda*dtReal)). Look at smoothed target.

Camera near/far: near 0.1, far maybe 1e8? At 100km and Earth radius 6371km, far need see Earth sphere from camera maybe 20000km. Use 1e9? With log depth. Far too large depth precision issues but logarithmicDepthBuffer helps. Use far 30000000? Earth sphere radius 6.37e6, camera near 0.1, far 5e7. Could be fine with logarithmic. For stars radius 1.5e6? Better stars fixed sky sphere radius maybe 100000? But if camera high, radius 100000 bigger than ground? At 100km, stars sphere radius 200000? If radius too small relative to Earth? Use skyRoot at camera, radius 100000? At altitude 100km, Earth radius 6.37e6 sphere, stars at 100000 would be inside Earth if looking downward? But stars mesh follows camera with radius 200000 maybe still inside Earth? Actually if following camera, star sphere centered at camera radius 200k; Earth sphere is separate large geometry behind; stars drawn with depthTest false so visible. Good.

Sky sphere follows camera radius maybe 80000? depthTest false. Use material.side=BackSide. Need render before Earth? If depthTest false and renderOrder low. We want sky behind everything. Set material.depthTest=false, depthWrite=false, renderOrder=-1000. Earth sphere drawn later, may cover sky. Stars renderOrder -900. If sky drawn behind, depthWrite false. Earth sphere depthTest true. Fine. But if sky sphere radius small, when inside it no issue.

Atmospheric scattering: Need custom shader for sky. It should consider sun position to make blue near horizon? We'll implement gradient:
- altitudeNorm = clamp(alt/100000,0,1). horizonColor = mix(pale hazy light blue, dark gray/black as alt increases). zenithColor = mix(azure, black). Use dot view with sun to add sun glow.
- At low, horizon near sun bright, distant haze. For high, horizon thin blue line maybe.
- Use varying direction vector from camera. Uniform uAlt. In fragment: dir = normalize(vWorldPos - cameraPosition?) Since sky sphere follows camera, pass local position? Use vWorldPos from shader with model matrix? Simpler: skyRoot follows camera, so local position normalized gives direction. Use varying vDir = normalize(position) (object local). Then y = vDir.y. horizonY = abs? Actually y=0 horizon. gradient t = smoothstep(-0.1,0.6,y). color = mix(horizon, zenith, t). Add sun: sunDir uniform. glow = pow(max(dot(dir,sunDir),0), 50) + pow(...,10)*0.2. Darken below horizon maybe ocean/ground? But sky sphere below horizon can be hazy too.
- Fade to black with alt: `skyDark = smoothstep(50000, 100000, uAlt)` multiply? But horizon line should remain. At >100 black except stars. Add star fade separate.
- Stars: Points with directions. Material uniform uOpacity = smoothstep(70000,100000, alt) maybe. But if using star points, need twinkle? Could use PointsMaterial size 2, color white, transparent, opacity. Stars should be at high alt. But if depthTest false and render after sky, okay. Need many random points 2000. Could add slight size variation. At altitude below 70 opacity 0.
- Sun: a glowing sphere in skyRoot maybe. If bloom threshold, sun bright can bloom. But sun in sky behind? Use MeshBasicMaterial color (2,1.6,1) maybe HDR >1. Bloom threshold. Place in skyRoot along sunDir radius 0.9*skyRadius. But if depthTest false and renderOrder after sky? Need not obscured by Earth. Could draw before Earth? It may be occluded by Earth? At space, sun should appear. Could set depthTest false, renderOrder -900. But if Earth sphere drawn after, sun would be hidden if Earth in front; but depthTest false ignores depth, so draws over Earth even if behind Earth? That's bad when sun behind Earth. Could use depthTest true? If skyRoot radius 90000, sun sphere inside radius; when Earth in front, depth will occlude? Earth is large and radius huge. If sun position in skyRoot centered camera, if Earth in front (looking down), Earth surface depth near? But sun mesh depthTest true might be occluded if depth of sun > Earth? Since sky sphere radius 90000; at altitude low, Earth horizon? Complex. Maybe omit sun mesh, use shader sun glow in sky. For lighting, use directional light. Bloom sun glow from sky shader if bright enough. UnrealBloomPass reads HDR output; if sky material toneMapped? If material.toneMapped true, values clipped? We can set toneMapped false? For HDR in composer, RenderPass renders to linear buffer? With composer, tone mapping? If renderer.toneMapping is set and RenderPass? In three postprocessing, tone mapping applied in output pass? If OutputPass uses tone mapping? Need maybe set renderer.toneMapping = ACESFilmic; but composer output? OutputPass applies tone mapping? In newer three, if composer with OutputPass, renderer.toneMapping? Actually OutputPass has toneMapping? It uses renderer's output encoding and tone mapping? Need be safe: set renderer.toneMapping = ACESFilmic; add OutputPass. Bloom threshold maybe before tone mapping if HDR? In composer, RenderPass renders scene with renderer settings but tone mapping disabled? I'm not sure. Simpler: use bloom and OutputPass. If flame material color >1, bloom picks. Set bloom threshold 0.9, strength 0.8, radius 0.5.

Need physically based materials and shadows. Shadows from sun with directional light. Need shadow map size 2048. Shadow bias. At low, cast shadows for buildings, tower, rocket, pad. Pad receive. Rocket cast. Tower cast. Need as camera moves, shadow map may not cover; set light.target to follow camera focus? But for pad liftoff, target near pad. Later target rocket; pad not shadowed. Could update light position = target + sunDir*2000. shadow camera size maybe 800. For rocket high, small shadow of rocket? If target rocket, camera size maybe 200. But if target jumps? smooth target? We can keep target at pad until t<30 then follow rocket? Or follow a focus target that lerps from pad to rocket center. Use lightTarget = new Object3D, scene.add. Each frame set position lerp to focus. Light.position = target + sunDir*5000. shadow.camera left=-500 etc. Need if focus high, ground far below, shadows maybe not needed. Could reduce? OK.

Ground/ground procedural textures:
Need canvas textures no network. Functions:
- makeCanvas(w,h): ctx.
- concreteTexture: fill gray, add noise, darker grid lines maybe. Return CanvasTexture with wrapS/T repeat. Use map. For roughness maybe same? We can set roughness 0.9 metalness 0.1.
- vegetationTexture: green/brown noise, maybe scrub speckles. For land plane repeat huge. Need avoid too sharp; set magFilter linear.
- roadTexture: asphalt dark gray noise.
- flag/lettering texture for rocket: canvas 2048x1024, white background; draw US flag rectangle at mid; draw black lettering "FALCON 9" and "SPACEX". Need orientation around cylinder: cylinder UV wraps around circumference horizontally, vertically along height. Use map on cylinder; side material. But for rocket with nose and engine separate, maybe markings on main cylinder. Create cylinderGeometry open? Apply texture with white. Need avoid stretching? Cylinder UV default: around circumference u, vertical v. Good. Draw text rotated? Need lettering visible around? We can draw large text across middle and flag. Use canvas 4096 x 1024, white background, black text at center repeated? We can draw "FALCON 9" multiple times around. Add US flag: rectangle with stripes and canton. Use canvas drawing simple.
- Rocket materials: body material map flagTex, white color. Interstage darker band mesh (cylinder) with color #222. Engine skirt maybe #333. Fairing white. Nozzles metal #555 metalness .8 roughness .4.

Pad details:
- Concrete pad 120x120 at y=0.01? Use PlaneGeometry or Box. Four planes around trench? Let's do concrete base as Box(200,1,200) centered y=0? But rocket base at 0. Flame trench below: need a recess. Could make pad as slab 180x180x4 at y=-2? Top y=0. But hole in center not possible without geometry. Use four box slabs around central hole 30x30. Each slab 75x180? Let's define padSize=160, trench=30. Slab thickness 2, top y=0. Box y=-1. Four boxes: top (z from 15 to 80), bottom z -80 to -15, left/right fill x. Simpler: pad top surface as PlaneGeometry(160,160) with central hole? Not. Could just have plane at y=0 and trench walls/inside under, flame plume goes through. No need cut hole? Visual flame below pad may appear through opaque plane. Need hole. Use 4 planes/boxes.
Pad dimensions: x -80..80, z -80..80, trench center -15..15. Create four BoxGeometry:
 left: x -80..-15 width 65 depth 160, center x=-47.5
 right: x 15..80 width 65 center 47.5
 front: x -15..15 depth 65 from z=-80 to -15 center z=-47.5
 back: x -15..15 depth 65 from z=15..80 center z=47.5
Box height 2, top y=0 => y=-1. Each receiveShadow.
Trench floor at y=-6? Flame trench: a dark pit, sloped walls. Could add Box floor 30x1x30 at y=-6. Walls around hole? Maybe add four tilted walls? Simpler: Box floor dark. Add walls (thin) around central hole from y=-6 to 0. Use dark material. But if pad top has hole, walls hide interior. Add flame trench exhaust channels to +/-x? Maybe two long dark channels from trench to sides: Box floor y=-4 extending x from 15 to 120 width 18 and -120..-15. With concrete sides. This will direct steam sideways. Could model as simple boxes.
Lightning masts: four tall lattice masts around pad (100m). Lattice: use thin cylinders/crossbars? Could make simple lattice tower as group: four vertical cylinders at corners 2x2 base tapering? For performance, use BoxGeometry with dark metal; crossbars maybe few. Could use line segments? But shadows require solid. Use cylinders. Tower near rocket: launch tower height 90m, lattice. Use cylinders cross sections. Need not too heavy. We can build a lattice tower function: base footprint 8x8, height H, top 3x3, vertical cylinders (4 corners or multiple), horizontal ring segments every 6m, diagonals? Diagonals many; could use cylinders for rings only. Use InstancedMesh? Simpler but lots meshes. Use a few meshes with BoxGeometry? Need shadow. Could use `THREE.LatticeTower` group with verticals as BoxGeometry 0.3xH, rings as torus? Cylinders? Could use lines for visual and a semi-transparent box? Hmm. For shadows, lines no. Use boxes.
Simplify: Tower: four corner vertical beams (Box 0.6xHx0.6), and horizontal ring beams every 5m as four boxes forming square; maybe diagonals alternating. This is many meshes: H=90, segments 18, each ring 4 boxes =72 boxes, okay. But create 100s. Fine. Could use InstancedMesh for rings? Not needed.
Launch tower adjacent at x=8? rocket radius 2, pad center. Tower at x=-12, z=0, height 85. Include umbilical arms? Simple boxes.
Lightning masts at (±70,±70), height 70, thin cylinders with crossbars. 4 towers.
Buildings: a few low boxes around pad (x=-200,z±150 etc), using concrete texture.
Roads: dark planes around.
Ocean: large plane x=5000..200000? Need behind pad. Let's define east +x as ocean. Land from x=-50000 to 5000. Ocean plane at y=-0.2 from x=5000 to 200000, width 400000, centered x=102500? Use shader with blue waves. Add coastline strip at x=5000. Camera initial maybe from southeast? Need ocean horizon behind pad. If initial camera at x=100,z=-150,y=10 looking at pad (0,30), ocean behind pad? Ocean +x, so if camera at -x looking +x, ocean behind pad. Camera initial maybe (-90, 8, -110). Good.
But rocket tilts pitch +x (east) toward ocean? Gravity turn to east, good.

Earth sphere: create SphereGeometry(6371000,64,32), center y=-6371000, material custom or basic. At high altitude visible. Need procedural land/ocean maybe. But if land plane already covers low area. Could fade Earth sphere opacity by altitude (0 until >2000, 1 after >20000). But when visible from high, flat ground plane might still be below? Fade ground plane too? We can update materials opacity? MeshStandardMaterial transparent? To fade many materials, set opacity and transparent. But ground plane large. Could keep flat plane visible at all alt? From 100km, plane 200km square visible? It will look flat. Need fade out beyond 20000m. Use material opacity = 1 - smoothstep(1500,15000,alt), transparent true. But ground receives shadows? At low fine. Ocean fade too. Earth sphere material maybe MeshStandardMaterial with procedural map? But at high altitude no lighting? Sun directional still. Could use shader with day/night? Need maybe too much. Let's create Earth sphere with MeshPhongMaterial/Standard and canvas texture? We can create a canvas texture 2048x1024 representing Earth: blue ocean, green/tan continents from noise, maybe coast near pad. But no textures from network, canvas ok. However mapping sphere: pad at local? We can generate noise continents. It might look generic. Use MeshBasicMaterial? Needs shading by sun. MeshStandardMaterial roughness 1, map canvas. At high altitude, Earth sphere radius huge, UVs spherical. Canvas can have continents. Add specular ocean? Use standard with map and roughnessMap maybe. But no textures? Canvas texture ok. Need physically based? Earth maybe not PBR? Use MeshStandardMaterial. We can generate continents with simplex-like noise using Math.random? Need deterministic? Could use pseudo random function. For performance, 2048x1024 canvas loops. We'll implement value noise function hash. Draw ocean blue, then land threshold. For Cape area, maybe draw coast line and Florida-like land near sphere top. But from space near Cape, need recognizable Florida coast. Could generate large land mass around north of pad and ocean south/east. At sphere top (lat 0) pad? Our Earth sphere top at pad coordinates. We need map coordinates such that pad at top? Sphere UV: at top (phi=0?) UV u=0, v=1? Not easy. Could not rely on recognizable. But view of coast from rocket near: the flat land/ocean planes give coast. For high altitude curve of Earth maybe generic Earth okay.

Alternatively use flat ground with curvature illusion: Create large ring/ground sphere but keep same canvas map as ground? Hmm.

Maybe implement Earth sphere with shader using world coordinates relative to sphere center to blend ocean/land, including coast line at local +x? For high altitude, camera near rocket looking down, local coordinates correspond ground plane. At sphere top, world x,z. We can use sphere position: x/z are small relative to R at top? At 100km, camera near rocket, view of Earth surface below with x,z coordinates around 0; sphere top tangent. If use world position, we can paint ocean for x>5000 etc. But sphere curvature maps to x,z with drop. Shader can compute world position in fragment? For MeshStandardMaterial with onBeforeCompile, can override map? Too complex. Could use ShaderMaterial with custom lighting? Or use MeshBasicMaterial with shader color? But lighting. Could use MeshPhongMaterial with emissive? Need simple shading.
Maybe use `MeshStandardMaterial` and set map to a canvas texture that includes ocean/land in local UV around top. But UV mapping from sphere: For top point (0,R) UV? In three SphereGeometry: phi from top to bottom? u depends theta; v from 0 at bottom to 1 at top? Actually texture v vertical; top v=1. At pole u degenerate. So top patch is around v=1, u arbitrary, not convenient. Could create sphere rotated? Or use a large flat "ground sphere" using a custom geometry tangent to pad: sphere center (0,-R), no UVs. Could generate positions with u = x/size, v=z/size near top? For whole sphere, map from direction: use spherical projection around pad? Could custom geometry? Too much.

Could skip Earth sphere and make sky gradient with horizon curve? The requirement: view of curve of Earth and space. Could create a simple "Earth disk" as a large circle plane? At high altitude, ground plane fades; a curved Earth shell (sphere segment) near camera maybe. Use a large sphere but apply a custom ShaderMaterial with procedural color and simple sun lighting, not MeshStandard. That can use world position. Let's implement custom earth shader:
- Geometry: SphereGeometry(R,128,64), position center y=-R. side=FrontSide. Shader with varying vWorldPos, vNormal (world). Fragment: normal, sunDir. Lambert. Base color: compute `p = vWorldPos - vec3(0,0,0)`? At top, x/z are coordinates. Ocean: x > coastX? Land otherwise. Need coast curve: `d = x - (5000 + 2000*sin(z/100000))`. If d>0 ocean else land. Add noise for coast and ocean variation. At high altitude, x/z over visible area maybe hundreds km; need noise scale 1e6. Use pseudo random hash with dot. Need GLSL noise. Implement simple value noise/hash. Use `float h = hash(floor(worldPos.xz/10000));` etc. Land color green/brown; ocean blue. Sunlight: `light = max(dot(vNormal, sunDir),0)`. Ambient. Add atmospheric rim/haze: fresnel pow. Also day/night? Not necessary, sun always up. At high altitude, sky black behind Earth. Need aerial perspective: for distant Earth surface, mix to sky color based on distance? Could compute distance from camera and mix horizon haze color. Since earth shader has cameraPosition builtin. Add `fogFactor = 1-exp(-density*dist)` with density depending altitude? At high, less. Maybe.
- Set material.toneMapped? With composer, maybe true. We'll let renderer tone map? Use `toneMapped: false`? Hmm. If using OutputPass, material toneMapped should be false? In three, material.toneMapped controls whether tone mapping is applied in shader when `renderer.toneMapping !== NoToneMapping`. When using postprocessing with OutputPass, renderer toneMapping is NoToneMapping? Actually composer may disable? I think in examples, they set renderer.toneMapping = ACESFilmicToneMapping; and OutputPass uses toneMapping? Wait OutputPass applies tone mapping and color space conversion, expecting render target linear. It uses `renderer.toneMapping`? It creates ToneMapping? Looking memory: OutputPass shader includes ToneMapping? It might read `renderer.toneMapping`? Not sure. If material.toneMapped false, tone mapping won't apply in materials; OutputPass may apply? We can set renderer.toneMapping = ACESFilmicToneMapping and no OutputPass? If using EffectComposer, last pass renders to screen; if renderer toneMapping enabled, RenderPass applies tone mapping? In three examples, `renderer.toneMapping = ACESFilmicToneMapping; composer = new EffectComposer(renderer); composer.addPass(new RenderPass(scene,camera)); composer.addPass(bloomPass); composer.addPass(new OutputPass());` OutputPass handles tone mapping? I recall `OutputPass` has `toneMapping` property set by renderer? It applies ACES if enabled. If materials also toneMapped, double? Maybe examples don't set material.toneMapped false. We'll use standard settings and OutputPass.

Need compile strict. Let's outline code.

Imports:
```
import * as THREE from 'three';
// @ts-ignore
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
// @ts-ignore
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
// @ts-ignore
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
// @ts-ignore
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
```
Need avoid unused? If composer types any? We can declare:
```
const EffectComposerAny = EffectComposer as any;
```
But if imports fail at compile with @ts-ignore maybe identifiers any? If module not found, import binding type any? I think @ts-ignore suppresses module error and binding type any. If module found, types may be correct. If correct, casting to any ok. Use `new (EffectComposer as any)(renderer)`.

Global state:
```
const G0=9.81, R=6371000, M0=550000, MD=220000;
let simTime=0, altitude=0, vy=0, vx=0, pitch=0, mass=M0;
let speedFixed: number | null = null;
const trail: {x:number,y:number,z:number}[] = [];
let trailIndex? no.
```
Trail object type: Could define `interface TrailPoint { x: number; y: number; z: number; }`
Need `reset()`: set t=0 alt=0 vy=vx=0 pitch=0 mass=M0, trail.length=0. Also speedFixed=null. Reset visual effects? reset smoke, trail render, camera maybe? We can call external reset effects. But __rocket.reset can set flag and call resetVisuals? Since rocket object defined before visuals? Need define functions with closure. Could store resetFns array. E.g. `const resetHandlers: (()=>void)[] = []`; rocket.reset calls resetHandlers. But type ok.
`step(dt)`: if paused return. if dt<0? handle. substeps fixed: `const maxSub=0.02; let remaining=Math.min(Math.max(dt,0),? no limit? dt could 10s).` Use while remaining>1e-6: `const h=Math.min(maxSub,remaining)`. Update mass: `mass = Math.max(MD, M0 - (M0-MD)*(simTime/200))`. T: if simTime<200 `Math.min(1.3*M0*G0, 3*mass*G0)` else 0. g: `G0*Math.pow(R/(R+altitude),2)`. Pitch: target: if simTime<10 0; else `0.5*Math.min(1,(simTime-10)/140)`; maybe after 150 0.5. pitch=Math.max(pitch,target). Then ax = T*Math.sin(pitch)/mass; ay = T*Math.cos(pitch)/mass - g. Integrate v: vx+=ax*h, vy+=ay*h. alt += vy*h? Better position at center? If alt base, alt += vy*h. If alt<0: alt=0, vy=Math.max(0,vy), vx=0. Add horizontal x? Need rocket x position for world and trail. Add `xpos += vx*h`. Alt cannot below 0. At end simTime += dt. But pitch should update at each substep. trail push `{x: xpos, y: alt + ROCKET_CENTER? or alt?, z:0}`. For trail maybe world point of rocket center. Use `xpos`, `alt + ROCKET_HEIGHT/2` if alt base. But state.alt = altitude (base). We need rocket group position y=altitude + HEIGHT/2? If base altitude alt, center y=alt+35. The rocket orientation should be around center? group position = center. But base local y=-35. If rotate group by pitch, base moves? At pitch >0, physical base should be along direction; position center at (xpos, alt+35) but if tilted, center location maybe base + forward*35. If we set group.position = (xpos, alt+35) and rotate, base offset -35 rotated gives base = pos - forward*35, not necessarily alt=0 at y? But alt is along vertical? The physics 2D alt likely vertical coordinate of center? Hmm. Simpler: physics alt is center altitude above pad? At reset alt=0? Then center at pad? But rocket height. We can treat rocket as point mass at base? For orientation, set group position = (xpos, alt + HEIGHT/2) but if tilted, base below? At low alt and pitch 0 OK. Once pitch grows, physical center is base + forward*35; if we rotate around center and center remains at vertical alt+35, base may be lower/higher. But alt used for gravity maybe altitude of center. Could set physics altitude = center y - HEIGHT/2? Better: store base altitude h, but world center = basePos + forward*HEIGHT/2, where basePos=(xpos, alt,0). If alt=0, center y=35. When pitch 0, same. If tilted, center y=alt+35*cos(pitch). The base may not touch pad if alt=0 and pitch>0, but by then alt large. Trail should use center world position. So state.alt = alt (base). For rendering, compute rocketCenter = (xpos + sin(p)*35, alt + cos(p)*35, 0). But camera target should use rocketCenter. Trail push rocketCenter. Physics horizontal velocity: if pitch, position x += vx*h, y += vy*h? vx horizontal, vy vertical; okay.

But mass center vs base? Fine.

State returns alt = altitude; vel=vy; acc = ay last; speed = Math.hypot(vx,vy); pitch. Need last acceleration maybe `lastAccY`.

`step`: trail push after full dt. Need if paused return? Requirement paused boolean when true render loop does not call step. But if test calls step while paused? Could ignore or advance? "when true, render loop does not call step()" doesn't forbid manual. But if paused true, maybe don't advance? To avoid unexpected, if paused return. But test might set paused false after reset? We default false.
Playback speed: `currentSpeed()` uses simTime. Need state().speed return currentSpeed? It says speed returns current value. So return current speed. If fixed null: simTime <10 ? 1:10 else fixed. If fixed set 10 at t<10? viewer chose overrides. reset clears.

UI overlay:
Create div with CSS. Buttons: speed x1 x10 x30, maybe pause. Show mission data. Use `updateHUD()` each frame: `t.toFixed(1)s`, alt km, speed m/s or km/h. Buttons add listeners: set speedFixed = val, update active. Keys: keydown if key==='1' etc. Pause toggles? Could implement key p and button.
Need CSS no fonts external. Use monospace.

Procedural texture functions details:

```
function makeCanvas(width:number,height:number){ const c=document.createElement('canvas'); c.width=width; c.height=height; return {c, ctx:c.getContext('2d')!}; }
function noiseFill(ctx,w,h,base,variance){...}
```
Use `ctx.createImageData` for speed? Could use loops. For concrete: base 160, noise 20, grid lines. Use ImageData:
```
const img=ctx.createImageData(w,h); for i: val=base+rand*noise; if (x%50==0||y%50==0) darker.
```
Need Math.random no seed okay. For ground vegetation: base green 60,80,45, noise, brown speckles. Could loop pixels. For road: dark asphalt noise.
For rocket markings:
```
const {c,ctx}=makeCanvas(4096,1024); ctx.fillStyle='#fff'; ctx.fillRect(...);
// flag at u maybe x=600,y=300,w=500,h=320
drawFlag(ctx,x,y,w,h);
ctx.fillStyle='#000'; ctx.font='bold 220px sans-serif'; ctx.fillText('FALCON 9', 1500, 600); ctx.font='120px sans-serif'; ctx.fillText('SPACEX', 1500, 780);
```
Need wrap? Draw flag twice around: at x=200 and 2600. Draw text around too. Since cylinder texture wraps, if text at x=1500 width maybe 2500, may overflow? Canvas width 4096, text maybe 2500. Use multiple repeats:
- For x in [0,2048, 2048?]. Actually circumference one repeat; if text too long, may distort. Use 4096 circumference, text length ~2000. Draw at x=1000 and x=3100? Might overflow but okay. Use ctx.textAlign center. Draw flag centered at x=1000, text centered at x=2500, another text at x=500? We'll design: 4096 canvas split into four quadrants:
  - x 0..1024 flag
  - 1024..2048 text FALCON 9
  - 2048..3072 flag
  - 3072..4096 text FALCON 9
Use font 180px maybe. Text "FALCON 9" length around 2048? Could measure and fill. Use `ctx.fillText`. Good.
Draw flag simple: 7 red/white stripes, blue canton, maybe stars as dots.

Materials:
```
const concreteTex = canvasTex(512,512, ...); concreteTex.wrapS/T = RepeatWrapping; concreteTex.repeat.set(8,8);
```
Need CanvasTexture colorSpace? Set `tex.colorSpace = THREE.SRGBColorSpace` for color maps. For roughness no.

Ground plane: Use MeshStandardMaterial with map vegetation. To blend coast maybe create land plane from x=-100000 to 5000; no blend. Could use shader for coastline? Simpler separate land and ocean with fog. But land plane edge straight at x=5000; ocean beyond. Need beach strip: PlaneGeometry width 200 centered x=4900, sand color. Land: x from -150000 to 4800. Ocean: from x=5200 to 300000. At horizon straight line maybe acceptable. Add fog/haze. We can also make coastline wavy using shape? Maybe use a canvas mask on a large ground plane to blend ocean/land? But shadows? Could make ground plane with MeshStandardMaterial and alphaMap? Hmm.
Alternative: ground plane with custom shader? But shadow receiving with custom shader tough. Use flat land plane + ocean plane. Straight coast acceptable for stylized. Maybe add a curved coastline using several overlapping planes? Could create land plane as large circle centered west of pad radius 200000; ocean elsewhere. A circle of land centered at (-100000,0) radius 105000 gives curved coast near x=5000. Geometry CircleGeometry large with segments 128, position center (-100000,0), radius 105000, top y=0.01. This gives curved coastline. It will cover pad. Use map vegetation. But a circle huge. At high altitude fade. Ocean plane behind/around. Good. Land circle center (-100000,0) radius 105000 passes near x=5000? distance from center to (5000,0) =105000. Coast curve. For z large, x = -100000 + sqrt(R^2-z^2), at z=0 x=5000; at z=50000 x=-100000+sqrt(11025-2500)e? 92500 => -7500. Curves. Good. But land circle also extends north/south to z ±105000. Enough. Pad near coast. Use `CircleGeometry(105000, 96)` rotated. Material map repeat. However center texture UV mapping: circle UV from 0..1, repeat can tile; okay. Need receive shadow.
Ocean: large plane from x=5000 to huge? Since land circle curved, ocean plane can cover east half and outside. Plane at y=-0.1, center x=200000, size 600000x600000. It will be under land circle? Ocean at lower y, but land circle covers. At coast, ocean visible. Add a beach ring? Maybe not.
Ocean material: custom shader with waves, color blue, aerial perspective. `ShaderMaterial` with sunDir, time, cameraPos builtin. For shadows? ocean no receive.
Land vegetation material: standard. Need fade opacity. Use `transparent:true`, `depthWrite:true?` Transparent with depthWrite may cause issues. But for low opacity not at low. Could set opacity=1 and `transparent:false`; when fade, set transparent=true. We'll update. But if transparent, receive shadows? It still receives maybe. We can just fade ground by changing material.color? Or set material.opacity and transparent. Fine.
At high altitude, if land plane fades transparent, shadows gone. Earth sphere shader visible. Need ensure Earth sphere not occluded by fading ground? It has depth test, if ground at y=0, Earth sphere top below y=0? Land plane at y=0, transparent may render after opaque? Set land.renderOrder? Transparent after opaque, Earth sphere maybe transparent? Need coordinate. Earth sphere should be drawn when ground faded. Use `earthMesh.renderOrder = -10`, opaque? If transparent false, depth. Land transparent with `depthWrite=false` when fading? If ground fades, Earth visible. We can set ground material.depthWrite = opacity >0.99 maybe. But simpler: ground plane at y=0.01, Earth sphere top y=0; ground above Earth. If ground transparent and depthWrite true, it will still depth block Earth behind? If transparent, renderer sorts after opaque, but if depthWrite true, writes depth, but fragment discarded? If opacity low, depth still written? Yes if not discarded. Could set `depthWrite = opacity > 0.5`. When fading below 0.5, no depth. But Earth behind below? At high, land plane at y=0, Earth sphere surface near top maybe below y=0 except tangent. Ground plane if depthWrite false won't block. Good.

Earth shader details:
Uniforms: `uSunDir`, `uTime`, `uAlt`, `uCamera`? cameraPosition builtin. Fragment with `vWorldPos`, `vNormal`. `float dist = distance(vWorldPos, cameraPosition);` Aerial perspective: `float aerial = 1.0 - exp(-max(0.0, uAerialDensity) * dist);` But distance huge. Use density depending altitude. At low maybe 1e-6, high lower. Or use distance normalized by 100000: `min(1.0, dist/400000)`. Mix color to hazeColor. At high, horizon haze less? We can add atmosphere limb glow: `float rim = pow(1.0 - max(dot(vNormal, normalize(uCamTo?)), 0.0), 4.0)`? Actually looking at Earth surface, near horizon normal dot view low -> rim atmosphere blue. Use `vec3 viewDir = normalize(vWorldPos - cameraPosition); float rim = pow(1.0 - max(dot(vNormal, viewDir),0.0), 3.0);` mix skyBlue.
Color: Use `vec3 p = vWorldPos.xyz - vec3(0.0, -R, 0.0)`? For surface top, world x,z. Use `float coast = p.x - (5000.0 + 3000.0 * sin(p.z*0.00002));` plus noise. Land for coast < 0. Use noise for patches. Ocean color #104070, land #3b6b28, deserts #8c7850. Add specular maybe. Lambert with sun.
Need noise in GLSL:
```
float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float noise(vec2 p){ vec2 i=floor(p); vec2 f=fract(p); float a=hash(i), b=hash(i+vec2(1,0)), c=hash(i+vec2(0,1)), d=hash(i+vec2(1,1)); vec2 u=f*f*(3.-2.*f); return mix(mix(a,b,u.x),mix(c,d,u.x),u.y); }
float fbm(vec2 p){...}
```
Use scale p/50000.
Ocean waves not needed at space. At low, ocean separate.

But Earth sphere with shader at low: It will be tangent under ground; from pad, not visible if ground opaque. If ground fades at altitude, Earth visible. Could set earth material transparent? No. Earth is opaque, but at low ground plane above, earth below not visible because plane covers? Plane at y=0 extends, Earth below at y<=0, so not visible from above. OK.

Sky shader and stars:
Create `skyRoot = new THREE.Group(); scene.add(skyRoot);`
Sky sphere radius 120000? If depthTest false, radius not important. Use `SphereGeometry(100000,32,16)`, material `ShaderMaterial({ side: BackSide, depthTest:false, depthWrite:false, transparent:false, fog:false })`. Uniforms: uAlt, uSunDir, uTime. Fragment:
```
varying vec3 vDir;
void main(){ vDir = normalize(position); }
float alt = uAlt;
float alt01 = clamp(alt/100000.,0,1);
float y = vDir.y;
float horizonBand = exp(-abs(y)*4.0); // near horizon
vec3 lowHorizon = vec3(0.75,0.85,0.95); // pale hazy
vec3 lowZenith = vec3(0.18,0.42,0.75);
vec3 highHorizon = mix(lowHorizon, vec3(0.25,0.45,0.8)*0.8, 0.4); // thin blue line
vec3 highZenith = vec3(0.01,0.02,0.05);
float t = smoothstep(-0.05,0.5,y);
vec3 sky = mix(lowHorizon, lowZenith, t);
vec3 spaceSky = mix(highHorizon, highZenith, smoothstep(0.0,0.3,y)); // horizon still bright?
float dark = smoothstep(0.45,1.0,alt01); // above 45km darkening?
sky = mix(sky, spaceSky, smoothstep(0.5,1.0,alt01));
// add sun glow
float sun = max(dot(normalize(vDir), normalize(uSunDir)),0.0);
float glow = pow(sun, 64.0)*1.2 + pow(sun, 8.0)*0.35;
float horizonGlow = horizonBand*(0.6+1.0*max(dot(normalize(vDir.xy? no), uSunDir.xy),0)); maybe just pow(sun,8)
sky += vec3(1.0,0.8,0.5)*glow * (1.0 - dark*0.8);
// below horizon maybe darker/ground? Since ground drawn, sky below horizon could be hazy. y<0: mix to horizon but darken
if(y<0.0) sky *= mix(1.0, 0.6, smoothstep(0.0,-0.3,y));
// darken to black above 70/100 but keep horizon line
float zenithDark = smoothstep(70000.0,100000.0,alt);
sky *= mix(1.0, 0.0, smoothstep(0.3,1.0,y)*zenithDark);
// maybe leave horizon at 100 as thin blue: sky = mix(sky, vec3(0.02,0.04,0.08)*...?)
gl_FragColor=vec4(sky,1.0);
```
Need toneMapped? If material toneMapped true; but if using OutputPass. Set toneMapped? We'll leave default true.
At black sky with stars, if sky material output 0, stars visible.

Star mesh:
```
const starGeo = new THREE.BufferGeometry(); positions 3*2000; sizes; random directions; ensure not near horizon? maybe all.
const starMat = new THREE.ShaderMaterial({ transparent:true, depthTest:false, depthWrite:false, uniforms:{uOpacity, uTime}, vertex: size attribute, fragment: radial? PointsMaterial simpler:
material = new THREE.PointsMaterial({size:1.5, sizeAttenuation:false, transparent:true, depthTest:false, depthWrite:false, color:0xffffff});
```
But sizeAttenuation false, size in pixels. Update opacity `smoothstep(70000,100000,alt)`. Points renderOrder -950. To avoid stars below horizon occluded by Earth? If depthTest false, stars drawn over Earth. But stars should be behind Earth; if depthTest false, when looking at Earth, stars in front? Since render before Earth maybe renderOrder -950 and Earth later with depthTest true. If stars depthTest false but renderOrder before, does Earth overwrite? Yes, Earth drawn later, depthTest true against depth? If stars didn't write depth (depthWrite false), Earth can draw over. If stars are drawn before Earth and don't write depth, Earth overwrites pixels. Good. If sky drawn renderOrder -1000 before stars, also overwrite. So stars should appear over sky but behind Earth. If Earth not in that pixel, stars show. Good. Need set `starMat.depthTest = false`? If render before Earth and not write depth, fine. But if sky material no depth write, stars drawn after sky. Good.
But if using bloom, postprocessing order? Passes render scene normally. renderOrder controls.

Need sun direction: Define sun from low east/south? Let's choose `sunDir = new THREE.Vector3(0.4,0.35,0.25).normalize();` Sun behind maybe? For lighting pad from east? Camera looking east, sun behind pad? For launch photo, sun from east side? Let's set sunDir = normalize(new THREE.Vector3(0.6,0.5,-0.2)) (east-south, high). Shadows. For sky, sun glow behind? Good.

Camera near pad:
- `camera = new THREE.PerspectiveCamera(55, aspect, 0.1, 30000000);` logarithmicDepthBuffer:true.
- initial position: `camera.position.set(-80, 12, -130);` target `new THREE.Vector3(0,40,0);`
- `cameraRoot`? not needed.
- Each frame: compute rocket center. Determine followStart altitude > 70? Actually clears tower (tower height ~80). `const followMix = smoothstep(70, 120, altitude);` But if rocket still at t=0 not follow. Use `if (simTime>8?)`. At altitude 70. Desired local offset: `(35, -25, 65)` length ~80. At low, desired world `(-80,12,-130)` target pad center. But initial target center y=40. When follow, target rocket center + velocity lead: `targetVec = center.clone().addScaledVector(velVec, 0.05?)` maybe 0.2? If speed huge, lead too far; clamp. Use offset world from rocket orientation: `desiredPos = center + rocketGroup.quaternion * localOffset`. But rocketGroup quaternion updated. localOffset should produce view of rocket and coast. If localOffset = (50, -20, 50), length 75. At high pitch .5, rotates.
- Smooth: `const posLambda = 1 - Math.exp(-2.5*dtReal)`, target lambda maybe 2.0. At transition, lerp desired position from world to follow? We can compute `followWeight` and mix:
```
const padPos = new THREE.Vector3(-80,12,-130);
const padTarget = new THREE.Vector3(0,45,0);
const chasePos = center + offset;
const chaseTarget = center + velLead;
desiredPos = padPos.lerp(chasePos, followMix);
desiredTarget = padTarget.lerp(chaseTarget, followMix);
camera.position.lerp(desiredPos, posLambda);
cameraTarget.lerp(desiredTarget, targetLambda);
camera.lookAt(cameraTarget);
```
Need ensure camera distance within 100: offset length 75 plus lerp maybe. Good. But as altitude huge, camera center + offset; near/far ok.
If rocket pitch large, quaternion rotates offset; ensure not below Earth? At high okay. At low transition center y~70, offset local y -20 -> 50, camera above pad. Good.
Maybe localOffset should keep rocket slightly off-center? lookAt target center. Good.

Rocket orientation:
`const forward = new THREE.Vector3(Math.sin(pitch), Math.cos(pitch), 0);` Use `rocketGroup.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), forward);` But if pitch=0, identity. Need update each frame from rocket state? We can have rocketGroup reference; in render, read `state()` and set position/rotation. But state doesn't expose x. Could use module variables. We'll create `function rocketWorldState(){ center = new THREE.Vector3(xpos + Math.sin(pitch)*ROCKET_HEIGHT/2, altitude + Math.cos(pitch)*ROCKET_HEIGHT/2, 0); return {center, quaternion...} }`.
Trail push uses center at step time. Since step may be called with dt, pitch updated. Good.

Rocket model details:
```
const rocket = new THREE.Group();
const bodyMat = new THREE.MeshStandardMaterial({ map: rocketTex, color:0xffffff, roughness:0.35, metalness:0.05, side: THREE.DoubleSide? });
const body = new THREE.Mesh(new THREE.CylinderGeometry(1.85,1.85,38,32), bodyMat); body.position.y=-3? Need coordinate local base? Let's set group origin at center, height 70. Use sections:
- lower engine cylinder from y=-35 to -25? Engine section height 10?
- main body y=-25 to 25? height 50
- interstage y=-25..-18? Actually Falcon 9 interstage near top stage? We can place darker band y=5..10.
Simplify: body cylinder radius 1.85 height 45 from y=-22 to y=23. Engine section cylinder radius 2.0 height 8 from y=-31 to -23. Interstage band cylinder radius 1.87 height 4 at y=6. Fairing from y=23 to 35: ogive cone/cylinder radius 1.85 length 12. Could use CylinderGeometry(0.1,1.85,12) for nose? Nose fairing usually cylindrical with ogive; use cone. Need top at y=35.
Nozzles: 9 cones at y=-35, arranged center + ring 8. Cone radius 0.45, height 1.5, point down. Group as exhaust group.
Grid fins? Maybe not.
Legs? Not.
```
Need markings on body only. Body texture covers entire cylinder; bodyMat white. Interstage separate dark no map.
Engine section dark. Fairing white. Nozzle metal.
Plume attached to rocket base local y=-35. As group rotates, plume follows.
Plume core group:
- core cones: inner cone radius 0.9 height 15 color [3,2.5,1] additive; outer cone radius 1.6 height 30 color orange; outer glow radius 2.5 height 60 color orange red; opacity. Use MeshBasicMaterial with blending Additive, depthWrite false, transparent. Need no lighting. At altitude increase, scale length. `plumeScaleY = 1 + altitude/10000 + ...` max 100? After burn off visible scale 0. Need air density: `airDensity = Math.exp(-altitude/8500);` plume length = base * (0.5 + 15/(airDensity+0.2)) maybe. As air thin, grows. Use `const expand = 1 + 50/(altitude+500)`, cap 20. Flicker with random.
- Mach diamonds: a group of small additive spheres/cones along core; scale with thrust.
Engine light: `THREE.PointLight(0xffaa55, 0, 2000)` at base. Intensity flicker with thrust. Since physically? Use intensity = 5000? Modern three lights physical intensity candela. Need maybe 50000. Set distance 1500. At liftoff blinding. Bloom? Point light doesn't bloom unless bright mesh. Plume additive bright.
Pad lighting from plume: point light illuminates.

Steam/smoke system:
Implement class-like object.
```
const smokeCount = 2500;
const smokeGeo = new THREE.BufferGeometry(); positions Float32Array(count*3), sizes Float32Array(count), alphas Float32Array(count); maybe color? Use ShaderMaterial with uniform uMap.
```
Need create soft particle canvas: radial gradient white center to transparent edge. Use `THREE.CanvasTexture`.
Shader for points:
Vertex:
```
attribute float aSize;
attribute float aAlpha;
varying float vAlpha;
void main(){ vAlpha=aAlpha; vec4 mv=modelViewMatrix*vec4(position,1.0); gl_Position=projectionMatrix*mv; gl_PointSize = aSize * (uHeight? / -mv.z); }
```
Need pass viewport height? Use uniform `uPixelSize` maybe set renderer height. `gl_PointSize = aSize * (uHeight / -mv.z)`. If point size huge > GPU max? Limit? At low, size 200 at 100m -> 200*(height/100)=1400 for 700; okay. Could cap in shader `min(gl_PointSize, 800.0)`. Fragment: `vec4 tex = texture2D(uMap, gl_PointCoord); gl_FragColor = vec4(uColor, tex.a*vAlpha);` Use normal blending or additive? For smoke white, use `NormalBlending`, depthWrite false. But with bloom threshold maybe not. Could use additive for bright steam near engine, normal for smoke? Use one normal with color white, transparent. Bloom may pick bright if HDR? Basic color 1 maybe threshold. Use color slightly >1? If toneMapped false? We can set material.toneMapped=false and use `gl_FragColor=vec4(vec3(1.2)*tex.a*vAlpha?)`? Blending with normal premultiply? Simpler use additive: steam appears glowing, but requirement blinding white steam maybe good. But volumetric smoke should be gray. Use two layers? Maybe one additive with white near, normal gray? Could implement color varying based on alpha? Let's do normal blending with white, and bloom won't pick; flame plume has bloom. Steam should not necessarily bloom. But liftoff blinding white core at nozzles bloom. Steam can be bright but not bloom. Use `THREE.NormalBlending`, `transparent:true`, `depthWrite:false`, `toneMapped:true`. For soft volumetric, multiple overlapping alpha. OK.
But point sprites with alpha can look flat. Use many (3000), sizes 20-80m. At low camera, okay.
Update smoke particles:
- For each active, life -= dt. If life <=0 and spawn enabled, respawn at trench exits. Need spawn rate depends thrust and altitude. `spawnRate = thrustNow>0 ? (1500 * clamp(1 - alt/800,0,1) + 300*clamp(1-alt/20000,0,1)) : 0`? Need large billowing. Could simply if `simTime < 30 && altitude < 1000` spawn many; as rocket ascends plume over trench less; but contrail separate. Steam from pad mostly first 30s. Need clouds roll sideways out of trench along ground and rise. Spawn positions at base x=0,z=0,y=0? Flame trench exits along +x/-x? Choose two channels: from trench to +x and -x maybe. But ocean +x, okay. Spawn at x=±20, y=0.5, z random -10..10. Vel horizontal outward (±10..30), vertical 1-5, buoyancy up with age. Add random turbulence. For ground roll, if y < 5, damp vertical? Could set initial vy = -0.2, buoyancy = 0.5 after life >2. Let's design particle state arrays: px,py,pz, vx,vy,vz, life,maxLife,size0.
Update each frame with dtReal? Physics simulation time? Effects should use sim time? The rocket sim time scaled; smoke motion should match sim speed, but if speed high (x30), smoke would evolve fast? Requirement playback speed time scale; likely effects also speed? It says render loop calls step(dt*speed). Effects should likely use same scaled time for realism. Use `dtSim = currentDeltaSim` passed to effects update. Then smoke ages fast at x30, may disappear quickly; but at high speed not important. At low t<10 speed1, good. If fixed speed x1 at t>10, smoke still realistic. Use scaled dt.
Spawn: if `activeCount < count`, activate dead particles. Use rate = baseRate * dtSim; accumulate fractional. `spawnAccum += rate*dtSim`. While spawnAccum>1 spawn one.
Dead particles: size alpha 0. Active: life -= dtSim; alpha = smoothstep(0,1,life/maxLife) * fade in. Need size grows with age: size = size0*(1+age*2). Buoyancy: vy += 1.2*dtSim * (age/maxLife); lateral drag: vx *= 1-0.4*dtSim, etc. Add sine wind.
Trail drift: maybe in smoke? Contrail drift separate: update trail point y? Could apply small horizontal wind: for each trail point, z += windZ*age? But if we mutate trail positions in render, trail points one per step but can drift. Need maybe avoid O(N) each frame large? N~1200, fine. Store trailAge? We can update positions by adding `drift` proportional to simTime since point? Simpler: in render, for i from 0 to trail.length-1: not mutate to avoid permanent drift? If mutate each frame, drift grows quadratic. Need store original? Could just apply drift in physics step: each step apply wind to all trail points by `point.x += windX*windFactor*stepDt`, `point.z += ...`, and maybe y slight. That uses step call, okay. Then trail positions reflect drift. In step at end after push, loop all trail points to drift: `for p: p.x += windX*0.05*stepDt; p.z += windZ*0.1*stepDt;` But step called with variable dt; O(N*steps). Step only once per render, N~1200, ok. But if substeps no. Use `const wind=0.1+altitude/10000?` maybe. We'll add small drift.

Trail rendering:
- `trailLine = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({color:0xffffff, transparent:true, opacity:0.7}));` Need update geometry setFromPoints each frame? Trail array objects, can create `Vector3` array? `setFromPoints(trail)` creates vector? It can take any points? It expects Vector3-like? In types maybe `{x,y,z}`? It uses `.copy`? Need convert. We can update position attribute directly.
Use `positions = new Float32Array(maxTrail*3)` but trail dynamic. Simpler `trailLine.geometry.setFromPoints(trail.map(p=>new THREE.Vector3(p.x,p.y,p.z)))` each frame. Alloc heavy but N small. For strict type ok. Or maintain `trailPositions: THREE.Vector3[]` same length as trail? Trail points physics objects. Could in render `const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(trail as any, 3));` But array of objects not numeric. Need convert.
Maybe update line using `trailLine.geometry.dispose(); trailLine.geometry = new THREE.BufferGeometry().setFromPoints(trailPoints)` with `trailPoints` maintained in parallel in step? Since trail is required array of {x,y,z}. Could have `trailVectors: THREE.Vector3[]` not required? In rocket.step push to trail; also push to trailVectors. reset clears both. Then line geometry update using `setFromPoints(trailVectors)`. Good.
Contrail sprites: Add `trailDots` Points along trailVectors and maybe midpoints. To make visible, use PointsMaterial with soft texture, size maybe 8, sizeAttenuation true? At large distances, contrail should remain visible; sizeAttenuation true maybe becomes subpixel at high? Use sizeAttenuation false with size 3 pixels? But in space, contrail should thin. We can use ShaderMaterial with size depending altitude? Simpler: Line plus Points sizeAttenuation true with size 10; as distance from camera? Camera close 100m, trail behind maybe far; okay. If high speed, trail behind huge, points along segments maybe not continuous. We can add midpoints to `trailRenderPoints`. But update every frame from trailVectors: loop push vector and midpoint between consecutive. Could be 2N, fine. Use Points soft texture. Trail line maybe enough. Bloom may glow contrail? White basic with color 1.5 maybe bloom. But contrail in sunlight, bright. Use PointsMaterial color 1.2, size 12, soft texture, transparent, depthWrite false, toneMapped false? If toneMapped false and color >1, bloom picks? Set color 1.5. Maybe too bright. We'll use color 1.0.
Update `trailDots.geometry.setFromPoints(trailRenderPoints)`. Need soft texture.

HUD update: Need `__rocket.state()` returns current state. But step may have changed state. We'll use state object in loop.

Potential issue: Using `renderer.setAnimationLoop`, but composer.render in loop. Need after first frame set ready. We can have `let firstFrameDone=false;` in animate after composer.render or renderer.render? `__ready = true` after first frame. If composer fails? no.

Postprocessing setup:
```
const composer = new EffectComposer(renderer);
const renderPass = new RenderPass(scene,camera); composer.addPass(renderPass);
const bloomPass = new UnrealBloomPass(new THREE.Vector2(window.innerWidth,window.innerHeight), 0.8, 0.7, 0.85);
composer.addPass(bloomPass);
const outputPass = new OutputPass(); composer.addPass(outputPass);
```
Types maybe any. On resize: `composer.setSize(w,h); bloomPass.setSize(w,h)?` UnrealBloomPass has setSize. Call.
Bloom params: strength 0.9, radius 0.6, threshold 0.85. Flame bright.

Need physically based materials: MeshStandardMaterial, MeshPhysicalMaterial. Tone mapping: ACESFilmic. Use `renderer.shadowMap.enabled=true; type=PCFSoftShadowMap; renderer.toneMapping=THREE.ACESFilmicToneMapping; renderer.toneMappingExposure=0.7?` Exposure maybe 1.0. Since bloom and sky HDR, adjust. Use 0.8.
Renderer alpha? no.

Potential compile issues:
- Need not use DOM types missing? TS includes DOM.
- Window assignment: `(window as any).__scene = scene;`
- Event handler types: `window.addEventListener('resize', onResize); window.addEventListener('keydown', (e: KeyboardEvent)=>...)`.
- Button creation: `const btn = document.createElement('button'); btn.textContent='x1'; btn.addEventListener('click',()=>setSpeed(1));`
- `document.body.appendChild` etc.
- If using @ts-ignore before imports, subsequent `new EffectComposer` maybe `const composer: any = new (EffectComposer as any)(renderer);` If import types exist, casting ok. But if module not found and binding any, `(EffectComposer as any)` ok. Need declare variables? Imports are bindings. Good.
- For OutputPass maybe in older three not exist? Could fallback? We can conditionally create if `OutputPass` truthy. But with @ts-ignore, if undefined runtime? Need ensure if unavailable. Could do:
```
const composer: any = new (EffectComposer as any)(renderer);
composer.addPass(new (RenderPass as any)(scene,camera));
const bloom = new (UnrealBloomPass as any)(...);
composer.addPass(bloom);
if (typeof OutputPass !== 'undefined') composer.addPass(new (OutputPass as any)());
```
But if import fails at compile? @ts-ignore, identifier may still exist undefined? If module not found at runtime static import will fail before code. Can't fallback. So assume addon exists.
- Need `THREE.SRGBColorSpace` exists modern. If not? likely.
- `renderer.outputColorSpace = THREE.SRGBColorSpace;`
- `material.color.setRGB` etc.

Strict mode: no implicit any for callbacks. Define interfaces for rocket state. Use explicit types.
```
interface RocketState { t:number; alt:number; vel:number; acc:number; pitch:number; speed:number; }
interface TrailPoint { x:number; y:number; z:number; }
interface RocketAPI { reset():void; step(dt:number):void; state():RocketState; trail:TrailPoint[]; paused:boolean; }
```
`__rocket` assignment `(window as any).__rocket = rocketAPI;`
But need state speed current: `function currentPlaybackSpeed(): number { if (speedFixed !== null) return speedFixed; return simTime < 10 ? 1 : 10; }`
Inside `state()`: return `speed: currentPlaybackSpeed()`? But during render, step called with `min(delta,1/30)*speed`; currentPlaybackSpeed before step? Good.
Maybe state speed should reflect actual scale used; if speedFixed but paused? still current.

Trail array: Need keep same object on reset. We'll have `const trail: TrailPoint[] = [];` and `const trailVectors: THREE.Vector3[] = [];` Reset: `trail.length = 0; trailVectors.length = 0;`
In step: after advancing, push to trail and trailVectors:
```
const center = new THREE.Vector3(...);
trail.push({x:center.x, y:center.y, z:center.z}); trailVectors.push(center.clone());
```
But if step dt=0? Should push? "one per step() call". If dt=0, still push. But many frames with no motion? It says one per step call. If paused render not call. If step(0) maybe push duplicate. Fine. Could avoid if dt<=0 return? But then no trail point. Requirement says any dt; not specify zero. We'll handle `if (paused) return; if (dt <= 0) { push current? maybe yes? }` For simplicity, if dt < 0 clamp 0, then while none, push. But if paused false and render calls step with tiny? ok. Could avoid duplicate if last point same? no.
Need drift trail points after push? If we push center then loop all points including new? For step drift: after advancing time, update all existing trail points by drift*stepDt? Then push current center. So old points drift. Good.

Substep integration with `lastAccY`. Use mass based on simTime + h? At substep start. If time reaches 200, mass dry. T zero if simTime >=200? Burn 200s; at exactly 200 maybe zero. Use `simTime < 200 ? ... : 0`. Mass formula for t>=200 MD.

Gravity g at altitude: if alt maybe base altitude. Use altitude in denominator. If alt huge? At space, g slightly. OK.

Check physics values:
Thrust T=1.3*550000*9.81=7.016e6 N. T/W=1.3. Burn 200s, mdot=(550-220)k/200=1650 kg/s. Initial net acc= (7.016e6/550k - 9.81)=3.92 m/s^2. Good. At 150s mass=302.5k, g~9.77, T? min(7.016e6,3*302.5k*9.81=8.9e6) ->7.016, acc=18.6. At 200 mass=220k, T limit 6.47e6, acc=19.5? 6.47e6/220k-9.78=19.6. Speed after 200 ~ integrate ~? maybe 3000 m/s, alt maybe 70km? Let's approximate: average acc ~10, v~2000, alt~? 100s? Could be ~100km. At 200s maybe >100. But after burn no thrust, gravity. Good. Pitch 0.5 rad at 150s. Horizontal speed maybe large. Trail goes east. Earth curve maybe.
But after burn, state speed maybe ~3-4 km/s? At 200s with average thrust? Let's rough: mass linearly 550->220, a=7.016e6/m - 9.8, m=550-1.65t k. Integral maybe v ~? initial 3.9, final 21, maybe avg 12, v 2400. altitude maybe 60-80km. Good. Stars above 70 maybe maybe not by 100km if 200s. But requirement stars appear above 70 and clearly above 100. If flight doesn't reach 100 during burn? After burn with 2.4km/s ballistic, continues. But if render loop speed limited? The flight "to space" maybe reaches 100 after burn. Since after burn thrust zero, continues coasting upward, alt may reach 100. Need ensure. If not, after burn maybe alt 80, v 2400, coast reaches +290km? yes. Good.
But pitch after burn remains 0.5, thrust zero, gravity turn? We don't change pitch, velocity rotates downward. Good.

Need ensure after burn engine plume off but contrail? Rocket coasts, maybe no plume. Engine light zero. Smoke stops. Trail stays.

Scene lighting:
- Directional light: `sunLight = new THREE.DirectionalLight(0xfff0dd, 3.5);` physical intensity. castShadow. `sunLight.position.copy(sunDir).multiplyScalar(5000);` Shadow camera: `sunLight.shadow.mapSize.set(2048,2048); camera.left=-300; right=300; top=400; bottom=-100; near=1; far=2000; bias=-0.0005; normalBias=0.5;`
- Ambient/hemisphere: `new THREE.HemisphereLight(0x9ec7ff,0x445544,0.8);` At high, space ambient? Could reduce ambient with altitude? Maybe keep for space black? If ambient too bright Earth in space not black. We can set `ambient.intensity = 0.6` and at high maybe 0.1? But MeshStandard needs ambient. Earth shader handles lighting, not affected by lights? If custom shader no. Ground at low. We can adjust `hemi.intensity = 0.7` low, at high lower? Since ground faded. Keep.
- Maybe fill light from ocean/sky.

Ground and ocean shadows: land receives shadow, ocean maybe not. Land material transparent? At low transparent false, receiveShadow true.

Concrete pad textures: Need pad material map with repeat maybe 8. Use `concreteTex.repeat.set(8,8)`. For pad boxes, texture tiling.

Ocean shader: Need compile with cameraPosition? Use built-in. Vertex pass vWorldPos. Fragment:
```
uniform vec3 uSunDir; uniform float uTime; uniform vec3 uSkyHorizon;
varying vec3 vWorldPos;
float wave = sin(vWorldPos.x*0.02+uTime)*sin(vWorldPos.z*0.015+uTime*0.7)*0.5+0.5;
float dist = distance(vWorldPos, cameraPosition);
float haze = 1.0 - exp(-dist/30000.0);
vec3 col = mix(vec3(0.05,0.18,0.35), vec3(0.2,0.4,0.5), wave*0.2);
col = mix(col, uSkyHorizon, haze);
// specular from sun? simple dot(view,reflect)
gl_FragColor=vec4(col,1.0);
```
Need normal? plane normal up. `vec3 viewDir=normalize(cameraPosition-vWorldPos); float fresnel=pow(1-dot(viewDir,vec3(0,1,0)),3);` mix sky.
At high, ocean plane fades? Use material opacity? Custom shader no opacity. Could set mesh.visible when altitude<20000? Or set `oceanMesh.visible = altitude < 30000;` Earth sphere visible when altitude > 1000? Need smooth transition maybe no. Use simple visibility: ground planes visible if alt<15000, ocean same. Earth visible if alt>5000. At transition, both maybe visible; Earth top below plane. When ground visible, earth not visible. If ground fades at 2000, Earth visible. Need avoid popping. Use materials opacity for land and set ocean opacity via uniform? Could use custom shader with `uOpacity` and `transparent:true`. Then fade. But ocean plane at y=-0.1; if transparent and depthWrite false when fading. Land fade too. Earth visible when ground opacity low. Use `landMat.opacity = 1 - smoothstep(1500, 12000, alt)`; `oceanMat.uniforms.uOpacity.value = same`. For standard material, need `transparent=true` maybe always but opacity 1; with shadows? Transparent shadows okay? Might cause performance. We can set `transparent = opacity < 0.999`. At low opaque. On update, if opacity < 1 set transparent true. Need `material.visible = opacity > 0.01`. Earth visible = opacity < 0.99? But if ground still opaque and earth visible, no issue. Could `earthMesh.visible = alt > 1500;` but ground may still opaque until 12000, causing overlap? Earth below ground, if ground opaque, earth not seen. Fine. But Earth could be visible through land? no. Set earth visible always maybe but low not seen. But when ground fades, earth appears. However land plane at y=0 with transparent but depthWrite false may not block; but Earth is below, visible. Need avoid Earth drawn before land transparent? Render order: Earth opaque renderOrder -5; transparent land later, if land opacity 0.8, it will blend over Earth; okay. At low opacity 1 but if transparent false, renders opaque before? We need Earth behind ground not drawn over. If Earth opaque and land transparent? If land opacity 1 but transparent false, opaque sorting by material id, could render land before/after Earth; depth test handles: land at y=0 in front of earth top y<0, so land occludes regardless. Good. If land transparent with depthWrite false at low opacity? It won't block; but we only make transparent when opacity <1. At opacity 0.99 maybe transparent true, depthWrite false, Earth could show through slight transparency, acceptable fade. Set threshold.
For ocean custom shader transparent and depthWrite maybe `uOpacity <0.5`. We'll update.

Need update material opacity: MeshStandardMaterial transparent requires set `material.transparent = true` and maybe `depthWrite = material.opacity >= 0.99`. If transparent true, shadow receive? Maybe okay.

HUD overlay code:
```
const hud = document.createElement('div');
hud.style.cssText = `position:fixed; left:12px; bottom:12px; color:#fff; background:rgba(0,0,0,0.35); padding:8px 10px; font:12px/1.4 monospace; border-radius:6px; pointer-events:auto; backdrop-filter: blur(2px); z-index:10;`;
const mission = document.createElement('div'); ...
const buttons = document.createElement('div'); ...
```
Need buttons active style. `speedButtons = [1,10,30]`. Function `updateButtons()`.
`window.addEventListener('keydown', (e)=> { if(e.key==='1')... e.key==='p' toggle paused; });`
Buttons `btn.addEventListener('click', ()=>{ speedFixed = val; updateButtons(); });`
Reset clears: speedFixed=null.
Show speed: `Speed x${currentPlaybackSpeed().toFixed(0)}` or auto? If fixed null and t>=10 x10. If fixed null and t<10 x1. If viewer chose, x. Could show Auto? Requirement state speed returns current. Overlay show speed and mission data. Show `x${speed}`.
Altitude km: `(alt/1000).toFixed(1)`. Velocity: speed m/s, maybe km/h. Use `speed.toFixed(0) m/s`. T+ time. Also maybe mass/altitude? Not necessary.

Pause: `rocketAPI.paused` toggled by button. Render loop: `const delta = clock.getDelta(); if (!rocketAPI.paused) { const dtSim = Math.min(delta,1/30)*currentPlaybackSpeed(); rocketAPI.step(dtSim); } else dtSim=0?` Need for effects update maybe if paused no time advance. Camera smooth maybe use delta real. Use `simDelta = rocketAPI.paused ? 0 : ...`. Effects update with simDelta? If paused, maybe freeze. Camera smoothing still with delta.
Important: If speed auto is 10 for t>=10, step dt = realDelta*10. But `clock.getDelta` returns real time, capped 1/30. At 60fps, dtSim~0.166s. Fine. If fixed speed x30, dtSim~1s. Substeps 50. Flight 200s takes ~6.7s real at 60fps? Actually 200/30=6.6s. Good.
If fixed x1 after t>=10, real 200s. Good.

`state().speed` current before step. In animate, call `const st = rocketAPI.state();` before step? If update HUD after step? We can after step to show latest. But current speed for step should maybe before step; if t changes across 10, speed changes. Use `const speed = currentPlaybackSpeed(); const dtSim = !paused ? Math.min(delta,1/30)*speed : 0; rocketAPI.step(dtSim); const st = rocketAPI.state();` Good.

Effects update should maybe use `dtSim` or real delta? For flicker, real. Smoke uses simDelta. Contrail drift uses step already. Camera smoothing uses real delta to feel smooth independent speed? If rocket fast, camera should follow quickly; use real.

Potential issue with `THREE.Clock.getDelta` if tab inactive large; cap.

Now detailed code design.

Let's write functions:

1. Procedural canvas helpers.
```
function createCanvas(w:number,h:number){ const canvas=document.createElement('canvas'); canvas.width=w; canvas.height=h; const ctx=canvas.getContext('2d'); if(!ctx) throw new Error('ctx'); return {canvas, ctx}; }
function makeCanvasTexture(width:number,height:number, draw:(ctx:CanvasRenderingContext2D,w:number,h:number)=>void){ const {canvas,ctx}=createCanvas(...); draw(ctx,width,height); const tex=new THREE.CanvasTexture(canvas); tex.colorSpace=THREE.SRGBColorSpace; tex.wrapS=THREE.RepeatWrapping; tex.wrapT=THREE.RepeatWrapping; tex.anisotropy=4; return tex; }
```
But draw uses Math.random. Need deterministic? okay.
Concrete draw:
```
ctx.fillStyle='#8c8c88'; fill;
const img=ctx.getImageData(0,0,w,h);
for y... x: idx; val = 150 + (Math.random()*50-25); if(x%32<2 || y%32<2) val-=30; if(x>200&&x<210||...) crack darker.
ctx.putImageData(img,0,0);
```
Ground draw:
```
base noise green; for pixels: r=50+rand*30, g=75+rand*40, b=35+rand*25; if noise>0.8 brown; if random<0.002 darker speckle.
```
Road draw asphalt.
Flag draw:
```
function drawFlag(ctx,x,y,w,h){ stripes 13; red #b22234, white #fff; canton blue #3c3b6e height ~0.538*h width ~0.76*w; stars small white dots. }
```
Rocket texture draw:
```
const tex=makeCanvasTexture(4096,1024,(ctx,w,h)=>{ ctx.fillStyle='#f8f8f8'; ctx.fillRect; // panel lines subtle; ctx.strokeStyle='#d0d0d0'; vertical lines every 256.
 for(let i=0;i<2;i++){ drawFlag(ctx, 256+i*2048, 360, 512, 300); }
 ctx.fillStyle='#0a0a0a'; ctx.textAlign='center'; ctx.textBaseline='middle';
 // try font '900 180px sans-serif'; fillText('FALCON 9',1280+ i*2048,512); fillText('SPACEX',... smaller?) Actually if quadrant width 1024, text may overflow. Use scale: measure and fill.
 for(let i=0;i<4;i++){ if(i%2==1){ drawTextScaled(ctx,'FALCON 9', center,512,900); } else drawFlag(center?)}
})
```
Maybe simpler: use 4096 wide, draw text across full: `fillText('FALCON 9', 2048, 512)` with font 180. Measure may be ~2000, okay. Draw flag at 200 and 3700? But if text centered at 2048 width maybe 2000; flags at edges could overlap? Canvas wraps, at edge 0 and 4096. Could draw flag at 100 (width 400), and at 3500. Text centered at 2048. Good. But at u=0 seam, flag split? If flag near edge, ugly. Avoid edges: flags at 600 and 3000. Text at 1800 and 3600? Text width maybe >768 overflow. Use text small or split around. Maybe two texts: "FALCON 9" at 1800 center width 900, font 100; "SPACEX" at 3000 center font 120. Flags at 600, 3400. That's enough. Need visible lettering. Use ctx.font='900 140px sans-serif'; fillText with center. Could measure and scale down if >900.
Implement helper drawScaledText.

Lattice tower function:
```
function createLatticeTower(height:number, baseWidth:number, topWidth:number, color:number){ const group=new THREE.Group(); const mat=new THREE.MeshStandardMaterial({color, metalness:0.7, roughness:0.5}); const segments=Math.max(3,Math.floor(height/6)); const vGeo = new THREE.BoxGeometry(0.4, height,0.4); for four corners: pos x = (Math.sign(x)* (baseWidth + t*(topWidth-baseWidth))/2?) Need taper. For vertical beams, use Box with center? Box height cannot taper. Could use 4 vertical beams straight at base width? Lattice tower usually square straight. Use base width constant 6. Simpler: four vertical Box(0.5,H,0.5) at ±w/2,±w/2. Rings every seg: Box(w,0.25,0.25) four sides? Need create box geometries per ring. Diagonals: for each segment alternate diagonals. Could use cylinders? Many. Maybe rings only enough.
```
But creating 4 rings per segment = 4*15=60 boxes, okay. For four masts maybe too many; use simpler masts: cylinder with crossbars.
Tower function can be parameterized. Use same geometry instances? To reduce, create `const box = new THREE.BoxGeometry(1,1,1);` and scale each mesh. But each mesh separate. Or use InstancedMesh? Could but complex. 200 boxes ok.
Pseudo:
```
function addBeam(group, x1,y1,z1, x2,y2,z2, thickness){ const v=new THREE.Vector3(x2-x1,y2-y1,z2-z1); const len=v.length(); const mesh=new THREE.Mesh(new THREE.BoxGeometry(thickness,len,thickness), mat); mesh.position.set((x1+x2)/2,(y1+y2)/2,(z1+z2)/2); mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), v.normalize()); group.add(mesh); }
```
This creates diagonal beams too. For tower height H, square rings and diagonals:
```
function buildLattice(h, footprint){ const seg=Math.max(4, Math.floor(h/5)); for i 0..seg-1: y0=i*segH,y1=(i+1)*segH; for side: ring edges at y0,y1? Actually vertical corners added separately. rings: for each level i (0..seg): four horizontal beams connecting corners. diagonals: for each side of each segment alternate: add beam corner a y0 to opposite y1.
```
Add all beams. castShadow=true. Use geometry per beam? Could use shared material and BoxGeometry? If using addBeam with BoxGeometry each, many geometry. But okay? 100 towers? Four masts + tower; segments maybe 15, side diagonals 4, rings 4*16=64, vertical 4 => ~132 beams per tower; 5 towers 660 meshes. Maybe heavy but acceptable? Could reduce. Lightning masts simple: cylinder + a few crossbars. Launch tower more lattice. Use shared geometry? `const unit = new THREE.BoxGeometry(1,1,1);` for each beam scale. But each mesh shares geometry, good. Use helper:
```
const unitBox = new THREE.BoxGeometry(1,1,1);
function beam(p1,p2,thickness,mat){ const mesh=new THREE.Mesh(unitBox,mat); ... mesh.scale.set(thickness, len, thickness); mesh.quaternion... }
```
But diagonal orientation: local Y along beam, thickness x,z. Good.
For vertical corners, beam from base to top. For horizontal ring, beam between corners.
For masts: use cylinder and a couple rings.

Need shadows: `castShadow=true` for tower beams. receiveShadow maybe true.
Performance: 660 meshes with shadows okay maybe. Could reduce tower segments to 8. Lightning masts 4* simple.
Launch tower includes a vertical mast and arms. Use lattice function with height 85, footprint 8, segments=10. Diagonals 4*10=40, rings 4*11=44, verticals 4 =>88 beams. Lightning masts maybe cylinder only. Good.

Pad flame trench: Use boxes. Need dark material.
```
function createPad(){ const padMat = new THREE.MeshStandardMaterial({map:concreteTex, color:0xd8d8d4, roughness:0.9, metalness:0.05}); padMat.map.repeat.set(12,12); ... }
```
Trench material `new THREE.MeshStandardMaterial({color:0x222020, roughness:1})`.
Trench walls: around central hole 30x30 from y=-8 to 0. Use four boxes thickness 0.5. Trench floor y=-8. Flame deflection channels: long boxes to +x and -x width 14 length 120 from trench, floor y=-5, maybe with side walls. But pad slab boxes cover? Need hole in trench area only; channels extend outside pad? Pad slab from 80, channels from 15 to 120 outside. Use floor boxes y=-4? At ground level, if channels outside pad, they should be below ground, open? Ground plane y=0 covers. Could put channel floor y=-4 and walls; but if ground plane opaque, invisible except near pad? Need cut ground? We won't cut ground plane. Could make trench channels part of pad and ground around lower? Hmm. At low camera, trench mostly visible near pad. Steam spawn at ground level y=0.5 anyway. Visual trench under rocket through hole. Channels less important. Could include dark slanted walls in trench.

Ground plane land circle centered (-100000,0) radius 105000 with y=0.01? Pad boxes top y=0. To avoid z-fighting, land at y=-0.05 maybe? But camera on ground? Need pad and land at y=0. Land circle y=0; pad boxes top y=0.01? If pad receive shadows slightly above, ok. Use land y=-0.02? Shadows from objects onto land at y=0? If pad top y=0.02. Fine.
Land circle material map repeat: Because geometry radius huge, UVs 0..1 across circle, repeat 80 maybe. For pad not on land? yes.
But land circle at y=-0.02, pad boxes y=0 top; land below 2cm. At low camera looking horizon, land visible. Good.
Beach: CircleGeometry with sand material radius? Maybe add ring? Simpler no.
Ocean plane y=-1.0? If land y=-0.02, ocean lower. At coast, land covers up to circle edge; ocean beyond. If land circle edge at x=5000, beyond x>5000 ocean plane visible. Ocean at y=-1 gives a step down 1m, maybe acceptable as shoreline. Add a beach plane from x=4500 to 5500? Could create rectangle sand y=-0.01 width 200? But curved coast. Ignore.

Roads: boxes/planes near pad: two roads crossing at y=0.02 with asphalt map. Could add a ring around pad. Use `PlaneGeometry(400,10)` rotated, material asphalt. Not too important.
Buildings: `addBox(x,z,w,h,d,color, texture)` with low boxes, cast/receive shadow. Place around (x=-150,z=100), etc. Use concreteTex repeat.
Lightning masts: 4 cylinders height 75, radius .3, dark. Crossbars maybe few. Add at (±70,±70). Could use simple `CylinderGeometry(0.6,0.3,75,6)` with `MeshStandardMaterial({color:0x8a8a8a, metalness:.8, roughness:.5})`; add 4 horizontal rings? Maybe no.
Launch tower at x=-10? Rocket radius 2, tower adjacent not overlapping. Use lattice tower at x=-12, height 95, footprint 7. Add umbilical arms boxes extending toward rocket at y 30,50,70 length 10 thickness 1. Color gray.
Tower top maybe beacon.

Rocket model more:
```
const ROCKET_HEIGHT=70;
const ROCKET_RADIUS=1.85;
const rocket = new THREE.Group(); scene.add(rocket);
```
Materials:
```
const bodyTex = makeRocketTexture(); bodyTex.repeat.set(1,1);
const whiteMat = new THREE.MeshStandardMaterial({map:bodyTex, color:0xffffff, roughness:0.4, metalness:0.05});
const plainWhiteMat = new THREE.MeshStandardMaterial({color:0xf5f5f5, roughness:0.35, metalness:0.02});
const darkMat = new THREE.MeshStandardMaterial({color:0x151515, roughness:0.7, metalness:0.2});
const engineMat = new THREE.MeshStandardMaterial({color:0x333333, roughness:0.6, metalness:0.6});
const nozzleMat = new THREE.MeshStandardMaterial({color:0x777777, roughness:0.35, metalness:0.85});
```
Body cylinder height 40 radius 1.85 from y=-20 to 20. But total 70: engine base -35, body -23 to 23, fairing 23 to 35. Main body height 46 (from -23 to 23). Cylinder `CylinderGeometry(1.85,1.85,46,48)` position y=0? If center 0. OK. Body texture covers full 46. Engine section from -35 to -23 height 12: cylinder radius 2.0? Falcon 9 engine skirt slightly wider. Use radius 1.95, height 12, pos y=-29. Interstage darker band from -8 to -4? Place cylinder radius 1.88 height 4 pos y=-6. Another darker band at top of stage? Good. Fairing: cylinder radius 1.85 height 12 pos y=29. Nose ogive: CylinderGeometry(0.05,1.85,8,32) pos y=37? But top would 41? Let's adjust: Fairing from y=23 to 35. Use cylinder height 10 pos y=28 radius 1.85; nose cone height 2 pos y=34 radius1.85 to 0.1. Top y=35. Body from -31 to 23 height54 pos -4? Wait if fairing starts 23, body top 23, body bottom -31 (engine skirt starts? total height from -35 to 35 =70). Body cylinder height 54 center -4. Engine skirt -35 to -31 height4? Engine section usually -35 to -25. Let's set:
- engine skirt: cylinder radius 1.95, height 10, center y=-30 (top -25, bottom -35)
- body: cylinder radius 1.85, height 48, center y=-1 (top 23, bottom -25)
- interstage: cylinder radius 1.87, height 3, center y=5
- upper interstage? darker band at y=-10 maybe
- fairing cylinder: radius 1.85, height 9, center y=27.5 (top22? Actually top 32). Need top 35. Let's recalc total top: body top 23. Fairing cylinder height 10 center 28 top 33. Nose cone height 2 center 34 top35. Good.
Body bottom -25, engine top -25, bottom -35. Good.
Nozzles at y=-35 (bottom). 9 nozzles: center at (0,-34.5), ring radius 1.2? Falcon 9 9 engines radius ~1.1. Use 8 at radius 1.25, center one. ConeGeometry(radius 0.5, height 1.5, 16) rotate pi? Cone default tip +y, base -y? Actually CylinderGeometry with radiusTop=0, radiusBottom=0.5, height=1.5, position y=-34.25, orientation tip down? CylinderGeometry tip top +y if radiusTop 0. We need tip down: rotate X PI. Or use cone radiusBottom=0.5, height1.5, rotate X PI.
Nozzle group visible? Add.
Grid fins? Four small boxes near y=-22? Not necessary but nice: thin boxes 0.8x0.05x1.2.

Plume:
```
const plume = new THREE.Group(); plume.position.set(0,-35,0); rocket.add(plume);
const plumeCoreMat = new THREE.MeshBasicMaterial({color:new THREE.Color(3,2.5,1.2), blending:THREE.AdditiveBlending, transparent:true, opacity:0.95, depthWrite:false, toneMapped:false});
const plumeMidMat = color(1.6,0.7,0.2), opacity0.7;
const plumeOuterMat = color(0.8,0.25,0.05), opacity0.35;
const plumeCore = new THREE.Mesh(new THREE.ConeGeometry(0.8, 14, 24, 1, true), plumeCoreMat); plumeCore.rotation.x = Math.PI;? Cone tip? Need plume extends down along -y. ConeGeometry tip top, base bottom. If placed center -7, tip at 0? We want nozzle at top y=0, extends negative. A cone with tip at top, base at bottom? If ConeGeometry(radius, height) has tip at +y/2, base -y/2. We want top (nozzle) narrow? Actually plume narrows at nozzle then expands, so use cylinder? Better use CylinderGeometry(radiusTop=0.5, radiusBottom=2, height=30) to expand downward. Rotate? Cylinder along y, top +y, bottom -y. Place center y=-15, top y=0. Use open-ended maybe. Additive.
Core: radiusTop 0.4, bottom 1.2, height 12 center -6.
Mid: 1.0->2.5 height25 center -12.5.
Outer: 2.5->5 height45 center -22.5.
Use CylinderGeometry(..., ..., ..., ..., 1, true). Material double side? Use `side: THREE.DoubleSide`.
Mach diamonds: small spheres along core: `for i 0..4 sphere radius 0.4+i*0.15, additive yellow, y=-2-i*2`. Group scale with plume.
```
Plume scale: `plume.scale.set(1 + altitude/10000? , lengthScale, widthScale)` But plume group orientation local. Use separate meshes maybe scale y and x/z. If scale group uniform, width also. Need grow longer/wider. `lengthScale = (0.3 + 30/(altitude+1000)) * (0.5 + thrustRatio)`? At sea: altitude 0 => 30/1000=0.03 +0.3=0.33; at 10km 30/11000=0.0027? too small. Need inverse altitude: plume expands as air thins. Use `airDensity = Math.exp(-altitude/8500);` length = 15 + 120 / (airDensity + 0.1)? At sea airDensity~1 => 15+109=124 too large. Need sea plume maybe 20m, high 500m. Use `length = 12 + 150 * (1 - airDensity) + 1000/(altitude+500)?` Let's design: at alt 0: length 18. alt 5k: maybe 40. alt 30k: 300. alt 100k: 1000. Use `const t = clamp(altitude/100000,0,1); length = 12 + 1800*Math.pow(t,1.5);` width = 1 + 25*Math.pow(t,1.2). At sea length 12. But actual F9 plume at sea maybe 20m. Good. At 70km t=.7 length 1000. Might be huge but plausible. Camera close, plume may fill. Could cap at 2000. Use `const length = 12 + 1800 * Math.pow(Math.min(1, altitude/100000), 1.3); width = 1 + 20 * Math.pow(...);`.
Flicker: `const flicker = 0.9 + Math.sin(t*40)+Math.random*0.05`. Use `Math.sin(time*37)*0.03`. Set material opacity flicker, scale x/z by flicker.
Thrust ratio: before burn 1, after 0. At t<200 maybe thrust limited but ratio=1. After 0. Plume off. During first 0? Need at liftoff T>0.
PointLight intensity: `engineLight.intensity = thrust>0 ? 8000 * flicker : 0;` With physical lights, candela, illuminates 100m. Maybe 20000. Set distance 800.
Add engine hot glow sphere at nozzle: additive color (3,2.5,1) scale 1.5, bloom.

Smoke spawn coordinates: Use world positions, not attached to rocket? Steam should stay near pad, not move with rocket. It is world particle system. Spawn at pad trench world x=0,z=0,y=0. At liftoff rocket above. Use sim time. If rocket moves east, steam remains pad. Good.
Particle arrays type `Float32Array`. Need update attributes. Use a custom shader to allow per-particle size/alpha. We can use `THREE.PointsMaterial` with size and vertexColors? It doesn't support per-particle alpha except color. Could use vertexColors and opacity same. To fade, could set color brightness? Use white with vertexColors; alpha global. But individual fade needed. Use ShaderMaterial.
```
const smokeMat = new THREE.ShaderMaterial({
 uniforms: { uMap: {value: softTex}, uColor:{value:new THREE.Color(1,1,1)} },
 vertexShader: `attribute float aSize; attribute float aAlpha; varying float vAlpha; uniform float uHeight; void main(){ vAlpha=aAlpha; vec4 mv=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*mv; gl_PointSize = min(aSize * (uHeight / -mv.z), 900.0); }`,
 fragmentShader: `uniform sampler2D uMap; uniform vec3 uColor; varying float vAlpha; void main(){ vec4 tex=texture2D(uMap, gl_PointCoord); if(tex.a*vAlpha<0.01) discard; gl_FragColor=vec4(uColor, tex.a*vAlpha); }`,
 transparent:true, depthWrite:false, blending:THREE.NormalBlending, toneMapped:true
});
```
Need uniform `uHeight` set to renderer.domElement.height * pixelRatio? Actually gl_PointSize in device pixels, so use drawingBufferHeight. Set `smokeMat.uniforms.uHeight.value = renderer.domElement.height;` On resize. Since three uses framebuffer? `renderer.getDrawingBufferSize`. Simpler use window.innerHeight*pixelRatio. We'll set.
Soft particle canvas: radial gradient white to transparent, maybe soft edge. Use `createCanvasTexture`? It sets colorSpace SRGB. For alpha, maybe no. Use `THREE.CanvasTexture`.
Particle state arrays length. Update:
```
function updateSmoke(dt, alt, t, thrustOn){
 if(dt<=0) return;
 spawnRate = thrustOn ? Math.max(0, (2500 * (1-alt/500) + 400*(1-alt/20000)) ) : 0; clamp.
 spawnAcc += spawnRate*dt; while spawnAcc>=1 && active<SMOKE_COUNT spawn();
 for i... if life>0: life-=dt; age=life?; alpha=smoothstep(0,1,life/maxLife)*smoothstep(maxLife-1,maxLife? fade in) maybe fade in first 0.5s: `fade = smoothstep(0,1,life)*smoothstep(0,1,maxLife-age?)` Let age = maxLife-life; alpha = smoothstep(0,1,life) * smoothstep(0, 1.5, age);
 size = baseSize*(1+age*1.2);
 vy += buoyancy*dt*(0.2+age*0.5);
 if(py<2) vy = Math.max(vy,0); else add turbulence.
 vx *= Math.max(0,1-0.35*dt); vz *= same;
 px += vx*dt; py += vy*dt; pz += vz*dt;
 if life<0: alpha=0; active--? Need active count? Simpler loop all, life negative alpha 0.
```
Spawn initial:
- Choose channel: 0 +x, 1 -x, 2 +z, 3 -z? Requirement roll sideways out of trench along ground. Use exits along +x/-x. Maybe also z for spread.
```
const side = Math.random()<0.5 ? 1 : -1; px=side*(18+Math.random()*10); py=0.5+Math.random()*1.5; pz=(Math.random()-0.5)*22; vx=side*(12+Math.random()*18); vy=1+Math.random()*3; vz=(Math.random()-0.5)*8; maxLife=18+Math.random()*18; baseSize=20+Math.random()*55; life=maxLife;
```
Need initial ground roll: maybe `vy=-0.5` and buoyancy later. But if y starts 0.5 and vy positive, rises quickly. To roll along ground, keep y low: set `vy = -0.2`; update while age <2: if py<1, vy = Math.min(vy, 0.5)? Could add upward only after age>2. Let's implement buoyancy factor `buoy = Math.max(0, (age/maxLife) - 0.2) * 3.5; vy += buoy*dt;` initial vy=0.5, drag horizontal, so it rolls. Add clamp py>=0.3.
Need spawn more if rocket still on pad. `spawnRate = thrustOn ? 2000 + 3000*(1-alt/200) + ...` Could overflow. Limit to count. Use `Math.max(0, 3000 * Math.max(0, 1 - altitude/400) + 600 * Math.max(0, 1 - altitude/5000))`.
This creates many particles, but count 3500, life ~25 -> rate maybe 3000 fills in 1.2s. OK.
Need reset smoke: set all life=0 alpha=0 positions far? Could just alpha=0.

Trail points drift: In step, after advancing and before push:
```
const windX = Math.sin(simTime*0.05)*0.3; const windZ=Math.cos(simTime*0.03)*0.3; const factor = 0.5 + altitude/10000; for (const p of trail) { p.x += windX*dt*factor; p.z += windZ*dt*factor; }
```
But if we use trailVectors for line, need update vector positions to match. Could either after step, rebuild trailVectors from trail. In reset and step, after physics, update trailVectors: clear and copy? That is O(N). Fine. Then drift modifies trail. Simpler: step doesn't push trailVectors; render rebuild from trail each frame. Then no need parallel. But rebuilding 1200 points each frame fine. Use `trailLine.geometry.setFromPoints(trail.map(...))` and trailPoints. This avoids syncing. Trail object required. For trailPoints, create vectors in render.
But to reduce allocations, reuse arrays. We can implement function `updateTrailRender()`:
```
const pts: THREE.Vector3[] = [];
for i... { const p=trail[i]; pts.push(new THREE.Vector3(...)); if(i>0) mid... }
trailLine.geometry.setFromPoints(pts);
trailDots.geometry.setFromPoints(pts); // maybe same line points, not midpoints. Use separate.
```
Alloc per frame maybe okay (<1000). Strict TS ok. Or maintain `const tmpPoint = new THREE.Vector3()`. But setFromPoints copies. For midpoints, create new.
Need trail line visible if >1 point else geometry empty. `setFromPoints([])` ok? Maybe not, but ok.
Line material color 0xf5f8ff, transparent opacity 0.35. Points soft texture size 8 maybe, color white. Could set `trailDots.material.opacity = 0.7`. If trail long, points along segments not midpoints; maybe line enough. For contrail soft, points at each trail point with soft texture size maybe. Add midpoints for smoother. Use `trailPoints` with size maybe 5. Need sizeAttenuation? If camera close to rocket but trail far behind, sizeAtten true may become small. Use `PointsMaterial({map:softTex, size:10, sizeAttenuation:true, transparent:true, depthWrite:false, color:0xffffff, opacity:0.55})`. At high alt, contrail behind thousands km from camera? Actually trail points near current rocket close for recent segments, older far behind. Size attenuation makes old small. Good.
Maybe line linewidth not supported; but contrail points visible. Use both.

Aerial perspective: Land standard material with fog. Scene.fog: `new THREE.FogExp2(0xcfe0f0, 0.00002);` Update color/density with altitude: At low, horizon haze. As high, fog color transitions to black? But Earth shader has aerial. For ground local, if alt high ground faded. `scene.fog.density = Math.max(0.000005, 0.000025 * (1 - smoothstep(0,20000,alt)))`; color = mix(horizonColor, black, smoothstep(40000,80000,alt)). Need fog affects standard materials. Good.
Land texture should appear paler with fog. Ocean custom no fog? We can set `fog:false` and shader haze.

Sky uniform update with altitude and sun. Need skyRoot follows camera: `skyRoot.position.copy(camera.position);` Each frame after camera. Stars radius maybe 100000, same center. Earth not follow.
Sun direction in world. For sky shader, uniform `uSunDir`. For lighting, directional light position follow target. Sun light target maybe object in scene. Set target to `focusTarget` that lerps from pad to rocket. In update:
```
focus.lerp(follow ? center : pad, followMix)
sunLight.target.position.copy(focus); sunLight.position.copy(sunDir).multiplyScalar(3000).add(focus); sunLight.target.updateMatrixWorld();
```
Shadow camera fixed local around target. At high, target rocket, pad far below maybe no shadows; okay.

Camera and skyRoot order: In animate: step, state, update rocket group, update effects, update camera, update skyRoot, update lights, HUD, render.
Rocket group position/quaternion should be set using current physics. Need compute center vector. Use module variables. `updateRocketVisuals()` uses state.

Potential issue with rocket group local offset: Need quaternion based on pitch. If pitch = 0.5, quaternion rotates from +y to forward. `const forward = new THREE.Vector3(Math.sin(pitch), Math.cos(pitch), 0);` But if pitch > pi/2? no. Use `setFromUnitVectors(UP, forward)` when not parallel. For pitch=0, UP, works. Need store `tmpForward` to avoid alloc.

Camera local offset with quaternion:
```
const localOffset = new THREE.Vector3(45, -18, 60); // length 76.9
const offsetVec = localOffset.clone().applyQuaternion(rocketGroup.quaternion);
chasePos.copy(center).add(offsetVec);
```
Maybe offset should include forward direction? If local y negative means behind? Local y is rocket up (thrust). Negative y is below/back? At liftoff, camera below/behind? local y -18 -> y=35-18=17, z=60. Good. When pitch .5, rocket points east; local y rotated: offset y component = -18*(cos, -sin?) plus z. Camera maybe. Good.
Chase target: center plus velocity lead: `lead = new THREE.Vector3(vx, vy, 0).normalize?` If speed small, no lead. Use `const lead = Math.min(20, speed*0.004); target = center + forward*lead*0.5?` Actually looking at rocket with slight ahead in velocity. Use `target = center.clone().addScaledVector(velVec, Math.min(0.05, 1/(speed+1)))`. If speed 1000, lead 50; good. Clamp lead length to 80.
Pad camera target: `padTarget.set(0,40,0)` maybe follow tower. FollowMix based on `center.y > 90`? Use `smoothstep(80,130,center.y)`. At t=0 center 35 -> 0. At clear tower center maybe 105? tower 95, center alt? rocket base alt 70? center 70+35=105, mix near 1. Good.
Need low camera near pad looking up. Initial position set. But during first 8s rocket altitude small, center ~35-40, followMix 0. Camera lerp to padPos. Good.
If viewer resets, camera should reset? resetHandlers: set camera.position to initial, target initial, followMix 0. Need update? In reset visuals: `camera.position.copy(initialCamPos); cameraTarget.copy(initialCamTarget); skyRoot?` Could set after. Add reset handler.

Earth sphere update visible/fade:
```
const groundFade = 1 - smoothstep(1500, 12000, alt);
landMat.opacity = groundFade; landMat.transparent = groundFade < 0.99; landMat.depthWrite = groundFade > 0.5; landMesh.visible = groundFade > 0.01;
oceanMat.uniforms.uOpacity.value = groundFade; oceanMat.transparent = groundFade < 0.99; oceanMat.depthWrite = groundFade >0.5; oceanMesh.visible = groundFade>0.01;
earthMesh.visible = alt > 500; // but if ground opaque no see
// earth shader uAlt, maybe adjust aerial
```
But landMesh has cast? ground receive. If transparent and receiveShadow, shadows may be weird but okay.
If ground plane visible at low but earth visible, z: earth top y=0, land at y=-0.02, land is below earth? Wait earth sphere center (0,-R), top point at y=0 exactly. Land y=-0.02 is slightly below top, so at local center earth is 2cm above land? Actually earth surface near x=0: y = -sqrt(R^2-x^2)+R? At x=0 y=0. At x small drop ~0. So earth surface above land for x=0? Land at -0.02, earth at 0 at center, so earth above land! That would poke through pad/ground at low! Need place earth sphere top below land: center y=-(R+0.05)? Then top y=-0.05, below land y=0? Wait want earth top tangent at y=0 from below: center y=-R. At center top y=0. If land at 0, same. If land at -0.02, land below earth top by 0.02, so earth protrudes. Instead set land plane at y=0.05 and earth top y=0. Pad top y=0.1? But shadows? Let's set earth top at y=-0.5: center y=-(R+0.5). Land plane y=0.02 (2cm above earth top). Pad boxes top y=0.0? Need consistent. We can place earth center = -R - 0.5. Land y=-0.02? still below -0.5? Actually land y=0.02 > earth top -0.5. Good. Earth surface curves down from -0.5, below land. At x=10000 drop 7.8, earth y=-8.3, below. So land floats above earth, not visible at local. Good. Set land y=0.0 (pad y=0). Earth center y=-(R+0.2). Earth top y=-0.2, below land. At high altitude when land fades, earth appears. Good. Use land plane y=0.0, ocean y=-0.3 maybe? Earth top -0.2; ocean at -0.3 below earth? Ocean near local? Land edge at coast; ocean should be visible, not hidden by earth top. Earth top -0.2 below ocean? If ocean y=-0.1? Hmm. At coast, land circle ends at x=5000, y=0. Ocean plane y=-0.3. Earth at x=5000 drop 2m below top -0.2 -> y=-2.2, below ocean. Ocean visible. At high, ocean fades. Good. Use earth center y=-(R+0.2). Earth top -0.2. Land y=0.0. Ocean y=-0.1? At local ocean near coast could be above earth? Earth x=5000 -2.2, below. fine. Use ocean y=-0.1.

Earth shader color for top local: world x,z. At coast, x=5000. Use same. But at high altitude camera near rocket, earth surface below has y slightly negative due curvature; visible. The land/ocean blend at local matches ground. Good.

Sky black vs Earth: Earth shader needs lighting. If sun light directional but Earth shader custom not affected by scene lights. We compute sun lighting manually. Need also ambient and atmosphere. Use `uSunDir`. Good.

Need ensure custom earth material doesn't receive scene fog. Set `fog:false`.

Sky and Earth at high: At altitude 100km, ground planes faded, earth shader visible. Sky shader black with horizon blue. Stars visible. Camera chase sees Earth curve. Good.

Potential compile with custom shader strings: Need strict no type issues. Use `new THREE.ShaderMaterial({ ... })` types okay. Uniform values type any? ok.
Use `uniforms: { uMap: { value: smokeTex as any } }`.

Need `THREE.AdditiveBlending`, `THREE.DoubleSide`, etc.

Let's outline full code.

```
import * as THREE from 'three';
// @ts-ignore
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
// @ts-ignore
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
// @ts-ignore
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
// @ts-ignore
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

type RocketState ...
const ROCKET_HEIGHT=70; ...
// renderer, scene, camera, composer
const renderer = new THREE.WebGLRenderer({ antialias:true, logarithmicDepthBuffer:true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.9;
renderer.shadowMap.enabled = true; renderer.shadowMap.type=THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
const camera = ...;
// composer
const composer = new (EffectComposer as any)(renderer);
...
```
Potential: EffectComposer may need `import { OutputPass }`; If `OutputPass` type unknown, `typeof OutputPass !== 'undefined'`? With import static, it's defined if module. ok.

Resize:
```
function onResize(){ const w=window.innerWidth,h=window.innerHeight; camera.aspect=w/h; camera.updateProjectionMatrix(); renderer.setSize(w,h); composer.setSize(w,h); (bloomPass as any).setSize(w,h); smokeMat.uniforms.uHeight.value=renderer.domElement.height; }
```

Textures:
Need avoid using `getImageData` with tainted? no external. OK.
Potential performance: Pixel loops 512x512 fine, vegetation maybe 1024. Rocket 4096x1024 pixel loops? If using random text no loop. Concrete/ground loops. Use `Math.random`.

Implement `smoothstep` JS:
```
function smoothstep(a,b,x){ const t=Math.min(1,Math.max(0,(x-a)/(b-a))); return t*t*(3-2*t); }
```
But if b==a? no.

Rocket physics object:
```
let simTime=0, baseAlt=0, xPos=0, vx=0, vy=0, pitchRad=0, mass=M0, lastAccY=0;
let speedFixed: number | null = null;
const trail: TrailPoint[]=[];
function currentPlaybackSpeed(){ if(speedFixed!==null) return speedFixed; return simTime<10 ? 1 : 10; }
function currentMass(t){ if(t<0) return M0; if(t>=200) return MD; return M0 - (M0-MD)*(t/200); }
function pitchAt(t){ if(t<=10) return 0; const target=0.5*Math.min(1,(t-10)/140); return target; }
function step(dt:number){ if(rocketAPI.paused) return; const d=Math.max(0,dt); let remaining=d; while(remaining>1e-6){ const h=Math.min(0.02, remaining); const m=currentMass(simTime); const T = simTime < 200 ? Math.min(1.3*M0*G0, 3*m*G0) : 0; const targetPitch = pitchAt(simTime); if(targetPitch>pitchRad) pitchRad=targetPitch; const g=G0*Math.pow(R/(R+baseAlt),2); const ax = (T*Math.sin(pitchRad))/m; const ay = (T*Math.cos(pitchRad))/m - g; vx += ax*h; vy += ay*h; xPos += vx*h; baseAlt += vy*h; if(baseAlt < 0){ baseAlt=0; if(vy<0) vy=0; if(Math.abs(vx)>1) vx*=0.9? maybe set vx=0; } lastAccY=ay; simTime += h; remaining -= h; }
 // drift trail
 if(d>0){ const windX=Math.sin(simTime*0.05)*0.6; const windZ=Math.cos(simTime*0.03)*0.5; const factor=0.2+Math.min(2, baseAlt/10000); for(const p of trail){ p.x += windX*d*factor; p.z += windZ*d*factor; } }
 // push current center
 const cY = baseAlt + Math.cos(pitchRad)*(ROCKET_HEIGHT/2); const cX = xPos + Math.sin(pitchRad)*(ROCKET_HEIGHT/2); trail.push({x:cX,y:cY,z:0});
 }
```
Need pitch after burn maybe stays. If targetPitch > pitch, max. Good.
But mass during substep using simTime before increment. For t=199.99 mass near dry.
Thrust limited to 3*m*g0. At early, T constant. At t=200 zero. Good.
At reset, trail length 0, speedFixed null, simTime 0 etc. lastAcc=0.

`state()`:
```
function state(): RocketState { return { t:simTime, alt:baseAlt, vel:vy, acc:lastAccY, pitch:pitchRad, speed:Math.hypot(vx,vy) } }
```
Should speed field playback speed or total speed? Ambiguous. The API field `speed` at bottom likely playback speed? It says "state(): { t, alt, vel, acc, pitch, speed }" after bullet "Playback speed ... state().speed returns current value". So `speed` is playback speed, not rocket speed! Good catch. It lists speed after playback. Need state().speed return playback speed, not rocket speed. But we need total rocket speed for camera/HUD. We can compute in render separately. So state.speed = currentPlaybackSpeed(). Good. But HUD wants velocity; use vel? The bullet: "vel (m/s)" and "speed". Playback speed separate. So state.speed is playback speed. Need not use for rocket velocity. We'll define state speed as playback. For HUD velocity, we need actual speed. Could return maybe `vel`? It says vel vertical velocity? Maybe HUD velocity should be total? We can compute from internals. Maybe include internal `totalSpeed()` function. State's `vel` might be vertical velocity, but HUD can show total? Requirement overlay velocity. It says state has speed (playback), but mission data (altitude, velocity). Velocity could be total. Need expose maybe internal or use vel? To avoid ambiguity, state.vel could be total speed? But they specifically have `speed` for playback, so `vel` can be total velocity magnitude? They list `vel (m/s), acc (net vertical acceleration, m/s^2), pitch (rad), speed`. It may expect `vel` as speed? Hmm. But they say speed is playback; so `vel` might be velocity magnitude? Actually "vel (m/s), ... speed" weird. Could be `vel` = total speed, `speed` = playback speed. Let's set `vel = Math.hypot(vx,vy)` to use for HUD. But then vertical velocity lost. Camera can use vx,vy internal. `acc` net vertical. Good. But earlier I thought vel vertical; better make vel magnitude. Then `state().speed` playback. In HUD velocity use st.vel. For camera lead use internal. Good. Need maybe test expects vel vertical? Hard. The text: "vertical and horizontal acceleration ... state(): { t, alt (m), vel (m/s), acc (net vertical acceleration, m/s^2), pitch (rad), speed }" It doesn't specify vertical velocity. Could be total velocity. Use total.
Thus state speed playback.
Add function `getTotalSpeed()` returns Math.hypot(vx,vy).

Reset handlers:
```
const resetHandlers: Array<()=>void> = [];
function resetRocket(){ simTime=0; baseAlt=0; xPos=0; vx=0; vy=0; pitchRad=0; mass=M0; lastAccY=0; speedFixed=null; trail.length=0; updateButtonState(); resetHandlers.forEach(f=>f()); }
const rocketAPI: RocketAPI = { reset: resetRocket, step, state, trail, paused:false };
(window as any).__rocket = rocketAPI;
```
But `step` uses `rocketAPI.paused`, defined later. Use function `step` referencing `rocketAPI` variable before initialization? In TS, let/const temporal dead zone? If function called after defined. We can define `let paused=false;` separate, rocketAPI.paused. Simpler:
```
let paused = false;
function step(dt){ if(paused) return; ... }
function reset(){ paused=false? requirement reset clears speed only? Could reset paused? It says reset time0 trail etc; not mention paused. Maybe keep paused? But viewer may reset while paused? Probably unpause? Could set paused=false. But test may set paused true and reset? Not. Keep paused false? We can set paused false to be safe.
const rocketAPI = { reset, step, state, trail, paused:false }
```
But updating `rocketAPI.paused` should affect step. If step uses `rocketAPI.paused`, ok after defined. Use `let paused` and object `get paused(){return paused;}`? Interface boolean. Simpler object property direct and step checks `if (rocketAPI.paused) return;` Since rocketAPI defined before step? We can declare `const rocketAPI: RocketAPI = { reset, step, state, trail, paused:false };` where `step` function declared later with `if (rocketAPI.paused)`. But in function declaration, `rocketAPI` hoisted? const in TDZ but called after initialization. OK.
Reset: `rocketAPI.paused = false;` maybe.

Update visuals function:
```
function rocketCenter(out: THREE.Vector3){ out.set(xPos + Math.sin(pitchRad)*35, baseAlt + Math.cos(pitchRad)*35, 0); return out; }
function updateRocketGroup(){ rocketCenter(centerVec); rocket.position.copy(centerVec); tmpForward.set(Math.sin(pitchRad), Math.cos(pitchRad), 0).normalize(); if (tmpForward.distanceTo(THREE.Object3D.DEFAULT_UP)<1e-5) tmpForward.copy(THREE.Object3D.DEFAULT_UP)? Actually THREE.Object3D.DEFAULT_UP? Use module const UP = new THREE.Vector3(0,1,0); rocket.quaternion.setFromUnitVectors(UP, tmpForward); }
```
If forward nearly UP, set identity to avoid NaN. `setFromUnitVectors` handles same? It does if dot ~ -1 etc, for same returns identity. ok.

Thrust on: `const thrustOn = simTime < 200;` In render.

Effects reset handlers:
- smoke reset: set all alpha=0, life=0.
- trail line/dots geometry reset: `trailLine.geometry.setFromPoints([])`? Maybe need `trailLine.visible=false`. On reset set visible false, update.
- camera reset: position/target initial.
- maybe time? smoke clock? We'll use separate.

HUD code before animate. Need active button styling.
```
let activeSpeedBtn: HTMLButtonElement|null=null;
function setViewerSpeed(s:number){ speedFixed=s; updateButtons(); }
```
If reset, speedFixed=null; update buttons none active.
Button labels `1×`, `10×`, `30×`. `auto` not active.
Key handler: if e.key==='1' etc. Also maybe `e.key==='p'`. For pause, toggles `rocketAPI.paused`. If paused, render loop not step, but camera/effects freeze? Use simDelta=0. Buttons update.

Sky star opacity:
```
starMat.opacity = smoothstep(70000, 100000, alt);
// Also maybe size? Use size 2.5.
starMat.visible = alt>70000;
```
If points renderOrder before Earth but depthTest false. If starMat.visible false, okay.
Need if using PointsMaterial `toneMapped: false`? Set `toneMapped=false` and color white. Stars in space should be bright but not too bloomed. Could use 1.0. Bloom threshold maybe 0.85; stars at 1 may bloom slightly, nice.

Sky material update:
```
skyMat.uniforms.uAlt.value=alt; skyMat.uniforms.uSunDir.value.copy(sunDir); skyMat.uniforms.uTime.value=clock.getElapsedTime();
starMat.uniforms? PointsMaterial opacity.
starRoot.position.copy(camera.position);
skyMesh.position.copy(camera.position);? If skyMesh child of skyRoot, skyRoot.position camera.
```
Sky sphere side BackSide. Since renderOrder -1000, material depthTest false. Need maybe `material.fog=false`.

Earth material uniforms update: `uSunDir`, `uTime`, `uAlt`. Maybe `uSkyColor` from sky horizon. Use fixed.

Scene fog update:
```
if(scene.fog instanceof THREE.FogExp2){ const f=scene.fog as THREE.FogExp2; const alt01=smoothstep(0,50000,alt); f.color.lerpColors(new THREE.Color(0xd8e6f0), new THREE.Color(0x000000), smoothstep(30000,80000,alt)); f.density = 0.00003 * (1 - smoothstep(1000,20000,alt)) + 0.000005; }
```
At low 3e-5 visibility ~30km. At high 5e-6.

Land material fog? Standard true. If fog density changes.

Now code structure with variable declarations order. Need avoid using functions before creation? TS ok function declarations hoisted. We can define helper functions at top, but THREE types available. Need canvas before renderer? ok.

Let's write detailed functions.

Texture functions code:
```
function createCanvas(w,h){...}
function canvasTexture(w,h,draw, wrap=true){...}
function drawFlag(ctx,x,y,w,h){...}
```
In flag, need stars: 50 stars small, just dots. Use 9x5 grid? Simple.

Rocket texture:
```
const rocketTexture = canvasTexture(4096,1024,(ctx,w,h)=>{ ctx.fillStyle='#fbfbfb'; ctx.fillRect(0,0,w,h); ctx.strokeStyle='rgba(0,0,0,0.08)'; for x 0..w step512 line; for y 0..h step512 line;
 drawFlag(ctx, 400, 430, 480, 280);
 drawFlag(ctx, 3100, 430, 480, 280);
 ctx.fillStyle='#080808'; ctx.textAlign='center'; ctx.textBaseline='middle'; ctx.font='900 220px sans-serif';
 // scale text? draw text at center x=2200, maybe overflow; use measureText, scale.
 const text='FALCON 9'; let font=220; let m=ctx.measureText(text).width; let scale=1; const maxWidth=1200; if(m>maxWidth) scale=maxWidth/m; ctx.save(); ctx.translate(2200,480); ctx.scale(scale,scale); ctx.fillText(text,0,0); ctx.restore();
 ctx.font='700 160px sans-serif'; ctx.save(); ctx.translate(2200,760); ctx.scale(scale2,scale2); ctx.fillText('SPACEX',0,0); ctx.restore();
});
```
Need measureText uses current font. For SPACEX scale.
Set `rocketTexture.repeat.set(1,1)`, no tiling. ColorSpace SRGB. Use for body. If body cylinder wraps, top bottom may stretch; okay.

Ground texture:
```
const vegetationTex = canvasTexture(1024,1024,(ctx,w,h)=>{ const img=ctx.createImageData(w,h); for... val=... img.data[idx]=r; ...; ctx.putImageData; // add roads? no.});
```
Need color values 0-255. For scrub, base: r=55+noise*50, g=80+noise*60, b=30+noise*30. Occasional patches tan: if noise>0.75, r=130,g=110,b=70. Speckle: if Math.random()<0.003, dark.
Concrete tex: 512. Road tex 512 asphalt.
Soft particle tex: radial gradient, `colorSpace = THREE.NoColorSpace`? CanvasTexture default linear? For alpha, okay. Set `tex.colorSpace = THREE.NoColorSpace`? If white radial, no. We can leave SRGB; color white unaffected. But alpha from gradient. Use `THREE.CanvasTexture`.

Earth canvas? Not needed (shader).

Tower material and beams:
```
const beamGeo = new THREE.BoxGeometry(1,1,1);
function addBeam(group, p1, p2, thickness, mat){ const dir=p2.clone().sub(p1); const len=dir.length(); if(len<1e-5) return; const mesh=new THREE.Mesh(beamGeo, mat); mesh.scale.set(thickness, len, thickness); mesh.position.copy(p1).addScaledVector(dir,0.5); const q=new THREE.Quaternion(); q.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize()); mesh.quaternion.copy(q); mesh.castShadow=true; mesh.receiveShadow=true; group.add(mesh); }
```
Need `dir.normalize()` mutates; store normalized before. `dir.normalize()` returns vector. ok.
Build tower:
```
function buildLatticeTower(height:number, half:number){ const group=new THREE.Group(); const mat=new THREE.MeshStandardMaterial({color:0x8f9092, metalness:0.65, roughness:0.5}); const segments=Math.max(4, Math.round(height/7)); const segH=height/segments; const corners=[[-half,-half],[half,-half],[half,half],[-half,half]]; for i=0..segments-1? vertical beams: for corners addBeam(0,y0,0?); Actually vertical beam from bottom to top. Add vertical for each corner.
 // rings at levels 0..segments: y = i*segH; for edge j 0..3 addBeam corners[j] to corners[(j+1)%4] at y.
 // diagonals: for side 0..3, if (i+side)%2==0 addBeam corner1 y0 to corner2 y1 else opposite? Use two diagonals? Simpler one per side per segment.
 for i 0..segments-1: y0,y1; for side 0..3: a=corners[side], b=corners[(side+1)%4]; if(i%2==0) addBeam(a,y0,b,y1) else addBeam(b,y0,a,y1)
 return group; }
```
Vertical beams: addBeam(new Vector3(cx,0,cz), new Vector3(cx,height,cz),0.5,mat).
Launch tower at x=-11.5: group.position.set(-11,0,0). Add umbilical arms: boxes extending +x: `const arm = new THREE.Mesh(new THREE.BoxGeometry(8,0.8,1.2), towerMat); arm.position.set(-7?);` If tower at -11, arm from -11 to -3, center -7. At y 30/55/80. `arm.castShadow=true`.
Lightning masts:
```
function buildMast(height:number){ group with cylinder radius 0.4 top/bottom 0.7? Use CylinderGeometry(0.25,0.5,height,6), position y=height/2. Add 3 cross beams: for h levels, BoxGeometry(3,0.1,0.1). }
```
Place at (±60,±60) height 70.
Pad:
```
const padGroup=new THREE.Group(); scene.add(padGroup);
const padSlabMat = new THREE.MeshStandardMaterial({map:concreteTex, color:0xd6d6d2, roughness:0.92, metalness:0.05}); padSlabMat.map?.repeat.set(8,8);
function addPadBox(x,z,w,d,h=2,y=-1){ const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d), padSlabMat); m.position.set(x,y,z); m.receiveShadow=true; m.castShadow=false; padGroup.add(m); }
// slabs around hole: left x=-47.5,z=0,w=65,d=160; right x=47.5; front x=0,z=-47.5,w=30,d=65; back z=47.5.
```
Wait front/back widths: x -15..15 width 30. left/right depths full 160. This leaves hole 30x30.
Trench walls: material dark. `addTrench(x,z,w,d,h)` around hole: west wall at x=-15, w=0.5, d=30, y=-4; east x=15; south z=-15 w=30,d=0.5; north z=15. floor `Box(30,1,30) y=-8`. Add slope? not.
Channels: maybe dark boxes from trench to +x/-x at y=-3, below ground? Pad top y=0, ground plane y=0. If channel below ground invisible outside pad. Not important.
Need pad top exactly y=0: boxes height 2 center y=-1.
Pad texture repeat maybe on each box; Box UV 0..1 per face, repeat 8 yields small tiles. OK.
Beacon red sphere top tower? Add `MeshBasicMaterial color red` at top.

Roads:
```
const roadMat = new THREE.MeshStandardMaterial({map:roadTex, roughness:0.9}); roadTex repeat? For each plane set map cloned? Canvas texture repeat can be cloned: `const roadMap = roadTex.clone(); roadMap.needsUpdate=true; roadMap.repeat.set(20,1);`.
function addRoad(w,d,x,z,rotY=0){ plane rotated, position y=0.02; }
addRoad(600,12, -30,0,0); addRoad(12,600,0,-30? etc).```
But roadTex clone? `roadTex.clone()` returns texture, repeat independent. ok.
Buildings:
```
function addBuilding(x,z,w,h,d){ const mat = new THREE.MeshStandardMaterial({map:concreteTex.clone(), roughness:0.8}); mat.map.repeat.set(w/10,d/10); ... }
```
Creating clone for each maybe ok. Or same map. Use concreteTex. But repeat per mesh not possible unless material per mesh. Few buildings, ok.
Place at (-180,120,30,10,20), (-180,-90,...), (-220,0...), ( -50, -220). Ensure not in ocean +x. Buildings west.
Low buildings near launch control maybe.

Ocean material shader:
```
const oceanMat = new THREE.ShaderMaterial({
 transparent:true,
 uniforms:{ uTime:{value:0}, uSunDir:{value:sunDir.clone()}, uOpacity:{value:1}, uHorizon:{value:new THREE.Color(0.78,0.87,0.95)} },
 vertexShader:`varying vec3 vWorldPos; void main(){ vec4 wp=modelMatrix*vec4(position,1.0); vWorldPos=wp.xyz; gl_Position=projectionMatrix*viewMatrix*wp; }`,
 fragmentShader:`uniform float uTime; uniform vec3 uSunDir; uniform float uOpacity; uniform vec3 uHorizon; varying vec3 vWorldPos;
 void main(){ if(uOpacity<0.01) discard; vec3 viewDir=normalize(cameraPosition-vWorldPos); float dist=distance(cameraPosition,vWorldPos); vec3 base=mix(vec3(0.03,0.15,0.32), vec3(0.12,0.32,0.45), smoothstep(0.,1., sin(vWorldPos.x*0.001+uTime*0.2)*0.5+0.5)); float fres=pow(1.0-max(dot(viewDir,vec3(0.,1.,0.)),0.0),3.0); base=mix(base,uHorizon,clamp(fres*0.7 + dist/50000.,0.,1.)); float sun= pow(max(dot(normalize(reflect(-viewDir, vec3(0.,1.,0.))), uSunDir),0.0), 50.0)*0.5; base+=vec3(1.0,0.9,0.7)*sun; gl_FragColor=vec4(base, uOpacity); }`
});
```
Need `uSunDir` normalize. `uHorizon` update with altitude? Set uniform color.

Earth shader material:
```
const earthMat = new THREE.ShaderMaterial({
 side: THREE.FrontSide,
 uniforms:{ uSunDir:{value:sunDir.clone()}, uTime:{value:0}, uAlt:{value:0} },
 vertexShader: `varying vec3 vWorldPos; varying vec3 vNormal; void main(){ vWorldPos=(modelMatrix*vec4(position,1.0)).xyz; vNormal=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*vec4(vWorldPos,1.0); }`,
 fragmentShader: `uniform vec3 uSunDir; uniform float uAlt; ... hash, noise, fbm ... void main(){ vec3 n=normalize(vNormal); vec3 p=vWorldPos - vec3(0.0, -6371000.0, 0.0); // world center offset; but earth center at -(R+0.2), so adjust to center? Use p=vWorldPos - vec3(0.0, -6371000.0,0). Top at 0.2? maybe.
 float scale=0.00005; float coast = p.x - (5000.0 + 2500.0*sin(p.z*0.000015) + 1000.0*noise(p.z*0.00002));
 float landMask = smoothstep(0.0, 800.0, -coast); // land if coast<0
 float n=fbm(p.xy? p.xz*0.00003); land color mix green/tan; ocean color mix blue.
 vec3 col = mix(ocean, land, landMask);
 float ndl=max(dot(n,uSunDir),0.0); vec3 light=col*(ndl*1.3+0.12);
 vec3 view=normalize(vWorldPos-cameraPosition); float rim=pow(1.0-max(dot(n, view),0.0),4.0);
 light=mix(light, vec3(0.25,0.45,0.75), rim*0.55);
 // distance haze: float dist=distance(vWorldPos,cameraPosition); float haze=clamp(1.0-exp(-dist/500000.0),0.,1.); light=mix(light, vec3(0.5,0.65,0.85), haze*0.35);
 gl_FragColor=vec4(light,1.0); }`
});
```
Need noise in GLSL defined before use. Use p.xz. For high altitude, p.xz in meters. `fbm(p.xz*0.00001)` yields continents. But coast line from p.x gives straight-ish. Land near pad: at p.x=0 coast positive? `coast = x -5000 + ...`, for x=0 negative -> land. x=6000 ocean. Good. For far away, noise makes continents.
Need Earth sphere model matrix: position y=-(R+0.2). In fragment offset to center? Use `p = vWorldPos - vec3(0.0, -6371000.0, 0.0);` But actual center y=-(R+0.2), top y=-0.2. Using offset R gives top y=0.2? Actually world point top y=-0.2; subtract (0,-R,0) => y=-0.2+R? Wait center for top? Let `localTop = vWorldPos - vec3(0,0,0)`? We just need x,z. p.y not used. Use `p = vWorldPos;` x,z enough. Coast based on world x,z. At local pad x=0,z=0. Good. No need center. For high altitude x,z correspond. Use p=vWorldPos.
But sphere world x,z at top small. OK.
Need normal for lighting. Since earth sphere not rotated, normal good. At top normal (0,1,0). Sun direction dot.

Stars geometry:
```
const starCount=2500;
const starPos=new Float32Array(starCount*3);
for i: const u=Math.random(); v=Math.random(); theta=2pi*u; phi=Math.acos(2v-1); r=90000; x=r*Math.sin(phi)*Math.cos(theta); y=r*Math.cos(phi); z=r*Math.sin(phi)*Math.sin(theta); positions.
starGeo.setAttribute('position', new THREE.BufferAttribute(starPos,3));
starMat=new THREE.PointsMaterial({ size:2.2, sizeAttenuation:false, transparent:true, opacity:0, depthTest:false, depthWrite:false, color:0xffffff, toneMapped:false, fog:false });
stars=new THREE.Points(starGeo, starMat); stars.renderOrder=-900; skyRoot.add(stars);
```
Maybe stars near horizon not visible? OK.

Sky shader final: Need use `vDir = normalize(position)` because sphere centered local. But if sphere mesh scaled? radius 100000. vDir = normalize(position). Uniform alt.
```
uniform float uAlt; uniform vec3 uSunDir; uniform float uTime;
varying vec3 vDir;
void main(){ vec3 dir=normalize(vDir); float alt=uAlt; float y=dir.y;
vec3 horizonLow=vec3(0.72,0.82,0.92); vec3 zenithLow=vec3(0.18,0.43,0.78);
float t=smoothstep(-0.08,0.45,y);
vec3 low=mix(horizonLow, zenithLow, t);
float alt01=clamp(alt/100000.0,0.0,1.0);
vec3 horizonHigh=vec3(0.22,0.42,0.72); vec3 zenithHigh=vec3(0.002,0.004,0.012);
vec3 high=mix(horizonHigh, zenithHigh, smoothstep(0.02,0.35,y));
float upDark=smoothstep(0.35,1.0,y)*smoothstep(55000.0,95000.0,alt);
vec3 sky=mix(low, high, smoothstep(40000.0,90000.0,alt));
// add sun glow, stronger at low and horizon haze
float s=max(dot(dir, normalize(uSunDir)),0.0);
float glow=pow(s,10.0)*0.45 + pow(s,80.0)*1.2;
float horizon=exp(-abs(y)*5.0);
glow *= mix(1.0, 0.35, smoothstep(60000.0,100000.0,alt));
sky += vec3(1.0,0.85,0.6)*glow*(0.35+0.85*horizon);
// below horizon slightly darker
sky *= mix(1.0, 0.65, smoothstep(0.0,-0.25,y));
// make very black at zenith space but leave thin horizon line
sky *= mix(1.0, 0.0, smoothstep(0.22,0.9,y)*smoothstep(75000.0,105000.0,alt));
// ensure horizon line remains above 100
float horizonLine=exp(-abs(y)*18.0)*smoothstep(80000.0,100000.0,alt)*0.18;
sky += vec3(0.2,0.45,0.8)*horizonLine;
gl_FragColor=vec4(sky,1.0);
}
```
Potential issue `smoothstep(55000,95000,alt)` with alt float. ok.
Need `material.toneMapped` maybe true. If values >1 for sun glow, bloom.

But if sky output black at zenith and stars depthTest false render before Earth. Good.

Postprocessing with bloom threshold: sky sun glow HDR? If material toneMapped true, values maybe tone mapped before bloom? In RenderPass with composer, renderer tone mapping applied? If tone mapping enabled, output is LDR before bloom, limiting. To make bloom pick bright flame, perhaps disable renderer tone mapping and let OutputPass tone map after bloom? In examples, they set renderer.toneMapping and outputPass; but bloom uses HDR render targets if `composer.renderTarget` halfFloat? Need `composer = new EffectComposer(renderer, renderTarget?)` to HDR? By default maybe HalfFloat? Not sure. To ensure bloom, we can set `renderer.toneMapping = THREE.NoToneMapping` and after composer add OutputPass? But requirement ACES tone mapping. If OutputPass applies tone mapping, set `composer.outputPass.toneMapping = THREE.ACESFilmicToneMapping`? Need know. Simpler: keep `renderer.toneMapping = ACESFilmicToneMapping`; flame material `toneMapped=false` with color >1? But if renderer tone mapping disabled in shaders for toneMapped false? In postprocessing, RenderPass renders with renderer.toneMapping but materials with toneMapped false are not tone mapped, so HDR values remain. Bloom can pick. OutputPass tone maps final? If OutputPass also tone maps, it may tone map all? Not sure. We can set renderer.toneMapping ACES, add OutputPass. Flame toneMapped false and bloom picks. Materials with toneMapped false but color >1 in LDR target? If render target format default RGBA8, >1 clipped before bloom? EffectComposer default target type may be HalfFloat if WebGL2? It might use HalfFloatType. Good.
Need maybe set `composer.renderTarget1.type = THREE.HalfFloatType`? But private. We can construct render target:
```
const rt = new THREE.WebGLRenderTarget(window.innerWidth, window.innerHeight, { type: THREE.HalfFloatType, colorSpace: THREE.SRGBColorSpace? });
const composer = new EffectComposer(renderer, rt);
```
But if using OutputPass, render target linear? In newer, EffectComposer default uses HalfFloat? To be safe, create HalfFloat with `colorSpace: THREE.NoColorSpace`? We can set `renderer.outputColorSpace` but composer render target color space linear. In examples: `const renderTarget = new THREE.WebGLRenderTarget(width,height, { type: THREE.HalfFloatType });` and output pass handles sRGB. Use.
Need import EffectComposer. Use `const rt = new THREE.WebGLRenderTarget(w,h,{ type: THREE.HalfFloatType }); const composer = new (EffectComposer as any)(renderer, rt);` But if older EffectComposer signature? ok. `WebGLRenderTargetOptions` type accepts colorSpace? We won't set. On resize, composer.setSize updates.
BloomPass constructor: `new UnrealBloomPass(new THREE.Vector2(w,h), strength, radius, threshold)`.
If OutputPass exists, add. If not, final? Maybe renderer toneMapping applies? If OutputPass absent, could set `renderer.toneMapping` and last pass render? But no. We'll assume.
Need after composer render, no renderer.render. __ready after first composer.render.

However, `EffectComposer` types if @ts-ignore? ok.

`WebGLRenderTarget` with HalfFloat may not support in some contexts? Most. If not, default. Could skip custom RT for simplicity. But to bloom HDR, use.

Strict TS for custom RT options: `type: THREE.HalfFloatType` ok. If type requires `colorSpace`? not.

Potential issue `THREE.WebGLRenderTarget` width/height should be integer; window.innerWidth. ok.

Animation loop:
```
const clock = new THREE.Clock();
let firstFrame=true;
function animate(){ const deltaReal=Math.min(clock.getDelta(),0.1); const before=rocketAPI.state?; const speed=currentPlaybackSpeed(); if(!rocketAPI.paused){ const dt=Math.min(deltaReal,1/30)*speed; rocketAPI.step(dt); } const st=rocketAPI.state(); const actualSpeed=st.speed; const rocketSpeed=Math.hypot(vx,vy); updateVisuals(deltaReal, st, rocketSpeed); if(firstFrame){ (window as any).__ready=true; firstFrame=false; } composer.render(); }
renderer.setAnimationLoop(animate);
```
Need `updateVisuals` uses deltaReal and maybe simDelta for smoke. SimDelta from step? We can compute before step: `const simDelta = !rocketAPI.paused ? Math.min(deltaReal,1/30)*speed : 0;`. Use in update. But step changes simTime; effects update after step uses simDelta.
Update rocket group from internals. Use st for alt/pitch but use internals for vx,vy. Good.
`const alt = baseAlt; const pitch = pitchRad;`

Update plume:
```
function updatePlume(simDelta, realTime, alt, thrustOn){ if(thrustOn){ const tAlt=clamp(alt/100000,0,1); const len=12+1800*Math.pow(tAlt,1.3); const wid=1+18*Math.pow(tAlt,1.2); const flicker=0.93+0.07*Math.sin(realTime*47.0)+0.03*Math.sin(realTime*111.0); const thrustFactor=simTime<200?1:0; plume.visible=true; plumeGroup.scale.set(wid*flicker, len/12? , wid*flicker); // But meshes built with base heights. We can scale group: base length 1? We can create meshes normalized length=1 and set scale.y=len. Better. }
```
Maybe create plume meshes with height 1 and scale. For cylinder, height=1, center -0.5, radius bottom? Scaling y changes length but radii? For radius expansion independent, scaling x/z. But bottom radius fixed, scaling y only length, okay. Use normalized plume group:
- core cylinder radius top0.4 bottom1.2 height1 center -0.5. Scale y=length, x/z=width. But bottom radius becomes width*1.2, good. Top radius width*0.4.
- mid height1 radius 1.0/2.4, scale y=length*1.7? Better group scale y=length, x/z=width for all. Different meshes have base heights 0.4,0.8,1.0. Scale group. `plumeGroup.scale.set(width*flicker, length*flickerLen, width*flicker);` Then core length=12*lenScale etc. Simpler set group scale y = lengthScale, where lengthScale = len/12; base core length12? Let's define plume base core length 15. `lengthScale = (12 + 1800*pow(t,1.3))/15`. Width scale.
But if scale group, nozzles attached? plume group at base local y=0, extends local -y, good.
- Mach diamonds group scale too? It will scale with plume, maybe fine. But diamonds may become too big. Keep separate or child with scale? Could child.
- opacity flicker: `plumeCoreMat.opacity = (0.85 + 0.15*flicker) * (1-0.4*tAlt)?` At high plume thinner but visible. Keep near 1. Outer opacity lower.
Engine light: `engineLight.intensity = thrustOn ? 25000 * flicker * (1+alt/5000?) : 0;` If light distance fixed, as rocket high maybe no pad. But near rocket maybe. Set distance 3000. Intensity physical candela: 25000 enough? Could be too bright. Tune 8000.
Glow sphere at nozzle scale: `glowMesh.scale.set(1.5*width*flicker, 1.5, 1.5*width*flicker);` visible.
When burn off: plume.visible=false; engineLight.intensity=0; glow visible false. Maybe residual glow? no.

Update smoke with `simDelta, simTime, baseAlt, thrustOn`. Use `realTime` for turbulence maybe simTime.
Need if simDelta=0 no update.
```
function updateSmoke(dt){ if(dt<=0) return; ... positionsAttr.needsUpdate=true; sizeAttr.needsUpdate=true; alphaAttr.needsUpdate=true; }
```
Use arrays as `Float32Array`. Particle state:
```
const smokeCount=3000;
const smokeLife = new Float32Array(smokeCount); // current life
const smokeMax = new Float32Array(smokeCount);
const smokeVx = new Float32Array(smokeCount); ...
const smokeBase = new Float32Array(smokeCount);
let smokePos = new Float32Array(smokeCount*3);
let smokeSize = new Float32Array(smokeCount);
let smokeAlpha = new Float32Array(smokeCount);
```
All initially life=0, alpha=0, size=0.
Reset: fill life/alpha/size 0.
Spawn function: if `smokeLife[i] > 0` continue; set arrays. Need find active. Simpler in spawn loop scan from `smokeScan` circular until count. Use:
```
function spawnSmoke(){ for(let k=0;k<smokeCount;k++){ const i=(smokeScan+k)%smokeCount; if(smokeLife[i]<=0){ smokeScan=(i+1)%smokeCount; ... return; } } }
```
Spawn rate: if thrustOn and alt < 10000 maybe. `let rate = thrustOn ? (3500 * Math.max(0, 1 - alt/400) + 700 * Math.max(0, 1 - alt/5000) + 80 * Math.max(0, 1 - alt/30000)) : 0;` Add base to make steam as rocket lifts? At alt 1000, rate ~1400? Good. `spawnAcc += rate*dt; while(spawnAcc>=1){ spawn; spawnAcc--; }`
Update loop: age = max - life? Need arrays: life decreases. `const age = smokeMax[i] - smokeLife[i];`
Buoyancy: `const buoy = age / smokeMax[i] > 0.25 ? 3.5 : 0.4; smokeVy[i] += buoy*dt;` Initial vy=1.5. Horizontal drag `smokeVx[i] *= Math.max(0,1-0.5*dt)` but at dt large (x30 sim 1s) may clamp. Use `const drag = Math.max(0, Math.exp(-0.45*dt));` `smokeVx*=drag`. Turbulence: `smokeVx[i] += Math.sin((realTime+i)*0.7)*0.3*dt;` But realTime sim.
If py < 1 and age < max*0.4: maybe set vy = Math.min(vy, 0.5) to keep low? Add `if (smokePos[idx+1] < 1.5) smokeVy[i] = Math.max(0, Math.min(smokeVy[i], 1.0));` else allow.
Alpha: fade in first 0.8s, fade out life: `const fadeIn=Math.min(1, age/0.8); const fadeOut=Math.min(1, smokeLife[i]/2.5); alpha=fadeIn*fadeOut*0.7;`
Size: base grows: `size = base*(0.6+age*1.2);` cap maybe 180.
If life<=0 alpha=0 size=0.

Contrail trail update: If trail.length <2, hide line/dots. Else update geometry.
```
function updateTrailRender(){ if(trail.length<2){ trailLine.visible=false; trailDots.visible=false; return; } const pts: THREE.Vector3[]=[]; for i=0..trail.length-1 { const p=trail[i]; const v=new THREE.Vector3(p.x,p.y,p.z); pts.push(v); if(i>0){ const q=trail[i-1]; pts.push(new THREE.Vector3((p.x+q.x)*0.5, (p.y+q.y)*0.5, (p.z+q.z)*0.5)); } } trailLine.geometry.dispose(); trailLine.geometry = new THREE.BufferGeometry().setFromPoints(pts); trailDots.geometry.dispose(); trailDots.geometry = new THREE.BufferGeometry().setFromPoints(pts); trailLine.visible=true; trailDots.visible=true; }
```
Dispose every frame may cause overhead. Could update attribute. But fine for 1200. To reduce, if trail.length unchanged? It changes. We can use `const pos = new Float32Array(pts.length*3)` fill. But setFromPoints simpler. Need strict: geometry type. For line: `const geo = new THREE.BufferGeometry(); geo.setFromPoints(trailVectors)` returns BufferGeometry. We'll allocate.
Maybe allocate many vectors each frame could GC. But flight short. OK.
Need trail material update color based altitude? White. Points material soft tex.

Camera update:
```
const initialCamPos = new THREE.Vector3(-85, 14, -125);
const initialCamTarget = new THREE.Vector3(0,42,0);
const camTarget = new THREE.Vector3(0,42,0);
const desiredPos = new THREE.Vector3(); const desiredTarget = new THREE.Vector3(); const center = new THREE.Vector3(); const tmpVec = new THREE.Vector3(); const velVec = new THREE.Vector3(vx,vy,0);
function updateCamera(deltaReal, rocketSpeed){ rocketCenter(center); const followMix = smoothstep(80,130, center.y); // if simTime<2? maybe 0
 const localOffset = new THREE.Vector3(45, -18, 62); // maybe length 79
 tmpVec.copy(localOffset).applyQuaternion(rocket.quaternion);
 const chasePos = tmpVec.add(center);
 tmpVec.set(vx,vy,0); tmpVec.normalize(); const lead = Math.min(45, rocketSpeed*0.015); desiredTarget.copy(center).addScaledVector(tmpVec, lead);
 const padPos=initialCamPos; padTarget=initialCamTarget;
 desiredPos.copy(padPos).lerp(chasePos, followMix);
 desiredTarget.copy(initialCamTarget).lerp(desiredTarget, followMix); // but desiredTarget currently used? Need temp.
```
Need careful not mutate desiredTarget before lerp. Use `const chaseTarget = new THREE.Vector3()` reused. Code:
```
const chaseTarget = center.clone().addScaledVector(velTmp.normalize(), lead);
desiredTarget.copy(initialCamTarget).lerp(chaseTarget, followMix);
desiredPos.copy(initialCamPos).lerp(chasePos, followMix);
```
Then smooth:
```
const posAlpha=1-Math.exp(-2.5*deltaReal); camera.position.lerp(desiredPos,posAlpha);
camTarget.lerp(desiredTarget, 1-Math.exp(-3*deltaReal));
// clamp camera y above ground near pad? if altitude low: camera.position.y = Math.max(1, camera.position.y); But if chase high no.
if (baseAlt < 100 && camera.position.y < 1) camera.position.y=1;
camera.lookAt(camTarget);
```
Need distance within 100 during follow. At followMix=1, pos = center+offset length ~79, but desiredTarget center + lead; camera distance to target maybe sqrt(offset^2 + lead^2 - ...). If lead 45, distance could >100? The requirement "viewer travels with it, close to the rocket (within about 100 m)" means camera to rocket center <100. We ensure offset length <90. Look target can be ahead not camera distance to target. Camera to rocket center = length offset ~79. Good.
During transition, lerp to padPos maybe distance to rocket >100 but not chasing. After followMix near 1, <100.
If rocket pitch, offset length same after rotation. Good.
Maybe local offset `new THREE.Vector3(38, -12, 68)` length 78. Need see plume below and coast? Plume below local -y. Camera offset y -12 behind/below, plume may be between. Could choose offset `(50, 5, 65)` above/behind to see plume? At liftoff, camera low looking up: low pad camera handles. Once follow, offset y +5 (slightly above center) length ~78, local z 65 side. Plume below visible. Use localOffset `(45, 5, 60)` length 75. At liftoff transition center y 100, camera y 105, looking at rocket/plume? Might be too high but okay. Maybe y -5 to see horizon? Let's choose `(48, -5, 62)`. length 76.8. Good.
Pad initial target: looking up at rocket; camera y14, target y45.

Sky and lights update:
```
skyRoot.position.copy(camera.position);
skyMat.uniforms.uAlt.value=baseAlt; skyMat.uniforms.uSunDir.value.copy(sunDir); skyMat.uniforms.uTime.value=simTime; // maybe real?
starMat.opacity = smoothstep(70000,100000,baseAlt); starMat.visible = baseAlt>65000;
sunLight.target.position.copy(focusTarget); sunLight.position.copy(sunDir).multiplyScalar(4000).add(focusTarget); focusTarget lerp to follow center? use followMix.
```
Focus: `focusTarget.lerp(center, followMix)` if follow? Need from pad. Use `padFocus = new THREE.Vector3(0,30,0)`. `focusTmp.copy(padFocus).lerp(center, followMix); focusTarget.lerp(focusTmp, 1-exp(-3*deltaReal));` Light target follow smooth.
Shadow camera size maybe adjust with follow? If target rocket high, shadow size around rocket; if pad, size covers tower/pad. Use fixed `shadow.camera.left=-250,right=250,top=300,bottom=-100,near=1,far=3000`. When target rocket, ground far below, shadow of rocket maybe on? Not needed. If follow high and rocket in shadow camera but ground not, okay. If target pad at low, rocket at center height, shadow camera top/bottom covers. `bottom=-100` relative light orientation? Shadow camera oriented with light, not world. Hard. Use left/right/top/bottom 300, far 2000. Should capture pad.
Need `sunLight.shadow.camera.updateProjectionMatrix()` if changed? Fixed.

Scene fog update as above.

Earth/ground fade:
```
const groundFade = 1 - smoothstep(1200, 12000, baseAlt);
if(landMat){ landMat.opacity=groundFade; landMat.transparent=groundFade<0.999; landMat.depthWrite=groundFade>0.5; landMesh.visible=groundFade>0.01; }
oceanMat.uniforms.uOpacity.value=groundFade; oceanMesh.visible=groundFade>0.01;
oceanMat.transparent=groundFade<0.999; // shader discard handles? If transparent false but opacity <1? We'll set.
oceanMat.depthWrite=groundFade>0.5;
earthMesh.visible = baseAlt > 600;
earthMat.uniforms.uAlt.value=baseAlt;
oceanMat.uniforms.uTime.value=simTime; earthMat.uniforms.uTime.value=simTime;
```
Need landMat clone? If land circle material shared with buildings? No. Use separate `landMat`. Concrete pad not fade. At high, pad small but opaque; may appear. We should fade pad and buildings too? At high, pad tiny, but could be visible white dot. Not bad. But if ground faded, pad might float. Could include pad in ground fade? But pad shadows low. Simpler not. At 100km pad subpixel. OK.
Roads/buildings maybe opaque but small; fade all local? Could group localGroup and set visible false when groundFade<0.01? But pad/tower details needed only low. Set `localGroup.visible = groundFade > 0.01;` Then all ground details gone at high. Good. Add localGroup containing pad, tower, roads, buildings, masts? But rocket not. Steam separate world. At groundFade<0.01, localGroup hidden. At mid, still visible? groundFade 0.01 at >12000, so hidden when ground invisible. Good.
But if localGroup visible false at high, shadows? none. At low visible. Land circle and ocean maybe outside localGroup? Could include them? If include land in localGroup, fade with visible. But need fade opacity smooth. We'll make `groundGroup` for land/ocean with opacity; `padGroup` and local structures fade too? If group visible false after fade, okay. Set padGroup visible = groundFade > 0.01; buildings etc. Use `localGroup.visible = groundFade > 0.01;`
However at alt 5000 groundFade maybe 0.6, localGroup visible and opacity 0.6. Good.
Need groundGroup material transparent.

Need reset handler to restore localGroup.visible true? At t0 alt0 groundFade1. update sets.

HUD update:
```
function updateHUD(st, rocketSpeed){ missionDiv.textContent = `T+${st.t.toFixed(1)}s   ALT ${(baseAlt/1000).toFixed(1)} km   V ${rocketSpeed.toFixed(0)} m/s   ACC ${st.acc.toFixed(1)}   PITCH ${(st.pitch*57.3).toFixed(1)}°`; speedDiv.textContent = `SPEED x${st.speed.toFixed(0)} ${speedFixed===null?'AUTO':''}`; }
```
Buttons active: `if(speedFixed===1) class active`. CSS `.btn.active{background:#3cf;color:#000}`. Can't set class in css? Add style text. Use inline style update.

Potential compile: CSS string with template literal. ok.

Need ensure no external fonts. Use system sans-serif, monospace.

Test exposure: __scene, __camera, __renderer, __ready, __rocket. Assign after creation. `__ready` after first render. Ensure first frame: in animate after composer.render set ready. If composer.render throws? no.

Potential issue with `renderer.setAnimationLoop` and `clock.getDelta()` if first delta 0? OK.

Now, let's consider TypeScript strict for addon imports with @ts-ignore. Example:
```
// @ts-ignore
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
```
If module not found, identifier type any. If found, type correct. We use `new (EffectComposer as any)(...)`. Need `typeof OutputPass !== 'undefined'`? If import found but type maybe. `typeof` ok. But if module not found and @ts-ignore, identifier any; typeof allowed. If at runtime module missing static import throws. Assume.
Need `RenderPass` etc types any. Use `(RenderPass as any)`. But if import types are classes, `as any` ok.
Need not add `@ts-expect-error`? `@ts-ignore` safer.

`THREE.WebGLRenderTarget` constructor with options object: strict might require type `WebGLRenderTargetOptions`. `{ type: THREE.HalfFloatType }` ok.

Shader strings: need avoid using reserved word `varying` etc. ok. GLSL: no `uHeight` used? We pass. In smoke fragment, `discard` if alpha low. Use `texture2D` for WebGL1? Three shaders use GLSL ES 3? For ShaderMaterial, texture2D ok? In WebGL2, `texture2D` supported via compatibility? Three may inject. Safer use `texture2D`. ok.
Custom sky uses `cameraPosition` built-in? We need in earth and ocean fragment, three provides `cameraPosition` if using ShaderMaterial? Yes. In vertex for ocean we don't use modelView? Use modelMatrix/viewMatrix/projectionMatrix built-ins. Need no `#include`. ok.
In sky vertex, use `position` builtin. In shader `vWorldPos` not needed? Use vDir.
Smoke shader: attribute `position` builtin, `modelViewMatrix`, `projectionMatrix`. uniform `uHeight`. Good.

Potential GLSL error: In ocean shader, `smoothstep(0.,1., sin(...) *0.5+0.5)` uses `.` float ok. `clamp(fres*0.7 + dist/50000.,0.,1.)` ok.
Earth shader: Need define `hash`, `noise`, `fbm`. In GLSL, function order before use. Implement:
```
float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float noise(vec2 p){ vec2 i=floor(p); vec2 f=fract(p); float a=hash(i); float b=hash(i+vec2(1.0,0.0)); float c=hash(i+vec2(0.0,1.0)); float d=hash(i+vec2(1.0,1.0)); vec2 u=f*f*(3.0-2.0*f); return mix(mix(a,b,u.x), mix(c,d,u.x), u.y); }
float fbm(vec2 p){ float v=0.0; float a=0.5; for(int i=0;i<5;i++){ v+=a*noise(p); p*=2.02; a*=0.5; } return v; }
```
In fragment, for loops constant i. ok. Use `vNormal` varying. Need `cameraPosition` built-in in fragment. ok.
Potential issue earth shader lighting in space: Ambient 0.12 may make night side gray. OK. Sun direction from sunDir; if sun below horizon, dark. At low, ground custom? Earth not visible.

Need ensure skyRoot doesn't cast/receive shadows. `skyRoot.traverse(o=>{o.castShadow=false; o.receiveShadow=false;});` maybe.

Potential issue with shadows from rocket and tower: Meshes castShadow. For lattice tower many beams cast. Good. Rocket cast. No plume additive no shadow.

Need renderer physically correct? Modern three `renderer.useLegacyLights` deprecated? If exists false by default. We can skip.

Now code exact. Need keep final only code block.

Let's think about potential runtime errors due to texture repeat on cloned materials. For land circle, `landTex.repeat.set(80,80)` and wrap. Circle geometry UV: center 0.5, edge radius. Repeat 80 gives tile. Good.
For land material `MeshStandardMaterial({map:landTex, roughness:1, metalness:0})`. Color maybe slightly. `landTex.colorSpace` already SRGB. Good.

Road texture: Need clone for repeat. Simpler: `const roadMat = new THREE.MeshStandardMaterial({ map: roadTex.clone(), roughness:0.95 }); roadMat.map!.repeat.set(20,1); roadMat.map!.needsUpdate=true;` But one road with orientation different needs repeat. Create function `addRoad(width,length,x,z,rot)` clones.
```
function addRoad(w,l,x,z,rotY){ const mat=new THREE.MeshStandardMaterial({roughness:0.9}); const tex=roadTex.clone(); tex.needsUpdate=true; tex.repeat.set(Math.max(1,l/20), Math.max(1,w/20)); mat.map=tex; const geo=new THREE.PlaneGeometry(l,w); const mesh=new THREE.Mesh(geo,mat); mesh.rotation.set(-Math.PI/2,0,rotY); mesh.position.set(x,0.02,z); mesh.receiveShadow=true; localGroup.add(mesh); }
```
RoadTex is CanvasTexture clone with same canvas. ok.
Concrete material clone for buildings? Could just use same with repeat but UV scale on boxes default; no repeat. For building boxes size maybe use same `padSlabMat`? But repeat 8. Maybe okay. Use `const buildingMat = new THREE.MeshStandardMaterial({map:concreteTex.clone(), color:0xbcbcbc, roughness:0.9}); buildingMat.map!.repeat.set(2,2);`
Need `concreteTex` used for pad; if repeat set, clone independent? Yes, CanvasTexture clone copies? It shares image but repeat separate.

Pad boxes share padSlabMat, with map repeat set. Box UVs 0-1 per face, repeat 8 gives 8 tiles across 65m? 8 per 65 = 8m tile, okay.

Tower material no map.

Masts: Cylinder with castShadow.

Now potential issue with land circle huge and texture repeat 80: due linear filtering maybe pixelated but okay. Could set `landTex.anisotropy = 4;` `renderer.capabilities.getMaxAnisotropy` maybe before? Set 4.

Now check flight visual: Camera chase distance <100. At high, localOffset rotates with rocket. But plume extends down local -y; if camera offset local z 60,y -5, plume is below/behind? Plume from base local y=-35 extends negative y, camera at local y=-5, plume in front? Looking at center, plume below center and maybe visible. Good. As pitch tilts, plume opposite forward, camera sees side.

Contrail: Since trail points in world, rocket moves; contrail behind. Points white. With bloom maybe.

Steam: Normal blending depthWrite false; sorted maybe behind rocket? Since world group at origin, transparent points sorted by depth? Points with depthWrite false, depthTest true. They may be hidden by land plane? Spawn at y=0.5 above land y=0, ok. Rocket opaque, transparent points after. Good.
Need smoke material `depthTest` true default. It will be occluded by tower/pad. OK.

Point light flicker and shadows? Point light shadows off.

Bloom threshold and flame: plume core material toneMapped false, color (3,2.5,1.2). In render target HalfFloat, bloom picks. But if `toneMapped:false` with OutputPass? OutputPass tone maps after bloom. Good.
Need set material `toneMapped: false` for sun glow, engine glow, maybe stars? Set for plume, glow, sun? Sky material default toneMapped true; sun glow values maybe >1 but tone mapped before bloom? If sky shader material toneMapped true, output tone mapped? But in postprocessing, RenderPass may render with tone mapping? If material.toneMapped true, three applies tone mapping in fragment if renderer.toneMapping not NoToneMapping. But OutputPass also? Could double. Need know. Better set renderer.toneMapping = NoToneMapping and handle ACES in OutputPass? How to configure OutputPass? There is `outputPass.toneMapping = THREE.ACESFilmicToneMapping`? In OutputPass class, it may have `toneMapping` property? I think yes? Actually OutputPass constructor takes `toneMapping`? Let's recall three r160: `class OutputPass extends Pass { constructor() { super(); ... } render(...) { this.uniforms.toneMappingExposure.value = renderer.toneMappingExposure; ... } }` It reads `renderer.toneMapping`? Hmm. There is also `ShaderPass` with GammaCorrection. In examples, they do:
```
renderer.toneMapping = ACESFilmicToneMapping;
composer.addPass(new RenderPass(scene,camera));
composer.addPass(new UnrealBloomPass(...));
composer.addPass(new OutputPass());
```
If material toneMapped false, it remains linear? Wait material toneMapped flag controls renderer's built-in tone mapping if rendering directly. When rendering to a render target with toneMapping enabled, materials are tone mapped? I think yes unless toneMapped false. Then bloom receives tone mapped colors for toneMapped true, but bloom threshold expects HDR? UnrealBloomPass examples use `strength`, threshold, and they set `renderer.toneMapping = ReinhardToneMapping` before? In webgl_postprocessing_unreal_bloom, they set `renderer.toneMapping = ReinhardToneMapping` and use bloom with HDR scene. They use `bloomPass.strength`, etc. Maybe render target HDR but tone mapping applied after all? Actually RenderPass uses `renderer.render(scene, camera, renderTarget)`. If renderTarget is not null, tone mapping is applied? I think tone mapping is output color space processing for final target only? In WebGLRenderer, if render target is not current? It may skip tone mapping when rendering to render target unless target has colorSpace? There is `renderer.toneMapping` applied to output regardless. But postprocessing examples often set toneMapping on OutputPass and disable on renderer? Let's search memory: In three examples, `OutputPass` applies tone mapping and color space, and `renderer.toneMapping` is set to `NoToneMapping`? Wait examples: `renderer.toneMapping = ACESFilmicToneMapping; renderer.toneMappingExposure = ...; composer = ...; composer.addPass(outputPass);` I have seen both. Maybe OutputPass uses `renderer.toneMapping` if no override.
To avoid double, set `renderer.toneMapping = THREE.NoToneMapping`, add OutputPass, and if outputPass has `toneMapping` set to ACES. But if OutputPass doesn't apply ACES, final no tone map. Requirement ACES. We can set both? Hmm.
Alternative: no OutputPass, use renderer.toneMapping ACES. Bloom after tone map may still okay. Flame color toneMapped false >1 but target LDR? If no HDR RT, clipped. Use HDR RT. But tone mapping? Need not perfect. Let's use common approach: `renderer.toneMapping = THREE.ACESFilmicToneMapping;` and OutputPass. If double, maybe okay? OutputPass might only handle encoding not tone if renderer already tone mapped? Need maybe not.
Maybe set materials toneMapped false for bright things, and leave sky tone mapped. Bloom threshold 0.9. If flame toneMapped false and HDR RT, bloom sees HDR. Sky toneMapped to 0-1, no bloom except sun? Maybe fine. Engine glow toneMapped false. Good.
If OutputPass tone maps again, toneMapped false? OutputPass applies to entire image, so ACES applied final. If renderer already applied, double. But maybe RenderPass disables tone mapping when rendering to target? Not sure. If double, image washed/dark? Could set `renderer.toneMapping = THREE.NoToneMapping` and `outputPass.toneMapping = ACES` if property. Let's attempt robust:
```
renderer.toneMapping = THREE.NoToneMapping;
const outputPass = new (OutputPass as any)();
if ('toneMapping' in outputPass) { outputPass.toneMapping = THREE.ACESFilmicToneMapping; } else { renderer.toneMapping = THREE.ACESFilmicToneMapping; }
composer.addPass(outputPass);
```
But if outputPass doesn't have toneMapping, no ACES. Could set renderer ACES as fallback. If outputPass has property, set and keep NoToneMapping. If double? If outputPass has property but still respects renderer? Unclear. Hmm.
Maybe use `renderer.toneMapping = THREE.ACESFilmicToneMapping` and do not add OutputPass? But then final render target to screen with bloom pass might need output color space? UnrealBloomPass has renderToScreen? Last pass does. Could skip OutputPass for compatibility. If no OutputPass, color space might be linear? Renderer outputColorSpace maybe applied in final pass? In postprocessing, last pass `renderToScreen` true, it may not apply output color space? In modern three, `OutputPass` needed. We'll include.
Maybe examples use renderer.toneMapping with OutputPass; trust. Keep simple: `renderer.toneMapping=ACES`, add OutputPass. Set bright materials toneMapped false? If OutputPass tone maps final, toneMapped false in RenderPass? If RenderPass applies tone mapping to toneMapped true, output already tone mapped, OutputPass may tone map again. To avoid double, set renderer.toneMapping = NoToneMapping and OutputPass toneMapping ACES if possible. But if not, no ACES? Let's inspect memory of OutputPass code: It has `toneMapping` getter? Actually `Pass` doesn't. In three r166, `OutputPass` has:
```
const OutputShader = { ... toneMapping: NoToneMapping ... }
class OutputPass extends Pass { constructor(){ ... this.toneMapping = NoToneMapping; } render(...) { material.uniforms.toneMappingExposure.value = renderer.toneMappingExposure; this.uniforms.toneMapping.value = renderer.toneMapping; ... } }
```
So it uses renderer.toneMapping. It doesn't have own override. So keep renderer.toneMapping ACES. Materials with toneMapped false are not tone mapped in scene, OutputPass tone maps all. If RenderPass rendering to render target does renderer apply tone mapping? It might apply only when material.toneMapped true. If true, RenderPass tone maps; OutputPass maps again. So set all scene materials `toneMapped = false`? But physically based materials? Tone mapping desired. If we set `toneMapped=false` globally? `THREE.MeshStandardMaterial` has toneMapped property default true. We can after creating scene traverse all materials set toneMapped=false, and let OutputPass apply ACES. That avoids double. But then during direct renderer no; composer final OutputPass tone maps. Good. Need set after scene complete: `scene.traverse(o => { const m = (o as THREE.Mesh).material; if (m) { if (Array.isArray(m)) m.forEach(mm=>(mm as any).toneMapped=false); else (m as any).toneMapped=false; } });` Also PointsMaterial. But ShaderMaterial toneMapped property default false? We set? It exists. Set all to false. Then OutputPass applies ACES. This is robust. Bright materials >1 preserved in HDR target. Good.
If OutputPass uses renderer.toneMapping, set ACES. Good.
Do this after all objects added. Need `__ready` after first render.

Potential issue with fog when toneMapped false? no.

HDR render target: `new THREE.WebGLRenderTarget(w,h,{ type: THREE.HalfFloatType })`. OutputPass will convert to sRGB. Good.

Set renderer.outputColorSpace SRGB.

Now, if all materials toneMapped=false, the RenderPass output linear? It might still apply color space conversion when rendering to render target? Render target colorSpace default NoColorSpace? Three's target default colorSpace linear? If `outputColorSpace` not applied to target? I think target colorSpace default NoColorSpace, linear. Good.

Need ensure ShaderMaterials have `toneMapped=false`; after traverse includes.

BloomPass threshold maybe 0.8. With OutputPass ACES, threshold in linear. Flame color 3. Sky maybe <1. Good.

Now, strict types: traversing material with `Array.isArray(material)` works? Material union. Use any cast.

Let's code. Need keep code concise but complete. Oververbosity final code huge. Need ensure no syntax errors.

Detailed code:

```
const sunDir = new THREE.Vector3(0.55,0.45,-0.25).normalize();
```
Maybe sun should be east behind ocean? Camera looking east from west, sun east? `sunDir` direction from origin to sun. For lighting, light position target + sunDir*... If sunDir x positive, east; shadows toward west. Good.
Sky sun glow when looking toward +x. Camera looking east, sun behind pad? Could be nice. If sun too high. Use `normalize(0.45,0.35,0.4?)` Actually camera initial z negative looking +x? If camera at (-85,14,-125), direction to pad (85,-,-?); mostly +x and +z? z=-125 to 0 -> +z. Sun east south? Use `sunDir = (0.6,0.45,0.2).normalize()` behind pad east/north? Camera sees sun glow ahead. ok.

Need ocean behind pad? If ocean +x, sun +x, nice hazy sun over ocean.

Rocket pitch toward +x (east) into ocean. Good.

Buildings west land.

Now exact functions.

`makeCanvas` uses `document` available.

`canvasTexture` draw may throw. Use `if (!ctx) throw new Error('2D context unavailable');`.

Need `THREE.CanvasTexture` after `document.createElement` before renderer? ok.

Let's write sky material code carefully:
```
const skyMat = new THREE.ShaderMaterial({
 uniforms:{ uAlt:{value:0}, uSunDir:{value:sunDir.clone()}, uTime:{value:0} },
 vertexShader: `
   varying vec3 vDir;
   void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
 fragmentShader: `
   varying vec3 vDir;
   uniform float uAlt; uniform vec3 uSunDir; uniform float uTime;
   void main(){ vec3 dir = normalize(vDir); float alt = uAlt; float y=dir.y;
     vec3 horizonLow = vec3(0.72,0.82,0.92); vec3 zenithLow=vec3(0.18,0.43,0.78);
     vec3 low = mix(horizonLow, zenithLow, smoothstep(-0.12,0.55,y));
     vec3 horizonHigh=vec3(0.18,0.38,0.72); vec3 zenithHigh=vec3(0.0015,0.004,0.014);
     vec3 high = mix(horizonHigh, zenithHigh, smoothstep(0.03,0.4,y));
     vec3 sky = mix(low, high, smoothstep(35000.0,85000.0,alt));
     vec3 sd=normalize(uSunDir); float sun=max(dot(dir,sd),0.0);
     float horizon = exp(-abs(y)*6.0);
     float glow = pow(sun,9.0)*0.4 + pow(sun,90.0)*1.4;
     glow *= (0.55 + 0.75*horizon) * mix(1.0,0.35,smoothstep(65000.0,100000.0,alt));
     sky += vec3(1.0,0.85,0.6)*glow;
     sky *= mix(1.0,0.7,smoothstep(0.0,-0.3,y));
     float black = smoothstep(72000.0,102000.0,alt) * smoothstep(0.22,0.85,y);
     sky *= 1.0 - black;
     float line = exp(-abs(y)*18.0)*smoothstep(80000.0,102000.0,alt)*0.22;
     sky += vec3(0.18,0.42,0.78)*line;
     gl_FragColor=vec4(max(sky,vec3(0.0)),1.0);
   }`,
 side: THREE.BackSide, depthTest:false, depthWrite:false, transparent:false
});
```
If sky black with stars depth false, okay.

Ocean shader uses `uHorizon` uniform. Need update color with altitude? Maybe in update set `oceanMat.uniforms.uHorizon.value.copy(fogColor)`? But fogColor variable. Could update sky horizon. Simpler fixed pale blue; fade out before high.

Fog color variable:
```
const fogColor = new THREE.Color(0xd8e6f0); scene.fog = new THREE.FogExp2(fogColor, 0.00003);
```
Update `fogColor.lerpColors(...)` then `scene.fog.color.copy(fogColor)`. Need `scene.fog as THREE.FogExp2` type.
```
const fog = new THREE.FogExp2(0xd8e6f0, 0.00003); scene.fog=fog;
```
Update fog:
```
fog.color.setRGB(0.85,0.90,0.95).lerp(new THREE.Color(0,0,0), smoothstep(35000,85000,alt));
fog.density = 0.000035 * (1 - smoothstep(1000,18000,alt)) + 0.000004;
oceanMat.uniforms.uHorizon.value.copy(fog.color);
```
Set fog color each frame. Use `fog.color.setRGB` linear? Colors with SRGB? In three, Color.setRGB expects linear? With color management, setHex. Use `fog.color.copy(lowFog).lerp(black, t)`. `const lowFog = new THREE.Color(0xd8e6f0); const black = new THREE.Color(0x000000);`. Good.

Land material: if fog color black high, ground faded.

Now Earth material code compile: `float landMask = smoothstep(-200.0, 800.0, -coast);` If coast negative, -coast positive. ok. Need `vec2 pp = p.xz * 0.00003;` But p is vec3. ok.
`vec3 land = mix(vec3(0.18,0.28,0.12), vec3(0.55,0.48,0.30), fbm(pp*4.0));` `float waterN = noise(p.xz*0.0002); vec3 ocean=mix(vec3(0.02,0.09,0.2), vec3(0.07,0.23,0.38), waterN);` `float clouds = smoothstep(0.62,0.82, fbm(p.xz*0.00006 + uTime*0.00001)); col = mix(col, vec3(0.95,0.96,0.98), clouds*0.45);` Nice. Clouds move slowly with uTime (sim seconds) small.
At high, clouds maybe. Good.
`float sunTerm = max(dot(n,uSunDir),0.0); vec3 outColor = col*(sunTerm*1.4+0.12);` Night ambient 0.12.
Add rim atmosphere.
Distance haze: `float dist=distance(vWorldPos, cameraPosition); float aerial = clamp(1.0 - exp(-dist/200000.0),0.0,1.0); outColor=mix(outColor, vec3(0.45,0.62,0.82), aerial*0.25);` At high dist large, aerial saturate 0.25 mix; maybe not too pale. For space, Earth horizon atmospheric rim via rim.
Need `if (uAlt > 12000?)`? Earth visible only alt>600; no uniform needed.

Star opacity with PointsMaterial color maybe `toneMapped=false`. If all materials toneMapped false traversed. Good.

Smoke shader: `gl_PointSize = min(aSize * (uHeight / max(1.0, -mv.z)), 1000.0);` If -mv.z negative? use `max(1.0, -mv.z)`.
Fragment: `gl_FragColor = vec4(uColor, tex.a * vAlpha);` If normal blending, alpha from radial. Soft particle radial gradient has alpha decreasing. Color white. Maybe multiply by `vec3(1.0,1.0,1.0)*vAlpha`? ok.
Need point size device pixels: `uHeight = renderer.getDrawingBufferSize(tmp2).y?` `renderer.getDrawingBufferSize` expects Vector2. We can use `renderer.domElement.height * renderer.getPixelRatio?` Actually canvas height already device pixel height after setSize with pixelRatio? In three, renderer.setSize sets canvas width/height multiplied by pixelRatio. So domElement.height is device pixels. Use `renderer.domElement.height`.
Set smoke uniform initially after renderer created.

Smoke particle update uses `smokeSizeAttr`, `smokeAlphaAttr` attributes. Need geometry `geometry.setAttribute('position', new THREE.BufferAttribute(smokePositions,3).setUsage(THREE.DynamicDrawUsage));`. Strict types ok.

Trail line/dots: Use softTex for trail points. Trail dots material `PointsMaterial` with `size:12,sizeAttenuation:true,transparent:true,depthWrite:false,map:softTex,color:0xffffff,opacity:0.65`. Points renderOrder maybe 10 so over sky/earth? Transparent. Trail should be visible, not occluded by Earth? Contrail in sky, should not be occluded by Earth? If behind Earth maybe. Keep depthTest true. If high and contrail against space, fine.
Line material `LineBasicMaterial({color:0xffffff, transparent:true, opacity:0.3, depthWrite:false})`. Line renderOrder? maybe 11.

Contrail in sky should not be bloomed too much. ok.

Need `softTex` for both smoke and trail points. `softTex.wrapS/T` clamp. Create radial gradient:
```
const softTex = (()=>{ const {canvas,ctx}=createCanvas(128,128); const g=ctx.createRadialGradient(64,64,0,64,64,64); g.addColorStop(0,'rgba(255,255,255,1)'); g.addColorStop(0.35,'rgba(255,255,255,0.6)'); g.addColorStop(1,'rgba(255,255,255,0)'); ctx.fillStyle=g; ctx.fillRect; const tex=new THREE.CanvasTexture(canvas); tex.colorSpace=THREE.NoColorSpace?; return tex; })();
```
`THREE.NoColorSpace` exists? In three, `THREE.NoColorSpace = ''` maybe. To be safe, `tex.colorSpace = THREE.SRGBColorSpace;` Since white unaffected. Or omit. Use SRGB.
Need softTex `needsUpdate=true` automatically.

Now final code assembly order:
- imports, constants, interfaces, helpers, renderer, scene/camera, composer, UI, textures/materials, build scene, effects, rocket model, smoke, trail, physics, update functions, reset handlers, animate.

Need ensure `renderer.capabilities.getMaxAnisotropy` used after renderer; set texture anisotropy maybe. If use in texture functions before renderer? Define after renderer or pass. Simpler set `tex.anisotropy = 4` fixed.

Detailed variables need be accessible in reset handlers. Use `let` for groups.

Potential compile errors: `THREE.Object3D.DEFAULT_UP` not needed. Use `const UP = new THREE.Vector3(0,1,0);`.

Potential compile error: `new THREE.BufferGeometry().setFromPoints([])` returns BufferGeometry; for trailLine geometry assignment. We initially create with empty. In update, `const geo = new THREE.BufferGeometry(); geo.setFromPoints(pts); trailLine.geometry.dispose(); trailLine.geometry = geo;`. Good.

Trail line with empty geometry no draw. If pts empty? if trail length 0, set empty. ok.

`rocketAPI.state()` called before object? In animate after defined.

Reset handlers: Need define after scene/effects. `resetHandlers.push(()=> { rocket.position.set(0,35,0); rocket.quaternion.setFromUnitVectors(UP,UP); trailLine.visible=false; trailDots.visible=false; smokeReset(); camera.position.copy(initialCamPos); camTarget.copy(initialCamTarget); focusTarget.set(0,30,0); rocketAPI.paused=false? }` Reset function sets paused false. But reset handlers called after rocketAPI.paused=false? We can set in reset. For handlers, don't set paused.
Need initial rocket position set before animate.

`updateRocketGroup` uses `rocketCenter(center)`, but reset handler may call before variables? It is okay.

`step` uses `pitchAt(simTime)`, targetPitch maybe after t>150? If t huge, target 0.5. After pitch=0.5. Good.
Pitch never decreases. But if targetPitch < pitch no change. Reset pitch=0.

Mass formula after 200 dry. But thrust zero. Good.

Need state acc at liftoff: lastAcc initially 0; after step substeps sets. If render calls state before first step? First frame: dt maybe 0.16, step called, state after. Good.

HUD uses rocketSpeed internal; state.vel total. We'll return vel total. State acc last vertical. Good.

Potential issue with pitch and velocity direction: We orient rocket by pitch but velocity not used; okay.

Potential issue: At t>200, thrust zero, pitch remains 0.5, rocket orientation still pitch; actual velocity vector may rotate downward due gravity, but rocket not aerodynamic, should orient with velocity? In coasting, rocket might continue pointing along thrust? Actually after MECO, coasting orientation may remain roughly velocity vector but no thrust. Our orientation fixed pitch 0.5; visual plausible enough? It may look pointed up while velocity down after apex? Not specified. Could update pitch to align with velocity? But physics pitch is thrust angle; after burn thrust zero, pitch remains? Gravity turn? Could adjust rocket orientation to velocity vector after burn? But physics model says pitch never decreases and thrust zero after burn. Orientation likely pitch. Keep.

But after burn, if velocity turns downward, rocket still pitched 0.5 east/up; might look weird but no plume. Fine.

Potential issue: At altitude high, camera target lead uses normalized velocity; if speed zero at t=0? But followMix 0. If follow and speed zero? no. `normalize()` on zero returns zero? In three, `normalize()` if length 0 returns vector unchanged (0,0,0). ok.

Postprocessing traverse toneMapped false: Must do after creating composer? Yes after all objects and before animate. But if reset later adds none. ok.

Need call `scene.traverse` before first render; if OutputPass tone maps, all linear.

Potential issue: If all materials toneMapped false, but `MeshStandardMaterial` with toneMapped false still color management? In three, toneMapped false means no tone mapping, but color linear. Good.

Let's code. Need maybe avoid too long? But okay.

Double-check syntax for CSS template with backticks inside single string? Use `cssText` assignment with normal quotes and concatenation or template literal. If final code in ts block, backticks okay.

CSS:
```
hud.style.cssText = 'position:fixed;left:12px;bottom:12px;...';
btn.style.cssText = '...';
```
No need CSS classes. Use inline active.

Buttons function:
```
const speedContainer = document.createElement('div');
const speedBtns: Array<{value:number; el:HTMLButtonElement}> = [];
[1,10,30].forEach(value=>{ const btn=document.createElement('button'); btn.textContent=`${value}×`; speedBtns.push({value, el:btn}); btn.addEventListener('click', ()=>{ speedFixed=value; updateButtons(); }); speedContainer.appendChild(btn); });
```
`updateButtons`: set background color based on active: `btn.el.style.background = (speedFixed===value)?'#7fd8ff':'rgba(255,255,255,0.1)'; btn.el.style.color = ...`.
Key handler: Use e.key. For pause, toggle `rocketAPI.paused = !rocketAPI.paused; pauseBtn.textContent = ...` Need define pauseBtn before key handler? Define pause button first. Or key handler after. We'll create pause button after speed? Could.
```
const pauseBtn = document.createElement('button'); pauseBtn.textContent='PAUSE'; pauseBtn.addEventListener('click',()=>{ rocketAPI.paused = !rocketAPI.paused; pauseBtn.textContent = rocketAPI.paused?'RESUME':'PAUSE'; });
```
But rocketAPI defined later? We need UI before rocketAPI? To attach events to rocketAPI, define rocketAPI before UI? Physics functions can be before UI; rocketAPI defined. HUD update later. Let's order: physics state variables, step, reset? But reset needs resetHandlers and UI update. We can define `speedFixed` and `currentPlaybackSpeed` before rocketAPI. Define `resetHandlers`. Define `rocketAPI` before UI? It references reset function which references resetHandlers, ok. UI then can set speedFixed.
Need `reset()` function defined after resetHandlers but before rocketAPI. `function reset(){ ... resetHandlers.forEach(...); }` resetHandlers initially empty. Then define rocketAPI. UI can call `speedFixed`. Good.
But reset also update HUD buttons; updateButtons defined after UI? Could call if not null? Use function declaration hoisted? `function updateButtons(){ ... }` after maybe. To avoid, set `let updateButtonsFn: (()=>void) | null = null;` and reset calls `if(updateButtonsFn) updateButtonsFn();` Or define UI before reset? But rocketAPI before UI? Could define rocketAPI after UI but step uses currentPlaybackSpeed defined. Simpler order:
1. constants, state vars, speedFixed, currentPlaybackSpeed, physics functions step/state (no reset? uses rocketAPI.paused? Use `let paused=false` instead).
2. `let paused=false; function step(){ if(paused) return; ...}`; `function state()`.
3. `const trail` and rocketAPI with `paused:false`? step uses paused, state uses speed. `reset` needs resetHandlers and paused false.
4. UI can toggle `paused`.
But requirement `paused` on window.__rocket object. We can make `rocketAPI.paused` property and step checks `rocketAPI.paused`. Need rocketAPI defined before step? step can reference `rocketAPI` after? Use separate `let paused=false` and define rocketAPI with `get paused(){return paused;}`? Interface boolean cannot get? But type `RocketAPI { paused: boolean; ... }` can be implemented with object literal `paused:false`; if we mutate `rocketAPI.paused`, step should check that. Use separate variable and assign object? We can define:
```
const rocketAPI: RocketAPI = { reset, step, state, trail, paused:false };
function step(){ if(rocketAPI.paused) return; }
```
Function declaration can reference rocketAPI before declaration? It's in TDZ but called after initialization. OK. But `reset` also references rocketAPI? It can set `rocketAPI.paused=false` after init? reset function called after init. But reset defined before rocketAPI, can reference `rocketAPI` in function body. TS ok.
For speedFixed, UI updates.
Reset:
```
function reset(){ ... paused? rocketAPI.paused=false; speedFixed=null; if(updateButtonsFn) updateButtonsFn(); resetHandlers.forEach(...); }
```
But `reset` passed in rocketAPI object literal, so defined before. OK.
Need `updateButtonsFn` declared before reset? Yes let updateButtonsFn: (()=>void)|null = null; before reset.
UI sets updateButtonsFn = updateButtons.

`currentPlaybackSpeed` uses speedFixed and simTime. Good.

RocketAPI type: `paused: boolean;` But object literal with reset function. If reset sets `rocketAPI.paused = false`, TS okay.

Define `const rocketAPI: RocketAPI = { reset, step, state, trail, paused: false };` after functions? `step` function can be declared before, references rocketAPI. TS allows use in function declaration before variable? Yes if called later. But `noUseBeforeDeclare`? TypeScript doesn't error for function body? It may for block-scoped variable used in function before declaration? It compiles; runtime TDZ but not called before. Good.

Now reset handlers include camera, smoke, trail, but reset called from __rocket.reset by test before animate? Handlers registered after objects created. If test calls reset before animate? The file executes animate? Test may load and call __rocket.reset. By then handlers registered and variables ready. Good.

Initial rocket position set. `reset` calls handlers, but if reset called before handlers? registered. ok.

Now update smoke reset function after smoke created. Add handler: `resetHandlers.push(()=>{ smokeReset(); updateTrailRender(); camera.position.copy(initialCamPos); camTarget.copy(initialCamTarget); focusTarget.set(0,30,0); plume.visible=true; });` Need `initialCamPos` and `focusTarget` defined before handler. yes.

Potential issue: In `reset`, we set `rocketAPI.paused=false`, but if handler sets `camera` etc. Good.

Now `updateVisuals` uses `updateTrailRender` every frame. After reset, trail length 0, line empty.

Need `simDelta` for update effects: In animate:
```
const speed = currentPlaybackSpeed();
let simDelta = 0;
if(!rocketAPI.paused){ simDelta = Math.min(deltaReal, 1/30) * speed; rocketAPI.step(simDelta); }
const st=rocketAPI.state(); const rocketSpeed=Math.hypot(vx,vy); updateVisuals(deltaReal, simDelta, st, rocketSpeed);
```
But if speed fixed 10 and paused false, simDelta. Good.

`state.speed` uses currentPlaybackSpeed after step? In `state()`, if called after step, simTime advanced may cross 10, speed returns new. The step used old speed; HUD maybe new. fine.

Now, update visuals function needs `simTime` internal for smoke/turbulence. Could use `st.t`.
```
function updateVisuals(realDt, simDt, st, rocketSpeed){ updateRocketGroup(); updatePlume(simDt, simTime, baseAlt, st.t < 200); updateSmoke(simDt, st.t, baseAlt, st.t<200); updateTrailRender(); updateCamera(realDt, rocketSpeed); updateAtmosphere(realDt, st); updateGround(st.alt); updateHUD(st, rocketSpeed); }
```
Need `rocketCenter` uses current baseAlt/pitch; `updateRocketGroup` before camera. Good.

In updatePlume, uses `simTime` for flicker, but if paused simTime unchanged, maybe use `performance.now()/1000` for flicker? If paused, no step but render loop still; flame flicker should stop if paused? likely freeze. Use simTime. Good.
UpdateSmoke if simDt=0 return, so paused freeze.

UpdateAtmosphere uses realDt for light/focus smoothing.

UpdateGround uses alt.

Need `engineLight` inside rocket group? Add as child of plume? Add to rocket group at plume position. It will rotate. Good.

Plume glow sphere: Add child of plume group. It will scale with group? If scale group, glow scales too. Maybe set visible. We'll include a glow sphere not scaled too much? If group scale width and length, glow sphere becomes ellipsoid; maybe okay. Could put glow as child of plume with own scale update? Simpler child, group scale makes long glow, maybe too much. Put glow at plume base and update separately as child of rocket not group? Add to rocket group: `engineGlow = new THREE.Mesh(sphereGeo, glowMat); engineGlow.position.set(0,-34.5,0); rocket.add(engineGlow);` Update scale width/height separately. It won't scale with plume length. Good.
Plume group scale only cones. Mach diamonds child of plume group? They scale, okay.

Plume materials: Need `depthWrite:false`, `side:THREE.DoubleSide`, `transparent:true`, `toneMapped:false` (but traverse false anyway). For additive, blending Additive.
Cylinders open-ended true to avoid caps? Use open ends? Additive double side okay. `new THREE.CylinderGeometry(radiusTop, radiusBottom, height, 32, 1, true)`.

Plume base normalized lengths: core height 15, mid 30, outer 55, center negative half. Scale group y = lengthScale where core base 15, mid 30, outer55. `lengthScale = (12 + 1800*tAlt^1.3)/15` -> core length=12+...; mid=2*(...), outer=3.66*(...). Maybe outer too long. Let's compute: t=0 length=12/15=.8; core 12, mid24, outer44. t=1 length=1812/15=121; core1815, mid3630, outer6650. Too long. Need max length maybe 1200. Use `length = 12 + 600*Math.pow(tAlt,1.5);` t=1=612; scale=40.8; core612, mid1224, outer2245. Still large. For close camera, okay but maybe too long. Use `length = 15 + 400*Math.pow(t,1.4)`; t=1 415, scale27.7; core415, mid830, outer1524. Good. At sea core15. Use 500 maybe. Plume should grow as air thins. `length = 14 + 500*Math.pow(t,1.35)`; t=1=514. OK. Use cap 800. `width = 1 + 25*Math.pow(t,1.1)`; sea width1, high 26.
Mach diamonds along core; at high scale huge maybe fill. Could not scale diamonds too much. But optional. Use only sea? Maybe visible Mach diamonds at sea only: `diamonds.visible = alt < 12000;` and scale separately? Child scale maybe. Fine.

Plume opacity at high lower? Additive color maybe. Keep.

`engineLight.intensity`: physical intensity in candela. At liftoff, 50000. But if toneMapped false and OutputPass, light output maybe high; exposure 0.7? Let's set exposure 0.75. Engine light 20000.

Now final code. Need check if `THREE.HalfFloatType` exists. yes.

Potential issue: `composer.setSize` with custom RT? ok. `bloomPass.setSize` may exist. Use `(bloomPass as any).setSize?.(w,h);` optional chaining ok.

Potential issue: `scene.traverse` before materials cloned? after. ok.

Let's draft code in final. Ensure no comments? okay.

One concern: Strict TS with `@ts-ignore` imports and `typeof OutputPass !== 'undefined'`: If OutputPass identifier not declared due import fail suppressed, TS may consider `OutputPass` as `any`? ok. If `import { OutputPass }` and @ts-ignore for module not found, TS may still error "Cannot find name 'OutputPass'"? Usually @ts-ignore suppresses module resolution error and import declaration treated as any? I think yes. But if not, can avoid by using namespace import? `// @ts-ignore` before each import. Should be okay.

If we want safer compile without module declarations, we could use dynamic import with `await`? Top-level await? Not. Static.
Could also declare global `declare module 'three/addons/...';`? Need before imports? Could add:
```
declare module 'three/addons/postprocessing/EffectComposer.js';
```
If types not present, module declares empty, imports any? But if types present, duplicate module declaration? May conflict? Probably ok? But if no types, import binding unknown? An empty module declaration makes import type any? Actually `declare module 'x';` gives `any` for named imports? Yes. This avoids @ts-ignore. But if types present, duplicate augmentation maybe ok? It declares existing module but no exports? It may override? Not safe. Use @ts-ignore.

Another compile issue: `new THREE.WebGLRenderTarget(w,h,{ type: THREE.HalfFloatType })` if type expects `WebGLRenderTargetOptions` with `colorSpace`? no.

Now, think about `EffectComposer` type maybe imported as class with constructor requiring `renderer`; we cast any. ok.

Potential runtime: `document.body.appendChild(renderer.domElement);` page no HTML. Good.

Now final code block. Ensure no extra text. Need use only one ```ts block. Let's produce. (Need keep within token, code long but acceptable.)

Double-check missing variables: `oceanMesh`, `landMesh`, `localGroup`, `trailLine`, `trailDots` declared before update. Need order.

Maybe define `localGroup` before pad. `const localGroup = new THREE.Group(); scene.add(localGroup);`

`updateGround`: uses `landMat`, `landMesh`, `oceanMat`, `oceanMesh`, `earthMesh`, `localGroup`. Declare as let if assigned later? Functions declared before assignments? Function declarations can use variables declared later? They capture bindings; if called after assignments, ok. But const variables need be in scope. Declare before function definitions? Better define update functions after scene built. We'll place after all creation.

Need `rocketAPI.state()` maybe before rocketAPI declared? Animate after.

Let's write final code with sections.

Potential GLSL: In smoke shader, attribute `aSize`/`aAlpha` are Float32BufferAttribute; names ok. Use `uniform float uHeight;` in vertex. Need add uniform in ShaderMaterial. ok.

Potential issue with PointsMaterial `toneMapped` property? It exists. Traverse sets.

Potential issue with `softTex` for trail dots: PointsMaterial `map` uses color space SRGB; ok.

Potential issue with `THREE.CanvasTexture` after `document` in module script; ok.

Let's consider physics trail drift with dt variable in step after substeps. If step dt huge 1s, drift uses d=1. OK. But trail point push at end. If step called 10 times per frame? no once. Good.

Potential issue: `trail` required one per step. If dt=0, pushes duplicate. ok.

Potential issue: `state().speed` playback returns current after simTime advanced. If t<10 but fixed null, 1. If t just crossed 10 during step, speed=10. Good.

Potential issue: Viewer chosen speed x1 at t>10, `state.speed=1`. auto not shown. ok.

Potential issue: `speedFixed` null after reset; if UI active buttons cleared via updateButtonsFn in reset. Good.

Potential issue: If `reset` called while animate running, simDelta continues after reset. Fine.

Potential issue: Smoke spawn uses `simTime` internal but if reset, spawnAcc should 0. Add handler smokeReset sets spawnAcc=0.

Potential issue: `updateSmoke` spawn rate based on thrustOn `t<200`; at alt high but thrustOn, rate low. Good.

Potential issue: At liftoff, rocket base altitude 0, center y=35. Tower height 95. Rocket clears tower when center y > 95? base alt >60? followMix smoothstep 80-130 center y; center y=35+baseAlt. baseAlt=45 -> center80 mix0; baseAlt=95 center130 mix1. OK.
Pad camera initial target y42, rocket center35, plume below. Good.

Potential issue: Camera local offset at follow center high: if pitch .5, offset rotated. Need distance to rocket center <100. offset vector length sqrt(48^2 + (-5)^2+62^2)=78.6. Good.

Potential issue: During transition, desiredPos lerp padPos to chasePos. padPos distance to center huge? followMix small until high. Smooth.

Potential issue: Earth sphere radius and fog: `scene.fog` affects land and pad, not earth custom. Good.

Potential issue: Sun light shadows at low with target pad and light position sunDir*4000+focus. Shadow camera left/right 300, top/bottom? Since light direction not vertical, projected shadow box may not cover pad if top/bottom wrong. Use large enough: left=-400,right=400,top=400,bottom=-100? But shadow camera orientation aligns with light; pad plane perpendicular. Better set left=-500,right=500,top=500,bottom=-100, far=5000. If tower 95, rocket 70, pad 160. Use left=-350,right=350,top=350,bottom=-150,far=5000,near=1. Good. If target focus high, shadow map around rocket, no pad. OK.

Set `sunLight.shadow.bias = -0.0005; normalBias = 1.0;`

Potential issue: MeshStandard shadows with logarithmic depth and custom sky? ok.

Potential issue: Bloom threshold with HDR and all toneMapped false; OutputPass tone maps. Need set `bloomPass.threshold = 0.8`. Good.

Now final. Ensure code block only. Use no explanatory text.
