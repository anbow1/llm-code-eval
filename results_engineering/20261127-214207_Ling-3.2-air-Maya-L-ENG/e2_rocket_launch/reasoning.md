The user wants a complete Falcon-9-like rocket launch simulation with physics, rendered in Three.js. This is a big task. Let me plan carefully.

Key requirements:
1. Single TypeScript file, compile with `tsc --strict` zero errors.
2. Three.js 0.160.0 via import map, ES modules.
3. WebGLRenderer, scene, camera, OrbitControls maybe (but camera is chase cam; still fine).
4. Physics module exposed as `window.__rocket` with reset(), step(dt), state(), trail, paused.
5. Realistic rendering: PBR materials, ACES tone mapping, shadows, sky with atmospheric scattering (Sky addon), bloom (UnrealBloomPass), fog/haze, procedural canvas textures, pad with flame trench, lattice tower, lightning masts, ocean, vegetation, roads, buildings.
6. Rocket model: white body, interstage, darker band, engine section with nozzles, nose fairing, markings via canvas texture.
7. Liftoff effects: flame core, Mach diamonds, flickering plume light, steam/smoke clouds from soft sprite particles.
8. Ascent: plume grows, contrail stays and drifts.
9. Camera: low at pad, then chase cam near rocket (within ~100m), smooth.
10. Sky: blue to black at 100km, stars above 70km, driven by rocket altitude.
11. Trail: white contrail drawn from trail points.
12. UI overlay: speed, T+ time, altitude km, velocity. Keys 1,2,3 and three buttons for speed x1/x10/x30.
13. No external assets.

Physics details:
- g0 = 9.81, R = 6371000, m0 = 550000, dry mass 220000.
- Thrust T = 1.3*m0*g0 at liftoff, limited to 3*m*g0 throttle, zero after burn.
- Burn 200 s. Mass linearly m0 -> dry mass.
- Gravity g(h) = g0*(R/(R+h))^2.
- Pitch: 0 at liftoff; after 10 s starts growing (gravity turn), reaching ~0.5 rad at 150 s, never decreases.
- EOM: vertical and horizontal acceleration from thrust component and gravity; fixed substep <= 0.02 s; rocket cannot go below pad.
- state(): t, alt, vel, acc (net vertical acceleration), pitch, speed.
- trail: array of {x,y,z} world points, one per step() call.
- speed: 1 for t<10, then 10 unless viewer chose; keys 1/2/3 set x1/x10/x30; state().speed returns current; reset clears.
- render loop calls step(min(delta, 1/30) * speed) when not paused.

Wait — "step(dt): advances the simulated time by dt seconds (any dt; use substeps inside)". And "The render loop calls step(min(delta, 1/30) * speed) when not paused." So step itself handles substepping. Good.

Physics integration: The rocket moves in vertical (h) and horizontal (x) plane. Thrust direction: pitch from vertical. So:
- Thrust vertical component: T*cos(pitch), horizontal: T*sin(pitch).
- Net vertical accel: T*cos(pitch)/m - g(h).
- Horizontal accel: T*sin(pitch)/m.
- vel: vertical velocity? state().vel — probably the velocity magnitude or vertical? "vel (m/s)" — I'll make it the total speed maybe; but "speed" also listed. Hmm, state has both vel and speed. Maybe vel is horizontal? Or vel is vertical velocity and speed is total speed. Let me think: "state(): { t, alt (m), vel (m/s), acc (net vertical acceleration, m/s^2), pitch (rad), speed }". I'll define vel as the horizontal velocity? Actually in a gravity turn, the meaningful numbers: altitude, velocity (total), acceleration, pitch. But they list both vel and speed. Perhaps vel = vertical velocity, speed = total speed. I'll do vel = vertical velocity component? Hmm. Safer: vel = total velocity magnitude, speed = ... that'd duplicate.

Let me define: vel = horizontal velocity? For a launch, horizontal velocity is key for orbit. But "speed" duplicates. I'll go: vel = vertical velocity (m/s), speed = total speed (m/s). Actually maybe vel is velocity along vertical axis and speed is horizontal? Ambiguous. I'll pick vel = total speed and speed = same? No.

Alternative: vel = velocity magnitude; speed = speed in km/h? No, both m/s presumably.

I'll define state().vel as the vertical velocity and state().speed as the total speed (sqrt(vh^2 + vv^2)). That seems most informative and defensible. Actually, hmm, maybe simpler: vel = velocity (magnitude), speed = speed in the sense of "how fast" — same. To avoid duplication I'll go with vel = vertical speed, speed = total speed. I'll document in code.

Actually, let me reconsider: many flight computers report "vel" as velocity and "speed" as ... the same. The overlay shows T+ time, altitude, velocity. I'll display velocity as total speed. In state I'll set vel = total speed and speed = total speed? That's weird but harmless. Hmm, but tests might check vel is a number. Either way. I'll go with vel = total velocity magnitude, speed = total velocity magnitude... no, redundant code looks lazy but functional.

Let me just do: vel = horizontal+vertical combined magnitude? I'll do vel = vertical velocity, speed = magnitude. Display altitude and velocity (use speed). Fine.

Integration: fixed substep h <= 0.02. Use semi-implicit Euler: v += a*dt; pos += v*dt. That's fine.

"the rocket cannot go below the pad" — clamp alt >= 0 (pad height). Also position y >= pad top.

Pitch function: pitch(t): 0 for t<10; then grows smoothly to 0.5 rad at 150 s; then continues growing slowly? "it never decreases" — after 150 s keep growing slowly, maybe asymptotically toward 1.2 rad or so, or keep constant-ish with slight growth. I'll use a smooth function: for t<=10: 0. For 10<t<=150: 0.5 * smoothstep((t-10)/140). For t>150: 0.5 + 0.12*log10(1+(t-150)/50)*... something slowly increasing, capped maybe at ~1.4. Actually a real gravity turn continues to ~90°. But our "pitch" is angle of thrust from vertical; in gravity turn it approaches 90° eventually. But the spec says reaching about 0.5 rad at 150s and never decreases. I'll let it keep growing slowly: pitch = 0.5 + 0.9*(1 - exp(-(t-150)/400))? That approaches 1.4 rad asymptotically. Never decreases. Good.

Mass: m(t) = m0 - (m0-dry)*(t/200) for t in [0,200]; after burn m = dry.

Thrust: T = 1.3*m0*g0 at liftoff. "limited to 3*m*g0 (throttle)" — meaning T = min(1.3*m0*g0, 3*m*g0)? Since 1.3*m0*g0 vs 3*m*g0: at liftoff m=m0 so 1.3 < 3, fine; as m decreases, 3*m*g0 decreases below 1.3*m0*g0 when m < 0.433*m0, i.e., t > 113.5 s. Hmm, that would mean thrust drops at that point, which is weird physically (throttle down). Actually the intent: the engine can throttle up to 3x; the chosen thrust is 1.3*m0*g0 but capped by 3*m*g0. So T = min(1.3*m0*g0, 3*m*g0) during burn, 0 after. That's a weird drop but it's what's specified. Hmm, but that would cause a deceleration... net accel at t=200: T=3*220000*9.81=6.475e6 N; weight=2.158e6; net up accel = 6.475e6/220000 - 9.81*(R/(R+h))^2 ≈ 29.4 - ~9.8 = 19.6 m/s². Still positive. OK fine, it works, no crash. But a sudden thrust drop at t≈113.5s would look odd in the plume. Alternatively interpret: thrust limited to max 3*m*g0, i.e., T = min(1.3*m0*g0, 3*m*g0). I'll implement exactly that but smooth? No — spec says limited to 3*m*g0. I'll implement the min. Actually to avoid visual pop, I could keep plume visual based on thrust. It's fine.

Hmm wait, actually maybe the throttle limit means the thrust can be commanded up to 3*m*g0 but the base is 1.3*m0*g0 — so T = 1.3*m0*g0 always during burn (which is below the cap at liftoff, but exceeds cap later?). 1.3*m0*g0 = 7.007e6 N. 3*m*g0 at m=m0 is 1.618e7. So 1.3*m0*g0 < 3*m0*g0 always at liftoff; as mass drops, 3*m*g0 < 1.3*m0*g0 when m < 433333 kg, t > 113.5s. So the min() creates a throttle-down event. The spec explicitly says "limited to 3 * m * g0 (throttle)", so implement min. I'll implement it and the plume will reflect it.

Flight duration: burn 200s. With TWR 1.3, net accel ~2.8 m/s² initially... Let's estimate: average mass ~385000 kg, avg thrust capped... Let's just let it run; after 200s burn, coast. Altitude at burnout: rough: a_avg maybe ~ (T/m - g) with T dropping... Let's estimate numerically later. Velocity maybe ~2-3 km/s? Actually with TWR 1.3 and gravity loss, burnout velocity maybe ~3.5 km/s? Let's see: net accel = T/m - g. T=7.007e6 (until 113s), m goes 550k→331k. a = T/m - g: at t=0: 12.7-9.8=2.9; t=100: m=405k, T/m=17.3, g~9.8 → 7.5; t=113: m=333k, T/m=21.0 → 11.2; then thrust drops to 3*m*g → T/m = 3g = 29.4 → a = 29.4 - g(h) ≈ 19.6 constant-ish. Hmm interesting, so after throttle-down, accel ~19.6 m/s². From 113s to 200s (~87s) at ~20 m/s² → adds ~1700 m/s plus earlier. Total maybe ~3.5-4 km/s. Altitude maybe ~40-60 km? Let's estimate: avg a maybe ~12 m/s² over 200s → v ~ 2400 m/s, h ~ 0.5*12*200² = 240 km?? That overestimates because early accel is small. Let's do better: piecewise: 0-113s: a from 2.9 to 11.2, avg ~6.5 → v1 ≈ 735 m/s, h1 ≈ 0.5*6.5*113² ≈ 41.5 km. 113-200s: a≈19.6, v2 = 735+19.6*87 ≈ 2440 m/s, h2 = 735*87 + 0.5*19.6*87² ≈ 64k + 74k ≈ 138 km. Total h ≈ 180 km?? That's above Karman line at burnout. Hmm, that seems high but plausible given the numbers. Actually real Falcon 9 burnout ~200s at ~200km altitude, ~4.5 km/s? No wait, real F9 ascent to orbit takes ~8.5 min with relight. Max-Q at ~11 km/s... no. Real: MECO ~160s, altitude ~90-100km, velocity ~4.5 km/s? Hmm, actually Falcon 9 burnout is around 200s at ~150-200 km. Wait no — Falcon 9 delivers to ISS with second stage; first stage burnout around 80-90 km and ~2.2 km/s horizontal? Let me not worry; our model gives what it gives. The camera/scene must handle up to ~200km. Sky from blue to black at 100km, stars above 70km. Earth curve visible from 200km — camera near rocket, so horizon far.

But wait — the horizontal velocity: with pitch growing to 0.5 rad at 150s and beyond, horizontal accel = T sin(pitch)/m. At pitch 0.5, sin=0.48. The rocket will gain horizontal velocity too. Total speed state. The rocket will fly far horizontally: from 113-200s with pitch up to 0.5, horizontal accel ~ 29.4*0.45 ≈ 13 m/s² → horizontal vel ~ 1000 m/s, distance ~ tens of km. Camera follows. That's fine; we keep the world static and camera moves (rocket at position x, alt). The ground is huge; we can make a large ground plane (say 400km x 400km) with ocean on one side. Fog/haze handles distance. Aerial perspective: use fog that increases with camera altitude? We can adjust scene.fog based on rocket altitude — near the rocket the fog should be thin; but distant ground haze. Actually aerial perspective: distant things paler and bluer. We can implement fog with color matching horizon haze, density low at ground... but as rocket climbs, the ground far away becomes hazier relative to viewpoint? Simplest: keep a fog that scales with camera height: fog near/far adjust. Or use a custom atmospheric effect. I'll use THREE.Fog with color = horizon haze color, and adjust near/far based on camera altitude so that ground features fade appropriately. Also the Sky addon with atmosphere + sun.

Sky: use three/addons/objects/Sky.js. It's a shader-based atmospheric scattering. Drive turbidity, rayleigh, and "up" vector? Sky is a box around camera; to simulate black sky at altitude, we can set the sky material uniforms: rayleigh, mieCoefficient, mieDirectionalG, turbidity, sunPosition. To get black at 100km, we can fade out the sky's effect by... The Sky shader is designed for ground-based. From space it looks white-ish. Alternative: build custom sky shader: gradient from horizon color to zenith blue at low altitude, fading to black with altitude, stars appearing above 70km. The spec says "atmospheric scattering in the sky (e.g. the Sky addon or your own shader)". I'll write my own sky dome shader — more control: color = mix(horizonHaze, zenithBlue, f(elevation)) with altitude-based darkening factor driven by rocket altitude, plus sun disc glow, plus stars (procedural hash) fading in above 70km. Sky dome follows camera. That satisfies "Drive the sky from the rocket's altitude."

Stars: generate a star field via Points or in the sky shader with hash. Shader-based stars in the dome: use direction hash — fine, no external assets. Stars clearly visible above 100km, appear above 70km. starAlpha = smoothstep(70km, 110km, alt). Also make stars fade near sun glow? Keep simple.

Sun: directional light with shadows. Sun position low-ish (morning launch, like real launches ~ morning). Shadows from sun. Use a large shadow camera following the rocket? Shadows on pad at liftoff need shadow camera near pad. As rocket climbs, shadow camera should follow. I'll create a directional light with a shadow camera that I update to follow the rocket (target moves with rocket, light position = rocket + sunDir*distance). Shadow map 2048.

