Let me design this carefully.

Key components:
1. Physics sim (window.__rocket) with fixed substep <= 0.02s
2. Scene: Florida coast, ocean, roads, buildings, flat land, green scrub
3. Pad: concrete, flame trench, lattice launch tower, lightning masts
4. Rocket: white body, interstage, dark band, engine nozzles, nose fairing, canvas texture markings
5. Rendering: PBR, ACES, shadows, Sky addon, bloom, fog
6. Plume: particles + light + Mach diamonds; smoke clouds billowing out of trench
7. Camera: low near pad at liftoff, transitions to chase cam within ~100m
8. Sky: blue at ground → black at 100km, stars above 70km, driven by altitude
9. Trail: white contrail from trail points

Physics details:
- m0 = 550000, dryMass = 220000, burn 200s. mass falls linearly m0→dry over 200s.
- Thrust T = 1.3*m0*g0 at start, limited to 3*m*g0 (throttle), zero after burn. So T = min(1.3*m0*g0, 3*m*g0) during burn, 0 after.
- gravity g(h) = g0*(R/(R+h))^2
- Pitch: 0 at liftoff; after 10s grows, reaching ~0.5 rad at 150s, never decreases. E.g. pitch(t) = 0 for t<=10; then 0.5 * ((t-10)/140)^? Let's make it ramp: pitch = 0.5 * pow((t-10)/(150-10), 1.5) for 10<t<=150, and 0.5 after? "reaching about 0.5 rad at 150 s, and it never decreases". After 150s maybe continue increasing slowly or stay. Let's do pitch = 0.5 * min(1, (t-10)/140)^1.2 for t>10, and maybe continue to ~0.7 at 200s? Keep simple: saturate at 0.5 after 150s? Actually gravity turn continues; let's continue slowly: pitch = 0.5 for t in [150, ...] then keep increasing at slow rate? The spec says reach about 0.5 at 150s and never decreases. Could keep growing slightly: from 150s to 200s, pitch = 0.5 + 0.1*(t-150)/50 → 0.6 at 200. That's fine.

- Equations: thrust direction at angle pitch from vertical. Axial: a_thrust = T/m along thrust axis. Vertical component: a_v = (T/m)*cos(pitch) - g(h). Horizontal: a_h = (T/m)*sin(pitch). Integrate alt += v_v dt... Actually need position in 2D plane: x (horizontal), y (vertical altitude). vel magnitude: sqrt(vx^2 + vy^2). alt = y. Clamp y >= 0; if y would go below 0, set to 0 and vy = max(vy, 0)? "rocket cannot go below the pad". During liftoff, vertical velocity starts at 0 with thrust > weight so it lifts. After burn, it's in ballistic.

Compute acc: net vertical acceleration = (T/m)*cos(pitch) - g(h) as reported? "acc (net vertical acceleration, m/s^2)" — yes.

State: t, alt, vel (total speed? or vertical?), acc, pitch, speed. Hmm: "vel (m/s)" and "speed" separately. vel likely vertical velocity? And speed = total magnitude. Let's make vel = vertical velocity (altitude rate) and speed = total speed magnitude. Or vel = total speed and speed = ? Ambiguous. I'll make: vel = vertical velocity (m/s), speed = magnitude of total velocity vector. state() returns both.

- Thrust direction: heading — let's pick horizontal direction along +X (over the coast / east toward ocean). Cape Canaveral: launch east over ocean. Ocean on horizon behind pad... "the Atlantic Ocean on the horizon behind the pad" — hmm, behind the pad. Launches go east over the ocean; the camera looks up from low near pad. Let's put ocean in +X direction (east), pad on land, and rocket flies toward +X over the ocean. Camera looks from pad toward sky... camera near pad looking at rocket, background ocean. Fine.

- Substep: dt_sub <= 0.02. Loop: while (remaining > 0) { h = min(0.02, remaining); integrate; }.

- Reset: t=0, pos on pad (alt 0), velocity 0, trail emptied keep same array object (so window.__rocket.trail is same array; reset sets length = 0).

- step(dt): advances simulated time by dt. Records trail point each step() call: {x, y, z} world points of the rocket. Trail pushed once per step() call, not per substep. z = 0 presumably (flight plane along X-Y). y = altitude + pad height.

Trail: "array of {x, y, z} world points of the rocket, one per step() call". So on each step() call, push current world position. Max size? Could get large over minutes... at speed x30, 200s sim = 200/(dt_per_frame*30)... step called each frame, each step advances up to (1/30)*30 = 1s, so ~200 calls for burn, plus beyond? Burn ends at 200s but flight continues — spec doesn't say to stop. Mount: flight lasts minutes? Burn 200s. After burn, rocket continues ballistic upward. Sim continues. step(dt) any dt. Trail points one per step call — with paused at end? Let's cap trail at, say, 4000 points to avoid unbounded growth; shift when beyond. Hmm "keep the same array object" — fine to mutate with length. I'll cap at ~6000.

Playback speed: speed 1 for t<10, then 10, unless viewer chose: keys 1,2,3 and three buttons set x1,x10,x30. state().speed returns current value. reset() clears viewer's choice. So: viewerChoice: null | 1 | 10 | 30. currentSpeed = viewerChoice ?? (t < 10 ? 1 : 10).

The render loop calls step(min(delta, 1/30) * speed) when not paused.

Camera: low near pad looking up at liftoff; once rocket clears tower (alt > ~150m?), viewer travels with it, chase cam within ~100m. Smooth camera motion (lerp).

Sky: use THREE.Sky addon? Sky addon is sun-based; giving altitude-driven color would need custom shader. Spec says "atmospheric scattering in the sky (e.g. the Sky addon or your own shader)" and "Sky: from blue at the ground to black at 100 km... Stars appear above ~70 km, clearly visible above 100 km. Drive the sky from the rocket's altitude."

Simpler robust approach: custom sky dome shader with gradient based on world-ish direction + altitude-driven colors, plus a star field (Points) with opacity driven by altitude. Let's implement a custom shader sky sphere centered on camera/rocket, with uniforms: topColor, horizonColor, plus sun disc glow. And stars: Points on a large sphere, material opacity = smoothstep(60km, 110km, alt). And sun light always.

Aerial perspective: fog — THREE.FogExp2 light blue, but at high altitude fog should thin? Could adjust fog density based on altitude: density = base * exp(-alt/8000) or similar. That gives aerial perspective near ground and clearer/black sky at altitude. Also the ocean/horizon pale.

Renderer: ACESFilmicToneMapping, exposure ~0.6-0.7. Shadows: directional light with shadow camera following rocket? Shadows on ground from rocket — once rocket is high, shadow would be far away; keep shadow camera size moderate and follow rocket's horizontal pos. Simpler: directional light with a reasonably large shadow camera centered near pad; as rocket ascends, shadows matter less. But "shadows from the sun" required — fine, ground receives shadow of rocket near liftoff. Let's make the shadow camera follow the rocket xz position with size ~200m so rocket shadow visible while low... Actually shadow should stay visible near pad during liftoff; as rocket climbs, shadow moves away xz (rocket moves horizontally). Shadow camera can follow rocket position with extent ~300m. Fine.

Bloom: UnrealBloomPass via addons. Need EffectComposer, RenderPass, UnrealBloomPass, OutputPass. Careful with tone mapping order: with composer, use RenderPass → Bloom → OutputPass (which applies tone mapping & sRGB). Set renderer.toneMapping = ACESFilmic; OutputPass handles it.

Plume: 

- Engine flame: cone/cylinder with additive shader material (flickering), plus sprite particles for core.
- Mach diamonds: series of small glowing discs/rings along the nozzle trail — can fake with a shader on a cone: bands via sin(y*freq + time). Good.
- Smoke clouds from trench: particle system with many sprites (soft radial-gradient canvas texture), spawned during burn, billow sideways out of trench along ground (z direction? trench shoots smoke out sideways perpendicular to flight direction), then rise. Implement a pool of ~300 particles with life, position, velocity, scale growth, opacity fade.
- Plume: long cone + particle trail behind rocket. Plume grows longer/wider as air thins: scale plume by altitude (longer, wider as density decreases). Particle-based plume: sprites spawned at nozzle, moving opposite to thrust axis (relative velocity), expanding, fading. Also a core cone mesh for the bright core.

- Flickering light: PointLight at nozzle, intensity flickering with burn; lights pad & rocket.

- Contrail: THREE.Line or TubeGeometry along trail points, white, fading with age. Line with vertexColors and transparent. Line width is thin; could use a ribbon... Simple: use THREE.Line with LineBasicMaterial (1px) plus maybe tube. Better: a tube built each frame from trail points? Rebuilding tube each frame is expensive-ish but trail ≤ few hundred points; fine to rebuild occasionally. Alternatively use many sprites along trail (soft white) — looks like contrail, soft, volumetric-ish. I'll do sprites: white soft sprites along trail points, scale ~ grows with age, opacity fades. Plus a thin line. That looks good and soft.

Launch smoke: spawn at trench exits (two sides), biased sideways + along -? Smoke rolls sideways out of trench along ground then rises. Trench direction: flight along +X, trench axis perpendicular (along Z). Smoke exits at z = ±trenchExit, velocity along ±Z, slight downward/forward, then rises (buoyancy) after a while. Also initial huge billow ring around pad.

Clouds: use additive? No — smoke should be normal (white/gray) lit. Use SpriteMaterial with soft texture, normal blending, opacity per particle. Sprites always face camera — good.

Rocket construction (group):
- Body: cylinder radius r = 1.85 (diameter 3.7), length ~ (70m total). White PBR material (MeshStandardMaterial, color white, roughness 0.35, metalness 0.1).
- Nose fairing: cone-ish (use LatheGeometry for nose profile) smooth from body radius to tip.
- Interstage: cylinder band with darker material (e.g., tan/gray) — "interstage and a darker band".
- Engine section: cylinder slightly narrower + nozzles: 3-5 cones (open-ended cylinders with flaring): use CylinderGeometry with different radii (top small, bottom large), dark metallic, openEnded false, side DoubleSide.
- Grid fins maybe: small fins.
- Canvas texture: white body with flag (US flag simplified stripes + blue field with dots) and lettering "FALCON-9" or "SPACEX"? Avoid trademark? It's fine to write "FALCON 9" style text? The user asked "Falcon-9-like". I'll put text "FALCON-9" and a flag drawn on canvas. Good.
- Texture applied to body cylinder via canvas texture 1024x512: white background, subtle panel lines, text vertical, flag.

Units 1 = 1m everywhere.

