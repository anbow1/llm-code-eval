This is a huge task. Let me plan the architecture carefully.

Key components:
1. Physics: window.__rocket with reset, step(dt), state(), trail, paused.
2. Scene: Falcon-9-like rocket, launch pad, tower, lightning masts, ground, ocean, sky with atmospheric scattering (use Sky addon from three/examples), bloom via EffectComposer/UnrealBloomPass.
3. Particle system for smoke/steam clouds, engine plume with shader.
4. Camera logic: low camera at liftoff, chase cam after clearing tower, smooth interpolation.
5. UI overlay: speed buttons, mission data (T+, altitude km, velocity).
6. Keyboard 1/2/3.

Units 1 unit = 1 m. Rocket ~70m tall, 3.7m diameter. Camera near pad at 70m scale — that's fine.

The flight lasts minutes; rocket goes to space (100+ km). We need the trail points in world coordinates — but at 100 km altitude with 1 m units, the camera far plane must handle huge distances, and the scene must represent the curve of the Earth. Options: scale the Earth visually? If we keep Earth radius 6,371,000 m in world units, we can't render Earth mesh at that scale. Instead, we render sky shader with Earth curvature darkening driven by rocket altitude, and horizon "Earth limb" as a big curved surface far below? A common trick: render a giant Earth sphere with scaled radius but positioned so its apparent curvature matches. We can cheat: place a huge ground sphere with radius R but scaled down in render? That would distort geometry but visually we only need horizon curvature and color.

Simplest: The sky shader computes Earth limb darkening based on rocket altitude (h). Ground plane: at high altitude, the ground is far below; we can just let the ground plane extend 40 km and then fog/haze hides the edge. The sky shader: gradient from blue to black based on view direction and altitude. Add a "earth limb" glow: below the horizon line, darken to Earth's surface color — we can fake with a large sphere? Alternative: keep it simple — a very large sphere (radius R) representing Earth surface, but rendered with far plane ~ 7e6. Actually we can render the actual geometry: THREE.SphereGeometry(R, ...) with camera far = 7e6. Depth precision: near plane must be small (0.1) and far 7e6 — that's a big ratio; use logarithmic depth buffer or near 1. Rocket is 70m; near plane 1m? With logarithmicDepthBuffer: true, ratio issues vanish. Rendering a sphere of radius 6,371,000 centered at pad origin: at 100 km altitude, the ground is 100 km below; the sphere surface visible — fine. Camera far = 7e6+something. With logarithmic depth buffer, OK.

But the ground plane: we need flat land with ocean on the horizon. If we use a giant sphere for Earth, the "ground" is the sphere surface; we can put a detailed terrain texture on top? That's 7,371,000 m radius sphere — UV mapping across 100km patch would be fine with a spherical cap texture? Simpler approach: keep a flat ground plane of size ~200 km (200,000 units) with a procedural texture (tiling) and ocean plane beyond. At 100 km altitude looking down, a flat plane looks flat — no curvature, but the sky shader gives curvature impression; the horizon curve of the "Earth" is in the sky anyway (blue limb). The requirement says "the curve of the Earth ... seen from near the rocket". The sky's Earth-limb darkening gives that impression; also we can curve the distant ocean plane? Compromise: make ground a huge circular disc with radius 6,371,000 - but as a flat disc it won't curve.

Better: Use a real giant sphere for ground: radius R, centered at world origin (pad at surface). Attach procedural terrain texture via a large spherical cap mesh: e.g., SphereGeometry(R, 64, 16, 0, 2π, 0, thetaMax) with thetaMax = 100km/R ≈ 0.0157 rad. That cap is ~100km across, flat-ish locally, curves away — real curvature! Texture mapping: uv across the cap, procedural canvas texture repeated a few times. Ocean: separate cap slightly larger radius with blue material, or make ground texture include ocean ring? Simpler: two caps — land cap (green) radius R, ocean cap radius R+2 (slightly above land? no—ocean should be below land). Actually Florida coast: pad near coast, ocean behind. Land cap radius R covers all; ocean cap radius R - 3 (3m lower) covers a big angular sector (e.g., all directions beyond 30km) so that beyond coastline you see ocean surface below land level. Hmm, but coast is directional (ocean on one side). We can just make ocean a huge cap at radius R-5 covering the whole sphere; land cap at radius R covering a half-plane region? Caps are circular sectors, not half-planes.

Alternative simpler and robust: Ground = big sphere R with green texture; ocean = huge flat? No.

Let me think visually: At 100 km altitude looking at horizon, what matters is the sky's limb and the planet's curve line. A green/blue mottled sphere gives surface texture. Coastline realism is minor. I'll do: Earth sphere radius R with a procedural canvas texture: green scrub land with some fields, plus big blue ocean regions. Actually we can paint the texture so that in the direction of the ocean (say -Z... but the pad scene needs ocean "on the horizon behind the pad") we paint ocean. With a spherical cap and planar-ish UV mapping we can control: use a custom approach — generate a canvas 2048x2048 representing a region of ~200km x 200km centered on the pad: center = pad, paint land everywhere except a band on one side (e.g., x > some km → ocean). Map that canvas onto a flat plane 400km x 400km? Flat plane won't curve.

OK here's a cleaner solution: use a curved "ground" built from a custom geometry: a plane grid 600km wide, 600km deep, 128x128 segments, with vertices displaced to follow sphere: y = -R + sqrt(R² - r²) ≈ -r²/(2R). So at 300km edge, drop = 300000²/(2*6.371e6) ≈ 7063 m. That gives real curvature and the horizon line curves. Texture: planar UV from canvas with land/ocean painting. Ocean area: paint in canvas where |region| corresponds to ocean side; also lower ocean vertices slightly more? Ocean plane would be at y=0 plane but ground dips — ocean should be a plane at y = -5m (sea level) covering everything, and land mesh rises above it near the pad. Hmm, but then near the pad, land is at y≈0 and ocean plane at -5: land cap covers ocean too.