Bloom: UnrealBloomPass via EffectComposer from three/addons. Need RenderPass, UnrealBloomPass, OutputPass. With ACES tone mapping. Note: when using EffectComposer with OutputPass, set renderer.toneMapping = ACESFilmicToneMapping; OutputPass applies tone mapping + color space. Bloom threshold ~0.85, strength ~0.6, radius ~0.4. The flame is emissive bright so it blooms.

Particles: steam/smoke clouds from sprites. Use THREE.Sprite? Many sprites (hundreds) each a draw call — better use THREE.Points with custom shader material, or instanced planes with billboard in shader. Simplest robust: THREE.Points with a ShaderMaterial that billboards points in view space, with soft radial alpha texture generated on canvas. Point size attenuation. Hundreds of points fine. Two systems: ground steam (white, billowing sideways from flame trench, rolling along ground then rising) and exhaust smoke (darker, trailing). Plus flame: a cone/cylinder mesh with emissive shader + a bright core sprite + Mach diamonds (small bright sprites in a row). Flickering point light at plume base lighting pad and rocket.

Contrail: line from trail points — use THREE.Line with LineBasicMaterial (white, transparent) or a ribbon. Spec: "a visible white contrail behind the rocket, drawn from the trail points." Use Line with vertex colors fading. Also add contrail puffs? Keep line + maybe a trail of sprites. Line is fine, plus we can make it slightly thick via multiple lines? LineBasicMaterial linewidth ignored. Could use a ribbon mesh built from trail points (triangle strip facing camera-ish). Simpler: use Line with opacity 0.6 white; plus the exhaust smoke particles handle volume. I'll do a ribbon: build BufferGeometry strip from trail points with width, update each frame. That's nicer. But trail points are world positions of rocket; contrail should persist and drift slowly ("the contrail stays in the sky and drifts slowly"). Drift: apply a slow uniform drift to the ribbon vertices after capture? We can store per-point age and offset by wind*age. I'll store trail points with age and compute drift in shader or CPU. CPU update of ribbon each frame for a few thousand points is fine.

Simplify: trail points array of {x,y,z} world points, one per step() call. At 60fps with speed 10, step called each frame with dt*speed = 0.0167*10=0.167s sim time — one point per frame. Over 200s burn → ~1200 points at speed 10, plus more if step called multiple... The render loop calls step(min(delta,1/30)*speed) once per frame. So trail grows ~1 point per frame. Cap trail length (e.g., keep last 4000 points) to avoid unbounded memory. Spec says "trail emptied (keep the same array object)" — so reset must clear in place: trail.length = 0.

Ribbon contrail: use every point, positions updated; width grows with age; alpha fades with age. Drift: offset = wind * age. Wind maybe (5 m/s horizontal). Also contrail "drifts slowly" — fine.

Camera: 
- Phase 1 (rocket on pad / climbing near pad): low camera near pad looking up. Position ~ (x=-90, y=8, z=60) looking at rocket mid. 
- Once rocket clears tower (alt > ~80m) and t > some, transition to chase cam: position behind and below rocket relative to velocity direction? "the viewer travels with it, close to the rocket (within about 100 m, like a chase plane)". So camera at distance ~80-100m from rocket, positioned opposite to velocity direction (behind), slightly below, looking at rocket. Smooth: lerp camera position toward target with damping.

Compute chase target: direction of velocity in vertical plane: dir = normalize(horizontalVel, verticalVel). Camera pos = rocketPos - dir*dist + up*offset. Keep camera looking at rocket + small lead. Smooth with exponential damping. Also handle pitch: rocket moves along pitch vector: velocity direction = (sin(pitch), cos(pitch)) in the plane. Camera behind along -velDir.

Also allow user orbit? Not required. Keep it simple; maybe allow right-drag orbit via OrbitControls but that conflicts with chase. Skip OrbitControls; but the spec template mentions controls... The user requirements define camera behavior; I'll implement custom. Maybe add slight mouse parallax. Keep simple.

UI overlay: div with T+ time, altitude km, velocity m/s, speed indicator; buttons ×1 ×10 ×30; also keys 1,2,3. Pause maybe spacebar? Not required but nice: Space toggles paused. Spec mentions paused boolean; add Space key.

Scene contents:
- Ground: big plane with procedural canvas texture: green scrub vegetation with patches, plus roads (gray lines) and a concrete apron near pad. Maybe generate a 1024 canvas: base green with noise splotches, draw roads, beach/ocean on one side. Ocean: separate large plane with animated water shader (simple) or MeshStandardMaterial blue with normal-ish via canvas. Ocean on horizon behind pad: put ocean plane beyond shoreline line in the ground texture? Better: ground plane only covers land; ocean is separate big plane slightly below ground level, with animated shader waves (simple sin) and sun specular. Simplest: ground texture includes a sandy beach strip; ocean plane from shoreline to horizon with a custom shader (color gradient + moving noise sparkle). 

- Pad: concrete circular/square pad, flame trench (a long recessed channel under the rocket with dark interior), side walls. Build with boxes: pad deck, trench walls, trench floor. The rocket stands above the trench with the flame going into the trench and steam rolling out both sides.

- Launch tower: lattice structure next to rocket (white/red? typically white or gray). Build lattice from thin boxes/cylinders: 4 vertical columns with horizontal and diagonal braces, a few platforms, a crew access arm / umbilical arm reaching the rocket, a crane? Keep moderate: lattice tower ~80m tall with platforms and an umbilical arm.

- Lightning masts: 3-4 tall lattice masts (~90m) around pad, with small spheres on top, connected by thin wires (catenary lines) to the tower maybe. Use cylinders for masts with cross braces, or simpler: tapered box lattice via repeated geometry. To keep code manageable, write a helper makeLatticeTower(width, height, braceColor) returning a Group using merged cylinders? Merging: use BufferGeometryUtils.mergeGeometries from addons. That's allowed (three/addons/). I'll use it to keep draw calls low.

- Buildings: low white/gray boxes around with flat roofs, roads (dark gray planes with dashed line texture?), a crawlerway (wide road). Procedural canvas texture for roads could be part of ground texture. I'll draw roads into the ground canvas texture: a crawlerway from pad to the building area, and a road to the beach road. Buildings: a few boxes with slight color variation, plus a big VAB-like building far away (the Vehicle Assembly Building is iconic — a huge rectangular building). Add a large box with "VERTICAL ASSEMBLY BUILDING"? Text via canvas texture on the building maybe. Nice touch: big white box ~ 160m tall in distance. Cape Canaveral: pad at the coast, ocean to the east. I'll place ocean to -X or +Z? Let's say ocean is to the +X? The rocket ascends with pitch growing in +X direction (horizontal velocity along +X). Real launches fly over the Atlantic (east). So put ocean to the +X side beyond the beach. Camera chase will look along flight path toward ocean — good, view of coast and curve of Earth.

Coordinate system: rocket at origin area; flight plane is X-Y (vertical = Y). Rocket moves +X as pitch grows. Ocean plane for x > shoreline (x > ~8000m?). Ground plane 200km? Fog will hide far stuff. Let's set: ground plane 300km x 300km centered maybe at x=+50km? Simpler: one huge ground plane 400x400 km centered at (50000, 0, 0)? Hmm, keep centered at origin covering x in [-150k, 250k], z in [-200k, 200k]. Beach line at x = 6000 (6 km from pad). Ocean from x=6000 to +250k. Ground texture drawn on 2048 canvas mapping 400km → too low resolution near pad. Better: near-pad detail via a separate higher-detail apron mesh around pad (concrete texture canvas 1024 for a 2km area), and the big ground plane with low-detail texture (2km per pixel-ish). The big plane 400km with 2048 texture = 195m/px — blurry but distant; near pad we place the detailed apron. Also add scattered trees? Procedural: use InstancedMesh of small cone/sphere trees over land for scrub. Thousands of instanced cones — cheap and adds realism. Yes: InstancedMesh with ~6000 trees scattered (avoid pad area, roads, beach). Trees as two cones + trunk? Use single cone with dark green color variation via instance color. Scrub = low bushes: use icosahedron squashed? Cones fine (pines). Florida scrub: palmetto — low. Mix: some bushes (flattened spheres) and some pine cones. Keep one InstancedMesh of a "bush" (icosahedron scaled) and one of "pine" (cone). 

Buildings: a handful of boxes near the road, plus the VAB at like x=-3000? VAB is ~5km from pad. Put at (-4000, 0, 300)? It should be visible in the low camera shot. Size 200x160x100? Real VAB: 160m tall, 156m wide, 218m long... actually 526 ft tall (160m), 716ft long (218m), 516ft wide (156m). Place at distance ~4km. With haze it'll look right.

Also a water tower, fuel spheres (LOX/LH2 spheres are iconic at the pad) — add 2 white spheres near pad. 

- Flame trench: rocket sits above trench; trench is a channel along X under the rocket, open at both ends. Steam particles spawn at trench exits rolling sideways along ground, plus some around pad base. 

Now the rocket model (Falcon-9-like, 70m tall, 3.7m dia):
- Stage 1: cylinder r=1.85, h=41m, white with canvas texture: "FALCON 9" lettering + US flag + black band near top? F9 has black/white: interstage black? Actually F9: white body, interstage section white with black band? The top of S1 interstage is white; S2 white; nosefairing light gray/white. There's a black band? F9 has a black stripe? Hmm — "white body with a visible interstage and a darker band" — so add a darker band (e.g., the classic black/white roll pattern? F9 doesn't have black bands like Atlas). I'll add a subtle dark gray band at the interstage top and engine cover. Fine.
- Interstage: cylinder r=1.85 h=6m slightly darker (light gray) with grid fins? Grid fins at top of S1: thin boxes with lattice texture — add 4 small grid fin panels (dark) near top of stage1. 
- Engine section: S1 bottom with 9 nozzles: one center + 8 octahedral? Model as 9 small cone nozzles (truncated cones) dark metallic, arranged 1 center + 8 in circle. Engine section base: slightly darker cylinder.
- Stage 2: cylinder r=1.85 h=12m white, with single engine nozzle (Merlin vacuum, larger bell) visible below interstage? S2 nozzle hidden inside interstage mostly; show small nozzle under S2.
- Nose fairing: cone/rounded — use a cylinder + cone or a lathe; light gray, height ~12m. Total: 41+6+12+12 = 71m ≈ 70m. 
- Markings: canvas texture wrapped on S1: white base, "SPACEX" black lettering? F9 says "SPACEX" on S1 and flag + "Falcon 9" on S2? Actually F9: S1 has "SPACEX" vertical text and a US flag; S2 has "Falcon 9" and flag. I'll draw on canvas: flag (simple stars&stripes rect), "SPACEX" text. Text on cylinder texture: draw horizontally, it wraps. Good enough.
- Materials: MeshStandardMaterial (or Physical) white with slight roughness, metalness 0.1; engine nozzles metalness 0.9 roughness 0.35 dark.

Rocket group origin at base (y=0 at bottom of S1). The rocket group position: (0, padHeight, 0). Physics: alt = y above pad? "the rocket cannot go below the pad" — alt is altitude above pad top; world y = padTop + alt. I'll define padTop = 0 for physics and put rocket group at y=alt. Simpler: physics y = alt directly, and the pad surface at y=0. The scene pad deck top at y=0. Rocket mesh base at y=0 → rocket group y = alt. Good: world y == alt. trail points = rocket position (world). Camera etc consistent.

Rocket pitch orientation: rocket group rotation.z = -pitch (rotating toward +X). Since flight plane is X-Y, rotation about Z axis. Thrust vector along rocket axis.

Physics EOM in 2D (x horizontal, y vertical):
- a_y = T*cos(pitch)/m - g(y)
- a_x = T*sin(pitch)/m
- v += a*dt; pos += v*dt; clamp y >= 0.
- vel = ? state: t, alt=y, vel: I'll report horizontal? Let me decide: vel = Math.hypot(vx, vy)? and speed = same? Ugh.

Decision: state().vel = vertical velocity? The overlay shows "velocity" — for a launch, velocity usually means total. I'll set vel = total speed (m/s) and speed = same value? Redundant but harmless. Hmm, "state(): { t, alt (m), vel (m/s), acc ..., pitch (rad), speed }" — maybe "speed" is the playback speed! Look: "state().speed returns the current value" — YES! Re-read: "Playback speed ... state().speed returns the current value". So state().speed is the playback speed (1/10/30), NOT velocity! Great — so vel is the flight velocity (m/s), speed is playback speed. And state() returns {t, alt, vel, acc, pitch, speed} where speed = playback speed. 

So state().vel = velocity magnitude (or vertical?). I'll make vel = total speed magnitude of flight. Display in overlay. And state().speed = playback timescale. reset() clears viewer's choice → speed back to default (1 then 10 after t<10? The default: "It is 1 for the liftoff (t < 10 s) and then 10, unless the viewer chose a speed"). So default behavior: speed = t<10 ? 1 : 10, unless user chose 1/10/30 which persists until reset. If user chose x1 explicitly, then it stays 1 even after 10s? "unless the viewer chose a speed: keys 1,2,3 set x1,x10,x30... reset() clears the viewer's choice." So user choice overrides the default schedule. state().speed returns current.

Implement: this.viewerSpeed: number|null = null. currentSpeed = viewerSpeed ?? (t<10?1:10).

