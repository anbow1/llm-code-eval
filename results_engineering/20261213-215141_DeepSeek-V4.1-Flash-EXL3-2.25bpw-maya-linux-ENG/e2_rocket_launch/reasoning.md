We need produce a single TypeScript file. Need careful, compiles strict. Need implement extensive scene. Let's plan.

We have Three.js imports: `import * as THREE from 'three';` addons: Sky? `three/addons/objects/Sky.js`, `EffectComposer`, `RenderPass`, `UnrealBloomPass`, `OrbitControls` maybe not. Need no network assets. Canvas textures.

Need expose scene, camera, renderer, __rocket, __ready. Need physics with exact requirements. Need animation loop using delta/elapsed time. Need renderer created append body, resize.

Need ensure tsc strict zero errors. Need types for addons. Typically they include declarations? `three/addons/objects/Sky.js` may have types? In TS with three types perhaps addons have declaration files. If not, tsc module resolution maybe. We can use only core? Addons likely typed in npm three. `Sky` constructor. `EffectComposer`, `RenderPass`, `UnrealBloomPass`. Fine.

Need no external assets. Use canvas procedural textures. Need rocket white body with interstage, darker band, engine nozzles, nose fairing, markings flag and lettering on canvas texture. Physically based materials. Use MeshStandard/Physical. Need rocket 70m tall 3.7m diameter. At liftoff mass. Use group with pieces. Need launch tower lattice, lightning masts. Concrete pad flame trench. Coast, ocean horizon, roads buildings, vegetation. Need procedural textures. Need aerial perspective/fog. Sky driven by rocket altitude, stars above 70 km. Need camera: low near pad looking up; after clears tower chase close within 100m smooth. Sky altitude. Trail contrail. Plume particles, smoke clouds many soft sprites.

Performance concerns but okay. Need implement robust.

Let's design physics.

window.__rocket object:
```
interface RocketState { t:number; alt:number; vel:number; acc:number; pitch:number; speed:number; }
interface TrailPoint {x,y,z}
const rocketSim = {
 t:0, alt:0, vel:0, acc:0, pitch:0, speed:1,
 trail: [] as TrailPoint[],
 paused:false,
 reset(){... keep same array object: trail.length=0; },
 step(dt:number){...},
 state(){...}
}
```
Need "mass falls linearly from m0 to dry mass during burn" 200s. Thrust T=1.3*m0*g0 limited to 3*m*g0 and zero after burn. So mass m(t) = m0 - (m0-dry)*(t/200) if t<=200 else dry. Thrust base constant? At liftoff T = 1.3*m0*g0. Limited to 3*m*g0. For most mass > m0/3, not limited. It says limited to 3*m*g0 (throttle) and zero after burn. Compute `T = t < 200 ? Math.min(1.3*m0*g0, 3*m*g0) : 0`. At t=200 mass dry m=220k, 3mg=6.47M, base 7.02M, limit? Actually 3*m*g0 > base maybe? 3*220k*9.81=6.47M > 7.02? no 1.3*550k*9.81=7.017M; 3*220k*9.81=6.474M, so thrust limited near end to 6.47M. Good.

Gravity g(h)=g0*(R/(R+h))^2. Vertical acceleration from thrust component and gravity. Horizontal from thrust component. Pitch angle from vertical. Need pitch is 0 at liftoff; after 10s starts to grow reaching about 0.5 rad at 150s never decreases. Define pitch(t): if t < 10 -> 0; if t<150 -> 0.5 * smoothstep? Need monotonic. Want 0 at t=10, 0.5 at 150. But at liftoff 0. Use `pitch = 0.5 * smoothstep((t-10)/(150-10))`. But smoothstep derivative 0 at endpoints. At 150 exactly 0.5. After 150 continue maybe grows slowly to 0.65 at 200? "reaching about 0.5 rad at 150 s, and it never decreases." Could plateau after 150. Maybe gravity turn naturally pitch increases. But requirements state pitch model. Need pitch not decrease. Could after 150 slowly increase to ~1.1 by orbital? But flight lasts minutes. Need maybe pitch keeps increasing gradually after 150 to ~1.2 rad at 300s and 1.4 after? It says reaching about 0.5 rad at 150 and never decreases; no upper given. Could define:
```
if t <=10: 0
else if t <=150: 0.5 * smoothstep((t-10)/140) 
else: 0.5 + 0.2 * smoothstep((t-150)/150) // up to .7 at 300
```
But "gravity turn" as thrust from vertical, pitch grows; no decreasing. Okay.

Need integrate with fixed substep <= 0.02. `step(dt)` advances simulated time by dt seconds any dt; use substeps. It appends one trail point per step call. Need handle dt possibly large. Use substeps min(0.02, remaining). Need account burn and thrust. Need simulate altitude h and horizontal distance x? state x? Trail world points. Need world coordinates. State alt maybe vertical altitude. Horizontal displacement for trail. Need velocity vector? state vel (m/s) maybe total vertical? Requirements state(): alt (m), vel (m/s), acc (net vertical acceleration), pitch, speed. "vel" likely vertical velocity. Could include. But trail x,z world points. We need horizontal velocity too. Let's store `vx`, `vy` (vertical), `vz=0` for movement direction along +x? Use x horizontal downrange east. World coordinate: launch pad at origin? Rocket base y = pad height? Use y altitude. 1 unit=1m. We'll set rocket group position y = alt + baseY. World trail points `{x: downrange, y: alt + baseY? z:0}`. Need "world points of the rocket". Could y be altitude? "world points". Use world y including pad height. Let's use pad top y=0? Simpler ground plane y=-0? Rocket on pad at y=0. Ground at y=-0? Ocean at horizon. Set ground at y=-0? We can set ground y=-1? 1 unit 1m. Launch pad top y=0, ground y=-0.5? Let's keep pad top = 0, rocket bottom on pad. Ground plane y=-0.6 maybe. However rocket altitude alt 0 at pad; world y = alt + padTopY (0). Good.

But rocket on pad height: base at y=0, rocket geometry extends 0 to 70. So ground/pad top y=0. Land plane at y=-0.5 maybe? But pad concrete top 0; surrounding ground at -0.2. Use pad structure.

Physics coordinate: altitude alt from pad top? Use h=alt. World y = alt. horizontal x. z=0. Start x=0. Trail points world y = alt.

Need not below pad: if alt <=0 and vertical velocity negative, set alt=0, vy=0. Rocket cannot go below pad. Thrust at t<200 with net positive vertical except? Liftoff net acceleration T/m - g = 1.3g -g = .3g 2.94 m/s2 positive. So it leaves immediately. Reset alt 0 vel 0 acc? acc at reset maybe net acceleration? Should state acc at t=0 maybe 2.94? State() should return net vertical acceleration. reset sets t=0 etc. Need maybe acc=0? But physically at liftoff T/m-g = 0.3g. The state().acc can compute current. Could set to 0 before step? But tests may check. Better compute state function from current variables? We compute acc after each step. reset set acc = (thrust - mg)/m? Hmm. Since at t=0 burn active, state acc net vertical acceleration = 2.943. Let's set.

Need trail one per step call. If paused? render loop doesn't call step. User can call step manually. Add point after step (the rocket position after integration) to trail. Keep same array. Reset empties.

Need speed: time scale. "speed is the time scale. It is 1 for liftoff (t<10) and then 10, unless viewer chose a speed: keys 1,2,3 (and three buttons) set x1,x10,x30. state().speed returns current value; reset() clears viewer's choice." Ambiguity: speed is 1 for t<10 and then 10 automatically, unless viewer choice. If viewer chose speed, use chosen even at t<10? "unless viewer chose a speed" yes. So default speed = t<10 ? 1 : 10. If `chosenSpeed !== null`, speed=chosen. reset clears choice. Buttons set x1 x10 x30. state().speed returns current value. Need when t crosses 10 default changes. We can implement getter? Sim object speed property updated? `state().speed` should return current based on t and choice. Need have `speed` field? Requirement says __rocket has `speed`? No `paused` property. state().speed returns current. Could implement getter property? `Object.defineProperty(rocketSim, 'speed', {get(){...}})`, but TypeScript strict? Simpler `getSpeed()` used. But state can compute. Need render loop use `rocketSim.speed`? It can call `rocket.state().speed` or internal `getPlaybackSpeed()`. Requirement says window.__rocket has paused boolean and trail array. It doesn't list speed property except state().speed. So use internal. For overlay, call state().speed. The render loop "calls step(min(delta,1/30)*speed)". Need `const speed = rocketSim.state().speed; rocketSim.step(Math.min(delta,1/30)*speed);`. Fine.

Need buttons overlay: Create HTML overlay elements. Page has no other HTML but we can append. Small overlay showing speed and mission data. Buttons. Need key handling 1,2,3. Maybe P pause? Requirement only paused property; maybe keyboard space toggles paused for convenience. But not needed. Could include pause button perhaps. But three buttons set speeds. Overlay. Need maybe ensure buttons not interfering with canvas? append body.

Renderer: create WebGLRenderer antialias true maybe. Set pixel ratio min(devicePixelRatio,2). Tone mapping ACESFilmic. outputColorSpace SRGB. shadowMap enabled PCFSoft. append canvas to body. Set body margin 0 overflow hidden via style? We can set document.body.style.margin = '0'; overflow hidden. Also overlay style. Canvas fixed position? Append canvas. CSS.

