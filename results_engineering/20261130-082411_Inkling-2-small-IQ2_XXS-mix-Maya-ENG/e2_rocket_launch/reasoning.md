Let me design this carefully. I need to write a single TypeScript file with Three.js that builds a Falcon-9-like rocket launch scene with physics simulation.

Key requirements:
1. Physics model in `window.__rocket`:
   - g0 = 9.81, R = 6,371,000 m, m0 = 550,000 kg, dry = 220,000 kg
   - T = 1.3 * m0 * g0, limited to 3*m*g0
   - Burn 200s, linear mass decrease
   - g(h) = g0 * (R/(R+h))^2
   - Pitch: 0 at liftoff, starts growing after 10s, reaching ~0.5 rad at 150s, never decreases
   - Vertical and horizontal acceleration; substeps ≤ 0.02s; rocket can't go below pad
   - reset(), step(dt), state(), trail (keep same array object), paused
   - Speed: 1 for t<10s then 10, keys 1/2/3 set speed; state().speed; reset clears choice
   - Render loop calls step(min(delta, 1/30) * speed)

2. Scene:
   - Florida coast, flat land, green scrub, Atlantic Ocean horizon, roads, buildings, hazy sky, fog
   - Concrete pad with flame trench, lattice tower, lightning masts
   - Rocket: white body, interstage, dark band, engine section, nozzles, fairing, canvas texture with flag/lettering, PBR materials
   - ACES tone mapping, shadows, Sky addon or own shader, bloom (UnrealBloomPass), procedural textures
   - Liftoff: flame core, flickering light, steam/smoke particles rolling out along ground
   - Ascent: plume grows, contrail stays
   - Camera: low near pad looking up; chase camera once rocket clears tower
   - Sky transitions blue to black at 100km, stars above 70km, visible above 100km
   - Trail: white contrail from trail points

Let me plan the code structure:

- Imports: THREE, Sky from 'three/addons/objects/Sky.js', EffectComposer, RenderPass, UnrealBloomPass, OutputPass from addons.

- Renderer: WebGLRenderer antialias, shadows, ACESFilmicToneMapping, exposure ~0.5-0.7.

- Scene with fog: THREE.Fog or FogExp2. But sky is a big sphere shader... For aerial perspective, use scene.fog = new THREE.Fog(hazeColor, near, far). The Sky addon is a big box; fog doesn't affect it if material.fog false (Sky material doesn't have fog). Fine.

- Sun: DirectionalLight with shadow camera covering pad area (shadow map 2048). Position sun low-ish.

- Sky: use Sky addon with sun position, turbidity, rayleigh. Then adjust sky as altitude increases? The requirement: "Sky: from blue at the ground to black at 100 km (the Karman line). Stars must appear above about 70 km". Approach: blend — keep Sky for ground view, and add a custom approach: I can drive Sky uniforms (rayleigh) or fade in a black sky via a large sphere with shader. Simpler robust approach: use Sky addon, and as altitude rises, lerp a "space" overlay. Alternative: write own sky shader sphere with gradient from horizon haze at altitude 0 to black. But requirement says "atmospheric scattering in the sky (e.g. the Sky addon or your own shader)".

Let me do a hybrid: Sky addon for ground level; add a black "spaceDome" sphere whose opacity increases with altitude, plus Stars (Points) whose opacity increases. Also darken the sky by adjusting Sky's material uniforms? Sky shader's atmosphere scattering makes it dark when viewed from above. Simpler: custom shader dome that computes color based on altitude uniform: mix(horizonColor, zenithColor, ...) with altitude-blend to black. But requirement mentions Sky addon as an example; own shader allowed. I'll use the Sky addon and additionally a space dome? That could double-render.

Cleaner: custom sky shader dome with:
- uniform float uAltitude (meters)
- uniform vec3 sunDir
- gradient: day zenith #2a5f9e-ish, horizon pale haze (#cfd8dd). At altitude, fade to black: mix factor k = smoothstep(0, 120000, alt). Also sun glow disk.
- Stars: Points with random positions on sphere, material opacity = smoothstep(60000, 110000, alt) roughly — visible above ~70km.

Actually using the Sky addon gives nicer scattering on the ground. Let me use Sky addon:
- sky = new Sky(); sky.scale.setScalar(45000); scene.add(sky);
- sun position set via vector; uniforms turbidity 6, rayleigh 1.8, mieCoefficient 0.005, mieDirectionalG 0.8.
- To fade to black with altitude: the Sky shader doesn't account for altitude. Option: place a second sphere (space dome) with black material and opacity uniform increasing with altitude, slightly smaller than sky scale, with depthWrite false. And stars points opacity similarly. That works well visually.

Fog: scene.fog = new THREE.Fog(0xc8d4d8, 800, 30000) — distant ocean/horizon paler. But when in space at altitude, fog would wash out the ground... Actually at chase altitudes, fog effects near ground... Fog is distance-based so camera high up would fog the ground heavily. That's actually not terrible (looks like atmospheric haze) but might be too much. I can reduce fog density with altitude: fog near/far adjusted per-frame based on camera altitude. Good: at altitude > 60km, effectively no fog. I'll lerp fog values.

Ground: big circle/plane with procedural canvas texture — green scrub (noise patches). Ocean: plane with blue material to horizon behind pad (place pad near coast). Let me set coordinates: pad at origin. Coast along x axis? Put ocean at z < -2000 (toward -z), ground extends +z. Or make ground a large plane with a canvas texture that includes sand beach and water transition? Easier: ground plane (green) 60km x 30km, ocean plane beyond at z from -2500 extending to horizon, y slightly below ground (0 vs ground 0.1). Ocean material: MeshPhongMaterial/MeshStandardMaterial color #1a4a5e with some roughness; plus specular sun glint would be nice — MeshStandardMaterial metalness 0.6 roughness 0.35 gives sun glint with directional light.

Roads: dark grey strips (thin boxes or plane strips) around pad. Low buildings: a few white/grey boxes with roofs. Maybe a few spheres as bushes/trees (cones?) — low scrub: many small dark-green blobs (icosahedron scaled) scattered — could be expensive; use instanced mesh for scrub. Keep ~300 instances.

Pad: concrete pad: box 40x2x40 grey with canvas concrete texture. Flame trench: a recessed channel under rocket — model as a dark box opening; a trench across, with two deflector wedges. Simplify: pad platform raised, trench gap through it, dark interior, smoke emerges from both ends.

Launch tower: lattice structure next to rocket at x = +4.5 m. Build from thin boxes/cylinders: 4 corner columns, horizontal cross braces, angled braces — procedural lattice. Height ~ 55 m (Falcon 9 ~ 70 m; tower slightly shorter). Red/white? Kennedy towers are usually grey/red-white. I'll do grey with some red-white paint. Also a crane/arm near top. Umbilical arm connecting to rocket.

Lightning masts: 4 tall masts (like 4 slender towers with a top) around pad, ~ 60m tall. Simple lattice cylinders grey.

