Let me build this carefully. Key requirements:

- Three.js scene, rocket physics with fixed substeps ≤0.02s
- window.__rocket with reset, step, state, trail, paused
- Speed controls: keys 1,2,3 and three buttons, default 1 for t<10 then 10; state().speed returns current value
- Camera: low near pad at liftoff, then chase plane close to rocket
- Sky shader driven by altitude, stars above 70km
- Clouds from particles
- Bloom for flame
- Canvas textures for concrete, ground, rocket markings

Let me design.

Physics:
- m0=550000, dry=220000, burn 200s, linear mass fall.
- T = 1.3*m0*g0 = 1.3*550000*9.81 ≈ 7.029e6 N. Limited to 3*m*g0 during burn. After burn T=0.
- g(h) = g0*(R/(R+h))^2
- Pitch: 0 until t=10s, then grows to 0.5 rad at t=150s. Let's define pitch(t) = 0 for t<=10; else 0.5 * clamp((t-10)/(150-10), 0, 1)? That reaches 0.5 at 150 and then must never decrease — so it stays 0.5 after 150. Or keep growing slowly? "reaching about 0.5 rad at 150 s, and it never decreases" — so after 150 it can stay at 0.5. Keep at 0.5.

Actually maybe make pitch continue to grow slowly beyond 150? "reaching about 0.5 rad at 150 s" and never decreases. Simplest: min(0.5, 0.5*(t-10)/140). Fine.

Equations: pitch is angle from vertical. Vertical acceleration: (T*cos(pitch) - m*g)/m... but also gravity horizontal component. Let's do:
- ax = T*sin(pitch)/m (horizontal, in direction of pitch)
- ay = T*cos(pitch)/m - g(h)