Camera: PerspectiveCamera(55, aspect, 0.1? Need near 0.1 to view rocket; far 1e8 maybe large. Need render Earth/ocean distance. Use near 0.5 far 1e7? World units meters. Camera near rocket within 100. For space, far 1e7. Stars. Sky. Use camera far 2e7. Near 0.5.

Scene fog: aerial perspective. Use custom exponential fog color pale blue, density? But for space, fog should disappear at altitude. Need maybe adjust fog density based on rocket altitude; fog only near ground. Could use fog with density = ground haze attenuated. But fog in Three affects all. At high altitude, set fog.density? FogExp2 density property. Could fade. Use `scene.fog = new THREE.FogExp2(0xaabbc8, 0.00012)` initially. At high alt, density decreases; at >30 km zero. FogExp2 density can set. This will color distant ocean.

Sky: Use Sky addon? Need drive sky from altitude. Sky shader has uniforms turbidity, rayleigh, mieCoefficient, mieDirectionalG, sunPosition. It produces atmospheric scattering. Need blend to black at altitude? Sky addon cannot easily change to black? Could place a sky dome shader own to change based on altitude. Requirement says atmospheric scattering in sky (Sky addon or own shader). We can use own shader for altitude-dependent sky + sun. But also maybe use Sky addon? Own shader easier to control. Need stars above 70 km. Could create large sphere with custom ShaderMaterial: gradient from horizon pale haze to zenith blue, with sun glow; plus star sphere visible based on altitude. Need sky background black at 100 km. We can set material uniforms altitude and show. Need stars with points? "Stars must appear above about 70 km and clearly visible above 100 km." Build star field Points or ShaderMaterial on sphere with procedural stars? Better Points with individual star positions, opacity driven by altitude. Could create 2000 points on sphere radius maybe 2e6? Camera moves? Stars should at infinity; use Points at radius e.g. 1e6 around camera? But camera near rocket, move with rocket. Use stars object attached to scene, positioned at rocket? Actually stars at huge distance; if camera moves hundreds km, stars relative nearly same. Could place star field on sphere around current camera/rocket each frame? Simpler create star field as Points at radius 500000 centered at scene origin; but camera moves upward, at altitude 100,000 still inside. Distances maybe not huge. For infinity, update starField position to camera position. But stars visible only high altitude. We'll create Points distributed on sphere radius 200000? Camera near rocket moves up; if points at origin, at 100km camera inside sphere? radius 200km. At 400km camera outside. Better set starField position = camera.position each frame. But points must have fixed local positions and render as sky. Use `starGroup.position.copy(camera.position)` maybe. Radius 300000, camera near inside. Stars appear as points. Points size attenuation? Use sizeAttenuation false? For stars fixed angular size. Use `size: 1.5`, `sizeAttenuation: false`. Since points at 300km with perspective, angular distribution. Points material transparent opacity. Need maybe stars with different colors. Use BufferGeometry with random directions on sphere. Points; visible at altitude >70; opacity smooth. But PointsMaterial opacity can set. Fine. Need starGroup depthWrite false, renderOrder maybe. When camera moves, update group position. But if stars local to camera, positions won't be stable (parallax none) fine.

Sky sphere: large sphere radius 1e6? Camera inside. If sphere fixed at origin, as camera rises to >1e6 not reached. Flight maybe high. Need sky dome following camera to always surround. Use sky mesh position copy camera each frame, radius large 1e6. Sphere with BackSide, depthWrite false. Custom shader uses view direction from camera? Shader position local. Need calculate gradient based on normalized direction. For a sphere centered on camera, position relative. Vertex shader pass world direction? Simpler use `vWorldPosition = (modelMatrix * vec4(position,1.0)).xyz;`. But with sphere centered at camera, local position direction enough. Use normalize(position). Actually for backside sphere, vertex position on sphere. In fragment, `vec3 dir = normalize(vWorldPosition - cameraPosition);` but camera at center, so normalize(vWorldPosition - cameraPosition). Or pass local normalized. Since sphere follows camera, local `position` directions. Use `vDir = normalize(position);`. But camera near center. Good. Need sun glow based on direction to sun. Uniform sunDirection. We can compute atmospheric colors with altitude. Let's write shader:
- uniforms topColor, horizonColor? Could compute based on altitude uniform uAltitude. Need at ground: horizon pale (#c9d8e0), zenith blue (#2b6bb3); at 30 km: dark blue; at 100 km: black. Use mix based on altitude: `float high = smoothstep(0.0, 100000.0, uAltitude);` But altitude in meters. At ground horizon pale, zenith blue. At high `mix(ground zenith, black, high)`. For horizon near ground pale with haze; at high horizon becomes dark too. `float hFactor = pow(1.0 - max(dir.y,0.0), 4.0)` horizon.
- Sun glow: `float sunDot = max(dot(dir, normalize(uSunDirection)),0.0); float sunGlow = pow(sunDot, 300.0)*... + pow(sunDot, 8.0)*0.15`. Need sun disk maybe.
- Stars in shader? Could include procedural star field? But we already points. Maybe sky shader darkens.

Need colors and fog. Could use sky sphere. Need background maybe scene.background = null; sky sphere covers. Stars need visible above sky? Stars should appear when sky dark. Points render in front? Sky sphere at radius 1e6, stars radius maybe 900000; both centered on camera. If both at same center, stars inside sky sphere, render. DepthWrite false; renderOrder. Set sky renderOrder -1000, stars renderOrder -999. Points depthTest false? Actually with sky material depthWrite false and stars depthTest true? Need stars visible behind rocket? At high altitude, rocket may be foreground. Stars should be behind. Set stars depthWrite false but depthTest true. Sky depthWrite false. Render order. Use `starField.renderOrder = -999` but drawn after sky? renderOrder lower drawn first. If sky renderOrder -1000, stars -999, stars drawn after sky. Good. But depth test, stars at radius 300000, sky at 1e6; if sky drawn first no depth write; stars draw. Fine.

Need sky sphere radius maybe 500000? Camera at altitude can exceed? Set radius 5e7; far camera 2e7? Sky beyond far? Need far > 5e7. Use 1e9? But near/far ratio. Far 1e9. Precision. Stars radius 2e8. Use scene distance. Better sky radius 1e6, camera altitude up to maybe 200km. Far 1e7. Need high enough. Use sky radius 800000? At 100km okay. The flight goes to space maybe alt hundreds km. Chase camera at alt. Sky sphere follows camera. Radius 500000, far 1e7. Fine. Stars radius 400000. At high, camera inside. Good.

Need camera chase. At pad: low camera near pad (maybe at x=-30,z=20,y=8?) looking up at rocket. Once rocket clears tower (~80m?) switch to chase. Rocket "clears tower" tower height maybe 80m. Use criterion alt > towerHeight (~75). Smooth camera motion. We can interpolate camera position and lookAt with damping.

Need chase position near rocket within 100m. Compute rocket world position = (x, alt+...). Rocket group base at altitude. Chase camera offset around rocket. At low, camera position fixed. As rocket ascends, follow. Could use desired chase position: rocket position + offset vector maybe (45, 25, -60)? But as rocket moves horizontally downrange, include. Need view of coast, Earth curve. Camera offset maybe 60m to side/behind, at same altitude plus 15. So camera within ~80m. Look at rocket center (midpoint) or slightly ahead? Need see rocket and plume. Smooth damp. Also need transition smooth. Use desired camera modes:
- if alt < 80: fixed ground camera: position e.g. (-35, 3, -45) looking at rocket mid (0, 35, 0). The rocket at origin? We need orientation. Pad at origin, rocket y=alt. Camera low near pad with view up. Use `groundCamPos = new Vector3(-45, 3, -55)` perhaps distance 70. Rocket at (x, alt). At liftoff rocket base y=0, camera looking at 35m. Good.
- Once alt > 80: chase. Desired camera = rocket position + offset in a rotating orientation? Since rocket pitches, but rocket model can rotate? Need rocket pitch visually? The rocket should pitch during gravity turn. Model group can rotate around z or x? Pitch angle from vertical; rotate rocket around z? We'll rotate rocket group around z (or maybe x) by pitch. The plume direction also tilts. But rocket itself at x downrange. We can orient rocket along thrust. Use `rocketGroup.rotation.z = -pitch`? Need pitch from vertical towards horizontal east. If downrange +x, rotating around z negative? Actually rocket axis local y. Rotate around z by -pitch, the y axis tilts towards +x? Rotation around z: y vector maps (-sinθ, cosθ)? For θ positive, x = -sinθ. If pitch toward +x, use rotation.z = -pitch. Let's define pitch angle from vertical, downrange +x, rotate around z by -pitch so local +Y -> (sin pitch, cos pitch). Good. Camera offset maybe relative to rocket's local frame? Chase plane should see rocket from side/behind. Use offset in world not rotated, maybe behind and to side. Need view of coast and Earth. Could place camera at rocket position + (90, 25, -120) (distance 150) but requirement within about 100m. Use magnitude ~80: (50, 10, -60) magnitude 78. Good. Need "close to rocket, within about 100 m". Camera lookAt rocket center. At alt high, rocket plume extends downward. If camera offset sideways, rocket fills view. Need rocket 70m tall. At distance 80m, 70m tall fills 2*atan(35/80)=47°; camera fov 55, fine. Use offset maybe 65m side, 25m up, 45m behind magnitude 84. Look at rocket center at alt+35. Rocket near edge? Fine. Need camera smoothly move. Need maybe offset rotates as rocket pitches? Not necessary but chase plane. Could choose offset behind along rocket axis? For vertical rocket, behind is below? Maybe side. We'll use `chaseOffset = new Vector3(55, 20, -55)` world. Target rocket center.

Smooth camera: use exponential smoothing with delta. But when speed is high simulation 10x, camera shouldn't jump? Use render delta not sim. `camera.position.lerp(desired, 1 - exp(-k*dt))`. At transition from ground to chase based on alt > tower height. Actually rocket altitude at 10s? Let's estimate with T/m-g ~2.94 at t=0 rising, alt maybe ~150m at 10s? Tower 80m cleared around 7s. Default speed 1 before 10s, then 10. Good. Camera transition when alt > towerHeight (80) begins chase. But requirement "low camera near pad looking up at liftoff; once the rocket clears the tower the viewer travels with it". So switch at alt > towerHeight. Smooth via damping. Need maybe camera initially at pad looking up; as rocket clears tower, desired chase. Use damping. Good.

Need rocket position update from sim state. Rocket group with local base y=0, origin at base. Set `rocketGroup.position.set(s.x, s.alt, 0)`? Wait rocket group geometry extends y from 0 to 70. If alt is base altitude, position y = alt. Good. x = downrange. z=0. rotation z = -pitch. Need plume attached at base nozzle (local y=-? around 0). If rocket group rotated, plume particles should align along thrust but they need world positions. We'll manage separate plume particles world positions computed relative to rocket base and thrust direction. The rocket group rotation; engine nozzles local at y=2? Base. Need plume group maybe child to rocketGroup so rotates; particles world? We can create plume as a group at nozzle exit, rotation same as rocketGroup, so local direction downward. But plume grows in air. We can create particles positions local. Simpler create particle system for plume as `THREE.Points`/sprites that we update in world coordinates using rocket base and thrust direction. But need many particles and soft; billowing. Use Sprite with canvas radial texture. Could create a bunch of `THREE.Sprite` instances for smoke and plume. But performance maybe hundreds. Need soft volumetric. Use sprites with additive/normal blending. For smoke large clouds many soft particles. Use e.g. 300 smoke sprites. Plume core sprites. This is okay. Need procedural texture.

Alternatively use Points with shader for soft particles (fragment radial). PointsMaterial with map canvas texture, transparent, sizeAttenuation. Easier: use multiple Points systems. But for smoke cloud rolling sideways / rising need per-particle positions updated. We can create 400 sprites? Fine.

Need bloom: EffectComposer + RenderPass + UnrealBloomPass. Use Bloom strength maybe 0.8, radius 0.4, threshold 0.8. Need renderer size. On resize update composer. Use composer.render() not renderer.render(). But expose renderer. Need after first frame set __ready true. Use composer render. Need shadows. With composer, shadows okay. Need `renderer.setAnimationLoop(animate)`. Need clock/delta. Use THREE.Clock? `const clock = new THREE.Clock();` Animation loop callback uses `const delta = clock.getDelta(); const elapsed = clock.elapsedTime`. Need motion uses delta. Use elapsed for flicker/noise. We'll use time variables.

Need physics step render: `if (!rocket.paused) { const speed = rocket.state().speed; rocket.step(Math.min(delta, 1/30)*speed); }`. This means simulation time advances faster. Render loop at 60fps: delta 0.016 * 10 = 0.16s per frame. Good. At x30, .5s. Physics substeps. Then update visual rocket, plume, camera, sky, smoke.

Need trail: one per step call. Render loop step called each frame, trail points. The trail must be visible contrail. Build a THREE.Line or Tube? Use trail array points. Need visible white contrail behind rocket. Line with white translucent. But as physical trail points only at each step, maybe hundreds. Use `THREE.Line` with BufferGeometry positions updated each frame. Could use vertex colors fade? White. Use `LineBasicMaterial({color:0xffffff, transparent:true, opacity:0.35, blending: Normal})`. But line 1px. Could use thicker using points/sprites? Maybe create a ribbon or tube? Need visible. Use line with additive? Could also create `THREE.Points` with soft sprite for contrail puffs. But requirement "drawn from trail points". Use line plus points/sprites at each trail point? We can create a `Line` from trail. Need update positions. Buffer geometry with dynamic positions. For trail 1000 points, update. Fine. Could use `Line2` addon? Not necessary. But thin at distance. Maybe create a secondary tube? TubeGeometry rebuild every frame expensive. Use custom shader line? Core line width not reliable. Use points with texture for puffs along trail, update positions. But requirement drawn from trail points. We can update both line and a `THREE.Points` geometry with trail positions. Each point rendered as soft white sprite, size maybe 10-20m, opacity fading with altitude? Might look like contrail. But one per step, can be many. Use PointsMaterial with canvas smoke texture, size 8, transparent 0.25, depthWrite false. It draws as soft puffs. Need update positions. Trail line plus puff Points. Might be good. But line should not go through rocket? It starts at launch.

Contrail stays in sky and drifts slowly. Need drift: Trail points fixed in world? "contrail stays in the sky and drifts slowly." Could add small horizontal wind drift to trail puffs based on age. But trail array world points? If we modify visual only, okay. For simulation trail points remain. Use a separate display trail geometry with `x + wind*age`, `z + ...`. Age based on point index? Could use time when added? trail array only {x,y,z}. Requirement trail array points. Could add hidden? Not. We can store `trailAges` parallel array. Reset empties both. On step push point and age t. For visual, drift. Keep trail array same object. Use `trailAges` internal. Trail line uses drifted positions maybe. But requirement "visible white contrail behind the rocket, drawn from the trail points." Drift can apply. Fine. Or set trail points directly? But reset trail array; should points be world rocket positions. Use original. Visual drift via separate geometry.

Need smoke clouds at liftoff. Build many soft sprites. Need "roll sideways out of flame trench along ground and then rise". Implement smoke particle system with arrays. At liftoff / burn, spawn smoke particles continuously. Use a pool maybe 500 sprites. Each particle state position, velocity, size, age, life, opacity. Use texture radial soft. As rocket rises, less ground smoke. Need initial huge cloud at t=0 maybe spawn quickly. During burn near ground, smoke. Spawn rate dependent on t<some? Use elapsed sim time and thrust. Need particles originate from flame trench along ground, near pad sides, and around rocket base. Smoke rolls sideways along ground then rises (buoyancy). We can implement per-particle positions and velocities. Ground collision? y = 0. smoke particle y starts ~2, velocity outward horizontal ±x, ±z, then upward after age. Scale grows. Opacity fades. Use sprite material? Need per-sprite opacity individually; SpriteMaterial shared cannot vary opacity unless separate materials. Could create 400 sprites each with cloned material? Expensive but okay. Or use Points with custom ShaderMaterial attributes for opacity/size. Better use a ShaderMaterial for soft particles with per-particle size and alpha. Many particles, one draw call. Need billboard points. Points are square but shader uses radial texture? Use custom fragment with smooth radial alpha. Great. Use BufferGeometry with positions, size, opacity, maybe color. ShaderMaterial transparent, depthWrite false, blending Normal or Additive for smoke. Smoke soft white. PointsMaterial supports map; but per-particle opacity impossible. Use custom shader points with attributes `aSize`, `aAlpha`, `aColor`. Vertex sets gl_PointSize = aSize * (scale / -mvPosition.z) maybe. Fragment computes distance from center, alpha, color. For size attenuation. Need perspective. Use uniform `uPixelRatio`? gl_PointSize in pixels. For world size, use `gl_PointSize = aSize * uScale / -mvPosition.z`, with `uScale = renderer height / (2 * tan(fov/2))`? Could approximate. Use camera fov. Need update uniform on resize. But point size huge. Use custom vertex:
```
vec4 mvPosition = modelViewMatrix * vec4(position,1.0);
gl_PointSize = aSize * uPixelScale / max(1.0, -mvPosition.z);
gl_Position = projectionMatrix * mvPosition;
```
uPixelScale = (window.innerHeight / (2*tan(fov/2))) maybe. gl_PointSize = worldDiameter? If aSize is world radius, multiply projection. Actually projected pixel size for diameter d at distance z: pixels ≈ d * (height / (2*tan(fov/2))) / z. Good. Use uPixelScale = height/(2tan(fov/2)). Set each particle size in meters. For near smoke size starts 5 and grows 30; at z=50, pixel size 30*600/50=360, good. At distance 1000, 18 pixels. Clamp? GPU max point size maybe 1024. We can clamp? In vertex `gl_PointSize = min(1024.0, ...)`. For smoke ground near camera maybe huge. Use clamp 1024. Also for plume particles size maybe small.

Need smoke color gray-white with alpha. Use custom shader with map? Shader radial. Fragment:
```
float d = length(gl_PointCoord - 0.5);
float alpha = smoothstep(0.5, 0.0, d) * vAlpha;
if(alpha<0.01) discard;
gl_FragColor = vec4(vColor, alpha);
```
Need fog? Custom shader not fog unless implement. For smoke near ground, okay. Could include fog? Not necessary. But blending normal; points overlap. Use depthWrite false, transparent.

Need two points systems: smoke (white/gray, normal blending) and plume (additive white/orange). Plume: core white-yellow at nozzles fading to orange, Mach diamonds. Use separate plume particles or sprite layers. Need flame flicker light. Also actual PointLight at nozzle flickering. Use a PointLight (or SpotLight) near rocket base. `flameLight` intensity flickers, color orange, distance 200. Shadow? maybe off.

Plume grows longer/wider with altitude/air thinning. Implement plume particles as additive points with positions computed for each frame relative to rocket. Could make one system with dynamic arrays. Particle positions within plume cone behind rocket. Need plume direction along rocket thrust, opposite thrust. At rocket base, plume extends downward (opposite thrust) in rocket local -Y. If rocket pitched, plume direction vector = -thrustDir = (-sin pitch, -cos pitch). Need particles positions = rocket base + plumeDir * distance + jitter. Need length and width increase with altitude: base length maybe 20m at ground, grows to 100m high? At liftoff plume maybe 30m. As air thins, longer and wider. Use `length = 30 + min(alt/1000,1)*120 + alt/50000*?` Actually altitude. Use `plumeLength = 30 + Math.min(alt/2000,1)*150 + Math.max(0, alt-50000)/50000*?` But near start. Need not too huge. Set `plumeLength = 25 + Math.min(alt / 8000, 1) * 150` up to 175m. At 80km, maybe 200m. Width grows. Particles distributed along t parameter 0..1 with radius width * sqrt? Need Mach diamonds alternating bright spots near nozzle. We can set colors and sizes based on position. For plume additive points, maybe 200 particles each frame with positions. Additive blending. Use a ShaderMaterial with alpha and color. We can update attributes.

Could create separate core plume system with 150 points, and flicker uniform. Need "blinding white-yellow core at nozzles fading to orange". Use color varying along length: near base white-yellow (1.0,0.9,0.6), at end orange (1.0,0.3,0.05), alpha decreases. Mach diamonds: brightness peaks periodically along axis near nozzle (distance 3, 9, 15?). We can create particles with radial offset and length; use deterministic random. Update each frame with flicker/noise. Use shader additive. Need points size maybe.

Maybe use sprites for flame? Points enough. Need glow. Bloom.

Need "flickering light from plume that lights pad and rocket". PointLight attached near nozzle, intensity flicker. It lights rocket (rocket material receives). Good. But rocket should be lit by sun and flame. Use point light. Shadows from sun. Pointlight no shadow? Fine.

Need "large billowing white steam and smoke clouds" from flame trench. Use smoke particles spawning at trench ends. Need pad with flame trench. The pad at origin. Rocket base on pad. Flame trench maybe a rectangular depressed channel on either side of pad. Need concrete pad with trench. Build:
- Ground plane at y=-0.2? Need ocean horizon. We can use large PlaneGeometry with procedural texture (canvas) green scrub. But ground at y=-0.5 maybe. Pad at y=0. Need scene. Camera at low near pad. Ocean at horizon behind pad. We can create ocean plane as a huge plane at y=-0.1 extending to horizon behind pad, maybe on +? Need coordinate. Let's orient: pad at origin. Ocean behind pad in -z? Camera near pad at maybe z= -60? Hmm. Need visible ocean on horizon behind pad. Let's set rocket/pad at origin, ocean to the east maybe +z? The Atlantic Ocean "on the horizon behind the pad" from camera. Camera near pad at (-40, 5, -50) looking at rocket. Behind rocket (positive z or x?) If camera at z=-50 looking towards origin, behind pad is +z. So ocean plane extends at positive z far. Coastline at z≈3000? Need horizon. Could create ocean plane large at y=-1 from z=2000 to 100000. Land plane from z=-10000 to z=2000. The camera near pad at z=-60 looking toward origin and beyond to +z sees ocean behind pad. Good. But rocket downrange +x? Then ocean relation. Keep ocean behind in +z. Fine.

Need ground flat with green scrub vegetation. Use large PlaneGeometry 20000x20000, texture. Need ocean separate plane at y=-0.5 from z maybe 2000 to 100000, x -100000..100000. Add slight waves? Use ShaderMaterial with color and maybe normal. Use MeshStandardMaterial color blue, roughness 0.2, metalness 0. Could be huge. Use fog/haze. Add horizon. Need "Florida coast". Buildings, roads. Add roads as dark strips planes; buildings low boxes. Vegetation: many small bushes/scrub? Use instanced mesh maybe 1000 low cones/spheres green. Need performance. Use InstancedMesh with simple bushy geometry (icosahedron) and green materials, scattered around excluding pad. Or use plane texture with green scrub. Also add some trees/bushes clusters. Use InstancedMesh 600.

Rocket pad concrete with flame trench. Need concrete texture canvas. Create pad: maybe rectangular concrete slab 60x60, thickness 1, top y=0. Use BoxGeometry(60,2,60) at y=-1? top y=0. Add flame trench: two rectangular openings/trenches along x or z sides. Could create trench geometry as dark boxes cut? Can't subtract easily. Add dark rectangular trench channels on pad surface: two long dark boxes slightly below top (y=-0.05) at x ± maybe 8, extending z. But rocket on pad center. Could set trench openings along x axis on either side of rocket? Falcon pad has flame trench. Use two dark trench boxes maybe 8m wide, 40m long at x ±12, z 0? Or one central trench? Need smoke out of trench. Build `trench` plane with dark concrete texture placed on top of pad slightly above? Hmm. Use BoxGeometry(20,0.2,50) dark at y=0.0? If top y=0, trench cover at y=0.02 might be visible. Smoke originates at trench ends. But rocket base covers center. Let's create two trench channels: at x=±12, y=-0.4 (below pad top), width 8, length 40 (z direction). To show openings, add dark planes at y= -0.1 with black material. However pad top concrete might hide? If pad is solid box top at y=0, trench planes above y=0.03 to show. Fine.

Launch tower lattice next to rocket. Height maybe 80m, at x=-12? But rocket at origin with 3.7m diameter. Tower next to rocket at x=-15? Need lattice. Build using thin cylinders/boxes. Could create lattice segments programmatically. Use helper createLatticeTower. Vertical beams 4, horizontal braces, diagonals. Use InstancedMesh for beams? Simple group with many boxes. ~100 meshes. Fine. Tower height 80m, width 10.5. At x=-18,z=0? Need "next to rocket". Rocket center x=0. Tower center x=-15, z=0. Avoid rocket; tower extends. Add umbilical arms connecting to rocket maybe. Lightning masts around pad. Tall lattice masts maybe at four corners (x ±40,z ±40), height 100m. Build lattice mast helper (3-4 legs plus diagonals). Need visible. Use thin cylinders with metal material. We can create maybe 4 masts * 30 meshes.

Need roads and low buildings around. Use planes roads (dark gray) with lane markings? Add a couple roads. Buildings boxes at distance. Use window emissive? no. Low buildings white/gray.

Need rocket. Build Group:
- Body cylinder radius 1.85, height maybe 50? Total 70. Need segments: engine section (bottom 5m), first stage body 40m, interstage 5m, second stage? fairing 10m, nose. Falcon 9-like: total 70m. Diameter 3.7. Use cylinder geometry radius 1.85 height. Need white body with visible interstage and darker band. Add:
  - engine section: cylinder radius 1.9 height 4 at y=2? Base at y=0. Nozzles under. Body starts y=4 to y=50.
  - first stage white cylinder height 45 from y=3 to 48, radius 1.85.
  - darker band around y=25? Or black band.
  - interstage: black/dark cylinder height 4 at y=48 to52.
  - second stage white cylinder height 12 at y=52 to64.
  - fairing/nose: maybe cone/cylinder 6m from y=64 to70. Use CylinderGeometry radius 1.85 to 1.7? Nose fairing perhaps cylinder with rounded ogive? Use LatheGeometry for nose cone? Could create cone with radius 1.85 height 8 at y=62..70. But total height.
Let's design exact total 70:
Base y=0.
Engine section: y 0..4 (height 4). Cylinder radius 1.9. Dark gray/white? Engine section with nozzles: 9 nozzle cones below base? Actually nozzles at bottom from y=-? Rocket bottom on pad at y=0, nozzle exit should at 0. The body above. Use engine section cylinder y=4 to? Hmm rocket base at 0, nozzles maybe from y=0 to 2. Body starts y=2.
- Nozzles: 9 small cone/cylinder bells under engine section. But base at pad 0. Nozzle bell height 2, centered y=1. Rocket body engine section from y=2 to 6.
Need total 70. Let's:
  - engine section: cylinder radius 1.9 height 5, center y=4.5? from 2 to 7.
  - first stage body: radius 1.85 height 40, from y=7 to 47.
  - interstage: dark cylinder height 5, from y=47 to 52.
  - upper stage: white cylinder height 12, from y=52 to 64.
  - nose fairing: cone/ogive height 6 from y=64 to70.
Need total from y=0 nozzles to y=70. Good. Engine section y=2..7? nozzles y=0..2. Fine. Rocket bottom is nozzle exits at y=0. But group position alt. Good. Height 70.

Nozzles: 9 bells? Use cone geometry radius 0.25 to 0.4 height 2 at positions grid (center, 8 around). Add dark material metal. Each nozzle at y=1? Position y=1 (cylinder centered). Need under engine section. Use cone orientation? `CylinderGeometry(0.25,0.45,2,16,1,true)` open? Position y=1.0. Good. But rocket body should not block? Fine.

White body with markings: Use canvas texture with flag and lettering. Need apply to body cylinder. We can create canvas texture 1024x1024 with white background? Actually body material white, texture includes markings maybe transparent? Could create CanvasTexture with base white and black flag/lettering placed. Use it as map on body. But cylinder UV wraps. Body material MeshStandardMaterial({map: bodyTexture, roughness:0.35, metalness:0.0}). Canvas 2048x1024, fill white (or slightly off-white), draw US flag on left and "FALCON 9" text vertical? Need no external font; canvas uses built-in sans-serif. Drawing flag with rectangles/stars? Can draw stripes and blue canton. Lettering "SPACEX" maybe. Need markings. Use font "bold 80px sans-serif". It's not external asset; browser font. Fine. Texture should tile around cylinder. It maps around entire circumference. Need ensure flag appears. Cylinder UV maps around circumference; body cylinder height 40. Canvas aspect 2:1. Draw flag at x maybe 200, y 500, lettering. Text vertical? Use rotate? Canvas coordinate. Fine. Use white background with black text. The body base white. Body texture includes white. Could use map only for markings; but map includes white. Good.

Need physically based materials. Use metalness/roughness. Interstage dark gray. Engine section darker. Nozzles dark metal.

Need rocket orientation pitch. When rocket rotates, plume should align. The rocket group position includes x downrange and alt. The camera look at center. Need maybe update rocket group rotation.z = -pitch. But engine plume points in world: direction from rocket local -Y after rotation. Compute `thrustDir = new THREE.Vector3(Math.sin(pitch), Math.cos(pitch), 0)`? Since rocket rotates -pitch around z, local +Y maps to (sin pitch, cos pitch). Thrust along +Y. Plume opposite = (-sin pitch, -cos pitch). Good. Rocket group rotation.z = -pitch. But the rocket group's origin at base; rotation should rotate entire rocket about base. Fine in flight. But at launch pitch 0. Good.

Physics: Need horizontal velocity from thrust component. With pitch angle, vertical thrust component T*cos(pitch), horizontal T*sin(pitch). Gravity vertical negative. Horizontal no drag maybe. Need integrate. No atmospheric drag mentioned. Use simple. Need mass. Need fuel burn. At t<200 mass linearly to dry. The thrust limited to 3*m*g0. At t=0 T=7.017e6 N, m=550k, a = T/m - g ≈ 2.943 vertical; horizontal 0. Good. After pitch, horizontal acceleration positive. Need alt not below pad. Integrate velocity. `vy += (T/m*cos(pitch) - g(h))*dt; vx += T/m*sin(pitch)*dt; x += vx*dt; alt += vy*dt;` Note if on pad and vy negative set alt=0 vy=0. At t reset alt=0. Could rocket "cannot go below pad"; if alt<=0 and vy<0. Good.

Need t advances dt. When burn ends, thrust 0, gravity, ballistic. Pitch defined. Flight lasts minutes. At 200s after burn: altitude maybe? Let's estimate. Thrust ~1.3 m0g; average acceleration maybe high. At t=150 pitch 0.5. Vertical acceleration net ~? Mass decreases from 550k to 330k at 100s. Thrust maybe 7.017M constant; acceleration ~20 m/s2 at 100s minus g=10.4 => 10 m/s2. Accumulate huge velocity. Alt at 150 maybe >100km? Let's rough: liftoff acceleration 2.9 to maybe at t=50 mass 467.5k thrust 7.017M -> 15.0 m/s2 - 9.6 =5.4. Average vertical net maybe 5; altitude ~0.5*5*50^2=6250m. At t=100 mass 385k ->18.2-9.5=8.7; velocity maybe 500m/s; alt ~20km. At t=150 mass 302.5k ->23.2-9.1=14.1; velocity maybe >1km/s; alt ~70km. At 200 mass 220k thrust limited 6.47M ->29.4-8.8=20.6; alt >200km. Good. Flight lasts minutes. Need not crash into pad. Fine. At 200s thrust 0, decelerate? horizontal speed. Could reach space. Need maybe horizontal position enormous: integration of vx. Pitch 0.5 -> horizontal thrust component ~0.48*7M=3.36M / mass ~ at 150=11.1 m/s2; horizontal velocity accumulates ~1000m/s, x ~100km. Fine.

Need state().vel: likely vertical velocity? "vel (m/s)" maybe speed? They also ask speed (total speed). They list `vel` and `speed`. Could set vel to vertical component? Hmm state(): { t, alt, vel, acc, pitch, speed }. They explicitly list speed separate. So vel likely vertical velocity. Use vy. `acc` net vertical acceleration. `speed` playback time scale. Good. `speed` is playback speed, not rocket speed. They also mention overlay velocity. Use `vel` or total? Overlay can show total speed using Math.hypot(vx, vy). Good.

Need trail points: one per step call. Use trailing world points. Need push after each step call, even dt=0? If dt zero, still one point? "one per step() call". Do exactly one per call, regardless. If dt negative? any dt maybe positive. We can treat negative as 0 maybe. Push point. Need step calls with dt. Use substeps. If dt huge, simulate. If dt=0, point duplicate. Fine.

Need reset: t=0, rocket on pad, trail emptied same array object. Also reset x, vx, vy, alt, pitch, acc, state. Clear viewer choice speedChoice=null. paused? Probably paused remains? Requirement reset clears viewer's choice. Could set paused false? Maybe. Need reset smoke/visual? reset should maybe clear trail and rocket. Visual reset smoke? We can implement reset simulation and call `resetVisuals()` to clear smoke/particles, camera? Requirement only sim. But for view, reset should reset rocket and perhaps smoke/trail. We'll call reset visual arrays. Need speedChoice null. Set rocket base.

Need "paused: boolean (when true, the render loop does not call step())". Add property paused false. If paused true, no sim step. Could add keyboard 'p' toggle, maybe overlay button? Not required. But can include Pause button? It says three buttons for speeds. Could include pause button but overlay small. Maybe no. But need paused property accessible. Could add P key toggles. Fine.

Need window.__rocket type. Strict TS: define interface. Assign `(window as any).__rocket = rocket`. But maybe use `window as unknown as {...}`. Since `window as any`, okay. Need `__scene`, `__camera`, `__renderer`. Set __ready after first frame.

Need no external assets. Canvas textures generated. Use CanvasTexture. Need be careful with canvas creation in TS: `const canvas = document.createElement('canvas'); const ctx = canvas.getContext('2d'); if (!ctx) throw...`. Return texture. CanvasTexture colorSpace = THREE.SRGBColorSpace for albedo. For roughness? Use simple.

Need procedural textures:
- Concrete texture: canvas 512, fill gray, draw noise speckles, cracks. Use repeat wrapping, repeat e.g. 4x4. Use map and maybe roughnessMap? Could create bump? Use map. For concrete pad material map. Need physically based. 
- Ground vegetation texture: canvas 1024, green base with noise, patches. Use repeat maybe 50x. But large plane with map. Use `THREE.RepeatWrapping`.
- Ocean texture? Could use shader material or CanvasTexture with blue gradient. We can create a simple MeshPhysicalMaterial with color, roughness and maybe normal/no. Add fog. Maybe add waves via shader. Not necessary.
- Smoke texture? Use shader radial no texture.
- Markings texture as above.

Need scene lighting: Sun directional light with shadows. Hemisphere light. Sun at direction. Use `DirectionalLight` color warm, intensity 3? ACES tone mapping; set exposure maybe 1.0. Shadow camera large, mapSize 2048. Need shadows from sun. Position at (-? sun direction). For sky, sunDirection vector. Let's set sun position direction at (0.3, 0.8, 0.2) normalized? Sun over ocean? Need shadows. Directional light at e.g. (20000, 30000, 10000). Shadow camera near/far. But shadow camera target origin. Shadow only near pad. Use directional light target rocket/pad. Shadow camera left right ±100 etc. For launch pad. Since light position huge, shadow camera frustum? Directional light shadows relative target; set shadow camera left/right ±100, top/bottom ±100, near=1 far=500. But light is far. Actually shadow camera placed at light position and looks at target; near/far from light. If light at distance 40000, far must cover. Need set light position not too far maybe (500, 800, 300) for shadows near pad; directional light direction consistent. Use `sunLight.position.set(300,500,200)` relative world; target origin. Shadow camera near=1 far=1000. But sky sun direction should match. Directional light direction from sun to origin is (-300,-500,-200). For sky, sunDirection is towards sun = normalize(300,500,200). Good.
- Sun light intensity maybe 3.5. Hemisphere sky color pale blue, ground green, intensity 0.5. Ambient? Use HemisphereLight.

Need shadows: pad, tower, rocket cast/receive. Buildings. Set `castShadow` on rocket meshes, tower. Ground receive. Shadow map. But many meshes. Fine.

Need bloom: composer. Renderpass, bloom. Need perhaps OutputPass? In newer three, EffectComposer with RenderPass and UnrealBloomPass; output color? Since renderer outputColorSpace and toneMapping, composer passes might handle? Standard examples: use RenderPass, UnrealBloomPass, OutputPass. Could import `OutputPass` from 'three/addons/postprocessing/OutputPass.js'. To ensure tone mapping and color space. Use OutputPass. The composer render. Need set bloom threshold etc. Add OutputPass at end. `composer.addPass(new OutputPass())`. Yes. Type available.

Need renderer `toneMapping = THREE.ACESFilmicToneMapping; toneMappingExposure = 1.1`. `outputColorSpace = THREE.SRGBColorSpace`.

Need star field opacity based on altitude. Need sky update. `skyMesh.position.copy(camera.position)`; starGroup.position.copy(camera.position). For sky shader uniform altitude = rocket.state().alt. Also camera altitude? Requirement sky drive from rocket altitude. Use rocket alt. Good. At 70km stars appear. `starOpacity = smoothstep(70000,100000, alt)*0.8` maybe at 100km clearly. Wait requirement stars appear above about 70 and clearly visible above 100. Use start smooth at 70km. At 70 opacity maybe 0; at 100 opacity 0.8. Use `Math.max(0, Math.min(1, (alt-70000)/30000))`. At >100, 1. Great. Stars visible. Need sky black at 100km. Use altitude uniform. At 100km sky nearly black. `high = clamp(alt/100000)`. At 100km, high=1; top color black? But horizon in space could still some atmosphere if looking down. The requirement says from blue at ground to black at 100km. Use black. At 100km high=1, all black except sun. Good. At 70km sky dark blue. Use smoothstep(0,100km, alt). But at 50km still dark bluish. Fine. Need atmospheric scattering. Own shader with sun glow. Good.

Need sky fragment shader compile strict? It's GLSL string.

Let's write sky shader:
Vertex:
```
varying vec3 vDir;
void main(){
  vDir = normalize(position);
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0);
}
```
Since sphere centered at camera, position direction. But modelMatrix includes translation. If skyMesh is at camera, local position normalized still direction. Use position normalized. Need maybe vDir = normalize(position). Good. For sphere radius 1? Use SphereGeometry(1, 32, 16) scaled? If geometry radius 1 and mesh scale huge? But if mesh position copy camera and scale 500000, local position normalized unaffected. Need sphere radius 1 and scale 500000? Or geometry radius 500000. Use SphereGeometry(500000, 64, 32). Position local normalized. Fine. Since camera inside. 
Fragment:
```
uniform vec3 uSunDirection;
uniform float uAltitude;
uniform vec3 uGroundColor; ...
varying vec3 vDir;
void main() {
  float high = smoothstep(0.0, 100000.0, uAltitude);
  float h = pow(max(1.0 - max(vDir.y,0.0),0.0), 3.0);
  vec3 groundZenith = vec3(0.12,0.28,0.55);
  vec3 groundHorizon = vec3(0.65,0.75,0.82);
  vec3 space = vec3(0.0,0.0,0.005);
  vec3 col = mix(groundZenith, groundHorizon, h);
  col = mix(col, space, high);
  float sunDot = max(dot(normalize(vDir), normalize(uSunDirection)),0.0);
  float halo = pow(sunDot, 8.0)*0.25 + pow(sunDot, 128.0)*0.6;
  float disk = smoothstep(0.9995,0.9999,sunDot);
  vec3 sunColor = vec3(1.0,0.85,0.6);
  col += sunColor * (halo + disk * 2.0) * (1.0 - high*0.5);
  // subtle haze near horizon
  gl_FragColor = vec4(col, 1.0);
}
```
Need sky at ground bright but under ACES. Maybe set colors >? Fine. tone mapping applied.

Need stars: Points positions random on sphere radius = 450000. Use `PointsMaterial({color:0xffffff, size:1.3, sizeAttenuation:false, transparent:true, opacity:0, depthWrite:false, blending: AdditiveBlending})`. But with additive and black sky good. Stars size fixed pixels. Need vary brightness? Could create colors. PointsMaterial vertexColors true; random color white/blue/yellow. Fine. Set `map` none. `fog=false` maybe. PointsMaterial.fog? Set fog=false. Need stars render behind? Set depthWrite false. Since sky sphere radius 500000, stars radius 450000 inside, but camera center same. Depth test false? If depthTest true, star points at distance 450000 and sky at 500000? Sky renderOrder -1000 drawn first, no depth write (depthWrite false). Then stars. Rocket might occlude? depthTest true will occlude by rocket if closer? Since rocket depth written. Stars drawn after but depthTest true; rocket depth in buffer. Stars behind rocket reject. Good. However sky depthWrite false means no depth. Good. Stars depthTest true. Need render order maybe -999.

Need starGroup.position.copy(camera.position). Points local positions on sphere. If camera moves, relative directions fixed. Good.

Need camera far > sky radius; set far=2e7. Sky radius 5e6? Use sky radius 5e6, far 2e7. Stars radius 4e6. Fine. Camera altitude maybe up to 100km. Inside.

Need trail line: The trail points at heights up to maybe hundreds km. `BufferGeometry` dynamic. Need maybe far. Use `THREE.Line` with positions. When trail length grows, we can allocate large buffer e.g. 5000 points; update. But trail one per render frame. Flight duration sim maybe minutes at speed 30. Number of calls? Render 60fps -> at x30 0.5 sim s per frame. 200s burn ~400 frames. Then ballistic maybe minutes. Trail can grow over thousands. Allocate 5000. Could be okay. But if tests call step many times, trail may grow > max. Need dynamic. Simpler create geometry with Float32Array max 10000. On each frame fill up to min. If more, use last 10000? Trail array itself can grow. Need for tests maybe. Use buffer size 20000. Update. Fine. But if trail array length > max, only draw last N. Maybe allocate based on trail length? Could rebuild occasionally. Use max 20000. Each point y. Use line. But line over huge distance may be thin. Add Points geometry with trail drift. Use same positions. Need update `trailPuffs` positions and alpha? PointsMaterial opacity global. Could fade with altitude? Maybe.

Contrail should "stays in sky and drifts slowly". We can compute visual drift from age. For each trail point i, age = currentT - trailAges[i]. Drift x += windX * age? But at low altitude. Use `dispX = Math.sin(age*0.01)*age*0.5`? Actually drift slowly. Need not modify trail array. Use display positions. For line and points. Wind direction maybe +z? Use `x + age*0.2*Math.sin...`, `z + age*0.15 + Math.sin(age)*...`. At high altitude, contrail? A white line. Need fade old points? Hard with line material. Use vertex colors with alpha? LineBasicMaterial vertexColors; alpha not per vertex in core? Could use custom ShaderMaterial for line with color/alpha attribute. But simple enough. Use `LineBasicMaterial` with opacity 0.5. Points fade not per. Could use PointsMaterial opacity fixed. Good.

Need smoke points system implementation.

Let's plan classes/objects:

Globals:
```
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(55, aspect, 0.5, 2e7);
const renderer = new THREE.WebGLRenderer({antialias:true, powerPreference:'high-performance'});
...
```
Set camera initial position, lookAt.

Sky mesh, stars.

Rocket group. Need create rocket.

Physics and state.

Overlay: create div fixed top-left, style monospace, background rgba black, color white, padding, buttons. The overlay should not have external fonts. Use system fonts. Show:
```
<div id=telemetry> T+ 00:00.0 | ALT 0.00 km | VEL 0.0 m/s</div>
<div>Speed x1</div><button>x1</button>...
```
Need update overlay each frame. Buttons append. Use CSS. Need key listeners.

Also maybe hint bottom. Not necessary.

Camera update each frame. Need compute desired camera. Use state alt and rocket x/y. At alt < towerHeight 80: desired = ground camera (maybe -55, 3, -55) but rocket x moves small; target at rocket center. At alt >= towerHeight: desired = chase offset relative rocket base. Need smooth. Use `camera.position.lerp(desired, 1 - Math.exp(-3 * dt))`. For target also smooth: maintain `cameraTarget` vector and lerp. Then camera.lookAt(target). At first frame, set directly? Need initial camera close. Set initial camera position ground. Good. Smooth transition. Need camera chase within 100m. Desired chase offset `new Vector3(55, 20, -55)` length 81. But rocket center y = alt + 35. Camera position y = alt + 20? Looking at alt+35, angle. Need not too low. At high altitude, camera at rocket base + (55,20,-55), distance to center ~sqrt(55^2+(-15)^2+55^2)=79. Good. Need camera near rocket. Could choose offset based on rocket's pitch? At high pitch .5, plume extends sideways; offset maybe. But okay.

View of coast, curve Earth from near rocket: At high alt, camera look at rocket center; only sky/rocket/plume. The coast below not visible unless camera target/offset allows downward view. If camera is at same altitude as rocket base +20, looking at center (alt+35) slightly upward; ground far below not in view. Requirement "so the rocket, its plume and the view of the coast, the curve of the Earth and then space are seen from near the rocket all the way up." Need camera see coast at altitude. We can position camera slightly above and look at rocket plus maybe background with Earth horizon. If camera near rocket, below is plume and ground. But camera looking at rocket center may not see coast. Maybe choose chase offset below rocket? A chase plane near rocket would see rocket and Earth below if camera above rocket and look down at rocket? But then rocket maybe against Earth. Need keep rocket in frame. We can make camera offset above and to side, look at rocket center; Earth horizon could appear at lower portion if camera high and looking slightly downward. At altitude e.g. 100km, camera near rocket at y=alt+20, looking at rocket center y=alt+35 (upwards), so horizon below not visible. But the camera's downward field of view maybe 27°; horizon at altitude is far below (angle -?); not visible. To see Earth curve, camera should be above rocket looking down. But requirement "viewer travels with it, close to rocket ... so rocket, plume and view of coast, Earth curve and space are seen." Maybe camera should orbit/angle. Could gradually move to a higher vantage as altitude increases, looking at rocket while Earth visible below. For "chase plane" close, could be at rocket altitude plus 30m and looking at rocket center, but with wide FOV maybe Earth not. Alternatively camera offset to side and slightly below? If camera below rocket (e.g., 60m below center) looking up, Earth below behind? Not. To see Earth, look direction must have downward component. Maybe at high altitude camera offset above rocket and target rocket center with camera position above: e.g. camera at alt + 100, target alt+35; view downward 65m over 80m distance ~39°, with fov 55, Earth horizon may be within lower part if high enough. At 100km, horizon is ~? Earth angular size huge. The horizon line relative to local horizontal is slightly below. If looking down 39°, Earth below visible. But camera distance above rocket 100. That's within 100? We can use offset `(55, 60, -55)` from center? Distance 94. Camera above rocket center 60m, look down, sees Earth. But rocket is 70m tall; if camera above, near center? Might look down at rocket, good. At low chase, camera above rocket maybe. But "within about 100 m" okay. Need see plume downward too. Camera above rocket (base + 80) looking at center 35: downward 45m; plume extends below. Could see Earth. But initial chase transition from ground below. We can choose desired chase offset = (70, 45, -70) from rocket base? Camera y=alt+45, look at rocket center alt+35: slightly downward 10m over distance ~100; not enough. Maybe camera y=alt+75, look at rocket center alt+35: downward 40m over 105, angle 20°, still sees some horizon at lower edge maybe. At altitude 100km, horizon angular depression = sqrt(2h/R)=sqrt(0.032)=0.18 rad=10°. FOV 55 half 27.5; if look down 20°, horizon at -10° relative horizontal is 10° above view center? Wait camera view center points down 20°; horizon direction is -10° (below horizontal). Relative to center = +10° (above center). Earth fills below horizon, so lower part from center? Actually horizon is at -10° elevation; looking center -20°, horizon appears above center by 10°. Earth below horizon appears below, in lower part. So visible. At 300km horizon depression 17°, center down 20, visible. Good.

Rocket at center? If target rocket center, camera above, rocket seen below center. Good. At ground initial camera low, then transition smooth. Chase desired: rocket base + (60, 80, -60) maybe distance from rocket center sqrt(60^2+45^2+60^2)=95. Camera y = alt+80, target alt+35 => down 45 over distance 95 => 25°. Earth horizon visible. But camera may be above rocket, rocket fills lower frame. Plume extends down. Good. However "close to rocket (within about 100 m)" base difference magnitude sqrt(60^2+80^2+60^2)=119 > 100. Distance to center 95. Requirement within about 100m; use offset (50,65,-50): base dist 96, center dist sqrt(50^2+30^2+50^2)=80. Good. Camera y=alt+65; target alt+35 => down 30 over ~83 => 20°. Nice. Use offset (50,65,-50) from base. To look at center. Rocket base to camera 96. Good.

But at ground transition, chase starts alt>80; camera at alt+65=145m; distance from rocket base ~96. Smooth from ground camera y=4 to 145, could be large jump? Smooth over seconds. Fine. Could use transition interpolation over altitude? Use damping.

Maybe camera offset should rotate to see rocket from side and plume; fixed world offset. Rocket downrange x increases; camera offset x=50, z=-50. Fine.

Need at high altitude see Earth curve: camera above rocket center by 30m, horizon. But Earth surface far below; camera look at rocket center (20° down) sees Earth horizon maybe. At very high (100km), Earth horizon is 10° below local horizontal, which is 10° above look center? Let's compute look center elevation -20°. Horizon elevation -10°. It's above center by 10°, within fov. Earth from -90° to -10°. So lower half. Good. At 300km, horizon -17°, relative center +3°. Good. At 1000km, horizon depression -sqrt(2h/R)= -? h=1000km, R=6371, sqrt(0.314)=0.56 rad=32°, but horizon direction -32°, relative center -12° (below center), Earth fills lower. Still visible. At 100km, horizon above center? Wait center pointing down 20°, horizon at -10° is 10° above center, so Earth occupies lower but horizon above center. Hmm Earth fills from horizon downward to nadir; the visible Earth is below horizon, which is at -10°, so from -10 to -90. The camera center at -20, so Earth intersects center and below, horizon slightly above center. So rocket at center? If target rocket center at center, horizon is 10° above target? That may put rocket against Earth. Fine.

Need smooth camera target maybe look at rocket center. At high, Rocket against sky? Actually if horizon above center, the background around rocket center might be Earth (since center -20 below horizon -10), yes rocket against Earth. Good. At later high, rocket against space? At 100-200km horizon -10 to -14, center -20, still Earth. At 500km horizon -23, center -20, horizon below center; center space with Earth lower. Good. Nice.

Need update rocket visuals and plume.

Smoke particle system:
We'll define arrays:
```
interface SmokeParticle { x,y,z, vx,vy,vz, age, life, size, alpha, color? }
```
We need per-particle attributes for Points. Use capacity e.g. 700 particles. Use Float32Array positions (capacity*3), sizes, alphas, colors? We can use one color uniform? Smoke white/gray. For per-particle color maybe not needed. Use uniform color maybe light gray. But flame smoke lit by orange? Could use vertex colors? Simpler uniform color white with alpha. But smoke can be tinted. Use `uColor` uniform vec3(0.9,0.92,0.95). For smoke. Plume separate additive with color per particle maybe.

Implement particle pool fixed. `smokeParticles: SmokeParticle[]` active. Spawn while active count < capacity. Each particle at origin from trench sides. Need geometry attributes. Update each frame:
- if active simulation not paused? Smoke should continue with sim time, not render? Use sim time delta? When paused, smoke can still drift visually? Use render delta for particle motion but spawn based on sim time? Requirement motion delta. Smoke animation can use delta. But if simulation paused, rocket doesn't move; smoke might still drift? Fine use render delta. But if sim speed 10, liftoff events progress; smoke spawn should track sim time not render. Could update smoke using render delta * (rocket.state().speed maybe) for physics? Smoke is visual; but need dense at liftoff. Use render delta independent. However if simulation time speed 10, burn 200s occurs in 20s real; smoke spawn rate should increase. Use sim delta? Could update smoke with `dts = Math.min(delta,1/30)*speed`? But smoke particle motion should be visible and not too slow. At x30, smoke evolves fast. Hmm. Since flight playback sped up, smoke should also be sped up? Real-life smoke billows over seconds; at 10x it appears fast. Maybe okay. But requirement motion uses delta/elapsed. Use `dtVisual = Math.min(delta, 1/30)` for smoke smoothing, but spawn based on sim t. Need generate smoke quickly. Use spawn rate per sim time. Update particle age by visual delta? If speed high, smoke persists longer? Not critical. We can update smoke with `delta` (real) for softness; spawn when sim t < 20 or burn. If sim time jumps, many particles. Need not update physics of smoke with speed. The large smoke cloud at liftoff will form over real seconds; that's fine. At t<10 speed 1. At t=10, speed 10, rocket leaves. Smoke continues. Good.

Need start smoke at reset? On liftoff, spawn immediately. Use rocket sim t. In animation, if t < 20 and thrust active, spawn. At t=0 before step maybe spawn. At reset, smoke clear. When sim t > 0, spawn. But t may jump from 0 to 10 quickly. We can spawn rate based on `simT` and deltaReal. Use accumulator. At t<5 spawn lots. `if (rocketSim.t < 25 && rocketSim.t < 200)` spawn. But at frame t 0, step advances ~0.016*1; spawn. Good. Need also spawn at ignition perhaps before step. In first frame, t=0.016. Fine.

Create smoke particles from trench ends. Flame trench along z with ends at z=±25? Smoke exits along ground. We define trench orientation along z from -30 to 30 at x ±? Actually two trenches? Falcon 9 flame trench likely one trench. Let's make trench along z on both sides? Hmm. Rocket at center. Flame trench beneath launch mount; exhaust exits sideways through trench. Use two trench exits at x=-20 and x=20? Need smoke rolls sideways out along ground. Simpler: two trench openings at x ±18, y=0.5, z=0, with exhaust exits along x (outward) and maybe z random. Smoke spawns at x=-18 and +18? But rocket at center. Could spawn at trench ends z=±28 and x=0. Let's set two trench channels along z at x=-12 and +12? Smoke exits both ends. Use spawn positions from trench ends: `x = ±12?`; `z = ±25?`. Hmm.

Need visually show smoke rolling sideways out of flame trench along ground. Spawn near pad sides along ground: positions around x=-25,+25, z random, or z=-30,+30. Velocity outward horizontal. Use random side. Let's spawn from trench exits at x=-22 or +22, y=2, z random ±10? Exhaust rolls outward along x. Also spawn from z ±25. Use multiple positions. Smoke should billow. We'll spawn `x = side * 20` (side ±1), y=1, z=(rand-0.5)*30` with vx=side*(8+rand*10), vz random ±5, vy small 1. Then buoyancy accelerates upward after age, and horizontal drag. It rolls sideways then rises. Good.

Need pad concrete top y=0. Smoke particles start y=1. Good.

Smoke update: 
```
age += dt;
size += dt*?; vy += buoyancy*dt*(age>0.5?); vx *= drag; y += vy*dt; 
if y<0.5 y=...
alpha = (1-age/life)*...
```
Need size growth. `size = startSize + age*6`. Life 6-12s. At speed sim 10, burn 200 in 20s real; smoke maybe still. Good. Need alpha fade. Use alpha * flicker. Use soft particles. Need colors gray. Use maybe smoke color white. We can have per-particle alpha. Use `aAlpha` attribute. Need gl_PointSize clamp. For size in meters maybe start 6, grow 20. At z=60, pixel size 20*500/60=166. Good. For many particles overlapping. Use normal blending. `depthWrite=false`. Need sort? Points not sorted per particle, overlap order fixed but blending order in one draw? GPU draws points in order. It's okay.

Plume system: Could use a Points object with capacity 250. Update each frame with positions relative to rocket base and direction. Use per-particle size, alpha, color. Need additive. Because additive with alpha. Use custom ShaderMaterial similar but with vColor. We can use `blending: THREE.AdditiveBlending`, `transparent:true`, `depthWrite:false`. Fragment use radial alpha. Additive. Need maybe `toneMapped`? Custom shader tone mapping? If using ShaderMaterial, renderer tone mapping applies? For ShaderMaterial, it does not include tone mapping chunks unless we include. In three, ShaderMaterial by default not tone mapped? Actually WebGLRenderer applies tone mapping to built-in materials via shader chunk. Custom raw ShaderMaterial won't unless `toneMapped` true and fragment includes? Need to include `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` at end? For custom shader materials, renderer does not automatically inject tone mapping? It can with `ShaderMaterial` and `#include`. Need for sky and points maybe. Simpler set `toneMapped: false`? But bloom. Hmm. Could use MeshBasicMaterial for sky? But custom shader. We can include tone mapping/colorspace. Need colors consistent. Add to all custom fragment shaders:
```
#include <tonemapping_fragment>
#include <colorspace_fragment>
```
Actually chunk uses `gl_FragColor`. Need after assignment. For ShaderMaterial, these chunks are available? Yes. `#include <tonemapping_fragment>` uses toneMappingExposure uniform? The renderer injects. Should work. But for Points smoke, if tone mapped, alpha? Tone mapping with alpha unaffected. We can include. However custom ShaderMaterial has no fog. Fine.
Need for sky, use tone mapping. Good.

But custom shader with alpha and `#include <colorspace_fragment>`? Output color space conversion. For transparent smoke, okay. Need set `gl_FragColor = vec4(vColor, alpha); #include <tonemapping_fragment> #include <colorspace_fragment>`. Good.

Need uniform `uPixelScale` for points. Compute based on renderer height and camera fov. On resize update:
```
const pointScale = window.innerHeight / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov)/2));
```
But gl_PointSize uses canvas drawing buffer height? Renderer size uses CSS pixels? `gl_PointSize` uses drawing buffer pixels. With devicePixelRatio pixel ratio, use drawing buffer height? Use renderer.domElement.height? `renderer.domElement.height` maybe includes pixel ratio? Three sets canvas width = width*pixelRatio? Actually `renderer.setSize` sets canvas width = width * pixelRatio? It uses _width and setSize with pixel ratio? Need use `renderer.getDrawingBufferSize` or `renderer.domElement.height`. In points shader, uPixelScale should be drawing buffer height / (2 tan fov/2). We'll compute `const bufferHeight = renderer.domElement.height;` after setSize. But pixel ratio. If pixel ratio 2, gl_PointSize in actual pixels. Use buffer height. Good. Set uniform per resize. The visual size at high dpi maybe too large? Fine.

Need point shader `gl_PointSize = aSize * uPixelScale / max(1.0, -mvPosition.z); gl_PointSize = clamp(gl_PointSize, 1.0, 1024.0);` Actually if size diameter. Good.

Need shader attributes. For smoke: attributes `aSize`, `aAlpha`. Vertex `vAlpha = aAlpha;`. uniform color. Fragment radial. For plume: attributes `aSize`, `aAlpha`, `aColor`. Need buffer attributes updated. `BufferGeometry` with position, aSize, aAlpha, aColor. Need set usage dynamic. Need include max count. We'll create fixed capacity and draw range. `geometry.setDrawRange(0, activeCount)`. Need set attributes needsUpdate. For deactivated particles, we can compact active count each frame? For smoke, maintain active array; remove expired by filtering, then fill attributes for first count. That is fine. For plume, generate fixed number every frame (e.g. 240) and set drawRange. No pool needed.

Need update smoke positions array each frame from active particles. Use active length. For each particle fill. Need active array filter. Good.

Need smoke spawn accumulator. Use `let smokeSpawnAccumulator = 0`. In animate, if sim t < 30 maybe spawn. Spawn rate e.g. 60 per second when t<10? Need large cloud. At 60 fps, spawn 5 per frame. Capacity 600. Use rate 80/s for first 10s, then 30/s until 30s. Use `spawnRate = rocketSim.t < 15 ? 80 : 30`. But at t after 30, maybe. The exhaust continues to ground. Use if rocket alt < 1000 and t<200. Spawn rate 40. Need large. At 600 capacity and life 8s, rate 80/s = 640 particles, fine. Use capacity 700. At t<10, rate 100, spawn 10s*100=1000 > capacity but expired. Fine. Need initial cloud. Maybe at first frame spawn 50 particles immediately? Could call `spawnSmokeBurst(40)` at reset? On reset, not. At animation first frame, spawn many based on delta? delta .016*80=1.3 per frame. Too slow to make initial cloud. Add if t < 0.2 spawn extra burst e.g. 40. Or use spawn rate high 300/s for first 2s. 5 per frame. Over 2s 600 particles. Fine. Need large billowing cloud quickly. Set `spawnRate = simT < 8 ? 250 : simT < 40 ? 60 : 0` when alt < maybe? At 60fps, 4 particles/frame; over 8s ~2000 but capacity and life 10s, capped. We can spawn 4 per frame, active 700. Good. Need not too many update? 700 okay.

But at speed 1 until 10s, 8s real. At 10s speed jumps to 10, t increases 0.16 per frame, 200s burn in 20s. Smoke spawn while t<40 (sim) maybe 30 real? Actually t<40 includes 10..40 sim 30 sim s /10=3 real s. So okay.

Need "steam" white clouds. Smoke color white. Maybe add water vapor, white.

Need plume update:
- Determine thrust active if sim t < 200 and maybe T >0. If paused? Plume still if current state t? Use visual state. If burn ended, plume gone. No thrust after burn. Good. But at t reset, thrust. The plume should be on. Use flame intensity based on thrust. At high altitude plume. 
- `plumeLength = 30 + Math.min(alt/5000, 1)*120;` maybe at 0 length 40, at 5km 160. Air thinning -> grows. Use `const length = 25 + Math.min(alt / 8000, 1) * 150 + Math.min(Math.max(alt - 30000,0)/100000,1)*200;` Up to 375m. But camera close to rocket, huge point size? Plume points spread downward, visible. Fine.
- `width = 4 + Math.min(alt/5000,1)*15;` at ground 4.5, high 18. 
- For each of 220 particles: `u = Math.pow(Math.random(), 0.7)`? Need distribution along axis. Use deterministic random arrays? Using Math.random each frame flickers. Fine but motion? Use elapsed in noise. Need flicker. We can generate with Math.random every frame; plume flickers. Good.
- position: `base + plumeDir * (u*length) + sideOffset`. Need lateral jitter. Use radial offset `r = width * sqrt(rand) * (0.2+u)`; random angle. But early near nozzle narrower. `r = width * (0.15 + u*0.85) * sqrt(rand)`. Direction perpendicular basis. Since plume direction is in xy plane; z is lateral. Use basis `side1 = (cos(pitch), -sin(pitch),0)?` Actually plumeDir = (-sin p, -cos p,0). Perp in xy plane = (-cos p, sin p? or cos p?) Let d = (-sinP, -cosP,0). A perpendicular vector in plane: (cosP, -sinP,0)? Dot = -sinP*cosP + -cosP*(-sinP)=0. yes. Side z = (0,0,1). Good. Use radial offsets.
- color fade: near u=0 white-yellow, u=1 orange. `colorNear = (3.0,2.4,1.2)` maybe bright; `colorFar = (1.8,0.3,0.02)`. Additive. Alpha near 1, far 0.4. Mach diamonds: brightness modulation along u: `diamond = 0.6 + 0.4*cos(u*length*? )` Actually near nozzle peaks. Add maybe every 6m: `bright = 0.6 + 0.5 * pow(0.5 + 0.5*cos(distance*Math.PI/6), 4)`; For u distance. Need maybe. Could add separate brighter particles at distances 2, 7, 12. We can create 220 particles; some get brightness based on `cos(distance*0.8)`. Good.
- size: near 1.5m, far grows 8m? Plume width. Use `size = 2.0 + u*8 + Math.random()*3`; core near. Additive.
- alpha `0.9 * (1-u*0.55) * flicker` and diamond. Need white core. Use color multiplied.
- Need flame core at nozzles blinding white-yellow. Add a bright `PointLight` and maybe a sprite/glow. Use additive plume points cluster at base with size. Also can add `flameCore` sprite? Points. Maybe add 3 large additive sprites at nozzle using SpriteMaterial with radial texture and color white. But bloom. Use custom plume points. Could add a `Sprite` with canvas radial and additive at engine base, scale 10-20, opacity. But pointlight. Need "blinding white-yellow core at the nozzles fading to orange". Plume points colored white near base. Good.
- Mach diamonds: We'll use `diamond = 0.7 + 0.6 * Math.pow(0.5 + 0.5*Math.cos(distance * Math.PI / 8), 4);` near nozzle. Need visible white spots.

Need flame light flicker. `flameLight.position` near rocket base, `intensity = thrustActive ? (80 + 40*sin...)*flicker : 0`. In physical units? PointLight intensity maybe high. Three PointLight with physically correct? Renderer uses physicallyCorrectLights? In newer three, light intensity in candela? Default useLegacyLights false, intensity. Need set intensity ~2000? But ACES tone mapping. Let's use `PointLight(0xffaa44, 0, 200, 2)`? In modern three, point light intensity in candela? For scene units, use 300. Hmm. Standard `PointLight` intensity 100 at distance 10 might be bright. We can set 500. But shadows? No. The rocket should be lit from flame. Need maybe `flameLight.intensity = thrust ? 600 + flicker*200 : 0`. distance 150. Decay 2. At 50m, attenuation ~1/50^2 * 600? Actually physically correct attenuation. Might be dim. `intensity` maybe 100000? Need test? Three's PointLight intensity with decay 2 and distance? Illuminance ~ intensity / d^2 (if intensity in lm?). Sun directional intensity 3.5. For a point light at 30m to be comparable, intensity = 3.5 * 30^2 = 3150. So use 5000-10000. Need flickering orange lights pad/rocket. Use intensity 7000, distance 300. Good. At rocket body maybe 10m? Actually point light at base, body above 30m. Distance 30 -> 7000/900=7.8, bright. Good.

Need shadows from sun only. `flameLight.castShadow=false`.

Need pad lit by flame. Good.

Need smoke particles lit? Shader not lit. Uniform color.

Need "large billowing white steam and smoke clouds that roll sideways out of flame trench along ground and then rise." Done.

Need "the plume grows longer and wider as air thins; contrail stays in sky and drifts slowly." Done.

Need camera "smooth camera motion". Damping.

Need "The render loop calls step(min(delta, 1/30) * speed) when not paused." Exactly. Implement animate uses `if (!rocketSim.paused) rocketSim.step(Math.min(delta, 1/30) * rocketSim.state().speed);` But state().speed computed from t and chosen. Good. Note if t<10 speed 1; the step may increase t by .016. At crossing t=10, next frame speed 10. Fine. On reset with chosen speed, chosen speed applies even t<10. The requirement says speed is 1 for liftoff unless viewer chose speed. So chosen x10 at t=0 would step 10. Good.

Need overlay update using state. Buttons set speedChoice to 1,10,30. reset clears. Key 1,2,3. Need perhaps speed display. Mission data T+ time. Format T+ minutes seconds. Alt km, velocity total m/s. Show speed x. Maybe overlay has id. Need update `telemetryEl.textContent = ...` and `speedEl.textContent = ...`. Use buttons to set. Need set active CSS? Not needed. Need button click no focus? fine.

Need types for DOM elements. `document.getElementById` returns HTMLElement|null. Use createElement and append. No external HTML. Buttons. Need overlay element. Use `const overlay = document.createElement('div')`. Set style properties individually. Since strict TS, `style.cssText = ...`. Good.
Need `document.body.append(overlay)` etc. Canvas appended. But overlay must be after canvas. We can append canvas first then overlay. Body style. Need ensure overlay pointer-events maybe. Fine.

Need renderer canvas append to body. `document.body.appendChild(renderer.domElement)`.

Need shadow settings. Renderer.shadowMap.enabled = true; type = THREE.PCFSoftShadowMap. 

Need scene background? Set `scene.background = new THREE.Color(0x000000)` maybe; sky sphere covers. Could set color black to avoid flashes. But sky mesh covers. Use `scene.background = new THREE.Color(0x000000)`.

Need ground/vegetation textures. Let's write texture functions.

Concrete texture:
```
function makeConcreteTexture(): THREE.CanvasTexture {
 const c = document.createElement('canvas'); c.width=c.height=512; const ctx=c.getContext('2d'); if(!ctx) throw...
 ctx.fillStyle='#9a9a96'; fillRect...
 // mottling
 for i 0..2000 { const gray = ...; ctx.fillStyle=`rgba(${...},0.7)`; fillRect random small }
 // cracks
 ctx.strokeStyle='rgba(50,50,50,0.2)'; for i 0..20 draw random lines
 const tex = new THREE.CanvasTexture(c); tex.wrapS = tex.wrapT=RepeatWrapping; tex.repeat.set(4,4); tex.colorSpace=SRGB;...
}
```
Ground vegetation texture:
```
canvas 1024; base #5c6b3f; noise patches dark green/olive, roads? no. repeat 40,40. 
```
Need vegetation instanced. Create geometry maybe `SphereGeometry(2.0,5,4)` low poly squashed? Use `DodecahedronGeometry(2.5,0)`? InstancedMesh. Need scatter across land, not ocean. 800 instances. For each random x,z around pad within 4000, z<1800 (land), exclude near pad radius <60. Scale random, position y=0.5. Color green with slight variation via instanceColor? Could use material green and set instanceColor per instance. `InstancedMesh.instanceColor` support? Need setColorAt. Use MeshStandardMaterial vertexColors? Instanced color automatically if setColorAt? Need `material.vertexColors = true`? Actually InstancedMesh with instanceColor is handled if material supports? In recent Three, instanceColor used automatically. Could set. Simpler no instanceColor, use several materials? Use one green. Fine.
Need maybe bushes not too many. Use 800. Shadows? castShadow true? Many shadows expensive. Set castShadow false, receive false. Ground receives. Use InstancedMesh. Could cast shadow maybe not.

Roads: plane geometry strips. Use MeshStandardMaterial dark gray. Add road from pad to horizon, maybe x? Use large flat boxes at y=0.02. Need avoid z-fighting. Set y=0.02. Road along z from pad to coast? Place at x=20? Or from pad to inland. Add two roads: one from pad to south `z=-2000` maybe, one east? Use PlaneGeometry(width,length) rotated. Need horizontal. Use `PlaneGeometry` rotated -PI/2. Set position. Color dark. Add lane markings as thin white lines? Could. Use white dashed? maybe not.

Buildings low around: create 20 boxes with various sizes at random z negative maybe. Use MeshStandardMaterial white/gray. Add roofs. Could use a group. Need not too much.

Ocean: plane huge. Use MeshStandardMaterial color 0x1e4a63, roughness 0.18, metalness 0.1. But at horizon fog. Need maybe use MeshPhysicalMaterial with clearcoat? Could. Use a plane 100000x100000 at y=-1? Position z=2000 center? Actually from coastline z=1500 to far 200000. `PlaneGeometry(200000, 200000)` position z=100000, y=-1.5. But land plane might overlap. Use land plane from z=-10000 to 1500? Could create ground plane 100000x100000 centered at z=-50000? Ocean at z=100000. Need no overlap. But horizon and coast. Simpler:
- Land plane: 40000 x 40000 centered at (0, -0.2, -8000)? Its near edge z=12000? Hmm.
- Ocean plane: 200000 x 200000 centered at (0,-0.5,100000)? Its near edge z=0? Overlaps land. Since y lower -0.5 than land -0.2, land covers at coastline. Ocean extends from z=0 to 200000. Land covers z<1000? Land plane at y=-0.2 extends. Overlap hidden by y. Good. Create ocean plane centered z=100000, size 200000 => from z=0 to 200000. Land plane centered z=-15000 size 40000 => z -35000 to 5000. Overlap from 0 to 5000; land y=-0.2 above ocean y=-0.6, hides ocean. Coastline at z=5000 maybe. That means ocean starts visible at z>5000. Good. Pad at z=0. Ocean horizon behind pad at z=5000 not too far? Horizon 5km; good. But Florida coast maybe 1000. Fine. Need from camera low looking +z, ocean at horizon. Land plane extends to z=5000. Ocean from z=5000. Good. Could add a beach strip around z=4800, beige plane. Nice.

Set ground y=-0.2, pad top at 0 so pad raised. Ocean y=-0.8. Actually sea level lower than land? Florida flat. Set land y=-0.6, ocean y=-0.8, pad top y=0. Good. Need rocket at y=0. Ground plane y=-0.6, pad block y=-0.4? Let's define pad top 0. Pad box height 2 from y=-2 to 0? Ground plane y=-0.8. Pad top at y=0. Concrete pad box center y=-1 height 2 -> top 0, bottom -2. Ground plane y=-0.8. Pad slab sits. Good.

But rocket base y=0. Great.

Need roads on land y=-0.58 (just above ground). Buildings base y=-0.6.

Need launch tower from pad top y=0. Good.

Need lightning masts around pad from ground/pad? Place at x ±40,z ±40 with base y=0 maybe on concrete? Pad size 70x70, masts at corners. Use y=0 base. Good.

Need flame trench. Pad box size 70x70. Trench channels drawn as dark rectangles on top y=0.02. Use `PlaneGeometry(8,50)` rotated; at x ±12,z=0. If rocket base center x=0, trench channels on sides. But rocket engine exhaust goes through center? Maybe launch mount over trench. Add launch mount structure: a ring/gantry. Could add a rectangular launch mount under rocket with open? But rocket base at y=0, pad top y=0. Need rocket stands on pad. Could add small launch mount platform under rocket? But rocket base on pad. Maybe add a low metal support ring around base at y=0.5. Not necessary. Add trench openings along x sides.

Need smoke spawn positions align with trench ends. Use two side exits at x=±20, y=1, z random. Good.

Need tower lattice. Helper:
```
function addBeam(group, start, end, thickness, material) {
 const length = start.distanceTo(end);
 const geom = new BoxGeometry(thickness, length, thickness);
 const mesh = new THREE.Mesh(geom, material);
 mesh.position.copy(start).add(end).multiplyScalar(0.5);
 mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), end.clone().sub(start).normalize());
 group.add(mesh)
}
```
For lattice tower: 4 vertical beams at corners, horizontal braces every 8m, diagonals every section. Use BoxGeometry. Need 80m. Vertical beams. Use `addBeam`. Tower width 10.5, base y=0, top 80. At center x=-15, z=0. Vertices corners (x±5.25,z±5.25). Add horizontals at y levels every 8m. Add diagonals alternating. Add tower arms? Umbilical arms: 2-3 horizontal beams from tower to rocket at y=20,40,55. But rocket radius 1.85, tower center -15, distance to rocket edge ~13m. Add arm boxes from tower side (x=-10) to rocket (x=-2). Maybe. They should reach rocket. Use thin boxes. At y=30,45. Add a white umbilical arm? Use metal. Need not block too much. Could add.

Lightning masts: helper create a 3-leg lattice mast height 95, width 4. At positions (-45,-45), (-45,45), (45,-45), (45,45)? But pad size 70. Masts at corners outside pad maybe x ±55,z ±55. Use base y=-0.6. Height 100. Build vertical legs and diagonal braces. Thin cylinders. Need visible. Use `addBeam` with metal material. Four masts. Good.

Shadows: tower/masts cast. Many meshes cast. Fine.

Need rocket body markings canvas. Canvas texture size maybe 1024x512. Need cylinder UV. Draw white background, flag and text. Since texture wraps around full circumference. The body height 40. Marking should repeat once? It will wrap around. Draw flag and text at x around? Cylinder UV maps u around circumference 0..1. Draw text maybe across. Need flag not distorted. Could draw flag at x=700, y=200 width 150. Text vertical? Actually on curved body, text "SPACEX" reads horizontally around? A rocket marking usually vertical along body. We can draw rotated text. Canvas mapping horizontal = around circumference, vertical = along height. Text drawn horizontally in UV would wrap around circumference, not along height. We want text vertical along rocket? Real rockets have "SPACEX" vertically along body. In UV, vertical direction is canvas y, so draw rotated text 90° so letters stack vertically. Use ctx.save(); ctx.translate(200, 400); ctx.rotate(-Math.PI/2); ctx.fillText("SPACEX",0,0); ctx.restore(); This draws vertical along y. Need flag at x=600,y maybe. Flag horizontal. Fine.
Since texture map wraps, maybe flag appears multiple? repeat set (1,1). Good. Need body material white with map. Could use texture only body. For cylinder, cap? Use open-ended? `CylinderGeometry(1.85,1.85,40,32,1,true)` open? Need caps not. Use closed ends? closed false? If false no caps but upper interstage covers. Use open-ended to reduce. Set `openEnded=true`. Fine.

Need nose fairing: use `LatheGeometry` for ogive. Create points along profile from y=0 to 6? Since group at y=64 maybe. Or create cone. Need total 70. Could use `CylinderGeometry(1.85, 0.6, 6, 24)`? Top radius .6 not pointed. Add cone at top. Nose fairing maybe white. Use `LatheGeometry` points: radius profile from base 1.85 at y=0 to 0 at y=6. Use `Vector2(radius, y)`. LatheGeometry points (radius, y) rotate around y. Starting at y? Geometry centered? Lathe geometry y values. Use points from y=0 to 6. Then mesh position y=64. Good. Need cap? Lathe geometry. Fine. Could use `ConeGeometry(1.85,6,32)` which is pointed. White. Good. But nose fairing not exactly cone. Use cylinder 1.85 height 4 plus cone top 2? For Falcon 9 fairing is ogive. Use LatheGeometry.
```
const profile = [];
for i 0..20: const y = i/20*6; const r = 1.85 * Math.sqrt(Math.max(0, 1 - (y/6)^2))? At y=0 r=1.85, at top 0. 
```
Actually ogive: r = 1.85 * (1 - (y/6)^1.8) maybe. Use smooth. Lathe points from bottom to top. Put at y=64. Height 6. Mesh. Good. But LatheGeometry starts with y=0. fine.
Need fairing maybe dark tip? Add.

Interstage dark band: cylinder height 5, radius 1.86, dark gray, at y=47..52. Use mesh center 49.5.
Second stage white: 12m y=52..64.
Body first stage white: 40m y=7..47.
Engine section: use cylinder radius 1.9 height 5 y=2..7, maybe dark gray/white. Add.
Nozzles: 9. At base y 0..2. Use cone geometry open. Need positions around radius 1.2. Center nozzle at center? Falcon has 9 engines in octaweb. Use 1 center + 8 around at radius 1.1. But rocket body radius 1.85, nozzle radius 0.35. Good. Nozzles height 2.0, center y=1.0. Use `CylinderGeometry(0.22,0.42,2,16,1,true)` open. The wide end bottom? CylinderGeometry(radiusTop, radiusBottom, height): top at +Y, bottom at -Y. For nozzle bell, top smaller? Engine nozzle bell widens downward; top (toward rocket) radius .25, bottom .45. So radiusTop=.25, radiusBottom=.45. Good. Position y=1.0. Material dark metal, side double? open ended. Add. Need maybe nozzle interior? Add small glowing? No.
Need engine section bottom maybe at y=2; nozzles extend from y=0 to2. Good.

Need material shadows. Rocket castShadow.

Need rocket group position. At reset, group position set (0,0,0). Rotation 0.
Need update with state. `rocketGroup.position.set(s.x, s.alt, 0)`. But s state doesn't include x. Internal accessible? Need state has no x. We can use `rocketSim.x` internal. Use get. But for render, we can read `rocketSim.x`. Add internal properties. Need maybe expose only state. Fine.

Need sim object typed. Let's define:
```
type TrailPoint = { x:number; y:number; z:number };
type State = { t:number; alt:number; vel:number; acc:number; pitch:number; speed:number };
interface RocketSim {
 t: number;
 alt: number;
 x: number;
 vx: number;
 vy: number;
 acc: number;
 pitch: number;
 speedChoice: number | null;
 paused: boolean;
 trail: TrailPoint[];
 trailAges: number[];
 reset(): void;
 step(dt:number): void;
 state(): State;
}
```
Speed getter internal function:
```
function playbackSpeed(s: RocketSim): number { return s.speedChoice ?? (s.t < 10 ? 1 : 10); }
```
`state().speed = playbackSpeed(rocketSim)`.

Need pitch function monotonic:
```
function pitchAt(t:number): number {
 if (t <= 10) return 0;
 if (t <= 150) {
   const u = (t-10)/140;
   const smooth = u*u*(3-2*u);
   return 0.5 * smooth;
 }
 const v = Math.min((t-150)/250, 1);
 return 0.5 + 0.25 * (v*v*(3-2*v)); // max .75 at 400s
}
```
But smoothstep at t=150 gives 0.5. After 150 continues. At 200, v=.2, smooth .104 => .526, not much. At 400 .75. Never decreases. Good.

Mass:
```
function massAt(t:number) {
 if (t < 200) return m0 - (m0-dry)*(t/200);
 return dry;
}
```
At t exactly 200 mass dry. Burn active if t < 200. Thrust if t<200. But at t=200 exactly zero. Use t < 200. Good.
Thrust with throttle limit:
```
const m = massAt(t);
const baseThrust = 1.3*m0*g0;
const T = t < 200 ? Math.min(baseThrust, 3*m*g0) : 0;
```
Need at t=0 mass m0, base 1.3*m0*g0 <3*m0*g0 so base. Good.

Integration loop:
```
step(dt) {
 const total = Math.max(0, dt);
 let remaining = total;
 while (remaining > 1e-9) {
   const sub = Math.min(remaining, 0.02);
   this.integrate(sub);
   remaining -= sub;
 }
 this.trail.push({x:this.x, y:this.alt, z:0});
 this.trailAges.push(this.t);
}
integrate(dt) {
 const t = this.t;
 this.pitch = pitchAt(t); // at start? Use t. But pitch within substep maybe constant? Could update pitch at midpoint. Need step t += dt. Compute pitch at t (start) or t+dt. The acceleration depends pitch; use pitch at midpoint. 
 const tMid = t + dt*0.5;
 const p = pitchAt(tMid);
 const m = massAt(tMid);
 const T = tMid < 200 ? ...
 const g = g0*(R/(R+this.alt))^2;
 const ay = T/m*Math.cos(p) - g;
 const ax = T/m*Math.sin(p);
 this.vx += ax*dt; this.vy += ay*dt;
 this.x += this.vx*dt; this.alt += this.vy*dt; // semi-implicit Euler
 if (this.alt < 0) { this.alt = 0; if(this.vy<0) this.vy=0; }
 this.t = t + dt;
 this.acc = ay; // current net vertical
 this.pitch = p; // state pitch
}
```
At reset acc compute? `this.acc = (T/m)*cos(0)-g0` = 2.943. Good.
Need "vertical and horizontal acceleration from thrust component and gravity". Good. At end, horizontal motion x.

Need vertical velocity clamp? If altitude 0 and vy negative. Good. At t=0, vy positive after first sub. Fine.

Potential issue t increments and pitch remains monotonic. Good.

Need trail point y world. If alt 0, y=0. z=0. x.

Need camera uses rocket x. Note rocket group origin at base y=alt. Trail y=alt. Ground y=-0.6. rocket base on pad y=0. Good.

Need overlay uses state. Time format. 
`const t = s.t; const minutes = Math.floor(t/60); const seconds = t - minutes*60;` format seconds with one decimal and pad. 
Altitude km = s.alt/1000. velocity = Math.hypot(rocketSim.vx, rocketSim.vy). Good.

Need speed choice buttons. `function setSpeedChoice(v:number){ rocketSim.speedChoice = v; }`. Reset clears. Buttons display maybe overlay speed. Need if chosen speed null, show x1/x10 based t. Good.

Need "three buttons" x1 x10 x30. Add.

Need keydown listener `if e.key === '1' ...`. Also maybe `p` pause toggles. Use `if (e.key === 'p' || e.key==='P') rocketSim.paused = !rocketSim.paused;`. Add maybe overlay shows paused. Good.

Need update scene. Need animation loop:
```
let firstFrame = true;
const clock = new THREE.Clock();
function animate() {
 const delta = Math.min(clock.getDelta(), 0.1); // Need min(delta,1/30)*speed. But requirement says calls step(min(delta, 1/30)*speed). Use raw delta maybe. Clock delta could >1/30 if background. Use const rawDelta=clock.getDelta(); const delta=Math.min(rawDelta,1/30); if not paused rocketSim.step(delta*speed). 
 const elapsed = clock.elapsedTime;
 updateVisuals(delta, elapsed, ...);
 composer.render();
 updateCamera(delta); ...
 if (firstFrame){ __ready=true; firstFrame=false;}
}
```
Need order: step, update rocket, plume, smoke, trail, camera, sky, overlay, render. For first frame, after render set ready. Since setAnimationLoop invokes each frame. Good.

Need `renderer.setAnimationLoop(animate)`.

Need resize:
```
window.addEventListener('resize', () => { camera.aspect = innerWidth/innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth,innerHeight); composer.setSize(innerWidth,innerHeight); updatePointScale(); });
```
Need composer setSize. Need renderer pixel ratio set at creation maybe. Set renderer.setPixelRatio(Math.min(window.devicePixelRatio,2)). Then setSize. Composer uses renderer size? `composer.setPixelRatio`? EffectComposer uses renderer pixel ratio? In recent, `composer.setSize` should account? Need call `composer.setPixelRatio(renderer.getPixelRatio())` maybe. There is `composer.setPixelRatio`? Could use `composer.setSize` only. Examples: `composer.setSize(width,height);` It uses renderer pixel ratio? EffectComposer's `setSize` sets render targets width*? Let's recall Three EffectComposer constructor reads renderer.getPixelRatio? It stores `_pixelRatio = renderer.getPixelRatio()`. setSize uses width*this._pixelRatio? Maybe. Use `composer.setSize(innerWidth, innerHeight)`. Fine. If pixel ratio changes not.

Need Bloom pass: `new UnrealBloomPass(new THREE.Vector2(innerWidth, innerHeight), 1.0, 0.4, 0.85)`. Pass resolution updates via composer.setSize. Good.

Need maybe OutputPass. Import.

Need `Sky` addon? We use own shader so no Sky import. Requirement says e.g. Sky addon or own shader. Good.

Need no OrbitControls.

Need check TypeScript strict errors with shader strings, interfaces. Need be careful with `as any` for window properties.

Potential TS issues:
- `THREE.SRGBColorSpace` exists.
- `texture.colorSpace` property exists.
- `MeshStandardMaterial` etc.
- `InstancedMesh.setColorAt` maybe.
- `BufferAttribute` etc.
- `THREE.Float32BufferAttribute`.
- `ShaderMaterial` uniforms typed.
- `camera.fov` rad.
- `renderer.domElement.height` is number.
- `document.body.style.overflow`.
- `document.addEventListener` etc.
- `HTMLButtonElement`.
- `window.innerWidth`.
- `const u = ...`.

Need maybe use `THREE.MathUtils.degToRad`.

Need create sky mesh. Use `SphereGeometry(5000000, 64, 32)` maybe. But vertex shader `vDir = normalize(position)` where position is local coordinates radius 5e6. Mesh scale 1. Position copy camera. So sphere centered at camera. Good.
But depth: Sphere at radius 5e6, camera far 2e7. RenderBackSide. Need material depthWrite false, depthTest false? If depthTest false, sky always drawn behind? It will draw over rocket if render order? Render order -1000 drawn first and depthWrite false. Good. DepthTest true? Since sky far at 5e6, if rocket depth written later? Sky drawn first no depth write. Rocket later draws. Fine. Set depthWrite false. Side BackSide. 
Stars at radius 4e6. Points group position copy camera. If sky radius 5e6, stars inside. Good. Render order -999. DepthWrite false. Does Points depthTest true? Stars drawn after sky, then rocket later; rocket will cover stars because rocket depth writes. Yes if rocket drawn after and depth test, rocket closer. Good. So renderOrder stars -999, rocket default 0. Fine.

Need sky uniform altitude. Set `skyMaterial.uniforms.uAltitude.value = rocket.alt;`. And maybe `uSunDirection` = sunDirection. Good.
Need stars opacity. `starMaterial.opacity = smooth`. Need starGroup.visible if opacity>0.01.
Need maybe star field points should not be occluded by fog. PointsMaterial fog=false. `starMaterial.fog = false`? PointsMaterial has fog property? All materials have fog boolean. Set `fog=false`. Good.

Need sun. Sky sun direction. Directional light direction. Set `sunDirection` normalized from light position. Need light target at origin. We'll update directional light? Sun fixed. For shadows at pad, target object. DirectionalLight has target. Add target to scene. 
```
const sunLight = new THREE.DirectionalLight(0xfff2dd, 4.0);
sunLight.position.set(300,500,150);
sunLight.target.position.set(0,0,0);
scene.add(sunLight); scene.add(sunLight.target);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048,2048);
const cam = sunLight.shadow.camera;
cam.left=-120; cam.right=120; cam.top=120; cam.bottom=-120; cam.near=1; cam.far=1500;
sunLight.shadow.bias = -0.0005;
```
But directional light at distance sqrt(300^2+500^2+150^2)=600; far 1500 okay. Shadow camera orthographic centered at light? Directional light shadow camera positioned at light position, looks at target. Frustum ±120 around axis; pad around origin. Good. But if directional light target at origin, shadow camera frustum covers around origin? It points along direction; yes. Good. Rocket up to 70m. Good. At flight high, shadows irrelevant. Could update shadow target to rocket? For launch only. But pad shadows. Fine.

Need hemisphere light: sky 0xbcd9ff, ground 0x465b35, intensity 0.7. Maybe ambient? With sun 4.0. Use `THREE.HemisphereLight`.

Need maybe fill light from ocean? no.

Need renderer toneMapping exposure maybe 1.0. Bloom threshold. Good.

Need ground plane geometry: Use PlaneGeometry(50000,50000) rotated -PI/2, position y=-0.6, z=-15000? 
```
const land = new Mesh(new PlaneGeometry(60000,60000), landMat);
land.rotation.x = -Math.PI/2;
land.position.set(0,-0.6,-10000);
```
Plane extends z -40000 to 20000. Ocean plane from z 5000 to 205000. Overlap. Coastline: need land end near z=5000. Let's use land plane size 40000 x 40000 centered z=-15000 => z [-35000, 5000]. Good. Ocean plane size 200000 x 200000 centered z=105000 => z [5000,205000]. Perfect coastline at z=5000. x both huge. At camera z=-60 looking at origin then +z, coastline at 5km visible at horizon. Ocean to 205km. Fog.
For ground texture repeat, land plane 40000. Repeat set 60x60. Good.
Ocean plane geometry: `PlaneGeometry(200000,200000)` centered z=105000, y=-0.9. Land y=-0.6. At coastline land edge. Sea lower. Good. But land plane extends to z=5000; ocean starts z=5000. Fine.
Add beach strip: PlaneGeometry(200000, 40) at y=-0.55,z=5000? color sand. x huge. Wait coastline at z=5000. Beach strip maybe along x at z=4950. Use plane size 200000 x 60. But pad x0. Fine. color pale sand. But ocean plane starts. Good.

Need roads: Create `Mesh` plane strips on land. Use roadMat dark. For road along z from pad to inland: `PlaneGeometry(24, 4000)` rotated, position x=25? z=-2000. Or one road to coast along x? We need roads around. Add:
- road1: width 30, length 6000, along z at x=-80, z=-3000.
- road2: width 24, length 4000, along x? PlaneGeometry(width, length) rotated. To be along x, use PlaneGeometry(4000,30) rotated -PI/2? Need orientation. Use `new THREE.PlaneGeometry(4000, 28)` rotated -PI/2, position x=0,z=-500? Actually plane width along x, height along y becomes z. Rotate -PI/2: width x, length z. To make road along x, use geometry(6000,24) and rotate -PI/2; that's along x? PlaneGeometry width maps x, height after rotation maps z. So width 6000 -> x length 6000, height 24 -> z width 24. Good. Position (0, -0.58, -400). Road along x.
- road2 along z: geometry(24,6000) rotated; position x=-200,z=-4000. Hmm.

Need buildings: create several boxes around pad maybe at x=-300,z=-250; x=250,z=-400; etc. Low white buildings. Use roof. Add maybe 20. Use random deterministic? Fine. Need no external. Use `for i<20`. Positions. Base y=-0.6. Box height 5-12. Use MeshStandardMaterial color gray. Add.

Need vegetation instanced. Use one InstancedMesh. Need create matrix. Use `Object3D` dummy. Use random positions within land but not within pad radius 50 and not on roads? Fine. Need y = -0.55. Scale. Use `DodecahedronGeometry(2.2,0)`. Material green maybe roughness 1. Use instance count 900. Set matrix. Need not setColor. 
```
const dummy = new THREE.Object3D();
for (let i=0;i<count;i++){ const x=(Math.random()-0.5)*8000; const z=(Math.random()-0.5)*6000 - 1000; if distance < 80 continue...; dummy.position.set(x,-0.2,z); dummy.scale.set(s,s*0.6,s); dummy.rotation.y=random; dummy.updateMatrix(); mesh.setMatrixAt(i,dummy.matrix); }
```
But if skip, count less; could use loop while filled. Use `let i=0; while(i<count){... if valid... i++;}`. Good.
Need geometry radius 2.2; scale 0.5-2.5. At y=0.3? base ground -0.6. Place center y=-0.3? For bush height, center y maybe -0.6+scale*? Use dummy.position.y=-0.2 maybe. If scale 1.5 radius 2.2 -> height ~3.3; center at -0.2 bottom -1.85 below ground, okay. Fine. Use y=-0.1. Better `dummy.position.y = -0.5 + scale*0.8`. But easier. Use y=0.5. Hm. Ground -0.6. Bush center y=-0.1, radius 2.2*scale. If scale 1, bottom -2.3, too low. Use y=-0.6 + scale*1.5? Top. Need not. Use `dummy.position.y = -0.6 + s*1.2`. For s=1, y=0.6. Good. 
Need castShadow? Many. Maybe false. receiveShadow? false.

Need concrete pad. Create pad mesh BoxGeometry(70,2,70) center y=-1. Material concrete. Top y=0. `receiveShadow` true. Add flame trench planes. Use concrete texture repeat 5,5. Add a launch mount? Maybe a circular ring of metal at center? Add a `RingGeometry`? Not necessary. Could add a small raised metal launch mount around rocket base: e.g. BoxGeometry(8,1,8) at y=0.5? But rocket base at y=0 and body bottom? If mount under rocket, rocket should be at y=1? But spec rocket on pad, alt 0. We'll keep rocket base at pad.

Trench planes at y=0.03, x ±10, z length 50. Use dark material. Add trench side walls? Use boxes. Maybe enough. Add "flame trench" with black grates. Use PlaneGeometry(8,50) and a dark material. Because y=0.03 above pad top, visible. But rocket base at y=0, sits over? Trench at sides not center. Good.
Add blast deflector? no.

Launch tower: Tower at x=-18, z=0, width 12, height 80. Need rocket at x=0; tower side x=-12 edge. Arms from x=-10 to -2. Use arm beams. Tower base on pad top y=0. Height 80. At low camera, tower visible. Need lattice. Use material metal gray. Build helper.

Lightning masts: positions (-45,-45),(-45,45),(45,-45),(45,45) height 100, width 4. Use thin beams. Maybe top lightning rod. Add small cylinder/cone at top. Good.

Need no too many draw calls. Tower ~100 boxes. Masts ~4*20=80. Fine.

Need rocket plume and smoke. Good.

Need update rocket visual. `rocketGroup.position.set(rocketSim.x, rocketSim.alt, 0); rocketGroup.rotation.z = -rocketSim.pitch;` But rocketSim.pitch updated during step. At reset pitch 0. Good.

Need engine plume direction from pitch. `const p = rocketSim.pitch`. Thrust direction `new Vector3(Math.sin(p), Math.cos(p), 0)`. Plume direction negative. Base position world = rocketGroup.position + base local? Rocket base at group origin. `base = new Vector3(rocketSim.x, rocketSim.alt, 0)`. But rocket rotates about base; engine nozzle exits at y=0? The nozzles extend from y=0 to2; exit at y=0. The base is y=0. Good. Plume starts at base. The nozzle positions at y=1. flame light position maybe at base + (0, 1,0) rotated? Could compute `flamePos = base + thrustDir*1?` Actually base at y=0. Use `base + new Vector3(0, 1,0).applyAxisAngle(z, -p)`? Simpler base + thrustDir *1.0. But thrust direction is up; nozzle exit at base; flame light maybe at base + thrustDir*0.8. Good.
Set flameLight.position. Intensity flicker. Need if plume active. `const thrustActive = rocketSim.t < 200;` But sim t could be reset and paused. Use. Flame intensity = active ? 6000 + flicker*3000 : 0. Flicker based on elapsed and random/noise. Use `flicker = 0.75 + 0.25*Math.sin(elapsed*37.0) + 0.1*Math.sin(elapsed*71.3)`. Good.

Need plume update. Use `plumeGeometry` attributes arrays. Need create with capacity 260. For each frame, active if thrustActive and t>=0. If not thrust, drawRange 0. If thrust active, fill all. Need maybe rocket altitude. Flame length grows. Use noise from elapsed. We can include random per particle each frame; but need stable? Flickering okay. To avoid too much jitter, generate random with `Math.random()` each frame. Fine. Points additive. The plume should look continuous. 260 particles enough. For high altitude, length 300m and width 20; from camera at 80m, huge. Points size. Good.

Need Mach diamonds; set color. Let's compute:
```
const distance = u * plumeLength;
const diamond = 0.65 + 0.5 * Math.pow(0.5+0.5*Math.cos(distance*Math.PI/7.0), 6.0);
const near = 1-u;
const r = 3.0*near + 1.6*u? Actually brightness.
const color = new THREE.Color? Avoid allocations. Use arrays.
```
For each particle:
```
const u = Math.pow(Math.random(), 0.75);
const dist = u*plumeLength;
const radial = plumeWidth * (0.15 + 0.85*u) * Math.sqrt(Math.random());
const ang = Math.random()*Math.PI*2;
const side1 = ...
const side2 = ...
const jitter = 0.5 + Math.random()*1.5;
const px = base.x + plumeDir.x*dist + side1.x*radial*Math.cos(ang) + side2.x*radial*Math.sin(ang) + random*...
```
side2 z. Good.
Color near: want bright white-yellow. `r = 3.2*(1-u)+1.8*u; g=2.6*(1-u)+0.5*u; b=1.5*(1-u)+0.1*u;` multiply diamond/flicker. Alpha = `(0.8 - 0.35*u) * flicker`. But near base many points. Need alpha additive. 
size = `1.5 + u*6.0 + Math.random()*2.5`; maybe too small at distance. At camera 80m, size 3m -> 18px. Good. At high alt camera maybe 80m, size. Fine.
Need color values >1? With tone mapping. Fine.

Need also bright core at nozzles. Add last 12 particles near u<0.2 with size 4-8 and alpha 1, color pure white. Could use random u small. Distribute. Maybe add separate core particles with u = Math.random()*0.15. Ensure blinding. We can fill 260 with mixture: first 40 core. Use loop `const core = i < 30; u = core ? Math.random()*0.12 : Math.pow(...)`; color white. Good.
Need Mach diamonds maybe bright along axis. Good.

Need smoke geometry update. Let's define:
```
interface SmokeParticle {
 x,y,z, vx,vy,vz, age, life, startSize, size, alpha
}
const smokeParticles: SmokeParticle[] = [];
const smokeCapacity = 700;
const smokePositions = new Float32Array(smokeCapacity*3);
const smokeSizes = new Float32Array(smokeCapacity);
const smokeAlphas = new Float32Array(smokeCapacity);
```
Create BufferGeometry with attributes. Need update positions. Set `geometry.setAttribute('position', new THREE.BufferAttribute(smokePositions,3).setUsage(THREE.DynamicDrawUsage))`. Need for size/alpha. Use `Float32BufferAttribute`? Use `BufferAttribute`.
Need `geometry.setDrawRange(0, smokeParticles.length)`.
Shader:
```
uniform float uPixelScale;
attribute float aSize;
attribute float aAlpha;
varying float vAlpha;
void main() {
 vAlpha = aAlpha;
 vec4 mv = modelViewMatrix * vec4(position,1.0);
 gl_PointSize = clamp(aSize * uPixelScale / max(1.0, -mv.z), 1.0, 1024.0);
 gl_Position = projectionMatrix * mv;
}
```
But custom ShaderMaterial with BufferGeometry attributes works. Need `uPixelScale` update. Smoke `size` maybe in meters. Start size 6 -> gl_PointSize 6*scale/50. `scale` maybe height/(2tan). At 1080 height, fov 55 tan .521, scale=1037. 6*1037/50=124. Good. Many large points. Good. Clamp.
Fragment:
```
uniform vec3 uColor;
varying float vAlpha;
void main() {
 float d = length(gl_PointCoord - vec2(0.5));
 float a = smoothstep(0.5, 0.08, d) * vAlpha;
 if(a<0.01) discard;
 gl_FragColor = vec4(uColor, a);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}
```
smoothstep edge? `smoothstep(0.5,0.0,d)`? Standard: `1.0 - smoothstep(0.0,0.5,d)`? Need soft. `float a = pow(max(0.0, 1.0 - d*2.0), 1.5) * vAlpha;` This gives radial. `d = length(gl_PointCoord - 0.5); a = smoothstep(0.5, 0.0, d)`? GLSL smoothstep(edge0, edge1, x), if edge0>edge1 behavior undefined? Use `1.0 - smoothstep(0.0,0.5,d)`. Good. At center d=0 alpha=1, edge d=.5 alpha=0. Use `float a = (1.0 - smoothstep(0.0,0.5,d)) * vAlpha;`. Good.

Need smoke normal blending, depthWrite false, transparent true. Also `alphaTest` not. Since shader discards.

Need plume shader attributes: aSize, aAlpha, aColor. Vertex pass vColor, vAlpha, size. Fragment radial. Additive. Use `blending: THREE.AdditiveBlending, transparent:true, depthWrite:false`. Need maybe `depthTest:true`. Good.
Need material uniforms `uPixelScale`. For both smoke and plume update. Could share uniform object? Each ShaderMaterial own. Have `smokeMat.uniforms.uPixelScale.value = pointScale; plumeMat...`.

Need point scale computed:
```
function updatePointScale() {
 const h = renderer.domElement.height; // drawing buffer
 const scale = h / (2*Math.tan(THREE.MathUtils.degToRad(camera.fov)/2));
 smokeMaterial.uniforms.uPixelScale.value = scale;
 plumeMaterial.uniforms.uPixelScale.value = scale;
}
```
Need renderer.domElement.height after setSize. But if pixel ratio 2, canvas height 2*innerHeight. gl_PointSize in drawing pixels. good. If renderer.setPixelRatio, setSize sets canvas CSS width? In Three, domElement.width = width * pixelRatio. Yes. Good.
Need call after renderer setup and resize.

Need smoke spawn. Define function:
```
function spawnSmoke(count: number, simT: number) {
 for each if active length < capacity:
   const side = Math.random()<0.5 ? -1 : 1;
   const p = {
     x: side*(16 + Math.random()*10),
     y: 1.2 + Math.random()*2,
     z: (Math.random()-0.5)*36,
     vx: side*(6 + Math.random()*12),
     vy: 0.5 + Math.random()*2,
     vz: (Math.random()-0.5)*4,
     age: 0,
     life: 7 + Math.random()*7,
     startSize: 3 + Math.random()*4,
     size: ...
     alpha: ...
   };
 }
}
```
Need direction from trench: side ±. Also center? maybe. Use side. Smoke should roll sideways along ground. At t high, less smoke. Spawn rate based on `if (rocketSim.alt < 800 && rocketSim.t < 200)`? Exhaust hits trench until rocket clears? Actually smoke at pad for all burn. But at altitude, exhaust plume reaches pad? It might. Keep while t<60. Use if t<60. At reset t=0.
In animate:
```
let smokeSpawnAccum = 0;
const simT = rocketSim.t;
if (simT < 55 && simT < 205) {
  const rate = simT < 6 ? 220 : simT < 15 ? 120 : 50;
  smokeSpawnAccum += rate * Math.min(delta,1/30);
  while (smokeSpawnAccum >= 1) { spawnSmoke(); accum -=1; }
}
```
But spawn accumulation uses real delta, not sim. If speed high, simT increases fast; rate based simT. fine. At t<6 speed 1, 220/s ~3.7 per frame. 6s -> 1300 capped. Good.
Maybe initial burst: In first frame, if t small spawn 20. Use if `rocketSim.t < 0.3` add. Or reset. Could add at reset? But reset clears smoke then spawn? Requirement reset trail empty and on pad; could spawn smoke only after first frame. Fine. At first frame spawn rate. Add `if (rocketSim.t < 0.2) spawnSmoke(30);` once? use flag. Simpler in animate if simT<0.25 and `initialSmokeSpawned` false. Set true; spawn 50. Reset sets false. That gives immediate cloud. Good.

Smoke update:
```
for each particle:
 age += dt;
 const buoy = Math.max(0, age - 0.8) * 2.0;
 vy += buoy*dt;
 vx *= Math.pow(0.2, dt*0.5)? Use drag exponent.
 viscosity: const drag = Math.exp(-0.5*dt); vx*=drag; vz*=drag; vy*=Math.exp(-0.2*dt);
 x += vx*dt; y += vy*dt; z += vz*dt;
 if (y < 0.5) { y=0.5; vy = Math.max(vy, 0.5); }
 size = startSize + age*4.5 + Math.random? no.
 alpha = clamp((1-age/life),0,1)*(0.6 + 0.2*sin?) 
 // maybe fade in initial: Math.min(1, age*2)
```
Need smoke billow rising. `vy += (0.8 + age*1.5)*dt` up to. Horizontal speed decays; smoke rolls then slows. Use `vx *= Math.exp(-0.8*dt); vz *=...; vy += (0.8 + age*0.8)*dt;`. y initially maybe 1.5; upward. Keep y >= 0.5.
Need size grow. `size = startSize + age*5.0 + Math.sqrt(age)*3`. Life 8-15.
Alpha: `alpha = Math.max(0, 1 - age/life) * 0.55 * (1 - Math.exp(-age*3))`? Need appear soft. Add `fadeIn`. Good. Maybe alpha up to 0.45. With overlapping many, enough. Use smoke color light gray (0.85). For steam maybe white. Need lit? no.

Need also maybe at ground, smoke should be broad and lower. Good.

Need active array remove expired. Use filter. But to avoid allocations? Fine. `for (let i = particles.length-1; i>=0; i--) if age>life remove` or filter. Use `smokeParticles = smokeParticles.filter`? But const? Use `let smokeParticles: SmokeParticle[] = [];`. Then update attributes. Good. Or array splice. Fine.
When reset, `smokeParticles.length=0; initialSmokeSpawned=false; smokeSpawnAccumulator=0;`

Need trail visual update:
- `trailLineGeometry` positions Float32Array(maxTrail=20000*3). Need set drawRange. But if trail length > max, use last max? Simpler allocate 30000. In update:
```
const count = Math.min(rocketSim.trail.length, MAX_TRAIL);
const offset = Math.max(0, rocketSim.trail.length - MAX_TRAIL);
for i 0..count-1:
 const p=trail[offset+i]; const age=rocketSim.t - trailAges[offset+i];
 positions[i*3] = p.x + Math.sin(age*0.1)*age*0.4;
 positions[i*3+1] = p.y;
 positions[i*3+2] = p.z + age*0.2 + Math.sin(age*0.2+ p.x)*0.5;
geometry.setDrawRange(0,count);
attr.needsUpdate=true;
```
For trail points, world y = alt. Good. Drift slowly. But at high altitude, contrail maybe visible; line from pad to rocket. With camera near rocket, line behind. Good.
- `trailLine = new THREE.Line(geom, new THREE.LineBasicMaterial({color:0xe0e8ff, transparent:true, opacity:0.35, depthWrite:false}))`. Maybe line visible.
- `trailPoints` Points with same geometry? Can't share geometry with different drawRange? Yes. But Points uses same positions. Need separate geometry? Could use same BufferGeometry with two objects, but positions same. Points material with size 8, opacity 0.25, map? We don't use texture; PointsMaterial circles? PointsMaterial without map draws square points. Better use custom soft shader? Or use `PointsMaterial` with canvas radial texture for contrail soft puff. Need create soft texture canvas. Use generated canvas radial alpha. Then `map: softTexture`, transparent true. PointsMaterial colors white. Size 20; sizeAttenuation true. It renders square with texture alpha. Good. Need sizeAttenuation true. At distance large. But trail puffs maybe huge. Use `new THREE.PointsMaterial({color:0xffffff, size:12, map:softTexture, transparent:true, opacity:0.18, depthWrite:false, sizeAttenuation:true, alphaTest:0.01})`. The softTexture colorSpace? For alpha map, use as map. Need canvas background transparent with white radial. Texture colorSpace SRGB? Fine. PointsMaterial uses map; white. Good. Could use same positions geometry. But if line and points share geometry, both update. Fine. Need one geometry used by line and points. `const trailGeometry = new THREE.BufferGeometry();` with position attribute. Add line and points. They use same geometry. Good. Then set drawRange. Good.
- Need perhaps vertex colors fade? PointsMaterial opacity global. Fine.

Need softTexture for trail and maybe plume? Custom shader draws radial. No texture needed. For trail points use softTexture. Create canvas 64x64 with radial white gradient. `ctx.createRadialGradient(32,32,0,32,32,32); add color stop 0 rgba(255,255,255,1), .4 rgba(255,255,255,.5), 1 rgba(255,255,255,0)`. Fill circle? The texture alpha. Use `texture.colorSpace = THREE.SRGBColorSpace`? For alpha map, not necessary. Map color white. Fine.

Need camera initial position. Set camera.position.set(-55, 5, -55); camera.lookAt(0,35,0). Maybe camera at (-45,4,-60). Need low. FOV 55. Rocket 70 tall at distance 75 from center? At camera (-45,4,-60), distance to rocket center sqrt(45^2+31^2+60^2)=82. Rocket spans ~70; fov 55 -> vertical frame at distance 82: 2*82*tan27.5=85.5. Rocket fits. Good. Looking at y=35 means camera tilt up. Good. At liftoff rocket base y=0, plume smoke. Tower. Good.

Need ground camera target maybe rocket center y=alt+35. As rocket ascends, before alt 80, camera fixed looking up; target moves up. At alt 80, rocket center 115; camera looking up steep. Then transition to chase. Smooth. Need maybe target smoothing. 
```
const groundPos = new THREE.Vector3(-45,4,-60);
const chasePos = new THREE.Vector3(rocketSim.x, rocketSim.alt,0).add(new THREE.Vector3(50,65,-50));
let desiredPos = alt < towerHeight ? groundPos : chasePos;
const rocketCenter = new THREE.Vector3(rocketSim.x, rocketSim.alt+35,0);
if (alt>towerHeight) { target = rocketCenter; } else { target = rocketCenter; } // always rocket center.
```
Actually before liftoff, target center 35. Good. During transition, look at rocket center. Smooth target. Camera position damping. Need if alt < towerHeight, desired fixed ground. If alt > towerHeight, chase. Smooth damping factor with dt. For high playback speed, alt changes fast, but damping real. At speed 30, rocket altitude increases quickly during transition, camera catches up maybe. Need maybe use faster damping 2.5. `const k = alt > towerHeight ? 2.5 : 6; camera.position.lerp(desired,k? )`. Use `1 - Math.exp(-k*dt)` with dt up to .033. k=2.5 -> .08 per frame. Transition over ~1s. At speed 30, rocket jumps 500m/s * .033*30? Actually step time .5 sim s/frame, alt increases maybe 500m per frame. Camera lag. But chase follows. Smooth. Could use k=4. Fine.
Need camera look target smooth. Use `cameraTarget.lerp(target, 1 - Math.exp(-5*dt))`. Then camera.lookAt(cameraTarget). Starting target (0,35,0). Good.

Need "once clear tower viewer travels with it" Maybe the chase camera should be attached relative to rocket and follow exactly? Use damping enough. At speed 30, rocket moves quickly; camera lags behind potentially >100m, violating. Could use a hybrid: camera position = desired + smoothing? To stay within 100, use direct position during chase? But requirement smooth camera motion. Could use exponential with high k and use desired based on rocket current. At speed 30, alt velocity maybe >1000m/s, per frame delta .033 -> sim step .99s -> 1km movement. Camera lag if k=4 with dt=.033 factor .125 -> lag maybe 1km * .125? Actually target moves 1km each frame. Lag after smoothing maybe v*dt/k? ~1000*0.033/4=8.25m? Wait smoothing lag ~v/(k) = 250m. Too much. Need k = 10? lag 100m. Within ~100. But smooth? At high speeds, camera should follow. Maybe use direct desired position but smooth target. Or use damping with k scaled by speed? Use k = 8 + speed? Let's compute: lag ≈ v/k. Rocket vertical speed at 200s ~? maybe 2000m/s. At speed 30, visual rocket velocity = sim velocity * speed? The camera desired position changes with sim x/alt, per real second v*timeScale. So effective velocity = vy*speed (e.g., 2000*30=60,000 m/s). Lag = effVel/k. k=10 -> 6000m lag huge.