step(dt): substeps of <=0.02: n = ceil(dt/0.02), h = dt/n. For each substep: integrate. After all, push trail point (one per step call): trail.push({x,y,z}) — world point of rocket: (x, alt, 0)? The rocket is a 3D scene; trail points {x,y,z} — use rocket world position (x, y, z) with z=0 (flight in X-Y plane). Maybe offset to rocket center of mass (mid rocket)? Use the rocket's position (base? center?). I'll use the rocket group's position plus maybe nose? Use center of rocket: (x, y + 30, 0)? Hmm "world points of the rocket" — I'll use the rocket base position + small offset; simpler: the group position (base). For contrail visual, attach at rocket center of mass looks better; but trail spec just needs points. I'll store the rocket's world position (base) — but contrail drawn from trail points would start at pad. The visual contrail should start at the rocket. I'll draw the visual ribbon from the same trail points but rendered from rocket center? Mismatch. Alternative: store trail points at rocket center (x, y+35*cos? ...) — the rocket moves/rotates; center = pos + up-vector*35 rotated by pitch. Compute center = base + R(pitch)*(0, 35, 0). That's a world point of the rocket. Good: trail stores center point; rocket base at physics position. 

Cap trail: if length > 6000, shift? shift() is O(n) but ok occasionally; or splice old. I'll do: if (trail.length > 8000) trail.splice(0, 2000). Keeps same array object.

acc: net vertical acceleration = a_y of last substep.

Now rendering details.

Renderer: antialias true, toneMapping ACESFilmic, exposure ~0.6-0.8 (Sky is bright; typical sky example uses exposure 0.5). With bloom composer: RenderPass, UnrealBloomPass, OutputPass. setPixelRatio min(devicePixelRatio, 2). Shadows: PCFSoft.

Sun: direction — morning sun from the east-southeast? Ocean is +X (east). Sun over ocean would backlight... Launch photos often sun from behind/side. Let's put sun direction from (−0.4, 0.35, 0.6) normalized? Shadows cast toward +X... The camera at start looks toward pad from the beach side? Low camera near pad looking up at rocket: place camera at (-120, 6, 90) looking at (0, 40, 0). Sun from (-0.5, 0.4, 0.55): lights the rocket from the west-south, camera sees lit side. OK.

Shadow camera: follow rocket: light.position = rocketPos + sunDir*300; light.target.position = rocketPos... but at liftoff we want shadows on pad: rocket at pad, fine. Shadow camera ortho bounds ~150m near rocket, but the tower is 80m tall and pad large; bounds 200. Update each frame: light.target needs updateMatrixWorld. I'll add light.target to scene and update positions.

Sky dome: custom ShaderMaterial on a big sphere (radius 1000km? must contain camera up to ~200km and stars). Make sky sphere radius 1e6, follows camera x/y/z (position.copy(camera.position)). Side: BackSide, depthWrite false, fog false. Uniforms: sunDirection, altitudeFactor (rocket alt), turbidity-ish. Fragment: 
- dir = normalize(vWorldPos - cameraPosition) — use vDir from position.
- elevation = dir.y.
- Base sky color: Rayleigh-ish: mix(horizonColor, zenithColor, pow(max(elevation,0), 0.6)). Horizon color pale blue-white (haze), zenith #2a6fd6-ish. Below horizon: darken to ground haze.
- Sun: disc + glow: d = dot(dir, sunDir); disc = smoothstep(cos(0.001)...) with ACES-ish; glow = pow(max(d,0), 350)*... plus forward scattering halo pow(8)*0.15.
- Altitude darkening: skyDark = 1 - 0.9*exp(-alt/45000)? We want black at 100km: factor = smoothstep-based: darkness = 1 - exp(-max(alt-20000,0)/30000)? At alt=100km: exp(-2.5)=0.08 → mostly black. At 70km: exp(-1.67)=0.19 → still fairly blue but dimmed; stars alpha = smoothstep(65km, 100km, alt) * (1 - sunProximity?). Stars: hash(dir * 300) — cell noise: use fract(sin(dot(floor(dir*300)...))) — 3D hash on direction quantized: p = floor(dir * 500); h = hash(p); star = smoothstep(0.998, 1.0, h) * twinkle? Also make star points roundish via distance to cell center. Simpler: use high-frequency hash and threshold. Add slight blue/red star colors. Multiply by starAlpha and by (1-daylight?) — stars visible in daytime near space due to black sky; fine.

Also the sky must be affected by tone mapping — ShaderMaterial output not tone-mapped by default unless we include tonemapping_fragment. With OutputPass, tone mapping applied in post to the whole frame — good, everything gets ACES. Actually with EffectComposer + OutputPass, renderer.toneMapping should be set and OutputPass reads renderer.toneMapping. In three 0.160, OutputPass uses the renderer's toneMapping settings. RenderPass renders to float? The composer render targets are UnsignedByte by default which clips HDR before bloom... UnrealBloomPass examples use HalfFloatType frame buffers. In newer three, EffectComposer defaults to HalfFloatType (since r152-ish, EffectComposer defaults HalfFloatType). Yes — as of r152+, EffectComposer uses HalfFloatType render targets by default. Good: HDR bloom works, OutputPass tone maps.

Set renderer.toneMapping = ACESFilmicToneMapping; exposure 0.65.

Ocean: big plane (or a disk) from x=6000 to +250k, z ±200k, y=-8 (below ground? beach slopes). Simple: ocean plane y = -6, with custom shader: normal perturbation via moving noise, color deep blue, sun specular glint, and aerial perspective handled by fog? ShaderMaterial doesn't apply fog unless coded. I can include fog manually: mix(color, fogColor, fogFactor) using distance from camera. I'll implement manual fog in ocean shader and sky shader (sky no fog). Or use MeshStandardMaterial with onBeforeCompile? Custom shader is fine and predictable. Ocean shader: base color mix(deepBlue, horizonBlue, fresnel?), specular: blinn with sun dir, plus wave sparkle: n = sin/noise from uv*time. Keep moderate.

Actually simpler and still nice: MeshPhongMaterial for ocean with a canvas-generated normal map? No textures allowed? "procedural textures (canvas or shader)" allowed — canvas-generated is fine (no network). I could generate a noise normal map via canvas. But time; custom shader ocean is ~40 lines. Go custom.