World layout:
- Ground plane: huge, maybe 200km x 200km, with canvas texture: green scrub noise, roads. Actually separate: ground base color green; roads as dark lines drawn on the same canvas texture (canvas 2048x2048 covering e.g. 30km area centered near pad). Beyond texture... plane large with fog; beyond 30km color flat. Could use two planes: detailed 40km, far plane. Simpler: one canvas 2048 covering 60km, plus fog hides edge (fog density tuned so at 40km it's hazy). Actually aerial perspective: distant paler/bluer — fog does that.

- Ocean: plane to the east (+X beyond coast line). Coast line along Z direction at x = coastX (e.g., 2km east of pad?). Cape Canaveral: ocean east. Land for x < coastX, ocean for x > coastX. Put pad at x=0, coast at x=3km, flight direction +X over ocean. Ocean plane: big, blue, slight shader waves? Use MeshStandardMaterial with normal-ish animation — keep simple: color + roughness low + slight emissive? Use MeshPhongMaterial with shininess, animate normal? Simplify: MeshStandardMaterial color deep blue, roughness 0.25, metalness 0.1; animate a subtle envMap? No env map. Could animate vertex waves with onBeforeCompile... Keep simple but nice: a ShaderMaterial for water: gradient + moving sine sparkle. I'll do MeshStandardMaterial with a canvas noise normal-ish? Simpler: two overlapping planes with slight opacity. Let me do a custom cheap water shader: color varies with sin waves, spec glint from sun direction. That's a nice touch but adds complexity. I'll do a moderately simple ShaderMaterial: base deep blue, fresnel-ish lightening toward horizon, moving specular streak. OK.

- Buildings: low boxes scattered near pad area (x from -5km to coastX, z ±), gray-white, plus a couple of taller? Low buildings around. Roads: drawn on ground canvas texture as dark strips with dashes.

- Tower: lattice structure — build from BoxGeometry beams (thin boxes) arranged in 4 legs + cross braces; height ~80m. Simple lattice: 4 vertical columns at corners, horizontal rungs every 5m, diagonal braces. Use InstancedMesh for rungs/braces for performance. Color: light gray/tan. Plus a white umbilical arm extending to rocket at ~55% height, and a lightning mast? Masts separate.

- Lightning masts: 2-4 tall (~120m?) lattice masts around pad (at corners ~150-200m away), thin cylinders/tapered with cross braces, with small sphere top + red beacon light. Build lattice from thin boxes or use CylinderGeometry tapered (radius 0.5 top, 1.5 base) — simpler, fine. Maybe lattice via thin box frame 4 legs small. Keep simple tapered cylinders with darker color + small red blinking spheres.

- Pad: concrete cylinder or box (30m x 30m x 1.5m), scorched circle in middle, flame trench: actual recessed area? Visual: pad box with a dark slot (trench) along Z through it; smoke exits along +Z/-Z sides. Draw concrete texture canvas: gray with noise + cracks.

- Rocket on pad at x=0,z=0, base y = padHeight (~2m?). Let's say pad top y = 2m, rocket base at y=2.

Camera behavior:
- Phase A (liftoff): camera at low position near pad, e.g. (x=-18, y=3, z=45) looking at rocket; slight slow drift. Looking up.
- Once alt > 60m (clears tower? tower 85m tall; rocket top at alt+70; tower top 85m; rocket clears tower when base... hmm "once the rocket clears the tower" — when rocket base above tower top, i.e., alt > 85m. With speed x10, tower clears around t≈? Thrust-to-weight 1.3; net acc ≈ 0.3*9.81 ≈ 2.94 m/s² early; after throttle limit... thrust limited to 3*m*g0 which at liftoff is 3*550000*9.81 vs 1.3*550000*9.81 → min is 1.3*m0*g0 (limit not active at liftoff; limit active when m small: 3*m*g0 < 1.3*m0*g0 when m < 0.433*m0 = 238k, near end of burn (dry 220k) so slightly limited late burn). At net acc ~3 m/s² for ~30s → alt 1350m in 30s... Actually acc increases as mass decreases: T/m grows. Let's just trust sim.
- Chase phase: camera positioned behind and below rocket: offset = rocket.pos - thrustDir*dist + perpendicular... With gravity turn, behind = opposite of velocity. Camera pos = rocket.pos - vel.normalized*90 + up-ish offset; lookAt rocket pos + vel.normalized*20. Smooth via damp.

Camera transition: lerp a blend factor from phase A to chase as rocket alt exceeds ~80m... Actually "once the rocket clears the tower the viewer travels with it". Blend over ~2s after alt > 90m. Use damped lerp of camera position each frame toward computed target.

At high altitude, camera can't follow inside Earth? Rocket flies +X; camera follows at distance; fine. As rocket goes to space (alt > 100km), camera follows, stars visible. Ocean/Earth visible from camera: at 100km, ground tiny but fine, fog reduced. Maybe make fog density depend on altitude: density = 0.00012 * exp(-alt/15000)? At alt 100km, density ~0 → clear space sky (black). Sky color uniforme driven by alt: lerp colors from ground blue → space black as alt 0→100km. Nice: uniform float uAlt.

Stars: Points with ~1500 points on sphere radius 50000 (relative to camera), opacity = smoothstep(60km, 90km, alt). Set material transparent, depthWrite false. Sphere centered on camera each frame (position = camera.position). In space with black sky, stars visible. 

Sun: directional light + sun disc in sky shader (glow toward sun dir). Also lens-ish glow sprite.

Sky shader: uniforms uTopColor, uHorizonColor, uSunDir, uAlt? Compute gradient by view direction y: color = mix(horizon, top, pow(max(dir.y,0), 0.5)); below horizon: darker ground haze color. Sun glow: pow(max(dot(dir,sunDir),0), 800)*sunColor*1.5 + pow(...,8)*0.3. Also faint earth glow? Keep.

Alt-driven: horizon color from pale hazy blue (low) → darker; top from vivid blue → black. Blend in JS each frame: 
- low: top #2a6fd4? Let's do: low alt: top 0x1c5dd0? classic: top #2f6fdd, horizon #cfe2f2 (pale hazy). High: top #000208, horizon #0a1226 (faint blue). Also add sunward brightening.

Atmosphere: also tint renderer clear? Sky sphere covers all. Fog color should match horizon color; update fog color each frame to mix with altitude.

Ocean: at altitude, water color should darken toward space? Fog handles distance; near-camera water stays blue — fine. Could also multiply water color by brightness based on alt? Skip; fog + tone mapping fine.

Now the smoke/plume light flicker: PointLight color orange, intensity flicker random, distance ~120, decay 2.

Plume core mesh: cone from nozzle downward (relative to rocket, pointing -Y in rocket space), additive shader/material with flicker: MeshBasicMaterial color yellow-white, blending Additive, transparent, opacity animated; geometry: cone radius ~1.6, length ~10 (scaling with altitude 4→25). Add inner cylinder white core. Mach diamonds: texture-less—use a shader: cone with shader material producing bands: color = mix(orange, white, band) where band = smoothstep(0.4,0.9, sin(vUv.y*40 - time*30))... Implement small ShaderMaterial for plume cone: gradient alpha (bright at base → transparent at tip), bands pattern, additive. That handles core+diamonds elegantly.

Smoke particles and plume particles: two systems. Plume particles: sprites emitted at nozzle, vel = -thrustDir*(30..45) + slight random, life ~1.2s, scale grows 2→14, opacity 0.5→0, color light gray→white? In thin air plume particles stretch. White-orange tinted near base: color lerp orange→light gray with life. opacity moderate. Cap ~250. Spawn rate ~ 90/s * burnScale.

Exhaust smoke (trench): sprites big (radius 6→40), emitted at trench ends and around pad at low altitude alt<150m and burn active, travel sideways (±Z) 8→25 m/s, decelerate, then rise 3-8 m/s after 2s, fade 6-10s, color white→gray. Cap ~400. This is the big launch smoke look. Also continuous ground cloud when sitting low.

Achieve visual "launch photograph": many soft white particles near pad base, churning.

Trail (contrail): sprites from trail points: cap 600 sprites; each trail point pushes a sprite at that world pos, scale grows with age, opacity 0.35 fading over ~8s... but trail points persist (one per step call). Maybe contrail sprites fade based on sim time since creation; cap array. "The contrail stays in the sky and drifts slowly" — sprites slowly drift +Z/X wind 2 m/s. Keep trail points array per spec (world points). Contrail rendering from trail array each frame: update sprite positions each frame (drift). Manage: contrail sprites array parallel to trail; when trail length exceeds cap, remove oldest sprites (and trail).

Hmm wait — spec: trail = array of points one per step() call. If step called each frame at speed 1 → ~60 pts/s; 200s sim → lots. Cap trail at e.g. 1200; on cap exceed, shift. Shift on array keeps object identity. Good.

Trajectory also: rocket pitch only grows horizontal; pos.x increases; pos.z stays 0. Horizontal velocity from thrust sin(pitch); gravity vertical component only (flat-Earth-ish, using alt gravity) — spec says vertical and horizontal acceleration from thrust component and gravity; gravity acts vertically. Flat earth approximation for x movement. Good — matches "gravity turn".

Physics substep detail:
- mass(t) = m0 + (dry - m0) * clamp(t/200, 0, 1)
- thrust(t) = t < 200 ? min(1.3*m0*g0, 3*mass*g0) : 0. Actually at t=0, 1.3*m0*g0 = 1.3*550000*9.81 ≈ 7.03e6 N. 3*m*g0 at t=0 = 3*550000*9.81 = 1.62e7 — so min is 7.03e6. At dry mass: 3*220000*9.81 = 6.47e6 < 7.03e6 → limited late-burn. Good.
- pitch(t): 0 for t<=10; else 0.5*min(1,(t-10)/140)^1.15 + (t>150 ? 0.12*min(1,(t-150)/50) : 0). Fine.
- acc_v = (T/m)*cos(pitch) - g(h); acc_x = (T/m)*sin(pitch). Actually if pitch measured from vertical, horizontal acc = (T/m)*sin(pitch). Yes.
- Integrate: v = (vx, vy); pos.x += vx*dt; y += vy*dt; vy += acc_v*dt; vx += acc_x*dt. Clamp y>=0: if y<0 { y=0; vy = Math.max(vy, 0); } Only clamp at pad; once flying never below.

Wait "vertical acceleration" report: net vertical acceleration = acc_v (T/m cos p − g). During ballistic it's −g — fine.

Speed state = sqrt(vx²+vy²). vel state: I'll report vertical velocity vy as "vel". Document clearly.

state(): { t, alt, vel, acc, pitch, speed }.

Also launch clamps: "the rocket cannot go below the pad".

Reset: t=0, pos {x:0,y:0,z:0}? Rocket base at pad top; let physics y = altitude above pad (0 = pad). Rocket world y = padTopY + y. trail emptied (keep same object: trail.length = 0). viewerChoice = null; paused stays? reset() doesn't mention paused; keep paused as-is.

step(dt): if dt<=0 return; n = ...; substep h = min(0.02, remaining). Do the integration. Push trail point (world coords: x = pos.x, y = padTopY + pos.y, z = 0). Update mass etc.

speed(): viewerChoice ?? (t<10 ? 1 : 10). viewerChoice set via keys 1/2/3 and buttons; reset clears choice (viewerChoice = null).

Keys: '1' → 1, '2' → 10, '3' → 30. Buttons in overlay. Also 'Space' toggles pause? Not required but nice; spec mentions paused boolean; render loop checks paused. Add 'Space' or 'P' toggles pause — harmless. Buttons: x1 x10 x30 and pause button? "and three buttons set x1,x10,x30" — include exactly those + maybe pause. I'll add a pause button too (harmless). Actually keep it minimal: four buttons: ▶/❚❚, x1, x10, x30.

Overlay: shows T+ time, altitude km, velocity km/s or m/s, speed multiplier. "Show the speed and the mission data (T+ time, altitude in km, velocity)".

Mission data: T+ = t seconds format T+mm:ss. Velocity m/s or km/s — show km/s with 2 decimals. Altitude in km.

Now rendering loop:
- delta = clock.getDelta(), clamp delta<=0.05.
- if (!paused) step(min(delta, 1/30) * currentSpeed). Per spec: "The render loop calls step(min(delta, 1/30) * speed) when not paused." Exactly that.
- Update rocket group position/rotation. Rotation: pitch about Z axis (flight along X in XY plane): rocket.rotation.z = -pitch? Rocket points up (+Y). Pitch from vertical toward +X: rotate about Z by -pitch (rotating +Y toward +X is rotation about Z by -angle? Rotation about Z by θ maps +Y=(0,1,0) → (-sinθ, cosθ, 0). We want +Y → (sin(pitch), cos(pitch), 0). So θ = -pitch. Yes rotation.z = -pitch.
- Update sky uniforms (uAlt = rocket alt), stars opacity, fog density/color, ocean brightness maybe.
- Update particles: smoke, plume, contrail.
- Update plume mesh scale/visibility: visible while thrust>0 (t<200). Plume length scale: base 10 * (1 + alt/8000) capped ~ 5x? "grows longer and wider as the air thins": plume scale = 1 + (1 - rho)*? Use altitude factor f = min(1, alt/20000): length = 12*(1+3.5f), width = 1+2.2f. Also flicker intensity.
- Update plume light: intensity = thrust * flicker; position at nozzle in world.
- Update camera: blend phase.
- Update shadow light target to rocket horizontal pos.
- Update overlay text (throttle to every ~100ms or every frame; cheap enough every frame with textContent — do every frame but only when changed... fine every frame).
- composer.render().

Camera details:
- Phase A target: pos A = (-26, 4.5, 40) relative pad? Camera low near pad looking up at rocket: position (x=-24, y=5, z=42), lookAt rocket (0, 30, 0). Slight orbit/drift with time: camera.position.x = -24 + sin(time*0.1)*2.
- Phase B (chase): rocket world pos P; velocity dir d = normalize(vel3); cameraPos = P - d*85 + sideOffset (perp, e.g., world up-ish + z offset 12) ; lookAt P + d*30. Smooth with damp factor 1 - exp(-3*delta).
- Blend: t = clamp((alt - 80)/60, 0, 1) → smoothstep; camPos = lerp(posA(anchored to rocket? no, A is world fixed), chasePos, blend). Hmm during transition alt>80, camera fixed at pad pos → moving to chase far behind moves fast; blend over the transition smoothly: camPos = mix(A, B, blend). With damp, smooth. Also lookAt: mix(lookAtA (rocket-ish), lookAtB, blend). Good.

Also maybe when paused, camera still works (rocket static).

Lighting:
- Sun: directional light, color warm white, intensity ~3 (with ACES), position sunDir * 1000 relative to scene center; shadows enabled: castShadow with camera box 60m near pad? Shadows from rocket to pad needed during liftoff; when rocket high, shadow far away — attach shadow camera to follow rocket xz with size 120m, so ground shadow visible long. But ground plane huge; shadow camera cropped 120m — fine, rest unshadowed (acceptable: low sun gives long shadows... short). Let's set sun elevation moderate (~35°) from south-east azimuth. shadow.mapSize 2048, bias -0.0005.

Ambient: hemisphere light (sky blue, ground green/gray) intensity 0.5; at altitude, hemisphere should dim? Could lerp intensity with alt (space: darker, but then rocket unlit — stars black sky, sun still lights rocket: directional stays). Lerp hemi 0.5→0.12 with alt 0→100km. Also sky shader sun glow ensures brightness.

Bloom threshold ~0.85, strength 0.55, radius 0.4. Flame/plume additive bright → blooms nicely.

Ground canvas texture (2048² over 50km): base green (#5a7d3f-ish varied patches), roads: dark gray lines (e.g., a highway along Z at x=-2.5km, another along X at z=1.5km?), a smaller road to pad, patches for fields. Draw some scrub texture noise: random small darker green dots/blobs. Repeat? No repeat — just one big texture; at 50km across, 2048px = 24m/px — chunky near camera. Better: detailed region texture 8km across for 2048px (4m/px) covering pad vicinity, and a far overlay? Use two planes: near 12km (canvas 2048, 6m/px) and far 80km flat colored plane slightly lower. Fog hides seam (fog at 12km ~ moderate). OK.

Ocean plane: from x=coastX to x=coastX+80km, z ±80km. Height y=0.2 below land (land slightly raised? keep both at y=0; ocean y=-0.5). Shader water: simple.

Buildings: ~60 boxes scattered x∈[-6km, coastX-0.3km], z∈[-7km,7km], avoiding pad/roads: distance from pad > 150m and from roads. Heights 5-18m, colors off-white/gray/tan. InstancedMesh with per-instance color? Use MeshStandardMaterial with vertexColors? InstancedMesh supports setColorAt. Yes.

Roads: draw into near-ground canvas AND far ground? Draw roads only on near canvas; far plane flat green. Plus add 2 road meshes far? Fine.

Also draw pad area concrete pad via mesh: box 40x1.5x40 concrete texture; trench slot: dark box inset along Z: thin black box at pad top center (width 3m along X? trench along Z axis under rocket: slot along Z, width 2.5, depth 1.2). Smoke spawns at z=±3 from trench ends (top surface) — actually smoke rolls out of trench along Z at the pad sides. Pad 30x30; trench exits at z=±15 side faces. Spawn points (0, 1.6, ±15). Also smoke billows outward/down around base.

Tower: at x=-8 (west of rocket), height 78m. Build legs at (±2.5, ±2.5) around (x=-8, z=0). Rungs every 6m + diagonal braces. White/gray color #c9ced4. Umbilical arm: white horizontal box from tower to rocket at y=42, plus a small crane? Keep: arm box 6x1.5x1.5 from tower to near rocket + a small mast. Also black flag/light? fine.

Lightning masts: positions (±60, ±45)? Spec "tall lattice lightning-protection masts around the pad". 4 masts at radius ~70m, height 110m. Tapered cylinders + tiny cross top, gray, red blinking beacon sphere (blink via time: emissive intensity sin).

Rocket canvas texture (body): canvas 1024x1024: white base, subtle gray panel lines horizontal every ~90px, thin "falcon-9" text vertical along side at x=50%? Cylinder texture wraps around; text should read on one side: place text centered at u=0.5 (facing +Z? cylinder u wraps starting at +X? In three.js CylinderGeometry, u=0 at +X? uv wraps around; orientation fine — put text at u≈0.3, whatever side faces camera at start (camera at +Z looking -Z toward rocket; camera looks from +Z, so rocket's +Z side should face texture center u=0.25 or wherever). I'll place main markings centered so it's roughly facing +Z; slight rotation acceptable.

Actually set cylinder rotation.y so text faces camera start (+Z). Canvas y orientation: texture v=0 at bottom? In three, cylinder uv v=0 at bottom? I'll just draw and set rotation to eyeball.

Canvas: 
- white bg, faint horizontal panel lines #d8dce0
- flag: US-ish flag: 13 stripes at u around 0.5? Place flag box near top (v 0.78) centered horizontally width 180px height 100px: blue canton with white dots, red/white stripes.
- Lettering: "FALCON-9" bold dark navy, vertical? Horizontal along the body? Typical: large letters horizontal around the body readable from side: text rotated -90° (reading bottom-to-top) at u center. Draw text with ctx.rotate: draw "FALCON-9" rotated 90° so reading direction along body height. Also "CAPE CANAVERAL" small text + "USA" flag small near bottom. And black ring near top (interstage handled by mesh band, but texture can include thin dark line at ~0.8 v).

Body mesh: cylinder radius 1.85, height ~46m from y=4.5 (engine section) to 50.5; nose: lathe from radius 1.85 at base of nose (y=50.5) tapering to tip at y≈68 with smooth curve (nose ≈ 70-68). Total height 70m: base 0: engine section y 0-4.5 (nozzles below), body 4.5-50.5 (46m), nose 50.5-69 (~18.5m). Total 70. Good.

Engine section: cylinder r=1.85 h=4.5 dark gray #3a3f44, with 9? draw 5 nozzles: nozzles radius top 0.35, bottom 0.62, length 2.2, positions: center 1 + ring of 4 at radius 1.1. Nozzle material: dark metal, roughness 0.4, metalness 0.9, side: DoubleSide, openEnded true with interior darker. Nozzle tip y at -2.2 below base? Rocket base at pad: engine section base y=0; nozzles extend below 0?? Pad: rocket sits on hold-down clamps; nozzles slightly above trench. Put nozzles from y=1.2 to y=3.4? Simpler: engine section from y=2 to y=6.5; nozzles protrude below engine to y=0.6 (tips). Rocket group origin at base (y=0 = nozzle tips?) Let's define rocket group origin at nozzle tips (bottom). Nozzle tips y=0, engine section 2.4→6.9, body 6.9→52.9, nose 52.9→70. Total 70. On pad, group y = padTop (1.5) + 0. Foot structure: small mounts. Ground clearance: trench depth—smoke from trench at pad level. Fine.

Interstage: cylinder radius 1.87, height 2.2, dark gray/tan (#8a8073?) "darker band" — maybe dark brownish. Place at top of body just under nose? Interstage is typically between stages/nose area. Place at y=46-48 (above? ) Hmm: rocket overall: nose fairing top; below it nose cone; interstage = the band between first-stage body and upper section — as a "falcon-9-like" look, put interstage band near top of first stage: y=44→46.5 dark band; body has sticker "FALCON-9". And "darker band" separate: thin dark band at y≈2.5 engine top? Let's do: interstage band y=44.5→47 (dark #4a4643), and a black thin band at y=8 (upper engine section). Good.

Grid fins: small dark fins near top of first stage: 4 small boxes at y≈42 around, 0.6m chord — nice detail. Skip? Adds realism; cheap. Add 4 fins (BoxGeometry 0.05 x 2.2 x 1.6) rotated 90° each 90°, at corners... grid fins span horizontally. Simple small boxes flat against body — okay.

Blinking lights: small red/white sphere emissive at top & bottom, blink via time — nice detail.

Plume cone: geometry ConeGeometry(1.0, 1, 24, 1, true) — custom shader. Scale: width = 1.6*(1+w), length L. Position: tip at nozzle, expanding downward (-Y): cone geometry apex at +Y/2... ConeGeometry: apex at +Y/2, base at -Y/2? ConeGeometry is a cylinder with top radius 0. Base radius at bottom. We want narrow at nozzle, wide at tip: flip: rotate X by 180°? Place mesh with position y = -L/2 (below nozzle), rotation.x = π (flip so apex up). Let's set apex (narrow) at top near nozzle: rotate π around X makes apex at bottom → wrong. Instead, build custom geometry: CylinderGeometry(r_top=0.55, r_bottom=1.5, 1, 16, 6, true), positioned y=-0.5 (so spans -1..0) scaled (w, L, w). Good.

Shader for plume (additive, transparent, depthWrite false):
uniforms: uTime, uIntensity, uColor1 (white), uColor2 (orange).
varying vUv, vY (0 at nozzle, 1 at tip): use uv.y: cylinder uv.y=0 at top? For CylinderGeometry, uv.y = 0 at bottom? Not sure; use own attribute via position: in shader compute y01 = (position.y + 0.5) / 1.0 (geometry spans -0.5..0.5). vY = 1.0 (at nozzle top) → 0 at tip: vY = position.y + 0.5 (0 at bottom tip, 1 at top). alpha = mix(0.9, 0.0, vTip) where vTip = 1 - vY. bands = smoothstep(0.35, 0.9, sin(vY*45.0 - uTime*28.0)); color = mix(uColor2, uColor1, bands * uIntensity + (vY*0.6)); alpha = (0.25 + 0.75*vY) * uIntensity + bands*0.3; multiply alpha by fade near tip. Keep simple:

float t = vY; // 1 nozzle, 0 tip
float fade = t; 
float band = 0.5 + 0.5*sin((1.0-t)*38.0 - uTime*26.0);
band = smoothstep(0.55, 0.95, band);
vec3 col = mix(vec3(1.0,0.45,0.10), vec3(1.0,0.95,0.75), 0.35 + 0.65*band*t + 0.3*t);
float a = (0.35 + 0.55*t) * uIntensity + 0.25*band*t*uIntensity;
col *= (1.2 + 1.6*band*t);
gl_FragColor = vec4(col * a, a); // premultiplied-ish with additive blending

Additive blending, depthWrite false, side DoubleSide.

Also a bright white core cylinder (r 0.45, length 0.35) MeshBasicMaterial additive white, opacity flicker.

Plume particles: sprite-like via THREE.Sprite per particle? Sprites individually managed ~200 sprites — each a draw call... 200 draw calls + smoke 300 = 500+ draw calls — okay for modern GPU but heavy-ish. Alternative: THREE.Points with custom shader & attributes (position, size, opacity, color). Better performance and single draw call. I'll implement a Points-based particle system with per-particle attributes updated each frame. Textures: soft circle canvas texture as map. Points material custom ShaderMaterial:

attributes: position, aSize, aAlpha, aTint(vec3)
vertex: gl_PointSize = aSize * (300/ -mvPosition.z); varying alpha; 
fragment: dist = length(gl_PointCoord - 0.5); alpha = smoothstep(0.5, 0.0, dist) * aAlpha; color = vTint; normal blending for smoke (soft white), additive could blow out white-on-white; use NormalBlending with depthWrite false, depthTest true.

Two systems: plumePts (normal? plume particles orange-ish white — additive nice) vs smokePts (normal blending white-gray). Use one class with blending param.

Points count: plume 350, smoke 500, contrail 800. Each its own Points. Fine.

Smoke spawn conditions: burn active && alt < 260 (rocket near pad) — spawn rate ~600/s scaled by speed? At speed x10, dt frames spawn fewer... Spawn based on sim-time consumed: rate * (dtSim) where dtSim = elapsed sim time this frame. Plume particles only when thrust>0 (and maybe slight afterburn). Contrail: on each step push trail; contrail sprites = trail-based (not separate particle sim) but with drift + fade: implement contrail as Points too! Points with positions from trail (each trail point a particle with age). Cap 700. Drif drift: pos += wind*dt (wind ~ 3 m/s +X? constant wind vector (2.5, 0.3, 0.8)). Opacity fades with age, size grows slowly. Good.

Trail spec wants world points array — keep it; contrail points render from it but Points needs positions in buffer we update — sync each frame: set position attribute from trail[i] with drift applied... simpler: Points positions store absolute world positions; each frame, for each i, pos += wind*dt (drift), set needsUpdate. Trail array itself stays pristine (spec) — drift only visual. Hmm but then contrail drifts from trail points — "the contrail stays in the sky and drifts slowly" — fine visual.

Spawn smoke: convert step dt sim: spawnRate_per_simsec * dtSim. Each smoke particle: pos at trench exit (0, 1.6, ±15) + jitter, vel = (jitterX, 0.5-2, ±(10..22)) ; life 5-9s; color white→gray (lerp by life); scale from 8 → 40 over life; after age > 2s, vel.y += buoyancy (rise 4-7 m/s); decel horizontal (vel *= (1-1.2*dt)). Also some base ring smoke at pad that stays & expands.

Plume particle: pos nozzle world + jitter small; vel = -thrustDirWorld*(38 + rand*22) + jitter; life 0.7-1.5s; scale 2→(6..10) (wider in thin air: scale with altitude factor); color lerp white→orange at birth toward light warm gray; alpha 0.7→0.

Nozzle world position: rocket.localToWorld? Compute: nozzle dir = thrust axis in world: thrustDir (sin(pitch), cos(pitch), 0). nozzle at rocket base center: world pos = rocketGroup.position (base at pad) + ... rocket base at group origin; nozzle tip ~ y=0.1. Fire origin = rocket.pos + small. vel = -thrustDir * speed.

World rocket pos: x = pos.x, y = padTopY + pos.y, z = 0 (group position). Base tip at y=0 of group → nozzles near y=0.1.

Rocket mesh: group; add meshes with origin at base tips.

Contrail sprites behind: at spawn point, tiny scale 2; grows to ~26 over 8s, alpha 0.5→0 over ~14s. Cap 700 points; remove oldest.

Frame cost: fine.

Sky shader (BackSide sphere radius 40000, follows camera):

uniform vec3 uZenith; uniform vec3 uHorizon; uniform vec3 uSunDir; uniform vec3 uSunColor; uniform float uSunIntensity;
varying vec3 vWorldDir;
main:
 vec3 dir = normalize(vWorldDir);
 float h = clamp(dir.y, -1.0, 1.0);
 float t = pow(clamp(h, 0.0, 1.0), 0.55);
 vec3 col = mix(uHorizon, uZenith, t);
 if (h < 0.0) col = mix(uHorizon, uBelow, clamp(-h*3.0,0.0,1.0)); // below horizon: darker shade
 sun: float s = max(dot(dir, uSunDir), 0.0);
 col += uSunColor * (pow(s, 1200.0)*2.2 + pow(s, 24.0)*0.16 + pow(s,3.0)*0.05) * uSunIntensity;
 below-horizon handled with uBelow = mix(uHorizon, groundish...) — use fixed darker haze.

vWorldDir: compute in vertex: worldPos - cameraPos? Since sphere centered on camera, dir = position (object space) rotated — use vWorldPos = (modelMatrix * vec4(position,1)).xyz; vDir = vWorldPos - cameraPosition. Since sphere centered on camera, modelMatrix translation = camera pos; dir ≈ position rotated by world orientation — orientation is identity (no rotation). So dir = position normalize. Fine.

Colors by altitude (JS):
alt 0: zenith #1d4f9e? Hmm realistic sky zenith deep blue #2563b5? Let me pick: zenith low-alt: #1b4f9c→ brighter #2a6fd0; horizon: #cfdff0 pale haze. Alt 50km: zenith #050a1a, horizon #7f97b8?? Hmm at high altitude horizon should be dark thin blue line then black. We'll lerp: for t = clamp(alt/100000): zenith = mix(#2c6cd0, #020208, smooth t); horizon = mix(#c7d9ea, #060a14, t2) with subtle blue #1b2b4a at horizon near 100km. Also stars fade in. Fog color = horizon-ish color; FogExp2 density ~0.00035 at 0km → 0 at 100km. Also stars appear 60-100km.

Hmm — but "pale hazy sky near the horizon" at ground: fog color pale blue-ish #cfd9e6.

Fog on ground: FogExp2, density base 0.00030 (visibility ~ 3-4km haze) — with 50km ground maybe too foggy to see ocean? Ocean at 3km should be visible crisply-ish. density 0.00022 → at 3km: exp(-0.66)=0.52 visibility ok. Near-camera haze near horizon pale. Also Sky shader provides backdrop haze. Fine.

Water shader: 
uniform uTime, uSunDir, uAlt; colors: deep #0d3a5c? Actually ocean blue: #14425f deep, horizon haze blend. 
frag: 
  float ripple = sin(p.x*0.35 + uTime*0.55) * sin(p.z*0.29 - uTime*0.4); (p = world xz)
  vec3 n = normalize(vec3(ripple*0.12, 1.0, ripple*0.10));
  vec3 V = normalize(cameraPosition - vWorldPos);
  vec3 L = normalize(uSunDir);
  float spec = pow(max(dot(reflect(-L, n), V), 0.0), 90.0);
  float fres = pow(1.0 - max(dot(n, V), 0.0), 3.0);
  vec3 base = mix(#123a5e, #1f5f86, ripple*0.5+0.5);
  vec3 col = mix(base, #cfe0ea, fres*0.75); (haze toward grazing)
  col += vec3(1.0,0.9,0.7)*spec*1.2;
  (fog applied manually? FogExp2 with standard material only; ShaderMaterial no fog — add manual fog: col = mix(col, uFogColor, 1.0 - exp(-uFogDensity * dist)). distance from camera. Do manual fog with uniforms uFogColor, uFogDensity.

Simpler: use MeshStandardMaterial for water with roughness 0.2 and normalMap-less — looks flat. I'll do the shader; it's fine, include manual fog.

Actually — to reduce code risk, maybe keep MeshPhongMaterial for water: color #16344d, specular #88aacc, shininess 140, flat — with fog automatic. It'll look decent enough with sunglint? Phong specular gives a glint streak from sun. Plus slowly animate a normal? no. I'll do custom shader — moderate effort, big payoff. Include manual fog matching FogExp2 formula: fogFactor = 1 - exp(-d*d * density^2)? FogExp2: factor = 1 - exp(-(density*d)^2). I'll use same formula in shader: f = 1 - exp(-pow(uFogDensity*dist, 2.0)); col = mix(col, uFogColor, clamp(f,0,1)). Consistent with scene fog (FogExp2 uses same). 

Ground material: MeshStandardMaterial with canvas texture — receives shadows, fog automatic.

Roads drawn on canvas: draw dark #33383d lines width 14px (≈ plane 8km/2048px ≈ 4m/px → 14px ≈ 56m? too wide). Near canvas plane 10km across, px = 4.88m: road width 7m → 1.5px. Hmm canvas px too coarse for roads. Alternative: roads as geometry: thin dark PlaneGeometry strips slightly above ground (y=0.02), plus white dashed center lines. Easy and crisp: road = PlaneGeometry strip 6m wide, 10km long, dark asphalt color; dashed center line = series? Use texture? Keep: strip + dashed line via thin planes... Simpler: roads drawn as geometry planes (dark), with a second thinner plane slightly lighter gray for centerline with dash texture from canvas (repeat). That's clean.

Road layout: 
- Highway along Z at x = -2500 (west of pad), from z=-6000 to z=+6000, width 10m.
- Road along X from pad east: from x=0 to coastX, z = 500? Actually launch roads... fine: road along X at z = 800 connecting west highway to ocean road, width 6m.
- Short pad access road from (-40, 700)? Keep 2-3 roads.

Buildings scattered near roads (not on roads/pad). 

Ocean plane: y = -1.5 (below land y=0), from coastX=3000 eastward, z -60000..60000, x 3000..80000.

Land plane: x from -60000 to 3000, z ±60000? Large plane 63000x60000 centered x=-28500. Fog hides far edges. Canvas near texture plane: x 3000..-? Actually near canvas plane: 16km x 16km centered x=-1000, z=0 (covers pad area & ocean fringe? not ocean). Center x = -500 (covers -8.5km..7? no). Let's: near plane 12km x 12km centered (x=-600, z=0) → covers x -6600..5400, z -6000..6000. Canvas 2048. Far plane: 140km x 140km centered x=-3000 (x -73000..67000, z ±70000), y=-0.1, color green; ocean plane y=-1.2 from x 3000→ east, z ±80000. Near plane covers pad; ocean starts crossing near-plane region at coast 3000 (within near plane range x up to 5400) — overlap! Ocean plane y=-1.2 would be under near plane (y=0) around coast... near plane green extends to coast; ocean covers east area at lower height; between x=3000 and 5400 near plane hides ocean. Fix: near plane span x from -6600 to 3000 only (width 9600, not 12000). Use separate far plane for full ±70000 width? far plane x from -73000..3000 (width 80000) centered x=-35000. And ocean 3000..80000 (width 77000). Near plane width 9600 center x=-1800 (covers -6600..3000). z: near ±6000, far z ±70000 center 0. Fine. y: far 0.0, near 0.06 (avoid z-fight), ocean -1.2.

Land color: mid green #66804a with variation; canvas draws patches.

Sky sun position: sunDir — pick azimuth so light rakes from coast side: sun low-ish elevation 30° pointing from az... place sun in direction normalize(vec3(0.55, 0.45, 0.35))? Sun elevation ~ 27°. Warm color.

Shadow: directional light position = sunDir*3000, target at (0,0,0)? As rocket climbs, shadow follows: update light target = rocketPos (clamped) — shadow camera ortho box ~ (-80..80). 3D: shadow.camera left/right/top/bottom ±90; far 3000; near 1? Directional light with shadow camera at light position looking at target. Update light.position = target + sunDir*400 each frame; light.target.position = target; add target to scene.

Stars: Points ~1800 spread on upper+lower hemisphere of sphere radius 45000 centered on camera; size 1.8, sizeAttenuation false? With attenuation off, constant size good. Opacity via material (single alpha) = smoothstep(60000,100000,alt)*0.95. Also twinkle? skip.

Moon? skip.

Sun glow sprite near sun direction — sky shader handles glow; fine.

Rocket shadow on ground during liftoff: directional shadow box ±90m; rocket at pad → shadow visible. Good.

Camera far plane: need to see sky sphere radius 40000 → far 90000. Ground far 80000 wide — far plane 90000 covers. Fog handles far.

Bloom pass on entire scene; sky additive bright sun may bloom — threshold 1.0, strength 0.35, radius 0.5. Sun shader adds >1 colors (2.2) → blooms nicely at sun. Good.

OutputPass: handles tone mapping + color space. Renderer toneMapping = ACESFilmic set; OutputPass reads renderer settings. In three r160+: OutputPass uses renderer.toneMapping/exposure. Yes.

Shadow: renderer.shadowMap.enabled = true, type PCFSoftShadowMap.

Materials:
- Rocket body: MeshStandardMaterial(map: canvasTex, roughness 0.32, metalness 0.18, envMapIntensity 0.6). Without envMap, metallic looks dark — use metalness 0.05 and rely on lights. Add a simple environment? scene.environment via PMREM from a RoomEnvironment? That's an addon: three/addons/environments/RoomEnvironment.js — adds nice PBR reflections. It illuminates everything a bit; intensity moderate. Could help realism. PMREM from RoomEnvironment ~ cheap one-time. I'll add it with scene.environment and tune envMapIntensity... scene.environment applies to all standard materials; set renderer.toneMapping and materials envMapIntensity default 0.5? Keep scene.environment = pmrem(RoomEnvironment). It might brighten sky-less; Sky shader unaffected (ShaderMaterial ignores environment). Water ShaderMaterial ignores too. Good. But environment adds constant light — at "space" the rocket should be lit by sun only; environment slightly lights it — acceptable, subtle.

Hmm — RoomEnvironment import adds runtime cost once; fine.

Canvas textures:
1. bodyTexture (1024x1024): white + lines + flag + text.
2. groundNear (2048x2048): green patches + noise speckles (not roads — geometry).
3. concrete (512x512): gray noise + cracks + stains.
4. softCircle sprite texture (128) for particles.
5. flame core texture? not needed (shader).

Textures need colorSpace = SRGBColorSpace for color maps; renderer.outputColorSpace default SRGB in modern three.

Font: use system fonts ("Arial Narrow", sans-serif) — fine, canvas.

Overlay UI: small dark translucent panel top-left with: T+ time, altitude km, velocity km/s, speed xN, pause button + 1/10/30 buttons. Style: rgba(10,15,25,0.55), backdrop-filter blur, monospace, white text. Buttons highlight active. Position: absolute; pointer-events auto. Buttons pointer events on.

Keyboard: 1/2/3 set speed; Space toggles pause. Buttons: pause (❚❚/▶), x1, x10, x30.

Reset on button? "reset()" triggered via window.__rocket.reset() — also maybe add a Reset button? Nice: add "Reset" button calling __rocket.reset() + viewer choice clear. Yes, add small reset button too. Keep clean.

Simulation step ordering per spec: state(): t, alt (m), vel, acc, pitch, speed.

Physics semantics check: "After 10 s it starts to grow (a gravity turn), reaching about 0.5 rad at 150 s" — pitch(150)=0.5. pitch(t) for t in (10,150]: 0.5 * ((t-10)/140)^1.2. At t=60: 0.5*(50/140)^1.2 = 0.5*(0.357)^1.2 ≈ 0.5*0.294 = 0.147. Reasonable.

After 150: pitch continues slow: 0.5 + 0.15*min(1,(t-150)/50) → reaches 0.65 at 200s. Never decreases ✓.

Mass: m = m0 + (dry-m0)*clamp(t/200,0,1). At t=0: 550k ✓.

Thrust: base = 1.3*m0*g0; thrust = t<200 ? min(base, 3*m*g0) : 0. At t=199: m ≈ 220k+; 3*m*g0 = 3*221k*9.81 ≈ 6.5e6; base = 1.3*550000*9.81 = 7.03e6 → limited at end ✓.

acc_v = thrust/m * cos(pitch) - g(alt); acc_x = thrust/m * sin(pitch).

Alt clamp: y = max(y, 0); if y == 0 && vy < 0 → vy = 0.

Speed = |v|.

step(dt): total advance dt; substeps: while rem > 1e-9: h = min(0.02, rem); ... push trail at end of step() (once per step call) ✓.

One nuance: mass/thrust/pitch are functions of sim t — compute inside substep from current t.

Trail cap: if trail.length > 800 → shift (remove oldest). "keep the same array object" ✓ (mutate).

Contrail points: rebuild/sync each frame from trail: count = trail.length; create Points with preallocated 900; each frame set positions & alphas & sizes from trail data. But drift: contrail drif should move with age — implement contrail points as own particles? Simpler: contrail Points positions = trail points + accumulated drift by age. Compute per frame: for i, age = tNow - timeOfTrailPoint? Trail points don't store t... store t? spec says {x,y,z} only — export only those fields; internal parallel array times[]? "one per step() call" with {x,y,z} objects — keep internal parallel arrays (t, driftOffset sim-time). I'll keep internal array trailMeta aligned: [{t, seed}]. Precompute positions each frame from trail[i] + wind*age + fade alpha = clamp(1 - age/(contrailLife)) where contrailLife ~ 25s? Contrail lingers "stays in the sky and drifts slowly". If step is called every frame at x10, trail points dense — 900 cap → ~90s? Hmm cap 900, life 30s, drift 3 m/s. At x30 & 200s sim: points/s = 30*... step called per frame (~60Hz), each advances up to 1s sim at x30? No — per frame step dt = min(delta,1/30)*speed; at 60fps, dt=1/60*30=0.5s per step; 400 sim-seconds → 800 points. Cap 900 ✓. Fine — contrail = last 900 points.

Contrail width grows with age — Points size attr = 2 + age*1.6 (cap 26), alpha = 0.55 * clamp(1 - age/26) (life 26 sim-seconds). Nice.

Plume visual intensity: thrust fraction = thrust/(1.3*m0*g0) ∈ [0.9..1]; use 1 while burning else 0 → plume visible only burning; also afterburner? no. After burn ends plume mesh hidden, particles stop spawning, smoke spawns fade.

Also engine light: on ground during liftoff: PointLight(0xffa64d, intensity flicker 4000..6000?, distance 250, decay 2) at rocket base + y=2. Point light intensity in three r155+ physical units; with renderer.useLegacyLights default false, intensity in candela-ish; for decay 2, intensity ~ 2000-8000 gives nice local light at 20m. I'll set 6000 base flicker ×(0.7..1.3) scaled by thrustFrac. Also a secondary warm ambient light? fine.

Also small blue engine glow inside nozzle? skip.

Rocket blink lights: two sprites (small sphere + sprite?) Use Mesh sphere r=0.12 emissive red at top and green/white at base; blink via sin(time). Emissive materials with emissiveIntensity animate. Cheap.

Now overlay numbers formatting: T+ mm:ss.s? use "T+ 00:42.3" format: mm:ss.t. Altitude km = alt/1000 with 1 decimal (or 0.1 km). Velocity km/s 2 decimals.

"speed" state: current multiplier shown ("x10").

Camera details final:

phaseB threshold: alt > 90 (tower height 82m; rocket base at alt: when base above 82m, it has cleared tower → alt > 82). blend = smoothstep(80, 140, alt).

Compute A-cam: base pos (-30, 6, 46); rocket at (0, alt+35ish). lookAt = (rocketX*0.3?, clamp(alt*0.55+30, 30, ...)) — look up along rocket: lookAt = (pos.x*0.5, rocketY*0.75 + 10, 0). Also subtle sway by elapsed time: pos.x += sin(elapsed*0.13)*3; pos.y += sin(elapsed*0.07)*1.2. Cap sway small.

Chase: d = normalize(vel + tiny up bias when slow? At start vel≈(0,3,0): d≈(0,1,0); camera = P - d*85 + perp*offset where perp = (0,0,1)*0.6? Choose perp = world z axis: P - d*85 + (0, -4, 18)? Slight side offset for cinematic 3/4 view. LookAt = P + d*25. Damp camera position with dampV = 1 - exp(-4*delta); lookAt point damped similarly (keep smoothed lookAt vector object).

Blend positions: targetPos = mix(A, B, blend); camera.position.lerp(targetPos, 1 - exp(-5*delta)). lookAtSmooth.lerp(targetLook, ...). camera.lookAt(lookSmooth).

When paused, keep rendering; camera still updates with fixed positions — fine.

FOV: 55.

Now water shader code:

vertex:
 varying vec3 vWorldPos; varying vec3 vDir;? compute:
 vec4 wp = modelMatrix * vec4(position,1.0); vWorldPos = wp.xyz; gl_Position = projectionMatrix * viewMatrix * wp;

fragment:
 uniform float uTime; uniform vec3 uSunDir; uniform vec3 uZenith;? keep colors:
 uniform vec3 uDeep; uniform vec3 uShallowTip? simpler: base color uniform uColor; uniform vec3 uSunColor; uniform vec3 uFogColor; uniform float uFogDensity; uniform vec3 uCamPos? use cameraPosition builtin.
 varying vec3 vWorldPos;
 void main(){
   vec3 V = normalize(cameraPosition - vWorldPos);
   float w1 = sin(vWorldPos.x*0.18 + uTime*0.9) * sin(vWorldPos.z*0.23 - uTime*0.7);
   float w2 = sin(vWorldPos.x*0.43 - uTime*1.3 + vWorldPos.z*0.31);
   vec3 n = normalize(vec3((w1*0.6 + w2*0.4)*0.16, 1.0, (w2*0.7 - w1*0.5)*0.14));
   vec3 L = normalize(uSunDir);
   vec3 R = reflect(-L, n);
   float spec = pow(max(dot(R, V), 0.0), 160.0) * 1.6;
   float fres = pow(1.0 - max(dot(n, V), 0.0), 3.0);
   vec3 base = mix(uDeep, uLight, 0.35 + 0.33*w1);
   vec3 col = mix(base, uHaze, fres*0.8);
   col += uSunColor * spec;
   float dist = length(cameraPosition - vWorldPos);
   float f = 1.0 - exp(-pow(uFogDensity * dist, 2.0));
   col = mix(col, uFogColor, clamp(f, 0.0, 1.0));
   gl_FragColor = vec4(col, 1.0);
 }

Colors: uDeep #0e3a56, uLight #1d5b7a, uHaze #c3d8e6, uSunColor #fff2d0.

Fog density uniform synced with scene fog; update per frame.

Sky shader:

vertex: varying vec3 vDir; vDir = position; standard.
fragment:
 uniforms: uZenith, uHorizon, uBelow, uSunDir, uSunColor, uSunGlow (float)
 vec3 dir = normalize(vDir);
 vec3 col;
 if (dir.y >= 0.0) { float t = pow(dir.y, 0.5); col = mix(uHorizon, uZenith, t); }
 else { float t = clamp(-dir.y*4.0, 0.0, 1.0); col = mix(uHorizon, uBelow, t); }
 float s = max(dot(dir, uSunDir), 0.0);
 col += uSunColor * (pow(s, 900.0) * 3.0 + pow(s, 20.0) * 0.14 + pow(s, 4.0) * 0.05);
 gl_FragColor = vec4(col, 1.0);

Below-horizon uBelow = dark #1a2028 (distant ground haze)? Actually sphere radius 40000; below horizon portion hidden by ground mostly. Use uBelow = uHorizon darkened.

Sun in sky at elevation: dir = normalize(vec3(0.45, 0.42, 0.28))? Choose to match directional light direction: sunDir = normalize(vec3(0.55, 0.42, 0.45))?? Sun should come from east/southeast over ocean, morning launch (east over ocean): sun low over ocean → sun dir toward +X (east, over ocean). sunDir (from scene toward sun) = normalize(vec3(0.75, 0.38, 0.25)). Directional light positioned at scene + sunDir*distance. Good — light from ocean side, nice for launch photos (sun behind rocket/over ocean). Camera at +Z looking -Z at rocket... sun would be back-rim from left — dramatic. Fine.

Now particles Points shader:

vertex:
 attribute float aSize; attribute float aAlpha; attribute vec3 aColor;
 varying float vAlpha; varying vec3 vColor;
 void main(){
   vAlpha = aAlpha; vColor = aColor;
   vec4 mv = modelViewMatrix * vec4(position,1.0);
   gl_PointSize = aSize * (320.0 / -mv.z);
   gl_Position = projectionMatrix * mv;
 }
fragment:
 uniform sampler2D uMap;
 varying float vAlpha; varying vec3 vColor;
 void main(){
   vec4 tex = texture2D(uMap, gl_PointCoord);
   gl_FragColor = vec4(vColor, tex.a * vAlpha);
   if (gl_FragColor.a < 0.003) discard;
 }

Normal blending for smoke; for plume additive blending: gl_FragColor = vec4(vColor * a, a) with AdditiveBlending? With additive, color already premultiplied by alpha: set gl_FragColor = vec4(vColor * tex.a * vAlpha, 1.0)? Additive blending adds srcColor*1 + dst*1 (blending: SrcAlpha, One). Set blending = THREE.AdditiveBlending: final = src.rgb*src.a? AdditiveBlending in three = src*srcAlpha? It uses (SRC_ALPHA, ONE). So gl_FragColor = vec4(vColor, tex.a*vAlpha) works: adds vColor*alpha. Good same shader for both; set blending per system.

Points frustumCulled = false.

Particle buffers preallocated with capacity; keep count = active particles; geometry.setDrawRange(0, count). Each frame update arrays for active particles. Store particle data in JS arrays of structs (x,y,z,vx,vy,vz,age,life,size0,size1,r,g,b,alphaMax,type). For simplicity one class:

class ParticleSystem {
  capacity; data: array of particle objects;
  positions Float32Array(capacity*3); sizes, alphas, colors arrays;
  geometry = BufferGeometry with attributes; points = Points(geometry, material);
  spawn(p) { if (data.length < capacity) data.push(p) }
  update(dt, worldWind, buoy?: boolean) {
    for each particle: age += dt; if age > life → mark dead; else integrate pos += vel*dt; vel *= drag; if rise: vel.y += buoy*dt; sizes/alphas computed;
    remove dead (swap-pop or filter; capacity small fine with filter).
    write buffers; setDrawRange; needsUpdate.
  }
}

Particle shape generic; smoke vs plume differ by parameters + material/blending. One class, two instances. 

Smoke colors: white rgb (0.95,0.95,0.95)→gray (0.55) as age→life; tint slightly warm at birth? Keep white-gray. Alpha max 0.5, size 8→ 34.

Plume particles: color near-birth (1.0, 0.85, 0.55)→ (0.7,0.7,0.75); alpha 0.85→0; size 2.2→9 (wider with thin air: scale size multiplier by (1+3*thinFactor)).

Contrail: third system? Contrail as own Points with capacity 900, white, alpha by age, size by age. Data from trail each step: on step() push into contrail spawn (one per step call, like trail). Trail world point + age. Drift wind (2.2 m/s X + slight y 0.4). Life: 26 sim-seconds? But drift per frame uses real dt vs sim dt — smoke/plume/contrail visuals use sim dt (the time passed in sim) for consistency — but smoke should hang in world when paused? If paused, we shouldn't age visuals. Use simDt passed from loop (the dt actually stepped). When paused, pass 0 → frozen ✓.

But careful: smoke at real-time x30 — sim advances lots per frame; spawning smoke count = rate*simDt — fine since spawn immediate.

Frame dt for camera/animation (elapsed) uses clock delta real.

Contrail spawn age-life: life 26s sim-time; drift 2.2*simDt.

Smoke spawn condition: thrust>0 && rocketAlt < 300 && simDt>0; rate = 500/simsec? That's 500 particles/sec... capacity 500 smoke hit. Reduce: rate 120/simsec near pad, at x10 that's 120*simDt per frame; simDt up to 1/3 s per frame at x30/60fps → 40/frame. life ~7s → steady count ~ 120*7 = 840 > capacity 500. Hmm. Use rate 90/simsec, life 6.5, capacity 650. Plume: rate 260/simsec? flight: rate 180/simsec with life ~1.2 → ~216 steady; capacity 300. Plume spawn only while thrust>0: rate proportional to thrustFrac.

But note: spawn rate in sim-seconds: as sim advances faster (x30), per frame we spawn rate*simDt — same steady-state count over sim time ✓ (particles aged by simDt too, life in sim seconds). At x30, particles age 30x faster in sim → but their visual lifecycle in wall-clock is shorter too — correct behavior (they freeze when paused, and slow-mo x1 sees them slowly). ✓.

Smoke should also occur right at liftoff: as soon as thrust>0 (t≈0) — yes thrust>0 from t=0 → smoke billows immediately at liftoff. 

Smoke initial big billow: spawn 8 extra particles immediately on reset? At reset, exhaust not flowing yet... Standard: smoke starts once thrust; fine.

Camera at liftoff: ensure pad & tower visible: camera pos (-30, 5.5, 42), lookAt (0, 32, 0). FOV 55.

Sun glow sprite? skip.

Contrail visible during flight — at altitude thin air: still visible (condensed exhaust) fine. Stop spawning contrail after burn? Contrail spawns only while alt < 80km? Tips fine. Keep spawning while burning only? Real contrails form from exhaust — plume exists only during burn. After burn, contrail fades with age anyway (life 26s < burn remainder? burn 200s; contrail life 26s — so after burnout, trail fades in 26s while rocket continues — "contrail stays in the sky" — hmm should stay as long as trail? "The contrail stays in the sky and drifts slowly." → make life long: 90s sim, cap 900 — during burn (200s, ~400-800 points) visible fully. Drift small. After burnout, trail persists (points frozen in sky, slowly drifting) — matches. Cap 900, shift old. Alpha fade after age>40? Alpha = 0.5 * clamp(1 - age/120) — mostly constant then fades. OK life=120 sim-sec, cap 850 points.

Trail spec: points one per step() call ✓.

Reset: trail.length = 0; contrail system cleared (data=[] buffers updated).

Time formatting helper.

Pause: window.__rocket.paused = boolean. Loop: if (!rocket.paused) rocket.step(...). Space toggles rocket.paused. Buttons set paused too.

Now scene graph node creation — write clean code. Let me also double-check addons imports:
import { Sky } from 'three/addons/objects/Sky.js'; — I'm doing custom sky, skip.
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

All exist in three addons. three version — renderer API: use renderer.setAnimationLoop ✓. Three r160+: outputColorSpace default srgb. UnrealBloomPass okay.

Texture colorSpace: tex.colorSpace = THREE.SRGBColorSpace for map textures.

Shadow: light.shadow.mapSize.set(2048,2048); light.shadow.camera.near=10; far=2500; top/bottom/left/right ±110; bias -0.0008; normalBias 2? MeshStandard with PCFSoft: bias -0.0003, normalBias 1.5.

Now canvas drawing details:

bodyTexture:
 512 wide? Need crisp text → 1024x512 (wrap around 360°, body length 46m → 1024px per 12.6m → text 100px ≈ 1m tall? Font size ~90px bold "FALCON-9" vertical (rotated). Flag: stripes 128px tall? Let's draw: base white #f7f8fa. Panel lines: horizontal lines every 128px faint #d9dde2 2px. Vertical seam lines at u=0.25,0.5,0.75 faint. 
 Flag at (center-90, 120, w=180, h=100): canton blue with white dots grid, stripes red/white 7 each.
 Text: ctx.save; translate(512, 300); rotate(-90deg)?? Text along body height: text rotated 90° so it reads vertically. With cylinder mapping: canvas x = u (around), canvas y = v (bottom→top? v=0 at bottom of cylinder? In three, for CylinderGeometry the UV: u around, v along height with v=0 at... let me think: CylinderGeometry side generation: v = 1 - (y / height)? Actually in source, v goes from 0 at bottom? I recall v = 1 - y/height... Not fully sure; mitigate: also draw text mirrored on other side? Simplest: draw text so it reads either way: place text drawn both directions at u=0.5 and u=0.0/1.0 seam? Alternatively rotate rocket group so that its +Z side aligns with known u. Test-free risk: place markings to appear on two opposite sides: draw at u≈0.25 and u≈0.75 (left and right in camera view?) Camera at z+ looking -z: visible side of cylinder faces +Z. Which u faces +Z? In three cylinder, first vertex at +X? torso: u=0 at (0?) — In three.js CylinderGeometry, vertices generated as x = r * sin(theta), z = r * cos(theta) with theta = u * 2π? Actually source: 
   vertex.x = radius * sinTheta; vertex.z = radius * cosTheta; where theta = u * thetaLength + thetaStart. u = 0 → (0,...) x=0,z=r → +Z! So u=0 faces +Z. Good: camera at +Z sees u=0, i.e., canvas x≈0 (and x=width, seam). But wait camera also orbits around... during chase camera is behind rocket: velocity along +X, camera behind = -X side → sees -X side (left side of rocket). Hmm. Camera phase: at liftoff, camera at +X? No: camera at (-30,5.5,42): mostly +Z and slightly -X → sees +Z/-X corner. After liftoff: chase from behind: camera at rocket - velDir*85 ≈ (-x behind) → looks at rocket's -X side + the flight direction. Markings: place main text at u=0.5 (which faces -Z... wait u=0.5 → x = r sin(π)=0, z = r cos(π) = -r → -Z face). Hmm that's away from liftoff camera and away from chase camera (chase sees -X side: u for -X face: x = r sin(theta) = -r → theta = -π/2 → u = -0.25 mod 1 = 0.75). So:
 - liftoff cam sees +Z (u=0.0/1.0) — flag+text here.
 - chase cam sees -X (u=0.75) — put flag+text there too.
 
So draw markings twice: u=0.0 (left? center at u=0 → split across seam!). Canvas x=0 is seam center. Better rotate cylinder mesh so u=0.5 faces +Z initially: cylinderGeometry then mesh.rotation.y? Rotating mesh changes uv facing relative to camera: rotate cylinder by θ around Y: vertex that was at +Z (u=0) moves to angle θ. New face facing +Z is u such that sin(θ + u*2π) = 0 & cos(...) = +1 → θ + u*2π = 0 mod 2π → u = -θ/(2π) mod 1. Set mesh.rotation.y = π (u=0.5 → +Z? θ=π: u = -π/(2π) mod 1 = -0.5 mod 1 = 0.5 ✓). Then u=0.5 faces +Z (liftoff camera) ✓. Chase sees -X: with rotation π, -X side is u where θ_world = ... let's just also place text at u=0.75 and u=0.25 and flag at both — then any side shows markings. Draw at u=0.25 and 0.75 and 0/1 (seam edges). Simply draw marking set twice per half: centers at u=0.25 and u=0.75 (after rotation: those face +X? u=0.25 → θ = π+π/2 = 3π/2 → vertex x = r sin(3π/2) = -r, z = r cos(3π/2) = 0 → -X face ✓!! So u=0.25 after rot π faces -X (chase camera) ✓ and u=0.75 after rot π → θ = π + 3π/2 = 5π/2 → x = r sin(5π/2) = r → +X face (forward, seen from front... camera behind sees not). Hmm.

Let's simply: rotation.y = π → u=0.5 faces +Z (liftoff view), u=0/1 faces -Z, u=0.25 → -X? recompute: world theta of vertex u after rotation.y=π is rotation of original theta: worldTheta = theta_world_vertex: original vertex at (r sin(u*2π), y, r cos(u*2π)); rotating mesh by π about Y: (x,z) → (-x, -z) → world vertex (−r sin(u2π), r·? ) → world x = −r sin(u2π), world z = −r cos(u2π). Faces +Z: world z = +r → −cos(u2π)=1 → cos(u2π) = −1 → u = 0.5 ✓. Faces +X: world x = +r → −sin(u2π)=1 → sin(u2π)=−1 → u=0.75. Faces -X: u=0.25 ✓.

So: main markings at u=0.5 (liftoff front) AND u=0.25 (chase rear side). Draw the flag/text twice per canvas at those u positions. After rotation, chase (viewing from behind, -X side) sees u=0.25 content ✓. Liftoff view sees u=0.5 content ✓. Other sides plain. 

Canvas y: cylinder v: v=1 at top? In cylinder source, for side: uvs.push(u, 1 - v) where v goes 0 (top?) Let's just think: vertex.y = v * height; v = 1 at top... source: 
 for (y = 0; y <= heightSegments; y++) { vertex.y = - y * segmentHeight + halfHeight? }... I recall: vertex.y = height/2 - y*segH? Hmm. Risk: text upside down. Mitigation: draw text both upright and flipped? No — ugly. Let me recall actual three.js source (CylinderGeometry):

```
for ( y = 0; y <= heightSegments; y ++ ) {
  const indexRow = + y * ( radialSegments + 1 );
  const v = y / heightSegments;
  const radius = v * ( radiusBottom - radiusTop ) + radiusTop;  // hmm
  for ( x = 0; x <= radialSegments; x ++ ) {
    const u = x / radialSegments;
    const theta = u * thetaLength + thetaStart;
    ...
    vertex.y = - v * height + halfHeight;
    ...
    uvs.push( u, 1 - v );
```
Yes I'm fairly confident: v=0 → y = +halfHeight (top), uv.y = 1. So uv v=1 → top. Good: canvas y (texture v=1 at canvas top? In three, texture v=0 is canvas BOTTOM (flipY=true default) → canvas pixel row 0 (top) = v=1 = cylinder top. So draw text near canvas top = upper body. 

Canvas y-axis: canvas pixel row 0 = rocket top. Draw: flag at row ~200 (upper-mid body), "FALCON-9" text vertically around row 300-700, small line below.

Text: read bottom-to-top (typical): draw with save/translate/rotate(-90°): text baseline along direction of body height. With canvas rows increasing downward (body decreasing height), rotating -90° (CCW) makes text reading upward... Let's do: ctx.translate(cx, 500); ctx.rotate(-Math.PI/2); ctx.textAlign='center'; ctx.fillText('FALCON-9', 0, 0) — text extends from left to right along canvas y after rotation: after translate(cx,500) & rotate(-90°), drawing along +x means canvas +row down? rotate(-90°): new x-axis points toward canvas up (row decreasing). Text drawn along new +x goes toward canvas top (rocket up) — reading direction from bottom to top ✓. 

Add small black ring text? Enough.

Flag: draw at two u positions (u=0.5 center x = 0.5*width, u=0.25 center = 0.25*width). Height 130px wide 180px at row 250.

Text vertical length ~ 60px tall width? font 'bold 95px Arial Narrow, sans-serif' width along body 9 chars*~0.55*95 ≈ 470px → spans rows 500±235 → rows 265..735. Slightly overlap flag at 200? Move flag row to 100..230, text rows 300..730. OK.

Ground canvas texture: 2048x2048 covers 12km → 5.86m/px. Base: fill #5d7a41. Add ~3000 random patches: ellipses with green variations (#4e6b38, #6b8148, #55703f, #7a8a52), alpha 0.25, radius 8-60px. Add ~1500 tiny speckles (dark/light) for scrub. Add a slightly lighter strip for the pad area? Pad is separate mesh; fine.

Concrete canvas: 512: base #b9b9b6; noise speckle, darker streaks (oil stains), expansion joint lines every 128px, cracks: random thin polylines. Apply to box top? BoxGeometry single material for all faces — fine (sides get same texture w/ repeat 2).

Soft circle texture: 128x128, radial gradient white center → transparent (alpha): stops (0, rgba(255,255,255,1)), (0.4, rgba(255,255,255,0.8)), (1, rgba(255,255,255,0)).

Water: Mesh.

Lattice tower: use InstancedMesh of thin box (0.18 x 6 x 0.18) vertical legs at (±2.3, ±2.3) → 4 legs, height 78; instanced rungs: boxes (4.6 x 0.18 x 0.18) horizontal across pairs every 6m at 4 sides → per level 4 rungs; 13 levels = 52 rungs; braces: diagonal thin boxes rotated — instanced boxes (0.12 x 8.2 x 0.12) rotated ~±45° on each side... keep: legs + rungs + few diagonal braces. Use one InstancedMesh for rails+rungs+braces? Different rotations — InstancedMesh supports per-instance matrix ✓. Rails: 4 (center pos, identity), rungs: axis-x/axis-z boxes (rotated), braces: rotated around x or z. Compose matrices via Object3D dummy. Manageable ~80 instances. Also add a small top platform box and an umbilical arm box + white cover box. Good.

Masts: cylinder tapered (radiusTop 0.45, radiusBottom 1.6, h 110, 8 seg) + 3 crossbars (thin boxes) + red beacon sphere (r 0.6, emissive red). Positions: (-60, ±50), (55, ±50)? Around pad radius ~75m: (-70,0)? Avoid tower at x=-8... positions (±65, ±45) fine.

Rocket build (group origin at nozzle tips bottom):

- nozzleMat: MeshStandardMaterial({ color 0x3b3f45, roughness 0.35, metalness 0.85, side: THREE.DoubleSide })
- nozzle geo: CylinderGeometry(top 0.32, bottom 0.75, height 2.4, 18, 1, true).
  positions: center (0, 1.2, 0), ring 4 at radius 1.05, angle k*90°: (1.05 cos θ, 1.2, 1.05 sin θ)? nozzles at engine section bottom edge from y=0 to 2.4 — tips at y=0? Put nozzle center y=1.2 spans 0→2.4. Engine cylinder spans y=1.6→6.8 (h 5.2), radius 1.85.
- engine cylinder: r 1.85, h 5.2, center y=4.2, dark gray metal (color 0x54575c, rough 0.6, metal 0.6).
- black band: cylinder r 1.86, h 0.9, y=2.2, near-black 0x1d1f22.
- body cylinder: r 1.85, h 46, center y = 6.8+23 = 29.8 → spans 6.8→52.8. Canvas texture.
- interstage: cylinder r 1.87, h 2.0, center y=51.5? Interstage typically right below nose. Place at y=48.2→50.2 (h 2.0), dark tan 0x454138, metal. But body cylinder is continuous; place interstage band on top of body visually: cylinder r 1.87 slightly bigger over body region — fine (band around it).
  Wait body top 52.8; put interstage at y 50.5→52.6 (h=2.1). Then nose from 52.8. Nose fairing covers 52.8→70.0 (17.2m).
- nose: LatheGeometry from profile: points from (r=1.85, y=0) ... smooth taper to (0.12, y=17.2): profile points: (1.85,0), (1.8,2), (1.55,6), (1.15,10.5), (0.6,13.5), (0.22,16.2), (0.02,17.2). Lathe segments 24. Material white standard (color #f2f3f5, roughness 0.4, metalness 0.05). Add small black stripe near tip? draw canvas on nose? skip — small dark tip cone.
- grid fins at y≈44: 4 boxes (0.06 x 2.4 x 1.7) positioned at r=1.9 rotated so flat side tangential: fin at angle θ: position (1.92 sinθ? ) meh: fin box oriented flat against body: box (width tangential 1.5, height 2.6, depth radial 0.05) at radius 1.88, rotate y = θ. 4 fins at 45°,135°,...? fins at 90° spacing. Dark gray.
- small white rocket fins? Falcon-9 doesn't have fins. Skip.
- blink sphere: top tip (0, 69.9, 0) r 0.14; base (0, 0.3, 0)? base at bottom edge…at (0, 2.5?,) attach at engine bottom edge side. Place base beacon at (1.2, 1.0, 0)? weird. Just top beacon + mid beacon at (0, 52.9?, 0)? I'll do top only + one at y=40 sides... keep top only.
Total ~70 ✓.

Cast shadows: body, nose, engine, interstage, nozzles, tower legs instanced mesh, masts, pad → castShadow = true; ground receive.

Rocket group: add all; rocketGroup.rotation.z = -pitch; position set from sim.

Nozzle fire origin: local (0, 0.2, 0) in rocket space → world: rocketGroup.localToWorld(new Vector3(0,0.2,0)). thrustDir world = (sin(pitch), cos(pitch), 0) (rotate (0,1,0) by -pitch about z: (x,y) = (sin(pitch), cos(pitch))? Rotating (0,1,0) by rotation.z = -p: (x', y') with rotation matrix about z by angle a=-p: x' = x cos a - y sin a = -1*sin(-p) = sin(p); y' = x sin a + y cos a = cos(p). ✓ thrustDir = (sin p, cos p, 0).

Plume cone in rocket group (local): position y=-1 - L/2? Plume mesh child of rocketGroup, at y = -Ltotal? Local: nozzles at y≈0; plume spans y from 0.1 down to -L. In local, mesh position (0, 0.1 - L/2, 0), geometry spans -0.5..0.5 → mesh scale (w, L, w). ✓ rotates with rocket ✓.

Plume light child of rocketGroup at (0, -2, 0)? Light position local (0, 0.5, 0) → world fine as child. Light color 0xffb066, intensity flicker; distance 300, decay 2. Also add a wide dim ground light? One light enough.

Camera effects of plume light on smoke sprites? Sprites are SpriteMaterial/Points with own shader — not lit by light (they use aColor). Set plume particle colors bright (orange near base) — glows visually against ground; plus actual light for ground/pad/rocket ✓.

Ground under plume lights up via point light ✓.

Now the "sky changes with altitude": js update:
 uAlt = alt (m). t0 = clamp(alt/100000, 0, 1);
 ease = t0*t0*(3-2*t0) (smoothstep).
 zenith = lerpColor(#274b8f?, #01030a, ease) — let me pick realistic: ground zenith #2b63c4 → space #010208. Horizon: ground #c3d5e8 → space #070d1f (slightly visible blue). Below: #10151d → #02040a? Both similar.
 Also sun glow strength reduces at altitude? Sun always; keep 1.0.
 fogDensity = 0.00022 * exp(-alt/9000)? At 10km: 0.00022*exp(-1.11)=0.00022*0.33=7.3e-5. At 100km: ~0. Keep floor 0.00002? At 100km nearly 0 → clear. Good. Fog color = horizon color.
 hemi intensity: 0.55 → 0.18 eased.
 stars opacity: smoothstep(60000, 100000, alt).
 Exposure could rise slightly: keep 0.65 → 0.9 at space? At space with sun-only lighting, ground dark, rocket lit by sun 3.0 → fine. Keep exposure 0.75 constant.

Also ocean shader sun spec handles distance; manual fog uses same density → coherent.

Scene background = black (sky sphere covers). renderer clear color #000.

Now overlay HTML/CSS inside the module: create div#overlay; innerHTML structure; style via a <style> in HTML head? The file is TS — we can create elements via document and inline styles to avoid extra CSS files. Easier: use a <style> inserted via JS. Keep simple: inline styles per element.

Font: system-ui.

Buttons created programmatically with dataset action; click handlers.

Also add small "reset" button and keyboard hint text.

The user asked keys 1/2/3 and three buttons — include also a Reset button labeled "Reset" (fine to add) and Pause button. OK.

window.__rocket:
 {
   reset() { ... },
   step(dt) { ... },
   state() { return {t, alt, vel, acc, pitch, speed} },
   trail,
   paused: false
 }

reset(): set internal pos/vel/t; trail.length = 0; contrail visual cleared; viewerChoice = null; (keep paused? spec ambiguous — set paused = false.) Also clear smoke/plume? Sim reset means exhaust stops — but particles from old flight should clear. Also keep flags.

Actually reset also must "trail emptied" and "viewer's choice cleared" — done. Paused: set false? Spec doesn't say; set false for predictability. Fine.

Physics integration per substep:
 t = this._t;
 m = m0 + (mDry - m0) * clamp(t/burnTime, 0, 1);
 thrust = t < burnTime ? Math.min(1.3*m0*g0, 3*m*g0) : 0;
 pitch = ...;
 g = g0*(R/(R+alt))^2;
 accT = thrust/m;
 accx = accT*sin(pitch); accy = accT*cos(pitch) - g;
 v = substep: vy += accy*h; vx += accx*h; x += vx*h; y += vy*h;
 if (y < 0) { y = 0; if (vy < 0) vy = 0; }
 t += h; alt = y (m above pad).
 Store lastAcc = accy.

Note: "acc (net vertical acceleration)" — hmm could mean net vertical accel (thrust-gravity) = accT*cos(p) - g. Yes.

state speed: sqrt(vx²+vy²).

Camera "clears the tower": alt > 78 + something? tower height 78m; rocket base alt; when alt > 78 the base is above tower top → cleared. Blend from alt 80→140.

Edge: alt = y where y = sim altitude (m). Pad top offset 1.5m: physics y = altitude above pad; world rocket y = PAD_TOP + y.

Moon? no.

The render loop:
 const delta = Math.min(clock.getDelta(), 0.05);
 if (!rocket.paused) { const speed = currentSpeed(); const simDt = Math.min(delta, 1/30) * speed; rocket.step(simDt); } 
 rocket.state() cached each frame: const st = rocket.state();
 update rocket group position/rotation; update plume (visible = thrust>0; flicker scale/intensity); update particles with simDt (0 if paused); update camera; update sky/fog/stars/overlay; renderer composer.render().

currentSpeed = viewerChoice ?? (t < 10 ? 1 : 10). viewerChoice set by keys/buttons. reset() clears it (spec).

Trail push inside step() per call ✓.

Now the smoke spawn in render loop based on simDt and sim state: need thrust>0: st-ish: thrust>0 if rocket.time < burnTime (t<200) — expose in state? Add internal getter in module: isThrusting() — keep function.

Smoke rate: 130 per sim-second while burning. At x30, simDt ~0.5 → 65 spawns/frame; particle count grows bounded ~life*rate = 6.5*130 ≈ 845. Capacity 900. Hmm particles each with modest fields; update ~900/frame fine.

Plume rate: 220/sim-sec → steady 220*1.4 ≈ 308 (life 0.9-1.5, avg 1.2) → capacity 380.

Contrail: one per step() call (≈ 30-60/frame at 60fps... step called every frame → up to 60 pts/s sim → cap 850, life 120 sim-s → 7,200 needed over 200s burn... cap 850 → shift out oldest — "stays in the sky" — hmm. At 60fps x10, per sim second: 6 points per second; 200 sim seconds → (60/10=6 steps/simsec) → 1200 points total during burn; cap 850 → oldest 350 shifted after ~140s sim. Acceptable. But better reduce spawn: trail only records every step() call but contrail rendering decimates? Trail must have one point per call. Contrail visual uses same points — just cap: if trail longer than 850 shift. Actually spec trail = one point per step() — keep trail itself capped at 900 with shift, contrail mirrors trail. At x30, points/sec ≈ (60fps * 1s) = 60/s? step advances up to 1s sim at x30 → 60 pts per sim-second!? delta 1/60 * 30 = 0.5s sim per frame → 120 steps per sim-second?? no: per real second: 60 frames × 0.5 sim-s = 30 sim-s per real-second; 60 points per real second. 200 sim-s / 30 sim-s per real = 6.7 real-s?? No wait: whole burn = 200 sim-s; at x30, real time = 6.7s. Total step calls during burn: 60/frame × 6.7s = 400 ✓. At x10: 200 sim-s / 10 = 20 real-s → 60*20 = 1200 calls → cap 900 shifts ~300. Fine.

Liftoff duration t<10 at speed 1: 10 sim-s = 10 real-s → 600 calls + remainder... fine.

Stars drift? no.

Ocean plane grid segments: 1 segment enough (shader per fragment) ✓.

Buildings InstancedMesh: MeshStandardMaterial color white + instanceColor variations; castShadow true (cheap), receiveShadow false. Count 70. y = h/2.

Road geometry planes: MeshStandardMaterial color #34383d, roughness 0.9; centerline: texture canvas dash: plane strip 0.3m wide along road length with map (dash pattern, repeat along length) — canvas 16x64? Use 2-pixel: make canvas 8x128 with 4px white stripe — repeat 200 — transparent bg: alphaTest? Use transparent:true, opacity .8. Fine.

Roads: 
- West highway along Z: at x=-2600, width 12, length 12000 (z -6000..6000).
- Pad access road along Z? Let's have road along z=1400? Simpler: main road along Z at x=-2500; side road along X at z=1600 from x=-2600 to coast 3000; small pad access road along X at z=0 from x=-2500 to x=40 (pad, width 8). Hmm pad road crossing pad area — pad at (0,0) size 36 wide: road z=0 would overlap pad box — pad box y 0..1.5 at |x|<18,|z|<18; road strip y=0.03 along x -2500..40: passes under pad box (hidden) ✓ and roads visually end at pad edge — good effect.

Lake/reservoir? skip.

Also Florida: canals? skip.

Birds? no.

Antennas? no.

Now code organization: single module top-to-bottom:

imports, constants, canvas texture helpers, renderer/scene/camera, lights, sky, water, ground (planes, roads, buildings), pad, tower, masts, rocket, plume, particles, stars, UI, physics, loop.

Physics object inline as module-level closure; build UI with buttons wiring.

Let me now carefully write all code. Note about tower instanced meshes: use InstancedMesh for rungs/braces/rails with dummy Object3D.

Tower details: tower base at (-8, 0, 0)? Rocket at (0,0); tower west of rocket at x=-9, foundation. Legs at corners (±2.2) around (-9, 0.0)? Legs box 0.35x78x0.35 at (-9±2.2, 39, ±2.2). Rungs every 6m: at each level, 4 rungs across sides (2 at z=±2.2 running along x (length 4.4+0.35), 2 at x=-9±2.2 running along z). Braces on x=-9±2.2 sides: diagonal every other level: thin box length ~6.9 rotated z by ±50° (in x-y plane) at z=±2.2... diagonal brace box: BoxGeometry(0.16, 6.9, 0.16) positioned, rotated; place on 4 faces; fine.

Umbilical arm: box(6.5, 1.8, 1.4) at (-5.2?, 42, 0) extending from tower toward rocket: tower at x=-9; arm from x=-9+? to rocket x=0: length 7.5, from x=-8.5 to -1: center x=-4.75, box (7, 1.6, 1.3). Plus small cylinder vertical at (-2, 42). Keep simple.

Masts at (-62, ±48) and (58, ±48)? radius ~75; rocket xz=(0,0), tower x=-9 — masts at (±65, ±45), 4 masts. Rocket clears.

Beacon blink: material emissive red; in loop: emissiveIntensity = 1.4*(sin(elapsed*4 + i) > 0 ? 1 : 0.15)? Blink: (elapsed*1.2 + i*0.7) % 1 > 0.5.

Star field: positions: 1900 points, radius 42000 (Sky sphere 38000? make stars radius 40000 inside sphere 45000? Set sky radius 38000, stars 37000 — stars must render in front of sky sphere: sky material depthWrite false + renderOrder -1? Sky rendered with depthWrite false and stars depthWrite false with renderOrder: sky renderOrder 0, stars 1? Points inside sphere; both no depthWrite; stars drawn after sky → visible over it ✓. Sky sphere radius 38000 within camera far 90000 ✓.

Star size attenuation: false, size 2.0-3.0 varied? Points single size; use size 2.2, opacity 0.9*starOpacity.

Camera far: 120000.

renderer: antialias true, powerPreference high. shadowMap enabled. setPixelRatio(min(devicePixelRatio, 2)).

Bloom pass: UnrealBloomPass(new Vector2(w,h), strength 0.5, radius 0.45, threshold 0.82). Exposure: 0.75.

Composer with OutputPass last.

Resize handler: renderer.setSize, composer.setSize, camera.aspect update.

Check rocket world offset: rocket base at padTop: PAD_H = 1.5; rocket group y = PAD_H + alt.

Physics y (alt) starts 0 → rocket base at pad top ✓.

Trail points: {x: pos.x, y: PAD_H + alt, z: 0}.

Overlay update: `T+ ${fmt(t)}` etc. Update innerTextContent only if changed (cache string; fine).

Now the overlay should also show speed "x1/x10/x30" highlighted. Buttons: [⏸ Pause] [x1] [x10] [x30] [Reset]. Active styling for x1/x10/x30 based on currentSpeed(). Pause button label toggles.

Wind drift for smoke: (2.5, 0, 1.2)*? "roll sideways" — smoke velocity mostly ±Z (trench axis). Wind: small x drift 2.0. Keep wind (2.2, 0, 0) horizontal + slight up 0.5? Contrail drifts slowly: wind vector (2.5, 0.35, 0.9).

Smoke: spawn at trench ends (x=-0.5? center line, z=±18) — spawn z=±18.5 (pad half-size 18 + margin), y=1.8, x jitter ±1.5. vel: z = ±(14..26), y = 1.5 + rand*3, x = (rand-0.5)*2. drag: vel *= (1 - 0.5*dt) (mild decel), buoy rise after age>1.5: vy += 5*dt clamp vy<9. sizes: 6 → 34+8*rand. alpha 0.65 max. color white → (0.62,0.6,0.58) gray with age. Wind x slight add to vx.

Smoke additionally at base around pad edges: 30% spawn at ring around pad radius 16-20 with outward vel in xz mostly z? Keep trench-only + pad-base: spawn 25% at (±14 random angle, y=1.4) outward radial 6-10 m/s, vy 1. Looks like billow ring ✓.

Plume particles: origin at nozzle (rocket local (0,0.1,0)) world pos computed; vel = -thrustDir*(34 + rand*26) + (jitter ±2.5, ±2.5 each) ; spawn thin-air factor f = clamp(alt/30000, 0, 1); vel multiplier (1 + 2.5f); size (1.6 + f*3) grow to *5; life 0.7 + rand*0.9 (+1.2*f); color: birth (1.0, 0.82, 0.45) → (0.82, 0.84, 0.86) gray-white; alpha 0.85.

Contrail: spawned at step: pos = rocket world pos (base) — point at nozzle: pos + thrustDir*-1. vel wind (2.2, 0.4, 0.9); life 130; size 2.0 + age*1.1 cap 24; alpha 0.5 * clamp(1 - age/120). color white (0.94,0.95,0.97).

Now write the sim: note rocket velocity also used for camera: state returns vel total? state(): vel — hmm "vel (m/s)": I'll interpret as vertical velocity. Also speed returned. Overlay shows velocity km/s = speed*? Use total speed (orbit-ish) — mission data usually velocity = total. Use speed (total). And state shows both.

Alright, also need THREE.Color lerp util.

Camera default FOV 55; near 0.5.

Camera default position before first frame: set at stage A.

Let me now write the code fully, carefully. Length ~950-1100 lines. Let me write it.

Detailed sky shader w/ stars unified? Keep separate Points.

One more: "atmospheric scattering in the sky (e.g. the Sky addon or your own shader)" — custom shader ✓. "aerial perspective (distant things paler and bluer)" — FogExp2 (pale blue) ✓.

"sun shadow" — DirectionalLight castShadow ✓ rocket shadow on pad ✓ (rocket at alt 0 initially; as it climbs, shadow moves with it but shadow camera follows target (rocket xz) — set target each frame to rocket xz clamped y=0 → shadow at pad vicinity while low & ground around: box ±120m → shows smoke? particles don't cast shadows (Points no). Tower casts ✓.

Rocket casts shadow: body/nose/etc castShadow = true; but shadow of rocket at high alt onto ground ±120 box — only visible when directly overhead; fine.

Ocean receiveShadow? ShaderMaterial can't receive shadows easily — skip (shadow on ocean not needed).

Ground: receiveShadow ✓ (MeshStandardMaterial).

Concrete pad: castShadow + receiveShadow.

Roads: receiveShadow.

OK — also need renderer.toneMapping = ACESFilmicToneMapping; with EffectComposer + OutputPass, tone mapping applied in OutputPass (it reads renderer.toneMapping). Set RenderPass then bloom then OutputPass ✓.

Check bloom threshold with ACES: bloom pass works on linear HDR buffer pre-tonemap; threshold 0.85 in linear; engine plume >1 blooms ✓; sun in sky shader (up to 1.9?) blooms ✓.

Points material: since additive smoke? smoke normal blending. Colors >1? smoke <1 fine.

Now the code. Also remember expose __scene/__camera/__renderer/__ready.

Careful with TypeScript strict: no implicit any, etc.

Writing now. I'll write helper functions for canvas textures.

function makeCanvasTexture(w, h, draw): THREE.CanvasTexture {
 const c = document.createElement('canvas'); c.width=w; h...; draw(ctx); const tex = new THREE.CanvasTexture(c); tex.colorSpace = SRGBColorSpace; tex.anisotropy = 4; return tex;
}

Ground near texture: wrap? plane 9600 x 12000 (x by z) — set geometry rotated -90°; mapping: PlaneGeometry(9600, 12000); texture repeat 1. Canvas: x ↔ world x (width 9600), canvas y ↔ world z (12000). Rotation: plane rotated x=-π/2: texture up? flipY default true — orientation might rotate roads/buildings consistency? Buildings placed by world coordinates; ground texture orientation: PlaneGeometry lies in XY facing +Z; rotate -π/2 about X: plane's local +Y (texture up) now points toward -Z world? Rotating plane (local y axis (0,1,0)) by -90° about X: (0,1,0) → (0, 0, -1). So texture v=1 (top of canvas, since flipY) maps toward -Z. So canvas top = south (+? we want canvas top ↔ -Z world). Fine—random patches anyway.

Concrete: repeat 2x2.

Soft circle texture: no colorSpace? It's alpha mask; set colorSpace SRGB anyway fine.

Water shader: as planned.

Now write physics & main loop & camera smoothing with elapsed time from performance.now? Use clock elapsed for subtle sways: const tSec = clock.elapsedTime.

Star points: positions random on sphere: 
 for i<1900: z = rand*2-1 (cos phi), phi = acos? simpler: random dir via gaussian: do rejection. dir.normalize()*40000 + camera-centered each frame (set stars.position.copy(camera.position)).

Sky mesh position follow camera too.

Water manual fog: copy scene fog density/color each frame (uniforms).

Menu UI built once; update function.

One subtlety: "speed is the time scale... 1 for the liftoff (t<10s) and then 10" — currentSpeed(): viewerChoice !== null ? viewerChoice : (t < 10 ? 1 : 10).

State().speed: current speed at call time — include in returned state.

Buttons: pauseBtn toggles paused; resetBtn calls reset(); speed buttons set viewerChoice.

Key handling: e.code 'Digit1' etc, 'Space' toggles pause (preventDefault).

Also wheel? skip.

Let me now write the final code. I'll aim for completeness and correctness. Watch out for: OrbitControls not needed. No trailing semicolons issue. Use `as any` for window.

ParticleSystem class:

interface P { x:number;y:number;z:number; vx:number;vy:number;vz:number; age:number; life:number; s0:number;s1:number; r:number;g:number;b:number; a0:number; buoy:number; drag:number; wind?:boolean; driftX?:number; driftY?:number; driftZ?:number }

update(dtSim, windX, windY, windZ? apply drift) — apply drift as vel add? Keep windDrift property: drift vector added to position each frame. Life/age in sim seconds. Alpha = a0*(1 - age/life)^0.8? Compute alpha = a0 * fade where fade = clamp(1 - age/life). ease in/out: fade = (1 - k) where k = age/life; alpha = a0 * min(1, (1-k)*?? ) let's do alpha = a0 * (k<0.15 ? k/0.15*? ) quick fade-in: alpha = a0 * smoothstep(0, 0.12, k) * (1 - k). Hmm smoke: fade in fast, out slow ✓.

size = s0 + (s1 - s0) * easeOut(k): k eased: sz = s0 + (s1-s0)*(1-(1-k)^2).

Colors: lerp from r,g,b → r2,g2,b2? Particle color already computed per frame from stored colorA/colorB? Store c0: [r,g,b], c1: [r,g,b] → but allocations... store flat number array? Keep small class with fields; ~1500 objects total across 3 systems, update ~ when active. Fine.

For contrail drift: implement inside update by adding driftX*dtSim to position; and for smoke/plume no drift (they have vel). Add drift parameter per system.

Contrail spawns: push {x,y,z, vx=0...} with life ~130, alpha 0.5, size0 2, size1 24.

Contrail fade: alpha = 0.5 * clamp(1 - k, 0, 1) * smoothstep(0,0.02,k)? Fade-in ok.

Points geometry attributes: position (3), aSize (1), aAlpha (1), aColor (3). count attribute as drawRange.

The number of draw calls: sky(1) + stars(1) + ocean(1) + far ground(1) + near ground(1) + roads(4) + centerlines(2) + buildings(1 instanced) + pad(1) + trench(1?) + tower(2 instanced + arm box + platform) + masts(8) + rocket(~15 meshes) + plume(2 meshes) + smokePts(1) + plumePts(1) + contrailPts(1) ≈ 45 draw calls. 

InstancedMesh tower: one InstancedMesh 'lattice' with ~130 instances (rails+rungs+braces). castShadow = true.

Now write everything. Also make sure MeshBasic/Points textures set needsUpdate.

Sky shader must compile: use `varying vec3 vDir;`

Star material: PointsMaterial({ color: 0xffffff, size: 2.0, sizeAttenuation: false, transparent: true, opacity: 0, depthWrite: false, fog: false }). PointsMaterial supports fog property — set fog:false so stars don't get fogged. Sky material: custom ShaderMaterial ignores fog by default ✓ set depthWrite false, side: BackSide, fog false.

Sun direction: const SUN_DIR = new THREE.Vector3(0.72, 0.40, 0.30).normalize();

Hmm, sun should be near east over ocean at moderate altitude morning: elevation atan(0.40 / sqrt(0.72²+0.30²)) = atan(0.40/0.78) = 27°. ✓

Directional light: position = SUN_DIR * 2500 + target; target default (0,0,0) updated to rocket xz (clamped within ±200? no: update to (rocketX, 0, 0) so shadow camera follows rocket; box ±120m).

Light intensity 3.2, color 0xfff1dd. Hemisphere: (sky 0x9db8e8, ground 0x596b47, 0.5).

Ambient? hemi covers.

Scene environment: RoomEnvironment via PMREMGenerator; scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture; — RoomEnvironment import path 'three/addons/environments/RoomEnvironment.js'; in r157+, `new RoomEnvironment()` no renderer arg needed (deprecated arg). Use `new RoomEnvironment()`. envMapIntensity: default 1 on materials; set on materials ~0.35 for rocket/ground? Keep default but reduce for rocket? Set body material envMapIntensity = 0.5, nose 0.5, etc. Ground material envMapIntensity = 0.25.

With ACES tone mapping + exposure 0.78.

Explosion? no.

OK writing the actual file now. I'll be careful about three.js API in current versions:

- renderer.useLegacyLights removed in newer; don't reference.
- renderer.outputColorSpace default = SRGBColorSpace — no need.
- UnrealBloomPass constructor (resolution, strength, radius, threshold) ✓.
- OutputPass() no args ✓.
- scene.environment — fine.
- InstancedMesh: setMatrixAt, instanceMatrix.needsUpdate; setColorAt: needs instanceColor.needsUpdate = true.

For Points custom ShaderMaterial — remember `blending: THREE.NormalBlending`, `depthWrite: false`, `transparent: true`.

Points size: gl_PointSize = aSize * (340.0 / dist). For aSize 34 at dist 30 → 340*34/30 = 385 px huge — cap: clamp gl_PointSize = min(computed, 512.0)? ok.

Frustum culling: points.frustumCulled = false ✓. Sky: frustumCulled false ✓. Water: big plane frustum culling fine but camera moves horizontally — bounding sphere computed fine.

Overlay CSS: fixed position top-left; font 13px monospace; subtle border radius; backdrop-filter: blur(6px). Buttons: padding 4px 10px; background rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.25); color #fff; border-radius 6px; cursor pointer; active state: background rgba(120,180,255,0.35), border-color #9ecbff. Reset button distinct.

Title line "CAPE CANAVERAL · FALCON-9-like"? Add small heading "FLIGHT" maybe "T+ ...". Keep: "T+" big, then rows: Altitude, Velocity, Speed: xN. Also "PAUSED" indicator.

Let me now also handle "the rocket cannot go below the pad" — done via clamp.

Now the camera blend & smoothing: 

let camPos = new THREE.Vector3(-30, 5.5, 44); let camLook = new THREE.Vector3(0, 40, 0);
each frame:
 const st = rocket.state();
 const rocketPos = new THREE.Vector3(st.x? — we don't have pos in state; compute: x = simX, alt; rocket world = (0, PAD_TOP+alt, 0) but x = horizontal position from physics. I need horizontal position: keep in physics closure `posX`. Or compute from state? state doesn't include pos. Keep internal vars accessible: expose in __rocket? Hidden closure fine.

 const anchor = new THREE.Vector3(posX, PAD_TOP + alt, 0);
 phase A: const A_POS = new THREE.Vector3(posX*0.0 - 34 + swayX, 6, 44 + swayZ); target A_LOOK = new THREE.Vector3(posX*0.55, min(anchor.y*0.8+8, anchor.y+10), 0); — during early phase blend→1 quickly after clearing tower.

 phase B: velocity dir from (vx, vy): dir = new THREE.Vector3(vx, vy, 0); if length < 0.5 use (0,1,0); normalize.
 B_POS = anchor.clone().addScaledVector(dir, -110).add(new THREE.Vector3(0, -6, 26)); — chase behind/below/side. Hmm "within about 100 m" — distance = |−110*dir + 26z| ≈ 113 — close-ish to 100 ✓. Try -85: B = anchor - dir*85 + side (0, -5, 22): dist ≈ sqrt(85²+22²) ≈ 88 ✓.
 B_LOOK = anchor.clone().addScaledVector(dir, 30);
 blend = smoothstep(80, 150, alt);
 A_POS/LOOK with subtle drift:
   A_POS.x += Math.sin(elapsed*0.13)*2.5; A_POS.y += Math.sin(elapsed*0.085)*1.0;
   A_LOOK.x = posX*0.4 + Math.sin(elapsed*0.1)*1.5;
 targetPos = A_POS.lerp(B_POS, blend); targetLook = A_LOOK.lerp(B_LOOK, blend); (lerp on clone!)
 camPos.lerp(targetPos, 1 - Math.exp(-4.2*delta)); camLook.lerp(targetLook, 1 - Math.exp(-5.0*delta));
 camera.position.copy(camPos); camera.lookAt(camLook);

Initial camPos set at A_POS so starts smooth ✓.

At t=0, alt=0, blend=0 → camera at A. ✓

Note lookAt at liftoff (alt 0): A_LOOK = (0.4*0? posX=0, 8+0.8*1.5, 0) → (0, ~9.2, 0) looking slightly up ✓ "low camera looking up at liftoff" — camera at y=6, rocket top at 69 — lookAt should be upper: (0, 32, 0) when near ground. Let A_LOOK.y = clamp(anchor.y * 0.55 + 14, 18, 40)? At alt=0: 18+? hmm alt=0: 0.55*1.5+14 = 14.8 — a bit low; use anchor.y*0.35 + 26 → 26 at alt 0 ✓ nice (looking up along rocket). At alt 80: blend grows anyway.

FOV maybe widen slightly when alt high? skip.

Ocean haze at high alt: fresnel haze reduces contrast ✓.

Now the "speed buttons": x1 x10 x30 — active highlight when currentSpeed matches.

Reset: also viewerChoice=null, clear particles, camPos snap? Keep camera where it is (smooth return? It'd zoom wildly from high alt back down to pad — blend is handled by alt→0 blend=0 → target A; camPos lerps smoothly (1-exp(-4.2dt) ~ 8%/frame at 60fps) → smooth ✓.

Also pause state: render loop continues drawing (camera sways? Use elapsed for sway — sway continues while paused — harmless).

Physics reset: posX=0, alt=0, vx=0, vy=0, t=0, trail.length=0, viewerChoice=null, paused=false.

Trail: objects {x,y,z}. reset: trail.length=0 (keep same array reference ✓).

Now be careful: step(dt) must be safe with dt large (e.g., dt=1s at x30 per frame → substeps 50 ≤ 0.02... 1/0.02 = 50 substeps fine).

Update contrail/smoke/plume with simDt: how does loop know simDt? After rocket.step(simDt) returns simDt (I'll return the dt advanced). Loop: const advanced = rocket.step? step returns void; loop keeps simDt variable. If paused: advanced=0.

Also update particle spawn: if (thrusting()) spawn smoke & plume & contrail handled in step? Trail pushes inside step ✓; contrail particles pushed in loop from trail? No — simpler: contrail particles pushed in loop when advanced>0 (one per step call — but loop calls step once per frame; one contrail particle per step call ≡ once per frame ✓ matching trail). Push contrail particle at rocket nose? nozzle world position: compute from rocket group: rocketGroup.localToWorld — allocate temp vectors outside loop.

Now numbers for contrail life: life 130 sim-s. At x30 (30 sim-s/real-s), real life = 4.3s — fine contrail persists visibly across flight.

Cap contrail system at 860; particle system shift removes oldest (data array shift is O(n) but n≤860 fine... shift every frame when at cap could be O(n²) with 60 array ops δ... data.push + occasional shift — data length ~850 always → shift O(850) each step() (60/s) → 51k ops/s — trivial.

Smoke count steady ~ rate*life = 130*6.5 = 845; capacity 900 ok. Hmm at x30 sim, spawn 130*0.5=65/frame; ok.

Smoke visual at x1 liftoff: spawn 130/s*? at x1 60fps simDt=1/60 → ~2.2/frame ✓.

Now plume shader details (code):

const plumeMat = new THREE.ShaderMaterial({
 uniforms: { uTime:{value:0}, uIntensity:{value:1} },
 transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
 vertexShader: `
   varying vec2 vUv; varying float vYin;
   void main(){ vUv = uv; vec3 p = position; vYin = p.y + 0.5; gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0); }`,
 fragmentShader: `
   uniform float uTime; uniform float uIntensity;
   varying vec2 vUv; varying float vYin;
   void main(){
     float t = clamp(vYin, 0.0, 1.0); // 1 = nozzle, 0 = tip
     float tail = 1.0 - t;
     float band = 0.5 + 0.5 * sin(tail * 34.0 - uTime * 26.0);
     band = smoothstep(0.5, 0.95, band);
     float core = smoothstep(0.35, 1.0, t);
     vec3 col = mix(vec3(1.0, 0.42, 0.10), vec3(1.0, 0.92, 0.70), 0.30 + 0.70 * band * core + 0.35 * t);
     col *= 1.1 + 1.9 * band * core;
     float a = (0.30 + 0.65 * t) * uIntensity + 0.4 * band * core * uIntensity;
     a *= smoothstep(0.0, 0.12, t) ; // fade near tip (t→0? no tip is t=0...) 
     gl_FragColor = vec4(col * a, a);
   }`
});

Hmm: fade near tip should be at t→0 (tip): alpha should go 0 at tip. But t∈[0,1], t=1 nozzle — earlier used vYin = position.y + 0.5 with geometry y∈[-0.5,0.5], nozzle at top y=0.5 → vYin = 1 at nozzle ✓. Tip t=0 → fade: a *= smoothstep(0.0, 0.18, t) ✓ (fade as t→0). But t near 1 (nozzle) alpha ~0.95 fine.

Note band pattern: band near tip (tail large) — real plumes have diamonds near nozzle. Put diamonds near nozzle: band = sin((1.0 - t + 0.25)*34 ...)? use tail2 = (1.0 - t) * 30.0 → bands dense at tip, sparse at nozzle — reverse it: bands near nozzle: sin((1.0-t)*34) decreases density near nozzle? (1-t) small near nozzle → sin ≈ small variation → sparse near nozzle → no diamonds near throttle exit. Fix: bands = sin((0.15 + t*0.85) * 36.0 - uTime*26.0)? near nozzle t=1: sin(36*1 + ...) oscillates fast over small y → diamonds near nozzle? derivative wrt t: 36 → period 2π/36 ≈ 0.175 in t — bands spread evenly. Actual diamonds: dense near nozzle, fading downstream — that IS sin(((1-t)*k)) at tip (1-t large → high freq at tip). We want high freq at nozzle: sin(t*40): near nozzle t~1: freq 40 high ✓ at tip t~0: freq ~0 flat ✓. Use band = sin(t * 38.0 - uTime * 24.0). ✓ diamonds near nozzle.

Plume mesh scale: L = L0*(1 + 3.2*thinFactor), W = W0*(1 + 1.9*thinFactor) where thinFactor = clamp(alt/25000, 0, 1). Width W0=1.55? Base cylinder r values (0.55, 1.45).

Plume mesh scale.set(W, L, W); geometry spans y -0.5..0.5 → mesh position y = 0.15 - L/2.

Also inner core: CylinderGeometry(0.34, 0.5, 1, 12, 1, true) MeshBasicMaterial additive color #fff6e0 opacity flicker 0.85..1.0 → also child positioned y=-2.2, scale (1, 4.4, 1)? Make core thicker? Actually core: spans y 0 → -4.5: mesh position y = -2.1, scale (1.15, 4.2, 1.15), opacity = flicker.

Plume visible = thrusting (thrust>0) — set group.visible accordingly (plume mesh + core). Also plume light + plume particle spawn gated.

Flicker: intensity = 0.82 + 0.18*Math.sin(elapsed*47)+... random: f = 0.75 + 0.25*(Math.sin(elapsed*33.7) * 0.5 + Math.sin(elapsed*17.3+1.7)*0.3 + Math.sin(elapsed*91.1+0.3)*0.2).

PointLight intensity = 4200 * flicker * (0.4 + 0.6*thrustFrac). thrustFrac = thrust / (1.3*m0*g0) ≈ 0.9..1.

Smoke spawn rate maybe higher 170/sim-sec during first 40s: rate = 170 * (1 - min(alt/400,1)*0.85).

Now Sky uAlt — actually colors by altitude purely.

Also add a subtle vignette? skip.

Check trail world z always 0 (flight in XY plane) ✓.

Now — one more consideration: the spec says pitch reaches ~0.5 rad at 150 s; gravity turn; "it never decreases" ✓.

The camera during high altitude with stars: scene fog → near 0 ✓, horizon dark ✓.

Ocean visibility at 100km: ground plane still exists, fog near 0 → visible tightly — fine, and from 100km the ocean plane will look like a line; Earth curvature realism not modeled (fine).

Let me write the code now. Also remember not to use OrbitControls (not requested).

Potential pitfall: Sky sphere radius 38000 with camera far 120000 ✓. Stars radius 40000 inside sphere — must be inside sky sphere? Stars drawn on top of sky background (sky has no depth write, renderOrder: sky first then stars). Sphere 38000 < stars 40000 — stars beyond sky radius → both no depth write; draw order: sky (renderOrder 0), stars (renderOrder 1) → stars drawn over sky even though farther ✓ correct since no depth testing conflicts (both depthWrite false, depthTest true against ground? Stars behind ground: depthTest against ground depth buffer ✓ stars occluded by ground properly. Ground drawn in renderOrder 0 anyway (default). Sky renderOrder 0 too but material depthWrite false... sky drawn among transparent? Sky material transparent? Not transparent — opaque renderOrder 0: drawn with opaques sorted front-to-back by depth; sky sphere is huge center camera... it might be sorted last/first unpredictably with opaques (back-to-front for opaques? three.js sorts opaque front-to-back (by depth) for early-z). Sky drawn maybe AFTER ground → covers it? Opaque sorting: by rendering order? three sorts opaque objects by material/program? Actually sorts opaque list front-to-back by z — sky sphere center at camera → depth ~0 → drawn first or last?? Sphere geometry bounding sphere center = camera position → depth ~0 → drawn FIRST among opaques; since material depthWrite=false? If sky doesn't write depth but drawn first, ground drawn after overwrites ✓. But sky drawn first then ground over → fine. However depthTest on sky: ground not yet drawn → sky passes all ✓. Good, plus renderOrder=-1 to be safe? Opaque sort by renderOrder first — set sky renderOrder = -1 (drawn early), stars renderOrder 998 (transparent pass, drawn after opaques), depthWrite false, stars depthTest true ✓.

Ocean/roads/ground are opaque ✓. Smoke/plume/contrail transparent ✓ drawn after opaques ✓.

Set sky material depthWrite false + depthTest true? depthTest against... if sky drawn first with depthTest true and camera near plane... sky verts at 38000 within far — passes ✓.

Star points: depthTest true, drawn in transparent pass after opaques → stars occluded by ground when looking down ✓ visible in space ✓.

Star opacity driven by altitude ✓.

Let me write it all. Also ensure `window.__scene/__camera/__renderer/__ready` — ready set after first rendered frame: in loop after composer.render(), if (!readyDone && firstFrame) set __ready = true.

Now write out the file. I'll number carefully. Also the "speed" displayed: state().speed.

Bench the code mentally once more for the physics & rendering interplay. 

Rocket group rotation.z = -pitch — physics pitch = angle of thrust from vertical ✓ same.

plume local pointing -Y ✓ nozzles at bottom ✓.

Smoke spawn uses rocket nozzle? no, ground-level trench ✓.

Contrail spawn uses nozzle world: compute via rocketGroup.localToWorld(new THREE.Vector3(0, 0.1, 0)) — pass vector, no per-frame allocation: nozzleTmp.

Overlay: Altitude in km: st.alt/1000 toFixed(1); Velocity: st.speed/1000 toFixed(2) km/s; T+: t → mm:ss; Speed: `x${st.speed}`.

Alright — also add subtle rocket exhaust smell? no.

Reset button: after reset, camera lerps back — but particle visuals cleared instantly — fine.

One more detail: initial sky at alt 0 should show coast properly. Fog near 0: density 0.00022 → visibility at 5km: exp(-(0.00022*5000)^2)... FogExp2 factor = 1 - exp(-(d*density)^2) = 1 - exp(-(1.1)^2)= 1 - exp(-1.21) = 0.70 → 70% fogged at 5km — quite heavy. That's okay for hazy Florida look; but ocean visible? At coast 3km: 1-exp(-(0.66)^2)=0.36 — 36% fogged ✓ nice.

Maybe density 0.00017 — slightly clearer. Use 0.00018.

At alt 20km: density = 0.00018*exp(-20000/9000)=0.00018*0.107=1.9e-5 — clear ✓ at 30km: 1.9e-5*exp(-20/9)=7e-6 ✓.

Camera far 120000 ✓.

Directional shadow camera: left/right/top/bottom ±130, near 50, far 4000; map 2048.

Pad mesh: BoxGeometry(44, 1.5, 44) concrete texture; trench: create as separate: pad is box; trench drawn as dark recessed channel — place slim box (width 3.2 x 0.8 x 44) dark at y=1.5+0.05? That raises a raised channel. Better: trench as dark thin box slightly ABOVE pad surface center-south? Visual illusion: dark slot = box (2.8, 0.25, 45) at y=1.52 centered (0,·,0) color near-black with gradient — reads as slot ✓. Actual recessed requires CSG — skip, illusion fine with dark + smoke.

Flame deflector? skip.

Also small white "payload fairing"? no.

Buildings colors: instance color among {#d8d5cc, #c7cdd4, #b8b0a4, #9aa3a8, #e0dccf}. Some 3-6 story boxes: 6-14m heights mostly, few 20m.

Roads: highway strip (12m wide x 13000m) — length along z: geometry rotated; simple PlaneGeometry(length,width) with rotation.x=-π/2 & rotation.z? For a road along Z: plane (width 12, length 13000) in XY→ rotate -π/2 about X: plane's local X stays world X (width 12 across x ✓), local Y (length) → world -Z? (0,1,0)→(0,0,-1) ✓ length along Z ✓. position (−2500, 0.05, 0). Eh rotation.z vs x: use rotation.x = -π/2 then rotation.z... careful with order; simply: geo = PlaneGeometry(12, 13000); mesh.rotation.x = -Math.PI/2; → now plane lies in XZ: local X = world X (width 12), local Y(length) → world -Z ✓. position (-2500, 0.04, 0). ✓ centerline: same geometry width 14?? No: centerline strip plane (0.35, 13000) with CanvasTexture dashes repeat along length. Texture: canvas 8x64, vertical dash white center; set wrapT repeat (set wrapT = RepeatWrapping, repeat.set(1, 1300)); rotation.x=-π/2; position y=0.09.

Side road along X (width 8, length 5600): PlaneGeometry(5600, 8): local X = length ✓; rotation.x=-π/2; local Y→world -Z ✓ width across Z ✓. pos (-1300? center of x from -2600 to 3000 → center 200, z=1500? center z=1500? road along X at z=1500: position (200, 0.04, 1500). length: from x=-2600 to 3000 → 5600, center 200 ✓.

Pad access road along X width 7 length 2700: from x=-2600 to 100: position (-1250, 0.04, 0)? But then road passes to pad center at (0,0) under pad ✓. Hmm pad occupies x∈[-22,22], road to x=100 overlaps slightly ✓ fine (hidden under pad for |x|<22). Good.

Centerline for main highway (dash along z), side road along x (dash orientation: plane rotated; texture repeat along local Y? For X-road I rotated with rotation.x=-π/2 only — local Y becomes -Z; but road runs along X! Plane (5600, 8) local X = 5600 along world X ✓ (length on X) and width (8) along local Y → world Z ✓. Centerline texture: plane (5600, 0.35) with texture rotated 90° so dashes along local X: texture rotation: tex.rotation = π/2? CanvasTexture rotation around center — set texture.rotation = Math.PI/2; texture.center.set(0.5,0.5); repeat along... messy. Simpler: make dashed centerline out of geometry: repeating small white planes? 240 dashes = 240 draw calls — no. 

Alternative: use a ShaderMaterial? Simpler: custom canvas texture for road with dashes drawn along the length: draw the whole road as ONE canvas texture! Road canvas: width = 12m, height = 13000m? Texture aspect: use 128 x 1024 canvas: asphalt gray with dashed white centerline, repeat? Non-repeating: canvas (128, 2048) over 13000m: px along length = 6.3m — dashes 3m dash 4m gap ≈ 10-17px — blurry but okay-ish? Meh.

Cleanest: instanced dashes InstancedMesh: 140 thin boxes (0.35m wide x 4m long) along z every 95m for highway; scale... 1 InstancedMesh, 1 draw call ✓. Same for X-side road (70 dashes). Do that: InstancedMesh box (0.4, 0.06, 4.0) for highway (along z); for X road: rotation y=90°, instance matrix with rotation.

OK let me also double check MeshStandardMaterial with canvas texture requires texture.needsUpdate = true (set automatically for CanvasTexture ✓).

Rocket texture ring: fine.

Write the final file. Also include `/* eslint-disable */`? no.

One more: overlay must include the mission data every frame — update only changed textContent.

Pause button: label '❚❚ Pause' / '▶ Resume'.

Keyboard listeners on window. Note keys: Digit1 → '1'. Also allow 'p' for pause.

Now compose the smoke/plume/contrail visuals with altitude-dependent plume:
 thin = clamp(alt/25000, 0, 1). At alt 100km nothing spawns (after burn).

For the plume cone mesh, scale.x/z: W = 1.55 * (1 + 1.6*thin); length L = 9.5 * (1 + 3.4*thin). At 20km: L=9.5*(1+2.72)=36m, W=1.55*(1+1.6*0.8)=3.8. plausible ✓.

Alright — final code. Also `rocket.step` returns void. Loop tracks `advanced`.

Let me also handle "viewer chose a speed" active highlight and state().speed = chosen ?? default.

Physics exposure for overlay: state() returns t, alt, vel (vertical), acc, pitch, speed.

Now writing! (Being careful with TS types.)

Extra care: THREE.Points geometry attributes update — set usage DynamicDrawUsage for perf.

Let me make sure the smoke trench exits: pad half size 22 → trench slot z spans ±22, exits at z=±22. Smoke spawns at (0, 1.7, ±21) velocity along ±Z.

Pad size 44x44; tower at x=-9: base plate 7x7 concrete? add small concrete footing box under tower leg group at (−9,0.3,±?) — skip, tower embedded in pad.

Lightning masts: 4 masts (±62, ±46), height 110, thin. Rocket top at 70 on 1.5m pad — masts taller ✓.

Tower 78m at x=-9: clearance from rocket edge (r 1.85): tower legs at z=±2.2, x from -11.2 to -6.8 — rocket at x=0 r=1.85 → no overlap ✓. Umbilical arm extends from x=-8.5 to x=-2.2 at y=44: gap to rocket (~1m from surface? rocket at x=0 radius 1.85 → arm end x=-2.2 vs rocket surface -1.85 → 0.35m gap ✓.

Camera at (−34, 6, 44) — doesn't see behind pad? fine.

Now: start T+=0 powered? No — rocket on pad, t=0, thrust 0 at t=0? Spec: burn 200s; thrust during burn; does t=0 have thrust? "Liftoff" occurs ~t=0 once thrust overcomes weight — thrust = 1.3*m0*g0 at t=0 → net positive → lifts from t=0. Good — t<10 speed 1 describes "liftoff" period. ✓ Liftoff typically occurs at t=0 in this simple model. Mention nothing.

Also maybe delay ignition slightly for drama? Spec says burn from t=0. Keep.

Time formatting: mm:ss: `${Math.floor(t/60)}:${...}` with padStart. e.g., 03:12.4.

Write the code.

Also: sky sun disc: pow(s, 900)*3 — tight disc ✓.

Overlay also showing "Paused" indicator when paused.

Camera far plane 120000; near 0.5.

Camera near plane with huge distances fine.

Antialiasing: renderer antialias: true + bloom pass; fine.

Composer setSize on resize ✓ and setPixelRatio? composer.setPixelRatio exists ✓.

Write final code now. Also `(window as any).__scene` etc.

Careful: `Rocket.step` pushes trail — but during reset, we don't reset trailMeta for contrail... In reset, contrail system cleared + trail.length=0. In loop, we spawn contrail particle on each step() call (advanced > 0) — not per substep ✓.

Edge: 'Reset' also stops smoke from old flight — clear all systems (smoke, plume, contrail) but keep rocks... Fine.

Also speedometer "speed" in state: current multiplier.

Order in file:
1. imports
2. constants & canvas texture helpers
3. renderer, scene, camera, composer, lights, environment
4. sky, stars, sun
5. ground (far, near, roads, buildings), ocean
6. pad, tower, masts
7. rocket + plume + light
8. particles (Smoke, Plume, Contrail)
9. physics object + UI + events
10. camera controller
11. loop & resize
12. expose

Care with TS strict null checks (canvas getContext('2d')!).

Let me write it.

Also far ground color slightly different from near (fog also) — make far plane MeshStandardMaterial color #5b7440, and near plane MeshStandardMaterial map nearTex with roughness 0.95.

Ocean: position x center = (3000 + 80000)/2 ≈ 41500, width 77000, z 160000, y=-1.2.

Ground far: PlaneGeometry(80000, 160000) at center (-37000, 0, 0) — covers x from -77000..3000 + z — hmm width = x span 77000? x from -77000 to 3000 → width 80000, center x = -37000. z span 160000 center 0. rotation -π/2. y=-0.05.

Near plane: PlaneGeometry(9600, 12000) center (-1800, 0.04, 0) → x -6600..3000 ✓.

Ocean visible from x=3000 east ✓.

Buildings: place x in [-6000, 2700], z in [-5500, 5500], exclude: |x|<300 && |z|<300 (pad), road distances: highway x=-2500: |x+2500|<70 exclude; side road z=1500 ±70; pad road z=0 ±60 (from x<100? pad road full length: |z|<60 exclude for x<200)... simpler: exclude |z|<40 and x<150, or |x+2500|<60, or |z-1500|<60, or within pad 260m. Also building heights 4..14.

Also a highway safety belt? no.

Now write. Also don't forget rocket rocket model castShadow per mesh; pad receiveShadow/cast; tower cast; masts cast.

For the physics "vel" maybe should be vertical — label in overlay: "Velocity" using speed (total) km/s. Also small "alt". Fine.

Also expose `window.__rocket = api`.

Finally the HTML: no other HTML; we append canvas to body; overlay div appended to body.

Body margin: style via JS: body.style.margin='0'; overflow hidden.

Font-family system-ui.

Alright, write it. Also I must not use tailwind etc. Pure inline styles.

Now potential TS pitfalls:
- `new THREE.WebGLRenderer({ antialias: true })` ok.
- `rock.map` etc.
- `instancedMesh.setColorAt(i, color)` color as THREE.Color — instanceColor.needsUpdate = true.
- RoomEnvironment: `const env = new RoomEnvironment();` — some versions: `new RoomEnvironment(renderer)`? In r158+, RoomEnvironment() takes no args (it used to take renderer). Passing nothing is safe for both (extra param ignored).
- `new THREE.PMREMGenerator(renderer)`, pmrem.fromScene(env, 0.04).texture ✓; then `scene.environment = tex`.

Let me write the plume PointSprites? I decided Points. OK.

One more check — spec: "trail: array of {x, y, z} world points of the rocket, one per step() call" — push at END of step(): trail.push({x: posX, y: PAD_TOP + y, z: 0}). With cap: if (trail.length >= 900) trail.shift(); trail.push(...).

Camera: A_POS look smooth init: camPos = new THREE.Vector3(-34, 6, 44). camLook init (0, 30, 0).

The sun disc drawn over by smoke? Stars transparent drawn after sky but before smoke? Transparent sorting by distance... fine.

Frame budget: particles updates each frame with simDt possibly 0 (paused) — skip updates when advanced===0.

Now, write!

Actually a detail: `step(dt)` — "advances the simulated time by dt seconds (any dt)". Also state().speed — time scale. ✓.

And render loop: step(min(delta, 1/30) * speed). With speed 10 and delta clamp 1/30 → step dt = 1/3 s; substeps 0.02 → 17 substeps ✓ cheap.

But wait: at speed 1 with delta 1/60 → step dt = 1/60 → substeps: min(0.02, 1/60) → 0.0167 ✓.

Good. Also during first second, camera low — during t<10 liftoff speed 1 → liftoff feels real-time (10s) — okay.

Trail pushed once/frame — at speed 1 (60fps) 60 pts/s; 60s? fine.

Now finalize the vertical position of the rocket group: `rocketGroup.position.set(posX, PAD_TOP + alt, 0)`. PAD_TOP = 1.5.

Rocket shadows: set castShadow on meshes.

Rocket group scale? no.

Right — plume cone shader: model in local rocket group; when thrusting frame update uniforms & scale.

Smoke spawn position uses rocket position? trench at pad — fixed at (±0.5, 1.9, ±21.5). ✓

Extra ground effect: light under plume bright.

Now — code. Length is substantial; let's do it.

Water uniforms uFogColor/uFogDensity updated per frame; include uTime for waves.

Ground near texture: draw also faint road? no roads separate geometry.

I'll write all of this now carefully.

After writing, double check uniform names and TS types. Let me produce final answer.

One more consideration on bloom threshold: 0.85 with engine white cores (additive many >1) definitely blooms; sun disc ~3 blooms ✓; ground lit ~0.5 no bloom ✓.

Exposure: renderer.toneMappingExposure = 0.72.

UI text monospace.

Edge: `st.speed` for buttons highlight by comparing with current speed (1/10/30) — but default speed (t<10) is 1 → highlight x1; at t>=10 default 10 → highlight x10; if viewer chose 30 → x30. ✓

Also handle window blur? skip.

Also add subtle "T+" & mission data throttling: update overlay every frame is ok.

Let me also ensure physics doesn't explode with dt like 300s (step(300))? Player could; substeps 15000 → fine for a moment; acceptable.

Also reset clears contrail + smoke + plume visuals.

Write now.

After physics step: `acc` = thrust contribution - g (vertical). ✓ report.

Check: at t slightly > 0: acc ≈ 1.3*7.03e6/550k? no: T/m = 7.03e6/550k = 12.78 m/s²; acc_v = 12.78 - 9.81 = 2.97 ✓ liftoff accel small — realistic.

At t=150s: m = 220k+ (end ~220k) → T/m = 6.5e6/220k = 29.5; acc = 29.5*cos(0.5) - g(h) ≈ 29.5*0.878 - ~8 ≈ 18.9 ✓.

OK code time.

Small flourish: after burn, small far-away "stages"? skip — "Falcon-9-like" single stage, no staging requested.

Also add faint horizon "city" lights at night? Daytime — skip.

Camera roll? no.

Now produce the answer. Make sure NO external assets. Include single code block only.

While writing particles update — efficient loop with swap-removal:

update(dt, windX, windY, windZ):
 iterate i from end; p.age += dt; if p.age >= p.life → swap-pop (data[i] = data[last]; length--); else: integrate.

Buffers: iterate i 0..count; write position, aSize (s0 + (s1-s0)*(1-(1-k)*(1-k))... ), aAlpha, aColor. Set drawRange. needsUpdate.

Cone UV: CylinderGeometry openEnded top/bottom radius small → shader vYin based on local y ✓ (position local) — but it rotates with group ✓ fine.

Water: geometry PlaneGeometry(77000, 160000); rotation.x = -π/2; position (41500, -1.2, 0).

Ocean shader vertex: vWorldPos — modelMatrix — plane rotated: wp correct ✓.

Stars: single Points geometry, positions random unit sphere * 39500; material opacity uniform? PointsMaterial.opacity set in JS each frame ✓ (transparent true).

Sky: SphereGeometry(39000, 32, 16) BackSide.

Everything set. Writing now.

For roads receiving shadow — roads thin planes at y=0.04/0.09 over ground plane y=0.04 — z-fighting? ground at y=0.04; roads at y=0.09 & 0.10 — offset 0.05, camera distances up to 30km → depth precision 24-bit fine at 0.05 offset at 30km? Depth buffer at distance 30000 with near 0.5: precision ~ 30000²/ (near * 2^24)?? Non-linear: at 30km, precision degrades badly — z-fighting likely with near=0.5. Fix: near plane 1.0? At 30km distance, depth precision with near=1.0, far=120000: delta_z ≈ z²/(2^24 * near) = 9e8/(1.6e7) = 55m — BAD. Use near = 5? At 30km: 9e8/(1.6e7*5)=11m — still bad. Far plane reduce? Sky at 39000 needs far ≥ 40000 → far=60000; near=10 → delta = 9e8/(1.6e7*10) = 5.6m at 30km — still meh for roads 0.05 above.

Alternative: avoid z-fighting by drawing roads with polygonOffset: material.polygonOffset = true, polygonOffsetFactor = -2, units -2. That fixes regardless of depth precision ✓. Use depthTest true, offset -2. Same for near ground plane vs far plane (far at 0, near 0.04 → overlapping area; place near plane y=0.05 + polygonOffset too? Overlapping planes at same height → z-fight where near plane sits on far plane. Use polygonOffset on far plane? Give near plane polygonOffsetFactor... polygonOffset moves depth toward camera. Near plane (above) shouldn't need offset; it's 5cm above — at far distances that's within 5.6m precision → z-fight with far plane. Solution: don't overlap! Far plane covers full area INCLUDING near region (roads/buildings sit above). Near plane (detailed texture) overlaps far plane → instead make far plane have a hole? Simpler: near plane sits at y=+0.10 vs far y=0.0 — with polygonOffset on far plane (move it back slightly), and near plane draws on top: polygonOffsetFactor: 2, units: 2 for far plane → far pushed away → near (5cm above) wins ✓. Roads: polygonOffset -4 units (pull toward camera) at y 0.12 above near plane ✓.

Actually even simpler robust: make far plane the one that is just land-colored at y=-1 (below near plane, below ocean y set to -2). Near plane 0.04, roads 0.12 with polygonOffset -4. Ocean -2? Ocean from x=3000 east: near plane spans x to 3000 → no overlap ✓. Far plane (land, y=-1): full area x -77000..3000, z ±80000, except near region overlaps (near plane at 0.04 above far plane) — overlap → z-fight at far distance where precision is coarse. Give near-plane polygonOffsetFactor -2 & far 0: near pulled forward ✓ separates across precision. Good. Roads polygonOffset -4. Buildings sit y base 0.

Buildings on near plane area? buildings x in [-6000, 2700]: near plane covers x -6600..3000 ✓ buildings on near plane (y=0).

Water: y=-2.0 vs near plane y=0.05 — no overlap (different x range) ✓.

polygonOffset units for large planes & big distances: -2 pulls depth toward camera by units*slope — standard trick works.

Near plane texture: no offset needed (it's the base; far behind it gets offset +2).

Roads y=0.14, offset -4 ✓. Instanced dashes y=0.18 offset -6.

Concrete pad box base y=1.5-ish: pad box height 1.5 centered y=0.75 → top 1.5 ✓, sits on near plane y=0.05 ✓.

Tower base y=1.5? tower legs start at pad top? Tower stands on pad: leg center y = 1.5 + 39 = 40.5, height 78 → top 79.5. Rocket top 70+1.5 = 71.5 — tower taller ✓.

Masts: base at y=0? Put masts on pad? "around the pad" — on ground outside pad: base y=0, height 110, positions radius ~80. Legs start at y=0.

Rocket at pad top y=1.5 + alt.

Camera at alt=0, y=6 — near ground, low ✓.

Now — write the final file. I'll be meticulous. Let's go.

Also do a final review pass of the spec:

- Constants ✓ (g0, R, m0, dry)
- Thrust ✓ (1.3*m0*g0, limit 3*m*g0, zero after burn)
- Burn 200s, mass linear ✓
- g(h) ✓
- Pitch rules ✓
- EOM vertical & horizontal, substep ≤ 0.02 ✓, no below-pad ✓
- window.__rocket { reset, step, state, trail, paused } ✓
- Playback speed 1 for t<10, else 10, else viewer choice x1/x10/x30 via keys 1/2/3 + 3 buttons; state().speed ✓; reset clears viewer choice ✓
- Overlay speed + T+ time, alt km, velocity ✓
- Render loop calls step(min(delta,1/30)*speed) when not paused ✓
- Florida coast setting ✓ (flat land, green scrub, ocean behind pad — hmm "ocean on the horizon behind the pad": my ocean is in FRONT (east, flight direction +X). Camera at +Z looking at rocket & +X... camera at (−34,6,44) looking at (0, 30, 0) — view direction ≈ (34? no: look - pos = (34, +24, -44) → looking toward +X-ish/-Z — ocean at +X, z? View mostly toward (+X, -Z); ocean in +X direction ahead-left — partially behind camera? camera z=44 looking toward z decreasing... the ocean (z any, x>3000) — in view toward +X ✓ visible on horizon to the... hmm view azimuth: looking toward (0.55, -0.7?,...) Let me recompute: look - pos = (0-(-34), 30-6, 0-44) = (34, 24, -44): normalize ≈ (0.55, 0.39, -0.71). Camera looks toward +X and -Z — ocean at +X shows on horizon to the RIGHT side of view (forward-right) ✓. Buildings visible left side ✓. Good composition. Alternative: put camera on -X side looking at +X... at (−34) camera sees pad front with ocean behind pad — exactly "ocean on the horizon behind the pad"?? Camera at (−34, 6, 44) — pad at origin between camera and ocean ✓ ocean beyond pad ✓ behind the pad ✓✓. 

- Pad concrete + flame trench ✓ tower ✓ lightning masts ✓
- Rocket: white, interstage, dark band ✓ nozzles ✓ nose ✓ markings canvas flag+lettering ✓ PBR ✓
- Rendering: ACES ✓ shadows ✓ bloom ✓ textures procedural ✓
- Liftoff: white-yellow core → orange ✓, Mach diamonds via shader ✓, flickering light ✓, billowing steam/smoke ✓ soft particles ✓
- Ascent: plume grows ✓, contrail stays ✓ drifts slowly ✓
- Camera: low at liftoff, chase ≤100m after clearing tower ✓ smooth ✓
- Sky: blue→black at 100km ✓ stars >70km ✓ driven by altitude ✓
- Trail visible white contrail ✓
- No external assets ✓

Good. Now write.

Also let me double-check UnrealBloomPass import path string: 'three/addons/postprocessing/UnrealBloomPass.js' ✓.

RoomEnvironment: 'three/addons/environments/RoomEnvironment.js' ✓.

Let me write the actual full code now.

Also note: renderer.toneMapping = THREE.ACESFilmicToneMapping — OutputPass uses it. ✓ (With composer, RenderPass renders linear HDR to buffer; OutputPass does tonemapping + srgb.)

One catch: when using EffectComposer, renderer.outputColorSpace should remain default (sRGB); OutputPass handles final encoding. ✓

Now the code:

I also want a slight camera FOV change? skip.

Initial camera aspect etc ✓.

Write UI builder:

const overlay = document.createElement('div'); overlay.style.cssText = 'position:fixed; top:14px; left:14px; z-index:10; font-family:ui-monospace,Menlo,Consolas,monospace; color:#fff; background:rgba(8,14,24,0.55); border:1px solid rgba(255,255,255,0.14); border-radius:10px; padding:10px 12px; backdrop-filter:blur(8px); min-width:230px; pointer-events:auto;';

header: font-size 11px letter-spacing 2px color #9fc1e8 → 'FALCON-9 LIFTOFF'? Use 'CAPE CANAVERAL · LIFTOFF'.

Mission rows: key/value via divs.

Buttons row: flex gap 6px.

Set pointer-events none? Buttons need pointer events → keep container pointer-events:none, buttons pointer-events:auto. Overlay should still be readable... set whole overlay pointer-events:auto? It'd block canvas dragging — no canvas interaction needed (no drag) — fine, pointer-events auto.

Button click handlers.

fmtT(t): m = floor(t/60), s = t - m*60; sStr = s.toFixed(1).padStart(4,'0') — 1 decimal, e.g., '07.3'? s.toFixed(1) gives '7.3' (4 chars incl dot: '7.3') padStart(4,'0') → '07.3' ✓. `${String(m).padStart(2,'0')}:${sStr}`.

Mission rows:
 T+ : big value 22px
 Altitude: (alt/1000).toFixed(1) km
 Velocity: (speed/1000).toFixed(2) km/s
 Pitch: deg? show rad? show `${(pitch*180/Math.PI).toFixed(1)}°`? Nice extra.
 Speed: x N
 State: PAUSED indicator.

Now, write the code fully. Also handle `updatePlaque` text.

Fine—go.

Some numeric checks for UI: speed state default.

Throttle overlay update by comparing cached strings to reduce DOM churn — simple cache object.

Now write the final file.

const PAD_TOP = 1.5;

Physics closure vars: simT, posX, y, vx, vy. thrust():
 m(t) etc.

state(): { t: simT, alt: y, vel: vy, acc: lastAcc, pitch: pitchFn(simT), speed: Math.hypot(vx, vy) }.

currentSpeed(): viewerChoice ?? (simT < 10 ? 1 : 10).

Loop:
 const delta = Math.min(clock.getDelta(), 0.05);
 const st = rocket.state(); // after step? careful ordering: steps first then state.
 if (!rocket.paused) { const sp = currentSpeed(); const dt = Math.min(delta, 1/30) * sp; rocket.step(dt); advanced = dt } else advanced = 0.
 state after step: build st.
 ... update sims & camera ...
 composer.render();
 if(!readyFired){ readyFired = true; (window as any).__ready = true; }

Camera & sky use st & advanced. ✓

Also spawn contrail particle per step call: advanced>0 && rocket thrusting? Contrail form only while burning? Contrail forms from engine exhaust ∝ thrust — only while burning (t<200). Spec: "The contrail stays in the sky and drifts slowly" — contrail emitted while burning; after burnout trail persists. ✓ spawn contrail if burning. Also rocket could have residual contrail even at low thrust... keep burning-only.

Per-frame, after step: if (advanced > 0 && burning) contrail.spawn(...) — one per step call ✓ (one step call per frame).

Sim actually: step() called ONCE per frame → trail gets one point per frame ✓ matches spec.

Also plume particles spawn: if burning: rate 230 * advanced sim seconds → spawn count = rate*advanced; spawn fractional accumulation: keep plumeAccum += rate*advanced; while (plumeAccum >= 1) { spawn; plumeAccum -= 1 }. Same smoke.

Now, code writing for real. I'll write the answer now, keeping the code organized. Also apply `renderer.setAnimationLoop(loop)`.

Trackframe: smoke/plume/contrail spawn only when advanced>0.

Smoke spawn rate scaled by altitude: rate = 150 * max(0.12, 1 - alt/380).

Contrail drift wind: (2.4, 0.35, 1.0).

Also smoke color should darken slightly near base (soot)? keep white-gray.

Let me write.

One risk in Points shader: gl_PointSize max 512 cap; at 100m distance with size 30: 340*30/100 = 102 ✓. Near camera size 8 at 8m: 340*8/8 = 340px ok ✓.

Smoke particle size at spawn 7→38 — at 6m dist → 340*38/6 = 2.1kpx → min(512). Overdraw! At iOS/mobile big point = perf hit; cap at 512 fine.

Time to write. Also add `(window as any).__rocket` etc. And remove? no.

Also remember: don't render smoke behind camera each frame — fine.

Final check: plume Group with shader — when invisible, shader uniforms irrelevant.

Also the plume cone rotation: CylinderGeometry(topR=0.55, bottomR=1.45): top = +Y radius top... ✓ at y+0.5 top. We want narrow at nozzle (top) ✓.

Let me write everything out now in the answer. Roughly 1000 lines; fine.

Also — slight note: `contrail` capacity 860 — trail shift at 900 → contrail matches last 860 of same count ✓ fine.

In reset(): also clear particles systems (smoke.clear() etc.) and contrail.

Code:

```
function clearParticles(sys){ sys.data.length = 0; sys.write(); }
```

Write Points write(): sets drawRange and needsUpdate.

Let me also double-check Sprite approach NOT used anywhere (points only) ✓.

Writing the final answer now.