Rocket build (in a group `rocketGroup`, origin at pad surface; physics y = altitude of... let's define rocket position = base? Use state alt = altitude of rocket base above pad? For rendering, rocket group position.y = padTopY + alt. Actually let alt be altitude of rocket (its base) above ground 0. The pad top ~2m; set pad top as ground level 0 for simplicity — place rocket base at y=0 on pad surface, pad platform below. Let me keep ground at y=0, pad box top at y=2.2? Then rocket sits on mount at y≈2.2? Simpler: ground y=0, pad concrete top at y=1.5 (a raised platform), rocket base at y=1.5. Physics alt measured above pad: alt = y - 1.5 or just alt from physics and rocket y = alt + 1.5? For state().alt should represent altitude; above ~100km the 1.5m offset is irrelevant. I'll define physics h starting at 0 (pad), rocket render y = h + padTop (1.6). Fine.

Rocket dimensions: total 70 m. Falcon 9 proportions:
- First stage: ~ 42 m tall? F9: stage1 ~ 42.6m, interstage 3.5m? Actually let me just compose: 
  - Engine section: 2.5 m
  - First stage body: 38 m (white with markings)
  - Interstage/band: 2.5 m (dark)
  - Second stage body: 8 m
  - Fairing: 14 m (cone rounded)
  Total ≈ 65 + engine... let me just make 70 m: engine 3, stage1 40, interstage 2, stage2 9, fairing 16 → 70. Diameter 3.7 m → radius 1.85.

Body: CylinderGeometry(1.85, 1.85, ..., 32). White MeshStandardMaterial roughness 0.35 metalness 0.05, map = canvas texture with "FALCON 9" lettering, flag (US flag drawn procedurally), "SPACE" text? Avoid trademark? Falcon 9-like is requested; lettering "FALCON 9" is fine. Draw canvas texture: white bg, vertical black text, US flag (stars+stripes simplified), thin black band near interstage.

Fairing: use LatheGeometry for nose: from radius 1.85 tapering to tip ~ 13-16m. LatheGeometry with points.

Interstage: dark grey/black cylinder ring. Darker band: thin black ring above stage1 (the "band").

Engine nozzles: group of 9 nozzle cones at bottom (radius arrangement), dark metal. Center nozzle slightly bigger. Vacuum single? F9 has 9 Merlins + center. Draw 9 cones: ConeGeometry or cylinder(rTop small, rBottom big) open.

Flame/plume: group at bottom:
- core: additive cone/cylinder mesh with shader or MeshBasicMaterial additive, white-yellow core fading to orange — use a custom ShaderMaterial on a cone with vertical gradient and fresnel-ish alpha, animated flicker. Simpler: several nested cones with additive basic materials (white core, yellow, orange outer), scale animated per-frame with noise; Mach diamonds: small bright disks inside plume at intervals (additive sprites) for liftoff.
- Point light at nozzles, intensity flickering, color warm (0xffd9a0), lights pad/rocket.
- Plume grows with altitude: scale length/width based on ambient pressure ratio: as air thins, plume expands. Compute nozzlePlumeScale = 1 + h/8000 capped ~ 3x width, length 1 + h/6000.

Exhaust particles (smoke/steam) at liftoff: spawn from trench sides, billow outward along ground, rise slowly, fade. Use Points or Sprites with canvas radial gradient texture (soft white). Many particles (600-900). Each particle: position, velocity, size, life, opacity. Update in loop. When alt < some threshold and thrust on, keep emitting. Smoke only prominent during first ~ 20-30 s of flight. Also big smoke clouds drift sideways.

Contrail: persistent trail from trail points — Line? Use TubeGeometry rebuilt or a ribbon. Simplest: THREE.Points or a Line with LineBasicMaterial (linewidth unsupported). Better: create a mesh ribbon from trail points: rebuild a BufferGeometry strip facing... simplest good-looking: use additive-ish white translucent Points with small size? Contrail should be a continuous line. Alternative: use `THREE.Line` with transparent white — thin but works. Or draw tube: every frame, update a TubeGeometry from a CatmullRomCurve3 of trail points — expensive but trail points grow (one per step call; with speed 30 and step... each frame maybe 1 point). Over 5 minutes flight at 60fps = many points... Too many vertices. Better: keep a separate contrail array, downsample.

Simpler robust: Contrail as series of sprite puffs (like smoke but high altitude, small, fading slowly, drifting). That looks like a real launch contrail (made of puffs) and cheap. I'll spawn trail puff particles every step when alt > 8000 m (condensation) or always. Plus a fine Line for continuity. Hmm.

Requirement: "Trail: a visible white contrail behind the rocket, drawn from the trail points." So they want it built from window.__rocket.trail. I'll create a ribbon geometry from trail points: take trail array, build a quad strip facing camera? A camera-facing ribbon: compute side vector = cross(direction, viewDir) — need update per frame. Doable: maintain BufferGeometry with positions updated each frame from trail. With up to e.g. 2000 points, fine (simple). Downsample: sample every Nth point to keep ≤ 400 segments.

Let me implement contrail as a custom ribbon:
- positions Float32Array(maxPoints * 2 * 3)
- each frame (or each step), rebuild: points = trail (resampled to ≤ 300), for each point compute side = normalize(cross(dir, camToPoint)) * width; width grows with age? Keep constant 2.5 m, maybe grows. Indices precomputed for strip. Set drawRange. Material: MeshBasicMaterial white, transparent, opacity 0.85, depthWrite false, side DoubleSide, fog: false? Fog at high altitude would make it... fog only matters < 30 km. Keep fog true.

Opacity fade with altitude? Contrails form at high altitude; below ~ 2 km it'd be smoke-ish — keep white anyway, fine (it is an exhaust trail).

Camera: 
- Phase 1 (t < ~12s or rocket below tower height ~ rocket clears tower): low position near pad, e.g. (r= 60m, height 6m), lookAt rocket position slightly upward. Slight tracking.
- Phase 2: chase: position = rocketPos + offset (e.g. behind and above the rocket relative to velocity direction? "close to the rocket (within about 100 m)"). Simplest: offset = perpendicular-ish: behind the rocket opposite horizontal motion, slightly below/above. As rocket pitches over, offset direction rotates. Use offset in rocket's local frame: e.g. (dist 26 m to side+behind). Let's do: chase offset = rotate a base offset by pitch around horizontal axis: rocket moves up and toward +x? Physics: horizontal accel direction — choose launch direction along -z? Let me choose: rocket launches and pitches toward +x (east over ocean? ocean is -z... pitch toward ocean is typical). Let me set ocean toward +x as well: pad near coast, ocean on +x side? Let me define: ocean in +X direction (east). Ground extends -x; coastline along z at x = 1200 m. Rocket pitches toward +x (toward ocean). Chase offset: behind rocket (-x local) and slightly below+side. Build offset = applyAxisAngle(horizontal axis (z), pitch) to vector (-25, -6, 12)? Hmm angles: pitch from vertical. Local up = (sin(pitch)*? ). Let's define horizontal acceleration along +x. Velocity direction = (vx, vy, 0). up vector u = normalize(vel) roughly; but physics tracks vx, vy separately, alt etc. Direction for rocket orientation: rocket's vertical axis = direction of thrust = (sin(pitch), cos(pitch), 0)? Actually thrust along rocket axis; pitch = angle from vertical; rocket tilts toward +x, so rocket axis direction = (sin(pitch), cos(pitch), 0). Set rocketGroup.quaternion = rotation about z axis by -pitch (since tilting toward +x from +y means rotating around z by negative angle). rotZ = -pitch. Yes: rotating +y axis by -pitch around z gives (sin(pitch), cos(pitch), 0). Correct.

Chase camera: offset in rocket frame: local offset (−?) We want to see the rocket and the ocean and horizon. Put camera slightly behind and to the side: local offset = (along axis: +? behind = -axis direction). base = axis*(-30) + side*18 + up*6 where side = (0,0,1) cross? Use: offsetWorld = rocketPos + axis * -28 + new Vector3(0,0,1) * 22 + axisPerp? Let me just do: camOffset = axis.multiplyScalar(-30).add(new THREE.Vector3(0, 6, 26)) — a vector mostly +z side, slightly below? Hmm axis*-30 puts camera 30m below the rocket axis along -axis (behind/below). Plus z offset 24 → side view. Camera height above rocket gives good view of plume. But at rocket ascending 30m behind means camera also high; fine. Add smoothing: lerp camera position toward target each frame (damp factor with delta), and lookAt point = rocketPos + axis*10 (slightly ahead) — looking at rocket/plume. Smooth lookAt target too.

Transition: blend factor based on rocket altitude or t; just switch behavior with smooth lerp: chaseMode weight w = smoothstep over alt from tower clear (say h > 50) to h > 300. Camera target pos = mix(padCamPos, chaseTarget, w). Pad cam fixed but slight dolly/track: lookAt rocket always. For drama, pad camera slowly orbits? Keep slow: padCam at fixed position with lookAt tracking; maybe slight rise.

Camera within 100 m: ours ~38 m. Good.

Overlay HUD: div absolutely positioned top-left: mission time T+ mm:ss, alt km, vel m/s (or km/s), speed (x1/x10/x30), plus buttons x1 x10 x30 and pause button maybe. Requirement: three buttons set speed. Also keys 1,2,3. Show paused state maybe. Add button for pause too (space?) Not required; add Pause button nice. Buttons styling minimal.

window.__rocket API: implement object with reset, step, state, trail, paused.

Physics details:
```
const g0=9.81, R=6371000, M0=550000, DRY=220000, BURN=200;
let t, m, alt (h), vx (horizontal), vy (vertical? or track speed), trail positions
```
State: position: x (horizontal downrange), h (altitude above launch). Velocity: vx, vy. Acc computed.

step(dt): substeps of ≤0.02: n = ceil(dt/0.02); h = dt/n. For each substep:
- m = mass at time t: m(t) = t < BURN ? M0 - (M0-DRY)*(t/BURN) : DRY.
- g = g0 * (R/(R+h))^2
- thrust: T = 1.3*M0*g0 = const. throttle limit: maxT = 3*m*g; T = min(T, maxT); if t >= BURN: T = 0. Also T can't be negative.
- pitch: function of t: 0 for t<=10; grows after; reaches ~0.5 rad at 150 s. Model: pitch = 0 if t<=10 else min(0.5, 0.5 * (t-10)/140)^? Linear approach fine: pitch = clamp(0.5*(t-10)/140, 0, 0.5) for t>10. "reaching about 0.5 rad at 150 s" → at t=150: 0.5*(140)/140 = 0.5. Good. Never decreases — this is monotonic. Maybe smooth with smoothstep: pitch = 0.5 * smoothstep(10,150,t). That's also fine and monotonic. Use that.
- a_thrust = T/m
- ax = a_thrust * sin(pitch)
- ay = a_thrust * cos(pitch) - g
- vx += ax*h; vy += ay*h; x += vx*h; h += vy*h
- if h < 0: h = 0; vy = max(0, vy)? At liftoff thrust ensures ay ≥ 1.3*g0 - g0 = 0.3 g0 > 0. So it rises immediately. But clamp h≥0 anyway: if h<0 {h=0; vy=0; vx=0?}. During pad phase before liftoff... thrust is on from t=0 (it's a launch!). Fine.
- t += h
```
acc = net vertical acceleration = ay (thrust vertical - gravity). state().acc = that.
speed: state speed = current time scale. `speed` variable: viewerSpeed: null | number. If null: speed = t < 10 ? 1 : 10. If set: that value (1,10,30). state().speed returns it. reset() sets viewerSpeed = null. Keys set viewerSpeed. Buttons too.
trail: one entry per step() call (the whole dt, not substep): push {x, y, z} where x = world x, y = h + padTop? World points: rocket base world pos = (x, h + padTopY, 0)? Rocket world position: rocketGroup.position = (x, padTop + h? ...). Hmm — but camera chase should use this too. Let me define worldPos = new THREE.Vector3(x, h, 0) for physics, and rocket mesh positioned at y = h + groundOffset? If ground at y=0 and pad top at ~1.7, then h=0 should place rocket at 1.7. Just set rocket Y = h + 1.7. And trail points world = (x, h + 1.7 + some offset?) "world points of the rocket" — use rocket base? Use center maybe; any consistent point. Use (x, h + 1.7, 0) — matches rocket mesh position (mesh origin at base). Actually make rocket group origin at base (engine bottom). Good.

Trail length: over whole flight at speed 10-30, step called every frame → ~ maybe 3000 points. Contrail ribbon resampled to ≤ 256 — fine.

Smoke particles: manage arrays. Emit when: thrust on and h < 1500 or so; also liftoff big burst. Emission rate depends: at liftoff (t< 8) huge, then less. Particles: spawn at trench ends: positions (±6, 1.5, 0) random, velocity horizontal outward (|vx| 8-16 m/s random direction along x) plus small upward; drag; grow in size; opacity fade; white color slightly warm near fire. Use additive? Smoke should be normal blending, soft. Use Sprite? Sprites each = draw call; better single Points with custom shader or PointsMaterial with map (canvas radial gradient), size attenuation, transparent, depthWrite false. PointsMaterial size per-point not supported (single size). Need ShaderMaterial for per-point size & opacity, or use vertexColors with opacity... PointsMaterial supports map, transparent, opacity (global), size (global). To vary size/opacity per particle, use ShaderMaterial. I'll write a small shader:
```
attribute float aSize; attribute float aAlpha; varying float vAlpha; varying vec3 vColor? 
```
Or use vertex colors + alpha via attribute. Let me write custom shader for smoke points: attributes: position, size, alpha, color warm mix. gl_PointSize = size * (300 / -mvPosition.z); fragment: radial gradient soft circle (use distance from gl_PointCoord center), alpha * vAlpha. Good.

Particle update on CPU each frame: positions drift, size grows, alpha decays. Max 900 particles; kill when alpha <=0. Respawn logic in emit function called with dt real (render delta) not simulated — but pause should stop smoke emission? If paused, loop doesn't step; particles frozen is fine but render still runs; keep updating particles with real delta regardless (they'd move while paused — acceptable? Better: if paused, don't spawn new, still render). I'll tie particle update to real dt always (looks alive), emission only when thrust on and not paused.

Mach diamonds: 5 small additive planes/sprites inside plume visible at liftoff — do with Points? Use small PlaneGeometry meshes additive white-orange along plume axis, opacity flicker, visible when h < 200. Simple: create 4 small cones/disks? Use sprites with additive blending. Keep simple: a few additive circle sprites parented to plume group, toggled visible at low altitude, opacity flickers.

Fire light: PointLight(0xffc070, intensity, distance 60, decay 2) positioned at nozzles; per-frame intensity = base * flicker (random) when thrust on; also when alt high, reduce? At high altitude plume is big; keep light but its effect on pad gone (distance). Fine.

Plume mesh: group at rocket base:
- inner core: cylinder/cone from base extending down (plume below rocket). Build ConeGeometry with openEnded? Use CylinderGeometry(topR, bottomR, len) additive shader gradient (white→transparent orange). Length animated: baseLen 8 m at liftoff scaling with altitude to ~25 m. Shader: uniform uLen? Simpler: scale the mesh on y. Gradient via vertex y → color mix in shader with uTime flicker. I'll write ShaderMaterial for plume:
```
varying vec2 vUv; uniform float uTime; uniform vec3 uCore; ...
color = mix(white, orange, pow(vUv.y, 1.5))... alpha = smoothstep edges * flicker
```
Plume axis: cone pointing down (rocket base at top of cone). Rotate cone so apex down? Flame expands then narrows — use cylinder with top radius small (0.9), bottom radius 1.6 (expands downward for vacuum: bigger) — as altitude increases bottom radius grows (3.5). Update radii via geometry? Easier: scale x/z of outer plume mesh for width growth, y for length.

Camera aspect resize. Bloom: EffectComposer with RenderPass + UnrealBloomPass(strength 0.55, radius 0.6, threshold 0.75) + OutputPass. Note: with ACES tone mapping, OutputPass handles color space. Set renderer.toneMapping = ACESFilmic. When using composer with OutputPass, tone mapping applied in OutputPass. OK.

Exposure: 0.55-0.65 to make sun/sky not washed. 

Sun/Sky: sun direction from elevation ~ 25°, azimuth. Sky uniforms: turbidity 8, rayleigh 2.5, elevation. Compute sun vector. DirectionalLight from same direction, intensity ~2.5, castShadow, shadow camera ortho box ±60 m around pad, mapSize 2048. Also ambient/hemisphere light: HemisphereLight(sky 0xbcd3e0, ground 0x3a4a3a, 0.7).

Shadows: pad receives, rocket casts onto pad/tower.

Ground texture canvas: 512x512, base #4a6a3a-ish green with noise blotches (darker/lighter), some sandy patches; repeat 40x40 over 30km? Repeat 24. Also a subtle noise normal? Keep simple. Concrete texture: 256 canvas grey noise + cracks lines. Tower metal: just color with roughness.

Buildings: few low boxes (5-8 m tall) white with flat roofs, near pad at 100-200 m, some roads: dark strips on ground (plane 0.05 above ground, 8 m wide, long). A couple of fuel spheres (white tanks). Keep tasteful.

Scrub: InstancedMesh of small icosahedron scaled y squashed, dark green, ~400 instances scattered radius 80-2500 m but avoiding pad/roads (just avoid center 40m). With random scale 0.5-1.8.

Ocean: plane 40km x 20km positioned x from ~1200 to east, color #155e75? Florida ocean teal-blue: #0f4c5c... let's use #123f52 with roughness 0.25 metalness 0.65 for glint; plus a horizon blend via fog (fog will haze it). Also a beach sand strip: plane 30km x 60m at coast line color #c9b98a.

Lightning masts: 4 masts at corners ~±28m, height 62m: slender cylinder + small sphere top, grey-white. The requirement "tall lattice lightning-protection masts" — make lattice-ish: two crossed? Keep simple: tapered cylinder with rings + top sphere + wire? Fine.

Launch tower: at x = +5.5 m? Rocket radius 1.85; tower width 4 m at distance 4.5 → columns at x 3..7? Hmm to not intersect rocket: tower center at x=5.6, half-width 1.6 → inner edge 4.0 > 1.85. OK. Height 52. Lattice: 4 vertical cylinders (r 0.18) at corners of 3.2m square; every 3 m a ring of beams; diagonal braces alternating; red-white paint segments (alternate section materials?) Use single grey material + some red beams. Plus umbilical arm at ~ 40 m height connecting tower to rocket (box arm + small white cylinder "crane" on top at 50m). Also a vertical red "lightning" stripe? Keep good.

Rocket placement: on pad mount: small hold-down posts (dark boxes) under nozzles.

Pad details: pad platform: box 46 x 1.6 x 30? Flame trench along z axis (exhaust shoots toward ±z? Typically trench directs to sides). Trench: recessed void in platform: model platform as two boxes with gap of 6 m along z, dark pit below, two angled deflectors inside. Smoke emits from gap ends (z = ±). Emission positions: (0 ±, 1.2, ±13) velocity along z outward — matches "roll sideways out of the flame trench along the ground". I'll emit along ±z.

Camera positions: pad frame at t<10: camera at (46, 7, 34)? distance ~ 56 m from base; lookAt rocket mid (y 20). Slight upward view — looking up at rocket. Good with fov 55.

Chase: target = rocketPos + axis*(-32) + (0,0,1)*26; cam.y = max(target.y, padH+2)... at high alt fine. smooth-damp. lookAt = rocketPos + axis*18 - (0,0?) plus we want plume visible: lookAt rocket center-ish (rocketPos + axis*12). 

Also handle very high altitude: rocket scale? No scaling — 1 unit=1m always; rocket small at distance? Camera within 100m so fine.

Space dome: sphere radius 400 km? With logarithmic depth issues; simply radius big (e.g., 20000? must be inside far plane). Set camera far = 600000? far 500000 m. Space sphere radius 100000, basic black material, transparent opacity uniform by altitude (0 at ground, 1 above 90km). depthWrite false, renders after sky. Also stars: Points on radius 90000 sphere, 3000 stars, sizes 1-2 px (size attenuation false? at 90km distance even without attenuation drawn at fixed size — use size 1.5, sizeAttenuation false), opacity by altitude. Both opacity = smoothstep(60km, 105km, alt) roughly: visible above 70, clear above 100.

Also fade Sky addon: The Sky dome remains blue behind black space dome — that's fine because space dome covers it. At alt=80km, space opacity ~0.85. Good. Also sun: Sky renders sun disk + directional light stays; in "space" ambient hemisphere light should dim: lerp hemi intensity 0.7→0.15 with altitude, and directional light constant. Also fog: lerp near/far to huge. Background color not used (sky dome covers).

Moon? Not needed.

HUD: div with monospace, translucent dark background, white text:
```
FALCON 9 — CAPE CANAVERAL
T+ 00:00
ALT 0.0 km   VEL 0 m/s
SPEED x1
[Pause] [1 x1][2 x10][3 x30]
```
Buttons call setSpeed. Also camera view note? Keep minimal. Also a "RESET" button? R key reset. Add Reset button too — helpful. Keys: 1/2/3 speeds, Space pause toggle, R reset.

Pointer lock / orbit? Not required; keep fixed cinematic camera. Maybe allow mouse drag orbit around chase? Skip — keep scope.

Vibration at liftoff: camera shake small during high thrust low altitude: add noise offset scaled by thrust*(1 - h/500 clamp) — nice touch.

Sound? No external assets; could use WebAudio synthesized rumble — "No external assets" allows WebAudio. Adding subtle rumble via oscillator/noise could be nice but risky; skip or add simple noise rumble that starts on user gesture (keys/click). I'll add: on first click/key, create AudioContext with filtered noise, gain tied to thrust & proximity. That's a nice "as realistic as possible" touch. Keep code moderate — include it but guarded in try/catch.

Let me think about the contrail ribbon implementation in detail:

```
const TRAIL_MAX = 2048 (points). trail stored in __rocket.trail.
Contrail geometry: BufferGeometry, positions Float32Array(256*2*3), uv? not needed, indices built for strip: for i in 0..N-1: quad.
Each frame: 
  pts = sample trail: n = min(trail.length, 300); stride = trail.length/n; indices...
  for each sampled point p_i:
    dir = p_{i+1}-p_{i-1} (or use consecutive)
    side = normalize(cross(dir, viewDirFromCamToP)) — but cross with up? For a ribbon always camera-facing: side = normalize(cross(dir, camPos - p)) * width
    width: grow from 1.5m at end (near rocket recent) to 4m old? Contrail spreads: width = 2 + age*0.008 s? Age = t - trailTime[i]; but trail times not stored... store parallel array times? window.__rocket.trail must be array of {x,y,z} — can I push extra fields? "trail: array of {x, y, z} world points" — keep exactly {x,y,z} maybe plus more fields is fine? Safer keep {x,y,z} only? Extra fields probably fine but I'll keep strict {x,y,z} and derive width by index (older = wider). width = 1.8 + i_sampled * ... hmm reversed: older points (start) wider: width_i = 4.5 - (i/n)*2.5 → 4.5 at start → 2.0 near rocket? Actually near rocket you see exhaust; width near rocket maybe 2, grows to 5 far behind. OK.
    But camPos varies each frame → recompute each frame — fine for 300 pts.
  Fade alpha: opacity global 0.75; maybe per-vertex alpha attr with fade near rocket head (avoid harsh). Use ShaderMaterial with attribute aAlpha; alpha 0 near head? Contrail directly behind rocket—can start visible. Simple: uniform opacity.
material = MeshBasicMaterial({color:0xffffff, transparent:true, opacity:0.7, side:DoubleSide, depthWrite:false, fog:false?}) — at ground fog whitish — set fog true; at 90 km no fog effect since we disable fog there. MeshBasic with fog true fades to fog color — fine.
renderOrder set after smoke.
```
Also add per-vertex alpha via vertexColors? Keep simple.

Set drawRange(0, (n-1)*6), indices prebuilt for max quads.

Trail pushed one point per step() call — at speed 30 during 240 s → step called ~ 60*(225s sim)/(1?) Total sim 200+... flight lasts until burnout + coast; do we end flight at some point? Physics continues indefinitely (rocket keeps going). Highest alt maybe ~ 150 km? Let's estimate: a_thrust at m=dry: T = min(1.3*M0*g0, 3*dry*g0) = min(7.005e6*? compute: 1.3*550000*9.81 = 7.011e6 N. 3*220000*9.81=6.475e6 → throttled to 6.475e6 near end. ay = 6.475e6/220000 - g = 29.4 - 9.4 ≈ 20 m/s². Over 200 s average ay ~ let's see rough: initial ay = 7.01e6/550000 - 9.81 = 12.75-9.81 = 2.94 m/s². Grows to ~20. Average ~ 8-10 m/s². vy after 200s ≈ 1700-1900 m/s. Alt ~ 90-120 km? integrand: roughly 0.5*(2.94+20)*... let's not compute exactly; altitude at burnout maybe ~ 80-110 km. Then continues ballistic. Beyond burnout, ay negative (gravity only) — rocket would reach apogee then fall... and h clamps at 0 on ground — crash? It'll keep flying up for minutes (coast). The sim: t keeps increasing; burn done at 200s. Maybe after burnout let it coast — apogee maybe 150 km. The camera follows forever — fine. Could add "stage separation"? Not required. Keep sim running.

Actually for a nice experience maybe stop at some altitude? Leave running; user can pause/reset.

Reset: t=0, m=M0, h=0, vx=vy=0, x=0, trail.length=0 (keep same array), viewerSpeed=null, paused stays? "reset(): time 0..." — reset sets paused? Keep paused unchanged? Set paused = false? Spec doesn't say; set paused = false on reset (sensible). Camera reset too via flag.

Mass: computed from t each substep — store m as derived, no need persist but state needs? state() gives t, alt, vel, acc, pitch, speed — vel = sqrt(vx²+vy²)? "vel (m/s)" — speed? state().speed is playback speed?! Wait: "state(): { t, alt (m), vel (m/s), acc (net vertical acceleration, m/s^2), pitch (rad), speed }" and "It is 1 for the liftoff (t < 10 s) and then 10, unless the viewer chose a speed... state().speed returns the current value". So state().speed = time scale, and vel = scalar velocity magnitude m/s. acc = net vertical acceleration. OK.

Compute vel = sqrt(vx*vx + vy*vy).

Substep: max 0.02 s. n = ceil(dt/0.02).

Pitch function: 
```
function pitchAt(t){ if(t<=10) return 0; const f = Math.min(1,(t-10)/140); return 0.5 * f*f*(3-2*f); } // smoothstep
```
At t=150 → f=1 → 0.5. Monotonic. 

Now the code size is big (~900-1100 lines). Let me write it carefully with strict TS (no unused vars? tsc --strict doesn't flag unused by default unless noUnusedLocals... "tsc --strict" includes noImplicit etc but not noUnusedLocals unless specified in their config. To be safe avoid unused variables anyway.)

Types: define interfaces:
```
interface RocketState { t:number; alt:number; vel:number; acc:number; pitch:number; speed:number }
interface RocketAPI { reset():void; step(dt:number):void; state():RocketState; trail:{x:number;y:number;z:number}[]; paused:boolean }
```
window as any assignments.

Three.js addons: Sky, EffectComposer, RenderPass, UnrealBloomPass, OutputPass. Import paths:
- 'three/addons/objects/Sky.js'
- 'three/addons/postprocessing/EffectComposer.js'
- 'three/addons/postprocessing/RenderPass.js'
- 'three/addons/postprocessing/UnrealBloomPass.js'
- 'three/addons/postprocessing/OutputPass.js'

Sky usage:
```
const sky = new Sky(); sky.scale.setScalar(450000)? far plane must be > that. camera far = 700000? That's fine.
sky.material.uniforms['sunPosition'].value.copy(sunDir);
turbidity 10? rayleigh 3, mieCoefficient 0.005, mieDirectionalG 0.7
```

Hmm — Sky scale 450000 with camera far 800000. Stars at 400000 radius? If space dome at 450000 radius similar to sky... Set sky scale 50000, space dome 40000, stars 38000? Camera far 60000. Distance from camera to ocean horizon: Earth curvature not modeled (flat ground, radius 30km) — fine, fog/haze covers horizon. But "curve of the Earth" view from space would be nice... Curve of earth visible requires huge distances; our ground plane is flat 40km — from altitude 100km a 40km plane looks small, ocean horizon vs sky... Acceptable; can tilt a "horizon curvature illusion"? Skip actual curvature; at high alt the ground below + haze + black sky reads as space. Could scale ocean bigger: 400 km diameter plane so horizon visible from altitude. Use big planes: ground 300 km x 160 km with fog fading to haze, ocean 400 km beyond. Camera far 1,000,000. Sky scale 500,000? Let me set: camera.far = 2_000_000 m. Sky scale 800,000. Space dome 700,000. Stars 600,000 points sphere. Ground plane 400km x 200km — vertex positions fine. Shadow camera only ±60 m. Fog: at ground, near 1500, far 25000? To see ocean horizon from pad, far ~ 40000. At altitude, disable fog. OK:
- ground: 500 km wide x 300 km, repeat texture accordingly (repeat 60 → scrub tile ~ 8 km? too big; repeat 160 with tile ~3km, scrub blotch large — okay set repeat 120). Concrete pad texture repeat small.
- ocean: plane 500km x 500km at y = -0.5 centered beyond coast? Ocean should be separate from ground so ground green doesn't extend under it? Overlap is fine if ocean slightly above ground? Then at pad you see ocean in front. Let me do: ground plane covering z? Coordinate: coastline along z axis at x = +900 (ocean to +x east). Ground: big plane from x=-inf..900: use PlaneGeometry 500000 x 300000 positioned at x = 900 - 250000. Ocean: plane 500000 x 300000 at x = 900 + 250000, y = -0.8. Beach strip at x ∈ (900, 1200)? A sand plane 20000 x 300000 at x=1050, y=-0.4. Actually beach should be narrow: 300 m wide. Fine, exact look not critical.

At high altitude you see green land + blue ocean — good.

Wind/drift of smoke: smoke drifts +x? Choose wind toward -z or +z; trench along z so smoke rolls ±z; add wind drift x. fine.

Now the contrail and rocket trail use physics world coords where rocket x = downrange. Ground x 0 at pad. Rocket drifting toward x+; ocean at +900 — the rocket will be over ocean quickly, good.

Camera chase offset with (0,0,1) side means looking from south side; sun azimuth — put sun to the south-west or east so scene lit nicely: sun elevation 22°, azimuth 140°? Compute sunDir from spherical: phi (from zenith), theta. Sky's sunPosition uniform as vector. Directional light position = sunDir * 1000 relative to origin target.

Sun position: elevation 18° above horizon, azimuth toward ocean (east): sunDir = (cos(el)*cos(az), sin(el), cos(el)*sin(az)) with az measured... just choose vector e.g. normalize(0.85, tan? ) Let's pick sunDir = normalize(new Vector3(0.75, 0.38, -0.45))? Height 0.38 → elevation ~22°. Shadows cast nicely.

At high altitude, directional light still lights rocket (sun). Good.

Now write the plume shader:

```
const plumeUniforms = { uTime:{value:0}, uThrust:{value:1}, uLength:{value:1}, uWidth:{value:1} }
material = ShaderMaterial({
  uniforms, transparent, depthWrite false, blending: AdditiveBlending, side: DoubleSide? FrontSide fine,
  vertex: pass uv & normal; 
  fragment: 
   float v = vUv.y; // 0 at top (nozzle), 1 at bottom tip
   vec3 col = mix(vec3(1.0,0.98,0.9), vec3(1.0,0.75,0.25), smoothstep(0.0,0.35,v));
   col = mix(col, vec3(0.9,0.35,0.08), smoothstep(0.35,1.0,v));
   alpha = (1.0 - smoothstep(0.55,1.0,v)) * flicker;
   // radial soft edge via vUv.x? cylinder uv.x wraps around; can't do radial from uv.
```
Radial soft edge: use normal-based fresnel: alpha *= pow(abs(dot(normal, viewDir)),?) — for additive, edges bright center: intensity = pow(1 - abs(dot(normalize(vNormal), normalize(vViewDir))), ...) Actually for a cone, we want soft silhouette: fade alpha at silhouette edges: factor = pow(abs(dot(N, V)), 1.5)? That gives bright center, soft edge. Use varying normal & view dir. Fine.

Cone geometry: CylinderGeometry(rTop=0.75, rBottom=1.5, height=1, radialSegments 24, 1, open). Scale y to length, xz to width. Position: base at rocket bottom, extending downward: plume mesh position y = -len/2 (relative rocket group). With scale applied, set mesh.scale.set(width, len, width) and position y = -len/2*1.0 with origin center... CylinderGeometry centered at origin; set mesh.position.y = -len/2. len base 7, at liftoff flicker 6-9 (noise). As altitude rises: len = 7 + alt/1500 clamp to 26? "plume grows longer and wider as the air thins": width = 1 + min(2.2, alt/9000); len = 7 + min(14, alt/1200)? At 10km: len ~ 15.4, width ~ 2.1. Good. uThrust controls alpha on/off after burnout.

Also secondary "mach diamonds": 4 additive small sprites in plume at liftoff, opacity flicker, visible h<150. Use simple PlaneGeometry+MeshBasicMaterial additive circles? Use canvas radial texture on sprites — reuse smoke texture. Keep: machSprites as THREE.Sprite with additive blending, positions along plume, scale 0.8, opacity oscillates. Sprite always faces camera — fine.

Smoke particle system (ground steam):
```
class? just module arrays. Max P=800.
positions Float32Array, vel Float32Array, size, age, life, alpha per particle attributes aSize, aAlpha, aColor? two-tone: white with slight warm tint near fire: vertex color mixes? Use attribute aTint (0 = white, 1 = warm orange). Fragment: color = mix(white, vec3(1.0,0.75,0.45), tint) etc. Simplify: color attribute vec3.
ShaderMaterial points:
 vertex: attribute float aSize; attribute float aAlpha; attribute vec3 aTint; varying...
 gl_PointSize = aSize * (uPixelScale / -mvPosition.z)
 fragment: d = length(gl_PointCoord - 0.5); alpha = smoothstep(0.5, 0.05, d) * vAlpha; color mix.
Soft circle good.
```
Emit: rate per second: at t<6s: 260/s; 6-15s: 160/s; until h>1200 & thrust low: decay. Emit from two trench ends (z = ±, x ~ 0) and also directly at rocket base? Steam at trench ends rolls outward: vel = (rand±?) outward along z: vz = ±(6+rand*7), vx = rand*2-1, vy = 0.3..1.5; plus slight upward as it billows: vy grows with buoyancy over time (vy += 0.4*dt). Size start 3-6 m, grows to 12-20 m. Life 6-10 s. alpha peak 0.85 → 0.

Emit also orange fire glow near base early: tint warm for particles near rocket (dist < 6 and t < 4).

Update: pos += vel*dt; vel.x *= (1-0.4dt) drag; size += growth*dt; alpha = f(age/life) envelope. Write attributes, needsUpdate, drawRange(0, activeCount) — compact by swapping dead with last. 

Contrail puffs also as particles? The ribbon covers "drawn from trail points" requirement. Good, keep ribbon.

Now sky/space blending per frame:
```
const alt = state.alt for space dome opacity & star opacity & fog:
spaceMat.opacity = smoothstep(65e3, 105e3, camH? or rocket alt?) Use camera position height? Camera chase at rocket — alt = rocket.alt + 1.7. Use rocket alt.
starsMat.opacity = smoothstep(55e3, 95e3, alt)  (visible above ~70, clear above 100)
fog: scene.fog = Fog(0xcfd9dc); near = lerp(2000, 1e6, f), far = lerp(45000, 1e6?) 
hemi.intensity = lerp(0.75, 0.12, s) where s = smoothstep(40km..110km)
smoke unaffected.
```
Space dome material: MeshBasicMaterial({color:0x01030a, transparent:true, opacity:0, side:BackSide, depthWrite:false, fog:false}). Stars: PointsMaterial({color:0xffffff, size: 2.2? sizeAttenuation:false, transparent, opacity:0, depthWrite:false, fog:false}) + maybe two sizes via two point clouds. Add a faint milky way? skip. Sun glare in space handled by bloom on sky sun disk.

Also atmosphere rim from space: a thin blue glow ring? Could add a big sphere with BackSide gradient shader additive — "atmospheric scattering" from above. Nice touch: atmosphere rim sphere radius slightly above ground (Earth radius-ish)? Our Earth is flat... A rim won't match flat ground. Skip; black space + haze from fog-off ground looks fine. Actually to sell "curve of Earth", better: make ground slightly curved? That's heavy. Accept.

Earth from high alt: the ground plane 500km with camera at 120km looking down — horizon far, fog off at high alt → hard plane edge visible against black space. Mitigate: at high altitude, fade in a huge "haze shell": atmosphere glow dome (BackSide sphere radius 400 km centered at camera? no...). Alternative: keep fog partially at altitude: far 45000 at ground; at altitude keep fog far ~ 150 km — plane edges 250 km away fade to fog color; but in space fog should be bluish haze at horizon — a soft blue gradient horizon actually looks like atmosphere. So keep scene.fog but change color slightly blue (#9db8c8) at altitude and keep far ~ 180 km: plane edge at 250 km fully fogged → smooth haze horizon meeting black — looks like atmospheric limb. That works. Implementation: fog.near lerp(1500→120000), fog.far lerp(42000→230000), color lerp(0xcfd9dc→0x8fb4d4). Nothing fully hard-edged. 

Stars "clearly visible above 100km" — done via opacity. 

HUD update each frame: T+ formatted mm:ss (or hh), alt km with 1 decimal (or m under 1 km), vel m/s (show km/s when > 1000? show m/s), acc maybe, speed xN, G? Show: T+, ALT km, VEL m/s, SPEED. Plus progress text "LIFTOFF" etc? Keep simple stats + buttons.

Buttons: three speed buttons + pause + reset. Style: position absolute; backdrop-filter blur; monospace; small. Also title "FALCON 9 · CAPE CANAVERAL, FL". 

Rumble audio: 
```
let audio: {ctx, gain} | null
function ensureAudio(){ on first pointer/keydown create: bufferSource looping noise → lowpass 400 → gain 0 → ctx.destination }
each frame: if audio: target = paused?0: clamp(thrustNorm) * mix(1, 0.25, clamp(alt/600)) ... gain.value smooth
```
Add button hint "click for sound". Fine — include small.

Camera shake: shake = thrustOn ? (1 - clamp(alt/400)) : 0; offset random ±0.35*shake each frame.

Liftoff smoke also along pad from alt=0... only while h < 800.

Also implement hold-down: rocket can't go below pad: clamp h>=0 in physics (h = max(0, h); if h==0 and vy<0: vy=0).

Rocket group contents & materials:
- stage1: CylinderGeometry(1.85,1.85, 40, 28, 1) at y = engine(3)+20. White PBR: roughness 0.32, metalness 0.08. Map: canvas texture 1024x512? Text along vertical — draw rotated. Texture wrap: cylinder side UV wraps around; set texture repeat 1. Markings: draw on 1024x1024: "FALCON 9" big black letters vertically? On F9, "FALCON 9" is printed vertically along the booster. Draw: ctx.save translate/rotate to draw vertical text. Also US flag near top, small. Also "SpaceX-like"? Avoid logo; flag + "FALCON 9" text + small "F9" stencil? OK.
- The texture also used roughnessMap? Keep same map; set anisotropy.
- interstage: cylinder 2.1 h dark (#1f1f22) roughness 0.5 with horizontal stripes? plain dark.
- band: thin black ring above interstage? Put a darker band at stage1 top (the F9 has black interstage). Fine.
- stage2: cylinder 9 m white (plain material w/ subtle map reuse? use same white no markings, maybe small "FALCON" text? reuse same texture, fine), radius 1.85.
- second engine nozzle (vacuum) at stage2 bottom? It's inside interstage; skip.
- fairing: LatheGeometry: points from y=0 (radius 1.85) to tip (radius 0.02?) with rounded curve: smooth dome: use profile points: r(y) = 1.85 * cos-ish... generate: for i 0..24: t=i/24; y = t*14; r = 1.85 * sqrt(1 - t^2.4)? At t=1 r→0. Actually cos profile: r = 1.85*cos(t*PI/2)^0.8? Ends exactly 0 at t=1. Tip slightly rounded. Add small tip cylinder? Fine. Lathe with 28 segments. White, slightly different roughness.
- engine section: cylinder 3 m dark (#2a2a2e) + 9 nozzles: each nozzle = CylinderGeometry(0.28, 0.62, 1.6, 12) open? cone look; dark metal roughness 0.4 metalness 0.85. Arrange: 8 around radius 1.15, 1 center. Slight tilt? keep straight. y: base 1.6? engine section from 0..3, nozzles from -0.2..1.5 (extend below 0? base at 0 — put nozzles bottom at y=0.15 so rocket sits on hold-downs at 0). Let me define rocket origin y=0 = bottom of nozzles. Engine section cylinder y 0.6..3? Let me lay out:
  - nozzles: center y=0.9, height 1.8 → from 0 to 1.8
  - engine section (dark cylinder r=1.87? slightly wider) y=1.2..3.6
  - stage1: y=3.0 .. 3.0+40 = 43
  - interstage: y=43..45.2 (2.2)
  - stage2: 45.2..54.2 (9)
  - fairing: 54.2..54.2+15.8 = 70. 
  Total 70 m. 
- Raceway stripe? F9 has nothing else. Good.
- hold-down posts: 2 dark boxes on mount.
- umbilical tower arms connect at stage2 (~45m) and fairing? One arm at 46 m + one at 12 m (white protective). Tower height 55.
- Flag: drawn on canvas texture.

Canvas texture drawing (1024 x 1024 for stage1 side wrap): white background (slightly off-white #f4f6f6), subtle panel lines horizontal thin light-grey every ~85px (like stage segments), vertical black bold text "FALCON 9" rotated, US flag: draw at left area: blue canton with white dots (rows of tiny circles), red/white stripes. Also small "9" logo? Keep: flag + "FALCON 9" + thin black horizontal band near top + small text "FLIGHT 1 · CAPE CANAVERAL"? Cheesy but nice: small print "LC-39A"? Fine: "CAPE CANAVERAL" small. Text rendering: use font 'bold 90px Arial'. Vertical text: rotate -90. Position on the "side" facing camera at pad: cylinder UV: u goes around; camera at pad from south... just draw text twice (opposite sides) so visible both sides: two rotations 0 and PI.

Concrete texture canvas: 256² grey with noise speckles + few cracks (random polylines dark). Repeat x6.

Ground texture canvas: 512²: base green (#3f5a2e?) Florida scrub: muted green with sandy/olive noise: fill base, draw thousands of small ellipses in varied greens/tans, plus a few darker patches. repeat 90 over 500 km? tile = 5.5 km — at pad, ground under camera would look blotchy at low res when close. Add a near-field "dirt/gravel" detail? Acceptable; also place pad concrete covering immediate area (46x30 m) so near ground is concrete/asphalt — asphalt apron 70x50 dark asphalt plane under pad. Good.

Buildings (few): 
- 2 white low buildings (12x5x4) at (-60,-40) and (-35, 55)
- white fuel sphere tank (r 4) at (-25, 30) + smaller
- small hangar box orange-white at (-90, 10)
- road: dark strips: one along z at x=-20 (width 7, length 300), one along x at z=25? place carefully not intersecting pad; road from pad toward -x.
- power line poles? skip.

Ocean color with metalness for sun glint: MeshStandardMaterial(0x11465a? , roughness 0.18, metalness 0.75). Sun direction from east → glint path toward camera? sun in east +x, camera west looking east → glint yes.

Waves normal? skip normal maps (procedural). Could add two overlapping sine? skip.

Now — build the code. I'll be careful with TypeScript strict: no implicit any, typed arrays, all variables used.

Let me define smoothing helper: `const damp = (a:number,b:number,lambda:number,dt:number)=>THREE.MathUtils.damp(a,b,lambda,dt)` use THREE.MathUtils.damp.

Camera update:
```
const rocketPos = rocketGroup.position (world; x=x, y=h+PAD_TOP, z=0)
flightDir = (sin(pitch), cos(pitch), 0)
padCamPos = (44, 6.5, 38)
chasePos = rocketPos + flightDir*(-30) + (0, -4?, 24) ... let me: side vector (0,0,1)*24; vertical offset above: + up? Using flightDir*-30 puts camera below-behind the rocket (rocket above camera) — cinematic side-chase. But immediately after liftoff camera should rise with slight lag — damp handles.
chase = rocketPos.clone().addScaledVector(flightDir, -30).add(sideVec) where sideVec=(0, 2, 26); ensure y ≥ 2 above ground: clamp y ≥ 2.5 (before rocket clears, mix weight 0 anyway).
w = smoothstep(alt from 60m→180m)? Use THREE.MathUtils.smoothstep(alt, 40, 160)? That gives full chase by 160 m alt (~ 12 s after liftoff at speed... t≈12-15 s). Good: "once the rocket clears the tower" (tower 55 m) → transition 30→150 m.
camTarget = lerp(padCamPos, chase, w) but pad cam should also track rocket: padCamPos fixed + lookAt tracks rocket.
cam.position damp toward camTarget (lambda 2.5 for position).
lookAt point: lerp(rocketMidPad? ) both phases look at rocketMesPos + axis*12.
Add shake offset when thrust & low alt.
```
At very high alt, chase distance 30 m — rocket (3.7 m wide) camera 30m behind-side — good framing with fov 55? Rocket fills vertical ~ atan(70/2 /?) Actually at 40 m distance, 70 m rocket extends above/below frame if looking at center... lookAt rocket center: vertical angle to top = atan(35 / sqrt(30²+26²)) ≈ atan(35/39.7) ≈ 41° — with fov 55 vertical half 27.5° — fairing out of frame. Reduce: lookAt point along axis near middle-lower? Or increase distance when high alt? "within about 100 m" allowed. Use distance 55-65: offset = flightDir*-52 + (0, 4, 34) → dist ~62. angle atan(35/62)=29° — near fills most of view. lookAt rocketPos + axis*8. OK good enough; fov 58.

Hmm, at liftoff chase not active; pad cam 50 m away, rocket 70 m tall — top out of frame but fine ("low camera looking up"). Pad cam lookAt rocket mid-height (y≈25): camera at (46, 5, 40) looking at (0,25,0) — looks up. Good.

Pad smoke while on pad might obscure pad cam — cool.

Now performance: particles 800 points, smoke shader — fine. Shadows: limit shadow map to near pad (±70 m); at altitude rocket beyond shadow camera — no shadow, fine. DirectionalLight target pad.

Rocket shadow at altitude: irrelevant.

Bloom threshold 0.8, strength 0.5, radius 0.5 — flame and sun bloom. Sky sun disk might bloom hard — acceptable, looks like launch photos.

Exposure 0.6.

Now details of the __rocket object:

```
const sim = {
  t: 0, m: M0, h: 0, x: 0, vx: 0, vy: 0, acc: 0, pitch: 0,
};
const trailPts: {x,y,z}[] = [];
let viewerSpeed: number | null = null;
const G0... 
function effectiveSpeed(){ if (viewerSpeed !== null) return viewerSpeed; return sim.t < 10 ? 1 : 10; }
function resetSim(){ sim.t=0; sim.m=M0; sim.h=0; sim.x=0; sim.vx=0; sim.vy=0; sim.acc = 1.3*G0 - G0; sim.pitch=0; trailPts.length = 0; viewerSpeed = null; }
function stepSim(dt:number){
  if (dt <= 0 || !isFinite(dt)) { trail push current; return; }
  const n = Math.max(1, Math.ceil(dt / 0.02));
  const hstep = dt / n;
  for (let i=0;i<n;i++){
    const t = sim.t;
    const mass = t < BURN ? M0 - (M0-DRY)*(t/BURN) : DRY;
    const g = G0 * Math.pow(RE/(RE + sim.h), 2);
    let thrust = 1.3 * M0 * G0;
    const maxT = 3 * mass * g;
    if (thrust > maxT) thrust = maxT;
    if (t >= BURN) thrust = 0;
    const pitch = pitchAt(t);
    const aT = mass > 0 ? thrust / mass : 0;
    const ax = aT * Math.sin(pitch);
    const ay = aT * Math.cos(pitch) - g;
    sim.vx += ax * hstep;
    sim.vy += ay * hstep;
    sim.x += sim.vx * hstep;
    sim.h += sim.vy * hstep;
    if (sim.h < 0) { sim.h = 0; if (sim.vy < 0) sim.vy = 0; }
    sim.m = mass;
    sim.acc = ay;
    sim.pitch = pitch;
    sim.t += hstep;
  }
  trailPts.push({ x: sim.x, y: sim.h + PAD_TOP, z: 0 });
}
```
Wait — "one per step() call" — yes push once per step() call (not per substep). Good.

But hmm: if dt===0 (init?) step called with min(delta,1/30)*speed > 0. push anyway.

state(): { t: sim.t, alt: sim.h, vel: hypot(vx,vy), acc: sim.acc, pitch: sim.pitch, speed: effectiveSpeed() }

paused: property on the object: `paused: false`.

API object:
```
(window as any).__rocket = rocketApi where rocketApi = { reset, step, state, trail: trailPts, paused: false } — but rocketApi.paused toggled by buttons; step() reads rocketApi.paused? The render loop checks __rocket.paused itself: "when true, the render loop does not call step()". So viewer/loop checks it. Our internal step doesn't need to check. Buttons set __rocket.paused.
reset(): also sets rocketApi.paused = false; viewerSpeed = null.
```

Keys: '1' → setSpeed(1); '2' → 10; '3' → 30; ' ' → toggle pause; 'r' → reset.

HUD: update textContent every frame (or every 100 ms — every frame fine).

Contrail building from trailPts each frame:
```
const MAXC = 240 sample points;
if (trail.length >= 2) {
  n = min(trail.length, MAXC); stride = (trail.length - 1) / (n - 1);
  for i in 0..n-1: idx = round(i*stride); p = trail[idx];
    dir: use next-prev sampled; 
    toCam = camera.position - p; side = cross(dir, toCam).normalize() * width_i; width grows with age: ageIndex = n-1-i (older at low i? trail[0] is oldest (start), last is current). width_i = 1.6 + (i/(n-1)) ... older wider: width = 4.6 - (i/(n-1))*2.6 → i=0:4.6, i=n-1:2.0. Hmm contrail near rocket thin? Actually exhaust plume wider at start then spreads — visually older = wider is right.
    verts L/R = p ± side.
  set positions, alpha attr per vertex: fade near head? alpha = 0.85; maybe ramp first 10 points from 0→0.85 to blend from plume. alpha_i = min(1, i/8) * 0.8.
  indices for strip.
  geom.setDrawRange(0, (n-1)*6); needsUpdate.
}
```
Width scale: at altitude the apparent size — constant world width fine.

Also, smoke from contrail at altitude (puffs)? skip.

Now textures via canvas:

```
function makeCanvas(size, fn): CanvasTexture
concrete: fill #8f8f8b base with noise speckle (random dots low contrast), a few darker cracks (lines), maybe joint lines grid (expansion joints) every 128 px darker line. repeat (3,2) with RepeatWrapping.
ground: fill #455c33? Let's use #3e5531 (scrub green) then overlay: 2600 random soft ellipses (rgba greens/olives/tans low alpha), plus ~120 bare sandy blotches (#6b6a45 alpha). 
asphalt: dark #2e2e2e noise.
rocket: as described 1024² (or 512x1024 1024 tall? cylinder wraps horizontally 1024, vertical 1024 fine).
```

Flag drawing at (x=120,y=140) size 150x100: stripes 13 red/white h≈7.7 each stripe? Just draw 7 red stripes; canton blue rect with 30 white dots (grid 5x6). Fine at small size.

Text "FALCON 9": rotate -90, position around x 750 (opposite side from flag), font bold 120px Arial Black-ish; fillStyle #111; draw at center. Draw twice: side A (u ~ 0.18) flag; text at u ~ 0.55; also flag at u 0.68, text at 0.95? Let's place: flag1 at x=140, text1 at x=420 (rotated), flag2 at x=660, text2 at x=900. So any side shows flag + text. Panel lines: 5 thin lines horizontal across full width, alpha 0.15. Small band near top: black rect height 40 at y=30 alpha 0.85? That's stage1 top band — "darker band". good. Small text 'FALCON 9 · LC-39A' tiny? skip.

Rocket PBR: map texture; roughness 0.35; metalness 0.12; envMap? No env map — could use scene.environment? Without env map metalness looks dull; keep metalness low (0.05) and rely on lights. Or generate a simple PMREM from a RoomEnvironment? RoomEnvironment addon import — allowed ('three/addons/environments/RoomEnvironment.js'). It'd make PBR nicer. But may blow the look with room lighting... RoomEnvironment gives neutral studio reflections — improves white rocket a lot. I'll include it: 
```
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
```
environment intensity: in newer three, scene.environmentIntensity maybe; materials' envMapIntensity default 1. Set rocket materials envMapIntensity 0.5. Fine. But environment also lights pad etc. ok.

Hmm — with Sky + environment, looks good. 

Shadows: renderer.shadowMap.enabled = true; type PCFSoftShadowMap. dirLight.castShadow = true; shadow.camera left/right/top/bottom ±70, near 10 far 400, bias -0.0005, mapSize 2048. Position dirLight at sunDir*180 (relative target origin) — target (0,0,0).

Now compose everything. Also "flame trench" visual: pad = two concrete slabs (24 x 1.6 x 14) separated by gap 7 m along z; under rocket a steel mount (dark) spanning gap; inside pit: two deflectors (wedges via BoxGeometry rotated 45°) dark; floor dark box at y=0.2. Smoke spawns at (±30?, z ±) gap ends at z=±7 edge of slabs... gap along z: slabs arranged side by side along z: slab1 z from 7..21? Let me define pad platform: full footprint 44 (x) by 26 (z), split along z: south slab z ∈ [4, 13], north slab z ∈ [-13, -4], gap z ∈ [-4, 4] (8 m wide trench along x? no wait trench should channel exhaust along z direction so smoke exits at z ends... If trench runs along z, side walls along edges z=±4? Hmm simpler mental model: trench = channel running along z through pad; rocket sits above; exhaust deflected both directions along z, exiting pad at z = ±? The channel: walls at x = ±3.5 (gap between slabs: slab A x∈[-22,-3.5], slab B x∈[3.5,22]) gap along z... no wait if channel runs along z, it extends to z ends: gap in slabs along z entirely; slabs are left/right of x gap. So pad = two boxes at x=-12.75 and +12.75 each width 18.5, full z length 26. Gap 7 m wide along z = trench. Deflectors inside at z=±? deflectors angle exhaust sideways: two wedge deflectors at y 0.8 tilted 45°, positioned x=0, z=∓1.5, rotated. Smoke exits trench ends at z = ±13 (pad edge) rolling along ground — emission at (0, 1.2, ±13) vel ±z. 

Pad height: slabs y center 0.8, height 1.6 → top 1.6. PAD_TOP = 1.7 (rocket sits slightly above via mount 0.1?) Set rocket base at y = 1.75 (on hold-downs). Physics h adds: rocket y = h + 1.75. Trail y likewise. PAD_TOP const = 1.75.

Tower at x = 5.6? Pad slab B x center 12.75 — tower stands on slab B at x = 5.6? slab B spans 3.5..22 — yes tower at x=6, z=0. Tower footprint 3.4², from y=0 (on pad top? stands on slab: base y=1.6) height 54 (to y≈55.6). Lattice columns at corners (±1.5). Cross braces. Umbilical arms at y= 12 (stage1) and y=46 (stage2/fairing): arm = box from tower to rocket: length from x=4.1 to x=2.1? arm from tower inner face (x=4.35) to rocket wall (x=1.9): length ~2.5 — white arm with dark tip. Quick detach. Rocket clears tower: rocket alt > tower height (55) → chase transition at alt 40–150 smoothstep handles.

Lightning masts: 4 at (±26, ±16)? Height 60: cylinder r 0.35 taper + 3 rings + tip sphere. Color off-white.

Cape details: also add a small "beach" line and maybe distant VAB-like building? A big pale box far away (the Vehicle Assembly Building ~ 160m long, 65m tall? VAB is 525 ft... too big to matter) — add a simple large white box far at (-150, , -120) size (50, 40, 30) with slight blue — adds context. OK.

Now write the sky uniforms & sun:
```
const phi = THREE.MathUtils.degToRad(90 - 24); // elevation 24°
const theta = THREE.MathUtils.degToRad(125); // azimuth
sunDirVec = new THREE.Vector3().setFromSphericalCoords(1, phi, theta);
```
setFromSphericalCoords(radius, phi, theta): phi polar from +y. elevation = 90-phi → phi = 66°. Azimuth theta measured from +z? whatever — choose nice direction: sun over ocean (east, +x) slightly south: want sunDir ≈ (0.83, 0.4, -0.2)-ish. Compute from deg: phi=62°, theta=80°: x = sin62*sin80 ≈ 0.884*0.985=0.87; y=cos62=0.47; z=sin62*cos80? setFromSpherical: z = sin(phi)*cos(theta) = 0.884*0.174=0.154. sunDir=(0.87,0.47,0.15) east high — good glint on ocean with camera east? Rocket flies +x; chase cam behind/side; sun east ahead — lens glare-ish, fine.

Sky uniforms: turbidity 7, rayleigh 2.2, mieCoefficient 0.0045, mieDirectionalG 0.75. exposure old method — with OutputPass & toneMapping, fine.

Lights: sun DirectionalLight color 0xfff2e0 intensity 2.6 (with ACES). Hemi 0x9db8cc / 0x41503a intensity 0.6. Plus faint ambient? hemi covers.

Renderer: antialias true, setPixelRatio(min(devicePixelRatio, 2)), shadowMap PCFSoft, toneMapping ACESFilmic, exposure 0.62.

Bloom: UnrealBloomPass(res, strength 0.45, radius 0.55, threshold 0.82).

One catch: UnrealBloomPass with HDR values > threshold — flame additive sprites produce >1 values? With ACES tone mapping in OutputPass, bloom pass reads linear buffer before tonemapping — flames additively stacked will exceed 0.82 luminance — good. Sky sun disk also blooms — good.

Resize handler: camera aspect, renderer.setSize, composer.setSize, bloom resolution? composer.setSize handles passes.

Now the HTML overlay (no other HTML allowed? "The page has no other HTML" — but we need HUD; create via JS/DOM — that's still one JS file creating elements dynamically, allowed since examples show overlays? They said create renderer and append canvas; overlay div appended via JS is fine.)

HUD structure:
```
const hud = document.createElement('div'); style... position fixed; top 14 left 14; color #eaf2f6; font-family 'SFMono..., monospace'; background rgba(8,12,16,0.55); border 1px solid rgba(255,255,255,0.15); border-radius 8px; padding 10px 14px; 
innerHTML: title row, stats rows with spans id... update via refs.
Buttons: row of buttons x1 x10 x30 | Pause | Reset — styled button dark.
Also small hint line: "1/2/3 speed · Space pause · R reset".
Speed display: "TIME ×1" etc.
```
Also right-top small "CAPE CANAVERAL, FL47"? skip.

Audio rumble: implement simply:
```
let audioCtx: AudioContext | null = null; let noiseGain: GainNode | null = null;
function initAudio(){ try{ const ctx = new (window.AudioContext || (window as any).webkitAudioContext)(); const buffer = ctx.createBuffer(1, ctx.sampleRate*2, ctx.sampleRate); fill random; source loop → lowpass filter freq 180 → gain 0 → ctx.destination; noiseGain=gain; }catch{} }
window.addEventListener('pointerdown', initAudio once) & keydown too.
per frame: if noiseGain: const target = paused ? 0 : (thrustNorm)*(1 - min(alt/500,1)*0.8) * 0.5 etc. Use current thrust fraction: thrustFraction = (t< BURN && !paused) ? (T/T0) scaled. simpler: intensity = t<BURN ? Math.max(0, 1 - alt/600) : 0; plus liftoff thump… noiseGain.gain.setTargetAtTime(0.35*intensity + 0.05?, ctx.currentTime, 0.1)
```
Fine. Keep small.

Now sizes/count check for particles emission — write update:

```
const MAXP = 900;
positions Float32Array(MAXP*3), aSize(MAXP), aAlpha(MAXP), aTint(MAXP), plus velocity array in JS (Float32Array(MAXP*3)), age, life, growth.
active = 0 count; arrays swapped on death.
spawnSmoke(x,y,z, vx,vy,vz, size, life, tint): if active>=MAXP return; ...
update: for i<active: integrate; buoyancy vy += 0.55*dt; drag; age += dt; if age>life kill (swap-last). alpha envelope: a = smoothstep? alpha = sin(pi * age/life)^0.7 * maxAlpha 0.9. size grows: aSize = size0 + growth*age.
attributes dynamic, setDrawRange(0, active).
```
Emission per frame:
```
if (!paused && sim.t < 45 && sim.h < 900){
  let rate = sim.t < 6 ? 240 : sim.t < 18 ? 150 : 60;
  rate *= Math.max(0, 1 - sim.h / 900)? smoke big early; also after burn? keep while burn and low.
  emit accumulator += rate*dtReal; while(accumulator >= 1){ spawn at trench ends alternating ±z: pos (rand(-1.5,1.5), 1.2+rand, ±13+rand), vel (rand*1.5-0.75 + wind?, vy 0.4+rand*0.8, vz ±(7+rand*6)), size 2.5+rand*3, life 6+rand*4, tint (age zero, near flame warm if |z| small?) tint = clamp(1 - dist/18)*0.7? position at trench end — tint for those spawned outside: distance from rocket base: tint = Math.max(0, 1 - Math.abs((z))/14) * 0.6; fine.
}
 also a few at rocket base while h<150: glowing embers? The fire light covers.
}
```
Wind: bx = -0.8? add slight drift x so cloud sweeps; wind toward -z? choose vx wind -1.2 (toward west). OK.

Contrail ribbon detail — write function updateContrail():
```
const trail = __rocket.trail; npts.
if (trail.length < 2) { geometry.setDrawRange(0,0); return; }
sample ≤ 220
camera-position-based side vector each point: side = cross(dir, toCam) where toCam = camPos - p; if length small skip; normalize; scale w.
positions[(i*6)] = p - side; [ +3 ] = p + side.
alpha attr: a = (i/(n-1)) small at head? We want full alpha mostly, fade extreme head: aHead = smoothstep over first 5% — set a = 0.85 * min(1, i/6 + 0.15). meh fine.
indices prebuilt once: for i in 0..MAXC-2: base=i*2; idx quad (base, base+1, base+2, base+1, base+3, base+2).
setDrawRange(0,(n-1)*6).
Attributes dynamic usage.
material: MeshBasicMaterial({ map: softCircleTexture? or plain, color 0xffffff, transparent true, opacity 0.75, depthWrite false, side: DoubleSide, fog: true })
```
A plain white ribbon with hard edge looks bad; use the soft radial gradient texture stretched along ribbon? With ribbon UV: u along length (v across width). Make alpha map: gradient across width (1 at center → 0 edges) — canvas texture 64x64: horizontal white gradient center. meshBasicMaterial map that (as alphaMap with transparent). Draw: canvas 128x32: for x across: alpha = cos-ish. Set u along length, v across width. Ribbon UVs: uv (0..1 along, 0/1 across). map with ClampToEdge. 

Also puffy smoke trail at high alt — skip, ribbon suffices.

Trail also for very early flight below clouds: white opaque looks like steam — okay.

Now — write everything concretely. Watch out: strict mode: define all consts with types.

Potential pitfalls:
- Sky import path 'three/addons/objects/Sky.js' — yes.
- UnrealBloomPass constructor(new Vector2(w,h), strength, radius, threshold).
- OutputPass() no args.
- EffectComposer with default render target (HalfFloat in newer three) fine.
- PMREMGenerator: `const pmrem = new THREE.PMREMGenerator(renderer); pmrem.compileEquirectangularShader?` — fromScene usage: `scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;` RoomEnvironment constructor optionally takes renderer? older signature `new RoomEnvironment()` ok. In r150+, RoomEnvironment() no arg. Good.

three version — assume latest (r16x). scene.environmentIntensity maybe exists; not needed; set materials envMapIntensity individually or leave default 1 (could overbrighten white — set envMapIntensity 0.4 on rocket white & concrete? Leave default, adjust exposure).

- fog with Sky: Sky material ignores fog (ShaderMaterial without fog uniforms → fog false by default). Good.
- Space dome/stars fog false.
- Contrail fog true — at ground white on white-ish fine.

Fog color at altitude: THREE.Color lerp — keep two Color consts and fog.color.copy(c1).lerp(c2, s).

Also hemi light color/intensity lerp; disable smoke emission in space obviously (h<900 gate handles).

Sun elevation for Sky: use same sunDirVec.

Edge cases: on reset() while smoke active — clear particles (active=0), rocket group position reset, camera snap? Set camPos to padCam directly and look target reset; clear plume flicker; contrail drawRange 0. Implement resetScene() called by reset button/R and __rocket.reset()? The __rocket.reset() shouldn't know demo scene; our reset button calls both __rocket.reset() and visual reset. Also initial: same path.

Define `function resetFlight(){ rocketApi.reset(); /* clear particles */ active=0; updateContrail(); camPos.copy(padCam); camLook.set(0,25,0); }` and window 'r' → resetFlight; HUD reset button → resetFlight. __rocket.reset inside also callable.

Camera initial: position (46, 6.5, 40), lookAt (0, 24, 0).

fov 58, near 0.1, far 2_000_000? Large far causes depth precision issues with logarithmic? Standard depth buffer with far 2e6 and near 0.1 → z-fighting likely on distant ground edges. Use near 0.5, far 1.5e6 — ratio 3e6, 24-bit depth ~ 16M levels — okay-ish; ground is big; avoid overlapping surfaces (decal planes offset by 0.05–0.2 m... at 100+ km those tiny offsets vanish). Beach/road/asphalt planes are flat on ground with tiny offsets — far away they'll z-fight subtly; acceptable, but let me increase offsets: road at y=0.15, asphalt 0.05, beach handled by texture instead? Make beach part of ocean geometry color band? Simplify: skip beach plane; instead ground texture has sandy tint near coast? Texture is uniform repeat... skip beach; ocean transition visible via color contrast, add sand strip as wide box with y=0.1 height 0.1? A box y center 0.05 height 0.3 (top 0.2) — offset 0.2 at 100 km distance: depth precision: ratio far/near 1.5e6... near=0.5 → far/near=3e6; depth at distance d precision ~ d²/(near * 2^24) = (1e5)²/(0.5*1.6e7) ≈ 1.25 m?? That means z-fighting at 100km for 0.2m offsets — visible shimmer possibly. Solution: set renderer logarithmicDepthBuffer? That breaks gl_PointSize? No, fine, but logarithmic depth with custom shaders needs logdepthbuf extension — my custom shaders would need fragment depth write. Avoid. Better: keep offsets bigger: road y=0.4, pad still above. At distance they'll appear as slight ridges — fine. Also reduce far to 800_000 and sky scale 600_000, stars 500_000 — ratio still big but ground extends 500 km... set far = 900_000. Precision at 200 km: (2e5)²/(0.5*1.6e7)= 5e10/8e6 = 6250 m??? That can't be right; formula: z-precision issues worst near far plane. Distance 200km vs far 900km — fraction of range... Depth buffer precision: error ≈ z² / (near * 2^24) = (2e5)²/(0.5*16.7e6) = 4e10/8.35e6 ≈ 4790 m — meaning distant objects within ~5 km z-range quantize equally — but there's nothing else overlapping out there (flat ground, ocean plane only one surface). Only overlapping surfaces matter: ground vs road (both near pad, distance < 1 km): (1e3)²/(0.5*1.6e7) = 1e6/8e6 ≈ 0.12 m < offset 0.4. OK fine. Use near=0.5.

Let me also ensure camera near rocket always < far — yes.

One more: "stars must appear above about 70 km": stars opacity smoothstep(60e3, 90e3)? Start ~65: smoothstep(60, 105, alt)*1. Use alt in meters.

Atmosphere light dimming: also directional light could stay (sun). Hemi dims. envmap stays — fine.

"Curve of the Earth" — I could fake slight curvature by making ocean plane huge and ground plane with slight bulge? skip — haze horizon works.

Now writing HUD formatting:
```
T+ 00:07:33 → format: floor(t) → mm:ss pad. For long flights > 59 min → hh:mm:ss.
alt: (alt/1000).toFixed(2) + ' km' (if <1km show m? keep km 2 decimals, and m under 1: show Math.round(alt)+' m' when alt<1000).
vel: alt<10 km? show m/s always: vel.toFixed(0) + ' m/s'; when > 3000 show km/s? Keep m/s.
acc: g-force = (acc/9.81).toFixed(2)+' g'? show acc m/s²? Show "ACC 12.3 m/s²" maybe skip — requirement: mission data (T+ time, altitude in km, velocity). Show those three + speed. 
speed: 'TIME ×' + speed
```

Buttons x1/x10/x30 highlight active (when viewerSpeed choice active OR effective == that). Highlight if effectiveSpeed == value.

Everything in one file. Now write it. I'll aim for clean organized code with sections. Length ~ 1000 lines; acceptable.

Let me write out the smoke shader carefully:

```glsl
vertex:
attribute float aSize;
attribute float aAlpha;
attribute vec3 aTint;
varying float vAlpha;
varying vec3 vTint;
uniform float uScale; // pixel scale
void main(){
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  gl_PointSize = aSize * uScale / max(0.1, -mv.z);
  gl_Position = projectionMatrix * mv;
  vAlpha = aAlpha;
  vTint = aTint;
}
fragment:
varying float vAlpha; varying vec3 vTint;
void main(){
  vec2 uv = gl_PointCoord - 0.5;
  float d = length(uv);
  float a = smoothstep(0.5, 0.08, d);
  a *= vAlpha;
  if (a <= 0.01) discard;
  vec3 col = mix(vec3(0.93,0.93,0.92), vec3(1.0,0.82,0.6), vTint);
  gl_FragColor = vec4(col, a);
}
```
uScale = height of renderer in pixels * 0.5 / tan(fov/2)? Compute: gl_PointSize = size_world * (heightPx / (2 * tan(fov/2))) / dist. uScale = rendererHeight / (2*tan(fov*0.5*rad)) * pixelRatio? gl_PointSize in device pixels; set uScale = heightPx * pixelRatio? renderer.getSize gives CSS; use renderer.getPixelRatio()*height. I'll compute on resize: uScale = (h * pr) / (2*tan(fovRad/2)). Hmm gl_PointSize expects device px — include pixelRatio. Yes.

Blending: NormalBlending, depthWrite false, depthTest true. transparent true.

Smoke color nearly white; in shadow? Unlit — but should react to light dimly... unlit white smoke at liftoff with backlight looks fine (launch photos show bright white). Add slight warmth via tint. OK.

Plume shader:

```glsl
uniform float uTime; uniform float uOn; // 1 on, fades after burnout
varying vec2 vUv; varying vec3 vNormalW; varying vec3 vViewW;
vertex: pass normal (transformed), view dir.
fragment:
  float flick = 0.82 + 0.28 * sin(uTime*37.0 + vUv.y*14.0) * (0.6+0.4*sin(uTime*61.0 + vUv.y*30.0));
  float axial = vUv.y; // v from 0 top (nozzle) to 1 tip? CylinderGeometry uv.y: 0 at bottom? Check: cylinder uv v goes 0 at bottom to 1 at top? For CylinderGeometry, v=0 at bottom? Actually v goes from 0 at bottom (min y) to 1 top? I think v=0 at bottom. We'll set geometry so gradient symmetric-ish; either way works visually with pow.
  ...
  float core = smoothstep(0.0, 0.15, axial) * (1.0 - smoothstep(0.45, 1.0, axial));
  color = white→orange ramp; brightness = (1.6 + mach stripes?) Mach diamonds: add sin bands: brightness += 0.6*max(0,sin(axial*40.0)) * step(axial, 0.55)? On the visible plume, Mach diamonds = alternating bright shocks. Add subtle.
  alpha = uOn * smoothstep-ish * fresnel-ish soft edge: edge = pow(abs(dot(N,V)), 0.9); alpha *= (0.35 + 0.65*edge)
  gl_FragColor = vec4(color * brightness, alpha);
```
Additive blending, depthWrite false, side DoubleSide (so inside visible when camera below? FrontSide fine; DoubleSide safer at glancing). uOn = thrustOn ? ramped : decay. Track plumeLevel (0..1) smoothed toward (thrust>0 ? 1 : 0) with lambda 3 — after burnout plume fades.

Mach sprites: 4 Sprites additive white, positions along plume axis spaced, scale pulsing; visible only when alt < 250 && thrust on. Manage in loop.

Contrail texture: canvas 128x32 gradient alpha across y? For ribbon UV: u along length, v across. Texture drawn as vertical gradient (white center horizontally? across = vertical in uv (v)). Canvas: fill black; horizontal linear gradient alpha: transparent edges, opaque center — map its x to v. Set map with rotation? Simplest: create gradient along canvas x (left-right) representing across-width; set geometry uv so v maps to x... uv for ribbon: u along, v across; material.map uses (u,v) — v across indexes texture y. If gradient is horizontal (varies with x), that maps to u (along) — wrong. Make gradient vertical (top-bottom): fillRect with linearGradient(0,0,0,h): transparent at 0, white center 0.5, transparent at 1. v=0 top? whatever — symmetric. Good.

Also softCircle texture for sprites? Sprites for mach diamonds: small radial white texture reuse smoke shader handle? Sprites need map: reuse a radial gradient canvas texture (create once).

Now — code the pad/tower/lattice:

```
function buildTower(): Group {
  const g = new Group();
  matSteel = MeshStandardMaterial({color:0xb8bcc0, roughness:0.55, metalness:0.6});
  matRed = ...(0xb13a2f) alternate.
  leg positions (±1.5, ±1.5), cylinder r 0.22 height H=54, y base 1.6 → center 1.6+27.
  every 2.7 m: ring beams: 4 boxes (3.0 x 0.22 x 0.22) at each level on each face; diagonals: box rotated 45° on faces alternate — implement as boxes length sqrt(3²+2.7²)? place on each of 4 faces rotated ±atan(2.7/3)≈42°. Simplify: cross-brace per face per level: two diagonal thin boxes rotated around each face's normal axis. For 4 faces × 20 levels × 2 = 160 small meshes + columns — okay as merged? Use InstancedMesh for diagonal braces to be tidy? Simpler: loop and create meshes — ~200 meshes is fine for draw calls? 200 draw calls plus rest ~ 100 → okay on modern GPUs. Alternatively merge via BufferGeometryUtils — skip, fine.
  Platform at top (box 4x0.3x4), beacon light (small red emissive sphere + PointLight red? small emissive only).
  Umbilical arms at y=14 and 44: white box from tower to rocket + cylinder white cap ("crane arm").
}
```
F9 tower is red/white: alternate leg sections? Keep steel grey with red-white hazard top band on mast.

Lightning masts: function buildMast(height): cylinder tapered (r0.5→0.25) + 2 rings (torus? cylinder ring) + tip sphere emissive? Off-white material + red top. 4 masts at (±24, ±17) heights 56/62/58/60. Also each mast has thin "spike" antenna.

Buildings:
```
hangar: BoxGeometry(26, 7, 12) white at (-55, 3.5, -38); roof box slightly bigger dark grey y=7.2.
admin: box(10,4,8) at (-28,2,42)
fuelFarm: two spheres white r3.5 at (-38, 3.5? y=3.5, 28) and (-44, , 20) + small cylinders pipes? skip pipes.
VAB-like: box(34, 26, 22) pale at (-95, 13, -8)? scaled big white box.
roads: dark planes: road1: plane(7 x 240) rotated flat at (-12, 0.42, 30)?? overlapping pad? roads around pad: one along x from pad to west: plane(160, 6.5) at (-95, 0.42, 0)? pad occupies ±22 — start road at x=-22 to -180: plane centered (-101, 0.42, 0) size (158, 7). Another along z at x=30? Put at z from 13..150: plane(7, 137) at (14, 0.42, 82)? Avoid tower slab area: fine on east? slab B x 3.5..22 — road at x=14 would run across pad east edge... instead road along z at x=-8 on west side: plane(6.5, 150) at (-8, 0.42, -85)?? Hmm overlapping buildings fine.
Simple: two roads: one east-west from pad westward, one north-south further west connecting buildings. y=0.42 above ground 0? ground at y=0, road top 0.42 via box? Use thin boxes (height 0.5, y center 0.25) so no z-fight. asphalt material.
```
Wait roads height 0.5 above ground everywhere visible — like curbs, fine at this scale (asphalt roads are flat but 0.5m reads fine from low camera; maybe 0.3).

Scrub instanced: Icosahedron(0.5, detail 0) scaled random (sx 0.8-2.2, sy 0.4-0.9, sz 0.8-2.2), colors: instance color varying greens — use InstancedMesh with setColorAt (supported with material vertexColors? InstancedMesh color works with material having vertexColors? For built-in materials, instanceColor works automatically when set — yes, mesh.setColorAt + material with color white). Placement: random radius 60–1400 m around pad excluding roads/pad roughly (just exclude |x|<30 & |z|<20, and ocean x>950). 700 instances. Also few palms? skip (scrub). A few pines? no.

Distant haze: fog handles.

Sun lens flare? skip (bloom covers).

Let me now also think about the "up" of smoke vs rocket orientation: fine.

Contrail behind rocket: trail points are world coords; rocket moves mostly up +x; ribbon width 2-4.6m — visible. Opacity 0.75, white — in blue sky visible, in black space white — good. Also increase width with altitude? fine as is.

Time to write. I'll write helper `el(tag, style, parent)`. Keep CSS inline strings.

Also ensure `(window as any).__scene = scene; __camera; __renderer;` set; `__ready` after first frame rendered (in animate loop after composer.render set flag).

Render loop:
```
const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  const dtReal = Math.min(clock.getDelta(), 0.05); // raw
  const tNow = clock.elapsedTime;
  const speed = effectiveSpeed();
  if (!api.paused) api.step(Math.min(dtReal, 1/30) * speed);
  ... update scene from sim, camera, particles (dtReal), contrail, sky/space/fog, HUD, plume uTime += dtReal
  composer.render();
  if (!ready) { __ready = true }
});
```
Spec: render loop calls step(min(delta,1/30)*speed) — exactly.

delta from clock.getDelta() (raw seconds). min(delta, 1/30) caps catch-up after tab switch.

Camera damp lambda: pos 2.2 (slow, smooth), look 3.5.

Also rocket visual position: rocketGroup.position.set(sim.x, sim.h + PAD_TOP, 0); rocketGroup.rotation.z = -sim.pitch (rotates +y toward +x). Verify: rotation about z by θ maps +y to (−sinθ?, cosθ, 0)? Rotation matrix Rz(θ): x' = x cosθ − y sinθ, y' = x sinθ + y cosθ. Vector (0,1,0) → (−sinθ, cosθ, 0). For axis to tilt toward +x we need (sinφ, cosφ) → need −sinθ = sinφ → θ = −φ. Yes rotation.z = -pitch. Good.

Plume group as child of rocket group at y=0 (base). flames extend downward — under pad at liftoff they engulf mount — good with deflectors.

Hold-down visuals: 2 boxes on pad top.

Fire light: PointLight(0xffc078, 0, 90, 2) position rocket base + y small; per-frame: intensity = thrustOn ? (60 + flicker*40) * clamp(1 - h/700,0.15,1) : decay to 0. Physical lights falloff: PointLight intensity in candela-ish when useLegacyLights false (default r155+ physical). intensity 60 with decay 2 → at 10 m: 0.6 — maybe dim. Let me use intensity like 4000? With physical units, PointLight intensity = candela; at distance d, illuminance = I/d². For pad lit at 30 m: want ~2 → I = 1800. Set base 2500 flicker ± 30%. I'll tune: intensity = (2200 + flicker*1400) * plumeLevel * falloff. Also light distance 0 (infinite) decay 2 default. Good.

Also emissive flame meshes don't need light.

Staging? no.

Write the code now. Careful about `THREE.MathUtils.smoothstep(x, min, max)` signature: smoothstep(x, min, max) — yes.

Pitch display in HUD? requirement lists alt, vel, T+ — plus speed. I'll add ACC and PITCH maybe: "ACC 3.2 m/s² · PITCH 4°" small. Nice.

Format T+: `T+ 0:07:33`? Use `T+MM:SS` with hours if needed: 
```
const tt = Math.floor(t); const mm = Math.floor(tt/60), ss = tt%60; const hh = Math.floor(mm/60); s = hh>0 ? `${hh}:${pad(mm%60)}:${pad(ss)}` : `${pad(mm)}:${pad(ss)}`;
```

Speed button label highlight: buttons with data-speed; update classList.

Also show "PAUSED" indicator when paused.

Reset: also camera snap.

Smoke emission positions: trench end z = ±13 — pad z length 26 → slab ends at ±13, trench opening at z=±13 under pad edge... trench is the gap between slabs (which spans full z length), open at z=±13 ends, height 1.6. Emit at y 0.9, z=±12.8.

Also huge initial billow: at very start emit a burst (pre-fill 60 particles).

Max alpha 0.75; tint near rocket warm.

Also "roll sideways" — lateral velocity 7-13 m/s yes.

Ocean glint: sun from east; on ground camera at pad looking east sees glint — nice.

Ocean color: #123c4d, roughness 0.22, metalness 0.55 — with dir light get specular streak. Maybe two-tone via second plane? fine.

Also add subtle sun glint on wet pad? skip.

I think I have the full picture. Write the file.

Careful TS details:
- `const uniforms = sky.material.uniforms` typed as any — Sky mesh material is ShaderMaterial; `const sky = new Sky(); sky.material.uniforms['turbidity'].value = 7;` typed any — fine.
- define interfaces for RocketState etc.
- Window casts: `(window as any).__rocket = api;`
- avoid unused imports.

Instanced scrub color: `scrub.setColorAt(i, color)` then `scrub.instanceColor!.needsUpdate = true` (instanceColor may be null before setColorAt — after calls it's defined).

Contrail alpha attribute: use `aAlpha` attribute in custom shader? I said MeshBasicMaterial with alphaMap. alphaMap uses green channel. My canvas gradient: draw with white on black; alphaMap reads green — fine (white has green 255). uv mapping: ribbon uv: u along length (0..1), v across (0..1). alphaMap gradient vertical (varies with v) — canvas gradient (0,0)→(0,h) gives vertical variation. alphaMap requires uv attribute — set. Transparent + alphaMap + color white, opacity 0.85. depthWrite false, side DoubleSide, fog:true.

Geometry indices: precompute Float32 positions (MAXC*2*3) and Uint16 or Uint32 indices ((MAXC-1)*6). MAXC 220 → positions 1320 floats, indices (219)*6=1314 — Uint16 fine (max index 439). 

DrawRange count (n-1)*6.

positions update in place: `posAttr.needsUpdate = true`; alphaMap constant.

For dir computation per sampled point: use neighbors in sampled array.

Width: base 2.2 + spread: w = 2.0 + 3.2*(1 - i/(n-1))? older (i=0) bigger: yes w_i = 2.0 + 3.0 * (1 - i/(n-1)) → head 2.0, tail 5.0.

Also y position of trail — world. OK.

Rocket reflection: none.

Launch mount: two hold-down boxes at (±0.9, PAD_TOP+0.35? ) pad top y=1.6... define PAD_SLAB_TOP = 1.6; rocket base y = PAD_TOP = 1.75 (nozzle clearance). Hold-down posts 1.6→1.9? Simplify: posts from 1.2 to 1.75 (0.55 tall) at x ±1.0 dark.

Wait physics: alt=0 → rocket y = 1.75, nozzle bottom at 1.75, pad top 1.6 — just above. good.

Tower base on slab top 1.6: legs from 1.6 to 55.6 (54 tall) — tower total ~ camera framing with 70m rocket — nice silhouette.

Umbilical arms attach tower→rocket at stage heights absolute y: stage1 arm at y ≈ 1.75 + 14 = 15.75; upper arm y ≈ 1.75 + 47 = 48.75 (fairing access). Arm length 2.6 (from x 4.3 to 1.9).

Red aviation lights on masts: emissive red small spheres + tiny PointLights? just emissive.

Ground "concrete pad with flame trench" plus ring of apron: concrete apron box 30 x 0.25 x 34 under slabs? slabs already concrete-textured.

Concrete texture repeat per-slab via uv repeat — box geometry UV default 1 repeat; set texture.repeat (2.2, 1.4) wrap repeat. Canvas: light grey noise + stains + joint lines.

Alright — also handle `window.__rocket.step` being used by graders: call order fine.

One subtle: spec says trail "one per step() call" — pushing on every step call even if paused? Render loop doesn't call step when paused — good.

Effective speed schedule: "speed is 1 for the liftoff (t < 10 s) and then 10" — at t=10 boundary: t<10 → 1 else 10. With viewer override, use it regardless of t.

reset() clears viewer's choice → effectiveSpeed back to schedule.

HUD speed shows effective (e.g. ×1 under 10 s even if user set nothing).

Now writing the final code. Also include slight camera "look up" at pad: camera lookAt rocket base+18 — yes lookAt y ~22.

Let me also add subtle noise to pad camera via shake only when close (shake factor includes distance falloff — only low alt).

Compute per-frame:

```
const st = api.state(); // {t, alt, vel, acc, pitch, speed}
rocketGroup.position.set(worldX? we have sim.x internally — use __rocket.trail last? better keep internal refs simX etc since same module) 
```
All in same module — use internal sim object directly.

Contrail updates every frame from trailPts.

Fog altitude blend: altF = clamp((sim.h)/1000, ...) — at alt 150km fully space-ish fog: near 140_000 far 300_000, color lerp to 0x87a8c8? In space you don't want fog washing the rocket at 100 m distance (fog negligible there anyway since distances small). Only far plane affected — good, keep fog enabled always but lerp params.

Also sky visible at altitude: Sky dome still renders blue behind space dome — space dome opacity 1 hides it. Between 60-105km partial fade reveals darkening blue→black — nice.

Star points: 2600 stars on sphere r=650_000; sizes: PointsMaterial size 2.0 sizeAttenuation false; color slightly varied? single white ok; opacity controlled. Add second layer brighter few bigger: another Points 120 stars size 3.5. Both transparent, depthWrite false, fog false. renderOrder after space dome.

Space dome renderOrder: sky renders (it's scene background sphere, depthWrite? Sky material depthWrite true default? It has depthWrite? Sky mesh — set sky.renderOrder = -1 and space dome 0? Overlapping transparent black sphere must render after opaque sky — transparent objects render after opaque automatically. Space dome inside sky sphere (radius 5.5e5 vs sky 6e5) — with depthTest it'd be in front anyway. Fine.

The sun disk from Sky at sunset-ish elevation 24° — bright, bloom glow. Good.

Also add faint cloud layer? Procedural clouds: few billboard soft sprites high up? "pale hazy sky" + fog suffices. Maybe add distant cloud sprites near horizon (4-5 large soft white transparent sprites at distance 30-80 km, y ~ 800-1500)? Sprites at 40 km with size 6 km — visible, slow drift. Cheap, pretty. Do it: 6 sprites, radial soft texture, opacity 0.5, fog:false? with fog they'd fade to haze — set fog true so they fade into horizon (size 20000 at 40000 distance with fog far 42000 → mostly faded, subtle). Actually use fog:false and opacity 0.35 so visible but hazy. Keep.

Cloud texture: same soft circle radial gradient shared canvas (create once) — sprites using it look like round clouds, not cloud-like but okay at distance/haze. Alternatively elongated scale (sprite.scale.set(18km, 4km)) — oval clouds, good.

Now finalize numbers for physics check: liftoff ay = 1.3*g0*cos0 − g0 = 0.3*9.81 = 2.94 m/s² ✓. At t=150s pitch 0.5: cos=0.878 → thrust vertical 0.878*T/m. ok.

Apogee: rough estimate ~ velocity after burnout: integrate a(t): initial 2.94 → final (m=dry): aT = min(1.3*550000/220000, 3)*g0 = min(3.25,3)*9.81=29.43; ay = 29.43*cos(0.5)−9.4 ≈ 29.43*0.878−9.4 ≈ 16.4 m/s². So ay profile 2.94→16.4 avg ~ 9; over 200 s → Δv ≈ 1800 m/s?? That seems low vs actual F9 (~ but fine). Alt at burnout: h ≈ ∫v dt; v(200)≈1800; average ~ 700 over 200s → ~70-80 km. Good: exceeds 70km for stars! Coast to apogee maybe ~ 250 km? Δv margin: after burnout, vertical-ish velocity continues; apogee higher. Great — the space phase will show.

Hmm wait, is horizontal distance meaningful? x(200s) with pitch ~0.5 late: vx at end ≈ ∫aT sin(pitch)dt ≈ maybe 250 m/s. x ≈ ~15-25 km. Ocean at +x>900 — rocket travels over ocean — good.

Contrail at 70-150 km — "contrail stays in sky" ✓.

One more requirement check: "acc (net vertical acceleration, m/s^2)" ✓ we store ay. "vel" — speed magnitude ✓. "pitch" ✓. "speed" — time scale ✓.

Trail points world: y = h + PAD_TOP ✓ matches rocket mesh.

Now write everything. I'll be meticulous with syntax. Also add `renderer.outputColorSpace` default is SRGB in r152+ — fine with OutputPass.

PMREM RoomEnvironment: `pmremGenerator.fromScene(new RoomEnvironment(), 0.04)` — in newer three (>= r160) RoomEnvironment constructor takes no args — `new RoomEnvironment()`. Ok. Set scene.environment = tex. Rocket white won't be pure white-lit by sky-only — good.

Shadow: dirLight.shadow.camera setup; position sunDir*220; target (0,0,0) default. bias -0.0008, normalBias 0.02? Use normalBias 0.5 for large shadows? For rocket on pad, small geometry — bias -0.0005 fine, mapSize 2048.

Ground receiveShadow: ground plane material MeshStandardMaterial map — receiveShadow true. Pad slabs receive+cast. Rocket castShadow (all meshes castShadow true). Tower casts.

Instanced scrub castShadow false (small, far) for perf; receive false.

Now the writing. I'll produce ~1000 lines. Let me draft key tricky functions fully in my head as I write the final answer.

Resize:
```
function onResize(){
  const w = window.innerWidth, h = window.innerHeight;
  camera.aspect = w/h; camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
  const pr = renderer.getPixelRatio();
  smokeUniforms.uScale.value = (h * pr) / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov * 0.5)));
}
window.addEventListener('resize', onResize);
```
Call once initially.

Camera far: 1.2e6; near 0.5.

Sky scale 6.5e5; space dome 5.5e5; stars 4.5e5? Points at huge distance with fog:false fine.

Hmm wait: with camera far 1.2e6, sky at 6.5e5 — inside. Space dome 5.2e5, stars 4.2e5. Good.

Now the pad camera placement: (46, 6.2, 40). Rocket at origin — distance ~61 m. LookAt (0, 26, 0). fov 58.

Chase: chaseTarget = rocketPos + flightDir*(-54) + sideVec(0, 4, 34); i.e., 54 m behind along axis + 34 m lateral + 4 up → dist ≈ 64 m ≤ 100 ✓. y = max(chaseTarget.y, 2.2). w = smoothstep(alt, 35, 150) — THREE.MathUtils.smoothstep(x, min, max). Blend: target = padCam*(1-w) + chase*w. But padCam lookAt vs chase lookAt: lookTarget = rocketPos + axis*16 + (0,4,0)? For pad phase looking up: look at rocket mid (axis*30). Blend look target similarly: lookPad = rocketPos + (0, 24, 0)? axis at t small = vertical so pad look covers. Just use same blended vector: lookTarget = rocketPos.clone().addScaledVector(flightDir, THREE.MathUtils.lerp(26, 18, w)); both similar — fine.

Camera pos smoothing with damp: camPos current stored; lambda depends: 2.0. After reset snap directly.

Shake: shakeAmp = (api not paused && sim.t < 40) ? (1 - Math.min(sim.h/350, 1)) * 0.5 : 0; offset random per frame: camPos += (rand-0.5)*shakeAmp each axis (but don't permanently drift — apply to final camera position as additive offset, not to stored camPos).

HUD buttons:
```
btn('×1', () => viewer set 1) etc. setViewerSpeed(v){ viewerSpeed = v; }
btn('❚❚' pause toggle) shows ▶ when paused? label 'Pause'/'Resume' toggled.
btn('Reset', resetFlight)
```
setViewerSpeed stores to outer variable in module scope shared with __rocket API (API closure over same variable). ✓

Speed display span updates each frame: `TIME ×${speed}` plus if paused ' — PAUSED'.

Structure code sections:
1. imports
2. renderer/scene/camera
3. sky/lights/environment
4. textures (canvases)
5. ground/ocean/roads/buildings/scrub
6. pad/tower/masts
7. rocket
8. plume/flames/smoke/contrail
9. physics sim + __rocket
10. camera & HUD & input
11. resize
12. animate loop

Order matters for function hoisting — use function declarations where needed; consts in order.

Instanced scrub count 650.

Watch out: create canvas textures before materials; renderer created first (fine).

Detailed canvas textures:

concrete:
```
const c = document.createElement('canvas'); c.width=c.height=256;
ctx.fillStyle = '#9a9a94'; fillRect;
for (let i=0;i<2600;i++){ gray = 130+rand*70; fillStyle rgba(gray,gray,gray, 0.35); fillRect(rand*256, rand*256, 1+rand*2, 1+rand*2) }
stains: for 12: radial gradient dark alpha 0.15 circles r 20-60
cracks: strokeStyle rgba(60,60,58,0.5) lineWidth 1; 6 polylines random walk.
joint lines: lines at 85,170 both axes, rgba(70,70,66,0.6) width 2.
texture wrap repeat, repeat.set(2.4, 1.6)? For slab boxes top face uv uses full 0-1; repeat 2 → tiles.
```

ground:
```
512; fill #42563a? Let's go richer: base '#465a36'. blotch ellipses: colors ['#3c4f2f','#4f6238','#566b3e','#5d6b40','#6b6b46'] 1200 ellipses w 6-30 h 4-18 alpha 0.5. plus 60 sand '#7a7350' small. plus dry '#6f7a4a'. 
repeat 70, 70; anisotropy 4? set texture.anisotropy = renderer.capabilities.getMaxAnisotropy() capped 8.
```
Repeat over 500 km → tile 7 km: blotches 100-400 m — a bit big but from low altitude reads ok? Near pad camera close — blotches too big. Use a second detail: asphalt apron + concrete covers center 60 m; also add small grass texture repeat higher: set repeat (200, 200) → tile 2.5 km, blotch ~30-50 m — better. Choose repeat 160.

rocket texture:
```
1024x1024. fill #f2f3ef. subtle vertical brushed: for 200 lines light grey alpha 0.05. panel lines: horizontal every 128 px rgba(0,0,0,0.12) width 3. vertical? no.
Band near top: fillRect y=18 height 46 #141414 (the dark band).
Flag draw function drawFlag(ctx,x,y,w,h): stripes 13 (7 red #b33? use #9e2b25 desaturated? classic '#bf3b2b'), 6 white; canton #2b3a5e? canvas blue '#25355c' with 24 white dots grid 6 cols? 13 stripes → canton height 7 stripes. dots: 5 rows x 6 cols circles r = w*0.012.
'FALCON 9' text: ctx.save(); translate; rotate(-PI/2); font 'bold 150px Arial Black, Arial'; fillStyle '#151515'; textAlign center; fillText('FALCON 9', -512? ...) For vertical text centered on canvas height: translate(x, 512+?) hmm rotate then coordinates: after rotate(-90°), x-axis points down... place text along height: translate(cx, 512); rotate(-Math.PI/2); fillText('FALCON 9', 0, 40) with textAlign center → draws along vertical centered. width of text ~ 700 px fits 1024. Use font size 148.
Draw flag left of text in same column? Layout per side (x bands): For side A: flag at (x=88, y=120, w=170, h=110); vertical text at x=170? Overlap. Better: text vertical centered at x=256; flag centered x=256 at y=150? Then text below flag? Vertical text occupies most height; put flag above text start? Flag at y=120..230, text vertical from y=300 to y=940 (rotated -90 at translate(300, 640)?). Simplify layout per 1024 column groups:
 columns: A: x 0..512, B: 512..1024 (two sides opposite)
 Side A: flag at (96, 150, 200, 130); vertical text 'FALCON 9' centered at (256, 590): save translate(256, 610) rotate(-90) font 150px Arial Black textAlign 'center' fillText('FALCON 9', 0, 0) restore.
 small text horizontal bottom: 'CAPE CANAVERAL' small at y=960 font 28px letterspacing? fillText at (256, 965).
 Side B: same shifted +512.
 Also 'S' logo-ish? skip.
```
Good enough — at distance it reads.

Warning stripes near base? add thin black 'warn' band near bottom y=880 height 30 alpha 0.8? F9 has black band at bottom? interstage is black — ours is separate mesh. skip.

Stage2: reuse same texture rotated? Stage2 short (9 m) — text too big; give stage2 plain white material with small black '9'? Use separate simple texture? Just use plain white MeshStandardMaterial; add thin black ring cylinder at stage2 top? fine.

Fairing: plain white slightly glossier (roughness 0.25).

Now assemble rocket meshes with y offsets (from earlier):
- nozzles group at y 0..1.8: 8 outer nozzles radius 1.12 circle, center nozzle; nozzle mesh: CylinderGeometry(0.32, 0.66, 1.7, 14, 1, true)? openEnded true shows inner; better solid cone: CylinderGeometry(0.34, 0.7, 1.7, 14) closed; metal dark. y=0.9. Also inner glow disc (emissive orange circle) at y=0.15 inside? Add small emissive disc mesh (circle radius 0.55) facing down: emissive #ff6a1a emissiveIntensity 2 — glows at liftoff with flicker scale. Place y=0.12, rotation x = -PI/2 (facing down). MeshBasicMaterial color orange; scale flicker. 
- engine skirt: CylinderGeometry(1.86, 1.92, 2.4, 28) y=2.35, dark #26262a, roughness .6 metal .3. Slight flare.
- stage1 cylinder: radius 1.85, height 40, y = 3.55 + 20 = 23.55? skirt 1.15..3.55? skirt from y 1.15 to 3.55 (center 2.35, h 2.4). stage1 bottom at 3.55 → center 3.55+20 = 23.55, top 43.55.
- interstage: radius 1.85 h 2.3, center 44.7, dark #17181b rough .5.
- band: thin ring radius 1.87 h 0.5 center 43.9? Overlap fine. Use interstage only.
- stage2: radius 1.85 h 9, center 45.85+4.5=50.35? interstage top 45.85; stage2 45.85..54.85 center 50.35.
- fairing: lathe from y=54.85 to 70.6? total target 70: fairing height 15.15 → tip 70.0. lathe points: for i in 0..26: t=i/26; y= t*15.15; r=1.85*Math.cos(Math.pow(t,2.15)*Math.PI/2)? At t=0 r=1.85 ✓, t=1 r=cos(π/2)=0 ✓. power 2.15 keeps fuller mid then taper — shape like bullet: r = 1.85 * Math.sin(Math.acos(...)) hmm just use r = 1.85 * Math.sqrt(Math.max(0, 1 - Math.pow(t, 2.6)))? At t=1 →0 ✓ nice blunt-ish. Use pow 2.6. Points Vector2(r, y). LatheGeometry(points, 30). y offset 54.85. Smooth shading.
- small nose tip: tiny cylinder r0.05 h0.6 at 70. Glint.
- Grid fins? F9 stage1 has grid fins — add 4 small dark boxes near top sides folded? skip (they deploy later). 
- RCS? skip.

Materials: white PBR roughness 0.32 metalness 0.06 envMapIntensity 0.6; dark parts metalness 0.65 roughness 0.45.

Rocket group scale — real size, no scaling.

Total meshes ~20, fine.

Pad hold-downs at rocket base x±0.95: boxes 0.5x0.6x0.5 dark at y PAD_TOP-0.25 relative? Place at y=1.45 on slab? rocket base 1.75; posts from slab 1.6 to 1.75 tiny — make mount 1.2 tall stand: box 1.2x1.2x1.2 dark center y=1.0? Rocket nozzles at y 1.75.. — a F9 sits on mount ~1 m. Add two side posts (legs) like F9's launch mount: 4 columns from slab to y=1.7 at corners (±1.3, 1.3). fine.

Smoke deflectors: wedges inside trench: BoxGeometry rotated 45° about z? Deflector angled to push air toward z ends: wedge straddling? simple: two boxes rotated x? Place at (0, 0.9, ∓1.2), rotation.x = ∓0.7, size (6.2, 1.4, 2.2), dark steel #3a3a3f. Reads as deflectors.

Trench floor: dark box (7, 0.2, 26) at y=0.35? pit below slabs: ground level 0; slabs sit on ground (y 0..1.6); trench gap shows pit: pit floor box dark at y=0.05. Inner walls dark material on slab inner faces — boxes give all faces same concrete; acceptable. Add soot: dark boxes on slab inner faces? skip; smoke covers.

Now lights for flame: also add a second PointLight low warm at trench to light slabs underside? One is enough + emissive deflectors? no.

I think design is complete. Time to write code carefully. I'll keep functions tidy. Estimate final ~950 lines. Ensure no TS errors: type all function params; canvas contexts non-null asserted `!`? strict null checks — `const ctx = c.getContext('2d')!;`

Textures: `tex.colorSpace = THREE.SRGBColorSpace` for color maps (ground, concrete, rocket map, alphaMap? alphaMap no colorSpace—leave linear; alphaMap uses green channel, set no color space).

`const maxAniso = renderer.capabilities.getMaxAnisotropy();`

Fog: `scene.fog = new THREE.Fog(0xcdd8dc, 1500, 42000);`

Background: none (sky covers). Set scene.background = new THREE.Color(0xcdd8dc)? If anything gaps, fine to set.

Bloom: threshold 0.85 maybe — flames exceed. strength 0.5 radius 0.6.

Exposure 0.62.

One more: "aerial perspective (distant things paler and bluer)" — fog handles ✓. "haze toward distance" ✓.

Now the animate loop order:

```
const dt = Math.min(clock.getDelta(), 0.05);
const speed = effectiveSpeed();
if (!rocketApi.paused) rocketApi.step(Math.min(dt, 1/30) * speed);
// sim state
const st = stateOf(); // read internal
updateRocket(st);
updateCamera(st, dt);
updatePlume(st, dt, dtReal?);
updateSmoke(dt, st);
updateContrail();
updateSkySim(st.alt);
updateHUD(st, speed);
audioUpdate(st);
composer.render();
if (!readyFlag){ (window as any).__ready = true; readyFlag=true; }
```

plume uTime advance by dt always (so flicker anim continues even paused? if paused, flame should freeze? Paused = sim frozen; flame flicker continuing looks alive; fine keep).

updateCamera: compute flightDir, rocketPos; w chase blend; damp camPos & camLook stored as Vector3; apply shake; camera.position.copy; camera.lookAt(camLookSmoothed). Add small roll? no.

Smoke spawn also from "fire at base" — while alt < 30 (pad) big pre-existing billow at t between 0 and 8 s; handled by rate.

updateContrail each frame (cheap).

Let me also ensure trail only pushes when step called — at high speed (x30) one point per frame @ 60fps → 2 Hz×30s? fine.

Contrail drawn from trail Pts — note trail grows unbounded over 5+ min flight: 60fps * 400 s = 24000 points — sampling handles (stride). Memory fine.

Edge: reset → trailPts.length = 0 → contrail hidden ✓.

HUD content ids: I'll build with innerHTML and query refs.

Buttons styling: pointer-events auto; hud container pointer-events none? Buttons need clicks → set hud pointer-events: auto but then it blocks canvas drags? we have no orbit controls — fine, hud small.

Add slight vignette via CSS radial-gradient overlay div? pointer-events none; subtle. Nice photo look: yes, add vignette + slight bottom gradient. Allowed (DOM).

Write final code now. Also double-check `UnrealBloomPass` import path and `OutputPass`. Yes.

Sky uniforms set:
```
sky.material.uniforms['turbidity'].value = 8;
sky.material.uniforms['rayleigh'].value = 2.0;
sky.material.uniforms['mieCoefficient'].value = 0.005;
sky.material.uniforms['mieDirectionalG'].value = 0.8;
sky.material.uniforms['sunPosition'].value.copy(sunDir);
```

Sun dir elevation ~25°: phi = degToRad(90-25)=65°, theta = degToRad(100)? setFromSphericalCoords(1, phi, theta): x=sin(phi)sin(theta), y=cos(phi), z=sin(phi)cos(theta). theta=105°: sin105=0.966, cos105=-0.259 → x=0.908*0.966=0.877, y=0.423, z=0.908*(-0.259)=-0.235. Sun east-ish south. ok.

DirectionalLight position sunDir*250, color 0xfff1dd, intensity 2.4.

Hemi: (0xbcd2de, 0x3f4a38, 0.65).

Also faint AmbientLight? hemi enough.

Let me handle `pause` button label toggle: id 'btnPause'; on click toggle api.paused; update label.

Also after resetFlight, paused=false, label reset to 'Pause'.

Audio: initAudio on pointerdown once. rumble: intensity = plumeLevel-ish: use thrustPulse = (st.t < 200 ? 1 : 0) * max(0, 1 - st.alt/700) — rumble strong near ground. gain target = 0.5*pulse^1.5 + 0.02. Also lowpass freq 120 + 480*pulse. setTargetAtTime smoothing 0.15.

I need trail y for contrail — trail already world. ✓

Also "hold R to reset"? just key R.

Check requirement "Expose for testing: __scene, __camera, __renderer, __ready, __rocket" ✓.

Potential TS strict issues:
- `let audioCtx: AudioContext | null = null;` etc fine.
- canvas ctx `!`.
- InstancedMesh setColorAt before first render ok; instanceColor needsUpdate: `scrub.instanceColor.needsUpdate = true` — instanceColor type `InstancedBufferAttribute | null` → guard: after setColorAt it's set; use `if (scrub.instanceColor) scrub.instanceColor.needsUpdate = true;`
- `texture.colorSpace = THREE.SRGBColorSpace` — exists in three r152+. ok.
- Points material sizeAttenuation false fine.

Smoke shader: need `depthTest: true, depthWrite:false, transparent:true`. gl_Position standard. uScale uniform name consistent.

One risk: `CylinderGeometry` UV v orientation — for plume gradient I want color varying along height; using uv.y 0..1 mapping bottom..top; I'll compute axial = vUv.y and craft gradient symmetric-ish: brightest near top (nozzle), fading downward. col mix by smoothstep; alpha fade at both extremes: alpha = (1 - smoothstep(0.55, 1.0, axial)) * smoothstep(0.0, 0.12, axial)?? If v=1 is top (nozzle), nozzle end should be bright opaque, tip fading. If orientation flipped it just looks inverted — acceptable either way since I don't know exactly; make gradient symmetric (fade at both ends, brightest center-ish) — looks like flame either way. Mach diamonds sine bands symmetric too. OK: alpha peaks mid.

Plume mesh orientation: cylinder y-axis; top radius 0.7 (nozzle side), bottom 1.5. Position y = -len/2 (center below base). scale x/z = widthScale. len = 7 + min(15, alt/1100)? At alt 16.5km max 15 → len 22. width = 1 + min(2.6, alt/6500). Also engine-out portion thinner? fine.

Core inner cone additive brighter smaller; plus outer orange. Two meshes share shader with different uniform brightness? Use two materials with uCore tint uniform color vs alpha scale. Simplify: one plume mesh + one inner brighter cone (scaled 0.55) with same shader but uGain higher. Add uGain uniform.

Mach diamonds: 3 sprites additive, y offsets -2.2, -4.0, -5.8 (world scale), scale ~1.1,0.8,0.6; opacity flicker = 0.55+0.4*sin(t*40 + phase); visible = alt < 120 && thrust on. scale by plume width.

Emissive glow disc inside nozzle: circle mesh at y=0.18 rotate x=-90°, MeshBasicMaterial #ff8a2a; scale flicker 0.8..1.2; visible thrust.

Now finalize smoke spawn position z sign: alternate with random; vel z = sign* (6+rand*7); also small vx wind = -0.6 + rand-0.5; vy 0.5+rand*1.0; buoy 0.5/s²; drag 0.35.

Also spawn a few embers (tiny bright additive points)? skip—bloom + light enough.

Ready flag: after first composer.render set window.__ready = true; also set immediately after first render inside loop.

Let me also set `renderer.autoClear` default true fine.

Edge: `clock.getDelta()` first call returns big? getDelta first call ~0. fine.

Write HUD CSS:

```
#hud { position: fixed; top: 14px; left: 14px; z-index: 10; font-family: ui-monospace, Menlo, Consolas, monospace; color:#e8eef2; background: rgba(10,14,18,0.52); backdrop-filter: blur(6px); border:1px solid rgba(255,255,255,0.14); border-radius:10px; padding:12px 14px; font-size:12px; line-height:1.5; user-select:none; }
.title { font-size:11px; letter-spacing:2px; color:#9fd0e8; }
.big { font-size:20px; font-weight:700; color:#fff; }
button { background: rgba(255,255,255,0.08); color:#dfe9ee; border:1px solid rgba(255,255,255,0.18); border-radius:6px; padding:4px 10px; margin:2px; cursor:pointer; font:inherit; }
button:hover { background: rgba(255,255,255,0.18); }
button.active { background:#2f6f8f; border-color:#7fd0ff; color:#fff; }
.vignette {position:fixed; inset:0; pointer-events:none; background: radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.35) 100%); z-index:5;}
```

Also top-right small attribution "LC-39A · CAPE CANAVERAL"? include in hud title line: "FALCON 9 · CAPE CANAVERAL LC-39A". ok.

Buttons container width ~220px.

Everything set. Write final answer code now carefully. I'll keep it organized and double-check syntax mentally as I go.

Key world constants:
- PAD_TOP (rocket base) = 1.75
- pad slab top 1.6

For tower lattice diagonals loop:
```
const H = 54, base = 1.6;
legs at (±1.5, ±1.5) cylinder r .22 h H center y base + H/2.
levels every 3 m from base+1.5 to base+H-1:
  for each of 4 faces: horizontal beam box(3.44, 0.18, 0.18) oriented along face axis at that height; diagonal: box(3.9? ) rotated ±0.72 rad around face normal axis — orientation differs per face. Implement per face with helper: face 0: +x face (normal x): beams along z? no—face width spans z? Face at x=+1.5 spans z from -1.5..1.5: beam along z: box(0.18, 0.18, 3.0) at (1.5, y, 0); diagonal between levels: box rotated about x axis: length sqrt(3²+3²)=4.25 rotated ±45° about x, positioned same face. face +x/-x rotate about x axis; faces +z/-z rotate about z axis with beams along x.
  alternate diagonal sign per level for zigzag.
```
~18 levels × 4 faces × 2 = 144 boxes + 4 legs + platforms: fine.

Mast: cylinder r top 0.28 bottom 0.55, h, plus 2 torus rings (TorusGeometry(r, 0.05)) rotated x=90 at heights 0.33h, 0.66h, plus tip cone small + red emissive sphere r 0.28 at top. Colors: mast #dfe3e6.

Buildings use MeshStandardMaterial; hangar white #e8e8e4; VAB #dfe3e6 with blue stripe? add blue horizontal stripe via thin box.

Roads: boxes height 0.35 color #2f2f31.

Beach: box sand strip x 890..1010? coast at x=900: box (120, 0.3, 300000) sand #cbbd92 at (960, 0.15, 0)? Overlap ground plane edge at 900 — beach overlaps ocean edge: ocean starts at 1000. Ground extends to 900. beach 900..1005, ocean box starts 1000 (y top 0.3? ocean y top at 0.3 vs beach 0.3) — keep ocean plane y=0.12, beach y top 0.3 covering waterline, ground y=0 top... ground plane y=0 vs beach top 0.3, ok visible strip. Eh, simpler: ground extends to 920, ocean plane from 920 (y=0.05), beach between 900-930? Overlap beach on top of ocean edge: layer heights: ground 0 (ends x=920), ocean 0.06 from 915 eastward (overlaps ground slightly, hides seam), beach strip box top 0.22 from 880..1000?? beach would cover ocean start... let me just: ground plane 500km wide starting x=-250km/2... define:
- ground: plane 500_000 x 320_000 centered (-80_000, 0, 0)?? — covers x from -330km to +170km?? We want coast at +900 m only — complicated with huge planes. Alternative simpler: one giant ground plane (includes under ocean), ocean plane on top at y=0.12 covering x > 900. Coast appears as straight shoreline at x=900. Beach: box strip x 880..940 (y top 0.18) sand color at y center 0.09? sits above ground (0) below ocean? ocean at 0.12 — beach 0.18 above ocean edge — layering ok visually (beach sandy strip, then water). Set ocean y = 0.1, beach box y center 0.08, height 0.24 → top 0.2 above ocean 0.1. Good, no z-fight (different x ranges mostly: beach 880..940, ocean 915..∞ overlap 915-940 where beach top above ocean — fine no coplanar).
Ground: BoxGeometry? Plane rotated -90°, size 500_000 x 400_000, center x = 900 - 250_000 + ... just center (0,0,0) size 500_000 x 400_000 — covers everything; ocean and beach on top. Fog will hide far edges. 

Ocean: plane 400_000 x 400_000 at center x = 900 + 200_000 (so x from 900 to 400k), y=0.1. Material: color 0x143f52, roughness 0.18, metalness 0.55, envMapIntensity 0.7? With sun glint ok.

Ground map repeat: 160.

Now write it all. Also remember `scene.environment` set before materials created is fine anytime.

Counting draw calls ~250 — fine.

One more: rocket shadow visible on pad at ignition: dirLight covers ±40 m? shadow camera bounds ±38 m around origin covers pad + tower partially (tower 55 m tall at x=6 — within ±38? half-size 38 → yes but tall tower shadow may clip—ok). Use ±45, mapSize 2048 → 4.4 cm/texel ok.

Let me write the code.

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
```

... constants, etc.

Detailed smoke shader:

```ts
const smokeUniforms = {
  uScale: { value: 600 },
};
const smokeMat = new THREE.ShaderMaterial({
  uniforms: smokeUniforms,
  vertexShader: `
    attribute float aSize;
    attribute float aAlpha;
    attribute float aTint;
    varying float vAlpha;
    varying float vTint;
    uniform float uScale;
    void main() {
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      gl_PointSize = aSize * uScale / max(1.0, -mv.z);
      gl_Position = projectionMatrix * mv;
      vAlpha = aAlpha;
      vTint = aTint;
    }`,
  fragmentShader: `
    varying float vAlpha;
    varying float vTint;
    void main() {
      vec2 uv = gl_PointCoord - vec2(0.5);
      float d = length(uv);
      float a = smoothstep(0.5, 0.10, d);
      a = pow(a, 1.4) * vAlpha;
      if (a < 0.01) discard;
      vec3 col = mix(vec3(0.92, 0.92, 0.90), vec3(1.0, 0.78, 0.52), vTint);
      gl_FragColor = vec4(col, a);
    }`,
  transparent: true, depthWrite: false, depthTest: true,
});
```
aTint as float (0..1 warmth). ok.

Particle arrays:
```
const MAXP = 850;
const pPos = new Float32Array(MAXP*3);
const pSize = new Float32Array(MAXP);
const pAlpha = new Float32Array(MAXP);
const pTint = new Float32Array(MAXP);
const pVel = new Float32Array(MAXP*3);
const pAge = new Float32Array(MAXP);
const pLife = new Float32Array(MAXP);
const pSize0 = new Float32Array(MAXP);
const pGrow = new Float32Array(MAXP);
const pBaseA = new Float32Array(MAXP); // peak alpha
let pActive = 0;
geometry with attributes aSize(pSize), aAlpha(pAlpha), aTint(pTint), position(pPos). setDrawRange(0,0).
spawn(): if full return; i = pActive++; set fields.
kill(i): swap with last active: copy all arrays.
update(dt, wind): loop i<pActive: age += dt; if age>=life kill. vel.y += 0.55*dt; drag: vel *= (1-0.35*dt); pos += vel*dt; if pos.y < 0.4: pos.y = 0.4, vel.y *= -0.2? just clamp; floor spread: if on ground, vy damp. ageFrac = age/life; alpha = pBaseA * sin(min(ageFrac* PI, PI))^0.8? sin gives 0 at ends — good fade in/out. size = pSize0 + pGrow*age.
write attributes, needsUpdate, drawRange(0, pActive).
```

Emit accumulator `smokeAcc`.

Emission:
```
if (!paused && sim.t < 40) {
  const intensity = sim.h < 1200 ? 1 : 0;
  let rate = 0;
  if (sim.t < 5) rate = 320; else if (sim.t < 16) rate = 210; else if (sim.t < 30) rate = 110; else rate = 40;
  rate *= intensity * (0.35 + 0.65 * Math.min(1, 1 - sim.h / 1200));  // hmm rate*intensity redundant; fine
  smokeAcc += rate * dt;
  while (smokeAcc >= 1) { smokeAcc -= 1; spawnPuff(); }
}
```
spawnPuff: side = ±1 random; px = (rand-0.5)*2.2; py = 1.1 + rand*1.4; pz = side*(12.5 + rand*0.8)?? spawn just inside trench exit z=±12.7; vz = side*(6.5+rand*6.5); vx = windX + (rand-0.5)*1.6 (windX=-0.8); vy = 0.6+rand*1.1; size0 = 2.6+rand*3.4; grow = 2.6+rand*1.6; life = 5.5+rand*4; peakA = 0.62+rand*0.25; tint = clamp(1 - |py|*0? warmth near exit: tint = clamp(1 - py? use (px,py) dist to rocket? Simple: tint = Math.max(0, 0.75 - Math.abs(pz)*0.03) — at spawn |z|~12.7 → 0.37 hmm want warm near flame (near center). Actually trench exits are away from flame (flame at center). Warm near rocket: emit some inside trench instead: py=1.2, z = side*(2+rand*2)? then smoke starts inside and blows out — pos z starts ±2, vel ±(8-13) → travels through trench and out — will collide visually with slabs? It's inside 1.6 m tall gap, smoke radius up to 4 → clips through slabs visually. Keep spawn at exit z=±12.7 tint low-ish 0.2 + random warm for nearby frames? Simplify: tint = rand*0.35 (slight warm variance), plus separate fire glow light. fine.
```
Also alpha near ground: puffs roll along ground — y stays low with slight buoyancy: after few seconds vy grows; clamp? it'll rise slowly — desired ("then rise").

updateContrail():
```
const pts = rocketTrail; if (pts.length < 2) hide.
const n = Math.min(pts.length, MAXC=230);
stride = (pts.length-1)/(n-1);
sample indices i -> idx = Math.round(i*stride);
for each i: p = pts[idx]; dir = pts[min(idx+1,len-1)] - pts[max(idx-1,0)] normalize; toCam = cam.position - p; side = cross(dir, toCam); len=side.length(); if len<1e-4 side.set(1,0,0) else normalize; w = 2.0 + 3.0*(1 - i/(n-1)); side.multiplyScalar(w*0.5);
positions[vbase..+2] = p - side; +3 = p + side;
uv: u = i/(n-1), v 0/1.
alphaArr? use alphaMap only (no per-vertex alpha) — near-head fade: skip per-vertex, ramp via uv? alphaMap constant across u — fine, opacity 0.8.
indices prebuilt.
needsUpdate; setDrawRange(0, (n-1)*6);
```
Width 2 m near rocket vs plume width — good.

Contrail material: MeshBasicMaterial({ map: softGradTex (alpha gradient as alphaMap), color 0xf5fbff, transparent, opacity 0.85, side DoubleSide, depthWrite false, alphaMap: gradTex, fog: true }); alphaMap needs uv — provided.

gradTex canvas 32x128? gradient vertical: create 16x64, gradient from (0,0) to (0,64): stops 0 transparent(black), 0.5 white, 1 black → across-width softness. Wrap clamp.

Now the space/star/fog update:

```
const s = THREE.MathUtils.smoothstep(altM, 55000, 105000); // 0→1
spaceDome.material.opacity = s * s;? use smooth directly opacity = s.
starsMat.opacity = THREE.MathUtils.smoothstep(altM, 62000, 98000);
stars2.opacity = same *0.9;
fog: scene.fog.near = lerp(1500, 130000, s); scene.fog.far = lerp(42000, 300000, s); fog.color lerp (#cfd8dc → #8fb0cc).
hemi.intensity = lerp(0.65, 0.18, s);
sun light intensity maybe raise to 2.6 constant.
```
spaceDome: sphere radius 5.2e5, BackSide, color 0x020409? pure black-ish #010208, transparent, opacity 0. fog false, depthWrite false.

Stars: geometry positions random on sphere radius 4.3e5: for i in 3200: dir random normalized * R. PointsMaterial({ color 0xffffff, size 1.6, sizeAttenuation false, transparent true, opacity 0, depthWrite false, fog false }). Second layer 260 stars size 3.0 color slightly blue tint 0xcfe0ff.

Ensure stars render above space dome but below nothing else — both transparent; set stars renderOrder 2, dome 1.

Sky radius 6.5e5 > dome 5.2e5 — dome in front of sky. ✓

Camera far 1.3e6.

Rocket alt used for space transitions: use rocket position y (equals h+1.75) fine.

Also dim hemi → rocket in "space" lit only by sun — correct look.

HUD updates — build refs.

Also include in HUD a tiny "velocity" in m/s with comma formatting? plain toFixed(0).

Now — writing final code. I'll be careful with lengths but completeness first.

Additional: window resize also updates smoke uScale. And call onResize() once after setup.

Also `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))`.

Composer setPixelRatio? EffectComposer uses renderer's pixel ratio via setPixelRatio? composer.setPixelRatio exists. Call composer.setPixelRatio(pr) and composer.setSize(w,h).

UnrealBloomPass resolution param Vector2(w, h).

Now writing. Also remember: expose `__scene`, `__camera`, `__renderer` right after creation.

For reset visuals: camPos.set(46, 6.2, 40); camLook.set(0, 24, 0); smoke cleared; contrail hidden (drawRange 0); resetFlight also sets plumeLevel reset? plumeLevel smoothed will handle.

paused button UI sync in resetFlight: pauseBtn textContent 'Pause'; api.paused=false.

Viewer speed buttons highlight: update in HUD update: for each btn, toggle 'active' if its speed == effective speed.

Edge: `effectiveSpeed` reads viewerSpeed variable and sim.t — define before HUD uses.

Order in file: define sim arrays first? HUD functions reference sim — define sim before HUD. Fine with function declarations + const ordering at top-level (executed sequentially). I'll structure:

1. imports, renderer, scene, camera, exposure
2. env pmrem, sky, sun, lights, fog
3. texture helpers & textures
4. world build functions called immediately
5. rocket build
6. particles/plume/contrail
7. physics sim object + API
8. HUD DOM + input
9. reset function
10. resize + animate loop
11. window exposes

Let me make sure every referenced variable is defined before use in execution order. The animate loop runs after everything.

Write it now. I'll aim for correctness over brevity.

Physics sim details — define:

```ts
const G0 = 9.81, RE = 6371000, M0 = 550000, DRY = 220000, BURN = 200;
const T0 = 1.3 * M0 * G0;
const PAD_BASE = 1.75;

const sim = { t: 0, m: M0, h: 0, x: 0, vx: 0, vy: 0, acc: 1.3*G0 - G0, pitch: 0 };
const trail: {x:number,y:number,z:number}[] = [];
let viewerSpeed: number | null = null;

function pitchAt(t: number){ if (t <= 10) return 0; const f = Math.min(1, (t-10)/140); const s = f*f*(3-2*f); return 0.5*s; }
function effectiveSpeed(){ if (viewerSpeed !== null) return viewerSpeed; return sim.t < 10 ? 1 : 10; }

const rocketApi = {
  paused: false,
  trail,
  reset(){ sim.t=0; sim.m=M0; sim.h=0; sim.x=0; sim.vx=0; sim.vy=0; sim.acc=G0*0.3; sim.pitch=0; trail.length=0; viewerSpeed=null; rocketApi.paused=false; },
  step(dt:number){
    if (!(dt > 0) || !isFinite(dt)) { return; }
    const n = Math.max(1, Math.ceil(dt / 0.02));
    const hdt = dt / n;
    for (let i=0;i<n;i++){
      const mass = sim.t < BURN ? M0 - (M0 - DRY) * (sim.t / BURN) : DRY;
      const g = G0 * Math.pow(RE / (RE + sim.h), 2);
      let thrust = T0;
      const maxT = 3 * mass * g;
      if (thrust > maxT) thrust = maxT;
      if (sim.t >= BURN) thrust = 0;
      const pitch = pitchAt(sim.t);
      const aT = thrust / mass;
      const ay = aT * Math.cos(pitch) - g;
      const ax = aT * Math.sin(pitch);
      sim.vx += ax * hdt;
      sim.vy += ay * hdt;
      sim.x += sim.vx * hdt;
      sim.h += sim.vy * hdt;
      if (sim.h < 0) { sim.h = 0; if (sim.vy < 0) sim.vy = 0; }
      sim.m = mass; sim.acc = ay; sim.pitch = pitch; sim.t += hdt;
    }
    trail.push({ x: sim.x, y: sim.h + PAD_BASE, z: 0 });
  },
  state(){
    return { t: sim.t, alt: sim.h, vel: Math.hypot(sim.vx, sim.vy), acc: sim.acc, pitch: sim.pitch, speed: effectiveSpeed() };
  },
};
(window as any).__rocket = rocketApi;
```

Note step with dt=0 → returns without pushing trail — fine.

Rocket world pos: `rocketGroup.position.set(sim.x, sim.h + PAD_BASE, 0)`.

flightDir = (sin(pitch), cos(pitch), 0).

Now camera update code:

```ts
const camPos = new THREE.Vector3(46, 6.2, 40);
const camLook = new THREE.Vector3(0, 24, 0);
const tmpA = ..., tmpB...
function updateCamera(dt:number){
  const p = sim.pitch;
  const dir = new THREE.Vector3(Math.sin(p), Math.cos(p), 0);
  const rp = rocketGroup.position;
  const padTarget = _v1.set(46, 6.2, 40);
  const chase = _v2.copy(rp).addScaledVector(dir, -54); chase.x += 0; chase.y += 4; chase.z += 34; if (chase.y < 2.3) chase.y = 2.3;
  const w = THREE.MathUtils.smoothstep(sim.h, 35, 150);
  const target = _v3.copy(padTarget).lerp(chase, w);
  const lambda = 2.1;
  camPos.x = THREE.MathUtils.damp(camPos.x, target.x, lambda, dt); ... 
  // look target
  const lookPad = _v4.set(rp.x, 22 + sim.h*0? ...)
```
Look: pad phase look at (rp.x, clamp(rp.y + 18?..)) hmm at pad, rocket tall — look at mid (rp.y+22). In chase, look at rocket center+dir*14. Unified: lookTarget = rp + dir * lerp(22, 16, w). pad look = rp + dir*22 ≈ (0, 23.75, 0) ✓.

  camLook damp toward lookTarget lambda 3.0.
  shake: if (!rocketApi.paused && sim.t < 45) { const k = Math.max(0, 1 - sim.h/320) * 0.5; offset random; applied to camera.position only. }
  camera.position.copy(camPos).add(shakeOffset);
  camera.lookAt(camLook);
```
Allocating new Vector3 each frame for dir etc — minor GC; use module temps. Fine either way; use temps to be tidy.

HUD: refs & update:

```ts
const el = (id:string) => document.getElementById(id)!;
function fmtTime(t){...}
function updateHUD(st, speed){ ... }
```
Buttons created via innerHTML with ids; attach listeners.

Keys: window.addEventListener('keydown', e => { switch(e.key){ case '1': setViewerSpeed(1); ... case ' ': togglePause; e.preventDefault(); case 'r': case 'R': resetFlight(); } });

setViewerSpeed(v){ viewerSpeed = v; }
togglePause(){ rocketApi.paused = !rocketApi.paused; update pause label; }
resetFlight(){ rocketApi.reset(); clearParticles(); resetCamera(); resetTrailVisual? contrail hidden automatically; setPauseLabel('Pause'); }

Audio: 

```ts
let audioCtx: AudioContext | null = null, rumbleGain: GainNode | null = null, rumbleFilter: BiquadFilterNode | null = null;
function initAudio(){ if (audioCtx) return; try { const Ctx = window.AudioContext || (window as any).webkitAudioContext; audioCtx = new Ctx(); const len = audioCtx.sampleRate * 2; const buf = audioCtx.createBuffer(1, len, audioCtx.sampleRate); const d = buf.getChannelData(0); let last = 0; for (let i=0;i<len;i++){ // brown-ish noise
      const w = Math.random()*2 - 1; last = (last + 0.02*w)/1.02; d[i] = last * 3.2; }
  const src = audioCtx.createBufferSource(); src.buffer = buf; src.loop = true;
  rumbleFilter = audioCtx.createBiquadFilter(); rumbleFilter.type='lowpass'; rumbleFilter.frequency.value = 140;
  rumbleGain = audioCtx.createGain(); rumbleGain.gain.value = 0;
  src.connect(rumbleFilter); rumbleFilter.connect(rumbleGain); rumbleGain.connect(audioCtx.destination); src.start();
 } catch(e) { /* audio unavailable */ } }
window.addEventListener('pointerdown', initAudio); window.addEventListener('keydown', initAudio);
function updateAudio(st){ if (!audioCtx || !rumbleGain || !rumbleFilter) return; const active = !rocketApi.paused && st.t < 200; const near = Math.max(0, 1 - st.alt / 650); const g = active ? (0.08 + 0.5 * near * near) : 0; rumbleGain.gain.setTargetAtTime(g, audioCtx.currentTime, 0.12); rumbleFilter.frequency.setTargetAtTime(90 + 480*near + (st.alt<50? 0:0), audioCtx.currentTime, 0.2); }
```
Calls audioCtx.resume()? pointerdown will init with allowed state; also call audioCtx.resume() in init.

Composer render & ready flag.

Alright — also small detail: "three buttons" for speeds — provided. Plus Pause & Reset buttons — fine extra.

Vignette div appended.

I think the design is complete; writing final code. Watch for correctness in LatheGeometry points: points array of Vector2(x=r, y). Lathe rotates around Y. Good.

Lathe normals: LatheGeometry computes normals. smooth.

Fairing lathe profile:
```
const pts: THREE.Vector2[] = [];
const H = 15.2; const R = 1.85;
for (let i = 0; i <= 30; i++) { const t = i / 30; const r = R * Math.pow(Math.max(0, 1 - Math.pow(t, 2.35)), 0.62); pts.push(new THREE.Vector2(Math.max(r, 0.02), t * H)); }
```
Check t=0 r=1.85 ✓; t=1 → r= max(0,1-1)=0 → 0.02. Profile shape: pow(t,2.35) slow rise then r drops — bullet-like. ok. y range 0..15.2 → fairing spans 54.8..70. Let me recompute stack to exactly 70:
- skirt y 1.15..3.55 (c 2.35, h 2.4)
- stage1: 3.55 → 43.55 (h 40) c 23.55
- interstage: 43.55 → 45.85 (h 2.3) c 44.7
- stage2: 45.85 → 54.85 (h 9) c 50.35
- fairing: 54.85 → 70.05 (h 15.2) ✓ total tip 70.05 ≈ 70 m. 

Nose tip beacon: tiny cylinder at 70.1 emissive red? F9 none — skip tip light? add tiny red nav light anyway blinking? skip.

Engine glow disc at y=0.16 radius 0.62.

Nozzles positions: outer 8 at radius 1.12, angle k*PI/4, y 0.9 center, CylinderGeometry(0.3, 0.68, 1.7, 14) — openEnded false; center nozzle same y. Total radius 1.12+0.68=1.8 ≈ body radius ✓. nozzle material: color 0x3a3a40, metalness 0.85, roughness 0.35.

Flame cone base radius at y=0 down: plume mesh top at y=0.05 going down.

Placing plume: plume group at rocket group origin; mesh position y = -len/2; len changes via scale.y? If I scale a unit-height cylinder, position accordingly: geometry height 1 centered 0 → scale.y = len; position.y = -len/2. radius via scale.x/z = width. Base geometry radius: top 0.72, bottom 1.55 (unit height). 

Inner core: radius top 0.4 bottom 0.8, same len*0.92, additive brighter.

Emissive under-glow disc + point light flicker:

```
const flick = 0.75 + 0.25*Math.sin(t*39) * (0.5+0.5*Math.sin(t*57+1.3)) + (Math.random()-0.5)*0.15;
```
Use per-frame random — ok.

plumeLevel: `plumeLevel += ((thrustOn?1:0) - plumeLevel) * Math.min(1, dt*2.5)`.

flameLight.intensity = plumeLevel * (1400 + 900*Math.max(0,flick)) * clamp(1 - sim.h/650, 0.12, 1);

Also glow disc material opacity = plumeLevel*(0.75+0.25*flick).

Mach sprites: 3 sprites; each phase offset; visible = sim.h < 140 && plumeLevel > 0.5; opacity = plumeLevel * (0.5 + 0.4*sin(...)) * (1 - sim.h/140); position y = -2.2 - i*1.7; scale 1.1 - i*0.3, scaled by plume width.

Smoke tint warm near flame: skip fancy.

Cloud sprites at altitude: 6 sprites, positions: (±8000..30000, 600..1400, ±...) mostly east over ocean; scale (6000..12000, 1500..2600); opacity 0.32; drift slowly x += winddt*0.4; fog:false. Use softTex. Update in loop: move with wind 1.5 m/s, wrap.

These sprites are MeshLambert? Sprite with SpriteMaterial({map: softTex, transparent, opacity, fog: true?}) — SpriteMaterial has fog property? yes material.fog. Use fog true so distant clouds fade into haze — set fog true.

Stars sizes: sizeAttenuation false sizes 1.4 & 2.6, opacity via material.opacity (needs transparent true, depthWrite false).

Space dome opacity attribute: just material.opacity.

Now HUD markup:

```html
<div id="hud">
  <div class="title">FALCON 9 · CAPE CANAVERAL</div>
  <div class="tplus" id="hTime">T+00:00</div>
  <div class="row"><span>ALT</span><span id="hAlt">0 m</span></div>
  <div class="row"><span>VEL</span><span id="hVel">0 m/s</span></div>
  <div class="row"><span>ACC</span><span id="hAcc">2.9 m/s²</span></div>
  <div class="row"><span>TIME WARP</span><span id="hWarp">×1</span></div>
  <div class="btns">
    <button id="b1">×1</button><button id="b10">×10</button><button id="b30">×30</button>
    <button id="bPause">PAUSE</button><button id="bReset">RESET</button>
  </div>
  <div class="hint">1/2/3 warp · Space pause · R reset</div>
</div>
```
row layout: flex space-between. Build via JS string.

Update per frame: hTime textContent = 'T+'+fmt; alt: alt<1000 ? `${alt.toFixed(0)} m` : `${(alt/1000).toFixed(2)} km`; vel: `${vel.toFixed(0)} m/s`; acc: `${acc.toFixed(1)} m/s²`; warp: `×${speed}${paused?' · HOLD':''}`.

Active button toggling: compare viewerSpeed? highlight effective speed always (that's informative) — highlight effective.

Now — finalize numbers for fog near at ground 1500 far 42000: from pad, ocean horizon ~ far — hazy ✓. Ground plane extent 250 km — fades to fog before edge ✓ (edge invisible). 

Scrub placement radius: rejection sample: r = 40 + rand*1600 (within fog), angle rand; skip if x>880 (ocean). skip near pad (r<55). 650 attempts with accept.

Also scatter a few rocks? skip.

I think we're ready to write. Length concern: fine.

Double-check UnrealBloomPass constructor: `new UnrealBloomPass(new THREE.Vector2(innerWidth, innerHeight), strength, radius, threshold)`.

OutputPass: `new OutputPass()` — applies tone mapping + sRGB. When using composer with OutputPass, set renderer.toneMapping = NoToneMapping? No — OutputPass reads renderer.toneMapping settings? In three r155+, OutputPass uses renderer.toneMapping & outputColorSpace at render time. Common pattern: renderer.toneMapping = ACESFilmicToneMapping; composer with RenderPass + bloom + OutputPass → correct. ✓

Shadow on transparent driftwood? ok.

One more potential issue: `sky.material.uniforms` typed as any — accessing .value ok.

`new Sky()` — mesh; add to scene; scale 6.5e5; but frustum culling might cull it? Sky geometry box radius — camera inside; frustum culling could cull back faces? Sky sets material side BackSide? The Sky addon: BoxGeometry with shader, side: BackSide? It renders fine normally; to be safe set `sky.frustumCulled = false`. Also set `sky.renderOrder = -1`? Not needed (opaque shader, depthWrite true, covers far). Set frustumCulled false anyway. Space dome & stars frustumCulled false too.

Ground plane: MeshStandardMaterial with map; receiveShadow true.

For the "Earth curvature" hint — maybe tilt: skip.

Final check on chase camera z-offset: chase = rp + dir*(-54) + (0,4,34): at t=200s, rp=(25?, h≈?) dir=(sin0.5, cos0.5,0)=(0.48,0.88,0); chase = (rp - 54*dir) + (0,4,34) = (rp - (26, 47.4, 0)) + (0,4,34). At h=90000: chase=(x-26+?, ... fine, 34 m to the side, dist sqrt(54²+34²)=64 ≤ 100 ✓ always (dir horizontal component small). Camera looks at rp + dir*18 — rocket fills view at 64 m distance: angular size of 70 m tall rocket ~ 2*atan(35/64) ≈ 58° — bigger than fov 58/2... hmm rocket taller than frame at look target dir*18 below top — the top will be out of frame! Camera dist 64, half-height of rocket above look point: look at dir*18 (≈ center-ish since center is at dir*35). Rocket spans dir*0..dir*70; window around look-at: half-fov 29° → half-height at 64 m ≈ 35 m → covers dir*(18±35) → -17..53 → fairing top (70) out of frame. Too close. Increase chase distance: dir*(-78) + (0,6,44) → dist = sqrt(78²+44²) = 89.6 ≤ 100 ✓. half-height at 89.6 ≈ 50 m → covers -32..68 around look dir*20 → 0..70 ✓ roughly whole rocket. Good: chase dist ~90 m (within 100 m limit ✓). Look at dir*22.

At pad blend smoothstep(35,150) alt — rocket passes 150 m alt quickly.

Also chase cam y: max(chase.y, 1.8).

Ok writing now. Also remember: `renderer.setAnimationLoop` used ✓; `window resize` handler ✓.

Let me write the HUD CSS with care and the final code. I'll count on ~1050 lines. Go.