Ground: big plane with canvas texture 2048², repeat 1 (maps whole 400km): draw: base scrub green (#3f5a2e-ish with variation splotches), sandy beach strip near x=6000, darker vegetation patches, a couple of roads (light gray with darker edges), the crawlerway, cleared areas around pad (concrete gray region drawn in ground texture too, plus actual pad meshes). Because resolution near pad will be poor, overlay a detailed apron: a 4km x 4km plane at y=0.02 with its own 1024 canvas (concrete with expansion joints, tire marks, painted markings). Also hazard/stripe? Keep clean.

Fog: THREE.Fog(color horizonHaze, near, far). Adjust near/far with camera altitude: when rocket high, ground far away should fade — but also we want aerial perspective. Set fog near = 2000, far = 120000? At rocket alt 200km, the ground 100km away would be fully fogged → white. That's actually plausible (haze). But it might gray out the ocean too much. Alternatively scale fog with camera height: far = max(15000, camAlt*0.9)? Hmm. Aerial perspective: distant things paler and bluer — fog does that. I'll set fog dynamically: near = 3000 + camAlt*0.15, far = near + 90000 + camAlt*1.2. Something smooth. Fog color = haze color that also lightens with altitude? Keep constant pale blue.

But fog on the rocket itself (close) negligible. Trees far away fade. Good.

Clouds: a few big soft cloud sprites in the sky for realism? Optional; add ~10 billboard cloud sprites (canvas radial blobs) at high altitude far away, subtle. Nice but optional — include a few, cheap.

Now particles systems.

Steam/smoke: one Points system with custom shader:
- Attributes: position (spawn), aVel (initial velocity), aBirth (time), aLife, aSize, aSeed, aType (0 steam white, 1 smoke gray).
- Uniforms: uTime, uPixelRatio, uGrav? 
- Vertex: age = uTime - aBirth; if age > aLife → size 0 (hide). pos = position + aVel*age + vec3(0, -0.5*g*t²? steam buoyant: + buoy*age²) + turbulence sin. size grows with age: aSize*(0.6+age*0.8). alpha: fade in fast, out slow.
- Fragment: soft circle via texture or computed: d = length(gl_PointCoord-0.5); alpha *= smoothstep(0.5,0.1,d). Color: mix white→light gray for steam; smoke darker gray-brown. Blending: NormalBlending with depthWrite false. For glow-ish flame use additive separate system.

CPU vs GPU: fully GPU with uTime = sim time? The plume should continue when paused? When paused, step not called; render continues; particles keyed to sim time freeze — good, pause freezes everything. Use sim time for particle age: pass uTime = state().t. Spawn: emit rate depends on thrust; we need to spawn particles each frame from CPU into attributes. Approach: pre-allocate buffer of N=4000 particles with ring buffer: each frame, emit k particles at plume base world position with random velocities; write into attribute arrays at cursor; needsUpdate = true (whole buffer update — 4000*3 floats fine).

Emit logic in render loop (or in step? better in render loop but tied to sim time; if paused skip). Emit at rocket nozzle world position: compute from rocket group: base + rotated (0,0,0)... nozzle plane at y=0 (base), 9 positions. Emit 2-6 per frame scaled by thrust. Velocities: downward cone: mostly -Y with spread, speed 30-80 m/s initially? Real exhaust ~ km/s but visual: fast then decelerate; we fake with drag: in shader, vel *= (1 - drag*age) → pos += vel*(1-exp(-drag*age))/drag... simpler: apply exponential decay in shader: pos = p0 + v0*(1-exp(-k*age))/k + up*buoy*age. Good.

Steam from flame trench: spawn at trench exits (x=±25, y=1, z=0) with outward +X/-X and +Z spread velocities, slow (5-15 m/s), long life (6-10s), big size (20-40m growing to 80m), white. Also some spawn along pad edge. These roll sideways then rise: buoy term.

Smoke from plume: darker, spawned at nozzle with downward velocity, life 4-8s, size grows, slight +X drift with wind.

Total particles: steam 2500 + smoke 2500 + plume sparks? Flame: separate additive system: short-lived bright particles (life 0.3-0.6s) emitted at nozzles with high speed, additive blending, color white→orange by age. Plus Mach diamonds: 4-5 small bright sprites spaced along plume axis below nozzle? Mach diamonds appear in the plume (above nozzle in exhaust). Place small glowing diamonds (sprites) at intervals below the rocket moving with plume — visually: attach to rocket group below nozzle, positions y=-8,-16,... with pulsing emissive. Cheap and effective.

Plume mesh: a cone/cylinder with additive shader: length grows with altitude (air thins → plume expands: "the plume grows longer and wider as the air thins"). Plume length L = base*(1 + alt/8000) capped. Use a cylinder (open) with vertex shader radius expanding with distance from nozzle + noise flicker, additive, alpha fading at end. Plus inner core: smaller brighter cone. Plus a big soft glow sprite at nozzle.

Plume light: PointLight (color orange-white, intensity flickering 2-6e6? In three 0.160, physically correct lights: useLegacyLights default false → PointLight intensity in candela; intensity ~ 1e6 with distance and decay 2. I'll set intensity flicker between 2e5..8e5, distance 500, decay 2. Position at nozzle, parented to rocket. This lights pad and rocket — flickering. 

Contrail ribbon: from trail points (rocket center positions). Build BufferGeometry with 2*(N) vertices; each frame update positions: for each point i, age = t - point.t; width = 1.5 + age*1.2 (grow), offset perpendicular in flight plane: perp = (−velDirY?, ...). In 3D, perp to velocity in X-Y plane: perp = normalize(cross(velDir, (0,0,1)))? velDir in XY plane: perp = (-velDir.y, velDir.x, 0)? Wait cross((vx,vy,0),(0,0,1)) = (vy*1-0, 0-vx*1, 0) = (vy, -vx, 0). Normalize. Ribbon vertices: p ± perp*width. Also drift: p += wind*age (wind = (2,0.1,0.5)? slow). Alpha fade with age: use vertex colors with transparent material (LineBasicMaterial doesn't do per-vertex alpha; use custom shader or vertexColors with additive?). Simplest: ShaderMaterial for ribbon with attribute alpha; or use MeshBasicMaterial with vertexColors and transparent, opacity global; per-vertex alpha needs custom shader. Write small ShaderMaterial: color white, alpha = aAlpha * uOpacity, additive-ish? Normal blending white. Also depthWrite false. Fine.

Trail points need timestamps: store {x,y,z,t}. Spec says trail: array of {x,y,z} — extra key t is fine? "trail: array of {x, y, z} world points" — adding t might break strict tests that iterate? Unlikely to break; but to be safe, keep trail entries exactly {x,y,z} and keep a parallel array of times internally for the ribbon. Yes: parallel Float32Array/JS array of times, internal.

Ribbon max points: reuse same buffer as trail count; cap 8000 → ribbon 16000 verts, fine.

Also "the contrail stays in the sky and drifts slowly" — with wind drift in ribbon update. Good.

Camera details:
- camState: mode 'pad' → 'chase'. Transition when rocket alt > 120 (cleared tower ~ 85m + margin) AND t > 5? Also allow manual? Keep automatic.
- Pad cam: fixed pos P0 = (-110, 7, 85)? looking at rocket (0, 45, 0). As rocket rises, lookAt follows rocket y*0.9. Slight handheld sway? Keep stable.
- Chase: desired pos = rocketCenter - velDir*90 + (0, -15, 0)? "close to the rocket (within about 100 m)". distance ~ 85. Also keep camera from going below ground: clamp y >= 5. When rocket pitches over (pitch → 0.5+), velDir has big horizontal component; camera behind → looks at rocket and the horizon/ocean/space ahead. 
- Smooth: pos += (desired - pos) * (1 - exp(-dt*2.5)); lookAt target similarly damped: lookAt rocket center + velDir*20.
- Also FOV: 55.

The camera during pad phase at y=7 with fog near 3000 — fine.

Bloom: UnrealBloomPass(resolution, strength 0.55, radius 0.5, threshold 0.8). The sun disc in sky shader will bloom nicely; flame blooms.

Now UI: overlay div top-left: 
```
T+ 00:00:00.0
ALT 0.0 km
VEL 0 m/s
SPD x10 [buttons 1x 10x 30x]
```
Styled monospace, dark translucent background. Buttons call setSpeed(1/10/30). Keys: '1','2','3' set; ' ' toggle pause; 'r' reset? Add 'r' resets flight (nice). Also show "PAUSED" when paused.

Physics check — will the rocket actually fly far? Let me quickly estimate horizontal: pitch at 150s = 0.5; thrust cap phase from 113s. Horizontal accel = T sin(p)/m. In cap phase T=3mg → a_x = 3g sin(p) ≈ 3*9.8*0.48 ≈ 14 m/s² at 150s. From 150→200 (50s): a_x ~ 14→? pitch at 200: 0.5+0.9*(1-exp(-50/400))=0.5+0.9*0.117=0.606, sin=0.57, a_x=3g*0.57≈16.8. So horizontal vel at burnout ≈ avg ~15*87 ≈ 1300 m/s. Horizontal distance ≈ 0.5*15*87² ≈ 57 km. Vertical at burnout ~2400 m/s, alt ~180km (from earlier estimate). Then coast: gravity decel ~9.8→ smaller; apogee maybe 200-300km. The sim runs indefinitely after burn (coast). Ballistic arc: with vy=2400, h=180km, it'll rise a bit more then fall. The camera follows; after burnout maybe keep going until it falls below... it will eventually come down; fine, user can reset. Also we could end sim at some point; no need.

Wait, but with h=180km at burnout and g(h) reduced, gravity loss small. OK.

Hmm, one concern: with such high altitude quickly, the "curve of the Earth" view: at 200km, horizon dip ~ sqrt(2*R?) — the horizon is 1.1°*sqrt(h_km)... dip angle = acos(R/(R+h)) ≈ sqrt(2h/R) rad = sqrt(2*200/6371000)=0.0079 rad=0.45°. Slight. Sky black above 100km. Stars visible. The ground 200km away fully fogged white? Fog far maybe 250km at that altitude — ground edge visible? Ground plane 400km wide centered at x=50km: extends to x=250km; rocket at x~60-100km, looking +X sees ground to 250km then sky dome below-horizon color. The ocean plane extends to 250km too. The horizon line where ground meets sky dome: since sky dome below-horizon is dark ground-ish haze, might look OK. To sell "curve of the Earth", could add a subtle earth curvature... Real curvature at these altitudes is subtle; fine.

Maybe reduce flight params? No — spec defines them; follow spec.

Actually wait: re-check thrust cap: "Thrust: T = 1.3 * m0 * g0 (thrust-to-weight 1.3 at liftoff), limited to 3 * m * g0 (throttle)". Yes min().

Let me also double check mass flow: linear from m0 to dry over 200s → flow = 330000/200 = 1650 kg/s. Exhaust velocity implied: T = m_dot * ve → ve = 7.007e6/1650 = 4246 m/s — plausible for Merlin (3400 actual, but fine).

Now code structure per the system prompt:
- Single state object at top, helper functions.
- Blocks with comment dividers:
1. Imports.
2. CONFIG / state object / helpers.
3. Renderer/Scene/Camera/Controls setup.
4. Lighting & materials & geometries (all centralized).
5. World generation (ground, ocean, pad, tower, masts, buildings, trees, rocket) & scene.add.
6. Physics (rocket object with reset/step/state/trail/paused).
7. Effects (flame, particles, contrail, plume light).
8. Camera logic.
9. UI overlay & input.
10. Animation loop (renderer.setAnimationLoop), resize, expose window.__ready.

"keep only empty-shell placeholders at the top, and defer real initialization and the very bottom" — they want function declarations and an init() called at bottom. I'll structure: const S = {} state; function declarations for everything; at bottom: init(); animate loop start. But top-level const for materials etc. — the instruction says centralize assets in dedicated block before generation logic. I'll do a hybrid: top-level `const` declarations in proper order (no TDZ issues since order is correct), functions hoisted. Since it's a module executed top-to-bottom, as long as I define before use, fine. The system prompt wants: single state object + helpers → renderer/scene/camera → lighting/materials/geometries → generation+scene.add → animation → interaction → rAF. I'll follow that with comment dividers, using function declarations and a final init call at the very bottom. To be safe with TDZ, I'll declare shared things inside an `S` object and assign in init functions, or just top-down consts. I'll use top-down consts (define before referencing) — simplest and compile-safe. But they explicitly ask "keep only empty-shell placeholders at the top, and defer real initialization and the first call to the very bottom of the file". Hmm. I'll do: top: `const S = { ... }` state shell + function declarations for everything (init functions). Bottom: call init() which does all steps in order, then start loop. Materials/geometries created inside init functions assigned to S. That satisfies both: no TDZ (functions hoisted, assignments at call time), single state object, init at bottom.

But "Centralize assets: instantiate all materials/geometries once in a dedicated block" — I'll have createMaterials() and createGeometries() called first inside init, stored in S.mats / S.geos.

Let me now write the code carefully.

Key snippets:

Sky shader:

```glsl
varying vec3 vDir;
uniform vec3 sunDir;
uniform float uAlt;      // rocket altitude m
uniform float uTime;

float hash13(vec3 p){ p = fract(p*0.1031); p += dot(p, p.zyx+31.32); return fract((p.x+p.y)*p.z); }

void main(){
  vec3 dir = normalize(vDir);
  float elev = dir.y;
  // base gradient
  vec3 zen = vec3(0.10, 0.28, 0.62);
  vec3 hor = vec3(0.75, 0.82, 0.92);
  float t = pow(clamp(elev, 0.0, 1.0), 0.55);
  vec3 sky = mix(hor, zen, t);
  // below horizon: dim
  sky = mix(vec3(0.35,0.38,0.42), sky, smoothstep(-0.08, 0.02, elev));
  // sun disc + glow
  float sd = dot(dir, sunDir);
  float disc = smoothstep(0.99995, 0.99999, sd); // ~0.57°... too big? sun angular radius 0.00465 rad cos~0.999989
  ...
}
```

Sun disc: cos angular radius of sun ≈ 0.00465 → cos(0.00465) ≈ 0.9999891. smoothstep(0.99995,0.99999,sd) gives disc ~ visible. With ACES and bloom it'll glow. Add corona: pow(max(sd,0), 800)*0.3 + pow(max(sd,0), 8)*0.08 (forward haze).

Altitude darkening: 
```
float dark = 1.0 - exp(-max(uAlt - 15000.0, 0.0) / 25000.0);
sky = mix(sky, vec3(0.004,0.006,0.012), clamp(dark,0.,1.));
```
At 100km: exp(-(85000)/25000)=exp(-3.4)=0.033 → dark=0.967 → nearly black. At 70km: exp(-2.2)=0.11→dark 0.89?? too dark for 70km — sky should still be blue-ish at 70km from space view? Actually from 70km looking at the sky, space is black and horizon glows; the zenith sky is quite dark already. But our sky dome is a backdrop as seen from camera at rocket altitude looking around — at 70km the sky should be largely black with a bright horizon band. Hmm, but spec: "Stars must appear above about 70 km and be clearly visible above 100 km" and "from blue at the ground to black at 100 km". So at 70km sky still mostly blue but stars start. My dark curve: at 70km dark=0.89 → too black. Adjust: dark = 1 - exp(-max(alt-40000,0)/40000): at 70km: exp(-0.75)=0.47→dark 0.53 (half-darkened, plausible transition); at 100km: exp(-1.5)=0.22→dark 0.78; at 150km: exp(-2.75)=0.064→0.94; at 200km: 0.97. "Black at 100km" — 0.78 dark is not black. Use /25000: 100km: exp(-2.4)=0.09→0.91 dark; 70km: exp(-1.2)=0.30→0.70. Hmm. Compromise: smoothstep(40km,110km,alt) mapped to dark factor 0→0.97: dark = 0.97*smoothstep(40000,110000,uAlt). At 70km: smoothstep(40,110,70)=0.36→dark 0.35; at 100km: smoothstep=0.914→0.886; at 120km+: ~0.97+. Plus stars fade in smoothstep(60km,100km). And maybe keep a thin bright horizon band that persists (atmospheric limb) — realistic: from space, looking horizontally you see bright blue line. Our gradient handles that via elevation.

Also multiply sky brightness overall by nothing (tone mapping handles).

Stars: 
```
vec3 sp = dir * 250.0;
vec3 cell = floor(sp);
float h = hash13(cell);
float star = smoothstep(0.9975, 1.0, h);
// make it point-like: distance to random point in cell
vec3 c = fract(sp) - 0.5;
float d = length(c);
star *= smoothstep(0.5, 0.1, d);
```
Hmm hash per cell gives star if h>threshold at cell center-ish. Add twinkle: *(0.7+0.3*sin(uTime*3+h*40)). Multiply by starAlpha = smoothstep(60000, 95000, uAlt). Also fade stars near sun glare: *(1 - 0.7*discGlow). Color: mix(vec3(0.8,0.85,1), vec3(1,0.9,0.75), hash) — subtle.

The sky sphere: radius 4e6 (4000km) — beyond far plane? Set camera far = 1e7. Camera near 0.5. Rocket 70m with near 0.5 fine. Depth precision: near 0.5 far 1e7 → z-fighting risk for ground details; set near = 1.0? Camera near pad at y=7, ground at 0 — near 1 fine. Use near 0.5, far 8e6, logarithmicDepthBuffer false. Ground plane at 400km within far. OK.

Sky mesh follows camera; render order: render sky first (renderOrder = -1, depthWrite false, depthTest true? If depthTest true and drawn first with depthWrite false, ground will overwrite. Fine.)

Fog: scene.fog = new THREE.Fog(0xc8d4e2, 4000, 200000)? We'll update per frame based on camera altitude: fogNear = 3000 + camAlt*0.2; fogFar = fogNear + 60000 + camAlt*1.5. At camAlt 200km: near 43000, far 343000 — ground 100km away slightly fogged. Hmm but we want distant paler. OK.

Fog color should match horizon haze: 0xcfd9e6.

Ocean shader with fog: include uniform uFogColor, uFogNear, uFogFar updated per frame; or just use material.fog = true with ShaderMaterial and include fog chunks — easier to write chunks manually. I'll write custom shader with manual fog using same uniforms; update uniforms each frame from scene.fog values.

Ocean vertex: pass world pos. Fragment: 
```
vec3 n = normalize(vec3(sin(x*0.11+t)*0.06 + sin(x*0.031+1.7)*0.08, 1.0, cos(z*0.13+t*1.1)*0.06));
vec3 V = normalize(cameraPosition - wpos);
float fres = pow(1.0 - max(dot(n,V),0.0), 3.0);
vec3 deep = vec3(0.015,0.08,0.16); vec3 skyRef = mix(vec3(0.5,0.62,0.75), vec3(0.75,0.82,0.9), ...);
spec = pow(max(dot(reflect(-sunDir,n), V),0.), 600.) * 3.0;
color = mix(deep, skyRef, fres*0.8) + spec;
fog mix by distance.
```
Good enough; animated gently.

Ground canvas texture (2048): 
- fill #46603a (scrub). Add noise: many random ellipses of varying greens (#3c5530, #4f6b3d, #5a7442, #6b7f4a dry). 
- Beach: along x corresponding to shoreline: fill sandy #c9b48a band with noise.
- Roads: draw dark gray lines: crawlerway from pad (center-ish) toward -X and a road along beach; plus a road to buildings. Since texture maps whole 400km, roads drawn in world→uv. Map: plane 400km centered at (50000,0,0)? Let me define ground plane size 500km (x: -200k..300k? ) hmm. Let's set ground plane width 600km (x from -250k to 350k), depth 400km, centered at (50000, 0, 0). Texture uv: u = (x+250000)/600000, v = (z+200000)/400000. Draw with that mapping. Roads: crawlerway from pad (0,0) to VAB (-4000, 300?) hmm VAB at (-4000,0,400)? Let me place: VAB at (-3500, 0, 200), size 220(x)×160(y)×160(z)? Real VAB footprint 218×156. Place at (-3500, 80, 300). Roads: from pad to VAB, from pad south to a road along z=+1500 to beach, etc. Also launch complex buildings, lightning mast wires.

Also draw the pad apron concrete in ground texture (light gray square 400m) plus actual 3D pad meshes on top.

Detailed apron mesh: 3km×3km plane at y=0.05 with canvas 1024: concrete with joints grid, stains, painted road markings, a "no step" etc. Also the pad itself: 60m×60m concrete with hole for trench.

Flame trench: under rocket, along X: length 40m (x -20..20), width 8m (z -4..4), depth 6m (y -6..0). Walls: two long boxes (side walls) and end caps? Open ends at x=±20 where steam exits. Floor at y=-6 dark. Rocket base at y=0 stands over trench. Actually F9 pad: the trench is under the MLP with the rocket on top; flame goes through holes. Our simple open trench fine.

Pad structure: 
- deck: box 70×2×70 top at y=0 (center y=-1). Concrete texture.
- trench walls: boxes from y=-6..0 at z=±4, x -20..20; floor box at y=-6.
- Also a service structure? The launch tower: lattice at x=-12 (avoid rocket r=1.85), z=0? Place tower at (-14, 0, 0), footprint 8×8, height 85m. Lattice: 4 corner columns (box 0.6), horizontal braces every 6m (4 sides), diagonals. Use merged geometry via BufferGeometryUtils.mergeGeometries with many BoxGeometries — could be heavy (85/6≈14 levels × (4 horiz + 4 diag) ≈ 112 boxes + 4 columns) fine merged. Plus 3 platforms (boxes 9×0.5×9) at y=30,55,80, and an umbilical arm: box from tower to rocket at y=60: 12×1.2×1.2 plus a white room box at end. Also a crane? skip.

Lightning masts: 3 masts at radius ~30m around pad: positions (25, 0, 25), (25,0,-25), (-25? tower side) maybe ( -5, 0, 30)... place 4: (28,0,28),(28,0,-28),(-28,0,28)? tower at -14,0,0 occupies; masts at (28,28),(28,-28),(-28,-28)? and one at (28, 0, -28)... choose 3: NE, SE, SW relative: (28,0,28),(28,0,-28),(-28,0,-28). Height 90m, lattice thinner (0.35), top sphere r=0.8 copper. Wires: catenary lines from mast top to tower top and to each other: use QuadraticBezierCurve3 sag, TubeGeometry thin or Line. Lines with LineBasicMaterial dark — fine (thin). Use TubeGeometry radius 0.05 for visibility? Lines are 1px; at distance ok. I'll use Line with opacity.

Buildings: 
- VAB: box 218×160×156 at (-3500, 80, 300), color #d8d8d2, with canvas texture? Add simple stripe + "NASA" text? Could add canvas texture with big letters "ASSEMBLY" — maybe skip text, add slightly darker roof and a door. Keep simple box + roof box.
- Some tanks: two big white spheres (r=15) on concrete bases at (800, 0, 350) and (900,0,420) — LOX/LH2.
- Low buildings: 6-10 boxes scattered along roads (x 500..2500, z ±800), heights 6-20, colors #cfcfc8/#b8b8b0.
- Water tower: cylinder + sphere at (1500, 0, -600).

Trees: InstancedMesh cone (r=3,h=12) dark green, count 4000, scattered x in [-200000? no—near area] Let's scatter within x -30000..30000, z -30000..30000 avoiding pad (dist>400 from origin), buildings, beach (x>5500 skip), roads (skip if near z=1500 line? simple: skip if |z-1500|<30 and x in range; fine to skip checks—trees on road look bad; do a couple of cheap checks). Scale random 0.7-1.6. Another InstancedMesh: bush (icosahedron r=2 flattened) 5000, similar distribution. Instance color variation via setColorAt.

Now rocket build (group, origin at base center):
- Materials: whitePaint (color 0xf2f3f5, roughness 0.35, metalness 0.05, clearcoat? use MeshStandardMaterial), darkBand, engineMat (0x3a3d42, metal 0.85, rough 0.4), nozzleMat (0x6a6d72, metal 0.9, rough 0.35), fairing (0xdfe2e6).
- Textures: canvas 1024×512 for S1: white bg, black "SPACEX" text vertical? On F9 the S1 has "SPACEX" written vertically along the side and a US flag. In texture space (u around circumference, v along height): draw "SPACEX" rotated 90° at some u, plus flag rect. Also black band near top? F9 S1 top has black/white? The interstage is white; there's a black stripe? Actually F9 has a black band at the bottom of the interstage? Hmm, F9: interstage white; S2 white with black "Falcon 9" text and flag; fairing white/gray. There's a black band around... the F9 has a black/white pattern? No. I'll add: dark gray band at top of S1 (below interstage) and at bottom engine section — matches "a darker band".
- S1 body: CylinderGeometry(1.85,1.85,41,48) with texture, y from 0..41 → center 20.5. Engine skirt: cylinder(1.95,1.85? ) short 3m dark at bottom y 0..3? F9 engine section: nozzles visible below. Base: cylinder(1.85,1.85,2.5) dark at y 0..2.5? Let me: engine deck at y=1.2; nozzles: 9 cones (CylinderGeometry(0.28, 0.95, 2.2, 16, 1, true)) at y ~0.2..2.4 arranged: center at 0; ring 8 at r=1.25. Positions: (0,1.1,0) and ring. Nozzle open end down. Material double side.
- Interstage: cylinder(1.85,1.85,6) light gray with subtle texture (panel lines) at y 41..47.
- Grid fins: 4 boxes (2.2×1.6×0.15) dark at y ~45.5, extending radially? F9 grid fins at top of S1 around base of interstage, fold flat then deploy; deployed: near vertical. Place at y=46, radial 4 directions, box oriented radially: position (r=1.95 dir), rotation. Dark gray.
- S2: cylinder(1.85,1.85,12) white at y 47..59, with "Falcon 9" + flag texture (smaller canvas).
- S2 nozzle: bell cone (0.3→1.1, h=2.5) at y 45..47.5 partially inside interstage — visible below interstage bottom? Interstage spans 41..47; S2 base at 47; nozzle from 47 down to 44.5 inside interstage — hidden. Skip or show small: place at y 46.5..44.5 radius small — mostly hidden, skip.
- Fairing: cone-ish: use CylinderGeometry(0.01? ) — LatheGeometry profile: from r=1.85 at y=59 to rounded tip at y=70.5. Use LatheGeometry with points: (1.85,0),(1.85,3),(1.6,7),(1.0,10),(0.3,11.8),(0,12) → height 12 → total 71m. Light gray with texture (maybe small logo). Add a tiny camera/black dot? skip.
- Total height ~71m ✓.

Rocket group: add to scene; group.position = (x, alt, 0); group.rotation.z = -pitch. Wait: rotating about Z by -pitch tilts top toward +X. Yes: a vector (0,1,0) rotated by Rz(-p) → (sin p, cos p, 0). ✓.

Nozzle world position for effects: compute via group.localToWorld(new Vector3(0,0,0)) etc. Cache temp vectors.

Flame visuals:
- Core: mesh cone/cylinder additive: CylinderGeometry(0.5, 1.2, 1, 16, 1, true) scaled: radius ~1.5→? Actually exhaust plume at nozzle: starts r~1.2 (nozzle cluster 1.95 wide) expanding then collimating? In atmosphere plume is narrow then shocks. Visual: bright core cylinder length L1=25m (grows with altitude up to 80), radius 1.3→2.5; outer cone length 60 growing to 200, radius up to 12, faint orange additive. Shader with fresnel-ish fade + flicker: alpha = (1-vY)^1.5 * (0.75+0.25*sin(time*40+...)). Vertex passes vY (0 at nozzle,1 at end). Color mix white→yellow→orange by vY. AdditiveBlending, depthWrite false, side DoubleSide? FrontSide fine with open cylinder; but when camera below, inside visible → DoubleSide.
- Mach diamonds: 5 sprites (additive, small bright) positioned along axis below rocket at y = -(8 + i*10) in rocket local space, scale pulsing. Parent to rocket group → they move with it. They should point along exhaust axis (local -Y) — sprites always face camera, fine.
- Glow sprite at nozzle: big additive sprite (scale 30) orange-white, flicker.
- Plume PointLight as described.

Steam/smoke Points system: implement one ShaderMaterial Points with attributes:
- position (3) spawn pos
- aData (4): velocity (3) + ? use separate attributes: aVel(3), aBirth(1), aLife(1), aSize(1), aSeed(1), aType(1).
Buffer N=6000. CPU ring cursor. Each frame (if !paused && thrust>0): emit:
- plume smoke: 40/frame? At 60fps, life 5s → 40*5*60=12000 too many. Reduce: emit 12/frame, life 4-7s → 12*5.5*60 ≈ 4000. OK N=6000 covers.
- trench steam: 20/frame life 8-12s → 20*10*60=12000 too many. Emit 8/frame → 4800. Hmm total ~9000 > 6000. Reduce rates: smoke 8/frame life 4-6 (→2400), steam 6/frame life 9-12 (→6500)... N=8192 then. Fine: N=9000, positions Float32Array(9000*3). Update all each frame? Only draw range: we can set drawRange to cursor*3 when ring wrapped... simpler: keep all, dead particles have size 0. Update full buffer each frame (9000*3 floats upload = fine).

Actually simpler alternative: spawn based on sim-time delta rather than frame: accumulate emitter = rate * dt_sim. Use that.

Shader vertex:
```
attribute vec3 aVel; attribute float aBirth; attribute float aLife; attribute float aSize; attribute float aSeed; attribute float aType;
uniform float uTime; uniform float uPix;
varying float vFade; varying float vType; varying float vSeed;
void main(){
  float age = uTime - aBirth;
  float t = clamp(age / aLife, 0.0, 1.0);
  float alive = step(0.0, age) * step(age, aLife);
  float k = 1.2; // drag
  vec3 p = position + aVel * (1.0 - exp(-k*age))/k;
  p.y += (aType < 0.5 ? 1.5 : 0.6) * age * age * 0.12; // buoyancy
  // turbulence
  float s = aSeed * 6.2831;
  p.x += sin(age*0.9 + s)* (1.5 + age*0.8);
  p.z += cos(age*0.7 + s*1.3)* (1.5 + age*0.8);
  p += vec3(2.0, 0.0, 0.8) * age * 0.12; // wind
  float size = aSize * (0.5 + t*2.2);
  vFade = alive * smoothstep(0.0,0.08,t) * (1.0 - smoothstep(0.55,1.0,t));
  vec4 mv = modelViewMatrix * vec4(p,1.0);
  gl_PointSize = size * uPix * (300.0 / -mv.z);
  gl_Position = projectionMatrix * mv;
  vType=aType; vSeed=aSeed;
}
```
Point size formula: size in meters → pixels: size * (screenHeight/2) / (tan(fov/2) * dist). Use uScale = height/(2*tan(fov/2)) updated on resize: gl_PointSize = size * uScale / -mv.z.

Fragment:
```
varying...
void main(){
  vec2 c = gl_PointCoord - 0.5;
  float d = length(c);
  float a = smoothstep(0.5, 0.08, d);
  // noise breakup
  float n = fract(sin(dot(gl_PointCoord* (vSeed+1.0), vec2(12.9898,78.233)))*43758.5453);
  a *= 0.75 + 0.25*n;
  vec3 steamC = vec3(0.92,0.93,0.95);
  vec3 smokeC = vec3(0.45,0.44,0.45);
  vec3 col = mix(steamC, smokeC, vType);
  gl_FragColor = vec4(col, a * vFade * 0.55);
}
```
Normal blending, depthWrite false, transparent true. Smoke should be slightly darker gray. Type 0 = steam (white), 1 = smoke (gray). Plume smoke near nozzle is hot white initially then gray — could mix by age: color = mix(vec3(0.95), smokeC, smoothstep(0,0.3,t)). Nice: do that for type 1.

Flame particles (additive): separate Points N=1500, attributes same; type 2 → in shader color = mix(white, orange, t) additive. Or reuse same system with aType=2 and blending? Different blending → separate material. I'll make a second Points with additive blending, aType=2, color ramp: white→yellow→orange→dark red fade. vel: downward 60-140 m/s with spread, life 0.25-0.5s, size 2-4 growing? For additive flame, size shrink: size*(1-t*0.5). I'll add per-system shader variant — just parameterize same shader with uniform uMode? Simpler: copy shader with tweaks. To limit code, use one shader material class with uniforms; two materials sharing shader strings with #define via onBeforeCompile? Just write two ShaderMaterials with similar code; fine.

Actually simplify: flame = the two cone meshes + glow sprite + mach diamonds + point light. That may be enough without additive particles. But "blinding white-yellow core at the nozzles" — core cone + glow sprite + bloom should do. I'll add a small additive particle system for spray anyway (cheap, 800 points, life 0.3s) — adds flicker energy. OK include.

Contrail ribbon shader:
```
attribute float aAlpha; varying float vA;
void main(){ vA=aAlpha; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }
frag: gl_FragColor = vec4(0.95,0.96,0.98, vA * uOpacity);
```
transparent, depthWrite false. Width in world units — ribbon lies in XY plane (flight plane) but camera may view edge-on → invisible. Mitigate: give ribbon slight z-offset alternating? Better: make ribbon a camera-facing strip: compute per-vertex offset toward camera (billboard): offset = normalize(cross(edgeDir, viewDir))*width. Compute on CPU each frame: for segment i, dir = p[i+1]-p[i]; toCam = camPos - p[i]; side = normalize(cross(dir, toCam)); verts = p ± side*width. This is a proper camera-facing ribbon (triangle strip). CPU cost fine (≤16k verts). Update each frame. Drift: p_drift = p + wind*age. 

Alpha per vertex: aAlpha = 0.5 * fade(age) * (0.4 + 0.6*coverage)? Also alpha should ramp in at start. age from sim time; store times array.

Also add slight puffy contrail via the smoke system? The smoke particles only live ~6s near rocket. For long contrail, the ribbon suffices + we can add a second Points system that emits slow white puff particles at the rocket's past position each second with life 60s, growing — "contrail stays in sky and drifts slowly". That would look volumetric. Emit 1 puff every 0.5s sim time at rocket center + velDir*10, vel = small random + wind, life 40-80s, size 6→40, alpha low (0.12). N=2000. Reuse steam/smoke shader with type 2 (color white, alpha lower via vType factor). I'll add aAlpha scale in shader by type: type2 → 0.35. Good — one system, three types. N=12000 total? smoke 8/frame*6s*60=2880; steam 6*11*60=3960; contrail puffs: rate 2/s * 70s = 140. Total ~7000. N=8192. OK.

Hmm wait, steam/trench steam should mostly stop after a few seconds? Real: steam venting continues for some time; keep emitting while thrust>0, rate scaled by thrust, taper off after burn ends (residual for 20s). Fine.

Also at liftoff (t<10, speed 1) the user watches real-time: steam rolling — good.

Now the physics trail: push point each step() call. But step(dt) with substeps — one point per call. At speed 30, dt per frame = 0.0167*30 = 0.5s sim per frame → trail resolution coarse but fine.

Ribbon uses trail + times.

Camera chase details:
```
function updateCamera(dt){
  const r = S.rocketState; // last
  const rocketPos = S.rocketGroup.position; // base
  const center = rocketCenter(); // base + up*35 rotated
  if (mode pad):
    desired look = center;
    camPos target = padCamPos (fixed) but maybe slight adjust by x? rocket moves +X; keep camera fixed at (-115, 8, 95) looking at (0, 50, 0) — rocket leaves frame quickly; transition to chase at alt>130.
  else:
    velDir = normalize(vx, vy, 0) (if speed small use up)
    desiredPos = center - velDir*85 + up*(-12) + perpZ*0
    // keep above ground: desiredPos.y = max(desiredPos.y, 6)
    smooth damp position and lookTarget.
}
```
Transition: smooth blend factor over ~3s: blend = smoothstep(alt, 90, 160). Camera pos = mix(padPos, chasePos, blend). lookAt similar. Simple and smooth.

Also camera should not collide with tower — tower at x=-14 height 85; pad cam at (-115,8,95) fine.

FOV kick? skip.

Sun shadow follow: 
```
sun.position.copy(center).addScaledVector(sunDir, 400);
sun.target.position.copy(center);
sun.target.updateMatrixWorld();
```
Shadow camera: left/right/top/bottom ±160, near 50, far 1000, mapSize 2048, bias -0.0005, normalBias 2? Use normalBias 1.5 to avoid acne on curved rocket.

At high altitude, shadows irrelevant (space) but fine.

Also renderer.shadowMap.autoUpdate default true.

Tone mapping exposure: 0.75? With Sky shader outputting bright values ~1, ACES will compress. The Sky example uses exposure 0.5. Our custom sky: zenith (0.1,0.28,0.62) is mid; sun disc 5.0 for bloom. Exposure 0.8.

Bloom threshold 0.7, strength 0.5, radius 0.6.

UI: 
```html
<div id="hud">
  <div id="tplus">T+ 00:00:00</div>
  <div>ALT 0.000 km</div>
  <div>VEL 0 m/s</div>
  <div>SPD <button>×1</button>...</div>
</div>
```
Update every frame (cheap text). Also a title "FALCON 9 • CCSDS" whatever. Add "SPACE pause • R reset" hint.

Speed buttons active state highlight.

Reset: also reset camera to pad view, clear particles (set all births to -1e9), clear ribbon, reset trail, reset sim. Also plume mesh visibility.

Now — code size is large; let's be careful with TS strict: no unused vars? tsc --strict doesn't flag unused by default (noUnusedLocals off unless specified). "compile with tsc --strict with zero errors" — strict alone doesn't include noUnusedLocals. Good, but I'll keep clean anyway.

Imports:
```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import * as BufferGeometryUtils from 'three/addons/utils/BufferGeometryUtils.js';
```

OutputPass exists in 0.160 ✓.

Now write everything. I'll be methodical. Also remember: no `let` TDZ issues — order code properly.

Let me define constants:

```ts
const G0 = 9.81, R_EARTH = 6371000, M0 = 550000, M_DRY = 220000;
const BURN_TIME = 200, THROTTLE_CAP = 3, TWR = 1.3;
const PAD_TOP = 0;
```

State object S:
```ts
const S = {
  renderer: null as THREE.WebGLRenderer | null,
  scene: null as THREE.Scene | null,
  camera: null as THREE.PerspectiveCamera | null,
  composer: null as EffectComposer | null,
  sun: null as THREE.DirectionalLight | null,
  mats: {} as Record<string, THREE.Material>,
  geos: {} as Record<string, THREE.BufferGeometry>,
  rocketGroup: null as THREE.Group | null,
  // effects
  ...
};
```

Physics module:

```ts
const phys = {
  t: 0, x: 0, y: 0, vx: 0, vy: 0, acc: 0, pitch: 0,
  paused: false,
  viewerSpeed: 0 as number | null,
  trail: [] as {x:number;y:number;z:number}[],
  trailTimes: [] as number[],
  reset() {...},
  step(dt:number) {...},
  state() {...},
};
(window as any).__rocket = phys;
```

pitch function:
```ts
function pitchAt(t: number): number {
  if (t <= 10) return 0;
  if (t <= 150) { const u = (t-10)/140; return 0.5 * (u*u*(3-2*u)); }
  return 0.5 + 0.9 * (1 - Math.exp(-(t-150)/400));
}
```

step:
```ts
step(dt: number) {
  if (dt <= 0) return;
  const n = Math.max(1, Math.ceil(dt / 0.02));
  const h = dt / n;
  for (let i=0;i<n;i++) {
    const m = massAt(this.t);
    const g = G0 * (R_EARTH/(R_EARTH+this.y))**2;
    const T = this.t < BURN_TIME ? Math.min(TWR*M0*G0, THROTTLE_CAP*m*G0) : 0;
    const p = pitchAt(this.t);
    const ay = T*Math.cos(p)/m - g;
    const ax = T*Math.sin(p)/m;
    this.vy += ay*h; this.vx += ax*h;
    this.y += this.vy*h; this.x += this.vx*h;
    if (this.y < 0) { this.y = 0; if (this.vy<0) this.vy = 0; }
    this.t += h;
    this.acc = ay; this.pitch = p;
  }
  // trail
  const c = rocketCenter(this.x, this.y, this.pitch);
  this.trail.push({x:c.x, y:c.y, z:c.z});
  this.trailTimes.push(this.t);
  if (this.trail.length > 8000) { this.trail.splice(0,2000); this.trailTimes.splice(0,2000); }
}
```

Wait: thrust uses mass at time t (before substep increment) — fine.

Note: "the rocket cannot go below the pad" ✓.

state():
```ts
state() {
  const speed = this.viewerSpeed ?? (this.t < 10 ? 1 : 10);
  return { t: this.t, alt: this.y, vel: Math.hypot(this.vx, this.vy), acc: this.acc, pitch: this.pitch, speed };
}
```

Hmm vel: maybe vertical velocity is more standard "vel"? I'll go with magnitude; overlay shows it. Fine.

reset():
```ts
reset() {
  this.t=0; this.x=0; this.y=0; this.vx=0; this.vy=0; this.acc=0; this.pitch=0;
  this.viewerSpeed = null;
  this.trail.length = 0; this.trailTimes.length = 0;
}
```

Also expose helpers setSpeed etc. on window? Not required; UI uses closure functions. But buttons need to call something — closure in same module fine.

Now the render loop:

```ts
function animate() {
  const dt = Math.min(clock.getDelta(), 1/30); // actually delta seconds
  if (!phys.paused) phys.step(Math.min(dt, 1/30) * speedNow());
  updateEffects(dt); // particles etc use sim time
  updateCamera(dt);
  updateSkyUniforms();
  updateFog();
  updateHUD();
  composer.render();
}
renderer.setAnimationLoop(animate);
```

Wait spec: "The render loop calls step(min(delta, 1/30) * speed) when not paused." So dt = clock delta clamped to 1/30, times speed. ✓.

speedNow = phys.viewerSpeed ?? (phys.t<10?1:10).

Effects update with sim time uTime = phys.t.

Particle emission in updateEffects: compute emit counts from dt_sim = dt*speed (the sim time advanced this frame). Pass to emit functions.

Rocket group update: position.set(phys.x, phys.y, 0); rotation.z = -phys.pitch.

Plume length by altitude: L = 1 + phys.y/6000 (cap 6). Core mesh scale.y etc.

Flame flicker: intensity = (0.75+0.25*noise)*base; use Math.random() each frame ok, or sin combos.

Now the sky: 

```ts
const skyGeo = new THREE.SphereGeometry(4e6, 32, 16);
const skyMat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite:false, uniforms:{...}, vertexShader, fragmentShader });
const sky = new THREE.Mesh(skyGeo, skyMat); sky.frustumCulled = false; sky.renderOrder = -10;
```
Vertex: `vDir = position;` (object space = direction from center since sphere centered at camera). gl_Position standard.

Stars in shader as planned.

Sun direction uniform: sunDir = normalize(sun position direction). Let's choose sunDir = new THREE.Vector3(-0.55, 0.38, 0.62).normalize() — sun in the -X (west) sky... hmm ocean +X; a launch photo with sun from west gives front-lit rocket seen from pad camera at -X side. Pad camera at (-115, 8, 95) — sun from (-0.55,0.38,0.62) direction means sun located in direction sunDir from scene (i.e., toward -X,+Z sky) — camera at -X+Z side looking +X-Z... the sun would be behind the camera. Good lighting.

DirectionalLight position = sunDir * 1000, target origin-ish (follow rocket).

Shadows: rocket and tower cast onto pad. Ground receives. Rocket receive too.

Ground: PlaneGeometry(600000, 400000) rotated -PI/2, positioned (50000, -0.5?, 0). Actually ground top at y=0? Pad deck top at y=0, ground around at y=-0.3 to avoid z-fight with apron at 0.05. Ground plane y = -0.4. Beach slopes to ocean at y=-6: ground plane flat at -0.4, ocean plane at -6 extending from x=6000... there'd be a visible cliff edge where ground ends? Ground plane covers x -250k..350k — it would extend under the ocean. Instead: ground plane covers x from -250k to 6000 (shoreline), and a separate "sea floor" not needed; ocean plane from x=5800 to +300k at y=-6, plus a beach slope: a custom quad from (6000, -0.4) sloping to (5500, -6)? Make shoreline: ground ends at x=6000; add slope plane 500m wide from y=-0.2 at x=6000 down to y=-7 at x=5500; ocean starts x=5500. Ocean plane y=-6 from x=5400 to 300k, z -200k..200k. Ground texture draws beach near its edge.

Hmm, but camera chase flies over ocean; ocean shader with waves fine.

Also add slight color: ocean near shore turquoise? The shader can mix based on depth fake: near shore lighter. Use distance from shoreline in shader (x<7000 → mix shallow color). Nice touch, cheap: shallow = mix(deep, vec3(0.1,0.35,0.45), smoothstep(9000., 6000., x)). 

Ground texture canvas: map world x∈[-250000, 6000]?? Wait ground plane only to shoreline now: width = 6000 - (-250000) = 256000, center x = (-250000+6000)/2 = -122000. Let me simplify: ground plane from x=-250000 to x=6000 (width 256000), z -200000..200000 (depth 400000), center (-122000, -0.4, 0). Canvas 2048×1024? Use 2048×2048 non-square mapping is fine (plane geometry separate w/h). Draw: base green, noise splotches, darker tree-coral patches, beach sand near x=6000 (right edge), roads: crawlerway along z=0 from x=0 to x=-6000 then to VAB; road z=+1200 from x=-2000..6000 (beach road); buildings area near (1000..3000, z -800..800) cleared concrete pad color; draw concrete area around pad (r 800m light gray). Also draw the pad apron? The apron mesh covers.

Also draw a circular "safety zone" cleared around pad.

Given texture resolution: 256km/2048px = 125m/px — near pad everything blurry, hence apron mesh (3km across, 1024px → 3m/px) good.

Trees instanced: distribute x -20000..20000 (near field) mostly, some farther up to 60000 for depth. z -20000..20000. Exclusions: dist from origin > 500; x>5200 (beach); near buildings (dist to any building < 150); near roads: crawlerway |z|<40 && x<-100?; beach road |z-1200|<35 && x<5000. Keep checks cheap.

VAB at (-3500, 80, 300): trees excluded within 300.

Now pad meshes:

```ts
function buildPad() {
  group:
  - deck: Box(80, 2, 80) top y=0 → position y=-1. concrete mat.
  - trench: floor Box(44, 1, 9) at y=-6.5? Let's trench depth 6: walls Box(44, 6, 0.8) at z=±4.5, y=-3; floor Box(44,0.5,9.8) at y=-6.25; dark mat. Also end walls? open.
  - hold-down posts: 4 small boxes under rocket? skip.
  - apron: Plane(3000,3000) rot -90 at y=0.03 with apron texture.
  - scorch marks? dark circle texture in apron canvas under rocket. 
}
```

Tower:

```ts
function latticeGeobox(...) // helper returning merged geometry
```

I'll write helper `makeLattice(w, h, d, col, braceMat, step)` building arrays of BoxGeometry translated, merged. Columns at 4 corners: Box(0.5, h, 0.5). Horizontals: for y in steps: 4 boxes per level (two along x of length w, two along z length d) thickness 0.25. Diagonals: on each face, diagonal boxes rotated ~45°, length = sqrt(step² + w²)... place on front/back faces (z=±d/2) and sides. To limit complexity: diagonals on all 4 faces each level: box(0.18, len, 0.18) rotated about appropriate axis, positioned at face center. Rotation: for face z=+d/2: diagonal in XY plane: rotation.z = atan2(w, step)? The diagonal spans from (x=-w/2, y=y0) to (x=+w/2, y=y0+step): length L=hypot(w,step), angle = atan2(step, w) from horizontal → box rotated by angle around Z. Position center (0, y0+step/2, d/2). Alternate direction per level for truss look. Similarly side faces rotated around X.

Merge all into one geometry → one mesh with lattice material (painted steel, light gray/white? FLC tower is white-ish; use 0xb8bcc2 roughness .6). Platforms: 3 boxes. Umbilical arm: from tower at y=62 to rocket: box(14, 1.4, 1.4) centered x = -14+7 = -7? Tower at x=-14 (center), arm extends +X to rocket at x=0: length 14 → center x=-7, y=62. Plus white room: Box(2.5,3,2.5) at x=-0.8? near rocket surface (r=1.85) → x=-2.5. OK.

Also lightning mast wires: from mast tops to tower top: use THREE.Line with points along catenary: sample quadratic bezier with sag = 0.15*span. LineBasicMaterial 0x333333. 3 masts × 1 wire + mast-to-mast 2 wires.

Masts: lattice w=2.2,h=90,d=2.2 col 0.3. Top: sphere r=0.9 copper (metal). 

Buildings & VAB & tanks & water tower as described.

Now rocket texture canvas:

```ts
function makeSRBCanvas(): CanvasTexture {
  c = document.createElement('canvas'); c.width=1024; c.height=512;
  ctx: fill #f4f5f6; subtle panel lines: horizontal lines every 64px alpha 0.05; vertical every 128.
  // flag
  draw flag at (u 0.62*1024, v 0.30*512) size 150×90: stripes + blue canton with dots.
  // text "SPACEX" vertical: ctx.save translate rotate -90 fillText black bold.
  // black band near top: fillRect(0, 0, 1024, 26) #2a2c2e? F9 has black band at top of S1? There's a black band where interstage? I'll put thin dark band at very top (v small = top?). Cylinder UV: v=0 at bottom? For CylinderGeometry, v goes 0 at bottom to 1 at top? Actually v=0 at bottom... In three, cylinder uv.y = 1 - y/height? Let me not fuss: band drawn at both top and bottom edges of canvas → appears at both ends. Fine: dark bands at top & bottom 3% + "FALCON 9" small text.
}
```
Text orientation: on cylinder, u wraps around, v along height. Vertical text on rocket = along height → in texture, text drawn horizontally appears as a ring band. To get vertical lettering (like real F9 "SPACEX" reading bottom-to-top along the body), rotate context 90° and draw. I'll draw rotated text.

S2 texture: smaller canvas with "FALCON 9" horizontal band + flag.

Fairing texture: plain light gray with a subtle stripe; maybe draw a small logo circle. Keep plain.

Materials:
- matBody: MeshStandardMaterial({map: s1Tex, roughness:0.4, metalness:0.08})
- matS2: similar with s2Tex.
- matInterstage: 0xd8dbde rough 0.5.
- matFairing: 0xe3e6e9 rough 0.45.
- matEngine: 0x2e3134 metal 0.8 rough 0.5.
- matNozzle: 0x55585c metal 0.9 rough 0.35, side DoubleSide.
- matGridFin: 0x3a3d40 metal 0.6 rough 0.5.

Rocket castShadow true on all meshes; receiveShadow true.

Flame core shader:

```ts
const flameMat = new THREE.ShaderMaterial({
  uniforms: { uTime:{value:0}, uLen:{value:25}, uIntensity:{value:1} },
  vertexShader: `
    varying vec2 vUv; varying vec3 vPos;
    void main(){ vUv = uv; vPos = position; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
  fragmentShader: `
    uniform float uTime; uniform float uIntensity; varying vec2 vUv;
    void main(){
      float t = vUv.y; // 0 bottom(nozzle) 1 top? cylinder uv.y: 0 bottom,1 top
      float flick = 0.85 + 0.15*sin(uTime*47.0 + t*20.0) * sin(uTime*31.0);
      vec3 col = mix(vec3(1.0,0.55,0.15), vec3(1.0,0.95,0.85), (1.0-t)*(1.0-t));
      float a = pow(1.0-t, 1.6) * flick * uIntensity;
      // radial soft edge via uv.x? cylinder uv.x around; use fresnel-ish: skip
      gl_FragColor = vec4(col * (2.0 + 4.0*(1.0-t)), a);
    }`,
  transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide
});
```
Core: cylinder open-ended radius top 0.9 bottom 1.6, height 1 → scaled (1, len, 1), positioned so bottom at nozzle: geometry translated so y=0 at bottom: geo.translate(0, 0.5, 0) then mesh.position.y = 0 (nozzle at rocket local y≈0.5). Scale y = len. Since additive and brightness >1 → blooms. 

Outer plume: cone-ish cylinder radius bottom 2.2 top 8, len 3×core, opacity lower, color orange.

Mach diamonds: 6 planes? Use sprites with canvas diamond texture (bright core). Sprite material additive, color white; scale (3, 1.2). Positions local y = -(6 + i*7) * scale? They should extend below nozzle along -Y in rocket local space. But when pitched, they follow — good. Pulse: scale *= 0.9+0.2*sin(t*40+i).

Glow sprite at nozzle: canvas radial gradient white→orange→transparent; scale 25; additive.

Plume light: PointLight(0xffa040, 3e5, 400, 2) at local (0, -2, 0) added to rocket group. Flicker intensity 2e5..6e5. Note: with physical lights, intensity is candela-ish; 3e5 with decay 2 gives at 30m: 3e5/900 ≈ 330 — very bright. Maybe 5e4. I'll tune: 60000 base. Hmm hard to verify; choose 80000, distance 300. The pad lit strongly near rocket. OK.

Also add a subtle blue-ish ionized core? skip.

Contrail ribbon implementation:

```ts
const TRAIL_MAX = 8000;
ribbon geometry: positions Float32Array(TRAIL_MAX*2*3), aAlpha Float32Array(TRAIL_MAX*2), index? Use non-indexed triangle strip via index buffer: for i in 0..n-2: quad (2i,2i+1,2i+2),(2i+1,2i+3,2i+2). Prebuild index for max, drawRange set to (n-1)*6.
update: for i in trail: p = trail[i] + wind*age; compute side via camera; write verts; alpha = 0.55 * ramp(age) ; also fade near tail.
```
Wind for contrail: (3, 0.2, 1.0) m/s * age — over 60s → 180m drift, subtle. ✓ "drifts slowly".

Also contrail should only exist after leaving pad (it's from trail points which start at t=0 at pad — the first points are at the pad; ribbon from pad looks wrong? At liftoff the contrail is the smoke; ribbon alpha ramp: alpha 0 until age>2s? age = t - trailTime; first point age = t. So early on all points young → alpha low ramp. Also altitude mask: alpha *= smoothstep(5, 40, y)? Contrail near ground merges into smoke — fine to fade in by height: alpha *= smoothstep(10, 60, p.y). Good.

HUD update:

```ts
function fmtTime(t){ mm:ss.d }
hud.tplus.textContent = `T+ ${...}`;
```

Buttons: three buttons with ids; click → setViewerSpeed(1|10|30). Keys: keydown '1','2','3',' ' (toggle pause), 'r' (reset). Update active class.

Pause: phys.paused = !phys.paused; show badge.

Reset (R or button?): reset physics + effects + camera + particles birth=-1e9 + ribbon drawRange 0 + trail cleared. Also bloom unchanged.

Now, potential perf: shadow map 2048 with big scene — ok. Trees instanced — ok. Particles 8192 points — ok.

Edge: UnrealBloomPass with HalfFloat — ok.

Camera far 8e6, near 0.5.

Let me also handle `resize`: renderer.setSize, camera.aspect, composer.setSize, bloom resolution, uPix uniform update for particles, uScale for ribbon? ribbon computed in world units — no screen dependence. Particle uScale = height/(2*tan(fov/2 rad)). Update on resize.

devicePixelRatio: renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); composer.setPixelRatio? EffectComposer has setPixelRatio — yes. Particle uPix should account: gl_PointSize in device px: multiply by pixelRatio. I'll pass uPix = renderer.getPixelRatio() * (height/2 / tan(fov/2)). Note renderer height in CSS px; drawing buffer = *pixelRatio. gl_PointSize uses device pixels → multiply by pixelRatio. ✓.

Now write the ocean shader:

```glsl
// vertex
varying vec3 vWorld;
void main(){ vec4 wp = modelMatrix * vec4(position,1.0); vWorld = wp.xyz; gl_Position = projectionMatrix*viewMatrix*wp; }
// fragment
uniform float uTime; uniform vec3 uSunDir; uniform vec3 uFogColor; uniform float uFogNear; uniform float uFogFar;
varying vec3 vWorld;
void main(){
  vec3 p = vWorld;
  float w = sin(p.x*0.08 + uTime*1.2)*0.5 + sin(p.z*0.11 - uTime*0.9)*0.3 + sin((p.x+p.z)*0.05 + uTime*0.6)*0.4;
  vec3 n = normalize(vec3(w*0.08, 1.0, cos(p.x*0.06+uTime)*0.05 + w*0.04));
  vec3 V = normalize(cameraPosition - p);
  float fres = pow(1.0 - max(dot(n, V), 0.0), 3.0);
  vec3 deep = vec3(0.012, 0.07, 0.14);
  vec3 shallow = vec3(0.05, 0.22, 0.30);
  float shore = smoothstep(12000.0, 6200.0, p.x);
  vec3 base = mix(deep, shallow, shore);
  vec3 skyRef = vec3(0.45, 0.58, 0.72);
  vec3 col = mix(base, skyRef, clamp(fres*0.85+0.08, 0.0, 1.0));
  vec3 R = reflect(-uSunDir, n);
  float spec = pow(max(dot(R, V), 0.0), 700.0) * 4.0;
  col += vec3(1.0, 0.95, 0.85) * spec;
  float d = distance(cameraPosition, p);
  float f = smoothstep(uFogNear, uFogFar, d);
  col = mix(col, uFogColor, f);
  gl_FragColor = vec4(col, 1.0);
}
```
Ocean plane: PlaneGeometry(300000, 400000) rotated, positioned x center = 5400+150000=155400? From x=5400 to 305400: center 155400, z 0. y=-6. 

Ground: from x=-250000 to 6000: width 256000 center -122000. Beach drawn in texture near right edge. Also add a slope strip: PlaneGeometry(1200, 400000) rotated X -90 then rotated Z? Slope along X: create plane, rotateX(-PI/2), then rotate around Z axis by small angle? Easier: build custom BufferGeometry quad with 4 vertices: (6000,-0.2,±200000) and (5300,-7,±200000). Use PlaneGeometry(700, 400000, 1, 1) rotateX(-PI/2) → lies in XZ, width along X 700; then rotateZ? Rotating the mesh about Z tilts X-axis up/down: mesh.rotation.z = atan2(6.8, 700)≈0.0097, position center x=5650, y=-3.6. Good. Material sandy (from ground texture? use plain color 0xc9b48a rough 1). It'll z-fight with ground at edge? Ground ends at 6000, slope starts 6000 down to 5300 — overlapping region 5300..6000 both exist: ground at -0.4 above slope top at 6000 (-0.2)?? slope at x=6000: y = -3.6 + 350*tan? center -3.6, half 350, slope rises +3.43 at +350 → at x=6000 y≈-0.17; ground at -0.4 → slope above ground near shore — fine visually (beach sticking up slightly). At x=5300 slope y=-7.07 below ocean -6 — ocean plane starts 5400... slope below ocean there, hidden. OK.

Actually simpler: skip slope; just have ground end at shoreline and ocean at -6; from a distance the edge reads as coastline; camera near ground might see the seam. The slope is cheap; keep it.

Sky below-horizon color should match ocean horizon haze — fog color.

Now, "aerial perspective (distant things paler and blue)" — fog handles.

Clouds: add ~12 sprite clouds: canvas radial blobs (a few overlapping circles), SpriteMaterial white opacity 0.5, depthWrite false, positions random at y 3000-8000, x -100000..100000, z -150000..150000, scale 20-60km? Real clouds km-scale; scale 15-40km sprites. They'd be affected by fog (SpriteMaterial has fog support). Nice backdrop. Also a few at high alt near flight path? Keep low clouds only.

Birds? no.

Now HUD styling: position fixed, top-left, monospace, background rgba(10,15,25,0.55), border 1px rgba(255,255,255,0.15), padding, font 13px. Buttons: small, monospace, cursor pointer; active: background orange.

Also add a bottom-left hint: "1/2/3 speed • SPACE pause • R reset".

Title top-right: "FALCON 9 • SLC-40 • CAPE CANAVERAL".

Now write the final code. I must be careful about:
- TS strict: type everything or use any where needed.
- No unused imports.
- All geometries/materials created in dedicated block.

Let me also double check UnrealBloomPass import path: 'three/addons/postprocessing/UnrealBloomPass.js' ✓. OutputPass: 'three/addons/postprocessing/OutputPass.js' ✓ (exists in r160).

BufferGeometryUtils: 'three/addons/utils/BufferGeometryUtils.js' exports mergeGeometries ✓ (r160: mergeGeometries named export ✓).

Sky: not using addon (custom shader) — allowed ("or your own shader").

Now, the code. I'll write it in one pass, mentally checking syntax.

Also note: `renderer.outputColorSpace` default SRGB in r160; with composer + OutputPass handles. Set renderer.toneMapping = ACESFilmicToneMapping; OutputPass reads it.

One catch: RenderPass renders scene with renderer.toneMapping? In composer, materials tone-mapped only if renderer.toneMapping set and material.toneMapped — but when rendering to render target, three disables tone mapping? Actually tone mapping is applied in the material shader based on renderer.toneMapping regardless of target... In r160, when rendering to a render target, tone mapping is NOT applied? Hmm: WebGLRenderer applies toneMapping in shader chunk `tonemapping_fragment` guarded by `#if defined( TONE_MAPPING )` which is set when renderer.toneMapping !== NoToneMapping AND material.toneMapped AND ... there's also a check: tone mapping is only applied when rendering to screen? No — I recall that tone mapping chunk is compiled based on renderer state, and when using EffectComposer you're supposed to use OutputPass which does tonemapping in post, and the renderer's internal tone mapping... Let me recall the standard three example (webgl_postprocessing_unreal_bloom): they set renderer.toneMapping = ReinhardToneMapping and use... In r160 examples with OutputPass: `renderer.toneMapping = THREE.ReinhardToneMapping;` composer with RenderPass + bloomPass + outputPass. And materials rendered into composer's target do NOT get tone mapped because... In WebGLPrograms, toneMapping parameter = (material.toneMapped && renderTarget === null)? I believe there's logic: `const toneMapping = material.toneMapped ? renderer.toneMapping : NoToneMapping` — hmm but there was a change: "tone mapping and color space conversion only apply when rendering to the default framebuffer (canvas)". Yes! In WebGLRenderer, `_currentRenderTarget === null` check: getParameters includes toneMapping only when rendering to screen. Specifically in WebGLPrograms.getParameters: `toneMapping: material.toneMapped && renderer.toneMapping !== NoToneMapping ... ` hmm I'm not 100% sure about the render-target check, but the official examples pair renderer.toneMapping + OutputPass and it works correctly (no double tonemap), because when rendering into composer's target, tone mapping is skipped (the renderer only applies output color space & tone mapping to the canvas). Yes — r152+ color management: output color space conversion only to canvas; tone mapping likewise only to canvas? Actually tone mapping IS applied via shader chunk... The example webgl_postprocessing_3dlut etc. rely on this. I'm confident: standard pattern works. Good.

Bloom strength: flame brightness ~ (2..6) → blooms with threshold 0.8.

Sun disc in sky shader: output color up to ~8 → blooms. 

Now particle texture: we compute soft circle procedurally in fragment (no texture needed) ✓.

Sprite for glow: generate canvas radial gradient texture once (allowed: procedural canvas).

Mach diamond sprite texture: canvas: bright white rounded diamond with orange edge. Or reuse glow texture with smaller scale and white color. I'll generate one "glow" canvas texture and reuse for all sprites with different colors.

Clouds texture: canvas with several blurred blobs: use radial gradients drawn at offsets, then maybe blur via shadowBlur. Fine.

Let me now also plan `updateEffects(dtSim)`:

```ts
function updateEffects(dtSim: number) {
  const t = phys.t;
  const st = phys; // state
  // rocket transform
  S.rocketGroup.position.set(phys.x, phys.y, 0);
  S.rocketGroup.rotation.z = -phys.pitch;
  // thrust level
  const m = massAt(phys.t);
  const T = phys.t < BURN ? Math.min(TWR*M0*G0, 3*m*G0) : 0;
  const thrust01 = T / (TWR*M0*G0);
  // plume scale by altitude
  const alt = phys.y;
  const plumeGrow = Math.min(1 + alt/9000, 5);
  // flame meshes
  S.flameCore.scale.set(1, 26*plumeGrow, 1); // geometry height 1
  S.flameCore.material.uniforms.uTime.value = t;
  S.flameCore.material.uniforms.uIntensity.value = thrust01;
  ... outer, glow, mach diamonds positions/pulse, light intensity flicker
  // particles emit
  if (thrust01 > 0.01 && dtSim > 0) emitPlume(dtSim, thrust01);
  if (dtSim > 0) emitTrench(dtSim, thrust01);
  if (t > 0.5 && dtSim > 0) emitContrail(dtSim);
  updateParticleSystems(t); // set uTime, needsUpdate
  updateRibbon(t);
}
```

Emission positions: nozzle world pos: rocketGroup.localToWorld(v.set(0, 0.5, 0)). For ring of nozzles: compute 9 offsets rotated: offset (r*cos a, 0.3, r*sin a) → localToWorld. For simplicity emit at center with spread.

Plume smoke particles: spawn at nozzle + small random, vel = (rand spread 5, -40..-90, spread) — but real exhaust goes down fast then spreads; our drag model slows it; buoyancy lifts. Color: mix white→gray by age. Also add slight +X wind.

Trench steam: spawn at (±22, 0.5, rand z ±4), vel = (±(4..10), 0.5..2, rand ±3), life 8-14, size 14-30 growing. White. Also spawn some at pad edges rolling: same.

Contrail puffs: every 0.4s sim: spawn at rocket center + velDir*5, vel = velDir*2 + rand*1 + wind, life 50-90, size 5-9, type 2 (white, low alpha). 

Particle system shader with 3 types; alpha scale: type2 → 0.30; type0 → 0.5; type1 → 0.5 with gray color ramp by age.

Write one shader for all; color logic:
```
vec3 col;
if (vType < 0.5) col = vec3(0.93,0.94,0.96);
else if (vType < 1.5) col = mix(vec3(0.95,0.94,0.92), vec3(0.42,0.41,0.42), smoothstep(0.0,0.35,vT));
else col = vec3(0.96,0.97,0.99);
float aScale = vType < 0.5 ? 0.55 : (vType < 1.5 ? 0.5 : 0.28);
```
vT passed varying (t). 

Now ribbon update each frame:

```ts
function updateRibbon(t: number) {
  const n = phys.trail.length;
  const pos = S.ribbonGeo.attributes.position as THREE.BufferAttribute;
  const alp = S.ribbonGeo.attributes.aAlpha as THREE.BufferAttribute;
  const tmpP = new THREE.Vector3(); // allocate once outside
  for (let i=0;i<n;i++){
    const pt = phys.trail[i];
    const age = t - phys.trailTimes[i];
    tmpP.set(pt.x + WIND.x*age, pt.y + WIND.y*age, pt.z + WIND.z*age);
    // side vector
    const pt2 = phys.trail[Math.min(i+1, n-1)];
    const pt0 = phys.trail[Math.max(i-1, 0)];
    dir.set(pt2.x-pt0.x, pt2.y-pt0.y, pt2.z-pt0.z).normalize();
    // view dir
    toCam.set(S.camera.position.x - tmpP.x, ...);
    side.crossVectors(dir, toCam).normalize();
    const w = 0.8 + Math.min(age, 60)*0.55;
    // write two verts
  }
  pos.needsUpdate = true; alp.needsUpdate = true;
  S.ribbonGeo.setDrawRange(0, Math.max(0,(n-1))*6);
}
```
Index buffer prebuilt for TRAIL_MAX quads: indices (2i, 2i+1, 2i+2, 2i+1, 2i+3, 2i+2) for i in 0..MAX-2. drawRange limits.

Alpha: `a = 0.6 * smoothstep(0,3,age) * (1-smoothstep(30,80,age)) * smoothstep(8,50,y)` — but y changes with drift; use pt.y. Also global uOpacity maybe 0.8.

Hmm: trail points one per step() call — at speed 1 (t<10s) step called per frame with dt~0.016 → 10 points over 10s. At speed 30: 0.5s per call. Resolution varies; ribbon still fine.

Camera:

```ts
const camState = { pos: new THREE.Vector3(-115, 8, 95), look: new THREE.Vector3(0,45,0), blend: 0 };
function updateCamera(dt: number) {
  const st = phys.state();
  const base = S.rocketGroup.position;
  const center = rocketCenter();
  // desired chase
  const v = new THREE.Vector3(phys.vx, phys.vy, 0);
  let chasePos, chaseLook;
  if (v.lengthSq() > 1) { v.normalize(); } else { v.set(0,1,0); }
  chasePos.copy(center).addScaledVector(v, -85); chasePos.y -= 12; if (chasePos.y < 6) chasePos.y = 6;
  chaseLook.copy(center).addScaledVector(v, 30);
  // blend
  const targetBlend = THREE.MathUtils.smoothstep(st.alt, 90, 170);
  camState.blend += (targetBlend - camState.blend) * Math.min(1, dt*1.5);
  const b = camState.blend;
  // pad desired
  const padPos = S.padCamPos; // Vector3(-115, 8, 95)
  const padLook = tmp.set(0, 40 + base.y*0.85, 0);
  desiredPos = padPos.lerp? compute: pos = padPos*(1-b) + chasePos*b
  smooth: camState.pos.lerp(desired, 1-exp(-dt*3))
  camera.position.copy(camState.pos);
  camera.lookAt(camState.look); look smoothed similarly.
}
```
Note smoothstep signature: THREE.MathUtils.smoothstep(x, min, max) ✓.

Also clamp camera below? If chasePos.y clamped 6, fine.

Also when rocket very high (200km), distances 85m — camera inside sky sphere (radius 4e6) ✓. Fog near/far at high alt: fog would fog the rocket? Rocket at 85m from camera — fog near 43000 → no. ✓. But scene.fog affects rocket materials only within near distance — fine.

However: at high altitude, ground far away fogged to haze color — but we want to see Earth curve & dark space; fog far 343000 vs ground extent 250km — ground edge slightly fogged, ok.

Also stars: sky shader uAlt = phys.y.

HUD: also show pitch? Not required. Show T+, ALT km, VEL m/s, SPD ×n. Maybe also "THROTTLE" bar? skip.

Now — writing all of this as one TS file. It'll be long (~1100+ lines). Let's go. I need to be extremely careful with syntax since I can't compile.

Potential TS pitfalls:
- `THREE.MathUtils.smoothstep(x, min, max)` ✓ exists.
- InstancedMesh setColorAt requires instanceColor needsUpdate.
- CanvasTexture colorSpace = THREE.SRGBColorSpace for albedo textures.
- Sprite scale.
- BufferAttribute setUsage(THREE.DynamicDrawUsage).
- Points frustumCulled = false (positions span).
- Ribbon geometry setIndex prebuilt.

For merged lattice: BufferGeometryUtils.mergeGeometries(geos, false).

Let me write helper `box(w,h,d,x,y,z,rx,ry,rz)` returning transformed BoxGeometry:

```ts
function boxGeo(w:number,h:number,d:number, x=0,y=0,z=0, rx=0,ry=0,rz=0): THREE.BoxGeometry {
  const g = new THREE.BoxGeometry(w,h,d);
  const m = new THREE.Matrix4();
  const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(rx,ry,rz));
  m.compose(new THREE.Vector3(x,y,z), q, new THREE.Vector3(1,1,1));
  g.applyMatrix4(m);
  return g;
}
```

Lattice builder:

```ts
function latticeGeometry(w:number, h:number, d:number, col:number, step:number, braceT:number): THREE.BufferGeometry {
  const parts: THREE.BufferGeometry[] = [];
  const hw = w/2, hd = d/2;
  // columns
  for (const sx of [-1,1]) for (const sz of [-1,1]) {
    parts.push(boxGeo(col, h, col, sx*hw, h/2, sz*hd));
  }
  const levels = Math.max(1, Math.floor(h/step));
  const s = h/levels;
  for (let i=0;i<=levels;i++){
    const y = i*s;
    // horizontals
    parts.push(boxGeo(w, braceT, braceT, 0, y, hd));
    parts.push(boxGeo(w, braceT, braceT, 0, y, -hd));
    parts.push(boxGeo(braceT, braceT, d, hw, y, 0));
    parts.push(boxGeo(braceT, braceT, d, -hw, y, 0));
    if (i<levels){
      const yc = y + s/2;
      const len = Math.hypot(w, s);
      const ang = Math.atan2(s, w);
      const dir = i%2===0 ? 1 : -1;
      // front/back faces (z = ±hd): diagonal in XY
      parts.push(boxGeo(len, braceT*0.8, braceT*0.8, 0, yc, hd, 0,0, ang*dir));
      parts.push(boxGeo(len, braceT*0.8, braceT*0.8, 0, yc, -hd, 0,0, -ang*dir));
      const len2 = Math.hypot(d, s);
      const ang2 = Math.atan2(s, d);
      parts.push(boxGeo(braceT*0.8, braceT*0.8, len2, hw, yc, 0, ang2*dir,0,0));
      parts.push(boxGeo(braceT*0.8, braceT*0.8, len2, -hw, yc, 0, -ang2*dir,0,0));
    }
  }
  return BufferGeometryUtils.mergeGeometries(parts, false);
}
```
Wait boxGeo signature (w,h,d,x,y,z,rx,ry,rz) — rotation applied about object's own center after translation? applyMatrix4 composes M = T*R*S — rotation about the box center then translate. For a diagonal brace we want the box centered at face center rotated about its center — yes compose does exactly that. ✓.

Note: rotation for side faces: diagonal in ZY plane → rotate about X axis by ang2. boxGeo rx param. ✓.

mergeGeometries with BoxGeometry (non-indexed? BoxGeometry is indexed; all indexed → merge ok, same attributes).

Umbilical arm etc added separately.

Now trees:

```ts
const treeGeo = new THREE.ConeGeometry(2.6, 11, 7); treeGeo.translate(0, 5.5, 0);
const treeMat = new THREE.MeshStandardMaterial({color: 0xffffff, roughness: 1}); // instance color
const trees = new THREE.InstancedMesh(treeGeo, treeMat, COUNT);
const dummy = new THREE.Object3D();
for each: dummy.position.set(x, 0, z); dummy.scale.setScalar(s); dummy.rotation.y = rand*PI2; dummy.updateMatrix(); trees.setMatrixAt(i, dummy.matrix); trees.setColorAt(i, color);
```
Color variation: base #2f4a26 vary lightness.

Bushes: IcosahedronGeometry(1.6, 0) scaled (1, 0.6, 1), color #4a5d33 vary.

Placement RNG: mulberry32 seeded for determinism.

```ts
function mulberry32(a:number){ return function(){ a|=0; a = a+0x6D2B79F5|0; let t = Math.imul(a^a>>>15, 1|a); t = t+Math.imul(t^t>>>7, 61|t)^t; return ((t^t>>>14)>>>0)/4294967296; } }
```

Ground canvas drawing: implement with world→px mapping:

```ts
const W2P_X = (x:number) => (x - GROUND_X0)/GROUND_W * cw; // GROUND_X0=-250000, W=256000
const W2P_Z = (z:number) => (z + 200000)/400000 * ch;
```
Draw:
- fill base #43582f? Florida scrub: mix of green & palmetto & sand patches. base '#4a5d33'.
- 4000 random ellipses alpha 0.08 colors from palette ['#3d5029','#556b38','#5f7440','#6d7a45','#7a7a4d','#8a8355'].