Integrate position: x += vx*dt; y += vy*dt. Rocket starts at pad, y=0? Pad top at some height, say rocket base at y=0 on pad. Clamp: if y < 0, y=0 and vy=0 (can't go below pad). Actually at liftoff T = 1.3 * m0 * g0 > m0*g0 so it lifts.

Velocity: speed = sqrt(vx^2+vy^2).

alt = y. state(): {t, alt, vel, acc, pitch, speed}. vel = vy (vertical velocity)? Probably speed magnitude; they list both vel and speed. vel = vertical velocity, speed = magnitude of total velocity. acc = net vertical acceleration = ay.

Trail: push {x,y,z} each step() call — one per step() call, keep same array object. Reset empties it (trail.length=0). So step() pushes current position. One per step call means many points at high speed? step(dt) with dt up to (1/30)*30 = 1s per call at x30. Fine.

Clouds: build from soft sprites. Use many THREE.Sprite or Points with a soft radial gradient texture generated on canvas. Each particle has position, velocity, growth, opacity. Spawn at pad near trench during burn, roll sideways along ground then rise. Keep a pool (e.g., 400 particles).

Plume: cone/cylinder with additive shader, length grows with altitude (air thins). Flicker light. Mach diamonds maybe via a shader — optional. I'll do a plume mesh with a canvas/shader gradient texture, additive blending, plus a point light.

Sky: custom shader on a large sphere with gradient based on camera/rocket altitude: blue at ground → black at 100km. Stars: Points with opacity depending on altitude (fade in above 70km).

Clouds drifting, Earth curvature: maybe add a large ground plane that's flat... "the curve of the Earth" visible — could add a big sphere? Simpler: keep flat ground but add fog, and maybe a large sphere of ocean? Actually the ascent goes to space; camera close to rocket. Could render Earth as a huge sphere. Let's do: ground plane (flat, large) as the local pad area plus a big sphere for Earth with oceans? Simpler and convincing: flat ground plane with fog that fades to horizon, plus a large ocean plane band. "view of the coast, the curve of the Earth" — curve of Earth visible when high. A flat plane won't show curvature. Option: make the world a huge disk with a custom shader that colors distance... Hmm.

Alternative: Make Earth a sphere radius R centered below origin; ground as sphere surface. Rocket moves radially up. That naturally gives curvature. Roads/buildings placed on the sphere near origin... placing objects tangent to sphere at origin works locally. But then horizon/distance: the sphere will show curvature. With 1 unit = 1 m and R = 6.371e6, we can scale down? No—units must be meters.

Practical approach: use a huge sphere (radius R) centered at (0,-R,0), with a material that has a canvas texture? Texture of 70m scale... We can't easily texture the whole sphere with detail from canvas (would repeat visibly). Better: flat local ground plane for the detailed pad area (within a few km), plus a large sphere beneath/around for curvature and ocean. The sphere with a simple gradient/haze color would give the curve. Fog handles aerial perspective.

Simplest robust: Big sphere with vertex-color/gradient shader: green near horizon-ish band... but then the flat plane overlaps. Option: skip flat plane; make the entire ground the sphere, with the pad area details as small meshes placed at sphere surface (y = sqrt(R^2 - d^2) - R ≈ -d²/(2R), tiny drop). Over a few km, drop is negligible (~0.4m at 3km). Roads as flat ribbons slightly above sphere surface. Buildings boxes on sphere. That works.

But the rocket descends... no descent. Rocket x position grows: at 150s, pitch 0.5 rad → horizontal speed maybe large. Integrate: T ≈ 1.3*m0*g0, limited to 3 m g0. Thrust: m decreases linearly from 550k to 220k over 200s. At t=0, T = 1.3*550k*9.81 = 7.029e6 N. Limit 3*m*g0 at t=0: 3*550k*9.81 = 16.2e6 — so limit not binding early. At end of burn m=220k, limit 3*220k*9.81 = 6.47e6 < 7.03e6 → limited at the end. Good.

Rocket vertical acceleration at liftoff: (T - m g)/m = (1.3 m0 g0 - m0 g*(R/R)^2)/m0 = 0.3*9.81 ≈ 2.94 m/s². Over 10s ~ 150m height. After 10s pitch grows. Roughly reaches space in ~10-15 min with x10 speed → fine.

After burn (t>200), free ballistic. Rocket at 200s: altitude maybe ~40-60 km? Let's estimate: thrust 0.3 m g0 net ~ 2.9 m/s² growing as mass decreases (T fixed-ish ~7e6 limited by 3mg). Actually as mass drops, T limited to 3 m g0 → T/m = 3 g0 cos(pitch)... At late burn, T = 3 m g → net vertical accel = 3g cos p - g ≈ 2g at p=0.5 (cos 0.5 ≈ 0.878 → 2.63 g0 ≈ 25.8 m/s²). Integrate roughly: average net accel maybe ~7 m/s² over 200s → alt ~ 140km? Hmm: 0.5*7*t² = 0.5*7*40000 = 140,000m. But pitch reduces vertical thrust component. Probably altitude ~80-120 km at burnout, speed ~6-7 km/s. Fine — space above 100km reached, good for stars.

Camera: low near pad looking up at t < ~20s or until rocket clears tower (tower ~90m tall). Then chase: camera close behind/below-side of rocket, smoothing. Implement: compute desired camera position relative to rocket: behind rocket along -velocity direction, some up offset, lookAt rocket. Use lerp for smoothness. During initial phase (t<some threshold or rocket alt < tower height), camera at fixed low position near pad, looking up at rocket. When alt > ~120m, transition to chase over ~2 seconds. Simpler: camera mode determined by rocket altitude: if alt < 60m → pad cam (with slight tracking). Else chase with smoothed position.

Smooth camera: lerp position with factor 1 - exp(-dt*k).

Plume: cone from engine. Length scales with altitude: short (~25m) at ground, longer (~100m) in space (gravity loss, no air)... "the plume grows longer and wider as the air thins". Plume length = 30 + alt*0.01 up to ~200? At 100km, plume maybe 150m. Width similar scale. Flicker light: PointLight attached near nozzle, intensity flickers with noise/random.

Mach diamonds: in plume shader, add bright bands. Could fake with a repeating stripe in the fragment shader along the plume axis. I'll do a custom ShaderMaterial for plume: gradient from white core to orange transparent, with flicker stripes. Additive blending, depthWrite false. Make plume a truncated cone (CylinderGeometry with different top/bottom radius) aligned along thrust axis. Plume extends downward from engine along -thrust direction.

Rocket model: build from primitives:
- Main body: cylinder radius 1.85 (3.7m dia), height ~50m, white PBR.
- Nose fairing: cone/sphere-ish at top, height ~8m.
- Interstage: cylinder slightly darker band with visible seam, height ~3m.
- Engine section: cylinder slightly wider/darker, height ~4m with 3-5 nozzles (cones).
- Markings: canvas texture wrapping body: white background, black "SPACEX"-like text — but we can't say "Falcon"? It's "Falcon-9-like" — fine to put "FALCON 9"-ish? Let's put generic "FALCON-9" — it's allowed? The user says looks like a Falcon-9-like rocket; putting text "FALCON 9" on it is fine as a label. I'll use "FALCON 9" and a flag (US flag-ish drawn on canvas). Keep it generic: flag + "FALCON 9".

Rocket total height 70m: body 50 + nose 8 + engine section 4 + ... let's do: engine section 5 (with nozzles below), body 52 (up to 57), interstage at 55-58 (darker band), nose fairing 8 → total ~65-70. Fine-tune: base y=0 (nozzle bottom), engine 0-5, body 5-56, interstage 56-58.5, nose 58.5-66.5. Let's just make it ~70: body from 4 to 54 (50m), interstage 54-57, nose 57-70 (13m tall ogive). Good enough.

Rocket group rotated by pitch around... pitch is angle from vertical; rotate about the horizontal axis in the direction of travel (x-axis? say pitch toward +x). Rocket group positioned at (x, y, z=0), rotation.z = -pitch? If thrust direction is (sin(pitch), cos(pitch), 0) then the rocket's local +y axis should align with that vector: rotation about z axis by -pitch (if pitch toward +x: the rocket axis tilts toward +x, so rotated clockwise looking from +z: rotation.z = -pitch). Let's define horizontal motion along +x in world. thrustDir = (sin(pitch), cos(pitch), 0). Rocket rotation.z = -pitch. Camera etc.

Ground: Earth sphere radius R centered (0,-R+padTop?, 0). Pad at origin-ish: pad height ~2m above ground. Let's put ground sphere center at (0, -R + 0, 0) so sphere surface y≈0 at x=0,z=0. Use SphereGeometry(R, 64, 64) with MeshStandardMaterial color greenish... but we need varied texture (green scrub, roads, ocean). Canvas texture on a sphere will be low-res near the pad if mapped globally. Better: local ground plane (flat, ~20km) with procedural canvas texture (scrub grass, roads) + the big sphere beneath for curvature (colored dark green/blue, no detail) slightly below the plane (at -0.5m?) Hmm overlapping z-fighting at distance? The sphere drops below the flat plane quickly: at 10km, sphere is at - (d²/2R) = -(10⁴)²/(2*6.371e6) = -1e8/1.2742e7 ≈ -7.8m. So flat plane extends to ~10km then sphere becomes visible at the horizon gap? The gap would show sphere beneath at 8m below — at that distance, the sphere under the plane... Actually the flat plane extends over the sphere; the sphere is below it so not visible (plane occludes). The plane edge at distance ~15km: from camera low at 1.7m, horizon distance ~ sqrt(2*R*h) ≈ 4.7km. So plane edge beyond horizon — good, no visible gap; the sphere barely matters locally but shows curvature as rocket ascends. Good: sphere with a simple blue/green shader (haze at horizon) gives the curve of Earth when high. When high (camera at 90km), the flat plane (15km radius) will look like a small disk floating... That could look odd.

Alternative: make ground entirely the sphere with a procedural texture in a vertex/fragment-ish shader? Simpler: make the ground a flat plane, plus the big sphere; when high, the plane appears as a disk with the ocean/coast beyond it? The plane is 30km radius (covers 15km each side) — at 100km altitude, Earth's horizon is at sqrt(2Rh) ≈ 1116km away. The flat plane would end at 15km abruptly, showing a black gap/sphere edge. Not great.

Better: entire ground = huge sphere with a procedural world shader? A fully procedural terrain on the sphere via fragment shader noise — that's heavy but doable with a simple hash noise in GLSL. Hmm.

Compromise: Keep flat plane big (radius 30km) with procedural canvas texture (scrub, roads, ocean painted on it: ocean as blue strip on one side, e.g., +z direction... coastline along the +z edge? Let's say ocean toward -x or +z — "Atlantic Ocean on the horizon behind the pad" — behind the pad relative to... camera looks at rocket; ocean in the background. Put coast along +z: land plane z<0 mostly, ocean plane (big flat, 60km wide) covering z>something. Simpler: single ground texture canvas (2048x1024?) covering 0..40km, with left portion green scrub, roads, buildings drawn at scale, right strip blue ocean with slight gradient. But 2048px over 40km = 20m/px — roads will be 1-2px. Meh.

Alternative layered approach: 
- Local detailed ground: 8x8km plane with canvas texture 2048 (4m/px) — roads, pad surroundings, buildings drawn? Buildings as separate meshes for 3D. Roads drawn in texture.
- Big ocean: large plane beyond local area (say 120km radius, 30km north strip) colored ocean blue with subtle gradient.
- Sphere for curvature: drop below, colored to match.

When the rocket is high, distant ground seen from 100km: 15km plane radius will be small on screen, edges visible... The plane at radius 15km altitude 100km: the horizon of the plane circle from camera at 100km... the plane subtends angle; its edge is at 15km horizontal distance, camera at 100km above — the plane fills the lower view but its edge appears as a disc radius 15km at slant distance ~100+ km. Beyond the disc edge you'd see the sphere (Earth) which is greenish/blue — that reads as Earth's curvature + ocean. That's actually fine if the sphere is colored like Earth (oceans blue, plus green near coast?) — we can color sphere with a simple gradient: blue-gray, hazy. At nadir below ~100km it would look like Earth from space — nice with stars and black sky.

Honestly a good trick: the big sphere colored like a stylized Earth: mostly ocean blue with a green strip (Florida peninsula-ish) — but alignment with the flat plane would be off. Let's not overthink: sphere colored dark teal/blue with subtle noise; at high altitude it reads as ocean with curvature. Good enough and pretty.

Fog: exponential fog for aerial perspective — but fog with the sky sphere... The sky sphere uses its own shader (fog must not apply). Set scene.fog = new THREE.Fog(color, near, far) with far ~ 30-40km? Fog far should be limited so distant objects fade. But at high altitude, fog on ground from 100km distance = fully fogged → ground invisible. Hmm. Fog could be made altitude-dependent: reduce fog far as rocket ascends? "aerial perspective (distant things paler and bluer)" — implement fog by updating scene.fog.far based on rocket altitude: low altitude → fog far 25km; high → far 100km+. And fog color matches horizon color (hazy blue-pale). Sky sphere gradient similar to horizon.

Sky shader: on sphere radius ~ 1e6 (within far plane; camera far must be > sphere radius — set far to 5e6? Depth precision: near 0.1, far 5e6 gives poor depth. Use logarithm... Simpler: sky sphere radius 400km (i.e., 4e5) with radius 400,000, far = 5e6. Near = 0.5. Ratio 1e7 — depth buffer 24-bit might be OK-ish for large objects; typical scenes handle it. Alternatively use a fullscreen background shader instead of a sphere: render sky via a big sphere with depthWrite false and render order. Let's do sphere radius 3e6 with camera far 4e6? Precision concerns: with near 0.1 and far 4e6, z-fighting risk for distant details... The sky sphere uses depthTest false maybe, drawn first with renderOrder=-1 and depthWrite false. Then far plane only matters for the rest. Set far 1.2e9 (Earth sphere radius 6.4e6 needs far > 6.4e6). Set camera far = 1.5e7, near 0.3. Ratio 5e7. Hmm precision might cause the Earth sphere to z-fight with local plane at 10km distance? Both are big; the local plane is 30km wide; at 15km distance, with near 0.3, 24-bit depth ~ decent. Actually depth precision issue is worst at far plane... 10km / (0.3 * ... ) let's not overthink; standard scenes fly to space fine with near 0.5 far 1e7.

Alternative: Put sky as scene.background via a custom texture updated each frame? no.

I'll use a big sky sphere (radius 8e6) with BackSide shader; camera far 1.5e7, near 0.5. Depth 24-bit should be fine for visible geometry (objects within 150km).

Stars: Points sphere radius ~7e6, ~4000 points, with opacity driven by altitude uniform; also only visible above 70km: material.opacity = smoothstep(70km, 100km, alt) (max ~0.9). Points material with additive blending, size ~2px? At 7e6 radius, size attenuation off for constant px size (sizeAttenuation false, size 1.5-2).

Sky shader gradient: horizon color → zenith color, driven by altitude uniform uAlt:
- At 0m: zenith #4a7fd4 (blue), horizon #cfe3ef pale.
- At 30km: zenith darker #1a2f5e, horizon #a8c4d8.
- At 70km: zenith #05070f, horizon #44506e-ish.
- At 100km+: zenith #000000, horizon #0a0a12.

Implement with smoothsteps in shader mixing a few color stops. Plus sun disc glow? Add sun: a bright disc in sky shader toward sun direction, plus maybe a separate lens-flare-ish glow sprite. Keep it: sun disc bright white-yellow in sky shader using dot product with sun direction.

Sun: DirectionalLight, color white slightly warm, intensity ~3, casting shadows. Shadow camera covers pad area (~200m). Also engine point light flicker.

Clouds: Sprite-based soft particles. Textures: canvas radial gradient (white soft). Each cloud particle: sprite with scale growing, opacity fading. Update in render loop (not physics). Spawn during burn (first ~60s) at pad, velocities outward along trench direction (sideways), then rise slowly. Pool ~600 sprites. Sprites always face camera — fine for soft smoke.

Also smoke plume rising vertically initially then billowing? Requirement: "large billowing white steam and smoke clouds that roll sideways out of the flame trench along the ground and then rise". Spawn at trench (pad side), velocity sideways (e.g., +z? trench runs along z? Let's say trench along z axis, rocket on trench center). Particles: start at trench ends, move outward along ±z with slight outward +x/-x, vy small rise later. Size from 5m up to 60m. Opacity 0.55→0. Keep density reasonable (~500).

Trail: white contrail from trail points — THREE.Line with many points, or a ribbon? Requirement: "a visible white contrail behind the rocket, drawn from the trail points". Use THREE.Line with LineBasicMaterial white, transparent, opacity ~0.6. Line width is 1px — thin but visible. Better: a ribbon mesh (triangle strip) oriented toward camera... complexity. Could do a tube: TubeGeometry rebuilt each frame from a CatmullRom curve through trail points — expensive but trail only points each step() call... step called once per frame per frame at speed; trail could grow to thousands of points. Rebuilding tube each frame with 1000 points = heavy. Simpler: THREE.Line with white color; plus a "puff" particle trail (soft sprites spawned along path) for volume. I'll do Line (1-2px white) + soft sprites at a sparse interval for volumetric contrail. Requirement says contrail drawn from trail points — a Line satisfies that. Add slight linewidth via multiple? Just Line.

Contrail: real Falcon-9 leaves visible contrail in lower atmosphere. White line fades with altitude? Keep white, opacity decreasing after 100km? Keep constant 0.55; fine.

Bloom: UnrealBloomPass via EffectComposer. Selective bloom is complicated; just threshold bloom: threshold ~0.85, so only bright plume/sun bloom. With ACES tonemapping... Note: UnrealBloomPass + OutputPass for tonemapping. Use EffectComposer, RenderPass, UnrealBloomPass, OutputPass. Import from 'three/addons/postprocessing/EffectComposer.js' etc.

UI overlay: small div top-left with T+ time, altitude km, velocity m/s (km/s), speed multiplier, and three buttons (x1, x10, x30) + pause hint. Also key handling: 1,2,3, space to pause? "paused: boolean (when true, the render loop does not call step())" — expose paused; add Space to toggle pause. Buttons clickable. Style minimal dark translucent.

Physics detail: step(dt) advances simulated time by dt using substeps ≤0.02s. Loop t: while (remaining > 0) { h = min(remaining, 0.02); integrate h; remaining -= h }.

Pitch function: 
```
function pitchAt(t){
  if (t <= 10) return 0;
  if (t >= 150) return 0.5;
  return 0.5 * (t - 10) / 140;
}
```
Hmm "reaching about 0.5 rad at 150 s, and it never decreases" — stays 0.5 for t>150. Good. But maybe continue growing very slowly beyond? Keep 0.5.

Mass: linear m = m0 + (dry - m0) * clamp(t/200,0,1).
Thrust: if t < burnTime: T = min(1.3*m0*g0, 3*m*g0) else 0.
Wait "T = 1.3 * m0 * g0 (thrust-to-weight 1.3 at liftoff), limited to 3 * m * g0 (throttle)" — so T = min(1.3*m0*g0, 3*m*g0) during burn, 0 after. Yes.

g(h) with h = max(y,0).

Acceleration: ax = T*sin(p)/m; ay = T*cos(p)/m - g(y) * (horizontal gravity?) For full realism: gravity vector points toward Earth center. Earth center at (-x?, ...). For simplicity, use flat-earth gravity: gravity pulls vertically down and slightly back toward origin horizontally. Real: gravity direction toward Earth center; rocket near origin: gravity vector ≈ ( -g * x / R?, -g, 0 ). Horizontal component ≈ g * x/(R) toward origin... Let's include: r = (x, y, z) relative to Earth center vector: Earth center at (0, -R, 0). Vector from rocket to center = (-x, -R - y, -z), magnitude = R + y (exact: sqrt(x² + (R+y)² + z²) ≠ R+y unless x,z small; exactly: |c - r| where c=(0,-R,0), r=(x,y,z): = sqrt(x² + (R+y)² + z²). The Earth surface under rocket... fine, use approximate: gravity magnitude g(h), direction: toward Earth center normalized: 
gx = -x / d, gy = -(R + y) / d where d = sqrt(x² + (R+y)² + z²)... but x,z grow: at 150s, x ≈ maybe 100-300km? x/R ~ 0.03 → horizontal gravity ~0.3*9.8*0.03 = small. Still include for realism: ax_total = T*sin(p)/m + gx*g(h) where gx = -x/d... careful with signs: gravity accel vector = g(h) * (c - r)/|c - r|. (c - r) = (-x, -R - y, -z). So gvec = g(h) * normalize(-x, -(R+y), -z). Yes. Horizontal component ≈ g(h) * (-x/d). Since x>0, horizontal gravity pulls back toward -x. Good — that's realistic gravity turn physics.

Position integrate: vx += ax*dt;  vy += (T cos p / m + gy*g)*dt... Let's define:

thrustDir = (sin p, cos p, 0) — pitch tilts toward +x. T along thrustDir.
a = thrustDir*T/m + gvec_normalized*g(h).

ax = (T/m) sin p + gx, ay = (T/m) cos p + gy, where gx = g(h)*(-x/d), gy = g(h)*(-(R+y)/d).

Integrate. Clamp y >= 0: if y < 0: y = 0; vy = Math.max(vy, 0)... Actually "the rocket cannot go below the pad": if y<0, y=0, vy=0. Also if on pad and vy<0, vy=0.

Also vx/vy after clamp — fine.

Trail push: state after each step() call: trail.push({x, y, z}). Same array object retained.

Speed: state().speed = current time scale (1 or 10 or 30 or viewer choice... "Speed: 1 for the liftoff (t < 10 s) and then 10, unless the viewer chose a speed: keys 1, 2, 3 (and three buttons) set x1, x10, x30. state().speed returns the current value; reset() clears the viewer's choice."

So logic: currentSpeed = viewerChoice ?? (t < 10 ? 1 : 10). When t < 10 and no viewer choice, speed = 1; at t≥10 default x10. If viewer chose, use their choice regardless of t. reset() clears choice. state().speed returns current speed.

Render loop: calls step(min(delta, 1/30) * speed). Note: min(delta, 1/30)*speed — at x30 that's up to 1s of sim time per frame. Substep 0.02 → up to 50 substeps. Fine.

Camera logic: 
- Phase A (t < ~15s or alt < towerHeight): low camera near pad. Position fixed at e.g. (60, 2.5, 90) or similar, looking at rocket (lookAt rocket position, maybe slightly above base). Keep static once rocket is at low altitude? Low camera near pad looking up at liftoff. Let's set camera at (28, 2.2, 42) roughly, lookAt rocket mid-body. Smooth lookAt: maintain smoothed look target lerped.
- Phase B: chase when rocket alt > 140m (clears tower ~90m). Camera positioned relative to rocket: behind and slightly below, offset in world based on rocket orientation: chaseOffset = rocket position + (-sin(pitch)*? ...). Better: camera behind along -velocity direction: camPos = rocketPos - velNorm * 45 + up*8? But velocity direction tilts with pitch — camera on the opposite side of travel, plus slight perpendicular offset for cinematic. Smooth: cam.position lerps toward desired; lookAt smoothed target = rocketPos + small velocity lead.

Actually, "the viewer travels with it, close to the rocket (within about 100 m, like a chase plane), so the rocket, its plume and the view of the coast, the curve of the Earth and then space are seen from near the rocket". So camera within ~100m of rocket. Keep chase distance ~55m, height offset +6m, slight side offset.

But at high altitude, looking at the rocket from behind with Earth below — camera up vector: maintain world-y up. As rocket tilts with pitch, camera path is basically fine. Near the end of ascent, rocket moves mostly horizontally? Pitch stays 0.5 rad (~29°). Velocity direction: pitch angle from vertical is 0.5 rad → velocity at 30° past horizontal? No: angle from vertical = 0.5 rad ≈ 28.6° from vertical, still mostly up. So rocket still mostly rising; at 200s alt maybe ~120km: mostly vertical. Horizontal x at 200s: integral of vx — ax = T sin p/m ≈ (7e6*0.479/350k) ≈ 9.6 m/s² early... roughly average ~6 → x ≈ 0.5*6*200² ≈ 120km. Hmm that's a lot. Horizontal speed ~ 6*200 = 1200 m/s... Let's not worry; physics is what it is.

Earth sphere: radius R = 6.371e6, center (0, -R, 0). Local ground plane radius 12km (flat) at y=0 — will poke through the sphere where sphere drops below? At distance d, sphere surface at y_s = sqrt(R² - d²) - R ≈ -d²/(2R). At d=12km: -12e3²/(2*6.371e6) = -1.44e8/1.2742e7 ≈ -11.3m. So plane (y=0) stays above sphere — plane occludes sphere locally; visible only if plane ends (12km radius) — beyond that, sphere visible below plane edge... but plane is opaque; beyond its edge you see... the plane edge as a ring, and below/behind it the sphere at -11m — wait the sphere at 12km is at -11.3m, so behind the plane edge you'd see the sphere 11m lower — at 12km away, 11m vertical difference ≈ subtends tiny angle — reads fine as distant ground/ocean. Beyond 12km the sphere continues. Good.

But plane edge from camera at 100km height: plane radius 12km appears as a small disc with a visible rim/edge — beyond rim, the Earth sphere with greenish color. To make it look right, color the sphere like an ocean or like generic Earth surface with similar coloration. At 100km+, sphere surface appears ~ 300km+ away at horizon — tiny detail; a smooth color with slight gradient is fine (looks like oceans/land from far). Use MeshStandardMaterial color #2a4a3a? Or a subtle canvas texture with green/blue patches to fake land/ocean. Nice touch: procedural ocean-green canvas texture repeated.

Hmm, the horizon from 100km: the sphere's curvature will show a nice crisp horizon. Fog: scene.fog = new THREE.Fog(fogColor, 30, 20000)? From 100km altitude, ground at 100km distance with far=20km → fully fogged → ground invisible, sky black — actually that's roughly right: viewed from space, the horizon haze is strong and ground beyond ~15km is hazy. But then Earth invisible at 100km... we want to "see the curve of the Earth". So fog far should increase with altitude: fogFar = 20000 + alt*3 (at 100km → 320km). Fog color also shifts with altitude shader... Fog color can't animate smoothly unless we update it — we can update scene.fog.color each frame based on altitude (lerp pale-blue to dark blue/black). And sky shader matches horizon. Do it: each frame, compute horizonColor = lerp(#cfe3f2, #1a2338, smoothstep(0, 80km, alt)) etc. Update scene.fog.color, fog near/far; update sky uniform.

MeshStandardMaterial with flat plane texture: canvas 1024 canvas used on plane 24km wide → 23m/px — roads painted as 4-8px lines. Plus separate road meshes? Let's paint roads in the canvas texture plus a few 3D roads? Canvas roads fine at low detail; plus low buildings as 3D boxes with gray colors.

Ground texture canvas: green base (scrub) with noise patches (lighter/darker green, tan patches), a dirt runway-ish road along the pad, pad sits on concrete area (draw a concrete rectangle centered where pad is). Roads: one straight road along x axis through the scene, one along z. Buildings: ~20 boxes scattered at 200m-3km from pad, low (5-25m), whitish/gray-beige. Ocean: to one side (say +z direction... wait camera looks at rocket from front-side; ocean "behind the pad" — put ocean along +x? Camera at (28,2.2,42) looking at origin → background is -z direction (looking toward -z, +x? camera at positive x,z looking at origin → looking direction ≈ (-0.55, ..., -0.83): background beyond rocket = -x,-z quadrant). Put ocean at z < -1500 band (behind pad), coast line roughly along x-axis at z ≈ -1500, with the ocean plane extending to horizon (and beyond onto the sphere). And the Cape coast... fine.

Land plane: 24km x 24km. Ocean: another plane from z=-1500... plane geometry offset so it covers z from -1500 to -12000 (length 10.5km) — but beyond 12km plane edge → sphere shows; sphere colored ocean blue-ish would blend. Let's color sphere mostly #2e5f7d (ocean) with subtle green noise patches — and the scrub plane is greener. From low camera, at ~12km distance the plane edge transition to sphere color — mismatch of green vs blue. Make sphere color mostly greenish? Or extend ocean band to match horizon... From ground level, horizon is at ~4.7km (from 2m height) — you can't see beyond 4.7km anyway! Fog far 20km — distant plane fully fogged to horizon color. So the plane edge at 12km is invisible (beyond fog). The sphere visible only from high altitude. From high altitude, the plane (green disc ~24km wide) sits on the sphere (ocean blue) — radius 12km at distance 15km... at 100km altitude, the plane subtends angle atan(12/100) ≈ 7°, a small green disc on a blue Earth — reads as the Florida peninsula coast. Make the plane mostly green with the tan pad area. And the ocean band painted on the plane (z < -1.5km painted blue) extends the "ocean"... beyond 12km the sphere continues as blue → seamless-ish ocean. 

Also pad area concrete drawn in canvas texture + the actual 3D concrete pad mesh (box, ~46x46m, 2m tall, 0.3m above ground? pad top y=2? Let's put pad top at y=2.5, ground plane at y=0.

Pad details:
- Concrete pad: box 46x3x46 (top y=3) with canvas texture (concrete with panel lines, stains).
- Flame trench: dark box/opening — model as trench: two concrete side walls with a dark interior strip beneath pad. Simplest: pad is a box with a groove: build from two half boxes (left/right) with gap in middle along z, top y=3; beneath, a dark box (trench) going down. Rocket sits over the trench at center. Actually typical Falcon 9 trench: pad with a gap in the middle. Let's build pad from 2 boxes each 18m wide on each side, leaving a 10m gap in the middle (trench) along z direction (4m wide trench? make gap 12m). Trench floor at y=-8 (dark). Rocket base at y=3 (pad top). Nozzles descend to y=3? Rocket on pad: base at pad top (y=3). Put a hold-down post under engine? Small box.

- Launch tower: lattice structure ~90m tall next to rocket: legs (4 vertical thin boxes) + horizontal cross beams + diagonal trusses + maybe a small top platform and a swing arm (umbilical arm) attached near rocket top area (cradle arm). Lattice via thin boxes or cylinders — cheaper: use LineSegments for the truss? 3D lattice via boxes: column = 4 corner posts (0.3m boxes) + cross braces (thin boxes rotated). Height 80m, footprint 6x6m. Attach 2-3 horizontal arms toward the rocket (umbilical/service arms) at y=55 and y=70? Rocket 70m tall — arms at y=40 and y=58 toward the rocket. Tower at x=+12m (next to rocket, say at (12, 0, 0)). Rocket at (0,3,0).

- Lightning masts: 4 tall thin lattice masts (~65-75m) around the pad at radius ~60m. Build via cylinder thin + small lattice? Simple: thin cylinder + 3 segments tapering + small sphere tip. Add wire ropes (lines) from tower to ground anchors? Maybe skip. Use Line for guy wires from mast top to ground anchors — nice touch, cheap.

- Flame duct / trench side walls.

- Rocket: build with canvas texture for body markings. Canvas 1024x2048 (wrapping around 3.7m circumference... 1024px / 11.6m circumference ≈ 88px/m fine). Cylinder UV: theta from 0..2π around, v from 0..1 bottom to top. Texture canvas: white base, black/gray band near bottom ("interstage" is separate mesh), flag + "FALCON 9" text + "USA"? Let's draw white body with subtle panel lines, a flag (simple US-ish flag: red/white stripes + blue canton with stars) at upper body, "FALCON 9" black bold text rotated, and a small NASA-ish "CAPE CANAVERAL" text. Also chevron markings near base.

Materials: MeshStandardMaterial (or MeshPhysicalMaterial) with map, roughness ~0.5, metalness ~0.15. Nose cone white shiny-ish. Engine nozzles: dark metallic cones, DoubleSide.

Trail line: THREE.Line with BufferGeometry dynamic positions, max 4000 points, setDrawRange.

Contrail sprites: spawn every ~0.5s of sim time? Actually keep simple: every time step() call... too many. During burn spawn a few puffs behind rocket per frame, each fading over ~6s (real time). Pool 60 sprites, additive-ish? Contrail white opaque-ish. Actually a contrail typically visible in lower atmosphere; keep it always white-ish.

Also steam puffs in the pad area — big billowing clouds. Pool ~400 sprites with individual lifetimes; spawn rate ~ 60/s during burn (until burnout or until alt > 300m?), each sprite: pos = trench exit (x ~ 0, y ~ 3, z ± some, then push sideways along ±z out the trench ends, vy rises after 5s), scale 8→60m, opacity 0.5 → 0 over 8-15s. Spawn at both trench ends (z=±? trench along z). Pad is 46m wide; trench gap 12m wide along z axis centered under rocket. Clouds spawn at (0, 2, ±20) moving outward along ±z at ~12-25 m/s. Also some steam from the rocket base sides.

But also ascent-phase cloud trail behind rocket — contrail line + puffs.

Clouds drift: add slight wind velocity (0.5-1.5 m/s, direction +x+z).

Camera: near-pad phase: pad camera fixed at (26, 2.4, 40) looking at rocket; add subtle shake at liftoff (position jitter proportional to throttle). Transition to chase when alt > 130 or t > ~40s? Use smooth: compute target camera pos & look target each frame based on mode; lerp with smoothing factor based on delta. For pad mode, cam pos = padCamPos fixed (plus tiny shake); lookTarget = rocket pos + (0, 30, 0) (mid-rocket). When alt > 130m, mode=chase: desired cam = rocketPos - velDir*55 + worldUp*10 (worldUp (0,1,0)) rotated? Use direction from rocket along opposite of velocity, then add slight side offset perpendicular: perp = cross(velDir, worldUp) normalized * 8. lookTarget = rocketPos + velDir*30.

Also on reset: camera back to pad mode, lerp smoothly.

Render loop: delta = clock.getDelta(); if (!paused && simTime running...) — note simulate even when? paused pauses stepping. After burnout keep stepping forever (free ballistic)? Flight ends when? "ascent to space" — keep going until t max...? Let's let it continue indefinitely (ballistic), but timeScale default 10. After reaching space and z flight... it just keeps going; fine. Maybe end trail at some altitude? No constraint; keep.

HUD: div with: T+ time (mm:ss or s), altitude km, velocity m/s (and km/s), speed x. Buttons: "x1", "x10", "x30", plus "pause" indicator. Keyboard: '1','2','3' set viewer speeds; also ' ' toggles pause; 'r' resets? Reset maybe 'r'. Buttons clickable.

Nose/fairing details: nose cone: use LatheGeometry for the fairing profile (smooth ogive). Engine nozzles: 5 cones (4 around 1 center? Falcon 9 has 9). Do 3 visible nozzles (petals)? Let's do 5 nozzles: one center + 4 around? Falcon 9 has 9; do 7 (1 center + 6 around). Cone geometry (open) — use CylinderGeometry(rTop small, rBottom 0.75, h 2.5, openEnded true) with metalness 1, dark. DoubleSide.

Interstage: cylinder slightly wider than body at y 54-57, darker (dark gray with ring texture).

Body cylinder radius 1.85, from y=4 to y=54 (50m). Nose fairing lathe from y=57 to y=70 (13m), max radius 1.85 at base tapering to 0.

Engine section: cylinder radius 1.95, y=0-4, darker (engine bay #333), with panel lines.

Fins: Falcon 9 has fins on first stage? Actually no. Falcon 9 doesn't have fins. Skip fins.

Flag on canvas.

Shadows: DirectionalLight castShadow, shadow.camera covering ~150m around pad, mapSize 2048. Rocket castShadow (each mesh), tower castShadow, pad receives. Ground plane receiveShadow.

Bloom threshold: plume is additive bright white (color values >1? With bloom threshold 0.8, ACES... Actually UnrealBloomPass operates on the rendered HDR? With OutputPass and toneMapping at end, bloom pass sees pre-tonemapped linear values; threshold 1.0 might catch only the brightest plume core (color 5x). Let's make plume shader output colors up to 8. Threshold 1.0, strength 0.6, radius 0.4. Sun disc in sky also bright.

Tone mapping ACESFilmic, exposure ~1.1.

Renderer: antialias true, shadowMap enabled (PCFSoft), outputColorSpace default sRGB.

Sky shader: uniforms: uAlt (altitude), sunDir; colors computed in shader from uAlt using mix/smoothstep:
- horizonColor: ground: #dfe9ee (pale), 30km: #b9c9d6, 70km: #5e6c86, 100km: #101223.
- zenithColor: ground: #3a6fd4, 30km: #1e3c6e, 55km: #0c1e3d, 80km: #04060f, 100km: #000000.
- Mix by view direction dot: t = pow(1 - max(dir.y,0), 1.5) etc.
- Sun: disc + glow: s = dot(dir, sunDir); disc = smoothstep(0.9993, 0.9997, s) * white * 3; glow = pow(max(s,0), 600)*... plus warm glow near sun.
- Band of atmosphere: add subtle horizon haze coloring below horizon (dir.y < 0): darker.

Stars: separate points; also draw in sky shader? Points simpler. Stars opacity uniform = clamp((alt - 70km)/20km, 0, 1) * 0.95. Star field: 5000 points on sphere radius 7e6, random dir with y > -0.15 (avoid below-horizon), size 1.4, additive, transparent, depthWrite false, depthTest... they should be occluded by... sky drawn behind everything; stars at 7e6 vs sky sphere 8e6 with parallax — fine. Also stars should be hidden by haze when low — opacity 0 below 60km. Good.

Also add faint sun halo sprite? The sky shader sun glow suffices.

Clouds material: SpriteMaterial with map (canvas soft gradient), transparent, depthWrite false, opacity per sprite (need per-sprite material — pool of ~450 SpriteMaterials each with own opacity — that's 450 materials; sprite material per sprite is common in three.js crowd; fine).

Actually 450 materials might be heavy but okay (each draw call anyway). Sprites each draw call = ~450 draw calls — fine for modern GPUs; can reduce pool to 250 and reuse. Let's pool 300, spawn ~40/s during burn (cap spawn while alt < 50m and t < 60s).

Contrail puffs pool 80.

Performance: fine.

Window.__rocket object with reset/step/state/trail/paused. Note reset should also reset camera mode and cloud pool and trail.

Camera reset on reset: snap camera near pad (set mode and position directly, not lerped, to avoid long lerp): set a flag to snap camera.

Buttons in HUD call viewerSpeed set.

Now the HUD styling: absolute positioned div, monospace font, rgba(0,0,0,0.55) bg, white text, small. Buttons: three small buttons. Also a pause hint.

Sky sphere radius 8e6 with camera far 1.6e7: sphere still within far. Earth sphere radius 6.4e6 at center (0,-R,0): camera near origin → distance ~6.4e6 < far 1.6e7 ✓.

Fog: scene.fog = new THREE.Fog(#cfe3ef, 5000, 30000)? With plane radius 12km, distant parts fog out — good. When high (100km), we want to see Earth curve: fog far should grow to ~5e6. Update per frame: fog.far = 3e4 + alt * 60? At 100km → 6e6. Hmm let's map: want ground at distance ~100km to be visible (slightly hazed). Fog far ~ 2.5e5 at 100km? Fog at distance 100km with far 500km → fog factor 100/500 = 0.2 → light haze. At alt 30km: ground distance 30km; want moderate haze: far 120km → factor 0.25. At low alt: want clear pad (0.2km distance → negligible haze) but horizon haze at 4.7km: far = 20km → at 4.7km factor 0.23. OK: far = 2e4 + alt*4 (at 100km → 4e5). near = far*0.1? Fog near: 1e3 + alt*0.3? Keep near = far*0.15. Fog color: lerp(#d7e6ef, #10182b, clamp(alt/100km)). 

Also update renderer clear color? Sky sphere covers all directions, so no.

DirectionalLight sun position: from azimuth, e.g. direction (-0.55, 0.65, -0.45) normalized * 1e6, position = that. Shadow camera: light at (200, 180, 150) scaled — use large scale: light.position = sunDir * 3000; target at 0; shadow.camera left/right/top/bottom ±150, near 0.5, far 8000. mapSize 2048.

PointLight for engine: color #ffb060, intensity flickers ~ 8000-15000? With physical lights (renderer.useLegacyLights = false default), PointLight intensity in candela; intensity 2000, distance 250, decay 2. Flicker: base 9000 * (0.8+0.2*noise). Also add a small white core sprite at nozzle with additive blending for the blinding white-yellow core.

Plume mesh: geometry = CylinderGeometry(radiusTop=0.9, radiusBottom=2.8, height=1, radialSegments=24, heightSegments=12, openEnded=true). Positioned with top at engine nozzle exit, extends downward (-y). We'll set scale.y = plumeLen, scale.x/z = plumeWid... Actually scaling cylinder: scale y = length; the cone radius scale x/z = width. Update plumeLen = 18 + alt*0.0012 (at 100km → 138m) capped maybe 160. Width grows: widthScale = 1 + alt*0.0008 (at 100km → 1.8). Rotation: plume must point along thrust direction — parent plume to rocket group so it follows; plume geometry oriented along -y already (top toward rocket). Rocket local +y is up along rocket; plume extends -y. Attach plume at y=0 (engine exit) with top at y=-0.5? Engine nozzles extend to y=0 (nozzle tip). Plume from y=-0.5 down. Nozzle exit plane: rocket group at y = padTop? Rocket group origin at nozzle tip (y=0 = bottom of engine section). Base at pad top: rocket.position.y = 3 (pad top). When liftoff, rocket.y increases.

Rocket group rotation: to tilt toward +x by pitch: rotation.z = -pitch? Local +y axis should rotate toward +x: vector after rotation.z = θ: (0,1,0) → (-sinθ?, ...). Rotation about z by angle θ maps (0,1,0) → (-sinθ, cosθ, 0)? Rotation matrix about z: x' = x cosθ - y sinθ; y' = x sinθ + y cosθ. (0,1,0) → (-sinθ, cosθ, 0). We want axis (sin p, cos p, 0) → -sinθ = sin p → θ = -p. Yes: rotation.z = -pitch. ✓. Plume along -y → (sin? ) plume down dir = -(axis) = (-sin p? ...) whatever — plume is child of rocket so it aligns automatically. 

Mach diamonds: in plume fragment shader, brightness stripes along v coordinate: bands = 0.5+0.5*sin(v*freq - time*speed); multiply. Subtle.

Plume shader:
uniforms: uTime, uFlicker, uAlpha, uLen (not needed)
varying vUv (v from 0 top to 1 bottom — cylinder UV: u around, v along height (0 bottom to 1 top for CylinderGeometry? In three.js CylinderGeometry, v=0 at bottom, v=1 at top? I think v goes 0 at top? Let's just use position.y: plume local geometry y in [-0.5, 0.5] (before scale)... To avoid UV confusion, pass local y as varying: varying float vY; in vertex: vY = position.y / 1.0 (geometry height 1, centered) → vY in [-0.5, 0.5], top = +0.5. brightness = smoothstep(-0.5, 0.5, vY)? Core at top (nozzle). Actually real plumes: brightest near nozzle, longer & wider downward, color fades. Let core = exp(-pow(dist,2)). In shader: color = mix(orange, white, core) where core = smoothstep from top. Let me do: t = (vY + 0.5) → 1 at top, 0 at bottom. intensity = pow(t, 1.5). stripes = 0.65 + 0.35*sin(vY*40 - uTime*60) * smoothstep(0.3, 0.8, t). color = mix(vec3(1.0,0.35,0.05), vec3(1.0,0.95,0.8), intensity) * (2.5 + flick*1.5). alpha = intensity * uAlpha. Additive blending, depthWrite false, side DoubleSide.

Width: geometry radius top 0.9 (at nozzle, small) bottom 2.6? Wait plume wider at bottom (exit)? Real nozzle plume: narrow at nozzle then expands. Cylinder top (near nozzle) radius 1.1, bottom radius 2.4. Good.

Also core white sprite: additive sprite at nozzle with intensity flicker, scale ~6m.

Pad plume light: PointLight at rocket nozzle (world) — attach to rocket group at y=-2, color #ffa040, intensity flicker (base 12000 at ground tapering with altitude? In space plume still lights pad? Pad is far below — but light distance limited; set distance 400, decay 2; when rocket is at 10km the light is useless (far beyond distance) — fine).

Sound: none (no requirement; skip).

Contrail: also the trail line geometry — points stored in array of {x,y,z}, but rendering needs y up: world position (x, y + padTop?, z) — rocket y is relative to pad (pad top at 3? Let me define rocket position y = alt (m) which is height of nozzle tip above... let's define alt = rocket local origin height above ground plane (y=0). At liftoff alt = 3 (pad top)? Simpler: define physics y = altitude of rocket base above pad surface? Physics: "alt (m)" altitude — define alt = rocket y where rocket y is the height of the rocket base above the ground (pad top). Let's define pad top as y=0 in physics; world pad top at y=3? Hmm.

Cleaner: physics alt h is height of rocket origin (nozzle tip) above the ground (y=0 world). Pad top at y=2.5. Rocket resting: h = 2.5 (nozzle tip at pad top). Rocket can't go below h=2.5? "cannot go below the pad" — clamp y >= padTop = 2.5. Then initial gravity: at rest T=1.3 m0 g > m g so lifts off immediately. state().alt = h - 2.5? Or just h? Let's report alt as h - 2.5 (height above pad) or just h? Let's define alt = h (above ground/pad plane y≈0). Honestly simplest: set physics y=0 = pad top; world rocket group y = padTopY + y? But then horizontal position same. Clamp y >= 0 in physics. worldPos = (x, padTopY + y, z). Trail points world coords. Sky/camera uses worldPos. Fog uses rocket worldPos. Good: alt = y (m above pad). state().alt = y.

Wait — but if alt=0 at pad and rocket stays y=0 until liftoff, fine.

Physics: integrate (vx, vy) with world-ish flat gravity: gvec components using Earth center at (0, -R, 0) in the same coordinate system as physics (x horizontal, y up). Earth center relative to physics frame: center at (0, -R, 0) (physics y=0 at pad, 2.5m above ground plane but ignore that, negligible). Fine.

Now tower placement: rocket at origin? Tower next to rocket at x=+13m. Pad box 46m wide total (x from -23 to +23), concrete at y 0..2.5 (box height 2.5, top y=2.5), gap in trench: trench along z axis at x in [-6, 6] (12m wide), so pad built from two boxes: left x in [-23,-6], right x in [6,23], each 17m x 2.5m x 46m. Trench floor at y=-6 (dark box) with walls. Rocket at (0, 2.5, 0) on pad... rocket base at y=2.5 (pad top) — nozzle tips hover over trench at center. Good, matches Falcon-9 look (nozzle above trench).

Wait: rocket sits between pad halves over the trench. Tower at x=+13 (on the right half), feet on pad top y=2.5. Pad top y=2.5.

Pad concrete top y=2.5; ground plane at y=0; pad is a raised 2.5m structure (box from y=0 to 2.5). ✓.

Tower: base at (13, 2.5, 0), height 88m → top at 90.5. Lattice: 4 posts (0.35m square) at corners of 5.2m x 5.2m footprint; every 6m horizontal ring beams; diagonal braces on each face — use thin boxes (0.12m). 88m tall with ~14 levels × 4 faces × 2 braces = ~110 diagonal boxes + ring beams — fine as individual meshes? That's ~200 meshes; merge? Use one Mesh per beam — 200 draw calls extra; okay but let's merge using BufferGeometryUtils.mergeGeometries? That requires import from 'three/addons/utils/BufferGeometryUtils.js'. Could do. Or simpler: posts as 4 boxes, rings as 4 boxes per level (14*4=56), diagonals as 4 per level (56) → ~120 meshes. With shadows on — fine, GPUs handle it; keep shadow cast on posts and rings only.

Alternatively make lattice via LineSegments with linewidth 1 — looks thin/cheap. Use boxes but merge every 2 levels? It's fine — total scene meshes maybe 400, each simple — draw calls ~400, OK.

Umbilical arms: 2 horizontal boxes from tower toward rocket at y=40 and y=58, length ~10m (from tower edge x=13-2.6=10.4 to x=2.6), plus a small crane head box.

Lightning masts: 4 at (±55, 0, ±55)? Ground at 0; masts on ground beside pad at radius 55m: positions (±52, 0, ±40)? Build: cylinder (r 0.25→0.12, h 70) + small sphere tip + guy wires (Line, 3 per mast to anchors at radius 25m out). 4 masts × (1 cyl + 1 sphere + 3 lines) — fine.

Ground texture canvas (2048x1024): fill green #3f6b34-ish; add noise blobs (lighter/darker); tan dry patches #7a6b4a sparse; roads: dark gray strips: one horizontal road (along x) at z = -90? Let me place: pad at origin; main road along x at z=+120 (in front), 18m wide; vertical road along z at x=+180, 14m wide. Concrete pad area: drawn rectangle at center matching 46m x 46m at 1:1? Canvas mapping: plane 24000m wide, 2048px → 11.7m/px. 46m pad ≈ 4px — too small to draw pad texture; pad has its own 3D geometry, so don't draw pad in canvas; draw apron (~150m wide asphalt strip) maybe. Buildings: skip in canvas; place 3D boxes.

Roads must be aligned with world axes: plane geometry rotated -PI/2 so plane local x→world x, plane local y→world z. Plane(24000, 24000) with UV 0..1. Canvas: draw road along x: horizontal line across canvas at v = (z_world/24000 + 0.5) → canvas y. Let's define canvas coordinates: px = (x/24000 + 0.5)*2048, py = (z/24000 + 0.5)*1024? Use square canvas 2048x2048 for simplicity (plane 24km, 11.7m/px). Road along x: fillRect(0, py-...) etc. Buildings positions: pick ~18 positions at radius 300-3000m, avoid pad area & roads; boxes 15-45m wide, 8-28m tall, colors #d8d3c8 / #c9c2b4 / #b9b2a8. Some with slight rotation. Plus a few low "hangar" boxes.

Ocean: plane 24000 x 12000 covering z from -12000 to -1200... wait coast should be "behind" pad: ocean on the horizon behind the pad from the camera's view. Camera looks toward -z & -x direction. Let's put ocean along z < -1400 (i.e., toward -z? camera looks toward -z/-x; ocean to the -z side would be behind the pad from that camera). Set coastline roughly along the x-axis at z = -1400, slightly diagonal for aesthetics (rotate ocean plane a bit? keep axis-aligned). Ocean plane: from z=-1400 to z=-12000 (width 10600), x from -12000 to 12000? Plane(24000, 10600). Position center (0, -0.02?, -6700)... slight y offset 0.1? Ocean slightly below land (land at y=0.01? put land at y=0 and ocean at y=-0.35 to avoid z-fight at the seam, the seam will be at coast edge; add a sand strip: narrow sandy plane at coast (z from -1400 to -900, 500m wide, tan color #cbb98a).

Ocean material: MeshStandardMaterial color #1a4a66, metalness 0.1, roughness 0.35, with envMap? No env. Add subtle animated normal? Keep simple: color + slight emissive? It'll look fine with sky reflection via standard material (no reflections without envmap — okay, darker blue). Could add a second canvas texture with noise for wave shimmer — a subtle canvas noise with roughnessMap... Keep it simple: MeshPhongMaterial with specular highlights from the sun (Phong gives specular glint — nice for water). Use MeshPhongMaterial color #14384f, specular #88aabb, shininess 120. Fine.

Sand strip: tan color plane y=0.02.

Land: MeshStandardMaterial with canvas texture, roughness 0.95.

Earth sphere below: radius R, position (0,-R,0), MeshStandardMaterial? Lit by sun — color #1c4a52 (dark ocean-green-ish) with a subtle canvas texture of land/ocean patches (same canvas-ish noise). Use MeshBasicMaterial? Basic won't get sun lighting but ensures visibility. Use MeshStandardMaterial with high roughness. Texture: canvas 512x512 with bands of green/blue noise — fine (tiny detail at distance).

Hmm wait: the Earth sphere at 6.371e6 with camera far 1.6e7 — the sphere is within far range; but the sky sphere radius 8e6 also within far. Both fine. The land plane (24km) is inside. Good.

Camera far: 2e7.

Scene fog near/far update: fogFar = 2e4 + alt*8? At 100km → 8.2e5? Hmm that's ~distance*8 → basically fog barely visible from space. Maybe: fogFar = 3e4 + alt*20 (at 30km → 6.3e5, at 100km → 2e6) — from 100km the ground distance is ≥100km, factor 100k/2M = 0.05 → 5% haze — good. At low alt, far=3e4: at 4.7km horizon factor 0.16 — mild; boost haze near horizon? Fog factor linear: factor = (far - d)/(far-near). Fine. near = far*0.05.

Hmm, but actually from low altitude we want more horizon haze (very hazy at 5km). far=15km, near=3km: at 4.7km → factor 0.8?? factor=(15000-4700)/(15000-3000)=10300/12000=0.86 → nearly fully fog colored — too much. Let's instead use FogExp2? Simpler: Fog with near=4000, far=25000: at 4.7km factor=(25000-4700)/(25000-4000)=20300/21000=0.97?? no wait linear fog factor = (far - d)/(far - near)... In three.js, factor = (far - d)/(far - near) clamped? No — three.js Fog: "factor = ( fog.far - fogDepth ) / ( fog.far - fog.near )" then color = mix(color, fogColor, 1.0 - factor)? Three.js fog: final = mix( materialColor, fogColor, smoothstep... ). Actually: `float fogFactor = smoothstep( fogNear, fogFar, vFogDepth )` — no, three.js: `fogFactor = smoothstep( fogNear, fogFar, vFogDepth )`? Let me recall: in three.js shaders: `float fogFactor = smoothstep( fogNear, fogFar, vFogDepth ); gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );` I believe it's smoothstep( near, far, depth ). Yes (now smoothstep). So at d=4700 with near=4000 far=25000: factor = smoothstep(4000,25000,4700) ≈ small (~0.06). At d=12km: smoothstep(4000,25000,12000)= ((12000-4000)/(21000))=0.38 smooth → ~0.4. Hmm barely hazy.

Alternative: reduce fog far to 12000 with near 2500: at 4.7km → smoothstep(2500,12000,4700) = ((4700-2500)/9500)=0.23 → smooth ~0.12 — still low-ish. To get strong horizon haze, use steep curve — FogExp2 with density 0.00013: at 4.7km factor = 1-exp(-(4.7e3*1.3e-4)^2)? Exp2: factor = 1 - exp(-density² * depth²)? In three.js: `fogFactor = 1.0 - exp( - fogDensity * fogDensity * fogDepth * fogDepth )`. With density 0.00018: at 4.7km: (0.00018*4700)=0.846; factor=1-exp(-0.715)=0.51. At 12km: (0.00018*12000)=2.16; factor=1-exp(-4.67)=0.99. At 1km: (0.18); factor 0.03. Nice — strong haze at horizon, clear nearby. At high altitude, density must decrease: density = 1.8e-4 * exp(-alt/25000)? At 100km → 1.8e-4 * exp(-4) = 3.3e-6 → at ground distance 100km: (3.3e-6*1e5)=0.33 → factor 0.1 — 10% haze at 100km. 

Use FogExp2. Fog color update per frame: lerp(#d5e4ee, #0d1526, smoothstep(0, 100000, alt)). Sky horizon color should match fog color. Nice.

Sky shader horizon color: same lerp; zenith: #2f6cd0 → #000.

Sun elevation: place sun low-ish warm? Cape Canaveral at ~28.5°N. Noon sun high. Let's put sun at elevation 55°, azimuth from south-west so pad is lit from behind-left of camera. Camera looks toward -x,-z. Sun from direction (+x? ) — put sun from (+0.6, 0.75, +0.35) (behind-right of camera, lighting rocket front). Hmm: camera at (26, 2.2, 40) looking at origin; rocket lit from sun at direction (normalized) (0.55, 0.75, 0.45)?? Light direction points from light toward scene; light position (0.55,0.75,0.45)*d → light rays toward origin from upper right-back-front? Camera at (+x,+z), so sun at (+x,+y,+z) lights the side facing camera. Good: sun dir from origin toward light: (0.55, 0.72, 0.42). Slight warm color.

Shadows from tower & rocket cast onto pad/ground — nice.

Bloom: EffectComposer with RenderPass, UnrealBloomPass(Vector2(w,h), strength 0.55, radius 0.5, threshold 1.0), OutputPass. Note renderer.toneMapping set; OutputPass applies tonemapping & color space. When using EffectComposer with OutputPass, renderer.toneMapping is applied in OutputPass. Set renderer.toneMapping = THREE.ACESFilmicToneMapping and renderer.toneMappingExposure = 1.0; OutputPass reads it. OK.

Sky material doesn't need tonemapped? It goes through composer so yes everything tonemapped — keep sky colors reasonably bright (values around 1.2 for sun disc via shader).

Now trail rendering: THREE.Line with LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.55, depthWrite: false }). With additive? White normal blending fine. Geometry: BufferAttribute positions dynamic (max 8192). Add slight y-offset? No.

Contrail volumetric puffs: spawn every ~0.35s sim time when alt < 60km (trail visibility) — actually always spawn but fade after 8s. Pool 70. Each: pos = rocket world pos + random offset; vel = small backward? Keep static drift with wind; scale grows 2→16m; opacity 0.35→0; lifetime ~9s sim? Use real-time lifetime (6-10s real). Hmm, at x30 speed the trail line shows the path; puffs optional. Let's spawn puffs at alt < 80km, lifetime 7s, max 70.

Cloud spawn conditions: during burn (sim t < 200?) — real Falcon 9 clouds during liftoff only. Spawn for first 45s of burn or until rocket > 120m: rate = 90/s * (1 - alt/200). Spawn at trench ends (0, 2.2, ±6..±18) and also along trench sides (±? trench runs along z; ends at z=±23). Place spawner at z=-18 and z=+18 (trench ends), velocity (±z) 8-20 m/s plus slight x spread; vy: starts ~1.5 m/s, rising slowly; scale grows 4→55m; opacity start 0.5, fade by 60-80%. Lifetime 12-18s. Wind: velocity += (windX, 0, windZ)*dt... wind (1.5, 0.3, 0.8) m/s. When particle alt > 300m, fade faster (it's being carried away?) Actually trench rolls out along ground then rises: after 6-14s lifetime? Give each particle: speed declines over time (drag), rise increases with age: vy = min(vy + dt*0.8, 6).

Also ambient low-altitude haze ring? skip.

Mach diamonds done in shader.

Now, code structure:

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js'; // ? 
```
The Sky addon exists (three/addons/objects/Sky.js). Requirement suggests "e.g. the Sky addon". The Sky addon with turbidity etc. could work, but its look is a midday atmosphere — decent but I can't easily drive it to black at 100km? Actually the Sky addon computes atmosphere based on position; it'll keep blue even at space. Custom shader gives the black space transition — better. I'll write my own sky shader ("your own shader" allowed).

Imports needed: THREE, EffectComposer, RenderPass, UnrealBloomPass, OutputPass.

Let's write the code.

Renderer:
```ts
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
document.body.appendChild(renderer.domElement);
```

Scene, fog: new THREE.FogExp2(0xd5e4ee, 0.00016).

Camera: fov 55, near 0.5, far 2e7.

Sun: 
```ts
const sunDir = new THREE.Vector3(0.55, 0.72, 0.42).normalize();
const sun = new THREE.DirectionalLight(0xfff2e0, 3.2);
sun.position.copy(sunDir).multiplyScalar(1800);
sun.castShadow = true; shadow camera ortho ±160, near 1, far 5000, mapSize 2048, bias -0.0005, normalBias 0.02? use normalBias 0.5.
```
Shadow camera must cover pad + tower (~100m) — ±120 fine.

HemisphereLight (sky blue / ground green, 0.5) + ambient small.

Sky sphere:
```ts
const skyGeo = new THREE.SphereGeometry(8e6, 32, 32);
const skyMat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: {uAlt: {value:0}, uSunDir: {value: sunDir}}, vertexShader, fragmentShader });
```
fragment:
```glsl
varying vec3 vDir;
uniform float uAlt; uniform vec3 uSunDir;
// stops
vec3 zen = mix(vec3(0.16,0.36,0.78), vec3(0.0), smoothstep(0.0, 90000.0, uAlt));
```
Let me carefully define color stops using a helper mix chain:
```glsl
float d = clamp(uAlt / 100000.0, 0.0, 1.0);
// zenith
vec3 zen = vec3(0.20, 0.42, 0.82);
zen = mix(zen, vec3(0.05, 0.10, 0.28), smoothstep(0.0, 0.38, d));
zen = mix(zen, vec3(0.005, 0.008, 0.03), smoothstep(0.38, 0.75, d));
zen = mix(zen, vec3(0.0), smoothstep(0.75, 1.0, d));
// horizon
vec3 hor = vec3(0.85, 0.90, 0.94);
hor = mix(hor, vec3(0.62, 0.70, 0.82), smoothstep(0.0, 0.35, d));
hor = mix(hor, vec3(0.16, 0.18, 0.26), smoothstep(0.35, 0.72, d));
hor = mix(hor, vec3(0.01, 0.01, 0.02), smoothstep(0.72, 1.0, d));
float h = clamp(vDir.y, -1.0, 1.0);
float t = pow(clamp(1.0 - h, 0.0, 1.0), 1.4); // 1 at horizon
vec3 col = mix(zen, hor, t);
// below horizon: darken to ground haze
col = mix(col, hor * 0.55, smoothstep(0.0, -0.12, vDir.y));
// sun
float s = max(dot(vDir, uSunDir), 0.0);
col += vec3(1.0, 0.95, 0.8) * pow(s, 1800.0) * 8.0; // disc-ish
col += vec3(1.0, 0.92, 0.75) * pow(s, 60.0) * 0.5;  // glow
vec3 final = col;
gl_FragColor = vec4(final, 1.0);
```
Map "d" = alt/100km: at 100km, zen=0 black ✓, horizon nearly black ✓. At 40km (d=0.4): zen ≈ mix(blue→darkblue at smoothstep(0,0.38,0.4)=1 → vec3(0.05,0.10,0.28)) then mix toward near-black at smoothstep(0.38,0.75,0.4)≈0.05 → stays dark blue. ✓

uAlt should maybe be relative to rocket's altitude; use rocket worldPos.y.

Stars: 6000 points; opacity uniform computed in JS each frame; fade: uOpacity = smoothstep(55000, 75000, alt)*... "Stars must appear above about 70 km and be clearly visible above 100 km": opacity = smoothstep(70000, 100000, alt). Use PointsMaterial with size 1.6, sizeAttenuation false, transparent, depthWrite false, additive. Random directions on sphere radius 7.5e6, y from -0.05..1 (avoid below horizon). Slight size variation via... PointsMaterial fixed size — fine, add second points cloud for bigger stars? Keep one, size 1.8.

Also sun disc: already in shader.

Rocket group: build with canvas texture.

Canvas body texture (512 x 2048? body height 50m, canvas should be at least 256x1024). Let's do 1024 x 1024 (wraps around body 11.6m circumference — 1024px = 113px/m, fine; body length 50m → v covers 50m, 1024px → 20px/m — text might look fine). Let's draw:
- Fill white (#f2f3f5).
- Subtle panel: horizontal thin lines every 8m (alpha 0.06 dark).
- Upper area (v from 0.75..0.9): flag at v~0.8: canvas coords: v=0 at bottom (texture v maps 0 at cylinder bottom? For CylinderGeometry, v=0 at bottom, v=1 at top; canvas y = (1 - v)*H). Draw:
  - flag: x center at some u (say u=0.35), y at ~62% from top (upper body): stripes red/white, blue canton with white dots; 20m wide? Draw at pixel scale: body canvas maps full circumference 11.6m → 1024px. Flag ~2.2m wide → 193px. Height 1.4m → 125px.
  - "FALCON 9" big bold black text near u=0.12? Draw along vertical? Text on cylinders: typically text printed horizontally around the body — draw horizontal text across ~60% of circumference: ctx.font bold 64px Arial, textAlign center, letterSpacing... Place at v ≈ 0.55 (canvas y ≈ (1-0.55)*1024 ≈ 460). Text "FALCON 9" width ~500px.
  - small text "NASA" ? Skip. Add small flag + "FLORIDA"? Keep: flag + FALCON 9 + small "CAPE CANAVERAL" text.
- bottom band: dark gray strip at v<0.03 (engine separation line).

UV wrap: cylinder texture wraps 2π; make u seamless: text won't cross seam if placed within u 0..0.7.

Also add a thin black band texture for interstage mesh: separate canvas: dark gray with horizontal rings. Or just material color #3a3d42 with roughness 0.6.

Nose fairing: LatheGeometry: profile points from (r=1.85, y=0) to (0,y=13) with smooth ogive-ish curve. Points: 
```
const pts=[]; const H=13; const R=1.85;
for(let i=0;i<=20;i++){ const t=i/20; const y=t*H; const r=R*Math.cos(Math.pow(t,1.35)*Math.PI/2*0.98); pts.push(new THREE.Vector2(Math.max(r,0.01), y)); }
```
cos curve: at t=1 → cos(~0.98*π/2)=cos(88.2°)=0.031 → r≈0.057. OK. Nose material: white, roughness 0.35, slight metalness 0.1.

Add nose tip small capsule? fine.

Engine bay: cylinder r=1.92, h=4, color #2f3136 metalness 0.7 roughness 0.4, with bolt details? skip.

Nozzles: 7 nozzles: 1 center + 6 at ring r=1.15 (angle offset). Cone: CylinderGeometry(0.32, 0.78, 2.4, 16, 1, true), MeshStandardMaterial color #5a5a5e metalness 0.9 roughness 0.35, side: DoubleSide. Positions: y = -1.2 (center of nozzle), x/z ring. Rocket group origin: nozzle tip at local y=0 → engine bay from y=0 to 4, nozzles from y=-2.2 to 0? Let's set nozzle tip at y=0: nozzle cylinder centered at y=1.2, radius top 0.32 bottom 0.78 — wait top should be at nozzle exit... nozzles expand downward: small radius at top (attachment to engine), wide at bottom (exit). Top radius 0.34, bottom 0.8, height 2.4, center y = 1.2 → bottom at y=0 (exit), top at y=2.4; engine bay from y=1.8 to 5.8? Hmm simplify: total rocket 70m: nozzles 0..2.2; engine bay 2.2..5.2 (3m); body 5.2..55.2 (50m); interstage 55.2..58.2 (3m); nose 58.2..71.2 (13m)? That's 71.2 — fine "about 70m". Let's make nose 11.8m: 58.2..70.0. Nose lathe H=11.8.

Nozzle exit at y=0. Plume attached at y=0 extending down (-y). Rocket group position y = padTop + y_physics... wait physics alt=y is rocket base height above pad; world rocket origin y = padTopY + alt. Let's call padTopY = 2.5. But wait: physics alt starts at 0 (base on pad). state().alt = alt. World = padTop + alt? Hmm — but then altitude reported 0 at pad (fine).

Pad: ground plane y=0; pad box top y=2.5 (boxes y 0..2.5). Rocket origin (nozzle tips) at y=2.5 world during rest. Physics y=0 = pad top. Camera near pad at world (26, 4.5, 40)? Camera y 2.2? Let's set camera height 3.2 (slightly above pad top? Camera should be on the ground next to pad, not on pad). Place camera on ground: pos (30, 1.9, 42) — on ground level (y=1.9m) looking up at rocket. Good "low camera".

Clouds spawn: at trench ends: world (0, 2.4, ±21), trench gap along x∈[-6,6] — spawn center x in [-4,4], z = ±20..26.

Tower at x=+13: right pad half spans x∈[6,23] — tower at (13, ...) footprint 5.2m → x 10.4..15.6 ✓ fits.

Now physics:

```ts
const m0=550000, mDry=220000, burnTime=200, g0=9.81, R=6371000;
const g0Grav = 9.81;
const thrustBase = 1.3 * m0 * 9.81;

function pitchAt(t){ if(t<=10) return 0; if(t>=150) return 0.5; return 0.5*(t-10)/140; }

const sim = {
  t: 0, x: 0, y: 0, vx: 0, vy: 0, z: 0, vz: 0,
  ...
};
function step(dt){
  let remaining = dt;
  let acc = sim.vy; //? compute net vertical accel
  while(remaining > 0){
    const h = Math.min(remaining, 0.02);
    const t = sim.t;
    const m = m0 + (mDry - m0) * Math.min(1, t / burnTime);
    const T = t < burnTime ? Math.min(thrustBase, 3*m*g0) : 0;
    const pitch = pitchAt(t);
    const alt = sim.y;
    const g = g0 * Math.pow(R/(R+alt),2);
    const d = Math.sqrt(sim.x*sim.x + (R+alt)*(R+alt) + sim.z*sim.z);
    const gx = g * (-sim.x/d);
    const gy = g * (-(R+alt)/d);
    const ax = (T/m)*Math.sin(pitch) + gx;
    const ay = (T/m)*Math.cos(pitch) + gy;
    const az = 0; // no lateral thrust; could add slight? keep 0.
    sim.vx += ax*h; sim.vy += ay*h; sim.vz += az*h;
    sim.x += sim.vx*h; sim.y += sim.vy*h; sim.z += sim.vz*h;
    if(sim.y < 0){ sim.y = 0; if(sim.vy < 0) sim.vy = 0; }
    sim.t += h;
    remaining -= h;
  }
}
```
Hmm: during burn with T=1.3 m0 g... vertical accel = T cos(p)/m - g cos? At t=0: T=1.3*m0*g → ay = 1.3g - g = 0.3g ✓.

z motion: keep z=0 (pitch direction +x, motion in x-y plane). az=0, vz=0 always. state().speed = hypot(vx, vy, vz). vel: vertical velocity? state().vel = sim.vy (vertical). And 'speed' = velocity magnitude — but they define speed as time scale elsewhere ("Playback speed (the flight lasts minutes...: speed is the time scale... state().speed returns the current value"). CONFLICT: state() has { t, alt, vel, acc, pitch, speed } where speed is the time scale?! "Playback speed (the flight lasts minutes...): speed is the time scale. ... state().speed returns the current value; reset() clears the viewer's choice."

So in state(), speed = time scale. Then vel = vertical velocity? And acc = net vertical acceleration. alt = altitude. So state() = { t, alt, vel, acc, pitch, speed } where:
- t: mission time (s)
- alt: m
- vel: m/s — probably total speed or vertical? "velocity" shown in HUD as "velocity" — I'll give vel as total velocity magnitude (speed of rocket), and speed as time-scale factor. Hmm that's ambiguous. Alternatively vel = vertical velocity and speed = time scale. The HUD: "T+ time, altitude in km, velocity". Display vel.

Wait — maybe they intend vel = vertical speed, speed = total speed? But then "speed ... time scale ... state().speed returns the current value" — the playback speed section says state().speed returns current time scale. So speed = time scale. vel then must be rocket velocity: use total velocity magnitude (m/s). acc = net vertical acceleration. pitch = rad. Good.

Net vertical acceleration (acc): store from last substep: acc = ay_total? "net vertical acceleration" — total vertical accel (thrust_y/m + gravity_y). Store.

state(): { t, alt: sim.y, vel: Math.hypot(vx,vy) (total), acc: lastAcc, pitch: pitchAt(sim.t), speed: currentSpeed() }.

Hmm wait, actually let me reconsider: maybe vel = velocity magnitude and speed = time scale. I'll do that.

acc: keep as net vertical acceleration from physics (ay). During burn ~ (T cos p/m - g). ✓

Trail: push after each step() call: trail.push({x: sim.x, y: sim.y + padTop, z: sim.z}). "one per step() call" ✓. reset: trail.length = 0.

paused: property on __rocket object, default false.

Speed:
```ts
let viewerSpeed = null; // 1|10|30
function currentSpeed(){ return viewerSpeed ?? (sim.t < 10 ? 1 : 10); }
```
is it "t < 10 s" meaning sim.t < 10. Yes.

reset(): sim.t=0; x=y=0; vx=vy=vz=0; trail.length=0; viewerSpeed=null; paused stays? "reset() clears the viewer's choice" — paused? reset doesn't say to toggle paused. Keep paused unchanged? Safer: set paused=false? Hmm — reset shouldn't necessarily change pause state; leave paused as is. Actually typical: reset() → t=0, trail emptied, viewer choice cleared. Leave paused as-is.

Rocket orientation: worldPos = (sim.x, padTop + sim.y, sim.z). rotation.z = -pitch. Rocket group also slight roll? No.

Camera:
- padCamPos = (34, 3.0, 46), padLook = smoothed.
- chase: desired = rocketPos - velDir * d + up*7 + perp*6, d = clamp(38 + alt*0.02, 38, 70)? "within about 100 m" ✓ (~45-60m).
- Smooth: camPos.lerp(desired, 1 - exp(-dt*2.2)); lookTarget.lerp(desiredLook, 1-exp(-dt*3)).
- Mode switch: if sim.y > 130 → chase; else pad. Hysteresis? Once chase, stay chase (rocket never decreases altitude) ✓.

Camera shake during liftoff: in pad mode, add small random offset scaled by throttle*... shake = (1 - sim.y/80 clamped) * (0.3 + throttle*0.8) * random per frame... Use small sin-based jitter: shakeAmt = (throttle? 0.35 : 0) * clamp(1 - y/150,0,1); camera pos += (rand-0.5)*shakeAmt in x/y/z, and lookTarget jitter. Subtle.

Rocket scale... let me also think about what camera looks at: in chase mode, lookAt rocket pos + velDir*8 (slightly ahead). In pad mode, lookAt rocket pos + (0, 30, 0).

Smooth initial: on reset, snap camera to pad pos & look target (set camera position immediately).

Ground plane texture: canvas 2048, base green #47702f? Florida scrub: more olive/khaki: #5b6e35 with patches #6d7a3e, #42592c, tan dry #7a6b46 clusters, noise speckle. Roads: dark gray #3c3f42 strips: horizontal road along z=+150? Let me define roads: ring road along x at z = +180, width 20m; road along z at x = +240, width 18m. Draw with canvas rects. Also paint a pale sandy patch under pad area? The pad 3D mesh covers center. Road markings: white dashed center line.

Buildings: generate ~16 buildings: positions: pick random radius 350..3500m, angle random, skip if within road corridors or angle toward ocean (z< -1200 is ocean — skip those) and not too close to pad (>200m). Each: box w 18-40m, d 14-36m, h 8-26m, color from palette [#cfc9bc, #b8b2a4, #d9d2c4, #c2b7a6, #a9a294]. rotation y random. castShadow ✓. Also 2-3 "hangar" long boxes.

Pad 3D mesh: two boxes:
- left: x from -24 to -6 → width 18, center x = -15; z from -24 to +24 (48m); height 2.5 → box(18, 2.5, 48) center (-15, 1.25, 0).
- right: center x = +15 (x from 6 to 24).
- trench floor: dark box (12, 1, 48) center (0, -4, 0)? Trench walls: the pad halves already have vertical sides; trench floor at y=-3.5: box(12, 1, 48) center (0, -4, 0). Color #2e2e30. Trench depth walls: pad bottom at y=0; trench goes below ground?? Ground plane at y=0 — trench below ground plane would clip against plane? The plane is flat; trench is a gap in pad (above plane). Beneath pad the plane is flat at y=0. Trench: from y=0 (ground plane) to y=2.5 top? Trench walls built into pad boxes; trench interior: dark box (11.6, 2.6, 46) center (0, 1.3, 0) with dark material, so inside the gap is dark. Since ground plane is at y=0 and pad halves span y 0..2.5, the gap shows the ground plane (green) beneath — need dark trench interior: put dark box at 0.05..2.5: box(11.5, 2.55, 46) center (0, 1.25, 0) color #1c1d20 → covers gap, looks like dark trench. ✓ simpler.

Concrete texture canvas: gray base #b0aca4 with noise, panel seams (lines every 8m? pad boxes 18m x 48m — draw seams every 6m along x/z), subtle stains. Map onto boxes — boxes UV per face; texture repeat: set repeat (2, 6)? Boxes share one material — set texture with wrapS/T repeat. Box UV: each face gets 0..1 — texture would stretch; fine with noise + seams at 2m scale... Let's just use a procedural noise canvas and repeat 3,3 — seams approximate. OK.

Also add hold-down ring: small dark cylinder under engine (radius 1.9, height 0.3) at pad top center.

Launch mount: small 4 posts from pad to rocket? Falcon-9 has a hold-down; simple: dark cylinder ring.

Tower mesh details:
```
function buildTower(x=13, z=0, height=88, footprint=5){
  group; posts: 4 posts of box(0.35, H, 0.35) at (±2.6, H/2, ±2.6) relative.
  rings every 6m: 4 boxes forming rectangle: horizontal beams box(5.2, 0.28, 0.28) along x at z=±2.6, and box(0.28,0.28,5.2) at x=±2.6 — per level 4 boxes; ~14 levels → 56 boxes.
  diagonals: per level per face 1 diagonal box rotated: length = sqrt(6² + 5.2²) ≈ 7.97... each face diagonal: box(0.16, 8.2, 0.16) rotated about the horizontal axis by atan2(6, 5.2)≈49°. ~14*4 = 56 boxes.
  crane arm at top: box(6, 0.6, 0.6).
  umbilical arms: horizontal box from x offset toward rocket: length 8m at (x→x-2.6... ) place at y=38 and y=58, box(8, 1.6, 0.9) from tower toward rocket (local x negative direction).
  color: safety yellow-ish? Falcon-ish pads: white/gray tower. Use #d8d5cc with darker trusses #9a978e.
}
```
Total meshes ~ 130 — fine.

Lightning masts: 
```
positions (±55, 0, ±48) plus maybe 2 more at (0,0,-70). Use 4-6 masts. Each: CylinderGeometry(0.16, 0.5, H) H=72, dark steel color; tip sphere r=0.5; guy wires: Line from top to anchor at radius 26 (3 anchors each 120°). Small anchor blocks.
```

Rocket: also cast shadows. Plume & core sprites don't cast shadow.

Contrail: also a line from trail points. Rebuild positions: each step() call pushes one point; the line has up to N points. N could grow unboundedly (flight hours at x30: 30s/frame*? ). step called ~60/frame; points accumulate: over a 5-min sim at x10, step calls = frames... At x10, each frame advances sim 10/60*... hmm per frame: min(delta,1/30)*speed ≈ (1/60)*10 = 0.167s of sim; trail points = wall frames × 1 = ~60/s real. 5 min real → 18000 points. Cap trail at 12000 points; when exceeding, shift() (drop oldest)... "trail emptied" only on reset; cap: if trail.length > 10000, drop oldest 1000 — that mutates the array but keeps object identity ✓ (reset requires same array object; dropping elements is fine).

Line geometry: positions Float32Array(maxN*3); setDrawRange(0, count).

Now: rocket body texture canvas function. Let's write:

```js
function makeBodyTexture(){
  const W=1024,H=2048; //? use 1024x2048 to be safe with text.
  const c=document.createElement('canvas'); c.width=W; c.height=H;
  const x=c.getContext('2d');
  x.fillStyle='#f4f5f7'; x.fillRect(0,0,W,H);
  // subtle vertical panel seams
  x.strokeStyle='rgba(120,125,135,0.25)'; x.lineWidth=2;
  for(let i=1;i<8;i++){ x.beginPath(); x.moveTo(i*(W/8),0); x.lineTo(i*(W/8),H); x.stroke(); }
  // horizontal panel lines every 1/10
  x.strokeStyle='rgba(120,125,135,0.18)';
  for(let i=1;i<10;i++){ x.beginPath(); x.moveTo(0,i*(H/10)); x.lineTo(W,i*(H/10)); x.stroke(); }
  // Flag (in upper-middle area)
  const fx=W*0.28, fy=H*0.30, fw=230, fh=140;
  // stripes
  for(let i=0;i<7;i++){ x.fillStyle=i%2? '#d23b3b':'#ffffff'; x.fillRect(fx,fy+i*(fh/7),fw,fh/7+1); }
  x.fillStyle='#1e3a6e'; x.fillRect(fx,fy,fw*0.42,fh*0.55);
  x.fillStyle='#fff';
  for(let r=0;r<4;r++) for(let col=0;col<6;col++){ x.fillRect(fx+12+col*fw*0.065, fy+10+r*fh*0.12, 8,1); } // tiny star dots
  ...
  // Text
  x.fillStyle='#14161a'; x.font='800 150px Arial'; x.textAlign='center';
  x.fillText('FALCON 9', W*0.52, H*0.62);
  x.font='600 44px Arial'; x.fillStyle='#3a3d44';
  x.fillText('CAPE CANAVERAL', W*0.52, H*0.70);
  // bottom dark band
  x.fillStyle='rgba(20,22,26,0.85)'; x.fillRect(0,H*0.93,W,H*0.07);
  const tex=new THREE.CanvasTexture(c); tex.colorSpace=THREE.SRGBColorSpace; tex.anisotropy=8;
  return tex;
}
```
Text on cylinder at u 0.3-0.7 — where's the text relative to rocket front (facing camera)? Camera looks from +x,+z toward origin. Cylinder UV u=0 starts at... CylinderGeometry: u goes around starting at +x? In three.js CylinderGeometry, uv.x = u = θ/(2π) where vertices start at +x? Actually the cylinder is built: vertex.x = r*sin(θ), vertex.z = r*cos(θ); θ from 0..2π; uv.x = θ/(2π)... Let me recall: in CylinderGeometry generateTorso: 
```
const theta = u * thetaLength + thetaStart;
vertex.x = radius * Math.sin(theta);
vertex.z = radius * Math.cos(theta);
uv.x = u? 
```
I believe uv.x = u (θ/thetaLength). With thetaStart=0: vertex at θ=0 is (0, ., r) → +z direction. So u=0 faces +z. Camera at +x+z — text centered at u=0.5 faces (-z?) u=0.5 → θ=π → (-sin0?) sin(π)=0, cos(π)=-1 → (0,., -r) → faces -z. Hmm that faces away from camera. Flag at fx u=0.28 → θ=0.28*2π=100.8° → (sin100.8°*r, cos100.8°*r) = (0.98r, -0.2r) → faces +x mostly — camera at (30,2,42) looks from direction (0.58,?,0.81) normalized → facing toward +x+z quadrant. u=0.28 → faces (0.98, -0.2) → mostly +x ✓ partially visible. Text centered u=0.52: θ=187° → (sin187=-0.12, cos187=-0.99) → faces mostly -z ✗ away from camera. Let's shift text to u≈0.12 (θ=43°: (0.68, 0.74) → faces +x+z toward camera ✓). Put flag u≈0.62? θ=223°→ (sin223=-0.69, cos223=-0.73) → faces -x-z (away). Move flag to u≈0.2 (+x+z ✓) and text u≈0.52... no: text center u=0.15? Let's place: flag around u=0.16 (x=W*0.16), text at u=0.16 as well? Text width 800px > 1024*0.2... text spans u 0.16±0.3 = -0.14..0.46 → crosses seam at u=0! Seam at u=0: θ=0 → vertex at +z. Camera at +z side — a text crossing the seam would be visible... Actually if text centered at u=0.16 with width ~600px centered: spans px 0.03..0.35 → seam cross on the left edge. Better: place text centered at u=0.52? faces -z ✗.

Better approach: make text run along the length? Falcon-9 text runs vertically along the side. Rotated text: draw vertically — "FALCON 9" rotated 90°, reading bottom-to-top on the side facing camera. That looks like real launch photos. Let's do: save ctx, translate to (centerX, H*0.5), rotate -90°, fillText with width limited. Canvas u = 1024px around 11.6m: text height 100px = 1.1m; band across u: fine at u≈0.15. Reads top-down? rotate -90°: text baseline... let's experiment mentally: translate(x0,y0), rotate(Math.PI/2)? I'll do rotate(-Math.PI/2) and fillText at (0, 0) with textAlign center — text runs upward (bottom-to-top) — matches Falcon (text reads bottom-up? Actually Falcon text reads bottom-to-top on the side). Fine.

Also flag: place at u≈0.13, y≈0.42H.

Actually — do we even know the exact cylinder UV mapping in three.js? Let me double check from source (CylinderGeometry): generateTorso:
```
for (let y = 0; y <= heightSegments; y++) {
  const v = y / heightSegments;
  ...
  for (let x = 0; x <= radialSegments; x++) {
    const u = x / radialSegments;
    const theta = u * thetaLength + thetaStart;
    const sinTheta = Math.sin(theta);
    const cosTheta = Math.cos(theta);
    vertex.x = radius * sinTheta;
    vertex.y = -v * height + halfHeight;
    vertex.z = radius * cosTheta;
    ...
    uvs.push( u, 1 - v );
  }
}
```
So v=1 at bottom (uv.y=1 at y=-height/2... wait vertex.y = -v*height + halfHeight: at v=0, y=+half (top), uv.y = 1. At v=1, y=-half (bottom), uv.y=0. So uv.y=1 at cylinder top ✓ (matches standard). And u: vertex (sinθ, ·, cosθ). u=0 → (0,·,r) facing +z. u=0.25 → θ=90° → (r,·,0) facing +x. u=0.5 → (0,·,-r) facing -z. u=0.75 → facing -x.

Texture wraps: u=0 at +z. Camera direction from origin: camera at (30,2,42) → direction from origin to camera: (0.58,?,0.81) → normalized-ish (0.58,0,0.81) → angle θ_cam = atan2(x, z) = atan2(0.58, 0.81) ≈ 35.6° → u_cam = 35.6/360 ≈ 0.099. So the point facing camera is at u≈0.10. Great: place text/flag around u=0.10 center (canvas px = 0.10*1024 ≈ 102px). Hmm wait — that means text spans u 0.10±0.15 → -0.05..0.25, crossing seam at u=0 (+z direction at θ=0 facing... u=0 faces +z exactly — camera at u=0.10, so seam is just left of camera center — text crossing seam would be deformed. Keep text centered at u=0.10 with width 500px (±250px = ±0.24u → -0.14!) too wide. Width 400px (±200px → ±0.2u) → spans -0.10..0.20 — crosses seam ✗. Width 320px (±160px = ±0.156u) → -0.06..0.25 ✗.

Alternative: rotate body mesh so text faces camera: rotate the rocket group around y so that the text side faces the camera direction: if text drawn at u=0.5 (facing -z), rotate rocket y-rotation = π + θ_cam... rotation.y = angle to rotate +z toward camera azimuth: mesh rotation.y should make the text face camera. Simplest: keep text centered at u=0.52 (facing -z... no.

OK cleanest: draw text centered at u=0.0±? No. Let's just rotate the whole rocket mesh so that u=0.5 (canvas center, θ=π, facing (0,·,-1)) faces the camera. We want the facing direction = normalize(camPos.xz) = (0.58, 0.81) → angle φ = atan2(0.58,0.81) = 35.6° in the (x,z) system measured from +z toward +x = atan2(x,z)=35.6°. Direction facing = (sin φ, cos φ) in (x,z). The face direction at u=0.5 is (sin π, cos π) = (0, -1). Rotating mesh by rotation.y = α: the mesh's local direction (0,·,-1) rotates to (sin(α+π)?, cos(α+π)?) — rotation about y by α: (x,z) → (x cosα + z sinα, -x sinα + z cosα)? Rotation matrix about Y: x' = x cosα + z sinα; z' = -x sinα + z cosα. Local dir (0,-1) (x=0,z=-1): x' = -sinα; z' = -cosα. We want that = (sin φ, cos φ) = (0.58, 0.81): -sinα = 0.58 → sinα = -0.58; -cosα = 0.81 → cosα = -0.81 → α = π + 35.6°? sin(215.6°) = -0.58 ✓ cos(215.6°) = -0.81 ✓. So rotation.y = 215.6° = 3.76 rad. But the rocket pitches/rotates in animation around z — rotating around y fights with pitch rotation order. Rocket group rotation order: set rotation.order = 'YZX'? We need: first pitch about z (local), with the text side facing camera... Actually pitch is small (≤0.5 rad); rotating text toward camera by 3.76 rad in local y would also rotate the direction of pitch — messy.

Alternative simplest: change the canvas so text is drawn twice / mirrored at u≈0.1 region... Let me just draw text at u=0.10 (px=102) with max width 340px but draw it horizontally reading left-to-right facing +x+z... hmm 340px = 3.9m wide band on 11.6m circumference — "FALCON 9" in one line across u 0.03..0.17: width = 0.14*1024px? No wait: px width 340px → u span 340/1024 = 0.33 → from u=0.10-0.165=−0.065 → crosses seam at 0. Hmm px width: text 8 chars; let me make canvas 2048px for the body (circumference 2048/11.6 = 176px/m) → text width 500px = 2.8m? No wait — Falcon-9 "FALCON 9" letters are huge (~4m). Width 500px on 2048 canvas = 2.8m — too small. Falcon-9: letters ~2.5m tall, text width ~6m? Eh. Let's target: text height 220px (1.25m on 176px/m) and width ~1000px (5.7m) — spans u 100/2048? Centered at u=0.10 → px center 205, span ±500 → px -295.. wait px center 205px, span 205±... no 1000px → ±500px → -295..705 → crosses 0 ✗.

OK alternative: draw text TWICE: twice around the body (u=0.10 and u=0.60) — that's how real rockets do it (branding on both sides). Text at px center u=0.10 → 205px; spans -295..705. Crossing seam means it wraps to the other side — the wrap itself is continuous (texture wraps around) — actually text crossing u=0..1 wrap IS continuous and seamless! The texture wraps 0→1 (repeat), so text drawn from px -295 to px 705: in canvas coords, pixels -295..0 are clipped. The right part (0..705) drawn; then at u=0..0.065 (px 0..133) the text appears, continuing at... hmm no: if text spans from -295 to 705, the left part (-295..0) is lost (no pixels) — the text just gets clipped on the left side, appearing truncated at seam. Text starts mid-air. With centered text at px=205, and canvas width 2048 — text cut at canvas edge → appears cut at seam. Bad.

Simplest robust: draw text only on the u=0.10 area with max width 2*min(205, 2048-205)=2*205=410px?? That limits text to 410px (2.3m) — small-ish but fine? Real FALCON 9 text is ~5m... 

Alternative clean solution: make body cylinder with thetaStart! CylinderGeometry has thetaStart parameter: thetaStart = -θCam - halfWidth... Better: set thetaStart so that the text seam... hmm the seam is at u=0 regardless.

Cleanest: rotate the body MESH (not the group) about y by angle β so that the text (drawn centered at u=0.5) faces the camera (+x,+z). The body mesh is a child of rocket group; rotate body mesh rotation.y = -φ + π? Let's compute: we want local text-center direction (facing -z since text at u=0.5, θ=π → direction (0,·,-1)) to rotate to face (sin φ, cos φ). rotation about y by β maps local (0,0,-1) to (-sinβ? ) using matrix: x' = x cosβ + z sinβ; z' = -x sinβ + z cosβ. Local (0,0,-1): x' = -sinβ; z' = -cosβ. Want (sin φ, cos φ): sinβ = -sin φ → β = -φ; cosβ = -cos φ → β = π + φ? Both: β = -φ gives cos = cos φ ≠ -cos φ. β = π+φ: sin(π+φ) = -sinφ ✓, cos(π+φ) = -cosφ ✓ → sinβ = -sinφ ✓ → x' = sin φ ✓; z' = -(-cosφ) = cosφ ✓. So rotation.y = π + φ where φ = atan2(0.58, 0.81) ≈ 0.622 rad. So body.rotation.y = π + 0.622 ≈ 3.764. The nose/interstage/nozzles symmetric — no need to rotate them (or rotate everything about y uniformly — but rotating nozzles/engines about y is harmless; rotating nose cone doesn't matter visually). Apply body mesh rotation only; others symmetric ✓. The pitch group rotation.z tilts everything; that's fine (pitch about world-ish z; body text rotates with the group, text facing cam in azimuth... after pitch, text tilts with the rocket — that's correct physics).

But wait — during ascent the rocket moves away in +x; text should face the camera which stays behind the rocket (camera at rocketPos - velDir*55 in x-y... camera has no z motion (rocket z=0, camera z small). Camera azimuth ≈ behind rocket ≈ (0,? ) camera at (rocket.x - sin(p)*d, ..., +? ) hmm chase camera behind along -velocity: velocity dir mostly +y with tilt -sin... velocity direction (sin p, cos p, 0); camera behind: cam = rocket - (sin p, cos p,0)*d → camera at (x - d sin p, y - d cos p, 0)... plus perp offset side. φ changes over time as pitch grows from 0 → 0.5 rad. The text won't face camera exactly but close enough (and we can add a slow rotate: each frame, set body.rotation.y = π + cameraAzimuth? That would spin the rocket about its axis to always face camera — that looks like a yaw stabilization... Real rockets roll slowly! Actually rotating the body texture back and forth would be noticeable as the rocket "yaws" — like real launch photos the side faces the pad cam. Hmm, complex. Skip: keep body.rotation.y fixed at π+0.622 (faces camera during pad phase). During chase, camera settles behind rocket at distance ~40m with slight perp offset; text on rocket side faces pad camera direction — from behind, we'd see the back of the rocket (no text). Meh — real launches: text wraps all around. Real Falcon-9: "FALCON 9" logo on one side + flag on one side, plus NASA marking on other sides. Let's draw TWO text panels: one at u=0.5 (default) rotated via body rotation to face pad camera (u=0.5), AND another at u=0.0(?) near the seam on the other side (facing -x,-z away from pad camera — that's the chase camera side! Since chase camera looks at rocket from behind = from direction -velDir ≈ (-sin p, -cos p) in x-y → camera azimuth in xz: mostly -x tiny z... camera pos ≈ (x - d sin p, y - d cos p, z_perp) — azimuth: atan2(sin p, -perp small) ≈ small z... ugh.

Simplest: draw the branding AROUND the full body — flag on one side, "FALCON 9" on the other side, plus a second flag+"FALCON 9" rotated 180°. Draw text at u=0.1 area AND u=0.6 area (px center 205 & 1268? on 2048 canvas: u*2048 → u=0.1 → 205px; u=0.6 → 1230px). Text width 900px centered at 205: spans -245?? 205-450 <0 ✗. Hmm.

FINAL simple solution: canvas 2048 px, text font small enough: font size 110px, "FALCON 9" 8 chars → ~650px wide with 800px font-weight. Text centered at px 1024 (u=0.5): spans 694..1354 ✓ no seam crossing. Then rotate body mesh by β = π + 0.622 so text faces pad camera ✓. During chase, the camera mostly looks at rocket from behind/below-side, but the chase offset includes perp side ~10m — the rocket's side (with text) becomes partially visible. Also draw a flag on the opposite side (u=0.0/1.0 seam area — near px 0/2048, draw full flag at px 0 with symmetric split? no — draw the flag TWICE: centered at px 1024 and at px 256/1792? messy.

Simplify markings: draw a symmetric "stripe": at u=0.5 region: flag + "FALCON 9"; at u=0.0 (seam): also draw "FALCON 9" small + flag symmetric across the seam by drawing twice (px = 0 means draw flag at both edges: draw at px 0 and px 2048 mirrored...). Actually just draw the SAME branding at u=0.5 AND at u=0.0. For u=0.0, draw it split across both edges: draw flag at px = 60..? Just draw flag at px=1024*0.5? ...

Cleaner: instead of fiddling with canvas, rotate body mesh rotation.y = π + 0.622 (text faces pad cam) and also rotate it to slowly... no.

You know what — just rotate the body mesh EVERY FRAME: bodyMesh.rotation.y = π + atan2(camX - rocketX, camZ - rocketZ)?? The rocket yaws to always face the camera — like an auto-tracking "track" mode. That looks WRONG (opaque rocket spinning as camera moves). Hmm.

Alternative: keep text at u=0.5 always facing -z in mesh local space with NO body rotation. Then, at pad phase, camera looks from (30,2,42) toward rocket — we see the +x+z faces: text faces -z = away ✗.

OK final decision: rotate body mesh by β = (π + 0.622). Draw one branding panel at u=0.5 (px 1024 on 2048 canvas): flag + FALCON 9 + small "CAPE CANAVERAL". Also draw a plain second branding panel at u=0.0 (seam): draw two halves: at left edge px 0..2048: draw flag centered at px = 0 → draws 0..260px (left part clipped) and also draw at px=2048 (right edge): same flag at px 1783..2048. Text at px 2048: centered at px 2048 → 1783..2313 → draws 1783..2048 (right half)... but the left half at px 0..205 is what should appear on the other edge — draw same text centered px 0 → draws 0..205 ✓. So: draw flag+text twice: once centered at px=1024 (u=0.5), once centered at px=0 AND px=2048 (both halves). Combined they tile seamlessly! Because drawing centered at px=0 and px=2048 gives the full panel across the wrap. 

Wait, even easier: draw ONE panel centered at px=0 (i.e., u=0, facing +z, camera-facing side) — with the split-draw trick (draw at px=0 and px=2048). Then NO body rotation needed: text faces +z (u=0 faces +z). Chase camera from behind at azimuth... the rocket z stays 0; chase camera z ≈ perp offset (say +6..10m), azimuth small → camera mostly in -x? no: chase camera behind the rocket → camera x ≈ rocket.x - d*sin(p), z ≈ perp (0.1*d). Direction from rocket to camera ≈ (-sin p, -cos p, 0)·d + perp — mostly "behind the rocket's back" which is direction -(sin p, cos p, 0) = (-0.48, -0.88) — mostly -y (below)!? No wait: velocity dir (sin p, cos p) points up-ish (cos p ~0.88 at p=0.5). Camera behind along -velocity → camera below-ish toward the pad (direction (−sin p, −cos p)) → camera is BELOW the rocket, looking up at it — that's "chase view" looking up at the rocket with Earth below. Hmm, that's looking at the rocket's backside-bottom. The text on the side facing camera — camera direction from rocket is (-sin p, -cos p, ~0): in xz-plane that's ≈ 0-ish (x varies with p). Text at +z would be seen obliquely.

Hmm, actually maybe a better chase: camera to the SIDE of the rocket (like a side-by-side videographer), looking at the rocket's side with text and the coast below. "like a chase plane" — typically behind. But for visuals, a slightly side-behind camera with the text side visible is lovely. Let's do: camera offset = -velDir*38 + sideDir*14 (sideDir = perpendicular horizontal: (cos? ) for velocity in x-y plane, horizontal side = z-axis: side = (0,0,1)). So camera at rocketPos + (-sin p*38, -cos p*38 + 6, +14) → mostly below-behind with 14m side offset → text side (+z) partially visible ✓. Look target = rocket pos. Good.

Also "close to the rocket (within about 100 m)" ✓ ~40m.

For the pad phase: pad cam at (26, 2.4, 40)? direction from rocket to cam: (26,2,40) → azimuth atan2(26,40)≈33° → text at +z (u=0) faces camera at azimuth 0 — camera azimuth 33° — text at u = 33/360 = 0.092 — near u=0 ✓ mostly facing camera ✓. 

Now the white plume core sprite at nozzle + Mach diamonds via shader ✓.

Point light: attach to rocket group at (0, -3, 0): color 0xff9950, distance 300, decay 2, intensity flicker 6000-14000 * clamp(throttle).

Also a secondary light for the pad (spreading light onto pad even when rocket high? no—pad far). Keep light attached to rocket's engine.

Ground shadow: directional light shadow camera fixed covering pad ±140m — fine.

Let's also add subtle "smoke plume vertical" — a big soft sprite column rising from trench during burn? The cloud particles handle that (rise). Add 2-3 large slow puffs near tower too? Fine with pool.

Rocket position during rest: y = padTop + alt.

Also the rocket mesh's parent group (rocketGroup) — add body, nose, interstage, engine bay, nozzles, plume mesh, core sprite, engine light.

Plume update per frame:
```
const airFactor = clamp(1 - alt/120000? ... ) 
length = 26 + alt*0.0009 → at 100m? At 30km: 26+27=53m; at 100km: 26+90=116m. Let's: length = 26 + Math.min(alt, 100000)*0.0011 → max 136m.
width scale = 1 + alt*0.0008 → at 100km → 1.8.
opacity: if burn active: alpha = clamp(0.9 - alt/160000, 0.25, 0.95)
else (after burn): plume hidden (scale 0.001 / visible=false)
```
Flame visible only during burn: visible = sim.t < burnTime. Also flicker intensity.

Core sprite: visible during burn; scale flicker 5..7m; opacity 0.95.

Descent to space: plume grows with altitude ✓ ("plume grows longer and wider as the air thins").

Stars opacity: from alt: smoothstep(70000, 90000, alt)*0.9 → clearly visible above 100km: opacity 0.95 at 100km+. Also size slight.

Contrail puff spawner: per frame (real-time): if rocket alt < 110km and throttle active OR alt grows: spawn every 0.09s (real-time) one puff at rocketPos, scale 3..6 growing to 20, opacity 0.28→0, life 6s. Pool 80, reuse oldest.

Trail line opacity: fade after 120km? keep constant 0.5.

HUD update per frame: T+ time (mm:ss.d?), alt km (1 decimal), velocity m/s (as km/s 2 decimals), speed factor x. Buttons active state.

Buttons: three buttons x1 x10 x30 in HUD; click → set viewerSpeed (1/10/30), mark active; clicking a button also... maybe also 'R' to reset button? add small "Reset" button too (user didn't ask but helpful). And Pause/Resume button? Add pause toggle button for usability. Keys: 1,2,3 set speeds; Space toggles pause; R reset. Buttons: [x1] [x10] [x30] [Reset] [Pause/Resume].

HUD minimal styling.

Reset camera: on reset(): set mode pad; set camera position immediately to pad cam; set lookTarget to rocket.

Clouds reset: hide all particles. Plume visibility will follow sim.

Now the ocean plane: z from -1400 (coast) to -14000? But plane radius 12km land... ocean width: x from -12000..12000 (24km). Position: PlaneGeometry(24000, 11000), rotation.x=-π/2, position (0, -0.25, -6950). Camera far: ocean edge at 12km — beyond fog at low alt ✓.

Sand strip: PlaneGeometry(24000, 500) at (0, 0.02, -1175)?? Land plane ends at z=-? Wait land plane: 24000 x 24000 centered origin → z from -12000..+12000 ✓ ocean plane covers z -1400..-12000 at y=-0.25 → sea level 0.25 below land ✓. The coast at z=-1400: land extends to -12000 covering ocean area?? The land plane covers everything → ocean plane under land → hidden ✗! Fix: land plane geometry should cover z from -1400 to +12000: PlaneGeometry(24000, 13400) positioned center z = (12000 + -1400)/2 = 5300 → covers z -1400..12000 ✓. Ocean plane: z from -14000..-1400: width 12600: center z = -7700. Covers to -14000 ✓.

Land texture canvas maps 24000 x 13400 → canvas 2048 x 1140? Make canvas 2048x2048 and just let texture stretch along z — roads drawn accordingly. Land plane UV: default plane 0..1 → canvas maps: x → [-12000,12000], y (v) → z? After rotation.x=-π/2: plane's v=1 edge maps to +z? PlaneGeometry lies in XY facing +z; rotation.x=-90° maps +y_local to +? Let me avoid UV confusion: draw the land texture via a shader? Simpler: draw the canvas assuming plane's local (u→x_world, v→z_world with v=1 at far +z?) — I can compute by rendering... risk. Alternative: draw land canvas with known orientation by testing UV: MeshStandardMaterial with map on PlaneGeometry(24000,13400), rotation.x=-π/2. After rotation: local +x → world +x ✓. local +y → world ... rotation about x by -90°: (x,y,z)→(x, y cos(-90) - z sin(-90), y sin(-90) + z cos(-90)) = (x, z? ) Let's compute: for point (0,1,0) (local +y): y' = cos(-90°)*1 - sin(-90°)*0 = 0; z' = sin(-90°)*1 = -1 → local +y → world -z. v increases along local +y (v=0 at bottom y=-h/2, v=1 at top y=+h/2) → world: v=1 at z = -h/2 (far negative z) → v increases toward -z. Canvas: v=1 at top of canvas?? Canvas y: v=1 (top of texture = canvas y=0) maps to... CanvasTexture: v=0 at canvas bottom (y=H), v=1 at canvas top (y=0)?? Canvas texture: UV v=0 corresponds to the bottom row of the canvas image (canvas pixel row H-1) — yes, standard: flipY=true default; UV (0,0) = bottom-left of canvas. So with plane rotated: v=1 at world z=-h/2 (coast/ocean side). Canvas y=0 (top) ↔ v=1 ↔ far negative z (ocean side). Canvas y=H (bottom) ↔ v=0 ↔ world z=+h/2 (far positive z).

So: coast at world z=-1400 (land's far edge): v = ? Land plane local center z=5300, local z range: -13400/2..+13400/2 → local z -6700..6700 → world z = 5300 + local z. Coast world z=-1400 → local z = -6700 → v... local z maps to local y: world_z = 5300 + (local_y?) we said local +y → world -z. world_z = 5300 - local_y. local_y range -6700..6700. Coast world -1400 → local_y = 5300+1400 = 6700? No: world_z = 5300 - local_y with local_y=+6700 → world_z = -1400 ✓ (v=1, canvas top y=0). 

Simpler: just draw the land texture and don't worry about road alignment being exact — roads painted along canvas x (horizontal in canvas = along world x ✓ since u maps to world x linearly regardless of v). Roads along x: fine (drawn as horizontal bands at some v). I'll compute canvas y for road at world z: v = ? world z → local_y = 5300 - world_z; v = (local_y + 6700)/13400; canvas y = (1 - v) * H. At world z=+180 (road in front of pad, near camera): local_y = 5300-180 = 5120; v = (5120+6700)/13400 = 0.8918; y = (1-0.8918)*H = 0.108*H. OK — I'll just compute road canvas positions in code with this formula, or simpler: draw roads AFTER choosing: road1 at world z = +210 (in front), road2 horizontal at world z = +900? Let's keep: Road along x at world z = 250. Canvas y computed in code — fine, hardcode the formula.

Also want the pad area (world origin, center canvas) — pad covered by 3D mesh; draw nothing at center.

Also draw small pale "apron" rectangle around pad (~180m, asphalt gray) — at v=0.5, y=H*0.5? center world z=5300?? No! Canvas center = world z = 5300 (plane center) — but pad at world z=0! The land plane center at (0, 0, 5300) — world z=0 is below canvas center. Roads etc. computed per formula ✓. Pad world z=0 → local_y = 5300 → v=(5300+6700)/13400=0.906; canvas y = 0.094*H. Ugh, fiddly — set land plane center z=0 and instead give land geometry only the positive-z extent by using PlaneGeometry(24000, 13400) with center at z = 5300 (as said) — that's the same thing.

Alternative: use a ShaderMaterial for the land with procedural noise! A canvas is fine but this v/y mapping is error-prone. Use onBeforeCompile? Overkill. Let me just carefully compute in code with a helper `landV(zWorld)`. OK.

Actually simpler alternative: make the land plane geometry BufferGeometry with custom UVs directly? Whatever — compute via helper.

Road along x at world z = 260 (in front of pad toward camera, camera at z=42) hmm 260m ahead — visible ✓. Road along z (north-south) at world x = +300 (right side). Paint: asphalt #43464b, edges #5a5d63, center dashes #c9c9c9 dashed. Also dirt path from pad apron to x road. And grass texture: fill base #54683a; speckle with multiple green/olive tones; add 30-40 random darker clusters (scrub patches); 8-10 tan dry patches. Noise speckle ~6000 tiny dots 2x2px.

Buildings positions z: in FRONT (z>0, camera side) and right side. Let's scatter at |x|<2000, z ∈ [450, 3500] region with z>350 (avoid pad), x in [-1500, 1500], plus a few on the far side z ∈ [-1100, -600]? Ocean is beyond z=-1400; land strip between -1400 and -600 (800m) — a couple of buildings there (near coast) ✓. 16 buildings. Height 6-24m.

Buildings shadow: castShadow ✓ (sun high). 16 boxes ✓.

Also a couple of hangar structures near pad? One long hangar 80x40x18 at (-600, 0, 300)? Add 2 hangars.

Pad surroundings: small gravel apron: draw pale gray rectangle around center: 220m x 220m at canvas y≈0.094H... plus a 3D apron box: box(220, 0.15, 220) center (0, 0.08, 0) gray #8d8a82 → gives a "parking lot" apron ✓ cheap.

Water reflection? skip.

Vegetation: scatter low scrub tufts: use small cones/planes? 300 small crossed-plane clumps of dark green ~3-4m wide at random positions (radius 200-6000, z>-1200) — draw with canvas texture sprite? Cheap way: instanced mesh of small squashed spheres (geometry sphere r=1 scaled (2.2, 1.1, 2.2)) with dark green color — 300 instances = 1 draw call via InstancedMesh ✓. Positions: rejection-sample: |x|<5500, z in [-1300, 5500], skip radius<150 from pad & road corridors. Nice.

Rocks: skip.

Trees? Florida scrub — clumps ok.

Now clouds: create canvas texture (radial gradient, soft): 128px; gradient stops: 0: rgba(255,255,255,0.9), 0.35: rgba(255,255,255,0.55), 0.7: rgba(255,255,255,0.15), 1: rgba(255,255,255,0). Use for clouds and puffs (share texture, different materials).

Cloud particle pool (300): each = THREE.Sprite with own SpriteMaterial (shared texture). Pool fields: {sprite, life, maxLife, vx, vy, vz, grow, active, opacity0}. spawn(pos, minScale, maxScale, life, opacity0, v...) — on update: life += dt; pos += v*dt; scale += grow*dt; opacity = opacity0 * fadeInOut(life/maxLife); vy += riseAccel*dt (rise). Deactivate → sprite.visible=false.

Spawn rate: if sim.t < burnTime && sim.y < 60: rate = 110 * (1 - sim.y/70) per sec; spawn accumulator. Spawn position: trench ends: z = ±(14..22), x = ±4, y = 2.4, zVel ±(8..18) m/s, vx random ±3, vy = 1.5..3. scale start 6-14, grow to 70 over life 14s, opacity0 0.5.

Also some steam puffs rising along pad sides at low altitude... The vent sideways + rise captures requirement ✓. Also spawn ~20 initial puffs at reset? Maybe spawn a small initial puff at launch start.

Cloud physics real-time: dt real. wind: vx+=0.6*dt? wind constant (2.2, 0.4?, 1.1) with slight per-particle variance. Actually let vy increase slowly: vy += 0.55*dt up to 7 m/s. scale grow 4..6 m/s. Fade: opacity = opacity0 * sin? Use: a = smoothstep(0, 0.15, t01) * (1 - smoothstep(0.55, 1.0, t01)).

Contrail puffs (80): similar pool; spawn at rocket world pos; scale from 2.5→14, life 6s, opacity 0.32→0, no motion except wind.

Cloud render: sprite size-attenuated ✓ default.

The rocket trail line — also render in space? fine.

Now post-processing: composer with bloom. Performance: bloom on 2M pixels OK.

Renderer sizes on resize: camera.aspect, renderer.setSize, composer.setSize, bloomPass.setSize? composer.setSize handles.

RAF loop via renderer.setAnimationLoop.

Engine light flicker: intensity = active ? 9000 * (0.72 + 0.28*Math.sin(t*87)*Math.sin(t*61+1.7) + rand*0.2) : 0 — combine: base*(0.8+0.35*Math.sin(t*65)+0.15*Math.sin(t*134+2.0)) + random jitter each frame: base*(0.85 + Math.random()*0.3) — random flicker is fine. Plus light.position at rocket nozzle world pos.

Also plume opacity flicker: uFlicker uniform = 0.8+0.2*sin(...).

Now, window.__rocket structure:

```js
const rocketObj = {
  reset(){...}, step(dt){...}, state(){...}, trail, paused: false
};
(window as any).__rocket = rocketObj;
```

state() returns object each call (fresh object) with { t, alt, vel, acc, pitch, speed }.

Also handle resize, prevent pager issues.

Key handling: window.addEventListener('keydown', e => { if(e.key==='1') setSpeed(1); ... ' ' → paused toggle; 'r' → reset(); ' ' preventDefault }).

Pause behavior: when paused, render loop still renders (scene visible) but doesn't call step() → rocket frozen, clouds keep animating? Clouds update with real dt → clouds keep drifting while paused — that's odd. Freeze clouds too: if paused, skip cloud updates & camera lerp? Camera can still update toward rocket... Keep: when paused, skip step & cloud updates; still render & update sky? Sky uses rocket altitude — frozen ✓ fine. Stars ok. HUD shows paused.

Now, the state().vel: total speed = Math.hypot(vx,vy,vz)? vy from physics = total vertical. Speed = total. ✓ Display velocity in km/s.

Also mission data "T+" time display: mm:ss.s.

Trail line: also extend trail from pad? Trail should show the actual path from liftoff ✓.

Edge case: trail array same object — reset: trail.length=0 (keeps object) ✓.

Fixed substep: ≤0.02s — dt at x30 per frame = 1/30*30 = 1.0s → 50 substeps ✓.

Physics stability at t=0: T = 7.03e6; ay = T cos(0)/m - g = 1.3*9.81 - 9.81 = 2.94 m/s²; y grows; fine.

Ground clamp: y < 0 → y=0, vy=max(0). At t=0, y=0, vy=0 grows — fine.

Also should the rocket be allowed to rotate... no.

Pitch initial: 0 until t=10 ✓ (liftoff phase at x1, t<10).

Now camera in chase mode — "rocket travels with it": after 130m alt, switch mode. At high alt (say 200km?) the camera keeps 40m distance — Earth far below ✓ looks like space. Camera far plane 2e7; rocket geometry ~70m: near 0.5 at 40m — depth precision fine.

Sky sphere: radius 8e6 — camera at 100km → camera inside ✓.

Star points at 7.5e6 — camera inside ✓.

Moon? Not needed.

Sun disc in sky shader: sun direction fixed (0.55, 0.72, 0.42). During ascent camera looks at rocket; horizon... sun may be visible in frame — good.

Lighting the rocket from sun: DirectionalLight at (sunDir * 1500), target origin. As rocket ascends, the light target stays at origin — rocket at 100km would be lit by a light positioned at 1500m from origin... direction from light to rocket: light at (825, 1080, 630), rocket at (x~50km?..) — direction inconsistent! DirectionalLight ignores position for shading (only direction), but shadow mapping uses position/orientation. For shadow: rocket's shadow only matters near pad — fine. For lighting direction, DirectionalLight's direction = position→target (fixed) ✓ — uniform direction regardless of rocket position ✓ good.

But wait: DirectionalLight shadow camera at light position looking at target — shadow camera covers ±140m ✓ pad. Rocket at liftoff near pad ✓ shadows work.

Hemisphere light + ambient for base fill.

Engine light: physical point light; attach to rocket group (position local (0, -2, 0)); distance 400; decay 2; intensity flicker ~ up to 15000. With tone mapping this should look nice on pad (distance ~5m → intensity/d² = 15000/25 = 600 — bright ✓).

Now the plume shader: let me write it concretely:

```glsl
// vertex
varying vec2 vUv; // (x around, y along)
varying vec3 vPos;
void main(){
  vUv = uv;
  vPos = position;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}
// fragment
uniform float uTime; uniform float uFlicker; uniform float uAlpha; uniform float uLen;
varying vec2 vUv; varying vec3 vPos;
void main(){
  // v along height: cylinder uv.y: 1 at top? CylinderGeometry uv.y = 1 - v where v... earlier: uv.y = 1 at top (v=0 → y=+half). So uv.y=1 top, 0 bottom.
  float t = vUv.y; // 1 top (nozzle), 0 bottom
  float core = pow(t, 1.6);
  // mach diamonds: bright bands traveling from nozzle outward
  float band = 0.5 + 0.5 * sin((1.0 - t) * 46.0 - uTime * 28.0);
  band *= smoothstep(0.55, 0.9, t); // strongest near nozzle? Actually diamonds spread from nozzle: strongest at top? fine
  float flick = 0.85 + uFlicker * 0.3;
  vec3 hot = vec3(1.0, 0.95, 0.82);
  vec3 mid = vec3(1.0, 0.55, 0.12);
  vec3 cold = vec3(0.75, 0.25, 0.05);
  vec3 col = mix(cold, mid, smoothstep(0.0, 0.65, t));
  col = mix(col, hot, smoothstep(0.45, 0.95, t));
  col *= (2.2 * flick);
  col += hot * band * 1.8 * smoothstep(0.3, 0.85, t);
  float alpha = uAlpha * (0.35 + 0.65 * t) * (0.85 + 0.3 * band) * flick;
  gl_FragColor = vec4(col * 2.4, alpha);
}
```
Blending: AdditiveBlending, transparent true, side DoubleSide, depthWrite false.

Plume mesh: CylinderGeometry(1.0, 2.5, 1, 20, 14, true) with origin centered; geometry.translate(0, -0.5, 0) → top at y=0, extends -y. Scale: x/z = widthScale, y = plumeLen. Material visible during burn.

Note: Additive blending with tone mapping: values >1 get bloomed ✓.

Core sprite: additive white-yellow radial gradient (reuse soft texture with more opacity), scale ~7m, opacity 0.9, flicker.

Smoke particles: use soft texture with white color tint? SpriteMaterial color 0xf5f7f8 (white-ish gray). During early liftoff, plume-adjacent steam slightly yellow-gray tint — fine white.

Now, bloom pass threshold: with ACES and OutputPass, bloom reads the linear HDR render (RenderPass renders to composer's render target with lights). Bright plume (col*2.4 → values 2-6) exceeds threshold 1.0 → glow ✓. Sun disc: pow(s,1800)*8 → very bright → bloom ✓ good.

Points stars: small additive, brightness 0.9 → below threshold, no bloom ✓ (fine, or slightly bloomy with size 2 — set star brightness 0.8).

Let me now also think about the "trail emptying" & line geometry updates each frame: trail count = trail.length; setDrawRange(0, count); position attribute needsUpdate. Allocate max 16384 * 3.

But pushing a trail point per step() call — at x1 liftoff, step called every frame (60/s) → fine.

After reset, trail cleared ✓ line redrawn.

Also main loop:
```js
const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  const delta = Math.min(clock.getDelta(), 0.05);
  if(!paused){
    rocketObj.step(delta * currentSpeed());
  }
  const st = rocketObj.state();
  updateVisuals(delta, st);
  composer.render();
});
```
Note: engine light, plume visibility: throttle = sim.t < burnTime && sim.y... plume active = sim.t < burnTime (even at rest at t=0? Thrust active at t=0 (thrusting prematurely) — real Falcon: engine ignition before liftoff; plume active from t=0 ✓ plume visible at rest on pad — good ("liftoff: blinding white-yellow core").

Clouds spawn while t<50 && y<80? Actually clouds spawn until burnout — but real Falcon clouds appear during first seconds of liftoff and settle. Let's spawn while t < 60s (alt maybe >300m by then? at x1... at 60s alt might be ~2000m? Let's estimate: 10s: h≈0.3g*0.5*100=147m? wait accel 2.94 m/s² → h = 0.5*2.94*100 ≈ 147m at t=10 (from rest). Then pitch grows; vertical accel grows. 60s: maybe ~1500-2500m. Clouds spawning at rocket altitude high above pad would spawn at pad?? No — spawn at trench/pad area regardless of rocket altitude: trench clouds only make sense for initial seconds. Spawn while alt < 150m. At t~35-40s, alt ~ 600m? Hmm: with pitch starting at 10s, vertical accel rises; at 25s: h = 147 + ... rough integral ~ 400-800m (say). Cloud spawn window alt<150m covers maybe 20s of sim = 20s real (x1) — good duration. Rate scaled by (1 - alt/150).

Clouds also during chase mode — fine, they're at the pad, camera moving away — visible briefly. OK.

Also, "large billowing white steam and smoke clouds that roll sideways out of the flame trench along the ground and then rise" — vy accel 0.8/s capped ~7 → they rise over ~10s. ✓

Trail: the line renders from pad up ✓.

Now the HUD:
```html
<div id="hud">
  <div>T+ <span id="t">00:00.0</span></div>
  <div>ALT <span id="alt">0</span> km</div>
  <div>VEL <span id="vel">0</span> m/s</div>
  <div>PITCH <span id="pitch">0.0°</span></div>
  <div>SPEED <span id="spd">x1</span></div>
  <div class="buttons"><button data-s="1">×1</button>...</div>
  <div class="hint">1/2/3 speed · Space pause · R reset</div>
</div>
```
Styling: fixed top-left, monospace, translucent dark, rounded corners, small.

Add a legend/title? Maybe small "FALCON 9 — CAPE CANAVERAL" title at top-right. Nice.

Rocket reset also resets camera & sets mode pad. Also maybe resets minimap? none.

One more consideration: shadow acne with 2048 map over 280m ortho — 2048/280m ≈ 7px/m — okay with bias.

Sun shadow settings: shadow.camera.near=1, far=4000, left/right/top/bottom=±150, position sunDir*1200, target (0,0,0). shadow.normalBias = 0.5, bias = -0.0002. mapSize 2048.

Now sky shader with sun disc: also add subtle color banding to atmosphere? Fine.

Star texture: circular soft dot (canvas 32px) for points: 
```js
const starGeo = new THREE.BufferGeometry(); positions random on sphere radius 7.5e6; 
const starMat = new THREE.PointsMaterial({ size: 2.2, map: starSpriteTex, transparent: true, opacity: 0, depthWrite: false, blending: AdditiveBlending, sizeAttenuation: false, color: 0xffffff });
```
Points size in px with sizeAttenuation false ✓.

Star directions: sample y in [-0.05, 1] (mostly above horizon), weight uniform on sphere: θ uniform, sin/cos... Generate: pick random unit vector, keep if y > -0.08, else re-sample. 5000.

Also stars should be fog-exempt (PointsMaterial fog=false default ✓).

Earth sphere: MeshStandardMaterial({ color: 0x2e5b78? , map: canvasTexture with green/blue noise, roughness: 1 }); texture: 512x256: fill ocean blue #22506b with random green patches #3a5b35? Actually from 100km the ground detail is tiny; uniform dark blue-green #2a5068 fine, with slight noise via canvas. Let's do small canvas 256x128 with patches (green #3d6038, tan, blue #2a5068) — gives nice Earth-looking disk. Emissive slight? Keep lit by sun (standard material lit by directional light from direction sunDir*1200 pointing to origin — sphere center (0,-R,0) far from light's target; DirectionalLight uniform ✓).

Earth sphere material fog: should be affected? At 100km distance, fog exp2 density ~3e-6 → negligible ✓. At low alt, sphere is 6.4e6 away — with fog density 1.6e-4 → fully fog colored → matches horizon ✓ good.

Land plane fog: at distance 4km density 1.6e-4: (1.6e-4*4000)=0.64 → factor 1-exp(-0.41)=0.34 — nice haze on far side ✓.

Ocean plane fog same ✓.

Cloud sprites fog: SpriteMaterial has fog: true by default ✓.

Trail line fog: line material fog — default true? LineBasicMaterial fog: true ✓.

Sky sphere: ShaderMaterial ignores fog ✓ (no fog uniforms).

Now, the engine light + bloom: light affects materials via standard pipeline ✓.

One more: "Mach diamonds are welcome" — shader bands ✓.

"the rocket cannot go below the pad" — clamp ✓. 

Let me also consider physics z: keep z=0 (no lateral thrust). Actually pitch could also add lateral roll... keep x-y plane.

Camera pad position: (30, 2.6, 44)? Pad top 2.5, camera on ground 2.6 — slightly below pad top edge (2.5)... at 2.6 you'd see pad top fine. Let's use y=2.2. distance to rocket ~ √(30²+44²) = 53m. Good "low camera near pad".

Camera shake: magnitude = throttle? base ~0.9m at liftoff (rumble) decaying with altitude: shake = (1 - clamp(alt/220,0,1)) * (0.55 + 0.45*sin(t*47)*...)*0.6. In pad mode only? Shake mostly visible at pad ✓. Chase mode: shake small (0.35) while near pad, fade by 600m.

Look target: pad mode: rocket world pos + (0, 26, 0). chase: rocket world pos + velDir*12 (ahead). Also smooth look target via lerp.

Camera orientation: lookAt with up (0,1,0). Rocket pitched up to 0.5 rad — camera looking up — fine.

Camera transitions: implement mode variable; each frame compute desired pos/look; lerp with k=1-exp(-delta*2.6) (pos) & k=2.2 (look). On reset: snap.

Snap camera when mode changes from pad to chase: to avoid weird swoop during transition, lerp handles it — smooth transition over ~1s ✓ "Smooth camera motion" ✓.

Engine: also add "swirl nozzle" glow sprite at nozzle below rocket? The core sprite at (0,-1.5,0) in rocket group ✓.

Pad light flicker: light attached in rocket group at (0,-4,0) — when rocket lifted, light moves up; pad darkens — realistic ✓.

Trail start: also mark the trail from the pad ✓.

Now write physics state storing lastAcc:
```js
let lastAcc = 0;
// in substep: lastAcc = ay (net vertical accel = thrust cos/m + gravity_y)
```
Note: net vertical acceleration = T cos p / m + g_y (negative). Report that ✓.

state(): { t: sim.t, alt: sim.y, vel: Math.hypot(sim.vx, sim.vy), acc: lastAcc, pitch: pitchAt(sim.t), speed: currentSpeed() }.

Sim z always 0.

Engine thrust throttle for flicker: active = t < burnTime. Also when t===0, rocket on pad (y=0) — plume active ✓ but hold-downs... fine.

Now HUD: update every frame: spans textContent.

Also show "PAUSED" badge when paused.

Edge: When paused, still update HUD once (or every frame—cheap).

Let's also ensure reset doesn't leave paused... "reset() clears the viewer's choice" — leaves paused alone. Hmm — if user paused and hits R, rocket resets and stays paused — acceptable.

Cloud reset: for each particle: active=false, sprite.visible=false; also puffs reset.

Contrail reset: line geometry drawRange 0; also positions all zeros.

Let me also add window.__ready = true after first frame rendered.

Buttons styling + active state toggling.

Code the sky fragment carefully. Also add subtle ground-haze glow near horizon when high: skip.

One more consideration — "aerial perspective (distant things paler and bluer)": fog handles ✓. Maybe also tint uniforms? fog color pale blue-ish ✓.

Bloom strength 0.55 threshold 0.9 radius 0.55.

Composer + OutputPass import paths:
```js
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
```

Check UnrealBloomPass signature: new UnrealBloomPass(resolution, strength, radius, threshold) ✓.

Now let me carefully write all the geometry and materials. Also remember texture colorSpace for canvas textures used as color maps: tex.colorSpace = THREE.SRGBColorSpace.

Body texture: 2048x2048 canvas, white body with subtle panel seams, branding drawn at px center 1024 (u=0.5)... wait I determined text centered at u=0.5 facing -z, and then rotate body mesh by (π+φ) where φ=atan2(camX, camZ)... let me re-derive: want text face direction (facing camera) — text drawn at u=0.5 → face dir (0,·,-1) locally (θ=π). Camera azimuth φ = atan2(camX, camZ) (using x/z). Want face dir = (sin φ, cos φ). body.rotation.y = β with β = ? Local face dir (0,·,-1) under rotation about y by β: (x' = z*sinβ? ) — rotation about Y: x' = x cosβ + z sinβ; z' = -x sinβ + z cosβ. For (0,·,-1): x' = -sinβ; z' = -cosβ. Want (sin φ, cos φ): sinβ = -sinφ; cosβ = -cosφ → β = π + φ ✓ (sin(π+φ) = -sinφ ✓). φ = atan2(26, 42) = atan2(30?, use camera (26, 2.2, 42)): φ = atan2(26, 42) = 0.553 rad. β = π + 0.553 = 3.694 rad.

But during chase, camera moves to (rocket.x - d*sin p, ..., z_perp) — azimuth φ' = atan2(d sin p - ..., ~z_perp)... The text will mostly track the pad-phase direction — fine, slight yaw lag expected.

Hmm — but actually with text at u=0.5 (px center 1024), the flag at px 1024, text width ~ 900px centered at 1024 → px 574..1474 ✓ no wrap issues ✓ (canvas 2048 wide, both edges free). Also add second panel at u=0.0? Draw flag at left edge (px 0) split trick: draw flag at px 0 with clip... I'll just also draw the same panel centered at px 0 and px 2048 to get a 2nd side (facing +z... wait u=0 faces +z — camera-facing side! After rotation β, that side faces where? (0,·,1) rotated by β: x' = sinβ = sin(π+φ) = -sinφ; z' = cosβ = -cosφ → faces (-sinφ, -cosφ) = away ✗. Hmm wait — rotation.y = β maps local→world; body mesh child of rocket group which itself has rotation.z = -pitch (pitch rotation) — order: group applies rotation.z; mesh applies rotation.y — final orientation = group.rot ∘ mesh.rot. Rotation.z by -p then? group.rotation.z = -p; mesh.rotation.y = β. World orientation of mesh = R_z(-p) * R_y(β) applied to local. Face dir local (0,0,1) (u=0): R_y(β): (sinβ, 0, cosβ) → then R_z(-p): rotate about z: x'' = x' cos(-p) - y' sin(-p); y'' = x' sin(-p) + y' cos(-p); = (sinβ cos p, sinβ sin p, cosβ)... For small p, face dir ≈ (sinβ, sinβ*p?, cosβ). sinβ = sin(π+φ) = -sinφ ≈ -0.52; cosβ = -cosφ ≈ -0.85. So mesh local u=0 faces mostly (-x,-z) — away from pad camera ✓ (text u=0.5: (0,0,-1): R_y(β) → (-sinβ, 0, -cosβ) = (sinφ, 0, cosφ) ≈ (0.52,0,0.85) ✓ faces pad camera ✓). 

So after rotation: text (u=0.5) faces pad camera ✓, and u=0 faces away (chase camera side: camera behind/at side +z... hmm chase camera z = +14 perpendicular, camera mostly at (rocket.x - 38 sin p, y - 38 cos p + 6, 14). Direction from rocket to camera ≈ (-38 sin p, -38 cos p+6, 14) — in xz: (-38 sin p, 14) → azimuth atan2(-38 sin p, 14). At p=0.3: atan2(-11.2, 14) ≈ -38.6°?? wait atan2(x=-11.2, z=14) → -0.67 rad. Text side (after full rotation R_z(-p)·R_y(β)): face dir ≈ (sinφ... hmm this is getting complicated; text may or may not be visible in chase view — whatever, the rocket will still look good: white body with bands. Also draw another small panel at u=0.0 (opposite from text) with "FALCON 9" small — the visible side in chase view (which faces -x+z... let's compute more carefully later; honestly fine).

Simplify further: draw the branding on BOTH sides (u=0.5 main, u=0.0 secondary via split draw) — most directions have some markings ✓.

Canvas for body (2048 x 1024? height matters little; use 2048 x 2048): Let me define layout in fractions of canvas (u in [0,1] = circumf, v in [0,1] = height, v=1 top):
- white base with subtle vertical seam lines every 1/12 (alpha 0.10) and horizontal lines every 1/12 (alpha 0.07).
- bottom band at v<0.02 black.
- branding panel centered u=0.5 (px 1024): flag at v 0.72..0.80 (canvas y = (1-v)*2048: v=0.72 → y=0.28*2048=573; v=0.80 → y=0.20*2048=410): draw flag 1.6m tall? Let me compute scale: body height 50m → 2048px/50m = 41px/m. Flag: 2.4m wide → 98px; 1.5m tall → 62px. Hmm small. Flag 3m x 2m: 123 x 82 px. OK draw flag (x from 1024-62 to 1024+62, y from 430 to 512). Text "FALCON 9" below flag, font ~130px bold, centered px 1024, y ≈ 700. "CAPE CANAVERAL" font 46px y ≈ 830. Letters: 130px ≈ 3.2m tall — real FALCON 9 letters ~2.5-3m ✓.
- Secondary panel at u=0.0: flag + "FALCON 9" smaller (font 96px), drawn centered px=0 → draw at px=2048 as well (both edges) for seamless wrap.

Text direction: horizontal (readable when ascending, viewed from pad looking up at steep angle — hmm, steep angle + horizontal text = hard to read at liftoff. Falcon-9 actually has text running vertically (top-to-bottom). Real Falcon 9: "FALCON 9" vertically along the side + NASA flag below... Let me rotate the text 90°: reading bottom-to-top. With text rotated, it's visible when looking up ✓. Do: translate(1024, 800) rotate(-90°) → text runs vertically with letters' baseline... after rotate(-π/2), canvas x-axis points toward -y (up). fillText at (0,0) with align center → text extends along -y... it reads bottom→top when: baseline vertical... Let me just do: ctx.translate(1024, 1500); ctx.rotate(-Math.PI/2); fillText('FALCON 9', 0, 0) — after rotate(-90°), the text direction: text drawn along the rotated x-axis: original x-axis now points up (0,-1)→ but canvas y down... rotation by -90°: point (x,y) → (x cos(-90) - y sin(-90), x sin(-90) + y cos(-90)) = (y, -x). So text drawn along +x (original) maps to -y (up in canvas). FillText at (0,0) with align center → text from -w/2 to +w/2 along rotated x → maps to +w/2...(0,0)→0, +w/2 x → (0, -w/2) up. Text reads upward bottom-to-top ✓ and letters rotated 90° CCW. Flag: draw at (px 1024, canvas y 300) upright? Flag typically also rotated (aligned). Draw flag rotated with text: place flag above text top... let me keep flag upright (drawn centered at (1024, 330)) and text rotated below it starting at (1024, 700)... The visual will be: white body with flag + vertical navy text — Falcon-ish ✓.

Canvas px scale: text font 150px bold ≈ 3.7m tall, text width (length of "FALCON 9") ~ 9 chars × 90px ≈ 810px ≈ 20m long — length 810px spans v from 0.35..0.75 (of 2048) — nice 20m text along 50m body ✓.

Also add small "USA" text? skip. Add chevrons? skip.

Flag: 4-color simple: 7 stripes + blue canton w/ stars: draw 124x86: stripes 7: each 12px tall alternating red/white; canton 0.42*124 x 0.55*86 with 3 rows of star dots.

Let me also add slight glare stripe: subtle white gradient vertical highlight on body (alpha 0.1) — skip, standard material gives specular.

Now plume alpha during high alt: keep alpha moderate. Mach diamonds maybe fade with altitude (diamonds only meaningful in dense air): bands opacity *= clamp(1 - alt/20000, 0, 1). ✓

Also add "aerodynamic glow" on rocket top? skip.

Now let me write everything. Also careful about unused variables & strict TS. Let me write the full file.

Also trail update: after step, also spawn... no, trail logic in step().

Cloud spawn accumulation uses dt real time.

Component order in rocket group: bodyMesh (rotation.y = β), nose, interstage, engine bay, nozzles, plume, core sprite, engine light. Shadow: body/nose/interstage cast/receive? receiveShadow on pad/ground ✓ rockets receiveShadow ✓ (self-shadow nose onto body).

Materials for rocket: MeshPhysicalMaterial({ map: bodyTex, roughness: 0.38, metalness: 0.25, clearcoat? }) — MeshStandardMaterial fine. Actually "physically based materials" — MeshStandardMaterial/Physical ✓. Use MeshPhysicalMaterial with clearcoat 0.5 for nose? Sure for nose.

Plume: I'll attach plume to rocket group. Plume geometry: CylinderGeometry(1.0, 2.6, 1, 24, 12, true), translate(0,-0.5,0) → occupies y in [-1,0]. Scale: x=z=widthScale, y=plumeLen. Top of plume at 0 (nozzle tip y=0 local) ✓.

Nozzle bores: 5? Let's do 9 nozzles (1 center + 8 ring at r=1.05, angles 0..315 step 45): CylinderGeometry(0.30, 0.72, 2.3, 14, 1, true). Nozzle exit ring radius ~0.72*1.05?? hmm nozzles around radius 1.05 with radius 0.72 → overlap beyond body radius 1.85: ring center at 1.05, nozzle radius bottom 0.72 → extends to 1.77 ✓ within body. Nozzle top radius 0.30 at r_ring... center nozzle at 0. Fine.

Interstage: cylinder r=1.87, h=3 at y 55.2..58.2, color #3c3f45 roughness 0.5 metalness 0.35 + ring line? Add 2 thin torus rings (r=1.9, tube 0.08) at y=55.5 and 57.8 dark #2a2d33 → visible separation ✓.

Engine bay: cylinder r=1.92 h=3.2 at y 2.2..5.4 → center y=3.8. color #23252a metalness 0.6 roughness 0.45.

Body: cylinder r=1.85, from y=5.4 to y=55.2 → height 49.8, center y=30.3.

Nose: lathe from y=58.2 to 70 → H=11.8. profile:
```
for i in 0..24: t=i/24; y=t*11.8; r = 1.85 * Math.cos( Math.pow(t,1.5) * Math.PI/2 );
```
at t=1: cos(π/2)=0 ✓. At t=0: 1.85 ✓.

Nose tip antennae? skip.

Engine mount: dark box connecting bay to nozzles? fine.

Now positions: rocket group at (sim.x, padTop + sim.y, 0). padTop = 2.5. Rotation z = -pitch.

Wait — the rocket should sit ON the pad during rest: nozzle tips at pad top (y=2.5 world) ✓ (no hold-down struts, fine — actually Falcon-9 has launch mount raising it above pad ~ 2m; ignore).

The physics y=0 = pad top; world y = 2.5 + y... but camera/shadow fine. state().alt = y (0 = pad). ✓ HUD alt in km ✓.

Clouds spawn y: world 2.4 (pad top area) — hmm trench interior is at pad center; clouds roll along ground: y ~ 0.5..: spawn at world y=2.3 (top of pad) with vy small, and big when grown. Actually steam rolls out of trench ALONG the ground (y≈2-8m). Fine.

Cloud velocity: along ±z: from trench ends: trench runs along z from -24..24; rocket at z=0; clouds vent out both z ends ✓. Wait — jets out of trench go sideways along z ✓ spawn z at ±21 with vz = ±(10..20) m/s.

Camera initial: (26, 2.2, 44)?? Distance 53.5m; fov 55° — rocket 70m tall at 53m: vertical extent visible? half-fov 27.5° → covers ~ tan(27.5°)*53 ≈ 27.7m half-height → covers 55m — rocket top would be slightly out of frame at rest! Camera looking at rocket + (0,26,0) look target with fov 55: rocket spans y 2.5..72.5, looking at y=28.5 center — vertical half-extent 35m vs visible half-height 27.7 → top cut off — real launch photos show full rocket... bring camera back or up: camera at (30, 2.8, 55) → distance 62.6, half-height visible = tan(27.5°)*62.6 ≈ 32.5m — still < 35. Increase fov to 60? Half-angle 30° → tan = 0.577 → 36m ✓. Or camera farther: (32, 3.0, 60): distance 68, half-h = 34.5 (fov60 → 39m) ✓ covers 70m with margin ✓. Let's set pad cam at (30, 2.6, 58), fov 62? Widening fov increases perspective distortion — acceptable for launch photos (they're wide). Use fov 60, and look target y = 30.

Alternatively fov 50 & camera distance 100m: half-visible = tan(25°)*100 = 46.6 ✓ nice wide shot showing coast. Distance 100m → shows full rocket ✓ but then rocket small in frame... The spec: "a low camera near the pad looking up at liftoff" — low and close. Compromise: padCam at (26, 2.4, 46), fov 58, look at (0, 34, 0): distance 52.7, half-height tan(29°)*52.7 = 29.3 + look target 34 → view covers y 5..63 — top cut (rocket 72.5)... look target 33: covers 3.7..62.3. Top of nose 72.5 cut by 10m — meh, at liftoff rocket starts moving up so it'll exit frame partially — acceptable? Launch photos often cut off the tip... but "look like a launch photograph" — full rocket nice. Camera farther: (30, 3.2, 62) distance 69, look target (0, 30, 0): half 27.7? tan(29°)*69 = 37.8 → covers -7.2..67.8 ✓ nose 72.5 slightly cut. Look target 32, half 37.8 → covers -5.8..69.8 ✓. fov 58: tan(29°)=0.554*69=38.2 ✓ covers 32±38.2 = -6..70.2 ✓ full rocket (70m top). 

So padCam = (30, 3.0, 62), lookAt rocket + (0, 32, 0), fov 58. Camera on ground (y=3.0) low ✓.

Also slight idle camera movement? Subtle drift: add tiny sinusoidal sway. OK.

Clouds look: scale to 60m wide at 60m distance — big ✓.

Now, the HUD includes "SPEED ×N" and buttons. Also include "PAUSED" badge.

Let's also expose __rocket fields: reset, step, state, trail, paused.

Now write the code. Careful with TS strict: no unused vars; type annotations.

Also directional light shadow.camera is orthographic — need explicit setup:
```js
sun.shadow.camera.left = -160; ... sun.shadow.camera.near = 1; far = 4000; sun.shadow.bias = -0.0003; normalBias=0.3; mapSize.set(2048,2048);
```
Light position: sunDir*1400, target (0,0,0) default — must add target to scene: scene.add(sun.target)? DirectionalLight target defaults to an Object3D at origin (not added to scene by default — but if you don't add it, will it be updated? common pattern: scene.add(light.target)). Add it.

Shadow camera distance 1400-ish with far 4000 covers pad ✓.

Now — estimate sun shadow: rocket 70m tall at origin; shadow camera ±160 ✓.

Everything else — write it.

One more: "Trail: a visible white contrail behind the rocket, drawn from the trail points" — THREE.Line ✓. Also the contrail should probably widen — keep simple line + puffs.

Reset must also reset camera mode: `camMode='pad'; snapCamera();` and reset clouds/puffs/line drawRange.

Also when reset: sky/stars recompute from alt=0 ✓ (automatic per frame).

Trail: I worry about the array growing indefinitely — cap at 12000 by shift() — but keep the same array object ✓ fine. Better: keep fixed-size ring? Simplest: when length > 12000, trail.splice(0, 2000) — array object identity preserved ✓.

Line geometry positions: Float32Array(12000*3); each frame: for i<trail.length copy; needsUpdate; drawRange.

Now the rocket velocity for camera: velDir = normalize(vx, vy, 0) — if speed ~0 at t=0 (or before liftoff), velDir ≈ (0,1,0) ✓ default.

Camera pad mode: while sim.y < 130 && mode not force-chased? Use: mode = (sim.y > 130) ? 'chase' : 'pad' — once chased, stays (alt never decreases ✓).

Actually at t<10 x1: alt 0 → pad mode ✓. At x30 user choice... whatever, same logic.

Camera shake: in pad mode: amp = 0.5*(1 - clamp(sim.y/140,0,1)) + (ignition rumble 0.3*clamp(1-sim.y/60)) → total ~0.7m jitter + look jitter. In chase: amp = 0.12 * clamp(1 - sim.y/900,0,1)? plus wind jitter small. OK.

Also engine light distance 250m — visible on pad ✓; but also slightly lighting rocket underbelly ✓.

Stars uniform: implement via PointsMaterial opacity per frame ✓.

Sky uniforms: uAlt set per frame.

Fog per frame: scene.fog.density = 0.00017 * Math.exp(-rocketWorldY / 30000); scene.fog.color.lerpColors(new Color(0xd7e4ee), new Color(0x0d1424), smoothstep(0,100000,alt)) — preallocate colors & smoothstep helper in JS.

Also sky horizon vs fog color mismatch — fine (sky drawn behind fog... the sky sphere is fog-exempt; at far distances (horizon), fog color approaches fog color; sky horizon color should ≈ fog color for blending — set both from the same lerp ✓ so they match exactly. In the sky shader, I hardcode haze color stops — rather pass uFogColor uniform to sky shader and use it for the horizon band. 

Sky shader: 
```
uniform vec3 uFogColor; // horizon color
col = mix(zen, hor=uFogColor, pow(1-h, 1.35))
```
zenith separate. ✓ consistent.

Sun disc in sky: computed from uSunDir; put uSunDir = sunDir vector uniform.

Also dark edge below horizon: for y<0 direction: col = mix(col, uFogColor*0.4, smoothstep(0.0, -0.15, dir.y)) → below-horizon dimmed haze (behind Earth occlusion? the Earth sphere occludes below-horizon directions anyway).

Stars appear only above 70km ✓; also stars near horizon should be hidden by haze — they're at radius 7.5e6 with low y → hidden by Earth? No, Earth occludes only y<~-0.06 from center... stars with y<0.02 above horizon near the terminator — they'll be visible over the horizon — that's actually fine/nice (space horizon). Optionally fade stars near horizon: pass uHorizonFade uniform = smoothstep(0.02, 0.12, dir.y) in fragment — but PointsMaterial can't do per-point in fragment easily... use ShaderMaterial for stars? Simpler: PointsMaterial — accept stars near horizon. Fine.

Actually simpler and nicer: build stars in the sky shader? No, keep points.

Bloom threshold: sun pow(s,1800)*8 huge → blooms strongly ✓.

Tone down plume alpha in space? It's fine.

Also add subtle animated engine "strobe" on tower? skip.

Alright — also the office of Falcon-9-ish: "Falcon-9-like" fine.

Let me now also double check the physics approach for the horizontal acceleration in presence of Earth center: gx = g * (-x / d) where d = sqrt(x² + (R+y)² + z²) — correct magnitude toward Earth center. But wait: direction to Earth center = (center - pos)/|center - pos| = ((-x), (-R - y), (-z))/d ✓.

Thrust direction: pitch from vertical: thrust components (T sin p, T cos p, 0) in world where "vertical" = local vertical (perpendicular to Earth surface at rocket position)? For simplicity vertical = world +y ✓ (fine at x<500km).

Vertical equation: ay = (T/m) cos p + g * (-(R+y)/d). Since d ≈ R+y (x small), g*(-(R+y)/d) ≈ -g ✓.

Horizontal: ax = (T/m) sin p + g * (-x/d) ✓ gravity de-accelerates horizontal flight ✓.

z stays 0 ✓ (no lateral). Good.

state().vel — total velocity magnitude ✓.

Now the HUD velocity display: m/s → show km/s with 2 decimals? Show both? Show velocity in m/s integer + maybe km/s. Keep: vel in m/s (or km/s when > 1000). I'll show km/s with 2 decimals for flair? Show "VEL 0.02 km/s"... Let's show m/s rounded — HUD update each frame. Use km/s: (vel/1000).toFixed(2) + ' km/s'. Clean.

HUD update: every frame cheap textContent sets (5 elements) fine.

Time display: T+ mm:ss.d — compute from sim.t: `${mm}:${ss}.${d}`.

pitch display: degrees.

Speed display: '×N'.

Buttons: set viewerSpeed; re-render active class; if user picked a speed while t<10, it stays (choice overrides) ✓ per spec: "unless the viewer chose a speed".

Speed 1, 10, 30 keys: keys '1','2','3'. Buttons: x1 x10 x30.

Reset key 'r' + button Reset. Pause key ' ' + button.

Now, write the code. Also remember renderer.setAnimationLoop. Let me draft:

```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const g0 = 9.81, R = 6371000, m0 = 550000, mDry = 220000, burnTime = 200, thrustLiftoff = 1.3 * m0 * g0;
const padTop = 2.5;

// renderer, scene, camera, lights, sky, stars, earth, ground, ocean, land texture, pad, tower, masts, buildings, vegetation, rocket, plume, clouds, puffs, trail line, HUD, physics, loop
```

Ground texture: I'll create with canvas 2048. Helper landV(worldZ): plane center z = zc = 5300, localY = zc - worldZ; v = (localY + 6700)/13400; canvasY = (1 - v) * H.

Roads: draw road along x: band at world z = 250: canvasY = landV(250). Draw rect (0, y-w, 2048, w*2) asphalt. Dash line: white dashes.

Road along z at world x=+330: world x → canvas px = ((worldX + 12000)/24000)*2048. Draw vertical band from canvas y for z=+12000... to z=-1200 — full length: fillRect(px-w, 0, 2w, H) with asphalt + center dashed line along z.

Also a short apron concrete around pad: rect centered at pad px (world x=0 → px=1024; world z=0 → canvasY=landV(0)) size 240m: px width = 240/24000*2048 ≈ 20px; canvasY thickness = 240/13400*2048 ≈ 36.7px.

Sand strip: separate 3D plane instead of canvas ✓ (sand strip plane (24000, 300) at z=-1550?? wait coast: land extends to z=-1400 (its edge). Sand strip just BEYOND land edge: at z from -1700..-1400 (sand on ocean side): plane(24000, 300) center z=-1550, y=0.05. Hmm sand should be ON the land edge — put sand strip at z from -1450..-1100 (on land), tan color — 24000x350 plane center z=-1275. And ocean plane starts at z=-1500 → sand overlaps land edge slightly (z=-1450 < -1400) — visually the sand strip at y=0.03 over land paint — fine.

Ocean plane: center z: from -1500 to -16000: width 14500, center z=-8750. Length toward horizon: enough.

Ocean color MeshPhongMaterial #16384e specular #7fa8c0 shininess 160.

Land plane: PlaneGeometry(24000, 13400) → after rotation.x=-π/2, plane local +y → world -z: world z = zc - localY? Plane local coords: x in [-12000,12000], y in [-6700,6700]. rotation.x=-π/2: world x = local x ✓; world y = ? local point (0, y, 0) → (0, y cos(-90) - 0, y sin(-90)) = (0, 0, -y)?? Wait: rotation by -90° about x: y' = y cos(-90) - z sin(-90) = z? No: rotation matrix Rx(θ): y' = y cosθ - z sinθ; z' = y sinθ + z cosθ. θ=-90°: cos=0, sin=-1. y' = y*0 - z*(-1) = z; z' = y*(-1) + z*0 = -y. Point (0, y, 0) → (0, 0, -y) → world z = -localY → world z = -(localY). And plane position center at z=zc: world z = zc - localY. For localY=+6700 (v≈1, canvas top) → world z = zc - 6700 = -1400 ✓ (with zc=5300) ✓ matches earlier mapping (canvas top = coast/ocean side ✓, v=1 top → canvas y=0 = coast ✓).

UV: v=1 at top (local y=+6700) ✓ canvas y=0 (top) = v=1 ✓ (texture flipY default: UV v=1 → canvas row 0 = top ✓ yes).

Road canvas mappings: canvasX(worldX) = ((worldX+12000)/24000)*2048. canvasY(worldZ) = ((zc - worldZ + 6700)/13400)*? hmm: localY = zc - worldZ = 5300 - worldZ; v = (localY + 6700)/13400; canvasY = (1-v)*2048 = (1 - (localY+6700)/13400)*2048 = ((13400 - localY - 6700)/13400)*2048 = ((6700 - localY)/13400)*2048 = ((6700 - (5300 - worldZ))/13400)*2048 = ((1400 + worldZ)/13400)*2048.

Nice simple formula: canvasY = (worldZ + 1400)/13400 * 2048. Check: worldZ=-1400 → 0 ✓ (top edge = coast); worldZ=12000 → (13400/13400)*2048 = 2048 (bottom) ✓.

Road along x at world z=250: canvasY = (1650/13400)*2048 = 252px. Band height: road width 22m → 22/13400*2048 = 3.4px — too thin to see! 22m road at 11.7m/px(x)... x: 2048px/24000m = 0.085px/m?? No: 2048px over 24000m → 11.7 m/px. Road 22m = ~2px wide?? wait 22/11.7 ≈ 1.9px. Hmm that's too thin — roads in painted texture will be hairline. Widen roads visually: draw 30m road → 2.6px visible ✓ okay. Alternatively place actual 3D road ribbons (slightly raised dark plane strips) — more realistic 3D: draw asphalt strip as separate PlaneGeometry mesh (width 25m, length 24km) at y=0.06 with plain dark color + white dashes? Dashes via small white box meshes — 200 dashes... Use canvas TEXTURE for road strip: road texture 256x4096 with dashes, stretched over strip — easy: road strip plane (25, 24000) with canvas texture of 1 lane with dashes; repeat y (length) multiple times. Let me do 3D road ribbons:
- RoadX: PlaneGeometry(24000, 25) at (0, 0.06, 250), texture: horizontal? Plane local x along length, local y across... after rotation.x=-π/2, world z = -localY... let me just make geometry and rotate so it lies flat with width along z. PlaneGeometry(w=24000 along x, h=25 along local y). After rotation.x=-π/2: local +y → world -z; position z=250 → covers world z 250±12.5 ✓. Texture: canvas 32x256? Map: u across length? Plane u along local x ✓ length — u 0..1 over 24000m — texture 2.6k px wide: make canvas 1024x8: u=0..1 length, v across (8px → 7 across). Asphalt #3e4146, edges white lines (2px at top/bottom), center dashed line: center row (v=0.5): dashes along u. Stretched 24000/1024 = 23m/px ✓ dashes 10m long ≈ 0.4px ✗ — dashes along length: u span for 4m dash = 4/24000*1024 = 0.17px ✗✗. Use repeat: texture.repeat.x = 200 → each repeat 120m, dash pattern per repeat — canvas 128x16: draw edge lines + center dash (dash 30px of 128 = 28m?? hmm). Let me use canvas 128x16: asphalt base, white edge lines top/bottom rows, center: dashed — draw dash of length 40px (dashed) pattern... per repeat = 120m: dash 40/128*120m = 37m — too long. repeat.x=400 → repeat 60m, dash 40px→18.75m ✓ with 30m gap. OK fine.

Alternatively simpler: keep road as part of land texture but draw it thick 40m → 3.4px — acceptable at distance with the 3D apron box + 3D buildings/masts nearby as scale references. The pad area dominates foreground anyway (camera close to pad). Distant roads at 1-4km will be hairline — real satellite views similar. OK — land texture approach + 3D apron + buildings. Let me also paint dirt path: canvas band from pad apron to RoadX: width 14m at world x=+30? Draw dirt path vertical in canvas at x=+40 (below pad center, canvasY range from z=0 to z=250): px width 14/11.7 ≈ 1.2px... hairline again. Skip path.

Fine — roads painted in canvas. Road z=250: 3px wide. Also road along x at z=-600 (coastal road?) at z=-600: canvasY = (800/13400)*2048 = 122px. Draw it. Both roads ~40m wide.

Also buildings near roads.

Building placement: avoid road bands (z near 250±20, x near 330±20, z near -600±20), avoid pad radius 160m, z>-1200 (land side). 18 buildings: random x in [-1800,1800], z in [-1000, 4500]; also 4 "coastal" near z=-800? Coast z=-1400; buildings z=-1000 ok. Sizes 16-46m, heights 7-26m. Colors warm grays.

Scrub tufts: InstancedMesh sphere geometry (1, 8, 6) scaled (2.6, 1.2, 2.6) — 350 instances, dark olive #4a5f2e with variation — use instanceColor. Positions: radius 120..6000, z in [-1300, 6000], avoid roads? Fine to intersect roads visually? Buildings/roads drawn; tufts may poke through road lines — acceptable 1-3 tiny tufts. Use rejection: |z-250|>25 && |x-330|>25 && dist(0, z)>150 in loop.

Vegetation texture? plain color with roughness 1 ✓.

Pad concrete texture: canvas 256: base #a9a49b, noise, panel seams lines every 64px. Apply to pad boxes with repeat (2,4)? Box UV: each face 0..1 → with repeat 3x6 texture shows 2m panels-ish ✓.

Trench floor dark #1f2023. Trench interior box #26272b.

Rocket shadows ✓.

Clouds texture: canvas 128 radial gradient: center rgba(255,255,255,1) → edge 0, soft.

Core sprite texture: radial gradient white → yellow → transparent.

Star texture: small 32px radial white.

Ocean: also add subtle moving normal? skip (phong specular glint from sun gives motion by itself).

Time now: write the full code. Also window.__ready after first frame.

One more physics/UI factor: The render loop calls step(min(delta,1/30)*speed) every frame when not paused — at 120Hz delta 1/120 → sim advances delta*speed: at x10 → 0.083s at 120Hz → substeps fine ✓.

At x30: 1/120*30=0.25s per frame — substeps 12 ✓.

Display of speed: currentSpeed().

Write the HUD as plain HTML in file (no external HTML, created via JS? "The page has no other HTML" — the body is empty and our JS appends HUD elements. Create divs via JS ✓.

Alright, also include a small "reset" hint in HUD. And make sure buttons don't steal focus (blur after click).

Engine light: THREE.PointLight(0xffa050, 0, 420, 2). Flicker intensity each frame: if burn active: 7000 + Math.random()*3000 + flicker sin*... color #ff9a4a.

Plume flicker uniform: uFlicker = 0.75 + 0.25*sin(el*73) + 0.15*rand.

Mach bands freq: in shader uses uTime (elapsed real time).

Also the rocket nose/telemetry? skip.

Trail line width: LineBasicMaterial default 1px — at high zoom-out, 1px white line ✓ visible. Also layer second line slightly blue? Just one.

Trail color: white with opacity 0.6.

Puffs spawn condition: rocket alt > 5m? spawn when alt > 3 (after liftoff) and alt < 110km and burn active OR post-burn: trail exists regardless. Spawn rate ~ 18/s real. Pool 90.

Now — write it. I'll be careful with imports and TS types.

Also ensure `state().acc` displayed as m/s².

The engine plume: attach plume to rocketGroup so it follows pitch; make sure plume renderOrder = 10 and depthWrite false so it doesn't clip into pad.

Render order: sky sphere renderOrder=-1? It uses depthWrite false and depthTest... draw first (renderOrder = -1) with depthTest false to avoid z-fight: material.depthTest = false? If depthTest false, drawn over everything? No—drawn first with renderOrder=-1 and depthWrite=false, depthTest=false → it paints across screen first; subsequent geometry draws over it ✓. Fine: skyMat.depthWrite=false, depthTest=false, frustumCulled=false, renderOrder=-10, and object at rocket? The sky sphere should be centered on camera! Otherwise when camera moves up 100km, the sphere (centered at origin) still covers camera (radius 8e6 >> 100km ✓) — fine, no need to recenter. But direction vector varies slightly with position — negligible. However stars at radius 7.5e6 centered origin — same ✓.

Actually better to center sky sphere & stars on the camera each frame: skyMesh.position.copy(camera.position) — improves correctness (direction from camera). Since camera moves up 100km, recentering brings haze correctly. Do it per frame.

Fog: FogExp2 — the sky sphere ignores fog ✓.

One concern: bloom pass with depthTest=false sky — no issue.

Write the HUD HTML:

```js
const hud = document.createElement('div'); hud.id='hud';
hud.innerHTML = `...`;
document.body.appendChild(hud);
```
CSS via <style> appended to head.

Buttons: 
```js
const keyMap = {1:1,2:10,3:30}? 
```
Actually keys: '1' → 1, '2' → 10, '3' → 30 ✓.

Pause state: `paused` boolean in rocketObj.

HUD buttons: x1/x10/x30 [pause] [reset].

Active button styling: set class when viewerSpeed matches.

Also on reset: clear active button classes.

Edge: speed keys when paused — allow change, applies on unpause ✓.

Now, let me be careful about Sprite + fog: SpriteMaterial has fog param default true ✓.

Contrail puffs: same soft texture, color #eef2f5, opacity 0.32, not additive (normal blending, soft) ✓.

Cloud color tint: #f2f3f4 white-gray; maybe slightly warm near trench: #f5efe8 at spawn... keep #f4f4f2; steam white.

Clouds behind camera? camera chase looks at rocket and down — pad below → visible at start ✓.

Physics alt vs world alt: rocket world y = padTop + y. Fog/alt from world y = padTop + y ✓.

Sky uAlt = rocket world y; stars per world y.

Contrail puffs spawn in world coords ✓.

Camera pad position y=3.0 (world), ground 0 ✓.

Now — think about the visual length of plume: at rest on pad, plume extends 26m down — into the pad/trench! Real launch photos: flame goes into trench — plume should extend INTO trench and light the flame duct. Our plume is a cone from nozzle down 26m → below pad top into the trench dark interior ✓ acceptable (mostly hidden by pad halves, glow visible in gap + light). Reduce rest length? Plume length grows with alt: at alt=0: 14m (still into trench gap ✓), at 30km: 118m, cap 160. length = 14 + min(alt,100000)*0.0014 → 100km → 154m. Width: 1.0 + alt*0.0009 → 100km → 1.9.

Plume alpha: 0.9 during burn; also flicker. At rest, plume hidden inside pad mostly — light + core sprite visible ✓ "blinding white-yellow core at the nozzles" ✓.

Core sprite: scale 7*(1+flicker*0.3); at rest, visible in trench gap; bottom sprite: black-ish? Add a dark exhaust box? skip.

Engine light: intensity 14000 * throttle flicker, distance 500.

Now pad light flicker light also illuminates the tower ✓ nice.

OK also: hold-down ring: dark cylinder radius 1.8, height 0.25 at pad top (y=2.5) — nozzle tips at 2.5, ring touching... ring radius 2.0 outside nozzle radius — decorative.

Tower base: small platform box at pad top.

Tower build function with ~26 boxes per level? Let me write helper to make a box mesh (castShadow true) and push into group. Rings every 6m → 15 levels; diagonals: on each of 4 faces, alternate diagonal direction per level — nice. 4 posts + 4 rings/level + 4 diagonals ≈ 8*15 + 4 = 124 meshes — ok.

Actually simplify diagonals to one per face → 4*15=60. Plus rings 60. ~130 meshes, each 1 draw call — fine.

Lightning mast build: cylinder + tip sphere + 3 guy lines (THREE.Line). Anchor blocks tiny boxes.

Now — contrail line: geometry created with max 12000 positions, dynamic. Material: LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.55, depthWrite: false }).

Also add a second bright line at the rocket core? no.

HUD text spans: id'd. Also title div.

Edge cases with canvas textures: anisotropy = renderer.capabilities.getMaxAnisotropy().

Let me also handle devicePixelRatio for bloom pass resolution: composer.setSize(innerWidth, innerHeight) handles via setPixelRatio? EffectComposer has setPixelRatio — call it.

Alright, also the "Mach diamonds" band function — fine.

One thing: state().speed — rotation of viewerSpeed: state() returns currentSpeed() — which reads viewerChoice ?? default. ✓

Testing: after first frame set __ready.

Let me now also decide the exact camera pad look target & chasing constants:
```
const CAM_PAD_POS = new THREE.Vector3(30, 3.0, 62);
look pad = rocket pos + (0, 32, 0)
```
chase desired: 
```
const velDir = normalized (vx, vy, 0) (fallback (0,1,0) if speed<0.1)
side = (0,0,1) (or perpendicular (cos p? ) keep world z)
desired = rocketPos - velDir*46 + side*16 + up*4  // distance 46m; within 100m ✓
```
Hmm "close to the rocket" — 46-60m fine. Let me use 42 + alt*0.004 (grows slightly), side 14, up 5.

look = rocketPos + velDir*20.

Clamp camera y > 1.2 (don't go under ground — when ascending, rocket rises so cam follows fine; at pad phase cam fixed).

Camera lerp: k = 1 - Math.exp(-delta * 2.8) for position; look lerp k*1.4? separate lookTarget smoothing.

On reset: set camera.position = CAM_PAD_POS (snap), lookTarget.set(rocket pos + (0,32,0)).

Shake: pad mode: ax = (Math.random()-0.5)*shakeAmp: apply to camera position after lerp? Apply shake to camera position AFTER lerp, ephemeral per frame: cam.position.add(randVec * amp). amp = 0.45*(1-clamp(alt/150)) + 0.35*(throttlePulse)? Also on ground rumble even at t=0 ✓.

Engine plume light & rocket: ✓.

Now the star Points: 6000 pts, sphere radius 7.2e6. Size 2.4px with sizeAttenuation false. Opacity animated. Additive blending. frustumCulled = false.

Earth sphere: radius R = 6,371,000; position (0, -R, 0); texture: canvas 1024x256: fill ocean blue #2f5f7a; overlay irregular green patches (Florida-ish at center) — draw random blobs: 60 blobs green #3d5f35 / #4b6a3a with varying alpha, plus tan streaks; also a pale coastal strip? Keep blobs. MeshStandardMaterial({ map: earthTex, roughness: 0.9, metalness: 0.05 }).

Land plane: PlaneGeometry(24000, 13400) position (0, 0, 5300), rotation.x = -π/2 ✓.

Wait — land plane covers coast at z=-1400 but extends to z=+12000 (hinterlands). Ocean plane covers z from -1500 to -16000 → overlaps land? Land covers z from -1400 to +12000 — no overlap ✓ (ocean starts -1500 < -1400, slight overlap region z -1400..-1500?? -1500 is before -1400 (more negative) — land edge at -1400; ocean from -1500 to -16000 → ocean covers -1400..-1500 overlapping land! Shift ocean: z from -1400 to -16000: width 14600, center z = -8723. Use left edge exactly -1400 ✓. Sand strip at z -1400..-1150 (i.e., on land near edge): plane(24000, 250) center z=-1275, y=0.05 ✓.

Ocean y=-0.25 ✓ below land.

Camera far: 2e7 ✓ sky sphere 8e6 < far ✓ earth 6.4e6 ✓ stars 7.2e6 ✓.

Fog exp2 density 0.00016 at low alt.

At high alt, density → small; horizon visible ✓.

Hmm — at 100km with density 3e-6: barely any haze → Earth sphere fully visible from space ✓ great with black sky & stars.

Buildings y: box centered (x, h/2, z).

Vegetation instanced sphere: geometry = new THREE.SphereGeometry(1, 7, 5); instanced; set matrices & colors once (static).

OK — HUD CSS:

```css
#hud { position: fixed; top: 14px; left: 14px; z-index: 10; font-family: 'SF Mono', ui-monospace, Menlo, monospace; color: #eaf2f8; background: rgba(8,14,22,0.55); border: 1px solid rgba(255,255,255,0.14); border-radius: 10px; padding: 10px 12px; backdrop-filter: blur(6px); user-select: none; box-shadow: 0 4px 24px rgba(0,0,0,0.35); }
#hud .title { font-size: 11px; letter-spacing: 0.18em; color:#9fc0dd; margin-bottom: 6px; }
#hud .row { font-size: 13px; line-height: 1.55; font-variant-numeric: tabular-nums; }
#hud .row b { color:#ffd28a; font-weight:600; }
#hud .btns { display:flex; gap:6px; margin-top:8px; }
#hud button { background: rgba(255,255,255,0.08); color:#e8f0f8; border:1px solid rgba(255,255,255,0.22); font: inherit; border-radius:6px; padding:4px 8px; cursor:pointer; }
#hud button.active { background:#ffd28a; color:#1a1410; border-color:#ffd28a; font-weight: 700; }
#hud .hint { font-size: 10px; color:#8fa8bd; margin-top:6px; letter-spacing: 0.04em; }
#hud .badge { display:inline-block; margin-left:6px; background:#ff5d3a; color:#fff; border-radius:4px; padding:1px 6px; font-size:10px; letter-spacing:0.1em; }
```

Title div (top-right): "FALCON 9 — CAPE CANAVERAL AFB" small translucent.

OK — the physics & loop. Let me also double check the "acc" display: net vertical acceleration — at liftoff phase ~+2.9 m/s² — displayed as "+2.9 m/s²" ✓.

Speed state: currentSpeed ✓.

Also state().vel: total velocity ✓.

Trail: `trail` array of {x,y,z} — world coords (world y = padTop + sim.y). Hmm — does trail y need to include padTop? "world points of the rocket" — yes world ✓.

Clouds spawn condition: `if (sim.t < 60 && sim.y < 160)` spawn rate = 100*(1 - sim.y/170)/s; cap: total active 260.

Puffs: condition alt > 4 && alt < 110km && (every 0.08 real s); life 5-7s.

Also plume light flicker & sprite flicker — in loop.

Cloud update uses real dt even when paused? No — freeze when paused ✓.

Contrail line update each frame ✓ cheap.

Now write everything. Also remember cross-browser canvas ctx null checks (strict TS — getContext returns CanvasRenderingContext2D | null → use non-null assertion or guard).

Also `const ctx = canvas.getContext('2d')!;` — allowed? Non-null assertion fine.

TS strict: watch for possibly undefined array accesses — use for-loops with known bounds.

Physics step: after burnout, T=0 ✓.

Substeps with accumulated dt; careful float loop: `let remaining = dt; while (remaining > 1e-9)`.

Time to write. Also remember: window.__rocket = rocketObj where rocketObj has methods using closures over sim state.

For the plume length animation — compute in render loop from sim.y.

The rocket's yaw for the body texture: β constant = Math.PI + Math.atan2(CAM_PAD_POS.x, CAM_PAD_POS.z)... wait need face dir toward camera at pad: φ = atan2(camX, camZ) = atan2(30, 62) = 0.451 rad. β = π + 0.451 = 3.593. Apply bodyTexMesh.rotation.y = 3.593. Hmm wait — earlier derivation: mesh face dir (u=0.5) = (0,·,-1); rotation by β: face dir → (x' = x cosβ + z sinβ = -sinβ; z' = -x sinβ + z cosβ = -cosβ). With β = π+φ: -sin(π+φ) = sinφ ✓; -cos(π+φ) = cosφ ✓ → face dir = (sinφ, cosφ) ✓ toward padCam ✓. 

Set this on body mesh only.

Hmm — the flag should also face the camera; flag drawn at px 1024 (u=0.5, same panel as text) ✓.

Earth canvas: draw random green blobs — canvas 1024x256: base #1f4e68 (ocean); ~180 ellipses green (#2f5230, #3a5a34, #4a6a3a) random; ~30 tan patches (#7a6a48). Wrap horizontally? Seam at left/right edges — random ellipses at edges would cut — fine (unnoticeable at distance).

Also — hmm one thing: the earth sphere at low alt fills the horizon?? The land plane (24km wide) ends at ~12km; beyond it the earth sphere continues 6.37e6 ✓ with ocean/green texture ✓ nice.

At low alt (camera y=3), horizon distance ~sqrt(2*R*h) ≈ 4.9km; land plane extends to 12km (beyond horizon ✓) so no gap ✓.

At high alt the land plane edge visible (~12km radius disc) — beyond it earth sphere (ocean/green) — fine, reads as coast/land ✓. Hmm, the land plane is green-ish; earth sphere is ocean-dominant with green blobs — the transition zone will blend okay (plane mostly green = land; sphere ocean with speckles = sea+small land… looks fine).

Now, one more check — UnrealBloomPass with threshold 0.9 — sky shader sun disc core: col up to ~8 (disc*8 plus glow) — >0.9 ✓ blooms ✓. Plume: col*2.4 up to ~8 ✓. Stars: 0.9? Stars drawn with additive PointsMaterial color 0xffffff, opacity uOpacity (up to 0.95) — each star pixel ~0.95 → below threshold 0.9 ~ borderline — ok no bloom or slight ✓.

Metalness on rocket body: 0.25 with no env map → dark spec/base... Standard material without envMap: metalness 0.25 → reflections from lights only (mostly directional diffuse + specular highlight) — looks okay-ish; maybe use metalness 0.12 to avoid dark look. Rocket white body: roughness 0.42, metalness 0.08, with clearcoat? Use MeshStandardMaterial. Pad: roughness 0.95. Tower: roughness 0.55, metalness 0.4, color #c8c5bb. Nozzles: metalness 0.95, roughness 0.32, color #4d4d52.

Ground plane: MeshStandardMaterial({ map: landTex, roughness: 0.96, metalness: 0 }).

Engine light glow sprite: SpriteMaterial({ map: softGlowTex, color: 0xffe0b0? , blending: AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.9 }) base color — with additive and tone mapping, color near white-yellow ✓.

Plume sprite: no, mesh.

OK also — since plume is a child of rocket group and pitched, its UVs unaffected ✓.

Ensure plume drawn even when viewed from above: DoubleSide ✓, and additive blend: fine.

Let me also think about whether the plume mesh z-fights with pad halves — it's inside the trench gap (x 0, width... plume bottom radius 2.6 × widthScale grows to ~5m wide... at scale 1.9: bottom radius 2.6*1.9 = 4.9 — inside the 12m gap (width 12, half 6) ✓ stays within gap at scale ≤ ~2.3 ✓ barely. ok.

Actually wait — plume y extends 0.5..0 down... plume geometry after translate: y in [-1, 0]; scaled y=plumeLen → y in [-plumeLen, 0]; scale x/z ~ width → plume width at bottom = 2.6*widthScale ✓.

Core sprite position (0, -3, 0) local ✓.

Now, physics & look — write the file!

Additional flourish: HUD shows "T+00:00.0", "ALT 0.0 km", "VEL 0.00 km/s", "PITCH 0.0°", "ACC +2.9 m/s²", "SPEED ×1". Buttons + hints.

Also maybe a subtle vignette via CSS? A radial gradient overlay div (non-interactive) — nice for "photograph" feel: `pointer-events:none; background: radial-gradient(ellipse at center, transparent 55%, rgba(0,0,10,0.35) 100%)`. Add it. Also film grain? skip.

Title top-right: "FALCON 9 · CAPE CANAVERAL AFB" tiny.

Now — the loop. Keep everything tidy.

Also for reset(): need reference to camera/clouds/etc. — implement reset inside the main module scope ✓.

I should also double-check UnrealBloomPass import path in three r160+: 'three/addons/postprocessing/UnrealBloomPass.js' ✓; EffectComposer ✓; OutputPass ✓.

three version: browser import 'three' resolved by the environment (probably three@^0.160+). Fine.

setAnimationLoop with clock delta ✓.

Now, potential problem: Sprite raycast not needed.

renderer.outputColorSpace default SRGB ✓.

Let me write final code now. I'll be careful about TS strictness (no implicit any). Also no unused imports.

Also `const rand = (a,b)=>a+Math.random()*(b-a);`

Let me draft the code:

```ts
// ---------- Config ----------
const padTop = 2.5;
const m0 = 550000, mDry = 220000, burnTime = 200, g0 = 9.81, R = 6371000;
const thrustAtLiftoff = 1.3 * m0 * g0;

// ---------- Renderer / Scene / Camera ----------
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xd7e4ee, 0.00016);

const camera = new THREE.PerspectiveCamera(58, window.innerWidth/window.innerHeight, 0.5, 2.2e7);
const CAM_PAD_POS = new THREE.Vector3(30, 3.0, 62);
camera.position.copy(CAM_PAD_POS);

// lights
const sunDir = new THREE.Vector3(0.55, 0.72, 0.42).normalize();
const sun = new THREE.DirectionalLight(0xfff1dd, 3.0);
sun.position.copy(sunDir).multiplyScalar(1600);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -170; right=170; top=170; bottom=-170; near=200; far=4500;
sun.shadow.bias = -0.00025; normalBias 0.4;
scene.add(sun); scene.add(sun.target);
scene.add(new THREE.HemisphereLight(0xbfd6ee, 0x51523f, 0.55));
```

Wait sun shadow far: light at 1600m distance along sunDir, target at origin: distance 1600; shadow camera near/far relative to light: near 200, far 3500 covers 0..1200 ✓ (origin at 1600). ✓

Sun position (0.55,0.72,0.42).norm *1600 = (0.55,0.72,0.42) normalized ≈ (0.53, 0.70, 0.41)*1600 = (845, 1123, 657) ✓ elevation angle asin(0.70)=44.4° ✓ nice.

Stars/sky sphere recenter per frame; skyMat uniforms uAlt, uFogColor, uZen? Hardcode zen in shader with uAlt; pass uFogColor.

Sky uniform colors: hor = uFogColor (synced to fog) ✓.

Then composer & passes; render loop.

Cloud system:

```ts
function makeSoftTex(size, stops) {...}

const cloudTex = soft radial (white)
const clouds = [];
for (let i=0;i<280;i++){
  const mat = new THREE.SpriteMaterial({ map: cloudTex, transparent: true, opacity: 0, depthWrite: false, color: 0xf4f5f6, fog: true });
  const spr = new THREE.Sprite(mat); spr.visible = false; spr.scale.set(10,10,1); scene.add(spr);
  clouds.push({ spr, mat, life: 0, maxLife: 12, vx:0, vy:1, vz:0, s0:8, s1:60, op:0.5, active:false, grow:5 });
}
let cloudAcc = 0;
function spawnClouds(dt, simAlt) { ... }
function updateClouds(dt) { ... }
```

Cloud update: life += dt; t01 = life/maxLife; if t01>=1 → deactivate. position += v*dt (v grows vy slightly); scale: s = s0 + (s1-s0)*t01? growth faster early: s = s0*(1 + t01*4) clamp... use s = lerp(s0, s1, easeOut(t01)); opacity = op * smoothstep(0, 0.12, t01) * (1 - smoothstep(0.6, 1, t01)).

Sky/stars update etc.

Puffs similar pool of 90 with smaller scale (2.5→16), life 6s, op 0.3, wind drift.

Trail: 

```ts
const TRAIL_MAX = 12000;
const trailPos = new Float32Array(TRAIL_MAX*3);
const trailGeo = new THREE.BufferGeometry();
trailGeo.setAttribute('position', new THREE.BufferAttribute(trailPos, 3).setUsage(THREE.DynamicDrawUsage));
const trailLine = new THREE.Line(trailGeo, new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.5, depthWrite: false }));
trailLine.frustumCulled = false;
scene.add(trailLine);
```

Update: trailPos[i*3..] = trail data; needsUpdate; drawRange.

Rocket building — write helper makeCanvas.

Concrete texture canvas 256: base '#aaa59c'; add 2000 speckles ±6 gray; seams lines every 86px (alpha 0.35, 2px). Repeat (2,3)? Set wrap repeat.

Land canvas 2048: base '#5c6e38'; patches: 320 random ellipses with colors ['#66793f','#4e6332','#71794a','#7a6b46'] sizes 30-160px; speckle 4000 dots 2px; roads: 
- road1 at worldZ=250, width 26m: canvasY=(250+1400)/13400*2048 = 1650/13400*2048 = 252; halfH = 13/13400*2048 = 2px (so ~4px). Draw '#3f4247' rect full width, center dashed line white 1px? At 2px, skip dashes; draw slightly lighter center line '#8a8d92' 1px.
- road2 at worldZ=-620, width 20m: canvasY=(780/13400)*2048 = 119px.
- road3 along x=+330? no wait road3 along z: canvasX = (330+12000)/24000*2048 = 1231; vertical band width 20m → 20/24000*2048 = 1.7px → 3px. Draw from canvasY for z=12000?... vertical from 0 to 2048 — fine.
- apron: pale rectangle at center: world x in [-110,110], z in [-110,110] (≈220m): px center x = (330? no: world x=0 → px = 1024), width = 220/24000*2048 = 18.8px → 19px; canvasY center = (0+1400)/13400*2048 = 213px? Wait landV(0) = (0+1400)/13400*2048 = 213.7px. Half-height for 110m: 110/13400*2048 = 16.8px → band y 196..230, height ~34px. Fill #7e7c74 with alpha 0.9 (gravel apron) — mostly covered by concrete pad 3D mesh ✓.

Hmm, apron drawn in canvas + 3D gravel box — do both? Just canvas apron, skip 3D box ✓.

Vegetation instanced:
```ts
const tufts = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 7, 5), new THREE.MeshStandardMaterial({ roughness: 1 }), 320);
```
per-instance color: instanceColor — use setColorAt.

Instanced matrix: position (x, 0.35, z), scale (rand 1.8-3.4, rand 0.8-1.6, rand 1.8-3.4). ✓

Buildings: arrays of boxes; simple.

Ocean plane & sand strip.

Pad meshes with concrete texture. Trench interior & floor.

Tower: build function.

Masts.

Rocket.

Plume & light & core sprite.

Trail line. Sky. Stars. Earth. Fog.

Rocket physics. Camera. HUD. Loop.

Alright — also the "Mach diamonds" — integrated ✓.

One more consideration on plume in SPACE: Mach diamonds fade with alt ✓; plume length grows ✓; Mach bands with fade factor uniform uBands = clamp(1 - alt/30000, 0, 1).

Engine light distance 500 — pad lights up nicely at liftoff ✓.

Plume flicker: uFlicker = 0.75+0.2*sin(t*73)+rand*0.1.

Core sprite opacity: flicker 0.75+0.25rand.

Engine light intensity: 6000 + rand*5000 + sin stuff — make it 9000 ± 30%.

Now camera mode switch hysteresis — once sim.y > 130 → chase. Also before liftoff (y=0) camera pad — ✓.

When the user sets viewerSpeed and resets — fine.

Now writing actual final code. Also handle page visibility — clock delta clamped to 0.05 ✓ fine.

HUD element creation + CSS. Also prevent 'Space' scrolling: e.preventDefault.

Let me write out the entire file carefully now.

Also — "the rocket cannot go below the pad": clamp y>=0 ✓ (pad top = 0 in physics).

Physics trail push: after each step() call — including when paused? step() only called when not paused ✓. Note: step() may also be called manually by tests — push trail there ✓.

One subtle thing: reset() must clear trail — "trail emptied (keep the same array object)" — trail.length = 0 ✓ same object ✓.

Reset also resets plume, core sprite visibility (driven per-frame from sim.t anyway), camera snap, clouds cleared, puffs cleared, trail line drawRange cleared.

Also reset: sim.z? keep z=0 always ✓.

Let me also think about state().vel — total speed — at liftoff ~0 growing... ✓.

Also state().pitch = pitchAt(t) ✓.

Time formatting helper.

HUD loop update: reads rocketObj.state() once per frame ✓ (also used for sky uAlt etc.).

Camera up vector (0,1,0) ✓.

The render loop must also set sky/stars positions to camera (recenter) ✓.

Bloom: UnrealBloomPass(new THREE.Vector2(innerWidth, innerHeight), 0.55, 0.5, 0.9).

Resize: camera aspect, renderer.setSize, composer.setSize.

Let me also double check `THREE.FogExp2` usage with sky ShaderMaterial: fine.

Ocean MeshPhongMaterial specular — sun shininess gives glint ✓.

Earth std material with map — colors SRGB ✓.

One issue: land texture colors through ACES — fine, tune colors slightly brighter.

Star count 6000 → draw call 1 ✓.

OK writing final code. Length ~600-700 lines. Go.

Additional detail — the `acc` in state: net vertical acceleration — implement lastAcc = ay total (thrust + gravity). ✓

And `speed` in state — current speed scale. `alt` — meters above pad. `vel` — total velocity magnitude. `t` — elapsed s (mission time). `pitch` — rad.

Now writing:

```ts
function pitchAt(t: number): number {
  if (t <= 10) return 0;
  if (t >= 150) return 0.5;
  return 0.5 * (t - 10) / 140;
}
```

Physics all inside rocketObj closure.

Also: after burn, T=0 and rocket coasts; velocity grows — at ~300s altitude maybe 200+km? Whatever.

Camera chase with alt-based distance... At 100km, camera 45m away ✓.

One risk — camera at pad phase: the plume core sprite scale 7m — camera at 62m distance: fine.

Engine light in pad phase illuminates pad ✓ (distance 500 → reaches 500m... pad nearby ✓).

Alright — write now. Also remember: after first frame, set __ready = true.

The final render loop:

```js
let elapsed = 0;
renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  elapsed += dt;
  if (!rocketObj.paused) {
    rocketObj.step(dt * currentSpeed());
  }
  const st = rocketObj.state();
  const rocketWorld = new THREE.Vector3(simX, padTop + simY, 0); // — hmm need access to sim; better: rocketObj exposes worldPos or we read via state. Keep internal vars in module scope: simX, simY, simZ.
  ...
});
```

Let me keep physics variables module-scope (simT, simX, simY, simZ, simVx, simVy, simVz, lastAcc, viewerSpeed) and implement reset/step/state as window.__rocket methods using these ✓.

Then per-frame visuals read the module vars.

Clouds/puffs updates in loop.

Camera in loop.

HUD in loop.

Fine. Also need the initial camera snap on load ✓ (camera.position set at init).

Let me now also handle the case where sim.t is high but speed 10 → dt*speed could be huge per frame at 120Hz — handled by substep loop.

Edge: dt=0 → substep loop with remaining 0 → no iterations ✓.

Write the final code. Also make sure to include trail push BEFORE or AFTER integrate? After integrate — trail points at current position ✓.

Trail: on reset, length = 0. In step: trail.push({x: simX, y: padTop + simY, z: simZ})... wait — rocket world z: rocket z fixed 0 ✓ but trail should record world points of the rocket ✓.

But physics z stays 0 — fine.

Now — HUD update: called each frame.

Buttons event listeners.

Also need small canvas texture for "hold-down" ring? no.

Code it.

One more check on the body texture orientation after rotation.y = β: text faces camera ✓.

Also rotating body mesh — the body mesh rotation.y = β — but the mesh is the cylinder — its rotation doesn't affect the rocket's total shape ✓.

Noise speckle color darker on concrete.

Let me write the sky shader fully:

```glsl
varying vec3 vDir;
void main() {
  vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
  vDir = normalize(position); // local direction (sphere centered at camera)
  gl_Position = projectionMatrix * mvPosition;
}
```
Wait — sky sphere centered on camera: modelViewMatrix applied to position (sphere vertices local) — vDir = normalize(position) ✓ (sphere centered at camera position, vertices at camera + local). ✓

fragment:
```glsl
varying vec3 vDir;
uniform float uAlt;
uniform vec3 uFogColor;
uniform vec3 uSunDir;
void main() {
  vec3 d = normalize(vDir);
  float a = clamp(uAlt / 100000.0, 0.0, 1.0);
  vec3 zen = vec3(0.18, 0.38, 0.78);
  zen = mix(zen, vec3(0.05, 0.11, 0.30), smoothstep(0.0, 0.38, a));
  zen = mix(zen, vec3(0.006, 0.009, 0.035), smoothstep(0.38, 0.75, a));
  zen = mix(zen, vec3(0.0, 0.0, 0.0), smoothstep(0.75, 1.0, a));
  float h = d.y;
  float t = pow(clamp(1.0 - h, 0.0, 1.0), 1.45);
  vec3 col = mix(zen, uFogColor, t);
  col = mix(col, uFogColor * 0.35, smoothstep(0.02, -0.10, h));
  float s = max(dot(d, uSunDir), 0.0);
  col += vec3(1.0, 0.97, 0.88) * pow(s, 2200.0) * 10.0;
  col += vec3(1.0, 0.88, 0.62) * pow(s, 90.0) * 0.45;
  col += vec3(0.6, 0.75, 1.0) * pow(max(dot(d, uSunDir),0.0)*0.5+0.5, ... ) // skip
  gl_FragColor = vec4(col, 1.0);
}
```
Good enough.

Stars: 6000, as planned.

Now write everything into the file. Also double check imports: THREE addons — EffectComposer, RenderPass, UnrealBloomPass, OutputPass.

Check that UnrealBloomPass constructor accepts (resolution, strength, radius, threshold). ✓

Let me also include a very subtle ambient light: AmbientLight(0xffffff, 0.15) to prevent pure black shadow sides, plus hemisphere ✓.

Now — writing the final file.

Regarding pad: pad boxes receiveShadow ✓, castShadow ✓.

Concrete pad top texture: set UV repeat: for boxes 18x2.5x48, texture repeat (1.5, 4)? Box face UV per-face: side faces 18x2.5 (x,y plane): texture repeat (1.5, 2.5?) — whatever, generic.

Also add thin dark strip on top of pad for tie-down? skip.

Launch mount: box (4,1,4) at pad top? Hold-down ring: cylinder radius 2.0, height 0.35 at pad top (under rocket): at (0, padTop+0.18, 0) color #333. Rocket nozzle tips at padTop → ring top at padTop+0.35 → overlaps nozzle bottoms at center? Ring at pad top, radius 2.0 — nozzles at ring 0..1.05 — the ring would sit under the nozzles (radius 2.0 > nozzle 1.05) — mostly under the rocket body ✓ looks like launch mount pedestal ✓.

Now write.

For buildings avoid vegetation/instanced tufts overlapping: fine regardless.

Also "low buildings around it" — add 1-2 low white "control tower-ish" small building with windows? Keep boxes + one slightly taller 30m.

Add a small "VAB"-like low hangar: box 90 x 18 x 45 rotated 10° at (-700, 0, 800) ✓ nice.

Add a tiny crane? skip.

OK final code writing.

Regarding `three/addons/utils/BufferGeometryUtils.js` — not needed.

Also make sure trail line is added to scene and geometry updates.

Also trail opacity — maybe reduce with altitude? Keep constant.

Also make the white trail drift slightly? "the contrail stays in the sky and drifts slowly" — the puffs drift with wind ✓ and the line stays ✓. Maybe drift line points slightly over age? Can't easily age points without storing age... The requirement: "the contrail stays in the sky and drifts slowly" — the puffs drifting slowly = satisfied? The line itself — drifting means moving? Real contrails persist and drift with wind. To drift: on each frame, nudge each trail point position by wind*dt*0.3? That's O(N)/frame — 12000*3 floats * small op/frame = fine (36k float ops... 72k multiplications — trivial). But mutation of trail points is fine (trail is just a data array). Drift slowly: wind*(0.4)*dt — over 10s, 0.4*10 = 4m — visible? barely — okay "drifts slowly" ✓. But careful: trail points pushed as world coords — drifting changes historical path — acceptable for this sim.

Hmm — but also puffs (the voluminous contrail) drift ✓.

Implement trail drift: iterate trail points, add (0.9*dt*0.35, 0.12*dt, 0.5*dt). Actually wind (1.5,0.35,0.8): add wind*dt*0.5*... keep small: (vx: 0.8, vy: 0.25, vz: 0.4)*dt.

That satisfies "drifts slowly" ✓.

Contrail puffs also drift ✓ (wind).

Okay — final write-out. Let me also compute: trail length cap — if > 9000: trail.splice(0, 2500) ✓ (keep same array ref).

One more consideration: trail line drawn through all points — at 10000+ points with 60fps update = 12000*3 floats copy — fine.

Also initial trail: at reset, trail empty; first step call pushes point ✓.

Now, code:

I'll write it now in full.

```ts
// ============ FALCON-9-LIKE LAUNCH SCENE ============
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

// ---------------- physics constants ----------------
const G0 = 9.81;
const R_EARTH = 6371000;
const M0 = 550000;
const M_DRY = 220000;
const BURN_TIME = 200;
const T_LIFTOFF = 1.3 * M0 * G0;
const PAD_TOP = 2.5;

// renderer
...
```

Let me consider font: use "system-ui, Arial" — canvas text uses Arial/Helvetica ✓ no external fonts ✓.

Write the whole thing.

Also — `THREE.CylinderGeometry` UVs — I don't need them (custom sky only).

The nose lathe: LatheGeometry(points, 32) — profile Vector2(x, y) with x≥0 (radius) ✓ points from y=0 (base) to y=H (tip) ✓.

Nose orientation: lathe axis along +y ✓ (points' y values = actual height ✓).

Now: engine section position: engine bay from y=2.2 to y=5.4 (h=3.2, center 3.8). Body cylinder: y from 5.4 to 55.2 → h=49.8, center 30.3. Interstage: y 55.2..58.2 → h=3, center 56.7. Nose: 58.2..70 → h=11.8, center 58.2 (+ lathe base at y=58.2). Nozzles: y 0..2.2.

Rocket total: nose tip 70 ✓.

Body mesh geometry: CylinderGeometry(1.85, 1.85, 49.8, 48, 1, false).

Markings texture on body cylinder ✓.

Interstage torus rings at y=55.3 and 57.9: TorusGeometry(1.88, 0.09, 8, 48) rotated x 90°.

Nose: use MeshStandardMaterial white.

Nose tip: small sphere cap at top? The lathe ends at r≈0 (rounded tip) ✓ add tiny antenna cylinder r=0.03 h=1.2 at top? Add tiny rod: cylinder radius 0.035, height 1.4 at y=70.2, gray. Cute detail ✓.

Plume geometry translation & scale in loop.

Core sprite at (0, -1.2, 0).

Engine light at (0, -3.5, 0).

Trail & puffs in world space.

HUD — write JS-created DOM.

Also: pre-create HTML strings with template literal — careful with backticks inside.

Let me now also double-check the camera shake doesn't fight the lerp — apply shake to the final camera.position after lerp, per-frame ephemeral (set camera position from lerp each frame, then add shake) ✓.

Camera look: maintain `lookTarget` vector (persistent) — lerp it toward desired look each frame; camera.lookAt(lookTarget) ✓.

Mode switching — also when reset, snap.

Now — one subtle physics thing: during liftoff at t=0, pitch=0, y=0 — but the rocket should not be at y=0 forever? T=1.3m0g net 0.3g → lifts off immediately at t=0 — fine (throttle starts). Good: "liftoff" happens right at t=0.

Hmm — real launch: engine ignition then liftoff ~ t=0 with hold-down. Fine.

Now, trail should probably not include the very first rest position? It includes (0, padTop, 0) — fine ✓.

One more: the HUD "T+" should show from sim.t ✓.

Let me also add distance check: camera near pad fov 58.

Also might set renderer.setClearColor fallback to sky color (in case sky sphere doesn't render — it always renders).

Let me write everything now. Also ensure no unused imports. In code, I'll use `THREE.DynamicDrawUsage`.

For the trail line, colors: 0xffffff.

Bloom on white line — line color 1.0 — below threshold 0.9? 1.0 > 0.9 slightly → slight bloom on trail — that's ok? Trail bloom might look nice (glowing). Hmm — it would make trail glow bright — reduce opacity 0.4 → ~0.4 brightness below threshold ✓.

Let me also handle the `speed` when t<10 — default 1 → at t=10 exactly: switch at t>=10 → 10 ✓.

Now, final check of the required __rocket API:
- reset(): time 0, rocket on pad, trail emptied (keep same array object), clears viewer's choice ✓
- step(dt): advance dt ✓
- state(): { t, alt, vel, acc, pitch, speed } ✓
- trail: array ✓ (empty at end)
- paused: boolean ✓

Also include buttons etc. Now write.

Let me carefully write the entire file text:

Also for color management: `renderer.outputColorSpace` default is SRGBColorSpace ✓ (don't touch).

Fog exp2 — set both near/far? FogExp2(density) ✓.

Let me now write the actual file. I'll keep code organized and moderately compact.

Also add subtle camera FOV widen... no.

Finally — think about the clouds spawn position: trench interior walls — spawn at (±? , 2.3, ±(18..24)) — pad halves at x ±(6..24) — trench z-range ±24. Spawn z in ±(17..25), x in [-4,4]. vy = 1.2..3, zVel = ±(9..22) m/s, xVel = ±2.5, scale start 6-12, grow to 46-72, life 11-16s, opacity0 0.5.

Update: pos += (vx,vy,vz)*dt; vy += 0.5*dt (cap 6.5); scale t-eased; wind: vx += (1.6 - vx)*0.08*dt? Ambient wind approach: vx = vx + (1.5 - vx)*0.1*dt; vz similar. opacity fade with t01.

Also cap active cloud count: spawn respecting pool: find next inactive slot.

Puffs: spawn at rocket world pos (slightly below), scale 2.5, grow 12m over 6s, opacity 0.3, life 6s, drift with wind 0.3*wind.

Also — "contrail stays in the sky and drifts slowly": trail line drifting ✓ + puffs ✓.

OK writing final code now for real.

Additional check — the sky mesh: `new THREE.SphereGeometry(8e6, 32, 16)` — with camera far 2.2e7 ✓.

Stars positions: radius 7.2e6.

Sun uniform for sky: sunDir.

Let me be precise with sky shader string.

Also bloom threshold: 0.9; strength 0.5; radius 0.6.

Alright, code:

```ts
function makeNoiseCanvas(...)
```

Let me write it. (Also ensure I don't exceed reasonable length but complete.)

One more idea for realism: the launch pad fence/personnel? skip.

Also include an "approach legs"?? no.

Write the file.

Note — the `trail` array must be created before rocketObj defined ✓.

Also — hmm, one more requirement detail: "step(dt): advances the simulated time by dt seconds (any dt; use substeps inside)" ✓.

"state(): { t, alt (m), vel (m/s), acc (net vertical acceleration, m/s^2), pitch (rad), speed }"

Note naming: `speed` — this is the time scale per the speed section ✓.

Write HUD display accordingly: T+ time, altitude in km, velocity — show:
```
T+ 00:00 · ALT 0.0 km · VEL 0.00 km/s · ACC +2.9 m/s²
```
Two rows maybe.

Now write the final file.

const speedButtons: x1/x10/x30.

Also need `viewerSpeed` module var, `currentSpeed()`.

Now write the HTML/CSS via JS DOM.

Also careful — TS strict: no unused imports (make sure all imports used: THREE, EffectComposer, RenderPass, UnrealBloomPass, OutputPass ✓).

Now writing the actual file text. I'll be careful about correctness of Three.js APIs.

PointLight(color, intensity, distance, decay) ✓.

SpriteMaterial({ map, color, transparent, opacity, blending, depthWrite, fog }) — SpriteMaterial accepts fog ✓.

InstancedMesh setColorAt then instanceColor.needsUpdate ✓.

TorusGeometry(radius, tube, radialSeg, tubularSeg) ✓.

LatheGeometry(points: Vector2[], segments) ✓.

Now write. Also, rocket plume geometry: CylinderGeometry(1.0, 2.6, 1, 24, 12, true) — radiusTop=1.0, radiusBottom=2.6 ✓ (top toward rocket). After geometry.translate(0, -0.5, 0): occupies y ∈ [-1, 0] ✓. Scale y = plumeLen: occupies [-plumeLen, 0] ✓ top at nozzle ✓.

But hmm — the plume top radius 1.0 vs nozzle exit radius ~0.72*? nozzles at ring 1.05 with bottom radius 0.72 → plume top radius 1.0 seems right (spans nozzles).

Shader varying vUv: uv.y = 1 at top ✓ (cylinder). In shader: use `vUv.y` as t (1 top 0 bottom) ✓.

Beams/bands: band = smoothstep(0.55, 0.9, t) * (0.5+0.5*sin((1-t)*46.0 - uTime*28)) — stronger near top ✓.

Plume alpha at rest: uAlpha 0.85; with flicker.

Also plume should extend INTO the trench at rest: plumeLen at alt=0: 14m ✓ (pad top 2.5 → plume bottom at 2.5-14 = -11.5 below ground plane — inside trench region (dark) ✓ hidden-ish, light spills out ✓).

OK — code:

Also let me remember to update engine light intensity + plume visible vs burn state each frame.

Let me now also write updateSkyAndFog(alt).

Time:

```js
function fmtT(t) {
  const m = Math.floor(t / 60), s = t - m*60;
  return `${String(m).padStart(2,'0')}:${s < 10 ? '0' : ''}${s.toFixed(1)}`;
}
```

Now — the final full code:

Let me also double check the physics `getCurrentSpeed` behavior when reset: viewerSpeed = null → default (t<10 → 1) ✓.

Now, one thing about the physics when rocket goes above ~80km... nothing special ✓.

Stars: points material — need `fog: false`? PointsMaterial fog default true — with sky at radius 7.2e6, fog density 0.00016*7.2e6 → fully fogged ✗!! Must set fog: false on stars material!! Also sky ShaderMaterial: no fog ✓. PointsMaterial: set fog: false ✓ important. Earth sphere with fog: at 6.4e6 distances fog density 1.6e-4 → (0.00016*6.4e6) = 1024 → e^-1048576?? — wait factor = 1 - exp(-(d*density)²)? No: FogExp2 factor = 1.0 - exp(-fogDensity*fogDensity*fogDepth*fogDepth) = 1 - exp(-(0.00016*6.4e6)^2) = 1 - exp(-(1024)^2) = 1 ✓ fully fog colored at low alt — hmm that makes earth sphere fully fog-colored at low alt — but at low alt the sphere is 6.4e6 away, yes — should be fog colored ✓ fine. At high alt density 3e-6: 1 - exp(-(3e-6*6.4e6)^2) = 1 - exp(-(19.2)^2)≈1?? wait: density*depth = 3e-6*6.4e6 = 19.2; squared = 368; → factor ≈ 1 → earth fully fog colored at high altitude ✗✗ BAD. The fog formula is (density * depth)^2. Exp2 with tiny density over huge depth still saturates. At high altitude we need density ≈ 1/(depth*1.5) ≈ 1/(1.5*6.4e6) ≈ 1e-7. Map density so that at 100km: density = 8e-8? At 100km distance to earth: factor = 1-exp(-(8e-8*6.4e6)^2)... wait depth IS that distance ~1e5?? Earth sphere surface distance from camera at 100km alt ≈ sqrt((R+h)^2 - ...) ~ 1e5m toward below; toward horizon further. Let me just compute fog density to make ground at distance D = 1.5e5 slightly hazed: target factor ~0.15: (density*D)^2 = 0.15 → density*D = 0.387 → density = 0.387/1.5e5 = 2.6e-6?? That seems too high vs my earlier estimate... Let me recompute low-alt: want ground at 3km slightly hazed (factor 0.2): density*3000 = sqrt(0.2) = 0.447 → density = 1.5e-4 ✓.

So density climate map:
- low (0m): 1.5e-4
- 50km: density ~3e-5 (ground at 50km: factor = 1-exp(-(3e-5*5e4)^2)=1-exp(-2.25)=0.89 ✗ too hazy!)

Hmm at 50km alt, ground at 50km distance should be moderately hazed, ~0.3-0.5. factor 0.4 → (density*50000)^2 = 0.4*exp(0.4-1)?? Let me: factor = 1 - exp(-x²) → x = sqrt(-ln(1-factor)). factor=0.4 → x = sqrt(0.51) = 0.71 → density = 0.71/50000 = 1.4e-5. At 100km: factor 0.35 → x = sqrt(0.43) = 0.66 → density = 0.66/1e5 = 6.6e-6. And Earth horizon at 100km — distances to horizon 1.1e6: factor with density 6.6e-6: (6.6e-6*1.1e6) = 7.3 → factor = 1 - exp(-53) ≈ 1 → horizon silhouette fully fog colored — at 100km the horizon should be blue-ish bright haze ✓ that's actually correct-ish (atmosphere haze at horizon) ✓.

So: density = lerp: at alt=0: 1.5e-4; alt=30000: 1.4e-5; alt=100000: 6.6e-6. Piecewise smooth:
```
d = clamp(alt / 100000, 0, 1)
density = 1.5e-4 * exp(-d * 4.0)? At d=0.3: 1.5e-4*exp(-1.2)=1.5e-4*0.30=4.5e-5 — meh.
```
Try: density = 1.5e-4 * Math.exp(-Math.pow(alt/35000, 1.15)) — at alt 35km: 1.5e-4*exp(-1)=5.5e-5?? want ~1.4e-5 at 50km. Try density = 1.5e-4 * exp(-alt/12000) — at 30km: 1.5e-4*exp(-2.5) = 1.2e-5 ✓; at 100km: 1.5e-4*exp(-8.3)=1.5e-4*2.5e-4=3.7e-8 → factor at 100km = 1-exp(-(3.7e-8*1e5)^2)= 1-exp(-0.0014)=0.0014 → barely any haze ✗.

Use piecewise linear between known anchors: (0, 1.5e-4), (30000, 1.4e-5), (70000, 7e-6), (100000, 5e-6)? Actually at 100km, I want the ground disk (radius below) and horizon slightly hazy. factor at 100km distance with density 5e-6: (5e-6*1e5)=0.5 → 1-exp(-0.25)=0.22 ✓ nice.

Anchors: lerp over piecewise:
```
const anchors = [[0,1.5e-4],[30000,1.5e-5],[70000,7e-6],[120000,5e-6]]
```
Use linear interpolation between anchors. ✓ simple.

Sky fog color: lerp from 0xd7e4ee to 0x0b1220 (dark) by alt/100km ✓.

Hmm — but at high altitude the sky horizon should be dark blue-ish not near-black: lerp to 0x131c30 at 100km. And zenith black. ✓ ok.

And the sky shader's uFogColor synced from fog color ✓.

Stars: fade in 70-100km ✓.

I think we're set. Write the file!

One more consideration: THREE.Sprite with a large scale gets tiny? Sprite scale in world units ✓.

Cloud sprite size 60m — camera at 100m → huge ✓ but that's the design (billowing).

Note — sprites overlapping in depth with depthWrite false — sorted by sprite renderOrder; SpriteMaterial opacity — three.js sorts transparent sprites by distance ✓ fine.

Cloud at 100m distance with scale 60m — camera looking up — bright white ✓.

Now let me write the full code text carefully.

```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const g0 = 9.81, R_EARTH = 6371000;
const M0 = 550000, M_DRY = 220000, BURN_TIME = 200;
const T_LIFTOFF = 1.3 * M0 * g0;
const PAD_TOP = 2.5;

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.02;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xd7e4ee, 1.5e-4);

const camera = new THREE.PerspectiveCamera(58, window.innerWidth / window.innerHeight, 0.5, 2.2e7);
const CAM_PAD_POS = new THREE.Vector3(30, 3.0, 62);
camera.position.copy(CAM_PAD_POS);

const sunDir = new THREE.Vector3(0.55, 0.72, 0.42).normalize();
...
```

Then all subsystems. Then physics vars, rocketObj, HUD, loop.

Let me also double-check: shadow camera up vector default — light at position lookAt target(0,0,0) — shadow camera y axis aligned — fine.

Now the code — final. I'll write it out and double check syntax as I go.

Regarding physics, altitude at 150s might be ~150km+ — the earth sphere & sky are far enough ✓.

Contrail line from trail points — will be drawn with fog ✓.

Camera far 2.2e7 — the sky sphere radius 8e6 centered on camera ✓ within far ✓.

Let me also double check CylinderGeometry normals/UVs ✓ default.

Rocket body texture repeat: CylinderGeometry wraps texture u 0..1 around ✓ no repeat needed.

Let me now write it all out. I'll now write the entire final code, being careful and complete. (Long but okay.)

While writing the canvas drawing: 'FALCON 9' font — '800 158px Arial, sans-serif'. Rotated text at translate(1024, 1150) rotate(-π/2) fillText('FALCON 9', 0, 0) with textAlign 'center' → text spans vertically from y=1150-(w/2)... let me estimate width: 8 chars × ~95px = 760px → spans canvas y from 1150-380=770 to 1150+380=1530 (in drawn direction... after rotate(-90°): drawn text along rotated x from -380..+380 → mapped to canvas y from 1150-380? hmm earlier analysis: rotation -π/2 maps (x,y)→(y, -x). fillText at (0,0), text baseline along rotated x: text drawn from (0,0) extending +x direction → maps to -y (canvas up). textAlign center → text extends from -w/2 to +w/2 along rotated x → maps to y = 1150 ± w/2 in canvas coords: canvas y = 1150 - (x_text), x_text ∈ [-380, 380] → canvas y ∈ [770, 1530] ✓. So text runs from canvas y 770 (top) to 1530 (bottom)... wait canvas y smaller = higher up. Text runs y 770→1530 downward ✓ and letters rotated so they read bottom-to-top ✓ good.

Flag at (1024, 430): 140px x 100px → y 380..480, above text start 770? There's a gap 480..770 — hmm flag should be above the text (toward nose, which is canvas top = v=1?). Wait — canvas y=0 corresponds to v=1 (cylinder top). Text at canvas y 770..1530 (i.e., v from 0.62 to 0.25) — mid-body ✓. Flag at y 380..480 (v 0.79..0.83) — above text ✓ near top — good (real Falcon flag is upper body ✓).

Bottom band at canvas y > 0.88*2048=1798 — dark band near base ✓ matches dark band at body bottom.

The secondary panel at u=0 (canvas px 0 and 2048): flag small (100x70) at (2048, 620) drawn twice at x=0 and x=2048 (clip draw to half) — I'll just draw the same flag centered at x=0 (will clip left half) and at x=2048 (clip right half) — full flag appears across the seam ✓. Text "FALCON 9" smaller (font 110) centered at x=0 and x=2048 — drawn clipped both sides = readable across seam? The text would split across the wrap: at px 0/2048 edge — letters near seam get split across the seam — at the seam line (u=0, +z face... after rotation β the u=0 face points away from pad camera (facing (sinφ', cosφ') opposite) — during chase the camera faces the u=0 side (approx): text split across the seam... ugh.

Alternative: put the secondary panel at u=0.25? faces (sin(π/2),cos(π/2)) = (1, 0) → +x — faces +x direction (right of pad) — hmm.

You know what — skip the secondary panel. One branding panel on the camera-facing side; from behind it's a clean white rocket with bands/interstage/engine bay — like a back view ✓ fine.

Also give the rocket a slight roll? no.

One more — the interstage darker band: "a darker band" — ✓ interstage dark gray + torus rings.

Now write!

Also for the plume: at rest it hangs 14m into trench — but the trench is 2.5m deep + ground plane at 0... trench interior dark box covers y 0..2.5 (11.5 x 2.55 x 46). Plume from 2.5 down 14 → through trench interior box (which is solid dark) — plume (additive, depthWrite false) will render through the trench box?? Additive blending with depthTest true: plume fragments behind trench box geometry get occluded ✓ (depthTest). Plume visible in the gap opening ✓ — hmm the trench box spans the gap; plume inside the box is invisible (box renders... box color dark; plume behind it hidden ✓) → at rest, flame hidden inside trench box with the core sprite + light spilling out — realistic ✓. But we want visible flame at liftoff — as the rocket rises ≥ 10m, plume fully visible ✓. During initial rumble (t≈0-2s, alt < 5m), plume hidden in trench — real photos show the flame duct glow — the engine light + core sprite (positioned at (0,-1.2,0) — inside trench box → hidden? Core sprite depthTest — sprite at y=1.3 (padTop 2.5 + -1.2 = 1.3) inside the trench box region — occlusion by the box from camera at 60° elevation... camera at (30,3,62) looking at (0,35,0) — trench box occludes the interior from that angle? The camera looks DOWN at the trench? No — camera y=3, trench at 2.5 — camera slightly above, looking UP at rocket; trench interior partially visible ✓ plume/core light visible ✓ good enough.

Also add a trench glow sprite: a big soft bright sprite at the trench mouth (y=2.6, scale 18m) visible during burn — additive — lights pad visually ✓ nice at liftoff. Do it — small effort, big effect: sprite at rocket position + 0, 0.05? Parent to scene, position (simX, PAD_TOP + 0.1, simZ), scale ~16 + flicker. Opacity 0.65 flicker. Actually parent it to the rocket group at (0, 0.2, 0)? Then it moves with rocket — at liftoff it should stay at pad — parent to scene, fixed at (0, 2.6, 0), only visible during burn & alt < 40m. ✓ 

Also the engine PointLight — parent to rocket ✓.

Ok — finally writing. Let me produce the complete file. I need to be careful it compiles — go slowly through each part.

Let me also define smoothstep JS helper.

Physics — sim vars module scope:

```ts
let simT = 0, simX = 0, simY = 0, simZ = 0, simVx = 0, simVy = 0, lastAcc = 0;
let viewerSpeed: 1 | 10 | 30 | null = null;
const trail: { x: number; y: number; z: number }[] = [];

function currentSpeed(): number { return viewerSpeed ?? (simT < 10 ? 1 : 10); }

function resetSim() {
  simT = 0; simX = 0; simY = 0; simZ = 0; simVx = 0; simVy = 0; lastAcc = 0;
  trail.length = 0;
  viewerSpeed = null;
}
function stepSim(dt: number) {
  let remaining = dt;
  while (remaining > 1e-9) {
    const h = Math.min(remaining, 0.02);
    const m = M0 + (M_DRY - M0) * Math.min(1, simT / BURN_TIME);
    const T = simT < BURN_TIME ? Math.min(T_LIFTOFF, 3 * m * g0) : 0;
    const pitch = pitchAt(simT);
    const alt = Math.max(simY, 0);
    const g = g0 * Math.pow(R_EARTH / (R_EARTH + alt), 2);
    const d = Math.sqrt(simX * simX + (R_EARTH + simY) * (R_EARTH + simY) + simZ * simZ);
    const ax = (T / m) * Math.sin(pitch) + g * (-simX / d);
    const ay = (T / m) * Math.cos(pitch) + g * (-(R_EARTH + simY) / d);
    simVx += ax * h;
    simVy += ay * h;
    simX += simVx * h;
    simY += simVy * h;
    if (simY < 0) { simY = 0; if (simVy < 0) simVy = 0; }
    simT += h;
    remaining -= h;
    lastAcc = ay;
  }
  trail.push({ x: simX, y: PAD_TOP + simY, z: simZ });
  if (trail.length > 9000) trail.splice(0, 2500);
}
function stateOf() {
  return { t: simT, alt: simY, vel: Math.hypot(simVx, simVy), acc: lastAcc, pitch: pitchAt(simT), speed: currentSpeed() };
}
```

Note: lastAcc should update only while stepping ✓ (still last value when paused ✓).

Now scene construction. I'll write it linearly in the file.

Let me write the canvases:

```ts
function makeCanvas(w: number, h: number): [HTMLCanvasElement, CanvasRenderingContext2D] {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const x = c.getContext('2d')!;
  return [c, x];
}
```

Body texture:

```ts
function makeBodyTexture(): THREE.CanvasTexture {
  const [c, x] = makeCanvas(2048, 2048);
  x.fillStyle = '#f2f3f5'; x.fillRect(0, 0, 2048, 2048);
  // vertical seams
  x.strokeStyle = 'rgba(110,116,128,0.18)'; x.lineWidth = 3;
  for (let i = 0; i < 12; i++) {
    const px = (i / 12) * 2048;
    x.beginPath(); x.moveTo(px, 0); x.lineTo(px, 2048); x.stroke();
  }
  // horizontal seams
  x.strokeStyle = 'rgba(110,116,128,0.12)'; x.lineWidth = 2;
  for (let i = 1; i < 10; i++) {
    const py = (i / 10) * 2048;
    x.beginPath(); x.moveTo(0, py); x.lineTo(2048, py); x.stroke();
  }
  // subtle shading gradient for curvature? skip
  // flag
  const cx = 1024, fy = 400, fw = 150, fh = 110;
  drawFlag(x, cx - fw / 2, fy, fw, fh);
  // text
  x.save();
  x.translate(cx, 1400);
  x.rotate(-Math.PI / 2);
  x.fillStyle = '#191b20';
  x.font = '800 150px Arial, Helvetica, sans-serif';
  x.textAlign = 'center'; x.textBaseline = 'middle';
  x.fillText('FALCON 9', 0, 0);
  x.restore();
  // small caption
  x.save();
  x.translate(cx, 1560); x.rotate(-Math.PI / 2);
  x.fillStyle = '#4a4f58'; x.font = '600 40px Arial, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle';
  x.fillText('CAPE CANAVERAL', 0, 0);
  x.restore();
  // bottom band
  const grad = x.createLinearGradient(0, 1900, 0, 2048);
  grad.addColorStop(0, 'rgba(20,22,26,0)'); grad.addColorStop(1, 'rgba(20,22,26,0.85)');
  x.fillStyle = grad; x.fillRect(0, 1900, 2048, 148);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function drawFlag(x: CanvasRenderingContext2D, fx: number, fy: number, fw: number, fh: number) {
  for (let i = 0; i < 7; i++) {
    x.fillStyle = i % 2 === 0 ? '#c43a3a' : '#f5f2ec';
    x.fillRect(fx, fy + (i / 7) * fh, fw, fh / 7 + 1);
  }
  x.fillStyle = '#1d3557';
  x.fillRect(fx, fy, fw * 0.45, fh * 0.55);
  x.fillStyle = '#f5f2ec';
  for (let r = 0; r < 3; r++) for (let col = 0; col < 4; col++) {
    x.beginPath();
    x.arc(fx + fw * 0.08 + col * fw * 0.11, fy + fh * 0.10 + r * fh * 0.17, Math.max(fw * 0.02, 2.5), 0, Math.PI * 2);
    x.fill();
  }
}
```

Text 'FALCON 9' rotated: translate(cx,1400), rotate(-π/2) → text along canvas y: earlier computed spans canvas y 1400±380 → 1020..1780. Hmm 1020..1780 spans half the body — good. Flag at y 400 (upper body ✓ since canvas y small = higher on rocket... wait canvas y small → v≈1 → cylinder top → upper body ✓).

Wait — Flag at canvas y 400 might collide with text (text starts y 1020) ✓ gap fine.

Land texture:

```ts
function makeLandTexture(): THREE.CanvasTexture {
  const [c, x] = makeCanvas(2048, 2048);
  x.fillStyle = '#5d6f38'; x.fillRect(0, 0, 2048, 2048);
  // patches
  const patchColors = ['#687b40', '#4d6130', '#77804b', '#6f6a45', '#55683c'];
  for (let i = 0; i < 420; i++) {
    const px = Math.random() * 2048, py = Math.random() * 2048;
    const rx = 30 + Math.random() * 200, ry = 20 + Math.random() * 130;
    x.fillStyle = patchColors[(Math.random() * patchColors.length) | 0];
    x.globalAlpha = 0.25 + Math.random() * 0.3;
    x.beginPath(); x.ellipse(px, py, rx, ry, Math.random() * Math.PI, 0, Math.PI * 2); x.fill();
  }
  x.globalAlpha = 1;
  // speckle
  for (let i = 0; i < 6000; i++) {
    const px = Math.random() * 2048, py = Math.random() * 2048;
    x.fillStyle = Math.random() < 0.5 ? 'rgba(40,52,26,0.25)' : 'rgba(140,150,110,0.22)';
    x.fillRect(px, py, 2.5, 2.5);
  }
  // apron
  x.fillStyle = '#76736c';
  const apronX = 1024 - 12, apronY = 214 - 24; // hmm compute
  ...
  // roads
  ...
}
```

Apron in canvas: world x ∈ [-110, 110] → px: (worldX+12000)/24000*2048: x=-110 → (11890/24000)*2048 = 1013.5; x=+110 → 1034.5 (22px wide). world z ∈ [-110,110] → py = (z+1400)/13400*2048: z=-110 → 1278? wait: (-110+1400)/13400*2048 = 1290/13400*2048 = 197.5; z=110 → (1510)/13400*2048 = 230.6 → height 33px ✓.

Roads:
road along x at world z = 250: py = (1650/13400)*2048 = 252.3; width 30m → 30/13400*2048 = 4.6px → fillRect(0, py-2, 2048, 4-5px).
Also center dash line: fillRect(0, py, 2048, 1px) with lighter color — 1px dense line — at 11.7m/px looks like solid dashed? Just draw a 1px light center.
road along x at world z = -620: py = (780/13400)*2048 = 119.
road along z at world x = 330: px = (12330/24000)*2048 = 1050; width 26m → 26/24000*2048 = 2.2px; fillRect(px-1, 0, 2.2, 2048) — just fill from z=+? hmm road runs full length — fillRect(px-1, 0, 2.2, 2048) — fine.

Wait — do roads line up with 3D? 3D buildings placed along roads roughly ✓.

Concrete texture:

```ts
function makeConcreteTexture(): THREE.CanvasTexture {
  const [c, x] = makeCanvas(256, 256);
  x.fillStyle = '#a8a49b'; x.fillRect(0,0,256,256);
  for (let i = 0; i < 1500; i++) {
    x.fillStyle = Math.random() < 0.5 ? 'rgba(60,60,60,0.06)' : 'rgba(255,255,255,0.06)';
    x.fillRect(Math.random()*256, Math.random()*256, 2, 2);
  }
  x.strokeStyle = 'rgba(50,50,52,0.35)'; x.lineWidth = 2;
  x.strokeRect(0, 0, 256, 256);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = SRGB; t.anisotropy = 4; return t;
}
```

Earth texture:

```ts
function makeEarthTexture(): THREE.CanvasTexture {
  const [c, x] = makeCanvas(1024, 256);
  x.fillStyle = '#2b5a76'; x.fillRect(0,0,1024,256);
  const cols = ['#3f6034', '#4a6a3c', '#7a6a45', '#2f5230'];
  for (let i = 0; i < 160; i++) {
    x.fillStyle = cols[(Math.random()*cols.length)|0];
    x.globalAlpha = 0.55;
    const px = Math.random()*1024, py = Math.random()*256, rx = 8+Math.random()*42, ry = 5+Math.random()*22;
    x.beginPath(); x.ellipse(px, py, rx, ry, 0, 0, Math.PI*2); x.fill();
  }
  x.globalAlpha = 1;
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
```

Soft sprite texture:

```ts
function makeSoftTexture(size: number, inner = 'rgba(255,255,255,1)', mid = 'rgba(255,255,255,0.5)', outer = 'rgba(255,255,255,0)'): THREE.CanvasTexture {
  const [c, x] = makeCanvas(size, size);
  const g = x.createRadialGradient(size/2, size/2, 0, size/2, size/2, size/2);
  g.addColorStop(0, inner);
  g.addColorStop(0.4, mid);
  g.addColorStop(1, outer);
  x.fillStyle = g; x.fillRect(0, 0, size, size);
  const t = new THREE.CanvasTexture(c);
  return t;
}
```

Flame core texture: brighter core with hot center: stops: 0 'rgba(255,255,250,1)', 0.25 'rgba(255,236,180,0.9)', 0.6 'rgba(255,150,60,0.45)', 1 transparent ✓.

Star texture: 32px soft circle.

Now scene assembly code... Let me now write everything. I need to stop planning and write the code. I'll produce the file in the final answer. Let me carefully compose it, keeping correct Three.js APIs and TS types.

Additional: state() object literal — allocate fresh each call ✓ fine.

HUD DOM:

```ts
const hud = document.createElement('div'); hud.id = 'hud';
hud.innerHTML = `
  <div class="title">FALCON&nbsp;9 · CAPE CANAVERAL</div>
  <div class="row">T+ <b id="hudT">00:00.0</b></div>
  <div class="row">ALT <b id="hudAlt">0.0</b> km</div>
  <div class="row">VEL <b id="hudVel">0.00</b> km/s</div>
  <div class="row">ACC <b id="hudAcc">+0.0</b> m/s² · PITCH <b id="hudPitch">0.0°</b></div>
  <div class="row">SPEED <b id="hudSpd">×1</b><span id="hudPaused" class="badge" style="display:none">PAUSED</span></div>
  <div class="btns">
    <button id="b1">×1</button><button id="b10">×10</button><button id="b30">×30</button>
    <button id="bPause">Pause</button><button id="bReset">Reset</button>
  </div>
  <div class="hint">keys 1 / 2 / 3 → speed · space → pause · R → reset</div>
`;
document.body.appendChild(hud);
```

CSS strings — careful to not include characters that break template literals — fine.

Title div top-right:
```js
const title = document.createElement('div'); title.id = 'title';
title.textContent = 'FALCON 9 · FLORIDA COAST — ASCENT SIMULATION';
document.body.appendChild(title);
```
Hmm avoid duplicating title vs HUD title — keep HUD title, skip separate. Add vignette div.

CSS vignette:
```css
#vignette { position: fixed; inset: 0; pointer-events: none; background: radial-gradient(ellipse at center, transparent 58%, rgba(2,4,12,0.38) 100%); z-index: 5; }
```

Buttons handlers:
```js
function setViewerSpeed(v) { viewerSpeed = v; refreshButtons(); }
b1.onclick = () => setViewerSpeed(1); ...
bPause.onclick = togglePause; bReset.onclick = () => rocketObj.reset();
b... blur after click: (document.activeElement as HTMLElement)?.blur();
```

refreshButtons: toggle .active on the three speed buttons.

Keys:
```js
window.addEventListener('keydown', (e) => {
  if (e.code === 'Digit1' || e.key === '1') setViewerSpeed(1);
  else if (e.key === '2') setViewerSpeed(10);
  else if (e.key === '3') setViewerSpeed(30);
  else if (e.code === 'Space') { e.preventDefault(); rocketObj.paused = !rocketObj.paused; refreshButtons(); }
  else if (e.key === 'r' || e.key === 'R') rocketObj.reset();
});
```

Pause button label toggle: 'Pause'/'Resume'.

Now rocketObj:

```ts
const rocketObj = {
  trail,
  paused: false,
  reset() {
    resetSim();
    clearClouds(); clearPuffs();
    snapCameraToPad();
    refreshButtons();
    trailLineDrawRange(0);
  },
  step(dt: number) {
    stepSim(dt);
  },
  state() { return stateOf(); },
};
(window as any).__rocket = rocketObj;
```

Hmm — `reset` should also clear puffs/clouds and the trail line drawRange — trail line update happens each frame from trail array ✓ just needs drawRange update — handled in frame update ✓. Keep reset simple: resetSim(); clearClouds(); clearPuffs(); snapCamera();

refreshButtons needs viewerSpeed — after reset viewerSpeed=null → button active classes cleared ✓.

Cloud clearing: loop pool set active=false, visible=false.

puffs same.

snapCamera: cameraMode='pad'; camera.position.copy(CAM_PAD_POS); lookTarget.set(0, PAD_TOP+32, 0); camera.lookAt(lookTarget).

Also trail line setDrawRange handled in frame.

Now the per-frame visual update:

```ts
function updateRocket(st, dt) — hmm integrate into main loop function.
```

Main loop body:

```ts
const clock = new THREE.Clock();
let elapsed = 0;
renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  elapsed += dt;
  const st = rocketObj.state();
  if (!rocketObj.paused) {
    rocketObj.step(dt * currentSpeed());
  }
  // re-read state after step
  const s = rocketObj.state();
  // rocket body
  const rocketPos = new THREE.Vector3(simX, PAD_TOP + simY, simZ);
  rocketGroup.position.copy(rocketPos);
  rocketGroup.rotation.z = -s.pitch;
  // plume etc.
  const burnActive = simT < BURN_TIME;
  plume.visible = burnActive;
  if (burnActive) {
    const alt = Math.max(simY, 0);
    plumeLen = 14 + Math.min(alt, 100000) * 0.0014;
    plumeWid = 1 + Math.min(alt, 100000) * 0.0009;
    plume.scale.set(plumeWid, plumeLen, plumeWid);
    plumeMat.uniforms.uTime.value = elapsed;
    plumeMat.uniforms.uFlicker.value = 0.8 + 0.2 * Math.sin(elapsed * 73.0) + Math.random() * 0.15;
    plumeMat.uniforms.uAlpha.value = 0.95;
    plumeMat.uniforms.uBands.value = Math.max(0, 1 - alt / 35000);
  }
  coreSprite.visible = burnActive;
  if (burnActive) {
    const flick = 0.75 + Math.random() * 0.35;
    coreSprite.material.opacity = 0.85 * flick;
    coreSprite.scale.setScalar((6.5 + 1.8 * Math.sin(elapsed * 51)) * (1 + Math.random() * 0.15));
  }
  engineLight.visible = burnActive;
  if (burnActive) engineLight.intensity = 9000 + Math.sin(elapsed * 61.0) * 2500 + Math.random() * 3500;
  trenchGlow.visible = burnActive && simY < 60;
  if (trenchGlow.visible) {
    trenchGlow.material.opacity = 0.5 + Math.random() * 0.25;
    const sc = 15 + Math.random() * 5; trenchGlow.scale.set(sc, sc, 1);
  }
  // clouds spawn (when not paused)
  if (!rocketObj.paused) spawnClouds(dt, simY);
  updateClouds(dt);
  if (!rocketObj.paused) spawnPuffs(dt, s);
  updatePuffs(dt);
  // trail drift + line
  driftTrail(dt);
  updateTrailLine();
  // sky & fog
  updateSkyAndFog(simY + PAD_TOP);
  // camera
  updateCamera(s, dt, rocketPos);
  // stars
  starMat.opacity = THREE.MathUtils.smoothstep(simY + PAD_TOP, 70000, 100000) * 0.95;
  // hud
  updateHUD(s);
  composer.render();
  // first frame ready
  if (!readySet) { readySet = true; (window as any).__ready = true; }
});
```

Wait: rocket rotation.z = -pitch: verify — rocket local +y should tilt toward +x by pitch: earlier derived rotation.z = -p gives local (0,1,0) → (sin p, cos p, 0)? Rotation by θ about z: (x', y') = (x cosθ - y sinθ, x sinθ + y cosθ). Local (0,1,0) with θ=-p: x' = -sin(-p)*1? x' = 0*cos(-p) - 1*sin(-p) = sin(p) ✓; y' = 0*sin(-p) + 1*cos(-p) = cos(p) ✓. So rotation.z = -pitch ✓.

Plume is child of rocketGroup ✓ follows.

Engine light is child of rocketGroup ✓ — at high altitude it's far from ground, negligible effect — fine.

trenchGlow — child of scene (at pad) ✓ — must NOT move with rocket ✓.

Clouds — world space ✓.

Trail — world ✓.

Camera — updateCamera(s, dt, rocketPos):

```ts
function updateCamera(s, dt, rocketPos) {
  const alt = simY;
  cameraMode = alt > 130 ? 'chase' : 'pad'; // alt never decreases so one-way ✓ (simY never decreases below... actually y clamped ≥0; once above 130 stays ✓)
  ...
}
```
Hmm — reset() sets simY=0 → cameraMode back to pad ✓ via alt<=130 ✓. No explicit reset needed for mode — just snap on reset ✓.

desired:
```ts
if (cameraMode === 'pad') {
  desiredPos.copy(CAM_PAD_POS);
  desiredLook.set(rocketPos.x, rocketPos.y + 30, rocketPos.z);
  // shake
  const shake = 0.5 * (1 - clamp(alt / 160, 0, 1)) * (burnActive? 1 : 0.35);
  desiredPos.x += (Math.random()-0.5)*shake;
  desiredPos.y += (Math.random()-0.5)*shake*0.7;
  desiredPos.z += (Math.random()-0.5)*shake;
} else {
  const vel = new THREE.Vector3(simVx, simVy, 0);
  const speed = vel.length();
  const velDir = speed > 0.5 ? vel.normalize() : new THREE.Vector3(0, 1, 0);
  const up = new THREE.Vector3(0, 1, 0);
  const side = new THREE.Vector3(0, 0, 1); // world perp (lateral)
  const dist = 42 + Math.min(alt * 0.004, 26);
  desiredPos.copy(rocketPos).addScaledVector(velDir, -dist).addScaledVector(side, 15).addScaledVector(up, 5);
  desiredLook.copy(rocketPos).addScaledVector(velDir, 18);
  const shake = 0.10 * clamp(1 - alt / 900, 0, 1);
  desiredPos.y += (Math.random()-0.5)*shake;
  ...
}
const k = 1 - Math.exp(-dt * 2.4);
camera.position.lerp(desiredPos, k);
lookTarget.lerp(desiredLook, k);
camera.lookAt(lookTarget);
camera.up.set(0,1,0);
```

In pad mode, camera static pos lerped — desiredPos == CAM_PAD_POS (+shake) — lerp with shake on desiredPos each frame → jittery lerp ✓ shake effect ✓.

Also clamp desiredPos.y >= 0.8 (don't go below ground). ✓

updateSkyAndFog(alt):
```ts
const h = Math.max(alt, 0);
(skyMat.uniforms.uAlt as {value:number}).value = h;
// fog
const d = Math.min(h / 100000, 1);
scene.fog!.density = lerpAnchors(h);
fogColor.lerpColors(fogLow, fogHigh, THREE.MathUtils.smoothstep(h, 0, 100000)); // smoothstep signature: smoothstep(x, min, max) ✓
scene.fog!.color.copy(fogColor);
skyMat.uniforms.uFogColor.value = ... // Color instance shared? assign .value = fogColor? uFogColor is { value: THREE.Color } — set skyMat.uniforms.uFogColor.value.copy(fogColor) — but value is a Color — need initial Color object ✓.
```
skyMat.uniforms.uFogColor.value — set once as new THREE.Color(0xd7e4ee) then copy per frame ✓.

fogDensity anchors:
```ts
function fogDensity(h: number): number {
  const pts = [[0, 1.5e-4], [30000, 1.5e-5], [70000, 7e-6], [120000, 5e-6]];
  if (h <= 0) return pts[0][1];
  for (let i = 0; i < pts.length - 1; i++) {
    const [a] = [pts[i][0]]; ...
  }
}
```
Simpler linear interpolation:
```ts
const fogAnchors: Array<[number, number]> = [[0,1.5e-4],[30000,1.5e-5],[70000,7e-6],[120000,5e-6]];
function fogDensity(h: number): number {
  if (h <= fogAnchors[0][0]) return fogAnchors[0][1];
  for (let i = 0; i < fogAnchors.length - 1; i++) {
    const [h0, d0] = fogAnchors[i], [h1, d1] = fogAnchors[i + 1];
    if (h <= h1) return d0 + (d1 - d0) * ((h - h0) / (h1 - h0));
  }
  return fogAnchors[fogAnchors.length - 1][1];
}
```
Destructure of tuple — TS fine with `[h0, d0] = ...` with noUncheckedIndexedAccess? If the tsconfig has noUncheckedIndexedAccess, indexing fogAnchors[i] gives undefined possibility... Destructuring tuple with index signature... TS: `const [a, b] = fogAnchors[i]` — typed as [number, number] ✓ no undefined issue except if noUncheckedIndexedAccess is enabled for tuple indexing. To be safe, use .shift? Or write ifs:
```ts
const a = fogAnchors[i]; const b = fogAnchors[i+1]; if (!a || !b) continue; ...
```
OK.

Default tsconfig — strict but noUncheckedIndexedAccess probably off. I'll still write defensively.

updateHUD(s):
```ts
hudT.textContent = 'T+' + fmtT(s.t); — title already has T+? Use pure numbers: hudT = fmtT.
hudAlt: (s.alt/1000).toFixed(1)
hudVel: (s.vel/1000).toFixed(2)
hudAcc: (s.acc >= 0 ? '+' : '') + s.acc.toFixed(1)
hudPitch: (s.pitch * 180 / Math.PI).toFixed(1) + '°'
hudSpd: '×' + s.speed
paused badge: display = rocketObj.paused ? '' : 'none' — also update pause button label.
```

fmtT:
```ts
function fmtT(t: number): string {
  const m = Math.floor(t / 60);
  const s = t - m * 60;
  const ss = s < 10 ? '0' + s.toFixed(1) : s.toFixed(1);
  return `${String(m).padStart(2, '0')}:${ss}`;
}
```

Now clouds spawn:
```ts
let cloudAcc = 0;
function spawnClouds(dt: number, alt: number) {
  if (simT >= BURN_TIME) return; // spawn only during burn — steam only first seconds; limit by alt
  const rate = 105 * Math.max(0, 1 - alt / 170);
  cloudAcc += rate * dt;
  while (cloudAcc >= 1) {
    cloudAcc -= 1;
    spawnCloud();
  }
}
```
Wait — should clouds stop at alt 170? While rocket on ground, clouds spawn at the trench regardless of rocket alt ✓ (roll sideways along ground from trench).

spawnCloud: find inactive slot:
```ts
function spawnCloud() {
  const c = clouds.find(cc => !cc.active);
  if (!c) return;
  const side = Math.random() < 0.5 ? -1 : 1;
  c.active = true;
  c.life = 0;
  c.maxLife = 10 + Math.random() * 7;
  c.vx = (Math.random() - 0.5) * 5;
  c.vy = 1.2 + Math.random() * 2.2;
  c.vz = side * (9 + Math.random() * 13);
  const sx = (Math.random() - 0.5) * 7;
  const sz = side * (16 + Math.random() * 7);
  c.spr.position.set(simX + sx, PAD_TOP + 0.6 + Math.random() * 3, simZ + sz);
  c.s0 = 8 + Math.random() * 8;
  c.s1 = 46 + Math.random() * 34;
  c.op = 0.42 + Math.random() * 0.18;
  c.grow = ... use s0→s1 over life with ease
  c.spr.visible = true;
}
```

updateClouds:
```ts
function updateClouds(dt: number) {
  for (const c of clouds) {
    if (!c.active) continue;
    c.life += dt;
    if (c.life >= c.maxLife) { c.active = false; c.spr.visible = false; continue; }
    const t01 = c.life / c.maxLife;
    c.vy = Math.min(c.vy + 0.55 * dt, 6.5);
    c.vx = c.vx + (1.5 - c.vx) * 0.10 * dt; // wind pull
    c.vz = c.vz + (0 - c.vz) * 0.11 * dt;    // decay sideways speed
    c.spr.position.x += c.vx * dt;
    c.spr.position.y += c.vy * dt;
    c.spr.position.z += c.vz * dt;
    const sc = c.s0 + (c.s1 - c.s0) * (1 - Math.pow(1 - t01, 2));
    c.spr.scale.set(sc, sc, 1);
    c.mat.opacity = c.op * smoothstep01(t01 / 0.14) * (1 - smoothstep01((t01 - 0.55) / 0.45));
  }
}
```
smoothstep01(x) = clamp(x,0,1) smoothed. Note vz decaying to 0 — clouds decelerate & rise ✓ roll sideways then rise ✓.

Hmm wait: initial vz = side*(9..22) m/s; decay 0.11/dt → reaches ~0.37 of initial after 10s — hmm: exponential decay factor e^{-0.11*10} = 0.33 ✓ slows but doesn't stop ✓ nice.

Puffs:
```ts
function spawnPuffs(dt) {
  puffAcc += dt / 0.055;  // every ~55ms
  while (puffAcc >= 1) {
    puffAcc -= 1;
    spawnPuff();
  }
}
function spawnPuff() {
  if (simT < 0.8) return; // skip initial
  if (simY > 120000) return;
  const p = puffs.find(pp => !pp.active); if (!p) return;
  p.active = true; p.life = 0; p.maxLife = 5.5 + Math.random() * 2.5;
  p.spr.position.set(simX + (Math.random()-0.5)*3, (PAD_TOP + simY) - 8 - Math.random()*6, simZ + (Math.random()-0.5)*3);
  ...
}
```
Hmm — spawn puffs slightly behind/below rocket: world pos with random offset ✓.

updatePuffs similar (fade 5s).

Now updateTrailLine:
```ts
function updateTrailLine() {
  const n = trail.length;
  const pos = trailGeo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < n; i++) {
    const p = trail[i]; if (!p) continue;
    pos.array[i*3] = p.x; pos.array[i*3+1] = p.y; pos.array[i*3+2] = p.z;
  }
  pos.needsUpdate = true;
  trailGeo.setDrawRange(0, n);
}
```
typed array assignment — pos.array is TypedArray — index assignment ok. TS: `const pos = trailGeo.getAttribute('position') as THREE.BufferAttribute;` pos.array as Float32Array.

driftTrail:
```ts
function driftTrail(dt: number) {
  if (trail.length < 2) return;
  const dx = 0.8 * dt, dy = 0.3 * dt, dz = 0.45 * dt;
  for (const p of trail) { p.x += dx; p.y += dy; p.z += dz; }
}
```

Now the rocket build code:

```ts
const rocketGroup = new THREE.Group();
rocketGroup.rotation.order = 'ZYX'; // hmm — order: we want rotation.z applied; default XYZ fine? rotation.z = -pitch. Order default 'XYZ' applies x then y then z? Three.js applies in order Z,Y,X? The rotation order 'XYZ' means: R = Rx * Ry * Rz? In three.js, Euler order 'XYZ' applies as: rotate about X first? Actually the matrix = Rz? Let me recall: three.js Euler order 'XYZ' → quaternion setFromEuler applies in order X,Y,Z with composition Q = Qx * Qy * Qz?? Hmm — for our case only rotation.z is nonzero (except body mesh's rotation.y) — so order irrelevant ✓.
```

Body:
```ts
const bodyTex = makeBodyTexture();
const bodyMat = new THREE.MeshStandardMaterial({ map: bodyTex, roughness: 0.42, metalness: 0.12 });
const bodyMesh = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 49.8, 48, 1, false), bodyMat);
bodyMesh.position.y = 30.3;
bodyMesh.rotation.y = Math.PI + Math.atan2(CAM_PAD_POS.x, CAM_PAD_POS.z);
bodyMesh.castShadow = true; bodyMesh.receiveShadow = true;
rocketGroup.add(bodyMesh);
```

Wait — atan2(CAM_PAD_POS.x, CAM_PAD_POS.z) = atan2(30, 62) = 0.451 ✓.

Nose lathe:
```ts
const nosePts: THREE.Vector2[] = [];
const noseH = 11.8;
for (let i = 0; i <= 24; i++) {
  const t = i / 24;
  const y = t * noseH;
  const r = Math.max(1.85 * Math.cos(Math.pow(t, 1.5) * Math.PI / 2), 0.001);
  nosePts.push(new THREE.Vector2(r, y));
}
const nose = new THREE.Mesh(new THREE.LatheGeometry(nosePts, 40), noseMat);
nose.position.y = 58.2;
```
At t=1, r = cos(π/2) ≈ ~0.001 ✓ rounded-ish tip.

noseMat: MeshStandardMaterial({ color: 0xf5f6f8, roughness: 0.35, metalness: 0.1 }).

Wait — nose should be white/glossy ✓.

Antenna rod: cylinder r=0.035 h=1.6 at y = 58.2 + 11.8 + 0.8 = 71.8?? Total 58.2+11.8 = 70 ✓ tip at 70; rod from 70 to 71.6 → y center 70.8. Add tiny tip sphere at 71.6? skip.

Interstage:
```ts
const inter = new THREE.Mesh(new THREE.CylinderGeometry(1.88, 1.88, 3.0, 48), new THREE.MeshStandardMaterial({ color: 0x3a3e45, roughness: 0.55, metalness: 0.35 }));
inter.position.y = 56.7;
```
Torus rings: TorusGeometry(1.9, 0.10, 10, 48) rotated x=π/2 at y 55.4 and 57.9 — torus axis along z? TorusGeometry lies in XY plane; rotate x by π/2 → lies in XZ plane ✓ ring horizontal ✓.

Engine bay:
```ts
const bay = new THREE.Mesh(new THREE.CylinderGeometry(1.92, 1.92, 3.2, 40), new THREE.MeshStandardMaterial({ color: 0x2c2f34, roughness: 0.5, metalness: 0.55 }));
bay.position.y = 3.8;
```

Nozzles: 7: one center + 6 ring r=1.05:
```ts
const nozzleGeo = new THREE.CylinderGeometry(0.34, 0.78, 2.3, 18, 1, true);
const nozzleMat = new THREE.MeshStandardMaterial({ color: 0x55565c, metalness: 0.9, roughness: 0.32, side: THREE.DoubleSide });
for (let i = 0; i < 7; i++) {
  const nozzle = new THREE.Mesh(nozzleGeo, nozzleMat);
  if (i === 0) nozzle.position.set(0, 1.15, 0);
  else {
    const a = (i - 1) / 6 * Math.PI * 2;
    nozzle.position.set(Math.sin(a) * 1.05, 1.15, Math.cos(a) * 1.05);
  }
  nozzle.castShadow = true;
  rocketGroup.add(nozzle);
}
```
Nozzle center y=1.15, height 2.3 → spans y 0..2.3 ✓ exit at y=0 ✓ top at 2.3 ✓ under bay (bay spans 2.2..5.4) ✓ slight overlap ✓.

Engine bay spans y 2.2..5.4 (h 3.2, center 3.8) ✓.

Plume mesh & core sprite & light & hold-down... hold-down ring added to scene (stays on pad) not rocket.

Add engine bay collar: thin torus? skip.

Rocket materials castShadow ✓.

Now the plume:
```ts
const plumeGeo = new THREE.CylinderGeometry(1.0, 2.6, 1, 24, 12, true);
plumeGeo.translate(0, -0.5, 0);
const plumeMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
  uniforms: { uTime: { value: 0 }, uFlicker: { value: 1 }, uAlpha: { value: 0.9 }, uBands: { value: 1 } },
  vertexShader: `...`, fragmentShader: `...`,
});
const plume = new THREE.Mesh(plumeGeo, plumeMat);
plume.visible = false;
plume.renderOrder = 20;
rocketGroup.add(plume);
```

Core sprite:
```ts
const coreMat = new THREE.SpriteMaterial({ map: flameTex, color: 0xffffff, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false });
const coreSprite = new THREE.Sprite(coreMat);
coreSprite.position.set(0, -1.4, 0);
coreSprite.scale.setScalar(7);
coreSprite.visible = false;
coreSprite.renderOrder = 21;
rocketGroup.add(coreSprite);
```

Engine light:
```ts
const engineLight = new THREE.PointLight(0xff9d4d, 0, 520, 2);
engineLight.position.set(0, -3.2, 0);
rocketGroup.add(engineLight);
```

trenchGlow sprite (scene-level):
```ts
const trenchGlowMat = new THREE.SpriteMaterial({ map: flameTex, color: 0xffd9a0, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false });
const trenchGlow = new THREE.Sprite(trenchGlowMat);
trenchGlow.position.set(0, PAD_TOP + 0.3, 0);
trenchGlow.scale.set(17, 17, 1);
trenchGlow.visible = false;
scene.add(trenchGlow);
```
Hold-down ring:
```ts
const ring = new THREE.Mesh(new THREE.CylinderGeometry(2.1, 2.3, 0.4, 32), new THREE.MeshStandardMaterial({ color: 0x2e3034, roughness: 0.6, metalness: 0.4 }));
ring.position.set(0, PAD_TOP + 0.2, 0);
ring.castShadow = true; ring.receiveShadow = true;
scene.add(ring);
```
Hmm ring under rocket — rocket nozzles at y=0 (nozzle exit) → nozzles span y 0..2.3 (local); rocket group at padTop → nozzle local y=0 at world 2.5 = ring top at 2.7?? Ring spans 2.5..2.9 — nozzle exits at 2.5 INSIDE ring?? Ring radius 2.1-2.3 > nozzle radius ~1.05+0.78=1.83 → ring is around the nozzle ring area — visually the ring sits at the nozzle exit plane — that'd look like the rocket is inside the ring — bad. Move ring: radius 2.0 but height 0.3 and position y = PAD_TOP - 0.15 (half sunk) → top at 2.5 = exactly at nozzle plane... nozzle exits at 2.5, ring top 2.5 — the ring is a circle at 2.5 plane with radius 2.0 — nozzle ring at radius 1.05 with bottom radius 0.78 → nozzle wall spans radius 0.27..1.83 (center nozzles separate) — ring at radius 2.0 → outside nozzles ✓ clears ✓.

Actually — hold-down shouldn't touch the rocket; put the mount: 4 small dark posts from pad to just under engine bay? Falcon has the launch mount. Simpler: skip ring; add a launch mount box: (3.5, 0.6, 3.5) at center under engine: top at 2.5 = rocket base — posts around? Keep ring as decorative ring around the base at pad top, radius 2.6 (outside nozzles) — looks like exhaust duct mount ✓.

OK whatever — ring radius 2.6 height 0.25 at y 2.5+0.12.

Pad meshes:

```ts
const concreteTex = makeConcreteTexture();
const padMat = new THREE.MeshStandardMaterial({ map: concreteTex, roughness: 0.9, metalness: 0.02 });
const padGeo = new THREE.BoxGeometry(18, PAD_TOP, 48);
const padL = new THREE.Mesh(padGeo, padMat); padL.position.set(-15, PAD_TOP/2, 0); cast/receive shadow;
const padR = padL.clone(); padR.position.set(15, PAD_TOP/2, 0); — clone shares geometry/material ✓
const trenchBox = new THREE.Mesh(new THREE.BoxGeometry(11.6, 2.7, 46), new THREE.MeshStandardMaterial({ color: 0x1d1e22, roughness: 0.95 }));
trenchBox.position.set(0, 1.25, 0); — spans y -0.1..2.6 ✓
```
Concrete texture repeat: padMat.map.repeat? The texture maps per face 0..1 over the 18m x 2.5m face — stretch. Set padMat map repeat (1, 1)? It'll stretch 256px over 18m — fine-ish. For concrete look set repeat (2, 4)? Texture wrap repeat ✓; but same texture shared across pad tops (48m) — 4 repeats → 12m per repeat — panel seams at 12m ✓ fine.

Also concrete for Trench interior — dark ✓.

Launch mount: also two side boxes under pad halves? skip.

Tower:

```ts
function buildTower(): THREE.Group {
  const g = new THREE.Group();
  const H = 88;
  const steel = new THREE.MeshStandardMaterial({ color: 0xc9c6be, roughness: 0.55, metalness: 0.45 });
  const steelDark = new THREE.MeshStandardMaterial({ color: 0x8f8d86, roughness: 0.6, metalness: 0.4 });
  const post = new THREE.BoxGeometry(0.38, H, 0.38);
  for (const [px, pz] of [[-2.6, -2.6], [2.6, -2.6], [-2.6, 2.6], [2.6, 2.6]]) {
    const p = new THREE.Mesh(post, steel);
    p.position.set(px, H / 2, pz);
    p.castShadow = true;
    g.add(p);
  }
  const ringGeoX = new THREE.BoxGeometry(5.6, 0.30, 0.30);
  const ringGeoZ = new THREE.BoxGeometry(0.30, 0.30, 5.6);
  const diagGeo = new THREE.BoxGeometry(0.16, 8.4, 0.16);
  for (let level = 1; level <= 14; level++) {
    const y = level * 6;
    for (const pz of [-2.6, 2.6]) { const b = new THREE.Mesh(ringGeoX, steelDark); b.position.set(0, y, pz); b.castShadow = true; g.add(b); }
    for (const px of [-2.6, 2.6]) { const b = new THREE.Mesh(ringGeoZ, steelDark); b.position.set(px, y, 0); g.add(b); }
    // diagonals on 4 faces
    const ang = Math.atan2(6, 5.2);
    const d1 = new THREE.Mesh(diagGeo, steelDark); d1.position.set(0, y - 3, 2.6); d1.rotation.x = ang; d1.castShadow = true; g.add(d1);
    const d2 = new THREE.Mesh(diagGeo, steelDark); d2.position.set(0, y - 3, -2.6); d2.rotation.x = -ang; d2.castShadow = true; g.add(d2);
    const d3 = new THREE.Mesh(diagGeo, steelDark); d3.position.set(2.6, y - 3, 0); d3.rotation.z = ang; d3.castShadow = true; g.add(d3);
    const d4 = new THREE.Mesh(diagGeo, steelDark); d4.position.set(-2.6, y - 3, 0); d4.rotation.z = -ang; g.add(d4);
  }
  // top platform & crane
  const top = new THREE.Mesh(new THREE.BoxGeometry(6.4, 0.9, 6.4), steelDark);
  top.position.y = H + 0.45; top.castShadow = true; g.add(top);
  const crane = new THREE.Mesh(new THREE.BoxGeometry(9, 0.7, 0.7), steel);
  crane.position.set(-3.5, H + 1.6, 0); crane.castShadow = true; g.add(crane);
  // umbilical arms toward rocket (local -x direction)
  for (const y of [40, 58]) {
    const arm = new THREE.Mesh(new THREE.BoxGeometry(8.5, 1.7, 1.0), steel);
    arm.position.set(-6.4, y, 0); arm.castShadow = true; g.add(arm);
    const head = new THREE.Mesh(new THREE.BoxGeometry(1.2, 2.6, 1.6), steelDark);
    head.position.set(-10.4, y, 0); head.castShadow = true; g.add(head);
  }
  g.position.set(13, PAD_TOP, 0);
  return g;
}
```
Wait — arms extend from tower (x=13) toward rocket (x=0): arm length 8.5 centered at x=-6.4 relative → world x 13-6.4=6.6 center, spanning 2.35..10.85 ✓ toward rocket ✓ (rocket at x=0 — arm ends at world x 2.35 — near rocket body (radius 1.85) ✓ nice gap 0.5m.

Diagonal: on z-face (at pz=±2.6), the diagonal box (0.16, 8.4, 0.16) rotated about x by ang — connects level corners: height 6, horizontal reach 5.2; diagonal length = sqrt(36+27)= 7.94 ≈ 8.4?? sqrt(6²+5.2²)= sqrt(36+27.04)= sqrt(63.04)=7.94 — use 7.94.

Diagonal rotation: for face at z=+2.6, the diagonal spans vertical y and horizontal x — rotating about the axis along x? Hmm: diagonal in the x-y plane (spanning x 5.2 and y 6): rotate about z-axis? The bar is along y (BoxGeometry(0.16, 8.4, 0.16)). To tilt it in the x-y plane: rotation.z = angle from vertical = atan2(5.2, 6) = 0.713 rad ✓ (like d3/d4). For z-faces: diagonal spans x? no — z-faces at pz=±2.6: the face plane spans x (5.2) and y (6): same orientation → rotation.z ✓ not rotation.x! And x-faces at px=±2.6: face spans z and y: rotation.x = atan2(5.2, 6) (tilt in y-z plane) ✓. Swap my d1/d2/d3/d4 rotations: faces at pz: rotation.z; faces at px: rotation.x. Fix:

```ts
const ang = Math.atan2(5.2, 6); // ~0.713
d1 (z=+2.6): rotation.z = ang;
d2 (z=-2.6): rotation.z = -ang;
d3 (x=+2.6): rotation.x = ang;
d4 (x=-2.6): rotation.x = -ang;
```
Length: 8.4 → slightly longer than 7.94 — fine (overlap posts slightly).

Also small base platform for tower: box(7.5, 1.2, 7.5) at y 0.6 (local) — at pad top.

Tower at x=13 — arms toward rocket at world x 2.35..10.85 — from camera looking at rocket, tower is behind/right of rocket ✓ typical Falcon pad photo ✓.

Lightning masts:

```ts
function buildMast(px: number, pz: number): THREE.Group {
  const g = new THREE.Group();
  const H = 74;
  const steel = new THREE.MeshStandardMaterial({ color: 0x9aa0a6, roughness: 0.5, metalness: 0.6 });
  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.55, H, 8), steel);
  mast.position.y = H / 2; mast.castShadow = true; g.add(mast);
  const tip = new THREE.Mesh(new THREE.SphereGeometry(0.55, 12, 8), new THREE.MeshStandardMaterial({ color: 0xfff2c8, roughness: 0.4, metalness: 0.2, emissive: 0xffd27a, emissiveIntensity: 0.6 }));
  tip.position.y = H + 0.3; g.add(tip);
  for (let i = 0; i < 3; i++) {
    const a = (i / 3) * Math.PI * 2 + 0.5;
    const anchor = new THREE.Vector3(Math.sin(a) * 26, 0, Math.cos(a) * 26);
    const geo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, H * 0.92, 0), anchor]);
    const line = new THREE.Line(geo, new THREE.LineBasicMaterial({ color: 0x3a3d42, transparent: true, opacity: 0.85 }));
    g.add(line);
    const blk = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.6, 1.1), new THREE.MeshStandardMaterial({ color: 0x8a877f }));
    blk.position.set(anchor.x, 0.3, anchor.z); blk.castShadow = true; g.add(blk);
  }
  g.position.set(px, 0, pz);
  return g;
}
scene.add(buildMast(-56, -38)); scene.add(buildMast(52, -52)); scene.add(buildMast(-48, 46)); scene.add(buildMast(60, 42));
```
Wait — guy anchors at radius 26 from mast — masts at ±55 from pad — anchors at 26m from mast → may cross pad — masts at 52-60m away: anchor at 26m toward pad → 26..34m from pad center → outside pad (radius ~24) ✓ ok.

Mast tip beacon emissive — nice ✓. Maybe blink? add small point light? skip.

Buildings:

```ts
const bldGroup = new THREE.Group();
const palette = [0xcfc9bc, 0xb8b2a4, 0xd9d2c4, 0xb3a898, 0xa9a294, 0xc4c0b2];
let placed = 0;
const rng = mulberry? — just Math.random with attempts loop:
let attempts = 0;
while (placed < 18 && attempts < 200) {
  attempts++;
  const bx = (Math.random() - 0.5) * 3400;
  const bz = -1000 + Math.random() * 4800;
  if (Math.abs(bx) < 170 && Math.abs(bz) < 170) continue;
  if (Math.abs(bz - 250) < 40 && Math.abs(bx) < 20000) continue; // road along x at z=250
  if (Math.abs(bz + 620) < 40) continue; // coastal road
  if (Math.abs(bx - 330) < 40) continue; // vertical road
  const w = 18 + Math.random() * 30, d = 16 + Math.random() * 28, hgt = 7 + Math.random() * 18;
  const col = palette[(Math.random() * palette.length) | 0];
  const b = new THREE.Mesh(new THREE.BoxGeometry(w, hgt, d), new THREE.MeshStandardMaterial({ color: col, roughness: 0.85, metalness: 0.05 }));
  b.position.set(bx, hgt / 2, bz);
  b.rotation.y = (Math.random() - 0.5) * 0.5;
  b.castShadow = true; b.receiveShadow = true;
  bldGroup.add(b);
  placed++;
}
// hangars
const hangar = new THREE.Mesh(new THREE.BoxGeometry(110, 20, 48), new THREE.MeshStandardMaterial({ color: 0xd8d4c8, roughness: 0.6, metalness: 0.25 }));
hangar.position.set(-650, 10, 950); hangar.rotation.y = 0.12; castShadow;
const hangar2 similar at (820, 0, 1400) smaller...
```

Road-along-x at z=250 — hmm buildings avoiding it ✓.

Vegetation:

```ts
const tuftGeo = new THREE.SphereGeometry(1, 7, 5);
const tuftMat = new THREE.MeshStandardMaterial({ color: 0x4a5f2e, roughness: 1 });
const tufts = new THREE.InstancedMesh(tuftGeo, tuftMat, 320);
const m4 = new THREE.Matrix4();
const qt = new THREE.Quaternion();
const pos = new THREE.Vector3();
const scl = new THREE.Vector3();
const col = new THREE.Color();
const tuftColors = [0x42582c, 0x51683a, 0x5b6e40, 0x3d5230, 0x6a7440];
let placedTuft = 0, attempts2 = 0;
while (placedTuft < 320 && attempts2 < 4000) {
  attempts2++;
  const tx = (Math.random() - 0.5) * 11000;
  const tz = -1300 + Math.random() * 7000;
  const dPad = Math.hypot(tx, tz);
  if (dPad < 150) continue;
  if (Math.abs(tz - 250) < 24 && Math.abs(tx) > 0) continue; // road x
  if (Math.abs(tz + 620) < 26) continue;
  if (Math.abs(tx - 330) < 24) continue;
  const s = 1.8 + Math.random() * 2.0;
  pos.set(tx, 0.3 * s * 0.5, tz);
  ...
}
```
Wait pos y: tuft squashed sphere at ground: y = scale*0.45? Sphere radius 1 scaled (s, s*0.5, s) → bottom at y = sy - s*0.5... set y = s*0.42 so it sits slightly sunk ✓.

```ts
  scl.set(s, s * (0.38 + Math.random() * 0.3), s * (0.8 + Math.random() * 0.4));
  m4.compose(pos, qt, scl);
  tufts.setMatrixAt(placedTuft, m4);
  col.setHex(tuftColors[(Math.random() * tuftColors.length) | 0]);
  tufts.setColorAt(placedTuft, col);
  placedTuft++;
}
tufts.instanceMatrix.needsUpdate = true;
if (tufts.instanceColor) tufts.instanceColor.needsUpdate = true;
tufts.castShadow = false; tufts.receiveShadow = true;
scene.add(tufts);
```
castShadow false (tiny, perf) — hmm tufts casting shadow would be nice but 320 shadow casters cheap? No instanced shadows cost — skip ✓.

Buildings: ~18 meshes with shadows ✓.

Earth sphere: add.

Land plane & ocean & sand & apron — canvas apron done; add 3D gravel pad apron? The 2D apron in texture ✓ enough.

Ocean: plane(24000, 14600) position (0, -0.3, -8700)? covers z from -1500-7000?? no: width 14600 → z from -8700±7300 → -16000..-1400 ✓ exactly land edge ✓. rotation.x = -π/2. MeshPhongMaterial({ color: 0x1a4a66, emissive: 0x0a1a24? no, specular: 0x88aabb, shininess: 160 }).

Sand: plane(24000, 260) at (0, 0.05, -1270) covering z -1400..-1140 ✓ MeshStandardMaterial({ color: 0xcbbd93, roughness: 0.95 }).

Earth sphere (big): 
```ts
const earth = new THREE.Mesh(new THREE.SphereGeometry(R_EARTH, 48, 32), new THREE.MeshStandardMaterial({ map: earthTex, roughness: 0.9, metalness: 0.02, color: 0xffffff }));
earth.position.set(0, -R_EARTH, 0);
scene.add(earth);
```
At low alt the land plane covers the sphere; sphere color map — maybe slightly darker than land ✓ fine.

Sky:
```ts
const skyMat = new THREE.ShaderMaterial({ ... side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: { uAlt: { value: 0 }, uFogColor: { value: new THREE.Color(0xd7e4ee) }, uSunDir: { value: sunDir } }, vertexShader, fragmentShader });
const sky = new THREE.Mesh(new THREE.SphereGeometry(8e6, 32, 20), skyMat);
sky.frustumCulled = false;
sky.renderOrder = -10;
scene.add(sky);
```
Wait — depthTest false + renderOrder -10: drawn first across screen, everything else drawn over ✓.

But hmm — sun disc in the sky shader drawn even when occluded?? depthTest false → sun disc always visible even when behind the Earth — but Earth is drawn over the sky ✓ (Earth drawn after, covers the disc where occluded ✓). Sun behind rocket: rocket drawn over ✓ fine.

Stars:
```ts
const starGeo = new THREE.BufferGeometry();
const starCount = 6000;
const sp = new Float32Array(starCount * 3);
let si = 0;
while (si < starCount) {
  const v = new THREE.Vector3(Math.random()*2-1, Math.random()*2-1, Math.random()*2-1);
  if (v.lengthSq() > 1 || v.lengthSq() < 1e-4) continue;
  v.normalize();
  if (v.y < -0.06) continue;
  sp[si*3] = v.x * 7.2e6; sp[si*3+1] = v.y * 7.2e6; sp[si*3+2] = v.z * 7.2e6;
  si++;
}
starGeo.setAttribute('position', new THREE.BufferAttribute(sp, 3));
const starMat = new THREE.PointsMaterial({ color: 0xffffff, size: 2.1, sizeAttenuation: false, map: starTex, transparent: true, opacity: 0, depthWrite: false, fog: false, blending: THREE.AdditiveBlending });
const stars = new THREE.Points(starGeo, starMat);
stars.frustumCulled = false;
scene.add(stars);
```
starTex: 32px radial dot texture ✓ PointsMaterial map with alphaTest? With additive blending and transparent — edges fade ✓. PointsMaterial map + alphaTest? Without alphaTest, dark pixels add black = no-op in additive ✓ fine.

Sky/stars recenter each frame:
```ts
sky.position.copy(camera.position);
stars.position.copy(camera.position);
```

Fog color lerp colors preallocated:
```ts
const fogLow = new THREE.Color(0xd9e6ef);
const fogHigh = new THREE.Color(0x111b2e);
const skyUFog = ... skyMat.uniforms.uFogColor.value as THREE.Color;
const fogColorTmp = new THREE.Color();
```

Sky fragment uses uFogColor ✓.

Hmm — at high alt, zenith black, horizon near-black — but sky should be black and stars ✓.

Now — composer:
```ts
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloomPass = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.5, 0.55, 0.9);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());
```

Composer size on resize.

Trail line:
```ts
const trailPositions = new Float32Array(9000 * 3);
const trailGeo = new THREE.BufferGeometry();
const trailAttr = new THREE.BufferAttribute(trailPositions, 3).setUsage(THREE.DynamicDrawUsage);
trailGeo.setAttribute('position', trailAttr);
trailGeo.setDrawRange(0, 0);
const trailLine = new THREE.Line(trailGeo, new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.45, depthWrite: false }));
trailLine.frustumCulled = false;
scene.add(trailLine);
```

Now — everything is planned. Time to write the final answer file. Careful with syntax — this is a lot. I'll go methodically.

Also note: `rocketGroup.rotation.z = -s.pitch` — rotation about world z? rocketGroup isn't parented to anything rotated ✓ its local z = world z ✓.

One more check — camera lerp & reset: cameraMode starts 'pad'; on reset snap.

`snapCameraToPad`:
```ts
function snapCameraToPad() {
  camera.position.copy(CAM_PAD_POS);
  lookTarget.set(simX, PAD_TOP + 32, simZ);
  camera.lookAt(lookTarget);
}
```

updateCamera:
```ts
const desiredPos = new THREE.Vector3();
const desiredLook = new THREE.Vector3();
const velDirTmp = new THREE.Vector3();
function updateCamera(s: { ... }, dt: number, rocketPos: THREE.Vector3) {
  const alt = simY;
  const chase = alt > 130;
  if (!chase) {
    desiredPos.copy(CAM_PAD_POS);
    const shakeAmp = 0.55 * (1 - Math.min(alt / 170, 1)) * (simT < BURN_TIME ? 1 : 0.4);
    desiredPos.x += (Math.random() - 0.5) * shakeAmp;
    desiredPos.y += (Math.random() - 0.5) * shakeAmp * 0.6;
    desiredPos.z += (Math.random() - 0.5) * shakeAmp;
    desiredLook.set(rocketPos.x, rocketPos.y + 30, rocketPos.z);
  } else {
    velDirTmp.set(simVx, simVy, 0);
    const speed = velDirTmp.length();
    if (speed > 0.5) velDirTmp.divideScalar(speed); else velDirTmp.set(0, 1, 0);
    const dist = 42 + Math.min(alt * 0.004, 26);
    desiredPos.copy(rocketPos).addScaledVector(velDirTmp, -dist);
    desiredPos.z += 15;
    desiredPos.y += 5;
    const shakeAmp = 0.12 * Math.max(0, 1 - alt / 900);
    desiredPos.x += (Math.random() - 0.5) * shakeAmp;
    desiredPos.y += (Math.random() - 0.5) * shakeAmp;
    desiredLook.copy(rocketPos).addScaledVector(velDirTmp, 18);
  }
  if (desiredPos.y < 0.9) desiredPos.y = 0.9;
  const k = 1 - Math.exp(-dt * 2.3);
  camera.position.lerp(desiredPos, k);
  lookTarget.lerp(desiredLook, k * 1.15);
  camera.lookAt(lookTarget);
}
```

Hmm — in pad mode, the camera lerps toward the pad pos which it already is (static) ✓ plus shake — the lerp k*... fine.

Note when the mode switches from pad → chase, desiredPos jumps from 62m-away-low to behind-the-rocket — lerp smooths ✓.

Camera fov 58 ✓.

updateSkyAndFog as planned.

Also stars recenter: starsMesh.position.copy(camera.position); sky.position.copy(camera.position);

updateHUD(s): as planned.

Also engineLight.visible etc. — must also respect `simT < BURN_TIME` via sim vars.

Let me also double check plume uniforms uBands — used in fragment: bandFade = uBands.

Fragment:
```glsl
uniform float uTime; uniform float uFlicker; uniform float uAlpha; uniform float uBands;
varying vec2 vUv;
void main() {
  float t = vUv.y; // 1 top (nozzle) → 0 bottom tip
  float core = pow(t, 1.6);
  float band = 0.5 + 0.5 * sin((1.0 - t) * 44.0 - uTime * 26.0);
  band *= smoothstep(0.45, 0.9, t) * uBands;
  vec3 hot = vec3(1.0, 0.96, 0.84);
  vec3 mid = vec3(1.0, 0.52, 0.10);
  vec3 cold = vec3(0.78, 0.26, 0.05);
  vec3 col = mix(cold, mid, smoothstep(0.0, 0.62, t));
  col = mix(col, hot, smoothstep(0.45, 0.95, t));
  col *= 2.3 * uFlicker;
  col += hot * band * 1.9;
  float alpha = uAlpha * (0.30 + 0.70 * t) * (0.8 + 0.2 * band) * uFlicker;
  gl_FragColor = vec4(col, alpha);
}
```

Additive ✓ alpha ignored in additive?? Additive blending: src = srcColor * srcAlpha? THREE AdditiveBlending: src RGB * srcAlpha? Actually blending srcFactor = SRC_ALPHA, dstFactor = ONE → src.rgb * src.alpha + dst ✓ yes alpha matters ✓.

Now — stars opacity update in loop ✓.

Everything set. Write the file!

One last detail: `const bodyMesh.rotation.y = ...` — with rotation.y applied to mesh whose geometry is symmetric — normals fine ✓.

And — hmm — body mesh rotation.y ~ 3.59 rad — no side effects ✓.

Also add beacon light on rocket nose tip? A tiny red blinking beacon sphere — nice touch:
```ts
const beacon = new THREE.Mesh(new THREE.SphereGeometry(0.14, 8, 8), new THREE.MeshBasicMaterial({ color: 0xff3020 }));
beacon.position.y = 70.2;
```
Beacon blink via material opacity/visible — set beacon.visible = (elapsed % 1.2) < 0.15 — blink in loop ✓ cute detail. MeshBasicMaterial — appears in daylight ✓.

Also tower beacon? skip.

Now the final file. Also double check there are no TS issues with: `const skyMat = new THREE.ShaderMaterial({...})` with uniforms typed — passing object literal ✓. `skyMat.uniforms.uAlt.value = h` — TS: uniforms is `{ [uniform: string]: THREE.IUniform }` — .value is any ✓.

Let me also handle resize: 

```ts
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);
});
```

Now, HUD updates: cache elements:
```ts
const hudT = document.getElementById('hudT')!; etc. — since created via JS, fine.
```

Button refs: b1,b10,b30,bPause,bReset.

refreshButtons():
```ts
function refreshButtons() {
  b1.classList.toggle('active', viewerSpeed === 1);
  b10.classList.toggle('active', viewerSpeed === 10);
  b30.classList.toggle('active', viewerSpeed === 30);
  bPause.textContent = rocketObj.paused ? 'Resume' : 'Pause';
}
```

Note ordering: rocketObj defined before refreshButtons used — fine (function hoisting? no — function declarations hoist ✓; but rocketObj referenced inside function called later ✓ fine).

Also make sure `rocketObj.paused` toggles also through HUD key Space — call refreshButtons() ✓.

HUD paused badge: `hudPaused.style.display = rocketObj.paused ? '' : 'none'` in updateHUD ✓.

Alright — writing now for real. I'll write the complete file and double-check as I go.

Also — `renderer.setAnimationLoop` for loop ✓.

And set `(window as any).__scene/__camera/__renderer` ✓.

`readySet` flag → __ready after first frame ✓.

One concern: clouds sprites share materials? Each cloud has OWN material so opacity per sprite ✓ (280 materials fine).

Puffs: 80 sprites each own material ✓.

Cloud texture shared across materials ✓.

Sprites renderOrder: default; fine.

Now — trenchGlow scale: sprite scale (1,1,1)? set (17,17,1) ✓.

Let me also compute cloud spawn scale — sprite scale in world units: 60m sprite at 60m away — spans full screen — dramatic ✓ opacity moderate.

Alright — write it!

One more: `renderer.useLegacyLights` — in r160 default false (physical). PointLight intensity 9000 with decay 2 and distance 520: at 5m distance: 9000/25 = 360 — very bright ✓ at 20m: 22 — visible warm pool ✓.

DirectionalLight intensity 3.0 ✓. Hemisphere 0.5 ✓.

Write the file now.

Also — check UnrealBloomPass import with types ✓.

One more — the plume: `plumeMat.uniforms.uBands.value = Math.max(0, 1 - alt / 35000)` ✓.

Let me double-check the physics `acc` — net vertical acceleration from last substep = ay ✓.

Let me also double-check `trail` cap: 9000 entries pushed; splice(0,2500) — keeps ≤ 6500 max; set max in TRAIL_MAX 9000 fine. Hmm frame pushes one per step() call — 60/s → 9000 = 150s real accumulation — at x30 that's 75min sim ✓ fine.

Write now.

Actually one more consideration about the trail push when step() called with tiny dt... trail gets a point each step() call — at 120Hz unpaused, points every frame — spacing ~ sim-dt speed... at x1: 2.94m/s*1/120s = 0.025m per frame — very dense line ✓ fine.

Alright — also hide rocket below pad? Fine.

Let me also think about whether updateCamera 'chase' mode should also happen when simY small but user set speed x30 etc. — mode by altitude only ✓.

Now the final code:

I also want a slight "hot exhaust glow" on pad around rocket base — trenchGlow handles ✓.

Time to produce the answer.

One more check — three.js r160+: `renderer.outputColorSpace = THREE.SRGBColorSpace` default ✓; `THREE.CircleGeometry` not needed.

PointsMaterial `map` with `transparent: true` and additive — also needs `alphaTest`? No ✓.

InstancedMesh shadow: static; fine.

LatheGeometry normals — lathe from bottom to top — normals point outward? LatheGeometry computes normals — points order from bottom (r=1.85,y=0) to top (r≈0,y=H) — lathe rotates profile around Y; normals computed via... should be outward ✓ (phiStart 0). If inside-out — hmm, LatheGeometry's normal computation: it computes normals from the profile tangent — might point inward depending on point order — to be safe, set material side: THREE.DoubleSide on nose material — negligible cost ✓ do that.

Same for nose tip — DoubleSide fine.

Similarly cylinder openEnded for plume — DoubleSide ✓.

Nozzle — DoubleSide ✓.

OK writing the final answer now. Let me also be careful: `new THREE.Vector3(0,1,0)` in updateCamera desiredPos up — inline ✓.

TS: `const desiredPos = new THREE.Vector3()` module-scope reused ✓.

Now — HUD update for acc sign display: `(s.acc >= 0 ? '+' : '') + s.acc.toFixed(1)` ✓.

Write final file.

Actually — hmm, one more detail: the `acc` value at rest (before first step) — lastAcc = 0 — display "+0.0" — after step, shows thrust accel ✓.

Also `simZ` always 0 — keep for trail z ✓.

Also reset() should clear trail line's drawRange — handled in frame ✓ (trail empty → drawRange 0).

Also on reset: `elapsed` not reset (used for shader times — keep running) ✓.

Done planning — write the code.

Wait — also reconsider: "The render loop calls step(min(delta, 1/30) * speed) when not paused." — EXACTLY: `rocketObj.step(Math.min(delta, 1/30) * speed)` ✓ I do that.

And state().speed returns currentSpeed() — used by HUD ✓.

Let me now also make sure `currentSpeed()` uses simT — but during pause, simT frozen ✓.

Now writing the file for real — final answer below. I'll write it in full, carefully.

Let me also double check the body texture panel seams don't affect normals — no (map only) ✓.

One concern: body texture with anisotropy — set ✓.

Let me also set `renderer.toneMappingExposure = 1.05`.

Alright — final code below.