Simplify: 
- Sea plane: huge, y = -8, radius/dimensions 1.2e7, blue, slight roughness. It extends to horizon; with curvature of sky it reads as ocean all around. Actually if sea is flat at y=-8 and ground curves away below it, then from the pad looking out you see sea plane extending to horizon — good. From 100km altitude looking down, sea plane flat — but with sky black above and Earth-blue limb in sky shader, acceptable.
- Land: curved grid (follows sphere) with canvas texture: green scrub with a concrete-ish industrial area near pad and roads; on one side (behind pad, say -Z... let's set ocean side = +X? Choose: pad at origin; ocean toward -Z (north Atlantic behind launch complex typically east, but whatever) — we can place ocean visually by making land texture fade into sand then nothing (sea plane below shows). Land mesh must end somewhere: make land a curved grid covering only a sector, e.g., 400km x 400km centered slightly toward +Z/+X, and ocean fills the rest. But gap between land edge and camera at altitude would show void below — sea plane at y=-8 is below land at y≈0; at land edge you'd see the sea plane beneath — reads as coastline. The land mesh edges should curve down with sphere; near the pad they're at y≈0.

Hmm wait, the land mesh following sphere: at pad, y≈0; texture painted in canvas coordinates. The land mesh sector: 500km x 500km. Ocean side: texture paints ocean color for the far -Z 200km — but the land mesh would be at y≈0 floating above the sea (sea at -8). From a distance, land at y=0 with "ocean texture" painted looks like land above sea — wrong. Instead paint the coastline: land mesh texture shows green until coastline, then tan (beach) then... the mesh continues as "underwater shelf"? Simplest: paint the texture so that ocean areas are blue, and displace land mesh vertices downward in ocean region to y = -30 (below sea level), so the blue-textured mesh sits under the sea plane → coastline emerges where texture transitions and mesh crosses y=-8. Doable: vertex displacement function reads from the same procedural function? We generate canvas texture procedurally with a function landMask(u,v) → elevation. We can evaluate the same function in JS when building the grid. 

Simpler still: make the "land" texture itself contain ocean (deep blue) and set land mesh flat at y=0 in ocean regions? Then ocean appears at same level as land — from altitude looks like a flat map with no depth, but with wave normal-ish shading it can pass. Honestly, from 100km, ocean = flat blue. The main visual sea is near the pad at low altitude where perspective + fog + sea plane gives the horizon.

Decision:
- Sea plane: 2.5e7 x 2.5e7 plane at y = -6, MeshStandardMaterial blue with slight specular (roughness 0.15, metalness 0), plus fog affects it. Extend to 15,000,000 radius — within far plane 7e6? far must exceed distance to horizon ~ R. Set camera far = 8e6. Sea plane size 1.6e7.
- Land: curved grid 600km across centered at pad with elevation function: 0 near pad region within radius ~150km... but ocean direction: paint elevation = 0 everywhere on land grid except in ocean sector where it dips to -40. Texture matches. The coastline will appear where grid crosses sea level. Texture painted with matching land/ocean function (use a simple rule: ocean if worldX < -80km (i.e., toward -X beyond 80km)? Let's set ocean to the -Z side (behind pad as seen from default camera). Define in canvas: x axis = world X (east), z axis = world Z (south). Ocean where z > 60km? Wait "Atlantic Ocean on the horizon behind the pad" — camera looks from south toward north typically. Doesn't matter; choose ocean = -Z half beyond 40 km from pad, i.e., worldZ < -40000 → ocean. Also add a river/lake? no.

Elevation function e(x,z): if inOcean(x,z) return -60 + noise*10; else 0 + noise*2 (scrub). Also raise a concrete apron? The pad structures sit at origin.

Land geometry: PlaneGeometry(600000, 600000, 160, 160) rotated flat, then displace y = -R + sqrt(R² - (x²+z²)) + e(x,z). At 300km: 7071m drop. Good. UVs from canvas.

Fog: THREE.Fog or FogExp2 with haze color, but at 100km altitude fog would gray everything. Make fog density fade with altitude? We can adjust scene.fog dynamically: near pad dense haze, at altitude no fog. Also apply aerial perspective in sky shader and distance fade on materials automatically. We'll update fog per frame based on rocket altitude: fog near/far shrink... Actually simpler: keep FogExp2 with density that we scale down as altitude rises (density * 1/(1+alt/2000)). At high alt, density→0.

Sky: use three/addons/objects/Sky.js — it's a physical atmospheric scattering shader, driven by turbidity, rayleigh, sun position, and up vector. But Sky shader is ground-based (assumes observer on surface): it doesn't know altitude. We can drive it: set sky material uniforms turbidity/rayleigh based on altitude, and also we can offset the horizon: Sky shader has no altitude uniform, but we can cheat: scale sky mesh with altitude? The standard trick: sky.scale set to a huge value... Actually the Sky is a box with shader where vWorldDirection is used; altitude of observer isn't modeled. To get black sky at 100km with stars, easier to write a custom sky shader: gradient + Rayleigh-ish scattering + sun disc + Earth limb darkening + stars (procedural hash) + fade with altitude. I'll write a custom ShaderMaterial on a big sphere (radius ~ 5e6? but camera inside; sphere radius must be < far). Hmm sky sphere radius 4e6, far 8e6 OK. Or use scene.background? Shader sphere gives control and works with tone mapping. Let's write custom:

uniforms: uSunDir, uAlt (rocket altitude), uRayleigh etc.
Fragment: dir = normalize(vWorldPos - cameraPosition)? For a sky dome centered at camera... If sky sphere centered at origin and camera moves far (up to 100km), radius 4e6 — parallax negligible? 100km vs 4e6 — 2.5% — fine.

Compute:
- y = dir.y.
- Base gradient: blue near horizon (Rayleigh): mix horizonColor → zenith by pow(max(y,0), 0.5?) but modulated by altitude: at high altitude the whole sky blackens: factor = exp(-alt / 30000)? At 100km, exp(-3.3)=0.037 → nearly black. At 10km ~ 0.72 blue-ish; at 20km 0.51. Hmm but the scattering depends on viewing direction through atmosphere too; approximate: skyColor = mix(black, rayleighGradient, atmFactor) where atmFactor = exp(-alt/25000) * something + horizon thickness term: looking down through denser lower atmosphere: add horizon glow: pow(max(1-|y|,0), k) * exp(-alt/40000).
- Sun: disc + glow: d = dot(dir, sunDir); disc = smoothstep(cos(0.0001?) ...). Add warm scattering near sun at low altitude.
- Earth limb: below horizon (y<0): planet surface: color = mix(earthDark, blue limb glow): limb brightening: exp(-|y| * something * (1+ alt/ R?)). Approx: for y in [-0.05, 0]: blue glow. For y < -0.05: dark earth (but our ground mesh covers it). We can add subtle city-ish? no.
- Stars: procedural: hash on quantized direction grid; brightness = step and fade in with altitude: starVis = smoothstep(50km, 90km, alt). Multiply star intensity; also dim by sky brightness. Use 3D hash: fract(sin(dot(floor(dir*N),...))). Standard: 
  vec3 p = dir * 200.0; cell = floor; hash; star = smoothstep(0.998, 1.0, hash)? Need point-like stars: use distance to cell center: r = length(fract(p)-0.5); star = smoothstep(0.1,0.0,r) * hash-based. With twinkle? keep static.

Tone mapping ACES will affect sky; set sky material toneMapped true fine, or false to control. Use fog = false, depthWrite false, side BackSide, renderOrder -1? Ensure drawn behind: material.depthWrite = false and mesh.renderOrder = -1, and frustumCulled = false.

Sun direction: pick a low sun (late afternoon) for launch-photo look: elevation ~20°, azimuth from the east/southeast. Shadows: DirectionalLight with shadow camera sized to pad (~400m). At altitude, rocket far from shadow camera — shadows only near pad matter.

Camera: 
- Phase 1 (t < ~12s or until rocket above tower ~120m and horizontal small): low camera at e.g. (90, 4, 140) looking at rocket mid — "low camera near the pad looking up". Maybe slight orbit drift.
- Phase 2: chase camera: position = rocket position - velocityDir * 120 + up offset, smoothed; lookAt rocket + velocity lead. Keep within ~100m: distance ~ 90-130m. But at high speed (thousands of m/s), chasing means camera must move fast; that's fine—camera follows position history? If camera just lerps toward target each frame with smoothing, at high speed the rocket outruns? No—target is computed from current rocket pos; camera moves toward it; with high speed, lerp factor must be high enough to keep up. Better: camera position = rocketPos - velNorm*dist + side offset, with smoothing on direction only, not full follow: pos = lerp(prev, target, 1 - exp(-dt*k)). At v=4000 m/s and dt=1/60: target moves 66m/frame; k=5 → 1-exp(-0.083)=0.08 → moves 5m — falls behind badly. So use predictive: keep a history buffer of rocket positions; camera = position at (t - delay) where delay ~ 0.25s, i.e., camera trails the flight path by time. That gives smooth chase: pos = posAt(t - 0.3) + offset perpendicular to velocity. Since we integrate with substeps, store position history (ring buffer of {t, pos}). Interpolate. Offset: behind along velocity by ~90m and up ~20m, plus slight side for composition, with the "up" blending to a fixed frame at high altitude? Keep simple: behind-along-velocity + world up; lookAt rocket + vel*0.2. At very high altitude the direction to velocity still fine (horizontal flight). Also near max-Q maybe pitch camera slightly? Not needed.

Blend: t from 0: camera on pad until rocket clears tower (alt > 130 and pitch > small) then blend over ~5 s to chase using smoothstep. Also keep camera from going below terrain.

Also at high altitude, camera distance 100m with rocket 70m — rocket fills view; fine. Add FOV? keep 55.

Trail: line from trail points: use THREE.Line with positions buffer (preallocated, e.g., 4000 points) — but flight lasts minutes and steps: step() is called with dt*speed each frame; trail one point per step call; with speed 30, many sim-seconds per call — trail sparse at high speed. That's per spec: "one per step() call". The rendered trail should be continuous: we can also interpolate between points when rendering (draw line through points; with 4000 buffer and long flight, points spaced far apart — the line connects them, fine). Contrail visual: a white line is thin; use a ribbon? Simpler: use a Line2? That's addons LineGeometry — needs imports; fine but adds complexity. Alternative: tube rebuilt? Expensive. Use THREE.Line with additive blending, opacity ~0.5, white — plus at high altitude, the real contrail is puffy. Acceptable: draw as line with vertexColors fading older points? LineBasicMaterial supports vertexColors. Also fade near head? OK.

Additionally add a soft sprite-based contrail? The requirement: "Trail: a visible white contrail behind the rocket, drawn from the trail points." So a line is fine. Maybe fat line via Line2 for visibility. I'll use Line2/LineGeometry from addons — imports: 'three/addons/lines/Line2.js', LineMaterial, LineGeometry. LineMaterial needs resolution uniform update on resize. linewidth in pixels. That gives a nice visible contrail. Let's do it — moderate complexity, big payoff.

Engine plume: shader-based cone/sprite at nozzles: a mesh (cone or custom) with additive shader: core white-yellow → orange → transparent, flicker with time, length scales with altitude (thinner air → longer plume): length = base * (1 + alt/8000). Plus point light at plume (flickering) lighting pad and rocket. Bloom pass will make core glow. Mach diamonds: a few bright spots along plume — could do in shader: stripes along length. Plume geometry: use a cylinder/cone with open shader where alpha by fresnel-ish? Simpler: sprite-based: several billboards along axis with radial gradient texture (canvas) additive; core sprite very bright (bloom picks up). Use a few Sprites with canvas radial textures, additive blending, depthWrite false. Scale by altitude. Plus a small bright sphere at nozzle for bloom.

Smoke/steam clouds: particle system of soft sprites: spawn at flame trench exit during first ~40s: large white billowing clouds rolling sideways. Implement Points? Sprites individually = many draw calls. Use THREE.Points with PointsMaterial + map (soft circle canvas texture), size attenuation, transparent, depthWrite false. But per-particle size/alpha needs ShaderMaterial or use PointsMaterial with vertexColors for alpha fade (color darkening = fade with additive? we want normal blending white smoke; alpha per particle needs custom shader). Write a small ShaderMaterial for points: attributes: position, size, alpha, seed. Update positions on CPU each frame (few thousand particles fine). Behavior: particles spawn along trench axis, get outward horizontal velocity (away from trench both directions), drag, slight rise as they cool, expand size, fade alpha. Lifetime ~20-30s. Spawn rate high initially. Also continue small smoke during whole burn from plume? The pad clouds mostly first 30-40s.

Also ground roll: clouds sliding along ground — give them y ~ 2-6m with slight bounce.

Rocket model: build from cylinders/cones/spheres:
- Stage 1: cylinder r=1.85, h≈41m white.
- Interstage: darker band (black-ish gray) ~7m.
- Stage 2: white cylinder ~13m.
- Fairing: cone + hemisphere? Falcon 9: fairing ~ 13m tall, diameter 5.2? Actually F9 fairing diameter 5.2m vs body 3.7. For simplicity keep 3.7 everywhere with ogive nose ~ 12m. Total ~70m: S1 41 + interstage 6 + S2 12 + fairing 11 ≈ 70. 
- Engine section: base with 9 nozzles? At this scale (1.85 radius), 9 nozzles of 0.5m radius fit in 3x3 minus corners. Do 9 small cone nozzles dark metal, or a single engine bell ring look. Do 9: positions in circle r=1.1 and center.
- Markings: canvas texture on white body: "U.S. FLAGS" — draw US flag + "SPACEX"-like lettering (avoid trademark? fine, generic "FALCON 9"? The prompt says markings: a flag and lettering). Draw on canvas: white base, flag, black lettering "FALCON 9", small logo. Texture wraps cylinder: draw flag on one area, text repeated? Keep text on one side, flag on another.
- Landing legs: folded — skip or add small details (grid fins: small dark boxes near top of stage 1). Add 4 grid fins (thin boxes) and 4 legs (thin boxes folded against body). Nice detail.

Materials: MeshStandardMaterial white (roughness 0.4, metalness 0.1), engine section dark, nozzles metallic.

Launch tower: lattice structure: build with BoxGeometry columns + cross beams via InstancedMesh or merged? Simple: 4 corner columns (boxes), horizontal beams every 6m, diagonal braces via thin boxes rotated — use a function to add beam between two points (cylinder or box oriented). Lattice tower ~ 80m tall, 12x12m, gray/red? Cape Canaveral pads: lightning towers are red/white? The service structure is gray. Use gray steel with some red parts. Also a crane arm? Keep: tower with hammerhead crane arm at top, and a "white room" arm toward rocket. Lightning masts: 3 tall lattice masts (~30m) around pad corners, thin, with tip. Use same lattice function.

Flame trench: concrete pad: box structure with a hole? Represent: large concrete slab (rounded box) 120x120, with a central trench: two angled walls forming a slot under the rocket; smoke emerges from the slot sides. Model: two angled concrete boxes forming V, plus the hold-down deck. Simple: pad base slab + trench walls (two long boxes angled) + side walls of flame duct extending out both directions (open ends where smoke exits). 

Ground details: roads: dark strips on land texture; low buildings: a few boxes with white/gray near pad; water tower? scrub vegetation: instanced small bushes (icosahedron blobs, dark green) scattered via InstancedMesh ~2000, plus grass texture on land canvas. Keep draw calls low: InstancedMesh for bushes, buildings as few meshes.

Ocean: plane with standard material; add subtle normal? Without textures, use MeshStandardMaterial with roughness 0.25, color #1a4a6e, and maybe onBeforeCompile noise? Skip; fog + sun spec is enough. Maybe add slight emissive? no.

Bloom: EffectComposer + RenderPass + UnrealBloomPass + OutputPass. Imports from addons. With ACES tone mapping: OutputPass applies tone mapping? In newer three, OutputPass does tone mapping + sRGB. Set renderer.toneMapping = ACESFilmic; composer with OutputPass handles. Bloom strength ~0.6, radius 0.4, threshold 0.85.

Physics integration: fixed substep h ≤ 0.02: in step(dt): while remaining>0: h=min(0.02, remaining); integrate. State: position vector (x horizontal, y alt). Use simple Euler or RK2? Spec: vertical & horizontal acceleration from thrust component and gravity; integrate fixed substep. Use semi-implicit Euler (velocity then position) — fine.

Pitch: piecewise: 0 until t=10; then grows to ~0.5 rad at 150s, never decreases; after 150s continue slowly to maybe 0.78? "reaching about 0.5 rad at 150 s, and it never decreases" — after 150 keep at 0.5? It says pitch is angle of thrust from vertical. For gravity turn to orbit you'd go to 90°, but spec caps ~0.5. Keep: pitch(t) = 0 for t<10; smooth ramp to 0.5 by 150 (use smoothstep-ish), then continue slowly growing to 0.65 by 300? "never decreases" — any growth OK. I'll grow gently to 0.75 by 400s to look like turning. Hmm but thrust direction changes; horizontal accel = T sin(pitch)/m, vertical = T cos(pitch)/m - g. With T=1.3 m0 g0 initially, TWR 1.3.

Throttle: T = min(1.3*m0*g0? , 3*m*g0) — "Thrust: T = 1.3 * m0 * g0 (thrust-to-weight 1.3 at liftoff), limited to 3 * m * g0 (throttle)". So T = min(1.3*m0*g0, 3*m*g0). Since m ≤ m0, 3mg ≥ 1.3m0g always → T constant = 1.3*m0*g0 during burn. After burn: T=0.

Mass: m = m0 - (m0-dry)*(t/200) during burn.

Burn 200s: with T=1.3*550000*9.81 ≈ 7.0e6 N. Propellant 330000kg over 200s → 1650 kg/s. Delta-v rough: with gravity turn... Let's sanity check alt at burnout: average TWR ~ (1.3*550 vs avg mass 385) → avg accel net ~ (T/385000 - g) = (1.3*550000*9.81/385000) - 9.81 = (7.0e6/385000=18.2) - 9.81 ≈ 8.4 m/s² but with pitch component vertical less. Roughly v ≈ 8*200 ≈ 1500 m/s at burnout, alt ~ 15-20 km. Then ballistics: v~1600 m/s vertical-ish → rises another ~ v²/2g ≈ 130 km if straight up... With pitch 0.5, vertical component cos(0.5)=0.88 → v_y≈1300 → h_max ≈ +85km. Total ~100km. Nice—reaches Karman line. Flight time: ballistic to apogee ~ 100km: t ≈ v_y/g ≈ 130s more → total ~ 5.5 min. At speed 30, ~11 s of viewing. Good.

Also "acc (net vertical acceleration)" in state.

Rocket cannot go below pad: clamp y ≥ 0.

Trail: push rocket world position each step() call (not substep).

Camera far plane: 8e6. Logarithmic depth buffer to avoid z-fighting at these scales. Use renderer logarithmicDepthBuffer: true. That has some perf cost but fine. Alternatively near=0.5 far=8e6 ratio 1.6e7 — without log depth, precision poor at close range. Use log depth.

Sky dome radius 4e6 with log depth fine.

Fog: FogExp2(color 0xcfd8e0, density 0.00008?) At 500m distance: exp(-(0.00008*500)²)? FogExp2: factor = exp(-(d*density)²)? Actually FogExp2: f = exp(-(density*d)^2). d=1km: 0.08 → f=0.99 — too weak. Want haze at few km: density 0.0012: d=2km → (2.4)² → f=0.003 — too strong. density 0.0004: d=3km → (1.2)²=1.44 → f=0.24; d=10km → 16 → ~0. Good: density 0.00045, scale by 1/(1+alt/3000) dynamically.

HUD: div overlay: T+ time (mm:ss.s), altitude km, velocity m/s (and km/h?), speed indicator, buttons ×1 ×10 ×30, and a "physics paused" note? Space to pause? Spec: paused boolean; render loop doesn't step when paused. Add Space toggles pause maybe. Keep buttons + keys.

Also add launch pad extras: sound? no.

Now the code structure per requirements:
- Single state object `S` (or several consts). Blocks with comment dividers:
  1. Imports.
  2. Constants + state object + helpers.
  3. Renderer/Scene/Camera/Composer.
  4. Lights.
  5. Textures (canvas) & materials & geometries (centralized).
  6. Builders: sky, ground, sea, pad, tower, masts, rocket, plume, smoke, trail, buildings, bushes.
  7. Physics object window.__rocket.
  8. Camera controller.
  9. UI overlay + input.
  10. Animation loop (setAnimationLoop) with clock delta.
  11. Resize handler.
  12. init() call at bottom; requestAnimationFrame? setAnimationLoop covers.

Careful with TDZ: define everything before use; only call init at bottom.

Let me now write the physics carefully.

```ts
const G0 = 9.81, RE = 6371000, M0 = 550000, MDRY = 220000, BURN = 200;
const T_REF = 1.3 * M0 * G0;
```

State: t, x (horizontal distance from pad along pitch plane), y (altitude), vx, vy, m, pitch, burned flag.

Pitch function: 
```
function pitchAt(t){ if(t<10) return 0; const u=Math.min(1,(t-10)/140); const s=u*u*(3-2*u); let p=0.5*s; if(t>150){ p = 0.5 + 0.25*Math.min(1,(t-150)/250);} return p; }
```
Never decreases ✓.

step(dt): accumulate; substeps h=0.02:
```
while(dt>0){ const h=Math.min(0.02,dt); sub(h); t+=h; dt-=h; }
```
sub(h): 
```
const p = pitchAt(t);
const m = t<BURN ? M0-(M0-MDRY)*(t/BURN) : MDRY;
const burning = t<BURN;
const T = burning ? Math.min(T_REF, 3*m*G0) : 0;
const g = G0*Math.pow(RE/(RE+y),2);
const ax = T*Math.sin(p)/m;
const ay = T*Math.cos(p)/m - g;
vx+=ax*h; vy+=ay*h;
x+=vx*h; y+=vy*h;
if(y<0){y=0; if(vy<0) vy=0;}
```
Store acc = ay (net vertical acceleration) — compute current.

state(): {t, alt:y, vel: hypot(vx,vy)? or speed along? "vel (m/s)" probably magnitude; also "speed" separately — maybe vel = vertical? Hmm: state(): { t, alt, vel, acc, pitch, speed }. Maybe vel = horizontal? I'll define vel = total speed magnitude and speed = same? Redundant. Perhaps vel = velocity magnitude, speed = also... To be safe: vel = Math.hypot(vx,vy), speed = vel too? Weird. Maybe vel = vertical velocity? I'll provide: vel: magnitude of velocity; speed: same value (they asked both; give speed = vel). Hmm. Alternatively vel could be horizontal+vertical combined... I'll set vel = Math.hypot(vx,vy) and speed = vel. Both present, no harm.

Trail: array of {x,y,z}: world position of rocket base? Use rocket center (nose?) Use rocket group position (its base at pad origin offset). Rocket position: rocket sits at pad center; as it flies, x horizontal along pitch direction. World pos: (x, y + something, 0). Trail points: rocket position + maybe 35m up (center). I'll store rocket base position; render line from rocket center: add offset when building geometry (add 35 to y). Simpler: store center: {x, y: y+35, z:0}.

Reset: t=0,x=0,y=0,vx=vy=0, trail.length=0 (keep array object), paused=false, speedChoice=null.

Speed: internal currentSpeed = t<10 ? 1 : 10; if user chose, use choice. state().speed returns current. Keys 1/2/3 and buttons set choice (1→x1, 2→x10, 3→x30). reset() clears.

Render loop: if !paused: step(min(delta,1/30)*speed).

Now visuals per frame:
- rocketGroup.position.set(x, y, 0); rotation.z = -pitch (pitch toward +X; tilt about Z axis negative). Rocket climbs along +X when pitched. Camera chase accordingly.
- plume scale with altitude; flicker.
- smoke update.
- trail line update: set positions from trail array (cap 3000; shift when full — LineGeometry.setPositions each frame with full array could be heavy at 3000 points; fine).
- sky uniforms uAlt = y.
- fog density update.
- camera update.
- HUD update.

Plume design (detailed): 
Group at nozzle exit (bottom of rocket). Components:
1. Core sprite: bright white-yellow, scale ~ (10, 14) flickering, additive.
2. Mid sprite: orange, larger.
3. Outer sprite: faint orange-red, largest, very transparent.
4. Mach diamonds: 4 small bright sprites spaced along axis, additive, scale pulsing — visible at low altitude.
5. PointLight: color 0xffa040, intensity flicker 2-5 (with distance 400, decay 2), positioned slightly below rocket.
6. Optionally a cone mesh with additive shader for volumetric feel: I'll add a cone with ShaderMaterial: alpha = (1-vUv.y)^2 * core brightness, color mix white→orange→transparent, additive, depthWrite false, open cone (radius grows downward). Length L = 25 * (1 + alt/6000) capped ~ 60. Radius = 4 + L*0.12. This gives the "plume grows longer and wider as air thins". Flicker via uniform time.

Smoke particle system: 
- capacity 1500 points.
- attributes: position (3), aSize, aAlpha, aSeed? We'll update CPU-side each frame: arrays for pos, vel, life, maxLife, size.
- spawn: during t in [0, 45] (strong first 15s): rate ~ 120/s scaled... but step may advance many sim-seconds per frame at high speed; spawn count based on sim time delta: spawnAccumulator += simDt * rate. Rate: 200/s early. Each spawn: position at trench exits: trench along X axis? Let's orient trench along the rocket's... flame trench usually along the flame deflector direction; smoke rolls both ways. Place trench along Z axis (perpendicular to ascent plane X) so smoke doesn't obscure the view plane? Real: smoke rolls out sideways. Put trench along Z (into/out of screen from default camera at +Z? camera at +Z looking -Z... hmm camera at (90,4,140) looking at rocket: view direction mostly -Z and up. Trench along X would shoot smoke toward/away camera. Choose trench along Z so smoke rolls toward and away from camera — visible rolling toward camera is dramatic. But smoke toward camera may occlude. Real launches: dramatic. I'll put trench along X (the ascent plane) but exits are 60m each side; smoke rolls along ground past the pad — from camera at (90,4,140) looking up, ground smoke visible. OK trench along X.

Hmm wait: rocket ascends along +X when pitched; the tower is next to rocket; flame trench under rocket along... fine, X axis.

- Particle update: vel: initial outward (±X) 8-20 m/s, slight up 1-3; drag: vel *= exp(-0.35*dt); buoyancy: vy += 0.6*dt after t>10s age; size grows: size = base*(1+age*0.15); alpha: fade in 0.5s, out over life (life 18-30s). y clamp ≥ 1.5. Color: white-gray, slight variation via vertex color? Use uniform color with alpha; maybe two-tone: steam white early, gray smoke later — can lerp color attribute. Add aColor attribute, lerp white→gray by age.

- Texture: canvas radial gradient soft blob with noise (draw several blurred circles). Use as map in ShaderMaterial: gl_PointSize = aSize * (300/ -mvPosition.z); texture2D * vColor.

Points frustumCulled = false.

Also continuous engine smoke at high altitude? The contrail line covers that.

Clouds in sky? "pale hazy sky" — add a few billboard cloud sprites near horizon? Optional; skip or add subtle high cirrus via sky shader noise. Skip.

Buildings: low buildings around: 6-10 boxes with light gray/white, dark windows via texture? Simple colors + slight emissive none. Roads: dark planes on ground (y=0.05) forming a rectangle around pad; painted into land texture instead — better: draw roads in the canvas texture. Also draw a big concrete apron rectangle near center in texture, and the pad itself is 3D.

Land canvas texture 1024²: fill green (#3f6b34 varied with noise patches), add scrub noise (random darker/lighter dots), roads: gray lines, runway-ish strip, buildings as light rectangles, coastline: ocean region painted sandy then deep blue gradient; also draw beach. The canvas maps to land mesh 600km — features scale: 1024px/600km → 1px≈586m; roads 3px wide ≈ 1.7km — too wide but fine visually. Actually maybe land mesh 400km and canvas 2048. Let's do land size 500km, canvas 2048, ocean where z < -60km (world). Also a lake? no.

Wait — land mesh is curved (y displacement up to -7km at edges) and 500km across; near pad it's flat. The pad structures at origin unaffected. Ocean side: z<-60km: mesh dips to -60 → below sea plane (-6) → sea visible. Coastline where e crosses -6: around z ≈ -70km. Good.

But hold on: the curved land with texture: UV mapping planar (u = (x/size)+0.5). Texture painted in same world mapping: canvas x → world x, canvas y → world z. I'll write a height function h(x,z) used both for geometry displacement and... the texture is 2D; the ocean region just painted. The coastline in texture must match where h crosses sea level: paint ocean where z < -coast0 with wavy boundary using noise. Ensure h(x,z) uses same noise function for boundary so they match: define coast(z) = -60km + 8km*noise1(z*...)... Simpler: define oceanMask(x,z) = (z < -60000 + 6000*Math.sin(x*0.00005)+...). Use identical function in JS for geometry: if oceanMask: e = -70 + 5*noise; else e = 1.5*noise. And in canvas painting: for each pixel compute world z,x and mask. 2048² = 4M pixels with sin — fine one-time.

Actually simpler: precompute a Float32Array grid of e over the mesh, and for texture use ImageData loop with same mask function. OK.

Bushes: InstancedMesh of low-poly icosahedron, color variation via instanceColor, ~1500, scattered where land & not near pad/roads (random with rejection: dist from origin > 150m, z > -50km, also skip where |x|>... fine). Scale 2-6m. Dark green variations. At 100km altitude invisible — fine.

Buildings: ~8 boxes near roads: white/gray, 10-30m. A radar dome? sphere on box — cute. Add small.

Lightning masts: 3 lattice towers 25m tall, thin (1.5m square), at pad corners (±50m). Red-white? Cape's pads have white/red? Use light gray with red top. Build via lattice builder.

Launch tower: at x = -8m (behind rocket, since rocket goes +X), 10x10m cross section, 85m tall, gray; with:
- 4 corner columns (0.8m boxes), beams every 5m on 4 sides, diagonal braces alternating — that's a lot of boxes: 85/5=17 levels × (4 beams + 4 diagonals) = 136 boxes + columns. Use InstancedMesh? Or merge into one geometry via BufferGeometryUtils.mergeGeometries — import from addons. Simpler: create one InstancedMesh of unit box with per-instance matrix — efficient and easy. I'll write helper `latticeToInstances(list)` pushing matrices. One InstancedMesh for all lattice steel (tower + masts), count computed after building list. 

- Crane: hammerhead arm at top extending +X over rocket: box.
- Umbilical arm: small box from tower toward rocket at h=60m.
- Tower base: concrete box.

Also hold-down/deck: dark box under rocket.

Flame trench: two angled concrete walls under rocket forming a slot 4m wide along X, from y=0 up? Real flame trench is a channel in the pad: rocket sits above it; flames go down into trench and out the ends. Model: pad slab top at y=2 (rocket base at y=2? rocket stands on hold-down deck ~2m). Trench: two walls angled outward from y=0 to y=2, extending ±60m in X, with outer end caps. Plus smoke spawns at the outer ends at ground level. Visually: from low camera you'll see smoke pouring out from under the pad edges. Also add dark heat-stained texture on trench? Keep concrete.

Hmm, but the rocket engine plume points down into the trench — with rocket at y=2, plume length ~25m will be hidden inside pad mostly at liftoff; the glow though: add a glow sprite at trench exits? The flickering point light at rocket base will light trench walls and smoke — good. Also add a bright glow sprite at each trench exit during burn (light escaping). Nice touch: two additive sprites at (±60, 1, 0).

Camera details:
- initial: pos (95, 5, 150), lookAt (0, 40, 0). Slight handheld drift: add tiny sin motion.
- When t>12 (or rocket alt>140): blend to chase over 6s: chasePos computed from history.
- History: array of {t, x, y} push each frame (after step). Camera uses time-delayed: find pos at t-0.35s via binary search/linear scan (array small, keep last ~600s? at 60fps 1h = 216k entries — cap by storing every frame but drop old beyond needed: keep array, shift when length>4000? We need t-0.35 only → keep last ~1200 entries (20s). Use ring or just shift occasionally. Simpler: store every frame; to find t-0.35, scan from end backwards (few frames). Cap: if length>6000, splice(0, 3000). fine.

Chase offset: behind along -velDir * 95m, plus up 15m, plus right*8m for composition. lookAt: rocket pos + velDir*30 (lead) → rocket appears slightly below center? Actually lookAt rocket center + a bit up. Let's lookAt rocketCenter + velDir*40 so rocket sits lower-third. Smooth camera position with lerp factor 1-exp(-dt*8) toward computed chase pos (which itself is smooth because history is smooth).

At very high altitude (alt > 60km), maybe increase distance to 120 and FOV fine.

Also ensure camera doesn't clip into ground: y = max(y, 3).

Sun: direction from azimuth SE, elevation 18°: sunDir = normalize( (cos(el)*cos(az), sin(el), cos(el)*sin(az)) ). DirectionalLight position = sunDir * 1000 (relative to pad; shadow camera ortho 300m). Since rocket leaves, light stays — fine, shadows matter near pad. Also HemisphereLight for ambient sky bounce: sky blue / ground green-ish, intensity 0.5. Plus ambient small.

Shadow: renderer.shadowMap.enabled = true; type PCFSoft. Sun light castShadow, shadow.mapSize 2048, camera bounds ±250, near 100 far 2500. Rocket, tower, masts cast; ground/pad receive.

Tone mapping ACESFilmic, exposure 1.0-1.15.

Bloom: threshold 0.8, strength 0.55, radius 0.5. With log depth + bloom fine.

OutputPass import: 'three/addons/postprocessing/OutputPass.js'.

Star visibility in sky shader with uAlt uniform.

Sky shader sketch:

```glsl
varying vec3 vDir;
uniform vec3 uSunDir; uniform float uAlt; uniform float uTime;
// hash for stars
float hash13(vec3 p){ p=fract(p*0.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
void main(){
  vec3 dir = normalize(vDir);
  float y = dir.y;
  float alt = uAlt;
  // atmosphere thickness factor
  float atm = exp(-alt/28000.0);           // column air
  float sunD = dot(dir, uSunDir);
  // Rayleigh-ish blue
  float ray = pow(max(y,0.0), 0.55);
  vec3 zenith = vec3(0.10,0.28,0.62);
  vec3 horizonC = vec3(0.62,0.74,0.86);
  vec3 sky = mix(horizonC, zenith, ray);
  // sun scattering warm near sun at low alt
  float sunAmount = pow(max(sunD,0.0), 8.0);
  sky += vec3(1.0,0.75,0.45)*sunAmount*0.35*atm;
  // sun disc
  float disc = smoothstep(0.9993,0.9997,sunD);
  sky += vec3(1.0,0.95,0.85)*disc* (2.0+ 3.0*atm);
  // horizon haze band
  float hz = pow(1.0-abs(y), 12.0);
  sky += vec3(0.75,0.8,0.85)*hz*0.6*min(atm*3.0,1.0);
  // earth limb glow below horizon
  float limb = smoothstep(0.06,-0.01,y)*smoothstep(-0.12,-0.02,y); // band near 0 below
  ...
```

Let me define: below horizon (y<0): planet: dark blue-green with limb brightening near y=0: 
```
float below = smoothstep(0.0, -0.001, y); // 1 below
float limbGlow = exp(-max(-y,0.0)*90.0); // bright near horizon
vec3 planet = mix(vec3(0.05,0.08,0.12), vec3(0.35,0.55,0.75), limbGlow*(0.4+0.6*atm));
sky = mix(sky, planet, below);
```
But our ground mesh covers below-horizon mostly; still good for over-ocean view from altitude where ground mesh ends (500km) — beyond that you see the planet shader → looks like Earth curvature. 

Stars:
```
float starVis = smoothstep(45000.0, 90000.0, alt);
if(starVis>0.0){
  vec3 sp = dir*220.0;
  vec3 cell = floor(sp);
  float h = hash13(cell);
  vec3 c = fract(sp)-0.5;
  float d = length(c - (vec3(hash13(cell+7.0),hash13(cell+13.0),hash13(cell+19.0))-0.5)*0.8);
  float star = smoothstep(0.12,0.02,d) * step(0.92, h);
  // brightness varies
  sky += vec3(star) * starVis * (0.6+0.8*hash13(cell+3.0));
}
```
Star points sized ~0.12/220 rad ≈ tiny — good. Multiply by (1-atm*0.5) so they dim near horizon? fine.

Final: apply slight exposure? tone mapping handles.

vDir: world position of vertex - cameraPosition? For a sky sphere centered at origin with camera near origin (max 100km off), using local position normalized is fine: vDir = position (object space, sphere centered at origin). But camera at 100km up looking down: dir from camera to vertex ≈ vertex dir — ok. Set mesh.frustumCulled=false, and maybe parent sky to camera? Simpler: keep at origin, radius 4.5e6, far 8e6.

Hmm: far 8e6 with log depth — ok.

Also the "curve of the Earth ... seen from near the rocket": ground mesh curvature gives it.

Contrail Line2: positions from trail (world). LineMaterial color 0xffffff, transparent, opacity 0.55, linewidth 3 (pixels), worldUnits false. alphaToCoverage? With bloom, keep subtle. Also fade old? LineMaterial supports vertexColors: use colors attribute fading from head white to tail transparent-ish gray. Update each frame: setPositions(array) and setColors. LineGeometry.setPositions creates new attributes each call — at 3000 points × 60fps = allocations; acceptable? Might cause GC churn. Cap trail render points: decimate to max 1500 points. We'll rebuild each frame — ok for this scale.

Alternative simpler: THREE.Line with LineBasicMaterial linewidth ignored (1px) — too thin. Use Line2. Import { Line2 } from 'three/addons/lines/Line2.js'; LineGeometry, LineMaterial.

Note: Line2 with log depth? Should work.

Smoke texture canvas: 128px, radial gradient white→transparent, plus a few offset blobs for irregularity.

Plume shader cone: geometry CylinderGeometry(rTop=1.2, rBottom=1, h=1, open) scaled per frame? Better: unit cone scaled: mesh.scale.set(radius, length, radius), positioned so top at nozzle. Shader uses uv.y (0 bottom,1 top): alpha = pow(uv.y, 1.5) * (core near top brighter): color = mix(orange, white, pow(uv.y,3)*coreBoost). Additive, transparent, depthWrite false, side DoubleSide? FrontSide with fresnel-ish fade: alpha *= pow(abs(dot(normal, viewDir)),?) — for a cone viewed side-on, center should be brighter: use fresnel inverse: alpha *= 1 - abs(dot(normalize(vNormal), normalize(vViewDir)))? That makes edges transparent, center bright — good volumetric fake.

Flicker: uniform uTime; alpha *= 0.85+0.3*noise(sin(time*40)+...). Use uFlick = 0.8+0.25*sin(t*37)+0.1*sin(t*61).

Mach diamonds: 3 sprites at distances along axis below nozzle: positions updated per frame along -Y (before rotation, plume points down; rocket group rotated by pitch — plume group is child of rocket so it follows automatically). Yes! Make plume a child of rocketGroup: then it inherits rotation. Sprites as children of rocket group: sprites always face camera — as children with local positions along -Y axis. Scale in local units. Good.

But sprite scale: Sprite.scale in world units; child of rotated group fine.

PointLight as child of rocket at nozzle: lights pad and rocket; intensity flicker; distance 500, decay 1.8. At altitude, lights nothing — fine, but keep cheap.

Engine glow sprite at nozzle exit: bright (bloom).

Also during first seconds, the whole scene lit by plume light — nice.

HUD: absolutely-positioned div, monospace, small, top-left; buttons bottom-left? "small overlay" top-left; speed buttons bottom center. Keys 1/2/3. Also show "T+ 00:00.0 | ALT 0.0 km | VEL 0 m/s | ×10". Update every frame (cheap text).

Pause: Space toggles rocket.paused. Also button? Keep Space + note.

Reset: R key resets? Add button "Reset". Nice.

Now — code size is large but fine. Let me be careful about three.js version: 0.160.0, addons path 'three/addons/...'. Use importmap:

```html
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}
</script>
```

Wait — "No external assets (no textures, models, fonts or network requests)." But importmap to CDN is required by the system prompt (import three from CDN). The "no network" refers to assets; the module imports are allowed per system prompt. OK.

OutputPass in 0.160 exists. Line2 exists.

Now write everything carefully with TS strict. Types: use `any` where needed but keep clean.

Potential strict issues: 
- `renderer.setAnimationLoop` callback.
- Unused vars — TS noUnusedLocals? tsconfig strict doesn't include noUnusedLocals by default; "tsc --strict" only strict flag. Fine.

Let me define the single state object `S` containing sim + view handles:

```ts
const S = {
  // sim
  t:0, x:0, y:0, vx:0, vy:0,
  trail: [] as {x:number;y:number;z:number}[],
  paused:false, userSpeed:0, // 0 = auto
  // three
  renderer:null as THREE.WebGLRenderer|null, scene:null as THREE.Scene|null, camera:null as THREE.PerspectiveCamera|null,
  ...
};
```

But the spec wants window.__rocket with methods — I'll create object literal with closures.

Helpers: makeCanvasTexture(fn, w,h), lattice beam matrix, etc.

Order of code blocks (top-down, define before use; only init() at bottom):

1. imports
2. constants & state & small helpers (clamp, lerp, smoothstep, rand with seed)
3. renderer/scene/camera/composer creation (inside init? The spec: "Renderer/Scene/Camera/Controls" block — but also "keep only empty-shell placeholders at the top, and defer real initialization to the bottom". I'll create them at top-level in order (they don't depend on DOM ready since script is module at end of body? Module scripts execute after parsing; document.body exists). Creating renderer at module top-level and appending to document.body is fine. But to satisfy "defer real initialization to the very bottom", I'll wrap creation in functions and call init() at bottom. Hmm, the fixed block order suggests top-level blocks. I'll do top-level const creation in the specified order (renderer, scene, camera...), then builders as function declarations, then init assembly calls at bottom, then animate. Function declarations hoist; top-level consts execute in order — no TDZ issues as long as builders are called after definitions. I'll structure:

- Block A: imports, constants, state object S, helper functions.
- Block B: renderer, scene, camera, composer, controls(none), clock — top-level consts.
- Block C: lights (top-level, added to scene).
- Block D: canvas textures + materials + shared geometries (top-level consts).
- Block E: builder function declarations (sky, ground, sea, pad, tower, masts, buildings, bushes, rocket, plume, smoke, trail, stars handled in sky).
- Block F: call builders, assemble scene (top-level calls after declarations — but function declarations hoist so fine; still, place calls after all declarations for clarity).
- Block G: physics: window.__rocket = {...}.
- Block H: camera controller functions + HUD/input setup.
- Block I: resize handler.
- Block J: animate function + setAnimationLoop.
- Bottom: initial calls (reset, first render), __ready flag after first frame.

Since function declarations hoist, top-level calls in F can appear before E textually? No — keep textual order anyway.

Now details of each builder.

Sky:
```ts
const skyGeo = new THREE.SphereGeometry(4.5e6, 32, 24);
const skyMat = new THREE.ShaderMaterial({...side:BackSide, depthWrite:false, fog:false});
const sky = new THREE.Mesh(skyGeo, skyMat); sky.frustumCulled=false; sky.renderOrder=-10;
```
Uniforms: uSunDir, uAlt, uTime.

Ground land mesh: build BufferGeometry manually:
```ts
function buildLand(){
  const size=500000, seg=180;
  const geo=new THREE.PlaneGeometry(size,size,seg,seg);
  geo.rotateX(-Math.PI/2);
  const pos=geo.attributes.position;
  for(i...){ const x=pos.getX(i), z=pos.getZ(i); pos.setY(i, landHeight(x,z)); }
  geo.computeVertexNormals();
  // uv already planar 0..1
}
function landHeight(x,z){
  const r2=x*x+z*z;
  const curve = -r2/(2*RE); // approx drop
  const ocean = oceanMask(x,z);
  const n = noise2(x*0.00008, z*0.00008)*3 + noise2(x*0.0003,z*0.0003)*0.8;
  if(ocean) return -75 + n*4 + curve;
  return 2.0 + n + curve; // land slightly above sea
}
```
Wait: land at 2m above sea near pad — pad sits on it, fine. But curve term at 250km: -250000²/(2*6.371e6)= -4896m. OK.

oceanMask(x,z): ocean toward -Z beyond coast: 
```
function oceanMask(x,z){ const boundary = -60000 + 9000*Math.sin(x*0.000021+1.7) + 5000*Math.sin(x*0.000053+0.4); return z < boundary; }
```
Use same in texture painting.

Land texture canvas 2048: for each pixel: world x = (u-0.5)*size, z=(v-0.5)*size. Paint:
- if ocean: depth-based blue: shallow near coast (#2a6f8e) to deep (#0d3a5c); add slight noise.
- else land: base green #4a7a3a with noise patches (scrub), some tan patches; roads: if near road lines (define 2-3 straight roads in world coords: e.g., road along z=20000 from x=-100km..100km width 12m → 1px≈244m (2048/500000) → 12m=0.05px — invisible. Roads won't show at this texture resolution. Instead draw roads as separate 3D meshes (dark planes) — visible near pad. Buildings 3D too. Texture just provides scrub/terrain variation + beach/ocean. Good — simpler.

So land canvas: noise-based greens + beach band near coast + underwater gradient. 1024 resolution enough (pixel ≈ 488m; scrub blotches ~ few px). Use value noise: implement small pseudo-random smooth noise: sum of sines with irrational freqs — fine.

Also add subtle agricultural patch grid? skip.

Sea: PlaneGeometry(1.6e7, 1.6e7) at y=-6, MeshStandardMaterial({color:0x14405f, roughness:0.35, metalness:0.05}). receiveShadow false. Maybe add slight emissive 0x02111f? no.

Actually ocean side is -Z; sea plane covers everything — under land too (land rises above). Fine.

Pad: 
- concrete apron: BoxGeometry(140, 2, 140) top at y=2 → position y=1. Material concrete canvas texture (procedural: gray with noise + stains + expansion joints lines). receiveShadow.
- flame trench: walls: two boxes 130 long (X), 30 wide (Z)? No—trench runs along X under rocket: walls are angled plates along X on both Z sides? Flame goes down and out along X; trench is a channel along X with side walls in Z. Walls: box(130, 6, 1.5) at z=±2.5, tilted slightly. Plus deflector: angled plate under rocket. Plus outer end walls at x=±65 (box 1.5,6,8). Smoke spawns at (±66, 1.5, 0) rolling outward ±X... wait smoke rolls out of trench ends along X. Yes.

Hmm, but I said trench along X earlier — consistent.

- hold-down deck: dark box 12x1.5x12 under rocket at y≈2.5.

Tower (at x=-10): lattice 12x12, height 84:
```
function addLatticeBox(list, cx,cy,cz, w,d,h, step){ columns at corners: vertical beams; horizontal rings every step; diagonals on 4 faces alternating. }
```
Each beam: unit box scaled (len, thickness, thickness) oriented via quaternion from (0,1,0) to dir. Collect Matrix4 list → InstancedMesh.

Crane: at top: vertical then horizontal arm toward +X length 20, with cable? keep boxes.

Umbilical arm: box from tower face to rocket at y=55: length 12.

Also a smaller water tower? skip.

Lightning masts: 3 at (±55, 0, ±55) choose ( -55, -55 ), (55,-55), (-55,55)? Place 4 masts at corners of 110m square, height 30, lattice 2x2. Red-white top? Make whole mast light gray, tip small sphere red. Add to lattice list + tip spheres separate meshes (4 small spheres, red material).

Buildings: at (150, 0, 80) etc: boxes with white material + dark roof; a few. Roads: dark planes: from apron to +X and -Z: PlaneGeometry rotated, y=0.15, color 0x2c2f33. With white dashed line? skip dashes; maybe thin lighter center line via second plane. OK add simple.

Bushes: InstancedMesh(IcosahedronGeometry(1,0), mat, N=1200): random pos: rejection sampling: r in [160, 240000], angle any but avoid ocean (z > boundary+2000), avoid roads? fine. scale 1.5-5, y = landHeight+scale*0.3. instanceColor greens.

Wait: bushes at 240km — pointless but harmless; limit to 30km for perf of matrix computation (fine anyway). Use r in [160, 25000].

Rocket build (group, base at y=0 of group; we'll position group at y=2? Let's set group origin at rocket base (nozzle bottom). Pad deck top y=2 → group.position.y = 2 initially; sim y is altitude above pad? State alt: rocket on pad at alt 0. World y = alt + 2. Trail stores world. Camera etc fine. Actually simpler: treat sim y as world height above ground (pad top included? "cannot go below the pad" — alt 0 = on pad). I'll add PAD_H=2 offset in group placement: group.position.y = S.y + 2. Trail point: (x, y+2+35, 0) center of rocket.

Rocket parts (local Y up, base 0):
- engines: 9 nozzle cones: ConeGeometry(0.55, 1.8, 12, 1, true) dark metal, positioned pointing down: rotateX(PI) so apex down? Engine bell: use CylinderGeometry(rTop=0.28, rBottom=0.62, h=1.8, open) — bell shape. Position y=0.9, ring radius 1.15 (8) + center 1.
- engine skirt: cylinder r=1.85 h=2.5 dark gray at y=1.25+1.8? Let's lay out:
  - nozzles: y 0..1.8
  - skirt/base: cylinder r1.85 h2.2, y 1.1..3.3? Overlap fine: y center 2.2? Let me define stack:
    - base plate y=0.2
    - nozzle bells: center y=1.1 (h1.8 → 0.2..2.0)
    - stage1 body: from y=2.0 to y=43 (h=41): cylinder r1.85.
    - interstage: y=43..49 (h=6): darker (#20242a) with black/white? F9 interstage is black. Add white/black stripes? Keep dark gray with panel lines via texture? Use canvas texture for interstage: dark with white markings. Simple dark.
    - stage2: y=49..61 (h=12): white.
    - fairing: y=61..71: cone-ish ogive: use LatheGeometry for ogive profile from r1.85 at base to 0 at 10m. Or CylinderGeometry(rTop=0.01) cone + hemisphere. Lathe: points: (1.85,0),(1.85,2),(1.7,5),(1.2,8),(0.5,9.6),(0.01,10.4). Nice ogive.
  - grid fins: 4 thin boxes (1.6 x 0.1 x 1.2) at y=40, radius 1.9, rotated to sides, dark.
  - legs: 4 thin boxes folded: at y=3, angled slightly outward, dark.
- Materials: whiteMat (MeshStandardMaterial color 0xf2f4f6, roughness 0.35, metalness 0.15), darkMat, metalMat (nozzles: 0x8a8f96, metalness 0.9, roughness 0.35).
- Body texture: canvas 1024x256: white bg, flag + "FALCON 9" text + flag; apply to stage1 & stage2 cylinders (same texture ok; cylinders wrap: texture repeats around). Draw: left third: US flag; center: black text "FALCON 9"; right: small flag + logo circle. Since cylinder UV wraps once, text will appear once around — good. Also add subtle panel lines & flag on interstage? skip.

Text on canvas: ctx.font='bold 90px sans-serif' — system font, no network. OK ("no fonts from network" — system fonts fine).

Flag drawing: simple: blue canton + stripes.

Plume (child of rocket group at y=0):
- cone mesh: CylinderGeometry(1.0, 2.2, 1, 24, 1, true) — top radius small (at nozzle) bottom wide; pivot at top: translate geometry y -0.5 so top at 0. scale.y = length, scale.x/z = radius. Shader material with uniforms uTime, uLen? Use uv-based alpha; length encoded in uv — good since geometry uv fixed.
  Shader:
  ```
  varying vec2 vUv; varying vec3 vNormal; varying vec3 vView;
  vertex: vUv=uv; vNormal = normalMatrix*normal; vView = -(modelViewMatrix*position).xyz;
  fragment: 
    float axial = vUv.y; // 1 at top(nozzle), 0 at bottom? CylinderGeometry uv.y: 0 at bottom? uv.y goes 0 bottom to 1 top. Our top is nozzle.
    float core = pow(axial, 2.0);
    vec3 col = mix(vec3(1.0,0.45,0.1), vec3(1.0,0.95,0.8), core);
    float fres = abs(dot(normalize(vNormal), normalize(vView)));
    float a = core * fres * uIntensity;
    a *= 0.85 + 0.15*sin(uTime*47.0 + vUv.y*20.0);
    gl_FragColor = vec4(col*a*2.0, a);
  ```
  Additive blending.
- core sprites: 2 sprites (white-hot, orange) at y=-2, scale flicker.
- mach diamonds: 4 sprites small bright at y=-(4+i*4), scale 1.5, additive, opacity by altitude (visible low alt).
- glow sprite at nozzle: scale 6.
- point light at y=-3.

Plume length: L = 18 * (1 + alt/5000) clamp 10..70; radius = 3.2 + L*0.10. When not burning (t>200): hide plume group (or near-zero intensity).

Smoke system: as planned. Also spawn "launch smoke" only while t<50. Rate: 260/s first 8s, then 120/s until 25s, taper to 40/s by 45s. Particle cap 1600; if full, recycle oldest.

Particle fields (Float32Arrays): pos(3N), vel(3N), life(N), maxLife(N), size0(N), alpha(N), col(3N). Attributes: position, aAlpha, aSize, aColor. Shader:
```
gl_PointSize = aSize * (280.0 / -mvPosition.z);
frag: vec4 tex = texture2D(uMap, gl_PointCoord); gl_FragColor = vec4(vColor, tex.a * vAlpha);
```
NormalBlending, depthWrite false, transparent.

Update per frame with dt (real dt, but sim moves faster; use real dt for visuals — smoke should follow sim time though: at speed 30, sim 30x; smoke spawned per sim second but should live sim seconds... Use sim dt for particle aging: pass simDt = min(delta,1/30)*speed (same as step). If paused, no update. Good: particles age in sim time → at high speed they age fast (correct!). Spawn count = rate * simDt.

Trail (Line2): maxPoints 2400; each frame: if trail.length>1: decimate: take every k-th so ≤2400, always include last. positions Float32Array: x, y+? trail stored already world incl. offset. setColors: head white → tail (0.6 gray). needsUpdate.

Also add a subtle second trail? no.

Camera controller:

```ts
const camState = { mode:'pad'|'chase', blend:0, history:[] as {t:number,x:number,y:number}[], prevPos:new THREE.Vector3(), init:false };
function updateCamera(dt){
  const rocket = ...;
  // push history
  hist.push({t:S.t, x:S.x, y:S.y});
  trim...
  let targetPos = new THREE.Vector3();
  const rocketPos = new THREE.Vector3(S.x, S.y+2+35, 0);
  if (S.t < 12){ // pad cam
     targetPos.set(95 + Math.sin(S.t*0.1)*3, 5, 150 + Math.cos(S.t*0.07)*3);
     lookAt(0, 45, 0);
  } else {
     // chase: delayed position
     const tt = Math.max(0, S.t - 0.35);
     const hp = historyAt(tt); // {x,y}
     // velocity dir
     const spd = Math.hypot(S.vx,S.vy);
     let dir = spd>1 ? {x:S.vx/spd, y:S.vy/spd} : {x:0,y:1};
     // smooth dir with stored
     ...
     targetPos.set(S.x - dir.x*95, Math.max(S.y+2+35 - dir.y*95 + 18, 4), 12);
     lookAt rocket center + dir*50
  }
  // smooth
  camera.position.lerp(targetPos, 1-Math.exp(-dt* (pad? 1.5 : 6)));
  ...
}
```
Hmm z=12 for chase keeps camera in plane of flight (z=0 plane) — but then view is edge-on; add slight z offset 15 for depth. Also camera should stay a bit off-axis: z = 18.

historyAt: linear scan from end.

Blend between pad cam and chase: when S.t between 10 and 16, lerp the two target positions by smoothstep((t-10)/6). Simpler: compute both targets, mix factor m=smoothstep(10,16,t). Then smooth-lerp camera to mixed target. 

lookAt smoothing: keep a smoothed lookTarget vector lerped similarly; camera.lookAt(smoothed).

Also camera should not go below ground: y>=3.

At alt > 50km, chase distance 95m with rocket 70m — rocket fills frame; maybe increase distance with altitude: dist = 95 + alt*0.0004 (at 100km → 135m). ok.

FOV: 55.

HUD update: 
```
T+ format mm:ss.d
ALT: (y/1000).toFixed(1) km
VEL: Math.hypot(vx,vy).toFixed(0) m/s
SPD ×n
```

Input: keydown 1/2/3/R/Space. Buttons: three buttons + reset + pause. Style: dark translucent, monospace.

Resize: camera aspect, renderer.setSize, composer.setSize, bloom resolution, LineMaterial resolution.

Ready flag: after first rendered frame: window.__ready = true.

Expose: window.__rocket, __scene, __camera, __renderer.

Now, potential perf: smoke 1600 points CPU update — fine. Land geometry 180² = 32k verts — fine.

Shadow: only near-pad objects cast: rocket, tower, masts, buildings. Ground/pad receive. At altitude rocket outside shadow camera — shadow camera bounds ±250 around origin; rocket at 100km: no shadow — fine (nothing to cast onto).

But directional light shadow camera follows? It's fixed at origin area. OK.

One more: "flickering light from the plume that lights the pad and the rocket" — point light child of rocket at nozzle: when rocket high, lights only rocket itself (close) — fine.

Also add subtle engine glow reflection on ground: the point light handles.

Bloom threshold: with ACES, sky sun disc may bloom slightly — nice.

Let me also handle "the rocket cannot go below the pad": clamp in physics.

Edge: step() called with dt possibly 0 → fine.

state().acc: net vertical acceleration at current state: recompute: T*cos(pitch)/m - g. Store last computed ay during step; before any step, compute from initial.

Now the pitch "after 10s it starts to grow... reaching about 0.5 rad at 150s, never decreases": my function: smoothstep 10→150 to 0.5, then +0.0004*(t-150) capped +0.25. Fine.

Let me now also double check the ascent numbers to ensure it reaches ~space and flight lasts minutes:

T = 7.0065e6 N. m0=550e3 → initial a = T/m - g = 12.74-9.81=2.93? Wait T/m0 = 1.3*g0 = 12.75; minus g → 2.94 m/s² net initially?? TWR 1.3 → net 0.3g = 2.94. Hmm that's low but real F9 ~1.2-1.3 initially... Real F9 has TWR ~1.2? Actually Falcon 9 thrust 7.6e6 N ×9? No: 9 Merlin × 845kN ≈ 7.6e6 N, mass 550t → TWR 1.4. Net accel 0.4g. OK.

At t=10: m=550-165=485? propellant flow 1650kg/s → m(10)=533.5t? wait 330000/200=1650 kg/s → 10s: 16500kg → m=533.5t. avg net accel over 0-10: T/m from 12.75 to 13.13 → ~0.32g → v≈31 m/s, alt≈155m. Tower 84m+rocket 70 = clears around t≈13-15s. Good.

Burnout t=200: m=220t. T/m=31.8 → a=22 m/s² minus g... but pitch reduces vertical. Rough v: integrate roughly: a_net_avg vertical ~ maybe 12 m/s² avg → v≈2000+ m/s, alt ~ 18-22km. Then coast with pitch 0.5: vy = v*cos... it will apogee around 90-120km. Total time ~ 300-360s. At ×30 → ~11s. 

But wait — horizontal velocity builds; "alt" is altitude above pad (y). With pitch 0.5 rad, horizontal speed significant; y still increases since thrust cos component > g until T/m < g/cos... T/m at end 31.8 >> g. Fine, y keeps rising to burnout and beyond ballistically.

Apogee: vy at burnout ≈ ∫... let me not over-analyze; even if it reaches 60-150km, sky shader handles. If it falls back, y clamps ≥0 — rocket lands on pad lol. Whatever, acceptable.

Actually let me make sure it doesn't fall back within the sim horizon — if it does, that's "realistic". Fine.

Now write the sky shader fully, carefully.

Also "atmospheric scattering in the sky (e.g. the Sky addon or your own shader)" — custom shader OK.

Let me write the code now. I'll be methodical. Also remember: NO ad-hoc `new` inside functions for materials/geometries? The instruction: "instantiate all materials/geometries once in a dedicated block before the generation logic and reuse them; no ad-hoc new inside functions". Strictly, builders create geometries... The spirit: centralize shared assets. I'll create a `GEO` and `MAT` and `TEX` block with all shared materials/geometries/textures, and builders only assemble meshes from them (some one-off geometries like land/rocket lathe are created in their builder — acceptable; to comply more, I can pre-create them in the GEO block too. I'll pre-create the notable shared ones (unit box for lattice instancing, bush geometry, sprite textures, materials) in the dedicated block, and allow builder-local geometry for unique parts (land, rocket lathe) — I'll define those in the GEO block as well where feasible. To be safe, I'll create ALL geometries/materials in the dedicated block, and builders just use them. Rocket lathe geometry: create in GEO block. Land geometry needs displacement — create geometry in GEO block, displace in builder. OK.

Let me enumerate GEO:
- unitBox (1,1,1) for lattice instancing
- padSlab: Box(150,2,150)
- trenchWall: Box(140,7,2)
- trenchEnd: Box(2,7,12)
- deflector: Box(10,1,14) rotated
- deck: Box(14,1.6,14)
- mastTip: Sphere(0.5,8,8)
- building boxes: a few sizes — use unitBox scaled per mesh (scaling a shared unit box is fine, reuse).
- bush: Icosahedron(1,1)
- road: Plane(1,1) scaled
- land: Plane(500000,500000,180,180) rotated
- sea: Plane(1.6e7,1.6e7)
- sky: Sphere(4.5e6, 32, 20)
- rocket parts: body1 Cylinder(1.85,1.85,41,24), inter Cylinder(1.86,1.86,6,24), stage2 Cylinder(1.85,1.85,12,24), fairing Lathe(points), nozzle Cylinder(0.3,0.65,1.9,12,1,true), skirt Cylinder(1.85,1.85,2.4,24), fin Box(1.7,0.12,1.3), leg Box(0.35,5.5,0.35)
- plume cone: Cylinder(1.0,2.4,1,20,1,true) translated
- glow sphere small for nozzle: Sphere(0.9, 12, 12)
- smoke points: BufferGeometry with attributes (capacity N)
- trail line: LineGeometry

MAT:
- concrete (map: concreteTex)
- concreteDark
- steel (lattice): color 0x9aa0a6, metalness 0.6, roughness 0.5
- steelRed
- white rocket, dark, metal, fairingWhite
- land (map landTex, roughness 1)
- sea
- buildingWhite, buildingDark
- bush (vertexColors? instanceColor) — MeshStandardMaterial with color white and instanceColor
- road
- plume ShaderMaterial
- smoke ShaderMaterial
- sky ShaderMaterial
- trail LineMaterial

TEX:
- concreteTex (canvas 512)
- landTex (canvas 1024)
- bodyTex (canvas 1024x256)
- interstageTex? use plain dark.
- smokeTex (canvas 128)
- glowTex (radial) for sprites

Sprite materials: SpriteMaterial(map glowTex, color, blending additive, depthWrite false). Create a few.

OK. Also note sprites as children of rocket: SpriteMaterial sizeAttenuation default true.

Now the lattice builder:

```ts
const latticeMatrices: THREE.Matrix4[] = [];
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _up = new THREE.Vector3(0,1,0), _dir = new THREE.Vector3(), _mid = new THREE.Vector3(), _sc = new THREE.Vector3();
function beam(x1,y1,z1, x2,y2,z2, thick){
  _dir.set(x2-x1, y2-y1, z2-z1);
  const len = _dir.length(); _dir.normalize();
  _q.setFromUnitVectors(_up, _dir);
  _mid.set((x1+x2)/2,(y1+y2)/2,(z1+z2)/2);
  _sc.set(thick, len, thick);
  _m.compose(_mid,_q,_sc);
  latticeMatrices.push(_m.clone());
}
```
Then tower: 
```
function latticeTower(cx, cz, w, d, h, step, thick){
  corners: (±w/2, ±d/2)
  for each corner: beam vertical from 0 to h (maybe segmented every step for instancing? single box scaled len=h fine).
  for y=step; y<=h; y+=step: ring: 4 beams around at height y.
  diagonals: for each face, between y and y+step: beam from cornerA(y) to cornerB(y+step), alternate direction.
}
```
Then InstancedMesh(unitBox, steelMat, matrices.length), set matrices, castShadow true.

Crane: beams: vertical from h to h+6 at tower corner? Hammerhead: horizontal beam from tower top toward +X: beam(towerX+? ...). Just add beams: vertical mast at (cx, h..h+8), horizontal jib beam(cx, h+8, cx+22? ...). Use beam() with thick 0.8. Also a counter-jib back. Plus cable: thin beam down from jib end: beam(x1,y1,z1, x1, y1-12, z1, 0.08).

Umbilical arm: beam from tower face (cx+w/2, 55, cz) to rocket ( -1.5? rocket at x=0, tower at x=-10: arm from (-4,55,0) to (-1.9,55,0) ) thick 0.5. Plus small white room box.

Masts: latticeTower at 4 corners (±60,±60), w=d=2.2, h=32, step=4, thick=0.35. Tips: sphere at top + maybe pointy: add beam diagonal to tip point.

All lattice beams → one InstancedMesh (count = matrices.length). Compute before creating mesh. 

Now smoke spawn positions: trench exits at (±70, 1.5, 0) with initial velocity (±(6..16), 1..3, rand z ±3). Also some spawn inside trench rising? The big clouds roll out. Also during first 3 seconds, huge amount: maybe also spawn along trench top. Fine.

Smoke color: start (0.95,0.95,0.93) → age→ (0.55,0.55,0.58)? Steam is white; smoke gray. Mix by sim age and also by "burn" phase. Keep simple: color = mix(white, gray, age/maxLife*0.7).

Alpha: a = smoothstep in 0.4s, out: (1 - age/maxLife)^1.2 * 0.55.

Size: base 6-14m growing ×(1+age*0.12) up to ×4.

Point size formula: gl_PointSize = aSize * uScale / -mv.z where uScale = height/2 / tan(fov/2)? Use uScale = drawingBufferHeight * 0.5 / tan(fov*0.5). Update on resize: ~ h/ (2*tan(27.5°)) ≈ h*0.96. I'll pass uPixelRatio? Standard: pointSize = size * ( scale / -mvPosition.z ), scale = canvasHeight * 0.5 * projectionMatrix[5]? Use uniform uScale = renderer.domElement.height * 0.5 * camera.projectionMatrix.elements[5]... that includes projection; then gl_PointSize = aSize * uScale / -mv.z. Update uScale on resize. Good.

Cap gl_PointSize? GPUs cap at ~ 1024+; near camera smoke size 40m at 50m → huge — fine, clamp in shader to e.g. 2048? Leave.

Trail Line2: 
```
trailLine = new Line2(new LineGeometry(), trailMat);
trailLine.frustumCulled = false;
```
Update: if points ≥2: decimate: const stride = Math.max(1, Math.floor(n/2000)); build arrays; geo.setPositions(flat); geo.setColors(colors). LineMaterial({color:0xffffff, vertexColors:true, transparent:true, opacity:0.6, linewidth:2.5, dashed:false, depthWrite:false? keep true}). worldUnits false default → linewidth in pixels.

Note: LineMaterial needs `resolution` set: mat.resolution.set(w,h).

Also alpha fade with vertexColors can't do alpha per vertex in LineMaterial? It supports vertexColors (rgb) only. Use color darkening + additive? Additive white on black space looks like contrail; over bright sky additive may overexpose. Use normal blending with opacity 0.5 and colors from white to sky-ish gray. Good enough.

Now the camera history: store every frame {t,x,y}. trim: while(hist.length>2 && hist[1].t < S.t-30) hist.shift(); — keeps ~30s.

historyAt(tt): scan from end while hist[i].t>tt decrement; clamp.

Chase direction smoothing: keep camState.dir = {x,y} lerped toward instantaneous.

Also when speed high, history spacing per frame bigger but delayed lookup fine.

Pad camera: position (95,5,150) looking at (0,45,0) — rocket 70m tall at origin; distance ~180m; FOV 55 → rocket subtends ~ 70/180 rad ≈ 22° — good with tower.

Actually to "look up at liftoff" more: camera (70, 3, 110), lookAt (0, 40, 0).

Chase: behind velocity: at liftoff velocity is vertical → camera below rocket looking up — dramatic! pos = rocket - dir*95 + up... dir=(0,1): cam at y = rocketY-95+18 — at alt 150m cam at 73m — looking up at rocket. Nice. Then as pitch grows, camera swings behind. 

But wait: at t=12s, alt≈200m, vy≈40m/s: cam y ≈ 200+2+35-95+18 ≈ 160 — fine above ground.

Look target: rocket center + dir*40 → rocket below center of frame, seeing plume and ground/coast ahead. Good.

Also add slight camera roll? no.

One more consideration: the render loop calls step(min(delta,1/30)*speed) — and camera history push after step. Also smoke update with same simDt. Also plume flicker uses sim time S.t.

Bloom + OutputPass: 
```
composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene,camera));
bloom = new UnrealBloomPass(new THREE.Vector2(w,h), 0.55, 0.5, 0.85);
composer.addPass(bloom);
composer.addPass(new OutputPass());
```
renderer.toneMapping = ACESFilmicToneMapping; outputColorSpace default sRGB. With OutputPass, tone mapping applied there. Set renderer.toneMapping — OutputPass reads renderer settings. Yes.

Now HUD HTML: create via JS (document.body.appendChild) since page has no other HTML. Style inline.

Let me write the final code. I'll aim for completeness and correctness over brevity. Watch TS strict: type everything loosely where needed.

Potential pitfalls:
- LineGeometry.setColors expects array of rgb (3 comps per point). Yes.
- UnrealBloomPass with log depth — fine.
- Sprite as child of rocket group with additive blending and depthTest true — plume behind rocket body occluded correctly.
- The plume cone: open-ended cylinder, DoubleSide, additive.

- Sky sphere radius 4.5e6 vs far 8e6 ✓. Ground land 500km, sea 1.6e7/2=8e6 > far! Sea plane extends beyond far plane → clipped at horizon? PlaneGeometry 1.6e7 wide → half 8e6; corners at 1.13e7 > far 8e6 → corners clipped, but plane is mostly within; edges beyond far get clipped — could show a hard edge line where plane ends before far plane? No: clipping is per-fragment depth; fragments beyond far are clipped → the sea would visibly end at distance where depth>far — a straight line possibly visible. Make sea 1.2e7 (half 6e6, corners 8.5e6 still >8e6). Hmm corners: for a plane, the far corner distance = sqrt(2)*half = 0.707*size. For size 1.2e7: corners 8.5e6 > 8e6. Make far 1e7 and sea size 1.2e7 → corners 8.49e6 < 1e7 ✓. Land corners: 250km*1.414=353km fine. Sky sphere 4.5e6 < far ✓. Camera far = 1e7. Log depth helps.

Actually also consider: at 100km altitude, distance to horizon ≈ sqrt(2*R*h) = sqrt(2*6.371e6*1e5)= sqrt(1.274e12)= 1.13e6 m. So sea needs to extend ~1.2e6 from rocket — 1.2e7 plane centered at origin covers ✓ (and rocket up to 100km from origin, still within).

- Fog on sea/land: FogExp2 affects standard materials — at high altitude we reduce density to ~0.

- The land mesh with MeshStandardMaterial and vertex displacement — normals computed.

- shadow: land receiveShadow true; pad receive.

Let me also add subtle cloud sprites in sky? skip.

Water tower / lightning mast red: fine.

Now, the "speed" logic:
```
let speed = S.t < 10 ? 1 : 10;
if (S.userSpeed) speed = S.userSpeed;
state().speed = speed;
```
reset: userSpeed=0.

Keys: Digit1 → 1, Digit2 → 10, Digit3 → 30. Buttons same. Also show active button highlight.

Pause: Space → S.paused toggle; HUD shows "PAUSED".

Reset key R → rocket.reset() + also clear camera history & smoke? rocket.reset clears trail; also reset S.t etc. I'll implement resetAll(): rocket.reset(); clear smoke particles; camera history reset; plume visible true.

Note: trail "keep the same array object" — trail.length=0.

step(dt): also handle dt≤0 → return.

Also push trail point per step() call — including multiple step calls per frame (only one per frame in loop). OK.

Now write HUD:

```html
<div id="hud">T+ 00:00.0 · ALT 0.0 km · VEL 0 m/s · ×10</div>
<div id="btns"> [×1][×10][×30] [⏸][↺] </div>
```
Style: position fixed, z-index, font monospace, background rgba(0,0,0,0.35), color #dfe8ff, padding, border-radius.

Also a title? small "FALCON-9 LAUNCH — CAPE CANAVERAL" maybe. Keep minimal.

Now, writing all the code. Also remember comment dividers between blocks.

Let me draft the sky shader string carefully (GLSL ES 1.0):

```
uniform vec3 uSunDir;
uniform float uAlt;
varying vec3 vDir;

float hash13(vec3 p){
  p = fract(p * 0.1031);
  p += dot(p, p.zyx + 31.32);
  return fract((p.x + p.y) * p.z);
}
vec3 hash33(vec3 p){
  p = fract(p * vec3(0.1031, 0.1030, 0.0973));
  p += dot(p, p.yxz + 33.33);
  return fract((p.xxy + p.yxx) * p.zyx);
}
void main(){
  vec3 dir = normalize(vDir);
  float y = dir.y;
  float alt = uAlt;
  float atm = exp(-alt / 26000.0);          // total air remaining
  float sunD = dot(dir, uSunDir);

  // Rayleigh gradient
  float up = max(y, 0.0);
  vec3 zen = vec3(0.055, 0.19, 0.52);
  vec3 hor = vec3(0.65, 0.76, 0.88);
  vec3 col = mix(hor, zen, pow(up, 0.5));

  // forward scattering near sun
  float fwd = pow(max(sunD, 0.0), 6.0);
  col += vec3(0.95, 0.72, 0.42) * fwd * 0.35 * atm;

  // sun disc
  float disc = smoothstep(0.99935, 0.99965, sunD);
  col += vec3(1.3, 1.15, 0.95) * disc * (1.5 + 4.0 * atm);

  // horizon haze
  float hz = pow(1.0 - abs(y), 14.0);
  col += vec3(0.72, 0.78, 0.85) * hz * 0.55 * min(atm * 4.0, 1.0);

  // earth body + limb glow (below horizon)
  float below = smoothstep(0.002, -0.004, y);
  float limb = exp(-max(-y, 0.0) * 70.0);
  vec3 planet = mix(vec3(0.03, 0.05, 0.08), vec3(0.30, 0.48, 0.68), limb * (0.25 + 0.75 * atm));
  col = mix(col, planet, below);

  // stars
  float starVis = smoothstep(40000.0, 85000.0, alt);
  if (starVis > 0.001) {
    vec3 g = dir * 180.0;
    vec3 id = floor(g);
    float h = hash13(id);
    vec3 f = fract(g) - 0.5 - (hash33(id) - 0.5) * 0.75;
    float d = length(f);
    float star = smoothstep(0.16, 0.03, d) * step(0.90, h);
    float tw = 0.6 + 0.7 * hash13(id + 11.1);
    col += vec3(0.9, 0.95, 1.0) * star * tw * starVis * 1.6;
  }
  gl_FragColor = vec4(col, 1.0);
}
```

vertex:
```
varying vec3 vDir;
void main(){ vDir = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }
```

Note: sky sphere at origin; camera moves up to 100km — direction from camera ≈ normalize(vDir - cameraPosition)? For correctness use world position minus cameraPosition: vWorld = (modelMatrix*vec4(position,1)).xyz; dir = vWorld - cameraPosition. Do that.

Star cell size: dir*180 → cells ~0.56° — stars ~10px at 1080p? dir*180: full sphere 4π → cells 180³≈5.8M, step(0.9,h) → 10% have stars... too dense? star = smoothstep * step(0.9,h) → 10% of cells have a star at center offset — that's a lot but each tiny. Maybe step(0.97). Use 0.965. Also multiply by (1 - atm*0.3) to dim near horizon? skip.

At alt 100km: atm=exp(-3.85)=0.021 → sky nearly black except sun disc (disc*(1.5+0.08)) still bright ✓, stars full ✓. At 10km: atm=0.68 → blue ✓. At 0: full blue ✓. 

But wait: at high altitude looking DOWN at Earth (y<0), planet color dark — but our ground mesh covers it near horizon; far below beyond ground edge you see planet shader — dark blue-black curvature. Good.

Also add faint blue "Earthshine" band? fine as is.

Now the smoke shader:

```
uniform sampler2D uMap; uniform float uScale;
attribute float aSize; attribute float aAlpha; attribute vec3 aColor;
varying float vA; varying vec3 vC;
void main(){
  vA=aAlpha; vC=aColor;
  vec4 mv = modelViewMatrix * vec4(position,1.0);
  gl_PointSize = aSize * uScale / max(1.0,-mv.z);
  gl_Position = projectionMatrix * mv;
}
frag:
uniform sampler2D uMap;
varying float vA; varying vec3 vC;
void main(){
  vec4 t = texture2D(uMap, gl_PointCoord);
  gl_FragColor = vec4(vC, t.a * vA);
  if (gl_FragColor.a < 0.003) discard;
}
```

Plume shader as drafted.

Now physics object:

```ts
window.__rocket = {
  trail: S.trail,
  paused: false,
  reset(){...},
  step(dt){...},
  state(){...}
};
```
Spec order: reset, step, state, trail, paused — object literal order doesn't matter.

state() returns fresh object each call (fine).

Now assemble everything. Also expose __rocket before first frame.

Camera: PerspectiveCamera(55, aspect, 0.5, 1e7). Log depth.

Renderer: antialias true, powerPreference high-performance. setPixelRatio(min(devicePixelRatio,2)). shadowMap enabled PCFSoft. toneMapping ACES, exposure 1.05.

Lights:
- sun: DirectionalLight(0xfff2e0, 3.0) position sunDir*3000, castShadow, shadow.camera left/right/top/bottom ±260, near 500 far 6000, mapSize 2048, bias -0.0005, normalBias 2.
- hemi: HemisphereLight(0xbdd4ee, 0x4a5a3a, 0.55).
- ambient maybe not needed with hemi.
- plume light created in rocket builder.

Sun direction: elevation 16°, azimuth: from southeast: sunDir = (cos(el)*cos(az), sin(el), cos(el)*sin(az)) with az measured... choose az = -35° from +X? Let's place sun toward east-southeast: dir pointing FROM sun TO scene is -sunDir for light position; light.position = sunDir*3000 where sunDir points from origin toward sun. Choose sunDir = normalize( (0.75, 0.30, 0.55) )? That puts sun east(+X) and south(+Z) — camera at +Z sees sun to the left-behind? Camera at (95,5,150) looking -Z-ish: sun at +X+Z behind camera-right — launch photos often backlit/side-lit. Choose sunDir = normalize(0.8, 0.28, 0.45): light from +X (the direction rocket travels!) — rocket lit from front as it ascends toward camera view? Camera chases behind → sees rocket's sunlit side. 

Sky uSunDir same vector.

Now buildings/roads placement: roads: one along Z at x=120 (from z=-40000 to z=40000?) too long; just segments near pad: road A: plane 800x14 at (140, 0.1, 0) rotated? Let me place: road from pad east: center (300,0.08,0) size (500,14) along X; road north-south at x=520: center (520,0.08,300) size (14,700). Building clusters near (250..400, z 60..160): 5 boxes sizes ~ (30,8,20) etc, white/gray. A big white building (VAB-like!) at (700, 0, -250): huge 100x60x80? VAB is at KSC; Cape Canaveral nearby — a VAB-ish big box adds recognizability: box 90x50x70 white with gray stripes? Keep simple big light box + smaller.

Bushes avoid roads/buildings roughly: rejection if |z|<20 && x>80? whatever, random with min dist from structures list.

I'll keep structures list of {x,z,r} to avoid.

Time to write it all. Also remember: `renderer.setAnimationLoop(loop)`; clock = new THREE.Clock(); delta = clock.getDelta().

First frame: after composer.render() first time → window.__ready = true.

Also handle `document.body.appendChild(renderer.domElement)`.

Edge: `new UnrealBloomPass(new THREE.Vector2(innerWidth, innerHeight), 0.55, 0.45, 0.85)`.

Let me also double-check Line2 import path: 'three/addons/lines/Line2.js', 'three/addons/lines/LineMaterial.js', 'three/addons/lines/LineGeometry.js'. Yes.

OutputPass: 'three/addons/postprocessing/OutputPass.js'. EffectComposer, RenderPass, UnrealBloomPass.

Now write physics step with substeps and store acc:

```ts
function accel(t:number, x:number, y:number, vx:number, vy:number){
  const p = pitchAt(t);
  const m = massAt(t);
  const T = t < BURN ? Math.min(T_REF, 3*m*G0) : 0;
  const g = G0 * (RE/(RE+y))**2;
  return {ax: T*Math.sin(p)/m, ay: T*Math.cos(p)/m - g, T, m, g, p};
}
```
Compute pow with Math.pow.

state(): compute current via accel(S.t, ...) for acc; vel = hypot; speed = vel.

Hmm "acc (net vertical acceleration)" — ay. ✓.

Now the loop:

```ts
function loop(){
  const dt = Math.min(clock.getDelta(), 0.1);
  if (!S.paused){
    const speed = currentSpeed();
    const simDt = Math.min(dt, 1/30) * speed;
    if (simDt > 0){
      S._smokeDt = simDt;
      rocket.step(simDt); // also pushes trail
      updateSmoke(simDt);
      updatePlume();
    }
  }
  updateCamera(dt);
  updateSkyFog();
  updateTrail();
  updateHUD();
  composer.render();
  if (!S.ready){ S.ready=true; (window as any).__ready = true; }
}
```

Note: step pushes trail point each call ✓.

updatePlume: visible = burning (t<BURN); length = 16*(1+alt/4500) clamp [0,70]; radius=3+L*0.09; flicker uniform uTime = S.t; point light intensity = burning ? (120 + 60*sin(t*43)+40*sin(t*97)) : 0 — with physically correct lights in 0.160, PointLight intensity in candela-ish; renderer.useLegacyLights default false in 0.160 → intensity means candela; for a light 100m away need intensity ~ thousands? PointLight with decay 2: illuminance = I/d². At d=30m, I=120 → 0.13 — too dim. Use intensity ~ 20000? Let's set intensity 30000 flicker ±10000, distance 600, decay 1.6. Hmm decay must be 2 for physical; can set decay 1.5. I'll tune: intensity 40000, decay 1.8, distance 800. At 30m: 40000/30^1.8 ≈ 40000/455 ≈ 88 — plenty bright. OK.

Also sun 3.0 with physical lights: DirectionalLight intensity 3 ≈ fine.

Smoke update: iterate capacity; alive if life>0. Spawn: acc += rate*simDt; while acc>1 spawn.

Also update geometry attributes needsUpdate.

Perf: 1600 iterations/frame trivial.

updateTrail: build from S.trail.

HUD: cache element refs.

Camera: as designed. Let me write updateCamera carefully:

```ts
const cam = {
  hist: [] as {t:number;x:number;y:number}[],
  look: new THREE.Vector3(0,40,0),
  dir: {x:0,y:1},
  posInit:false,
};
function updateCamera(dt:number){
  cam.hist.push({t:S.t, x:S.x, y:S.y});
  while (cam.hist.length>2 && cam.hist[1].t < S.t-40) cam.hist.shift();
  const rc = new THREE.Vector3(S.x, S.y+2+35, 0);
  // pad target
  const padT = new THREE.Vector3(88+Math.sin(S.t*0.13)*2.5, 4.5, 138+Math.cos(S.t*0.09)*2.5);
  const padL = new THREE.Vector3(0, 42, 0);
  // chase target
  const tt = Math.max(0, S.t-0.35);
  const h = histAt(tt);
  const spd = Math.hypot(S.vx,S.vy);
  let dx=0, dy=1;
  if (spd>2){ dx=S.vx/spd; dy=S.vy/spd; }
  cam.dir.x += (dx-cam.dir.x)*Math.min(1,dt*1.5);
  cam.dir.y += (dy-cam.dir.y)*Math.min(1,dt*1.5);
  const dist = 95 + Math.min(60, S.y*0.0005);
  const chT = new THREE.Vector3(S.x - cam.dir.x*dist, Math.max(3, S.y+2+35 - cam.dir.y*dist + 20), 26);
  const chL = rc.clone().add(new THREE.Vector3(cam.dir.x*45, cam.dir.y*45, 0));
  const m = smoothstep(9, 15, S.t);
  const tgt = padT.lerp(chT, m);
  const look = padL.lerp(chL, m);
  const k = 1 - Math.exp(-dt*(m>0.5? 5: 1.2));
  camera.position.lerp(tgt, k);
  cam.look.lerp(look, k);
  camera.lookAt(cam.look);
}
```

Wait padT.lerp mutates padT — fine.

At high altitude dir mostly horizontal → camera 95m behind, 20m above flight path, z=26 off to side — good composition.

histAt: 
```
function histAt(tt:number){ const h=cam.hist; for(let i=h.length-1;i>0;i--){ if(h[i-1].t<=tt){ const a=h[i-1],b=h[i]; const f=b.t>a.t?(tt-a.t)/(b.t-a.t):0; return {x:a.x+(b.x-a.x)*f, y:a.y+(b.y-a.y)*f}; } } return h[0]; }
```

smoothstep helper: (a,b,x)=>{const t=clamp((x-a)/(b-a),0,1); return t*t*(3-2*t);}

Now HUD update & speed display: currentSpeed().

Input handlers:

```ts
window.addEventListener('keydown', (e)=>{
  if (e.code==='Digit1') setSpeed(1);
  else if (e.code==='Digit2') setSpeed(10);
  else if (e.code==='Digit3') setSpeed(30);
  else if (e.code==='Space'){ S.paused=!S.paused; e.preventDefault(); updateHUD(); }
  else if (e.code==='KeyR'){ resetAll(); }
});
```

setSpeed(s){ S.userSpeed = (S.userSpeed===s? 0 : s); ... } Hmm spec: keys set x1/x10/x30. Toggle off is extra; keep simple: always set. updateHUD + button highlight.

resetAll: rocket.reset(); clear smoke (life arrays 0, acc 0); cam.hist.length=0; S.paused=false.

Buttons: create with addEventListener.

Now — writing the land texture: 

```ts
function makeLandTexture(){
  const c = document.createElement('canvas'); c.width=c.height=1024;
  const ctx=c.getContext('2d')!;
  const img=ctx.createImageData(1024,1024);
  for(let j=0;j<1024;j++){
    const z=(j/1024-0.5)*LAND_SIZE;
    for(let i=0;i<1028;i++){...}
  }
}
```
1024² loop with noise: value noise via hash: implement:
```
function n2(x,z){ return Math.sin(x*12.9898+z*78.233)*43758.5453 % 1 ... }
```
Use fract of sin dot — deterministic. fbm: 3 octaves of bilinear-interpolated lattice noise:

```
function lat(ix,iz){ const s=Math.sin(ix*127.1+iz*311.7)*43758.5453; return s-Math.floor(s); }
function vnoise(x,z){ const ix=Math.floor(x), iz=Math.floor(z), fx=x-ix, fz=z-iz; const sx=fx*fx*(3-2*fx), sz=fz*fz*(3-2*fz);
 return lerp(lerp(lat(ix,iz),lat(ix+1,iz),sx), lerp(lat(ix,iz+1),lat(ix+1,iz+1),sx), sz); }
function fbm(x,z){ return vnoise(x,z)*0.6+vnoise(x*2.1,z*2.1)*0.3+vnoise(x*4.3,z*4.3)*0.1; }
```

Land pixel color:
```
ocean = oceanMask(wx,wz);
if ocean: d = clamp((wz - boundary)/40000,0,1)? depth: shallow→deep: color mix (58,110,128)→(10,40,66); add fbm variation.
else: base green: g = 70+ fbm*40 etc: r=60+40n, g=95+45n, b=45+25n; near coast (wz within 6km of boundary): sandy (190,180,140).
```
Also darken far? no.

Land geometry displacement uses same oceanMask & fbm — consistent.

landHeight:
```
function landHeight(x,z){
  const curve = -(x*x+z*z)/(2*RE);
  const n = (fbm(x*0.000012+7.3, z*0.000012+2.9)-0.5)*14 + (fbm(x*0.00005, z*0.00005)-0.5)*3;
  if (oceanMask(x,z)) return -85 + n*3 + curve;
  return 2.5 + n + curve;
}
```
Wait fbm range ~0..1 → (n-0.5)*14 → ±7. Land ±7m undulation — fine. But near pad we want flat: multiply undulation by smoothstep(2000, 20000, distFromPad)? pad at origin: und *= smoothstep(1500,15000, r). Also roads area flat-ish — fine.

Coastline: boundary at z=-60km±; land at y≈2.5, ocean dips to -85 → sea plane at -6 crosses where -85+curve+n*3 = -6 → around boundary. But near pad, land 2.5 above sea -6 ✓. However the land mesh extends under ocean region at -85 → below sea → hidden ✓. Coastline wavy matches texture since same mask ✓. But the mesh dips steeply? The dip is just the mask step — mesh will have a cliff at coastline from 2.5 to -85 over one triangle (triangle size 500000/180≈2778m) — cliff visible from altitude: looks like coastal bluff — acceptable, even nice.

Hmm, but texture: at coastline pixel, the color transitions green→sand→blue over few px (488m/px... boundary wavy over 9km amplitude → in texture ~ 20px). The 3D cliff is sharper than texture — minor mismatch, acceptable at distance.

Actually wait: there's an issue — the land mesh is 500km wide; the ocean is only on -Z side beyond 60km. On +Z side at 250km the mesh curves down 4.9km below sea → sea plane visible beyond land edge → looks like planet horizon curve with sea. Good.

Buildings & roads on land near pad (y≈2.5+noise... undulation near pad ≈0 within 1500m ✓). Pad at origin y=0? Land at origin: 2.5 + 0 = 2.5m. Pad slab sits at y=1 (top 2) — land 2.5 pokes through slab top? Make pad slab top at 3: slab Box(150,3,150) center y=1.5 → top 3. Land 2.5 < 3 ✓. Rocket base at y=3 then: PAD_H=3. Trench walls from y=0..7 — they'd be half-buried in land (land 2.5). Trench is a depression — but our land is at 2.5 everywhere near pad, trench walls stick up 4.5m above land — looks like a raised channel, not trench. Better: lower land near trench? Add a trench depression in landHeight: if |z|<8 && |x|<80: y -= 6*(1-|z|/8) → depression 6m deep under trench. Then trench walls visible inside. Let me add: 
```
const trench = Math.max(0, 1-Math.abs(z)/9) * Math.max(0, 1-Math.abs(x)/85);
y -= 7*trench;
```
And pad slab: make it not cover trench: slab as 4 boxes around? Simpler: slab top 3 but trench cuts land to -4; slab is solid box covering trench too → hides trench. Replace slab with frame: two side slabs (z ±(8..75)) and two end slabs (x ±(8..75))? That's 4 boxes: sideSlab Box(150,3,67) at z=±41.5; endSlab Box(67,3,16) at x=±41.5... wait trench width z ±8, length x ±85. Side slabs: Box(166,3,75) centered z=±(8+37.5)=±45.5, x=0. End slabs: Box(85-? ... ends beyond ±85: from 85 to 83? Let me just do side slabs + back slabs at x=±(85+20): Box(40,3,16) at x=±105? Hmm getting fiddly. Alternative: keep one slab but raise trench walls above slab: trench walls are concrete boxes from y=0 to y=8 at z=±8 (inside slab top 3, so walls protrude 5m) — reads as flame duct walls raised from pad — actually real pads: the flame trench is flush with surface, openings at surface level. Protruding walls look odd.

Cleanest: slab as ring frame of 4 boxes + trench walls + land depression. Do it:
- sideSlab: Box(170, 3, 78) at (0, 1.5, ±(8+39)) → z=±47, spans x -85..85.
- endSlab: Box(64, 3, 16) at (±(85+32), 1.5, 0) → x=±117, spans z -8..8.
- trench walls: Box(170, 9, 2.5) at (0, 2.5, ±8) tilted? vertical fine, from y=-2..7.
- trench ends: Box(2.5, 9, 18) at (±85, 2.5, 0).
- deflector: Box(12, 1.2, 12) rotated z 30° at (0, 2.5, 0)? under rocket center — rocket base at 3; deflector top ~3.1 — rocket stands on deck: deck Box(16,1.4,16) at (0, 2.3+0.7=?) hmm. Let me set: PAD_TOP = 3.4: deck box top at 3.4: deck Box(16, 1.6, 16) center y=2.6. Rocket group y = S.y + 3.4.

Land depression to -4.5 under trench; walls from -2 to 7 partially embedded ✓.

Smoke spawns at (±88, 0.5, 0) rolling ±X along ground (land y≈2.5 there; end slabs at x ±85..119 top 3.4 — smoke would roll over the slab... Real: smoke exits trench and rolls across the pad surface. Spawn at (±86, 3.8, 0) just above slab, velocity outward — rolls over pad. OK spawn y=4.

Alright. Also hold-down: small.

Tower at x=-12: base on slab? Tower outside pad on land: x=-25, land 2.5. Tower base y=2.5. Beams from y=2.5. I'll parameterize latticeTower(cx,cz, base, ...). Tower 12x12 at (-25, 0), h=84. Arms reach to rocket at x=0 (distance 25-6=19m arm). Umbilical arm beam from (-13,55,0) to (-2,55,0).

Lightning masts at (-80,-70),( -80,70),( 70,-70),(70,70)? 4 masts h=30.

Now rocket group children & plume; rocket.castShadow on parts.

Also add a white "clean room" / umbilical tower second structure? skip.

OK — also "roads and low buildings around it" ✓.

Let me now also handle the case: at t=0 before reset, rocket should be on pad: call rocket.reset() during init.

Also initial camera position set to pad target to avoid jump: camera.position.set(88,4.5,138).

Write updateSkyFog: skyMat.uniforms.uAlt.value = S.y; fog density: base 0.00045 * 1/(1+S.y/2500); also fog color slight change with altitude? keep.

Also sun light: at altitude, rocket far from shadow cam — no issue.

updateHUD: 
```
const st = rocket.state();
hudEl.textContent = `T+ ${fmtT(st.t)}  ALT ${(st.alt/1000).toFixed(1)} km  VEL ${st.vel.toFixed(0)} m/s  ×${st.speed}` + (S.paused?'  PAUSED':'');
```
fmtT: mm:ss.d

Now, one concern: `state()` allocates object per call — fine.

Also the spec: "The render loop calls step(min(delta, 1/30) * speed) when not paused." ✓.

Let me write the whole file now. Also add `window.__rocket` etc.

Regarding "no ad-hoc new inside functions" — I'll centralize materials/geometries in GEO/MAT/TEX blocks; builders use them. Some one-time geometry (land displacement) mutates GEO.land in builder — fine.

For InstancedMesh lattice: geometry unitBox, material steel. Count = matrices length. 

For bushes: InstancedMesh with instanceColor: set via mesh.setColorAt.

Let me write out code. I'll be careful with GLSL template strings containing backticks — none.

Also: `renderer.outputColorSpace = THREE.SRGBColorSpace` (default). Textures used as color maps: set colorSpace = SRGBColorSpace.

Concrete texture canvas: 256: fill #b8b6b0, noise speckles, darker stains, control joint lines grid every 64px.

Body texture: 1024x256: white; flag at x≈80..200; text "FALCON 9" at 300..700 bold 110px; small flag at 760; add subtle gray panel lines horizontal at few y; add "●" logo? Draw simple red circle logo? SpaceX logo is distinctive; draw a generic orbit arc. Fine.

Interstage: dark #1c1f24 with white stripes? F9 interstage is plain black. Add "UNITED STATES"? skip; plain dark with slight panel lines via material only.

Fairing: white with text? plain white + maybe logo. plain.

Now smoke texture: 128: radial gradient rgba(255,255,255,1)→0, then multiply by irregular blobs: draw 5 smaller offset gradients with 'destination-in'? Simpler: create gradient + draw few blurred ellipses with globalAlpha 0.5 using same white — gives lumpiness. Use ctx.filter='blur(8px)'? filter support ok in modern browsers; fallback fine. I'll draw multiple radial gradients at offsets — no filter needed.

Glow texture: 128 radial white core → transparent, with slight yellow.

Now plume cone geometry: CylinderGeometry(0.55, 1.6, 1, 20, 8, true); translate(0,-0.5,0) so top at origin; uv.y: 0 at bottom? For CylinderGeometry, uv.y = 1 at top? In three, uv.y goes from 0 at bottom to 1 at top? Actually CylinderGeometry uv.y = 1 - y/height... let me recall: it generates torso with v = y / height where v goes 1 at top? In three's CylinderGeometry, uv.y = 1 - (y / height + 0.5)? Hmm. I'll compute in shader using position.y instead of uv: pass local y (before scale, in -1..0 after translate: top 0, bottom -1): axial = -position.y (0 top → 1 bottom). Use that — robust. But position is pre-scale; scale applied via mesh.scale — position attribute unchanged ✓. So in vertex: vAxial = clamp(-position.y, 0.0, 1.0).

Plume fragment:
```
float ax = vAxial;
float core = pow(1.0-ax, 1.6); // bright near nozzle
vec3 col = mix(vec3(1.0,0.35,0.05), vec3(1.0,0.9,0.7), core*core);
float rim = abs(dot(normalize(vNormal), normalize(vView)));
float a = (0.25 + 0.75*core) * pow(rim, 1.5) * uInt;
a *= 0.85 + 0.15*sin(uTime*40.0 + ax*25.0);
gl_FragColor = vec4(col * a * 2.2, a);
```
Additive.

Also a second inner cone brighter? The sprites cover core.

Mach diamonds: 4 sprites additive white scale 1.2, positions y=-(3+i*3.5), opacity via material.opacity per sprite (separate materials — create 4 sprite materials? SpriteMaterial per diamond with own opacity — materials are cheap; but "centralize": create array of 4 materials in MAT block. Or share one material and scale pulse — opacity shared fine: diamonds same opacity. Use one material, pulse via scale. OK.

Nozzle glow sprite: bright white-yellow scale 5 — bloom picks up.

Now, trail Line2 colors: head (1,1,1) → tail (0.35,0.4,0.5).

Also maybe make trail slightly emissive-looking: additive? normal blending ok.

Alright — also "atmospheric scattering ... pale hazy sky near the horizon (fog or haze toward the distance)" ✓ fog + sky haze.

Let me now count draw calls: fine.

Write the code. I'll write it in one pass, being careful.

Additional check — imports:

```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { Line2 } from 'three/addons/lines/Line2.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';
import { LineGeometry } from 'three/addons/lines/LineGeometry.js';
```

TS types for addons exist in three@0.160.0 types? three ships types for examples via @types? three includes its own types for addons in the package ("three/addons" types are included in the three package since r150+? Actually three package includes types for examples/jsm under 'three/examples/jsm/...' with paths mapping? The npm package includes `examples/jsm` with .d.ts files. Yes, three@0.160.0 ships types for addons. Importing 'three/addons/...' in TS: needs "moduleResolution": "bundler" or paths mapping... With "moduleResolution": "node", 'three/addons/...' won't resolve unless import map respected — tsc doesn't read import maps! Hmm. The requirement: "The file must compile with tsc --strict with zero errors." If tsc can't resolve 'three/addons/...', errors. But we can't control tsconfig... The grader presumably has a setup where this resolves (e.g., tsconfig with paths or moduleResolution bundler + package exports). three@0.160.0 package.json has exports: "./addons/*": "./examples/jsm/*" and types accordingly. With moduleResolution "bundler" or "node16", it resolves. I'll trust the environment. Alternatively import from 'three/examples/jsm/...' which is the classic path — also typed. The system prompt says: Addons from 'three/addons/...'. Follow it.

To be safe against `document` undefined? Module scripts run in browser only — fine.

Now write everything. Also ensure no top-level reference before definition. I'll put ALL top-level executable creation in order and call init at bottom. Actually simplest compliant structure: define everything as top-level consts in block order (renderer etc. created immediately at top-level in block B), builders as function declarations in block E, and block F calls them. All good since function declarations hoist but are only *called* in F after definitions textually.

Let me write:

```ts
// ============================================================
// 1. CONSTANTS, STATE, HELPERS
// ============================================================
const G0=9.81, RE=6371000, M0=550000, M_DRY=220000, BURN_T=200;
const T_REF=1.3*M0*G0;
const PAD_TOP=3.4;
const LAND_SIZE=500000;
const SMOKE_N=1600;
const TRAIL_MAX=2400;

const S = { t:0, x:0, y:0, vx:0, vy:0, trail:[] as {x:number;y:number;z:number}[], paused:false, userSpeed:0, ready:false };

function clamp(v,a,b){...} function lerp... function sstep(a,b,x){...}
function lat(ix,iz){...} vnoise, fbm, oceanMask, landHeight
function pitchAt(t){...} function massAt(t){...}
```

Block 2: renderer/scene/camera/composer.

```ts
const renderer = new THREE.WebGLRenderer({antialias:true, powerPreference:'high-performance'});
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.06;
renderer.logarithmicDepthBuffer = true;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xcdd8e2, 0.00045);

const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.5, 1e7);
camera.position.set(88,4.5,138);
camera.lookAt(0,42,0);

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene,camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(innerWidth,innerHeight), 0.55, 0.5, 0.85);
composer.addPass(bloom);
composer.addPass(new OutputPass());
```

Block 3: lights + sun dir const.

Block 4: textures/materials/geometries.

Block 5: builders (function declarations).

Block 6: assembly calls.