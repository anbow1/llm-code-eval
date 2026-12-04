We need to write a single TypeScript file with Three.js. Needs to compile with tsc --strict. Need careful typing.

Let me plan the architecture.

Imports:
```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
```
These addons exist in three r150+. Fine.

Careful: with EffectComposer and tone mapping, use OutputPass which applies tone mapping and color space.

Now physics.

Constants:
- g0 = 9.81
- R = 6371000
- m0 = 550000
- dry = 220000
- T = 1.3 * m0 * g0 = 7,014,150 N
- burn 200 s
- mass linear from m0 to dry during burn.
- Throttle limit: T_eff = min(T, 3*m*g). At liftoff 3*m*g0 = 3*550000*9.81 = 16.2 MN > 7.0 MN, so no throttle.
- After burn thrust 0.

Pitch: 0 at liftoff, after 10 s starts growing (gravity turn), reaching ~0.5 rad at 150 s, never decreasing.

Model pitch: pitch(t) = 0 for t<10; for t in [10,150]: 0.5 * smoothstep? Must be monotonic. Use pitch = 0.5 * ((t-10)/140)^1.5? At t=150 gives 0.5. Then after 150 it keeps... "never decreases" — it can stay at 0.5 or keep increasing. Let's keep increasing slowly toward ~1.5 rad later? Hmm, gravity turn typically pitch approaches horizontal. Let's continue: after 150 s, pitch = 0.5 + 0.5*(1 - exp(-(t-150)/120))? That approaches 1.0 rad. That's monotonic. But that could make rocket go down? Horizontal velocity grows; vertical velocity eventually decreases due to gravity if thrust vertical component small. That's fine; altitude may decline but "cannot go below the pad" via clamp. Actually a realistic ascent to orbit... we just need to reach space (100 km).

Let's check physics numerically: thrust 7.014 MN, mass 550 t → accel = 12.75 m/s² minus gravity 9.81 → net 2.94 m/s² at liftoff. Over 200 s with mass decreasing, thrust-to-mass rises: at t=200, mass = 220t, thrust 7.014 MN → a = 31.9 - g. But throttle limit 3*m*g only kicks in if 3*m*g < T → m < T/(3g) = 7014150/29.43 = 238,300 kg. Dry mass 220,000 < that. So near end of burn, m goes below 238,300 at t where mass = 550000 - 330000*(t/200) = 238300 → t = 200*(311700/330000) = 188.9 s. Then thrust is limited to 3*m*g ≈ 3*220000*9.81 = 6.47 MN. OK.

Altitude at burnout: rough integrate. a ≈ 2.94 at start up to ~... average maybe 8 m/s² for 200 s → v ≈ 1600 m/s, alt ≈ 160 km. That's plenty. Good, above Karman line. Actually with pitch increasing, vertical component decreases. Let's just compute numerically in the sim; fine.

But careful: with pitch increasing to 1.0 rad, cos(1.0)=0.54, so vertical accel at end ~3*m*g*cos/m = 3g*cos = 16 m/s² up... Wait throttle limit is 3*m*g so accel = 3g regardless of mass, component vertical = 3g*cos(pitch) = 3*9.81*0.54 = 15.9 m/s² upward. That is a lot. Fine.

Actually we should be careful that the rocket doesn't hit the ground after. Fine.

Integration substeps ≤ 0.02 s.

State: t, alt, vel (vertical velocity? "vel (m/s)" probably vertical velocity), acc (net vertical acceleration), pitch, speed (time scale). Hmm "speed" is defined as playback speed later: "state().speed returns the current value". So speed = time scale factor. But also we need total velocity magnitude — use `vel` for vertical.

Hmm ambiguous. state has `vel` (m/s), `speed`. And "Show the speed and the mission data (T+ time, altitude in km, velocity)". So `speed` = playback speed. Velocity display can use sqrt(vx²+vy²).

Let's provide state(): {t, alt, vel, acc, pitch, speed} where vel = vertical velocity, speed = time scale. Good.

Trail: array of {x,y,z} world points, one per step() call. Push rocket position (maybe at rocket center or base). Use world coordinates: x = horizontal distance east, y = altitude (plus pad height? Let's set pad top at y=0? The rocket stands on the pad. Let's make ground at y=0 and the pad top surface at y=0 too (concrete pad), rocket base at y=0. Altitude = rocket base height above pad = y. So rocket position y = alt. Good.

Actually alt should be altitude above pad, so y = alt. Fine.

Trail one point per step() call — push {x, y, z} of rocket position. Keep same array object on reset (length = 0).

Now for the render: the rocket position = (trailX, alt, trailZ). We can compute from state.

Camera: low camera near pad looking up at liftoff; once rocket clears tower (~ 80 m?), switch to chase camera within 100 m. Smooth camera motion via lerp toward target.

Sky from rocket altitude: use Sky addon and adjust sun/turbidity/rayleigh... Actually simplest: Sky with scattering parameters adjusted; plus a big sphere/star field whose opacity depends on altitude. Also we can modify Sky's turbidity and rayleigh to darken with altitude. Alternatively, use a shader-based sky. The Sky addon has `sky.material.uniforms` with 'rayleigh', 'turbidity', 'mieCoefficient', 'mieDirectionalG', 'sunPosition'. Adjusting rayleigh from 2 → 0.05 makes it darker? Rayleigh scattering coefficient lower → darker sky. Hmm at 100 km, sky should be black. We could set rayleigh to ~0.02 and turbidity 0. That gives dark sky but still blue-ish near sun. Plus stars with opacity.

Alternatively a custom sky shader: dome with gradient from horizon blue to zenith based on altitude, darkening. Given constraints, using Sky addon plus adjusting uniforms and fog is fine. But Sky addon requires sun position; scene.background = sky? Typical: render Sky mesh in scene as a giant dome. Let's do that with scale 450000 maybe, but camera moves up to 100+ km? Actually camera goes up with the rocket to 100 km. A sky dome of radius 450000 works if it's centered on camera each frame. We'll move sky mesh to camera position each frame (sky.position.copy(camera.position)). That's standard for a sky dome.

But with fog, distance haze. Use scene.fog = new THREE.FogExp2(color, density) — change color/fog density with altitude (fog thins in space). Actually for aerial perspective on the ground objects, use fog color pale blue. We'll adjust fog density from 0.00012 at ground to ~0 at altitude.

Stars: THREE.Points with random sphere positions, radius large, material size small, transparent, opacity driven by altitude (0 at 70 km, 1 at 100 km). Points should be positioned around camera similarly (attach to camera? or move with camera). Simpler: create a Points object with positions on sphere radius 1e6, and set its position to camera position each frame (it moves with camera). Fine.

Now geometry building.

Ground: a big plane (e.g., 20000 x 20000) with procedural canvas texture for scrub green/brown. Ocean: a plane at y=-0.5 or so extending to horizon on the east side behind the pad. Actually "Atlantic Ocean on the horizon behind the pad" — place ocean plane far away (large plane at y=0 covering east region). We can use a big plane for land and a separate plane for ocean at y=0 with slight offset. Hmm overlapping z-fighting. Instead: land plane 8000x8000 centered at origin, and ocean plane 200000x200000 at y=-1 covering everything else? Ocean under land. Since land is at y=0 and ocean at y=-1, from low camera the land covers the ocean near, and distant ocean visible beyond land edge. Land plane 12000 m; ocean 400000 m at y=-2. The horizon distance from camera at ~5 m height: horizon at ~8 km. Hmm, so with a land of 12 km radius, ocean beyond would not be visible from ground level because horizon is at ~8 km. But "Atlantic Ocean on the horizon behind the pad" — we can place the ocean starting at ~6 km in the +z direction (east). Land plane could be placed only on the west side / under pad. Simpler: make land a plane of 12000 m centered at origin, and ocean plane huge at y=-1.5. From camera near ground, the horizon at ~8 km distance; land extends to 6 km in +z, so ocean visible beyond 6 km. Hmm land plane is square 12000 → half 6000. So along +z axis the land ends at 6000 m; the horizon at 8 km so you see ocean from 6 km to 8 km. Good enough. And with haze it looks fine. Also ocean color pale blue.

Actually to make it more like Cape Canaveral, put land with ocean to the east (+z? or -z). Let's pick +x East. Rocket launches... doesn't matter.

Roads and low buildings: add a few boxes with gray materials, plus dark road strips (thin planes) at y=0.01.

Pad: concrete pad ~ 100x100 m, y=0.5? Let's keep ground at y=0 and pad slab 0.5 m thick at y=0.25, top at 0.5. Then rocket base at y=0.5, and altitude measured from pad top. Hmm, simpler: pad top at y=0, pad slab extends downward -1..0, ground at y=-1? Then land at y=-1. Rocket base at y=0. alt is height above pad = rocket y. Good: ground plane at y = -1, pad slab from -1 to 0 (thickness 1, top at 0). Flame trench: a rectangular depression—make trench as a dark box channel with a ramp; simplest: a dark rectangular box slightly below pad top, plus two side walls. Let's do: pad slab (concrete) 120 x 120 with a trench cut visually by placing a dark box on top of the pad slightly recessed? Can't cut holes easily. Use three boxes: left pad part, right pad part, and a trench floor lower in the middle. Let's build pad as: main slab 120x120x1 at y=-0.5 (top 0), then trench: dark box 30 wide (along x?) Actually flame trench is a channel under the rocket where flames escape sideways. Represent as a dark recessed strip: a box of size (x: 60, y: 1, z: 16) placed with top at y = -0.3 i.e. slightly below the pad top, so visually a recess. Since it's inside the slab, z-fighting? Placing a slightly smaller box at lower top: it's inside the slab so hidden unless we cut. Better: build the pad from 2 slabs on either side of the trench with a gap, and a trench floor. Use two boxes: each 36 wide(?) Hmm.

Let's do pad footprint 120 (x) by 120 (z). Trench runs along x direction (flames exit along ±x). Trench width in z = 18, centered. So:
- slab A: x size 120, z size 51, centered at z = -34.5 (from -60 to -9).
- slab B: same at z = +34.5.
- trench floor: 120 x 18, at y = -1 (top at -0.6?). Actually trench floor at y=-1 (bottom ground level). Add flame deflector ramp maybe.
- Also fill the ends? The trench extends to both x ends open. Good.

The rocket sits at center (0,0) above trench; its exhaust goes down into trench and out sideways. Good.

Launch tower: lattice tower next to rocket, ~90 m tall, made of thin boxes/cylinders. Build a lattice via helper: 4 corner columns + cross bracing lines using thin cylinders or boxes. Use InstancedMesh? Simpler: build a group with many BoxGeometry meshes; count maybe 100+ — acceptable. Let's write function makeLatticeTower(height, width, segments) producing merged? We can use THREE.BufferGeometryUtils mergeGeometries from addons. Simpler: just create boxes; ~ 4 columns * 1 + horizontal rings each 5 m (18 levels × 4 = 72) + diagonal braces (each face per level = 4 × 18 = 72) → ~150 meshes. Fine performance-wise (with shadow casting maybe heavy but ok). Or use mergeGeometries from 'three/addons/utils/BufferGeometryUtils.js'. That reduces draw calls. Let's just use individual meshes, but cast shadows might be expensive. Use merged geometry: I'll import mergeGeometries. Actually careful: mergeGeometries requires same attributes; BoxGeometry all have position, normal, uv — fine. But transform each geometry with applyMatrix4. Then merge. I'd rather keep it simple with meshes. Performance with ~300 meshes fine.

Lightning masts: 3 tall lattice masts ~ 120 m with thin poles. Use simple tapered cylinders (or lattice). Keep simple: thin cylinders with cross braces maybe. Let's do 4 masts of 100 m with a small pyramid top.

Rocket: 70 m tall, 3.7 m diameter. Body: cylinder radius 1.85, height ~ 55? Let's structure:
- engine section (bottom) 1.5 m tall dark, with 9 nozzles (cones) below—actually nozzles below the base. Merlin engines: 9. Model as 8 small cones arranged in a circle + 1 center. Each cone radius 0.4, height 1.2, pointing down. Total rocket height should be ~70 m including fairing.
Let's define: total 70. From bottom (y=0 at pad top):
- engines/nozzles: 0 to -1.4? Nozzles below the tank bottom, that's outside the 70. Let's just have nozzles from y=0 to y=1.4 (as part of the rocket, sitting on pad — but then they'd be at the pad). Actually the rocket sits on a launch mount above the trench. Let's put rocket base at y=2 (on a launch mount), and alt = rocketY - 2. Hmm, simpler: keep rocket base at y=0 and nozzle bottoms at y=0; pad top at y=0. Then the rocket stands on its engines, fine visually (real Falcon 9 sits on a mount, but ok). Let's shift: rocket group origin at base; nozzles from y=0 to y=1.6 pointing down would be below 0. Let's just make the engine section from y=0 to y=4 dark gray, nozzles as cones from y=0 up to 1.6 (cone apex up). Visually fine.

Simplify rocket body:
- y 0..4: engine section (dark gray, slightly narrower)
- y 4..45: first stage white cylinder with markings, plus darker band near top? "visible interstage and a darker band".
- y 45..50: interstage (dark gray / slightly different white)
- y 50..62: second stage white
- y 62..70: fairing (cone/ogive) white.

Total height 70. Radius 1.85.

Add landing legs? no need. Grid fins at top of first stage — small boxes. Fine, a couple of details.

Textures: canvas texture for markings (flag + lettering "FALCON" and "SPACEX"? use generic "SPACE" to avoid trademark? fine, use "FALCON 9"? It says Falcon-9-like; using text is fine). We'll draw a canvas: white background with a vertical flag (US flag) and text "FALCON" rotated. Map on a cylinder with repeat.

Actually making canvas texture with flag drawn: red stripes, blue canton with stars dots. Draw simple.

Material: MeshStandardMaterial with map for body, roughness 0.35, metalness 0.05? Use clearcoat via MeshPhysicalMaterial maybe. Keep MeshStandardMaterial.

Flame/plume: cone geometry with additive material and shader or just MeshBasicMaterial with transparency, plus point light. Build plume as a group with a few cones (inner white-yellow core, outer orange). Mach diamonds: a few small bright spheres/cones along the plume. Use ShaderMaterial for plume with gradient. Simpler: use cone geometry with MeshBasicMaterial color, transparent, blending additive, depthWrite false, and a custom vertex-color gradient? Use a custom ShaderMaterial with uv.y gradient for fading. Let's write a small shader:

```glsl
varying vec2 vUv;
void main(){ vUv = uv; ... }
fragment: float t = 1.0 - vUv.y; // maybe
```

Cone geometry from ConeGeometry(radius, height) has uv.y along height. We can make a plume with apex at bottom? ConeGeometry apex at top by default. Use `rotation.x = Math.PI` to flip.

Simplify: build plume as several cone meshes with additive MeshBasicMaterial, varying opacity and colors, scaled over time with a flicker. Length grows with altitude (air thins): length = base * (1 + alt/50000).

Point light at nozzle: PointLight with color 0xffaa44, intensity flickering, distance large. Also a second light for pad illumination.

Smoke: many sprites (THREE.Sprite with canvas-generated soft radial texture) — that satisfies "soft particles/sprites". Generate a canvas texture radial gradient (white, alpha falloff with noise). Create ~300 sprites, each with own velocity, life; spawn at trench exits during first ~20 s of flight, expand and rise. Also use sprites for contrail? Contrail from trail points: build a tube or line. Use a Line with a BufferGeometry updated each frame from trail points, material white transparent. Only show above some altitude. Actually "visible white contrail behind the rocket, drawn from the trail points" — use a Line (LineBasicMaterial can't have width, but fine; use a thin tube?). Let's use a TubeGeometry rebuilt? Expensive. Alternative: use Points along trail with big size and additive? Let's use a Line with linewidth 1 but also add a series of small sprites along the trail? Simplest: LineBasicMaterial with white, plus we can use `Line2`? That requires addons. Let's keep Line with vertexColors maybe. Actually a contrail in space (above 60 km) shouldn't be visible; only for lower altitude where exhaust expands. Let's make a Line that fades out with altitude using material.opacity.

I'll implement trail line: geometry with maxPoints = 4000 positions, drawRange updated. Points beyond buffer. Use `setDrawRange(0, count)`. Downsample: push every step, could be many (speed 30 × dt up to 1/30 → 1 s per frame → steps of 0.02 = 50 per frame). Over minutes it's thousands. Cap at 20000 with shift. Simplify: maintain array `trail` as required (all points), and for the line, sample every Nth point to keep under 4000.

Camera logic:
- phase 1 (t < ~12-15 s or rocket alt < tower height): camera at low position near pad, e.g. (60, 3, 50) looking at rocket (0, 20, 0) — actually "low camera near the pad looking up at liftoff". Position at (40, 2, 60). Look at rocket mid/lower.
- After rocket clears tower (alt > ~85 m): chase camera: position = rocket pos + offset, e.g. offset = (-70, 20, 70)? within 100 m: distance sqrt(70²+20²+70²)= ~100. Let's use offset length 80: (-45, 15, 60) → 76 m. Keep looking at rocket.

Smooth: use lerp/damp with delta.

As rocket goes high, camera should follow. Use exponential damping: `camera.position.lerp(target, 1 - Math.exp(-k*dt))`. But with real units and fast rocket (1.6 km/s), camera would lag hugely. Better: camera follows rocket rigidly with offset, only smoothing the transition. Use a blend factor that goes 0→1 over a couple seconds after clearing tower, then compute camera position = rocketPos + offset in rocket's local frame? Since the rocket pitches (visual pitch), keep camera offset in world frame fixed relative to rocket position so we see the rocket pointing at an angle. Actually the camera should be relative to the rocket's position, and we could rotate the offset by the pitch to keep the rocket's orientation consistent. Let's simply use offset in the rocket frame: rocket forward = up rotated by pitch about the pitch axis. Camera behind and to the side.

Simplify: camera position = rocketPos + worldOffset where worldOffset = (-55, 18, 65) fixed. Rocket rotates (pitch), so we see it from the side. Good.

But the camera must also show "the view of the coast, the curve of the Earth". With camera facing rocket, the Earth below is visible in the background if we look slightly down. Looking at rocket center from a side offset means we look mostly horizontally → Earth's surface below visible. To show Earth's curve, we can just rely on the ground plane (flat). Better: make a big Earth sphere? Hmm. Since 1 unit = 1 m and Earth radius 6.371e6 m, we can add an Earth sphere of radius 6,371,000 with center at (0, -R, 0) — that gives curved horizon at high altitude! That's a great idea. Then land/ocean planes are only near the pad; the big Earth sphere provides the curve and ocean color. But a sphere with radius 6.371e6 and camera at 100 km: it renders fine with proper near/far planes. Far plane needs to be like 1e7. Depth precision issues: use logarithmicDepthBuffer: true. Yes! Set renderer with logarithmicDepthBuffer: true. That helps.

So: Earth sphere radius R centered at (0, -R + 0, 0) so that its surface touches y=0 at the origin. Camera at alt h has height h above the sphere. The horizon curvature visible. Great. Color the sphere with a canvas texture: green scrub near Cape, ocean blue elsewhere? A procedural texture on the sphere: use a shader material or a canvas texture with green landmass around the pad and blue ocean. Simpler: sphere material with canvas texture where we paint ocean blue with some green patches near the "Cape". Use equirectangular mapping: the sphere's UV maps longitude/latitude. The pad is at the top? Sphere center at (0,-R,0), so the point (0,0,0) is at the "north pole" of the sphere if we orient... Default SphereGeometry UV: v=0 at top (y=+r) and v=1 at bottom. The top of the sphere is at y = 0 (since center at -R). So the top point (0,0,0) is the north pole → texture v=0 at the pole, uv u=0..1 around. So paint a canvas: top region (small v) is land/green around the pole, and the rest ocean blue, plus atmospheric haze. That works nicely with u wrapping.

But with texture stretched near the pole, we get weird distortion. It's fine.

Actually maybe simpler: ground plane near pad (detailed scrub with plants and roads), and Earth sphere beneath for the far view. But the ground plane at y=0 and Earth sphere touching y=0 would z-fight. Put ground plane at y=0.2 slightly above sphere surface. With logarithmic depth buffer, small offsets at distance... hmm the plane extends 8 km and sphere is nearly flat there with 8km sag = 8000²/(2R) = 5 m. So the sphere surface sags 5 m at 8 km distance while our plane is flat. That means the plane would float above. Not really visible with haze. Alternatively skip the ground plane and put the detailed stuff on a curved patch. Simplest: keep ground plane flat at y=0 extending 10 km, and place the Earth sphere slightly lower: center at (0, -R - 3, 0) so sphere surface is 3 m below y=0 at origin — it'll be hidden under the plane near the pad and emerge beyond 3-5 km. Hmm, the sag means sphere goes down fast. Let's just make the ground plane 6000 m and the sphere surface 2 m below at origin. Actually the plane hides the sphere within 6 km, then sphere appears (lower) beyond. There'd be a discontinuity cliff at the plane edge but with haze at 6 km it's fine.

Alternatively drop the plane entirely and texture the sphere near the pole with a lot of detail. Distortion near the pole is severe though (uv u is arbitrary at pole). Hmm. Let's do the plane approach with big plane 12000 m.

Actually, we can make a "curved ground" by using a large circular plane? Nah.

I'll go: Earth sphere radius R, center (0, -R, 0), material with canvas texture (ocean blue + green land near pole + haze). Ground plane 12000x12000 at y = 0 for the local area with scrub texture. The ground plane will z-fight? It's above the sphere by the sag amount which is 0 at center and 5.6 m at 6 km. So it floats. From a low camera you wouldn't notice. Then ocean... The sphere texture will show ocean far off. Good enough.

Hmm but at high altitude looking down, you'd see the flat plane floating? From 100 km, the flat 12 km plane is small and hidden by haze; fine. Actually from high altitude with fog reduced to 0, you'd see a flat square patch on the sphere. Meh. Let's make the ground plane 30 km to blend and fade with fog at ground level. Eh.

Alternative: make the local terrain a slightly curved geometry (a plane bent to follow the sphere). Could generate a custom geometry: a grid of e.g. 64x64 vertices over 30 km, with y = -(dist²)/(2R) (curvature) plus small noise. That looks great and matches the sphere. Let's do that! Build a plane geometry 30km x 30km with 64 segments, then displace vertices: y = -r²/(2R). Then ocean beyond? With the Earth sphere behind having ocean texture, the terrain patch is green. Good.

Actually the "ocean on the horizon" is handled by the sphere texture showing blue beyond the terrain patch (15 km half-extent, horizon from 5 m eye height is 8 km, so terrain covers everything visible from ground). Hmm. From a ground camera, horizon at ~8 km; the terrain extends 15 km; so no ocean visible. Need ocean closer: make terrain patch asymmetric — end at +6 km toward the ocean. Let's make a plane 30km x 30km but paint texture with ocean on one side; simpler: create terrain patch 30x30 km, and paint the canvas texture with green scrub in most and blue ocean on the far half along +z or east. But we want the ocean beyond the pad along one direction from ~6 km.

Simplest: use two geometries: land patch (from -15km to +6km in z, -15..15 in x) and ocean patch (from +6 km out to +200 km) both curved following the sphere. Or just paint the texture of the whole terrain patch: green for z<6000, blue beyond, with a coastline. Since the texture maps to a rectangular patch, we can draw a coastline. And the geometry curvature handles the horizon. Then far beyond 15 km use the Earth sphere with ocean/bluish texture.

Hmm, let's simplify further: one terrain patch 40x40 km with curved vertices, textured with canvas where the ocean occupies the far 60% in +z with a jagged coastline. That's realistic enough: land near, ocean beyond, horizon is the curved surface itself + fog.

Actually then the Earth sphere is only visible at higher altitudes (when camera rises, the horizon expands past 20 km). At high altitude we want "the curve of the Earth". The Earth sphere with ocean-blue + haze texture gives that. Good.

Let's be careful with rendering the sphere at ground level: camera near ground, sphere is below/around; it will be visible beyond the terrain patch and will render bluish. Fine.

Sphere far plane: camera far = 2e7? With logarithmicDepthBuffer, ok. Set camera near 0.5, far 3e7? logarithmic buffer handles it. But precision issues at near... Let's set near 0.3, far 5e7 with logarithmicDepthBuffer true.

Hmm, log depth buffer requires material support; standard materials support it.

Fine.

Also, sky dome: radius maybe 1e6 with the Sky addon scaled 450000 typically. Should be less than far plane and bigger than the Earth sphere? Earth sphere radius 6.371e6, so sky dome must be bigger: scale 8e6? But Sky shader has its own scaling. The Sky addon's geometry is a box of size 1 scaled by 450000 usually. Let's scale to 1.5e7? Hmm, that might break depth. Alternatively, since the camera stays near Earth's surface, we can just render the sky dome centered at the camera with radius e.g. 1e6 — but then it's inside the Earth sphere (radius 6.37e6). The Earth sphere would be rendered... The sky dome is a box; the camera is inside it. The Earth sphere is huge and would surround the camera too (camera is above the sphere surface). Draw order: sky always rendered behind everything with depthWrite false? Sky material writes depth? Sky material is a ShaderMaterial with side: BackSide, depthWrite: false typically. Yes, Sky's material has depthWrite false, side BackSide. So it renders as background regardless of the geometry size, but if the Earth sphere is drawn after with depth test, it will be in front. Since Sky is depthWrite false and depthTest... Sky material `depthTest` default true I think. Whatever: Render order — set sky.renderOrder = -1 and sky material depthWrite = false, depthTest = false. Then it fills the background. Good, size doesn't matter much (just needs to be within the frustum). Let's scale sky to 450000 and move it with the camera? If depthTest is false and renderOrder -1, it draws first and everything else draws on top. But the sky box must contain the camera to be visible: with BackSide, the camera inside the box sees the inner faces. Move the sky to camera position each frame. Good.

But there's a subtlety with the Sky addon: it computes sky based on sun position direction and its own uniforms. It doesn't account for altitude. We'll modulate uniforms (rayleigh, turbidity, mieCoefficient) with altitude, and also add a black overlay? Sky at rayleigh=0.05 gives near-black? Let's tune: uniform rayleigh range 0..4; set to ~2 at ground, →0.02 at 100 km. Turbidity 8 → 0.5. mieCoefficient 0.005 → 0.0. Also multiply with an "exposure" — sky material uniforms include 'up' etc. Let's just set rayleigh/turbidity and also darken by adjusting... The Sky shader's brightness scales with rayleigh. With rayleigh 0.02 the sky becomes very dark. Good enough. And stars appear with opacity.

Additionally, the Sky addon includes a sun disc. Sun should follow the actual sun direction (elevation ~60°... for a launch photo, afternoon sun). Fine.

Also we need the sun directional light.

Now the effect composer with bloom. Use:
```ts
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(w,h), 0.8, 0.6, 0.9);
composer.addPass(bloom);
composer.addPass(new OutputPass());
```
Set renderer.toneMapping = ACESFilmicToneMapping; OutputPass applies tone mapping... Actually with OutputPass, tone mapping is applied in the OutputPass based on renderer.toneMapping. Yes, OutputPass reads renderer.toneMapping and outputColorSpace. So set renderer.toneMapping = THREE.ACESFilmicToneMapping and toneMappingExposure ~ 0.9.

But the sky is affected by exposure too. Fine.

Bloom threshold: 0.9 for bright flame.

Resize: composer.setSize.

Now overlay HTML: "the page has no other HTML", but we can create overlay divs via JS. The requirement says show speed and mission data in a small overlay. Create divs in JS, append to body. Also three buttons for speed. That's allowed (we create them ourselves).

Buttons: set speed 1, 10, 30. Keys 1,2,3.

Speed rules: "speed is the time scale. It is 1 for the liftoff (t < 10 s) and then 10, unless the viewer chose a speed: keys 1,2,3 (and three buttons) set x1, x10, x30. state().speed returns the current value; reset() clears the viewer's choice."

So default: t < 10 → 1; t >= 10 → 10. If user chose, use chosen value always. reset() sets userChoice = null.

Implementation:
```ts
let userSpeed: number | null = null;
function currentSpeed(t: number): number {
  if (userSpeed !== null) return userSpeed;
  return t < 10 ? 1 : 10;
}
```
state().speed uses currentSpeed(this.t).

Now physics internals.

```ts
interface TrailPoint { x: number; y: number; z: number }
```

Rocket sim object:
```ts
const sim = {
  t: 0,
  alt: 0,
  vx: 0,
  vy: 0,
  ax: 0, ay: 0,
  trail: [] as TrailPoint[],
  paused: false,
  reset() {...},
  step(dt: number) {...},
  state() {...}
};
```

step(dt): if dt <= 0 return. Loop while remaining > 0, h = min(remaining, 0.02). integrate.

Mass function: during burn, m = m0 + (dry - m0) * (t/burn). After burn m = dry.

Thrust: if t < burn: T = 1.3*m0*g0, limited by 3*m*g. Actually g depends on altitude: g(h). "limited to 3*m*g0"? It says "limited to 3 * m * g0 (throttle)". Use g0. Let's use 3*m*g0 with g0 constant (as specified). Actually spec says "limited to 3 * m * g0 (throttle)" — yes use g0.

Thrust vector: pitch angle from vertical. Vertical component T*cos(pitch), horizontal T*sin(pitch). Direction of horizontal: +x (east).

Equations:
ay = (T*cos(pitch))/m - g(h)
ax = (T*sin(pitch))/m
(no drag specified.)

Integrate semi-implicit Euler: v += a*h; pos += v*h.

Altitude: alt += vy*h; if alt < 0 → alt = 0, vy = max(vy, 0). Also "rocket cannot go below the pad". Also horizontal x += vx*h.

But careful: at t=0 with thrust T=1.3*m0*g0, ay = 1.3*g0 - g0 = 0.3*g0 = 2.94 positive. Good, lifts off.

Pitch function:
```ts
function pitchAt(t: number): number {
  if (t <= 10) return 0;
  if (t <= 150) { const u = (t - 10) / 140; return 0.5 * u * u * (3 - 2*u)?? }
```
Hmm smoothstep from 0 to 0.5 over [10,150]. Using smoothstep means derivative 0 at t=10 and at t=150, monotonic non-decreasing. Good. Then after 150: continue growing slowly: 0.5 + 0.5*(1 - exp(-(t-150)/100)). At t=300 → 0.5+0.5*0.78 = 0.89 rad. Monotonic, continuous in value but derivative jumps from 0 to 0.005. Fine.

But wait—"reaching about 0.5 rad at 150 s". Smoothstep ends with derivative 0, then continue. OK.

Actually, wait: after burnout at 200 s, thrust = 0, so pitch doesn't matter. And the rocket will coast, decelerating by gravity. At 200s altitude maybe 100 km, velocity ~1700 m/s. Then it will keep rising for a long time. The camera follows into space. Good.

Let's estimate more carefully: with pitch increasing to 0.5 rad at t=150, cos(0.5)=0.878.

Rough: net vertical accel early ~2.94 (t=0) to... at t=100, mass = 550000 - 165000 = 385000; T=7.014e6; a_T = 18.2 m/s²; ay = 18.2*cos(pitch≈0.5*smoothstep(0.64)... ) let's compute pitch(100): u=(90)/140=0.643, smoothstep=0.643²*(3-1.286)=0.413*1.714=0.708 → pitch 0.354 rad, cos=0.938 → ay = 17.1 - g(≈9.7) = 7.4. Integrate: average ay over 0-100 maybe 5 → vy≈500, alt≈25 km. Hmm that's less than my earlier estimate. At 200s: pitch 0.5 → cos 0.878; mass 220000; thrust limited 3*m*g0 = 6.47e6 → a = 29.4*0.878 = 25.8 - g(≈9.3) = 16.5. Average ay 100-200 maybe 12 → vy at 200 = 500+1200=1700, alt at 200 ≈ 25km + 110 km = 135 km. Good, above Karman.

Total speed ~1700. Fine. After burnout the rocket coasts to maybe 400 km altitude. Camera follows to space; sky black; Earth curve visible. Good.

Rocket can't go below pad: also once it lands back? It won't come back for a long time (minute+). Fine.

Now, `step(dt)` should push one trail point per call regardless of substeps. Push after integration the rocket world position {x: pos.x, y: alt, z: 0}.

Wait, trail points should be world points of the rocket — x from horizontal displacement, y = alt, z = 0.

Reset: t=0, alt=0, vx=vy=0, trail.length = 0.

Now state():
```ts
state() {
  return {
    t: sim.t,
    alt: sim.alt,
    vel: sim.vy,
    acc: sim.ay,
    pitch: pitchAt(sim.t),
    speed: currentSpeed(sim.t)
  };
}
```
Note speed depends on the viewer choice, computed at call time.

Hmm, but a user might set speed and expect state().speed to update. Yes computed at call time.

paused: boolean property. Render loop checks `if (!rocket.paused)`.

Now let's write the whole file.

Structure:

1. Imports.
2. Renderer setup.
3. Scene, camera.
4. Sky, stars.
5. Lights.
6. Terrain (curved plane with canvas texture).
7. Ocean? in texture.
8. Earth sphere.
9. Pad + trench + tower + masts + buildings + roads.
10. Rocket group.
11. Plume.
12. Smoke sprites.
13. Trail line.
14. Physics sim.
15. Overlay UI.
16. Camera controller.
17. Animation loop.

Let's write helper for canvas textures.

**Scrub texture**: canvas 1024x1024, fill with base green (#4a5d33), then random blotches of darker greens and browns, plus tiny dots. Use repeat 40,40 over the 40 km patch → each tile 1 km. Hmm, texture repeat 8 → 5 km per tile, too coarse. Let's use repeat 64 → 625 m per tile. Fine. Add anisotropy.

For the coastline in the terrain texture: it's simpler to build the terrain as one mesh and use a large canvas (1024x1024) covering the entire 40 km patch, painting land green near the pad and ocean blue beyond a wavy coastline at some distance. Then no repeat (repeat 1,1). Resolution: 40 km/1024 = 39 m per texel — coarse but with fog and distance it's fine near the camera? Near the camera the ground would look blurry. Hmm.

Compromise: terrain texture = canvas 2048x2048 covering 40 km (20 m/texel) plus a detail texture? Let's keep one texture 2048 (fine) drawn with noise blotches at multiple scales. 20 m/texel is blurry near the camera, but the camera is 60 m from the pad, and the near ground is mostly pad concrete. Acceptable. Let's also add small vegetation (instanced bushes) to break it up.

Actually, let's split: the local terrain patch (say 3000 m) with a repeating detailed scrub texture, and beyond that the Earth sphere with ocean/land (painted canvas). Hmm complexity. I'll do the single 40 km patch with a 2048 canvas painted with coastline and noise. And add scattered bushes/trees within ~500 m via instanced meshes for detail. Good.

Curved terrain geometry:
```ts
const size = 40000, seg = 128;
const geo = new THREE.PlaneGeometry(size, size, seg, seg);
geo.rotateX(-Math.PI/2); // now in XZ plane, y up, plane spans x and z
const pos = geo.attributes.position as THREE.BufferAttribute; // typing
for i: x = pos.getX(i), z = pos.getZ(i); r2 = x*x+z*z; y = -r2/(2*R); pos.setY(i, y + smallNoise?);
```
Noise: add small bumps: use a simple pseudo-random smooth function. Keep y = -r2/(2R) + noise*0.5. Simplicity: skip noise; texture handles it. Actually adding subtle undulation helps. Use `Math.sin(x*0.013)*Math.cos(z*0.011)*0.6`.

Note: PlaneGeometry rotated: positions after rotateX(-PI/2) have y=0 and x,z varying. Good.

Then compute normals: geo.computeVertexNormals().

The terrain texture maps with uv 0..1 across the plane; we can paint correspondingly. After rotateX(-PI/2), UV remains from original plane. Original plane: u along +x, v along +y which becomes -z or +z? rotateX(-PI/2) maps (x,y,0) → (x, 0, -y)? Rotation about X by -90°: y' = y cos(-90) - z sin(-90) = z... let me compute: rotation matrix Rx(θ): y' = y cosθ - z sinθ, z' = y sinθ + z cosθ. θ=-π/2: cos=0, sin=-1. y' = 0*y +1*z = z (0), z' = -y + 0 = -y. So a point (x, y, 0) → (x, 0, -y). Original plane y ranges -size/2..size/2 with v=0 at y=+size/2? In PlaneGeometry, uv v=1 at top (y=+height/2)? Let's recall: PlaneGeometry generates vertices with y from -height/2... Actually PlaneGeometry: for iy in 0..gridY: y = iy * segmentHeight - height_half? Code: `const y = iy * segment_height - height_half;` with uv `(ix/gridX, 1 - iy/gridY)`. So iy=0 → y=-height/2, v=1. iy=gridY → y=+height/2, v=0. After rotation, y=+size/2 maps to z=-size/2 with v=0. So v=0 corresponds to z=-size/2 (north), v=1 → z=+size/2.

Canvas texture: canvas pixel (0,0) top-left corresponds to uv (0,1) since textures flip Y by default (flipY=true). So v=1 → top of image. So the +z side (v=1) is the top of the canvas. If I want the ocean on +z, paint the top of the canvas blue. Good.

Let's just define: ocean occupies canvas y from 0 to 40% (top = +z far side), land below, with a wavy coastline. And +z is "east"? Let's say the ocean is to the +z direction (behind the pad from the camera). Camera at (-60, 3, -50) looking toward the rocket at origin; the ocean at +z is beyond the rocket — good, "on the horizon behind the pad".

Hmm, but the rocket goes in +x direction (horizontal velocity). Fine.

Earth sphere: radius R, center (0,-R,0), material with texture painted ocean-blue (uniform) maybe with subtle clouds? Just a MeshStandardMaterial with color 0x1b4a7a, roughness 1. And add haze via fog. Also it gives the curved horizon. Fine, use a canvas texture with faint blue gradients? Just a solid color works, plus atmospheric fog makes it pale.

Hmm, at 100 km altitude looking at the Earth, we want to see the blue planet with the curve. Good.

Wait: the sphere's surface at origin touches y=0, and terrain patch covers ±20 km, sag at 20 km = 31 m. So terrain is 31 m above the sphere at its edge — fine (it's a plateau, unnoticeable).

The camera at 100 km sees the sphere's horizon at ~1100 km distance — with far plane 5e7 fine. The sphere is radius 6.37e6, we need geometry segments enough; SphereGeometry(6371000, 64, 32). Fine.

Potential issue: The sphere is centered at (0,-R,0) and the camera near origin, so the camera is just above the sphere surface; parts of the sphere near the camera are behind the camera / below.

OK.

Sun: directional light position high. Also for Sky, sun position must match.

Let's set sun elevation = 35°, azimuth such that it's behind-left of camera. Compute:
```ts
const phi = THREE.MathUtils.degToRad(90 - 35);
const theta = THREE.MathUtils.degToRad(180 + 30);
const sunPos = new THREE.Vector3().setFromSphericalCoords(1, phi, theta);
```
Sky uniform sunPosition = sunPos. DirectionalLight position = sunPos * 10000.

With logarithmic depth buffer and shadows... shadow camera must cover the pad area (200 m). Use directional light with shadow camera orthographic, size 150.

Actually shadows "from the sun" — set light.castShadow = true, shadow.mapSize 2048, shadow camera left/right ±150, near 1 far 2000, and light.target at origin. Light position must be at a reasonable distance (e.g., 300 m) so shadow works with near/far. Let's set light.position = sunDir * 400 and shadow camera near 50 far 1200.

Hmm but with sun direction (unit vector), position 400*sunDir. shadow camera ortho ±150 covers the pad. Good.

Rocket castShadow, tower castShadow, terrain receiveShadow, pad receiveShadow.

Now the rocket: build a Group `rocketGroup`, with local +y up, origin at base.

Rocket parts:
- Nozzles: 9 cones with radius 0.45, height 1.5, dark metal, positioned at radius 1.3 around and center. Cone apex up; use ConeGeometry(0.45, 1.5, 12, 1, true) open ended; position y=0.75 flipping? Cone geometry default: base at y=-h/2, apex at y=+h/2. We want nozzle bell opening downward: apex at top (y=1.5), base at bottom (0). So position.y = 0.75 works with default orientation. Good, dark interior. Use MeshStandardMaterial with side DoubleSide, metalness 0.9, roughness 0.4, color 0x444444.

- Engine section: cylinder radius 1.85, height 4, y center 2 (from 0 to 4), dark gray 0x555a60, metalness 0.6, roughness 0.5.

- First stage: cylinder radius 1.85, height 40, from y=4 to y=44, white with markings texture. Use CylinderGeometry(1.85,1.85,40,32,1,true) with texture mapped.

Markings texture on cylinder: canvas 1024x1024 (or 512x2048). Draw white bg, then dark text "FALCON" vertically? The cylinder UV wraps around; v goes 0 at bottom. Draw the flag near the bottom, and the word "SPACEX"? Let's draw "FALCON" horizontally near the middle-lower and a flag above. Also a black band. Since texture wraps the whole circumference, text will appear once around. Use canvas 2048x1024, painted white with slight noise/streaks, text drawn rotated? On a rocket, the name is usually vertical. Draw it rotated 90°.

Simpler: draw a canvas of 1024x1024: white background with subtle gray vertical streaks; a dark gray band at the top 6%; the US flag rectangle at ~55% height; text "FALCON 9" rotated 90° near the left. Map with repeat (1,1).

Hmm mapping: cylinder uv: u around circumference, v bottom→top (v=0 at bottom? CylinderGeometry v=0 at bottom? Yes, typically v goes 0 at bottom). With texture flipY, canvas top = v=1 = top of the rocket. So draw the band near the canvas top = top of stage. Fine.

- Interstage: cylinder radius 1.85, height 5, from 44 to 49, dark gray (0x2e3238) with slight metallic.
- Second stage: 49 to 58, white.
- Fairing: from 58 to 70: a cone/ogive. Use CylinderGeometry(1.85, 1.85, 4, 32) for 58-62, then LatheGeometry for the nose from 62 to 70 — an ogive. Use a LatheGeometry with points computed: radius from 1.85 at y=0 down to 0 at y=8, with a curve. Then position at y=62.

Let's do the fairing as one Lathe: from y=58 to 70, profile: r(y): constant 1.85 for the first 4 m, then ogive to 0 at top. Build points array.

LatheGeometry with points (Vector2(radius, y)) and 32 segments. Good.

Also add grid fins (4 small boxes) at y≈43 and landing legs? Keep it minimal.

Rocket total height 70. Good.

Rocket group position: (x, alt, 0), rotation: pitch about z axis? Pitch tilts toward +x, so rotation about z by -pitch? Rotating about +z by angle θ takes +y toward -x... Let's check: rotation about z by θ: x' = x cosθ - y sinθ; y' = x sinθ + y cosθ. A point at (0,1,0) → (-sinθ, cosθ, 0). So for tilting toward +x we need θ negative. So rotation.z = -pitch. Good.

Wait, but the visual might not need a perfect match to physics; yes use rotation.z = -pitch.

Also add slow roll? No.

Plume: attached to rocket group at base, pointing down. Since it's in the rocket group, it rotates with the rocket. Good.

Plume meshes:
- core: ConeGeometry(1.4, 20, 16, 1, true) flipped so wide end at bottom? The plume: narrow at nozzle, expanding downward. Cone with apex at the top (at nozzle) and base at bottom. ConeGeometry apex at +y/2. Flip via rotation.x = π (so apex points down)... Hmm we want the apex at the top (nozzle) and base (wide) below. Default cone: base at bottom, apex at top. So just position it so the apex is at y≈0 and the base at y=-20: center at y = -10. Default cone height h centered at 0: apex at +h/2, base at -h/2. So position.y = -h/2 puts apex at 0 and base at -h. 

Use open-ended cone (openEnded true) so we see inside? Use additive so back faces also render maybe. Set side: DoubleSide.

Colors: inner core white-yellow (0xfff4c0), outer orange (0xff7a1e), plus a larger faint cone (0xff4400 low opacity).

Set material blending: THREE.AdditiveBlending, depthWrite false, transparent true.

Use a ShaderMaterial for a radial/vertical gradient? Let's do MeshBasicMaterial with opacity and rely on layers + bloom. Good enough, plus flicker.

Mach diamonds: a few small spheres/rings along the core, or a couple of thin bright cylinders. Add 3 small spheres of bright white at y = -3, -7, -12. Additive.

Point light at the plume: PointLight(0xffb060, intensity, distance 500) at rocket base. Intensity varies with flicker and altitude. Use decay 2? With physical lights, intensity in candela. Let's use large numbers.

Also add a spotlight? Keep point light at the pad center to light the smoke.

Smoke particles: Sprites with a soft radial texture. Create pool of ~400 sprites. Each has position, velocity, life, size. Spawn at trench exits (x = ±50, y = 1, z = ±?) Actually flames exit along ±x from the trench. So spawn at (±55, 2, random ±8). Also spawn at the pad center.

Spawn rate: during t in [0.5, 25] sim seconds? But with 10x speed the liftoff passes quickly. Hmm. Since playback speed is 1 for t<10 then 10. Smoke needs to be visible during those 10 s at real-time, then the rocket is gone at t=10-15 quickly. Smoke continues to billow after (life ~ 20-30 s real time). Spawn based on simulation time (t < 20) and update with real delta time (scaled by speed?). Use sim time for spawn and real time for particle evolution? Particles should billow over ~20 s of wall time. Let's update particles with real delta (unscaled) so they look nice; spawn based on rocket sim time: while t < 25 spawn a number proportional to dt_sim.

Simpler: each frame, if sim.t < 30, spawn particles at a rate proportional to min(dtSim, 0.5)... Let's do: spawnAccumulator += dtSim * (sim.t < 25 ? 40 : 0) capped, spawn integer count, each with random direction. Actually, during t<10 speed is 1, so dtSim ~ 0.016 → 0.64 particles/frame. Over 10s → 400 particles. Then at speed 10, dtSim = 0.16 → 6.4/frame. Hmm. Let's spawn at rate 60/s sim during burn start (t<15) with a cap on pool.

Total pool 600 sprites. Fine.

Sprite material: SpriteMaterial with map = smoke texture, transparent, depthWrite false, color white, opacity per particle? SpriteMaterial opacity is per-material, so we'd need a material per sprite or use vertex colors... Sprites share material → same opacity for all. Alternative: use InstancedMesh with a plane billboard shader. Or create individual SpriteMaterials for each sprite (600 materials, each with its own texture — same texture object, fine). That's acceptable: 600 sprite materials, 600 sprites → 600 draw calls. Might be slow but ok-ish. Better: use a Points cloud with a custom shader and per-vertex size/alpha/color. That's efficient and looks soft. Let's do Points with ShaderMaterial:

attributes: position, size, alpha, color/heat.
vertex shader: gl_PointSize = size * (300.0 / -mvPosition.z) ... standard perspective sizing; also clamp to max point size (GPU limit ~ 1024 px? often 255 or 8192). Large close-up particles might exceed. We'll clamp.

Points with additive/normal blending and a soft radial alpha computed in the fragment shader (no texture needed): alpha = smoothstep(0.5, 0.0, dist) with fbm-ish noise. Good—"soft particles or sprites". A Points cloud qualifies as soft particles.

Let's do that: 
```ts
const smokeCount = 800;
positions: Float32Array(3*n)
sizes, alphas, tints
```
Material:
```glsl
uniform float uPixelRatio;
attribute float aSize;
attribute float aAlpha;
attribute vec3 aColor;
varying float vAlpha; varying vec3 vColor;
void main(){
  vec4 mv = modelViewMatrix * vec4(position,1.0);
  gl_Position = projectionMatrix * mv;
  float s = aSize * (300.0 / max(-mv.z, 1.0)); // size in world units mapped
  gl_PointSize = clamp(s, 0.0, 400.0);
  vAlpha = aAlpha; vColor = aColor;
}
```
Hmm the point size formula: to get a world-space size S at distance d, gl_PointSize = S * (canvasHeight / (2*d*tan(fov/2))). Let's use uniform uHeight and uFovFactor. Compute: pixelSize = S * uScale / -mv.z where uScale = (renderer height) / (2*tan(fov/2)). Pass uScale updated on resize.

Fragment: 
```glsl
float d = length(gl_PointCoord - 0.5);
float a = smoothstep(0.5, 0.15, d);
```
plus some noise for wispiness: use a hash of gl_PointCoord? Just use smoothstep. Add a soft inner variation with sin? Keep it simple but soft.

Also apply fog? Points shader custom won't have fog unless added. Add manual fog: uniform fogColor/fogDensity... For smoke near the pad at ≤300 m, fog is negligible. Fine.

Smoke color: white with a slight warm tint near the source (lit by flame). Set color per particle: near spawn warm (1.0,0.85,0.6), later white/gray.

Update: each particle has velocity, life. Alpha = fade in/out. Size grows.

Physics of the smoke: initial velocity outward along ±x at ~30-60 m/s, plus upward buoyancy ~ increasing over time, and drag. Ground roll: keep y near 2 while expanding along x, then rise.

Implement particle struct as arrays:
```ts
const pPos = Float32Array(n*3), pVel = Float32Array(n*3), pAge, pLife, pSize0...
```

Update with real dt.

OK.

Now the camera controller.

```
let camMode: 'pad'|'chase'; 
let blend = 0..1
```
Compute target camera pos & look target.

Pad mode: pos = (-65, 6, -55), look at (0, min(alt+20, 40), 0)? During countdown rocket at (0,0,0), look at (0, 30, 0). As it rises, keep looking at the rocket.

Chase mode: rocketPos + offset rotated? Use world offset (-40, 10, 55) → distance 68. Hmm but as the rocket pitches toward +x, we'd want to see it. Offset fixed in world: camera to the left/behind.

Let's compute a "forward" direction of the rocket: f = (sin(pitch), cos(pitch), 0). Camera position = rocketPos - f*60 + right*30 + up... Let's do:
```ts
const fwd = new THREE.Vector3(Math.sin(pitch), Math.cos(pitch), 0);
const side = new THREE.Vector3(0,0,1); // z axis
const camTargetPos = rocketPos.clone().addScaledVector(fwd, -40).addScaledVector(side, 55).add(new THREE.Vector3(0, 8, 0));
```
Distance = sqrt(40²+55²+8²) ≈ 68. Good (<100).

Look at rocketPos + fwd*20 (a bit above the base? The rocket's center is at +35 in local up). Look at rocketPos + fwd*30.

Smooth: use damping with elapsed real time:
```ts
const k = 1 - Math.exp(-3 * dt);
camera.position.lerp(desired, k);
lookTarget.lerp(desiredLook, k);
camera.lookAt(lookTarget);
```
But when the rocket is moving at 1700 m/s and we damp with k ~ 1-exp(-3*0.016)=0.047, the camera would lag ~ 1.7 km. Bad. So once blend reaches 1, we should snap the camera relative to the rocket (rigid follow) but smooth the orientation.

Better approach: compute desired camera pos; then:
```ts
if (blend < 1) camera.position.lerp(desired, ...) else camera.position.copy(desired)
```
Actually just use a strong damping only during the transition, and after blend>0.99 set position directly. Alternatively compute desired pos as rocketPos + offset and lerp with a very high k (like 1-exp(-20*dt)) so the lag is small (~85 m at 1700 m/s with k=0.27/frame → lag = v*dt/k ≈ 1700*0.016/0.27 ≈ 100 m). Acceptable-ish but adds distance. Let's do: during pad phase, damp; during chase, position = desired exactly (with the offset itself smoothed by damping of the blend). Use blend to interpolate between padCamPos (computed fresh each frame relative to the rocket) and chasePos.

Let's define:
- padDesired = fixed (-70, 8, -60) but raised as the rocket climbs? Keep it fixed; the rocket flies away upward. Look at the rocket always.
- chaseDesired = rocketPos + offset.

blend = smoothstep over alt: when alt > 90 (cleared the tower), blend increases over ~2 s real time. Use `blend = clamp((alt-90)/120, 0, 1)`? That's altitude-based, might jump quickly at 10x speed. Better use a time-based transition triggered when alt > 85: `chaseBlend += dt/2` clamped. But with speed 10, the rocket rises fast. Use altitude-based with smoothstep from alt 70 → 200 m. At speed 10, that's over ~1.5 s sim. Fine. Actually it makes the camera "travel with it" as it clears the tower. Good.

Then camera.position = lerp(padDesired, chaseDesired, blend). Since chaseDesired already includes the rocket position, the lerp will move the camera up.

But careful: when blend is small and the rocket is at high altitude, padDesired is far below → the camera would be looking at the rocket from very far. The blend increases quickly with altitude (70→200 m). Actually at speed 10, 200 m altitude is reached in ~? altitude after 10 s ≈ 0.5*2.9*100 = 145 m. Hmm at t=10 the rocket is already at 145 m; and the tower is ~90 m. So the transition happens around t≈7-9 s. With speed 1 until t=10, that's a few seconds of real time. OK.

But "once the rocket clears the tower the viewer travels with it" — good.

Also, the look target: lerp between the rocket and rocket+forward*30? Simplify: always look at rocketPos + fwd*25 (center of rocket, ~35 m up along the axis when the rocket is 70 m tall). Use fwd*35.

At high altitude, the camera looks at the rocket, so we see the rocket and the Earth below (since the camera is offset 55 m to the side, and looking at the rocket, the Earth is behind it). To show the curved Earth, maybe tilt the camera slightly? The camera offset has +8 y and the rocket is aligned with fwd; the view direction is roughly horizontal → the Earth's limb appears in the lower part of the frame if the rocket is near the center... The Earth is below, so the lower part of the frame would show the Earth. Good.

Let's use a camera FOV of 55.

Now the trail line rendering. Build a BufferGeometry with a fixed capacity, update positions from the trail array (subsampled). Also fade the line above ~40 km? Contrails stay in the sky and drift slowly. We'll show the line from the trail points below 30 km, white, opacity decreasing with altitude of the rocket.

Actually the trail is behind the rocket; draw all points but the material opacity depends on the camera altitude. Let's just draw it always with opacity 0.35 and a color white-blue. "Contrail stays in the sky and drifts slowly" — drift is hard; skip or add slight drift by offsetting old points? Skip.

Also for high altitude, the exhaust plume expands (vacuum plume). Scale plume length with alt.

Now, the sky/star update per frame from rocket altitude:
```ts
const alt = state.alt;
const u = THREE.MathUtils.clamp(alt / 100000, 0, 1);
sky.material.uniforms['rayleigh'].value = 2.0 * (1 - u) + 0.02;  // hmm
```
Actually to look right, keep some rayleigh until 20 km then drop. Use:
```ts
const atmosphere = Math.exp(-alt / 12000); // scale height ~ 8 km, but use 12 km for a slower fade
rayleigh = 0.2 + 2.0*atmosphere  → at alt=0: 2.2; at 100 km: 0.2.
```
Hmm, we want black at 100 km. rayleigh 0.2 still gives a blue glow. Let's do rayleigh = 2.6 * exp(-alt/9000) + 0.005. At 100 km: 2.6*e^-11.1 ≈ 0.00004 + 0.005 → nearly black. At 10 km: 2.6*0.33=0.86. Good.

turbidity = 8 * exp(-alt/6000) + 0.2? Turbidity mainly affects the haze near the horizon. Set to 8*exp(-alt/8000).

mieCoefficient = 0.005*exp(-alt/8000)+0.0001.

Also fog: scene.fog = FogExp2(0xa8c8e0, density). density = 0.00035 * exp(-alt/12000)? Actually aerial perspective at ground: density ~0.00012 gives visibility ~8 km (e^-1 at 8 km). Let's use 0.00014 at ground, dropping to 0 above 30 km.

Careful: fog affects the Earth sphere at distance; if fog density is 0.00014 and the Earth sphere horizon at 1100 km, it'd be fully fogged (white). At high altitude we set fog ~0, so the Earth appears clearly. Good. But at 100 km altitude, fog density should be ~0. Yes.

But the fog color at high altitude should be black? Fog color matters for distant objects; with density 0 it doesn't matter.

Also, the sky dome rendered with depthTest false ignores fog. Good.

Stars: opacity = smoothstep(70km → 120km). Material opacity.

Now the overlay UI: create a div with absolute positioning, monospace font, white text, background rgba(0,0,0,0.35), padding. Append to document.body. Update each frame: T+mm:ss.s, alt km, velocity m/s, speed x.

Buttons container: three buttons "x1","x10","x30".

Also maybe a pause button? Not required. Keyboard keys '1','2','3'.

Let's write the code.

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
```

Note: Sky type — in recent three.js, `Sky` is a class extends Mesh. `sky.material` is typed as Material in TS? The addon d.ts declares `Sky extends Mesh<BoxGeometry, SkyShaderMaterial>`? Hmm. In three's types (three-stdlib? no, official three types from @types/three), the addon `Sky` has `material` typed as `ShaderMaterial`. Actually the official three package ships its own types in recent versions (r160+ has JSDoc-generated .d.ts? no). Most typings come from @types/three which declares `export class Sky extends Mesh { material: ShaderMaterial; ... }`? Not sure.

To be safe, access uniforms via a cast:
```ts
const skyMat = sky.material as THREE.ShaderMaterial;
const uniforms = skyMat.uniforms as Record<string, THREE.IUniform>;
```
Then `uniforms['rayleigh'].value = ...`. Since IUniform value is any, assignment is fine.

Hmm, with strict mode, indexing `uniforms['turbidity']` returns IUniform (not undefined) unless noUncheckedIndexedAccess. tsc --strict doesn't include noUncheckedIndexedAccess. Good.

Let's be careful with `sky.scale.setScalar(450000)`.

Now let's write the code, careful with types.

Potential strict issues:
- `geo.attributes.position` is `BufferAttribute | InterleavedBufferAttribute`; need cast to BufferAttribute for setY? Actually both have setY? InterleavedBufferAttribute doesn't have setY? It does have setX/setY/setZ I think. But typing: `const pos = geo.attributes.position as THREE.BufferAttribute;` fine.
- Event handlers typed.
- Non-null assertions for getElementById avoided by creating elements.

Let's write.

```ts
const renderer = new THREE.WebGLRenderer({ antialias: true, logarithmicDepthBuffer: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.9;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
```

Note: with EffectComposer + OutputPass, setting renderer.outputColorSpace is fine.

Scene, camera:
```ts
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(55, window.innerWidth/window.innerHeight, 0.5, 5e7);
camera.position.set(-70, 8, -60);
```

Fog:
```ts
const fogColor = new THREE.Color(0xa9c4d8);
scene.fog = new THREE.FogExp2(fogColor.getHex(), 0.00014);
```
Hmm FogExp2 constructor takes color as number or Color. Use `new THREE.FogExp2(0xa9c4d8, 0.00014)`.

Sky:
```ts
const sky = new Sky();
sky.scale.setScalar(450000);
const skyUniforms = (sky.material as THREE.ShaderMaterial).uniforms;
skyUniforms['turbidity'].value = 8; ...
scene.add(sky);
```
Also set sky.renderOrder = -1000 and material depthWrite false, depthTest false? Sky's material is created with side: BackSide, depthWrite: false. depthTest default true. If depthTest true and it draws first with nothing in the depth buffer, it will pass. renderOrder -1000 ensures it draws first among opaque objects? Actually renderOrder affects sorting within the same "group" (opaque objects sorted by renderOrder, then by material). Sky is opaque (transparent false). So with renderOrder -1000 it draws first. Then everything else draws over it. Good, no need to disable depthTest. But it writes depth? depthWrite false so no. Good.

But the sky mesh is centered at the origin, and the camera moves up to 400 km altitude, far outside the 450 km box? At 450,000 m scale, the box half-size is 225 km... The camera at 400 km would be outside the box → we'd see the front faces (BackSide → invisible). So I should move the sky to follow the camera each frame: `sky.position.copy(camera.position)`. Yes, do that in the render loop before rendering. Good.

Sun direction: 
```ts
const sunDir = new THREE.Vector3().setFromSphericalCoords(1, THREE.MathUtils.degToRad(90 - 38), THREE.MathUtils.degToRad(150));
```
Spherical coords: phi measured from +y. phi = 90-elevation. so elevation 38° → phi 52°. theta azimuth.

Set skyUniforms['sunPosition'].value.copy(sunDir).

DirectionalLight: position = sunDir * 500; target at (0,0,0). shadow camera ortho.

Also add a HemisphereLight for ambient sky fill (intensity 0.4, sky color pale blue, ground color greenish). And maybe an ambient light small.

Now, the terrain.

```ts
function makeScrubTexture(): THREE.CanvasTexture { ... }
```

Canvas size 2048.

Draw:
- fill with ocean blue at top region? Let's define the canvas where y=0 (top) = +z (far/east ocean), y=height = -z (inland).

Plan: coastline at canvas y = 0.42*H (i.e., the ocean occupies the top 42% = far +z side beyond ~ (0.5-0.42)*40000... let's compute: canvas v coordinate: v = 1 - y/H. World z = (v - 0.5)*size? Let's derive: v=1 → z=+20km; v=0 → z=-20km. So z = (v-0.5)*40000. Canvas y = (1-v)*H → v = 1 - y/H. z = (0.5 - y/H)*40000.

Coastline at y = 0.42H → z = (0.5-0.42)*40000 = 3200 m. So ocean for z > 3.2 km. Good—ocean visible beyond 3.2 km, horizon at ~8 km from a 6 m camera. 

Draw land below the coastline: green scrub with blotches, darker patches, small lakes? Draw random noise rectangles/circles. Draw roads: dark gray lines crossing.

Then ocean above coastline: gradient blue from #2f5f86 near shore to #18405f far, with subtle wave stripes. Add a beach strip (sand) along the coast.

Since the earth sphere is also visible beyond the terrain patch, make its material a similar ocean blue so it blends.

Also we should add the "aerial perspective": the fog handles it.

Now vegetation: create instanced bushes near the pad, using a simple IcosahedronGeometry flattened, dark green, with random positions within 600 m, avoiding the pad area. 400 instances.

Also a few tall trees/palms? Keep bushes.

Buildings: 5-8 boxes with gray/white materials at various positions 300-800 m away. Add a couple of hangars (large boxes).

Roads: thin boxes (BoxGeometry) at y=0.5 with dark asphalt, e.g., 2 roads. Actually place them as flat planes slightly above terrain — but terrain is curved (sags). At 500 m the sag is 0.02 m — negligible. Use planes at y=0.05 with polygonOffset. Fine.

Now the pad:
```ts
const padGroup = new THREE.Group();
const concreteMat = new THREE.MeshStandardMaterial({ map: concreteTex, roughness: 0.9, metalness: 0.0, color: 0xbdbdb5 });
```
Concrete texture canvas: gray with noise, cracks, stains.

Pad slabs:
- left: BoxGeometry(140, 1.2, 55) at (0, -0.6, -34) ... wait pad is 120 x 120. Let's make the pad 140 (x) × 110 (z), with a trench of width 20 in z centered at z=0.

Slab A: size (140, 1.2, 45) center z = -32.5 (from -55 to -10).
Slab B: same at z = +32.5.
Trench floor: BoxGeometry(140, 0.4, 20) at y=-1.2+0.2 = -1.0? Ground at y=0. Hmm, I set the terrain at y=0 (approximately). Let's make the pad top at y = +1.2 (a raised concrete slab), with the terrain at y=0. The rocket base sits at y=1.2. Hmm, then alt should be measured from the pad top. The rocket world y = alt + padTop. And the sim alt is height above the pad. That's fine — just add PAD_TOP when placing.

Let's simplify: pad top at y = 0, terrain at y = -1.2. Then the terrain plane y offset = -1.2 + curvature. And the "ground" for buildings is y=-1.2. Rocket base at y=0 exactly. Trench floor at y=-2.5.

Terrain displacement: y = -1.2 - r²/(2R).

OK let's do the terrain patch with a base offset of -1.2.

Slabs: pad top at 0, thickness 1.2, so boxes centered at y=-0.6.
Trench between them: floor at y=-2.2, with side walls being the slab sides (visible). Add a flame deflector wedge? skip.

Also add a launch mount: a small steel structure under the rocket? The rocket sits over the trench. Real Falcon 9 sits on a mount with a hold-down. Add 4 small pillars + a ring at y=0..? Let's add a simple strongback/mount: a box at y=-1..0? Skip; the rocket base at y=0 over the trench looks like it's floating over the trench. Add a launch mount table: 4 legs from the trench floor up to y=0 around the rocket (at ±3 m) with a square frame. Let's add a dark steel frame: a box (10 x 0.6 x 10) at y=-0.3 with a hole? No holes. Instead, 4 legs (boxes 0.8x2.2x0.8) at the corners (±4, -1.1, ±4) and 4 beams at y=-0.3 forming a square. Rocket sits at the center on top of the frame. Visually fine.

Launch tower: at x = -8? Real Falcon 9 has the strongback tower next to it and a fixed service structure. Build a lattice tower 90 m tall at (x=-10, z=0), footprint 6x6. Vertical columns at corners, horizontal rings every 5 m, diagonal braces. Add a hammerhead crane at the top maybe.

Lightning masts: 3 masts at radius ~120 m, height 110 m, thin lattice (simplified as 3 columns? just a tapered pole with a crossbar). Let's do simple: cylinder radius 0.6 tapering, plus a catenary wire? Skip the wires.

Let's write helper `makeLattice(width, height, levels, material)`.

For each level: 4 horizontal beams (boxes) connecting corners; diagonals on each of 4 faces; 4 vertical columns.

Implementation with a group of boxes:
```ts
function latticeTower(w: number, h: number, step: number, mat: THREE.Material): THREE.Group {
  const g = new THREE.Group();
  const beam = 0.25;
  const half = w/2;
  const corners: [number, number][] = [[-half,-half],[half,-half],[half,half],[-half,half]];
  for (const [cx, cz] of corners) {
     const col = new THREE.Mesh(new THREE.BoxGeometry(beam, h, beam), mat);
     col.position.set(cx, h/2, cz);
     col.castShadow = true; g.add(col);
  }
  const n = Math.floor(h/step);
  for (let i=1;i<=n;i++){
    const y = i*step;
    // horizontal beams on 4 sides
    for (let s=0;s<4;s++){
      const a = corners[s], b = corners[(s+1)%4];
      const dx = b[0]-a[0], dz = b[1]-a[1];
      const len = Math.hypot(dx,dz);
      const geom = new THREE.BoxGeometry(len, beam, beam);
      const m = new THREE.Mesh(geom, mat);
      m.position.set((a[0]+b[0])/2, y, (a[1]+b[1])/2);
      m.rotation.y = Math.atan2(-dz, dx); // orient along the side
      ...
    }
    // diagonals
  }
}
```
Rotation: a box along x-axis rotated by angle θ about y gives direction (cosθ, 0, -sinθ). To point along (dx, dz), need cosθ = dx/len, -sinθ = dz/len → θ = atan2(-dz, dx). Good.

Diagonals: from corner a at level y-step to corner b at level y. Direction vector (dx, step, dz), length = hypot(len, step). Need a rotation that aligns the box's x-axis with that direction: use quaternion setFromUnitVectors(new Vector3(1,0,0), dir.normalize()). Good, simpler for all beams.

Let's write a helper `beam(a: Vector3, b: Vector3, thick, mat)` that creates a box of length |b-a| and orients it via quaternion.

```ts
function makeBeam(a: THREE.Vector3, b: THREE.Vector3, t: number, mat: THREE.Material): THREE.Mesh {
  const dir = new THREE.Vector3().subVectors(b,a);
  const len = dir.length();
  const geo = new THREE.BoxGeometry(len, t, t);
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.copy(a).addScaledVector(dir, 0.5);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(1,0,0), dir.clone().normalize());
  mesh.quaternion.copy(q);
  mesh.castShadow = true;
  return mesh;
}
```
Careful with degenerate dir (len 0) → normalize gives NaN. Ensure a≠b.

Use this for the tower, masts, and maybe the launch mount.

Number of beams: tower 90 m tall, step 6 → 15 levels × (4 horizontal + 4 diagonal + ... ) = ~120 beams, times 2 for diagonals per face → ~200 meshes. Plus masts (3 × ~60 beams). ~400 meshes with shadows. Might be heavy but OK. Let me reduce: tower step 7.5 m → 12 levels. Masts step 10 → 10 levels, each with 4 columns + 4 horizontals + 4 diagonals = ~50 per mast ×3 = 150. Total ~350 meshes. Shadow map rendering with 350 draw calls per frame is fine-ish. Maybe merge geometries to be safe. Let's use mergeGeometries from BufferGeometryUtils — but I need to be careful about types (mergeGeometries returns BufferGeometry | null). Then one mesh per tower. That's much better for perf.

```ts
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
```
Build array of geometries transformed, then merge, then one mesh.

Hmm, mergeGeometries requires all geometries have the same attributes; BoxGeometry all have position/normal/uv. But they must also have the same index-ness. BoxGeometry is indexed. Fine.

Let's write:
```ts
function beamGeometry(a: THREE.Vector3, b: THREE.Vector3, t: number): THREE.BufferGeometry {
  const dir = new THREE.Vector3().subVectors(b, a);
  const len = dir.length();
  const geo = new THREE.BoxGeometry(len, t, t);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(1,0,0), dir.normalize());
  const m = new THREE.Matrix4().compose(new THREE.Vector3().copy(a).addScaledVector(dir, len/2), q, new THREE.Vector3(1,1,1));
  ...
}
```
Careful: dir was normalized by `dir.normalize()` inside setFromUnitVectors arg — I passed dir.normalize() which mutates dir. So use a clone for the midpoint before normalizing. Let me write carefully:

```ts
const dir = new THREE.Vector3().subVectors(b, a);
const len = dir.length();
const mid = new THREE.Vector3().copy(a).addScaledVector(dir, 0.5);
const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(1,0,0), dir.clone().normalize());
const mat4 = new THREE.Matrix4().compose(mid, q, new THREE.Vector3(1,1,1));
const geo = new THREE.BoxGeometry(len, t, t);
geo.applyMatrix4(mat4);
return geo;
```
Then merge. `mergeGeometries(arr, false)` returns BufferGeometry | null; handle null with a fallback.

OK. Also add uv attributes? merge requires matching attributes; all BoxGeometry have position, normal, uv. Good.

Now, the rocket.

Let me define ROCKET_H = 70, R_R = 1.85.

Rocket group:

```ts
const rocketGroup = new THREE.Group();
scene.add(rocketGroup);
```

Materials:
- white: MeshStandardMaterial({ map: bodyTexture, color 0xffffff, roughness 0.4, metalness 0.05 })
- dark: color 0x2a2d33, roughness 0.55, metalness 0.3
- metal: color 0x8a8f96, metalness 0.9, roughness 0.35

Body texture: canvas 1024 (w) x 1024 (h). Actually for a cylinder the u wraps; width should be ~2× height? Circumference = 2π*1.85 = 11.6 m; stage height 40 m → aspect 0.29. Canvas 512 x 1024 with u across the circumference and v along the height. Draw:
- fill white (#f2f2ef)
- subtle vertical streaks (soot) gray low alpha
- black band? The interstage is separate. Draw a dark band at v near the top (canvas y=0..40 = top of stage).
- The flag: at canvas y ≈ 0.55*H, x ≈ 0.2*W: draw the US flag: blue canton + red/white stripes.
- Text "FALCON" rotated 90°, dark gray, at x≈0.55W.

Because the texture wraps, the flag will appear on one side. Fine.

Let's draw using the 2D context with type CanvasRenderingContext2D.

Drawing text rotated: ctx.save(); ctx.translate(x,y); ctx.rotate(Math.PI/2); ctx.fillText('FALCON 9', 0, 0); ctx.restore();

Now build the rocket:

```ts
function addCyl(group, rTop, rBot, h, y0, mat) {...}
```
Simplify with explicit code.

- nozzles: 9 cone meshes.
- engine section: cylinder(1.85,1.85,4) at y=2.
- stage1: cylinder(1.85,1.85,40) at y=24 (4..44), using bodyTexture.
- interstage: cylinder(1.85,1.85,5) at y=46.5, dark.
- stage2: cylinder 49..58: at y=53.5, white plain.
- fairing: lathe from 58 to 70.

Grid fins: 4 boxes (1.2 x 0.15 x 0.9) at y=43, radius 1.9, around.

Also, the "darker band" - maybe a black stripe on the stage-1 near the top. Add a thin cylinder of radius 1.87, height 1.2 at y=43.5, dark gray.

Landing legs: skip.

Also the "Falcon-9-like" has a white body; ok.

Rocket group origin at base y=0; set rocketGroup.position.set(px, py, 0) where py = alt (pad top at 0).

Now the plume group attached to rocketGroup at y=0.2.

```ts
const plume = new THREE.Group();
rocketGroup.add(plume);
```
Meshes:
- core: ConeGeometry(1.2, 18, 20, 1, true), material additive, color 0xfff2cf, transparent, opacity 0.95, depthWrite false, side DoubleSide. position.y = -9.
- mid: ConeGeometry(2.2, 30, 20, 1, true), color 0xffa63d, opacity 0.6, position.y=-15.
- outer: ConeGeometry(3.4, 45, 20,1,true), color 0xff5a1e, opacity 0.3, y=-22.
- Mach diamonds: 4 small spheres at y=-3,-6,-10,-14 with radius 0.55, additive white, opacity 0.8. Actually diamonds are inside the plume; ok.

But since the plume is a cone with apex at top, and the rocket is 3.7 m in diameter, the core radius 1.2 at the base going down. Hmm real plume from 9 engines is wide. Fine.

Scale the plume with altitude: plume.scale.set(1 + alt/40000 * 2, 1 + alt/30000*2, ...). Let's define plumeScaleY = 1 + alt/25000 (at 100 km → 5x) and width 1 + alt/60000.

Also flicker: scale noise and light intensity.

Plume visible only while t < burnEnd + a bit? After the burn ends, the plume should disappear (engine off). Set plume.visible = sim.t < 205.

Point light: 
```ts
const flameLight = new THREE.PointLight(0xffb066, 0, 1200, 2);
flameLight.position.set(0, -4, 0); // relative to rocket? add to scene and update world pos
```
Add to rocketGroup at y=-3 so it moves with the rocket. Intensity flickers. With decay 2 and 1200 m range... Intensity in candela; for it to light the pad at 30 m, need intensity ~ 30² * something. Let's just use intensity ~ 30000 with decay 2 (physical). At 30 m: 30000/900 = 33 lux-ish. Fine.

Shadow casting from point light: skip (expensive).

Also a second light near the pad center (0, 3, 0) for the smoke, intensity flickering.

Now smoke spawn positions: at trench exits (±70, -2, 0) and along the trench.

Let's implement the smoke system:

```ts
const SMOKE_MAX = 900;
const sPos = new Float32Array(SMOKE_MAX*3);
const sSize = new Float32Array(SMOKE_MAX);
const sAlpha = new Float32Array(SMOKE_MAX);
const sColor = new Float32Array(SMOKE_MAX*3);
const sVel = new Float32Array(SMOKE_MAX*3);
const sAge = new Float32Array(SMOKE_MAX);
const sLife = new Float32Array(SMOKE_MAX);
const sSize0 = new Float32Array(SMOKE_MAX);
const sAlive = new Uint8Array(SMOKE_MAX);
let smokeCursor = 0;
```
Geometry with attributes position (dynamic), aSize, aAlpha, aColor.

Update loop: for each alive particle: age += dt; if age > life → alive=0, alpha=0.
position += vel*dt; vel.y += buoyancy*dt (say 3 m/s²) ; drag: vel *= exp(-dt*0.5). Size grows: size = size0 * (1 + age*0.8). alpha = smoothstep fade in/out.

Spawning: at spawn, position near trench exit, vel outward (along ±x) 25-60 m/s plus randomness, plus a slight upward.

Colors: warm near spawn.

Geometry attribute updates flagged needsUpdate every frame. 900 particles = fine.

Points material shader with attributes. Use THREE.Points and ShaderMaterial with transparent, depthWrite false, blending NormalBlending (smoke should be opaque-ish white; additive would glow). Use normal blending with white color. For warm-lit parts, color near orange.

But with normal blending and overlapping particles with depthWrite false and no sorting, it's fine.

Actually for a volumetric look, we might use a combination: normal blending white smoke. Good.

Fragment:
```glsl
varying float vAlpha;
varying vec3 vColor;
void main() {
  vec2 p = gl_PointCoord - 0.5;
  float d = length(p);
  float a = smoothstep(0.5, 0.05, d);
  if (a <= 0.001) discard;
  gl_FragColor = vec4(vColor, a * vAlpha);
}
```
Add a bit of inner texture: `a *= 0.75 + 0.25*sin(p.x*20.0)*sin(p.y*20.0);` maybe too noisy. Use smoothstep only.

Need `#include <colorspace_fragment>`? With a custom ShaderMaterial output and OutputPass, we should output linear color. vColor is set in linear (we set via Color values). Since OutputPass does tone mapping + sRGB conversion. Fine, just output vec4(vColor, ...).

But wait: EffectComposer render targets — with OutputPass, the first pass renders in linear space to a float/half-float target. OK.

Hmm, ShaderMaterial without `toneMapped` considerations: custom materials aren't tone mapped by the renderer, but OutputPass does the tone mapping on the whole image. Good.

Now the trail:

```ts
const trailGeom = new THREE.BufferGeometry();
const TRAIL_MAX = 6000;
const trailPositions = new Float32Array(TRAIL_MAX*3);
trailGeom.setAttribute('position', new THREE.BufferAttribute(trailPositions, 3));
trailGeom.setDrawRange(0,0);
const trailMat = new THREE.LineBasicMaterial({ color: 0xdfe8f0, transparent: true, opacity: 0.55 });
const trailLine = new THREE.Line(trailGeom, trailMat);
trailLine.frustumCulled = false;
scene.add(trailLine);
```
Each frame update: sample trail with a stride to keep ≤ TRAIL_MAX points.

Contrail should start at the pad and follow. When the rocket is at 100 km, the trail is a long line. Fine.

Update the trail line each frame using the sim trail and rocket position.

Stride: step = max(1, ceil(trail.length / TRAIL_MAX)).

Now the render loop.

```ts
let last = performance.now();
let firstFrame = true;
renderer.setAnimationLoop(() => {
  const now = performance.now();
  const dtReal = Math.min((now - last)/1000, 0.1);
  last = now;
  const dt = Math.min(dtReal, 1/30);
  if (!rocket.paused) {
    const sp = currentSpeed(rocket.t);
    rocket.step(dt * sp);
  }
  updateScene(dtReal, dt);
  composer.render();
  if (firstFrame) { firstFrame = false; (window as any).__ready = true; }
});
```

Hmm "After the first frame is rendered, set __ready = true". Good.

updateScene: rocket transform, plume, smoke, camera, sky, stars, trail, overlay.

Now, the camera near plane: 0.5 m at 70 m distance fine.

Let me now handle the "speed" in the render loop: `step(min(delta,1/30) * speed)`. Use state().speed.

Overlay updates with state.

Keyboard:
```ts
window.addEventListener('keydown', (e) => {
  if (e.key === '1') userSpeed = 1;
  else if (e.key === '2') userSpeed = 10;
  else if (e.key === '3') userSpeed = 30;
});
```
Buttons: three buttons with onclick.

Also add a pause toggle via space? Not required but nice. "paused: boolean (when true, the render loop does not call step())". Add key 'p' toggles. Fine.

Now, `(window as any).__rocket = rocket;` etc.

Now the physics step implementation details:

```ts
const G0 = 9.81, EARTH_R = 6371000, M0 = 550000, M_DRY = 220000, BURN = 200;
const T0 = 1.3 * M0 * G0;

function massAt(t: number): number {
  if (t >= BURN) return M_DRY;
  return M0 + (M_DRY - M0) * (t / BURN);
}
function gravityAt(h: number): number {
  const r = EARTH_R / (EARTH_R + h);
  return G0 * r * r;
}
function pitchAt(t: number): number {
  if (t <= 10) return 0;
  if (t <= 150) {
    const u = (t - 10) / 140;
    return 0.5 * u * u * (3 - 2 * u);
  }
  return 0.5 + 0.5 * (1 - Math.exp(-(t - 150) / 100));
}
```

Wait smoothstep u²(3-2u) at u=1 → 1 → 0.5 rad. Good.

step:
```ts
step(dt: number) {
  if (!(dt > 0)) return;
  let remaining = Math.min(dt, 3600); // cap? maybe not
  while (remaining > 1e-9) {
    const h = Math.min(remaining, 0.02);
    const t = this.t;
    const m = massAt(t);
    const pitch = pitchAt(t);
    let thrust = 0;
    if (t < BURN) {
      thrust = Math.min(T0, 3 * m * G0);
    }
    const tv = thrust * Math.cos(pitch);
    const th = thrust * Math.sin(pitch);
    const g = gravityAt(this.alt);
    const ay = tv / m - g;
    const ax = th / m;
    this.vy += ay * h;
    this.vx += ax * h;
    this.alt += this.vy * h;
    this.x += this.vx * h;
    if (this.alt < 0) { this.alt = 0; if (this.vy < 0) this.vy = 0; }
    this.t += h;
    this.acc = ay;
    remaining -= h;
  }
  this.trail.push({ x: this.x, y: this.alt, z: 0 });
}
```
Note: mass should be computed with the time at the start of the substep. Fine.

acc = net vertical acceleration from the last substep. Good.

Wait: at t=0 before burn, thrust = min(T0, 3*m*G0) = min(7.014e6, 16.19e6) = 7.014e6, m=550000 → a = 12.754, minus g=9.81 → 2.94. Good.

Also `speed` in state. Also make `paused` a property of the rocket object.

Type declaration for window assignment: `(window as any)`.

Now, careful: the rocket object needs to be typed as an interface with methods. Let's define:

```ts
interface RocketSim {
  t: number;
  alt: number;
  vx: number;
  vy: number;
  acc: number;
  paused: boolean;
  trail: { x: number; y: number; z: number }[];
  reset(): void;
  step(dt: number): void;
  state(): { t: number; alt: number; vel: number; acc: number; pitch: number; speed: number };
}
```

Implementation with `this` — using an object literal with methods referencing `this` typed as RocketSim. In strict mode, object literal methods have `this` typed contextually. Should be fine.

Hmm: `this.trail.push(...)` with `this` typed as the object literal's inferred type — TypeScript infers `this` for methods in object literals when the object is annotated? If I annotate `const rocket: RocketSim = { ... }`, contextual typing gives `this: RocketSim`. Yes.

But `reset()` needs to clear trail keeping the same array: `this.trail.length = 0;`.

Now the visual rocket position comes from state: use rocket.x (horizontal). Add `x` to the sim but not required in state(). It's fine to have extra fields.

Now camera code.

```ts
let padCam = new THREE.Vector3(-70, 9, -62);
const lookAtPoint = new THREE.Vector3(0, 30, 0);
```
Each frame:
```ts
const s = rocket.state();
const rp = new THREE.Vector3(rocket.x, rocket.alt, 0);
const fwd = new THREE.Vector3(Math.sin(s.pitch), Math.cos(s.pitch), 0);
const chasePos = rp.clone().addScaledVector(fwd, -45).add(new THREE.Vector3(0,0,60)).add(new THREE.Vector3(0, 6, 0));
```
Distance: sqrt(45²+60²+6²)= ~75 m. Good.

blend:
```ts
const blendTarget = THREE.MathUtils.smoothstep(s.alt, 80, 260); // 0..1
chaseBlend += (blendTarget - chaseBlend) * (1 - Math.exp(-dtReal * 2));
```
Hmm just use blendTarget directly with damping.

camera.position.lerpVectors(padCamPos, chasePos, chaseBlend) — but padCamPos is fixed while the rocket rises; at blend 0.5 the camera is halfway. Fine.

Actually a better approach: padCamPos could be "look at the rocket from the pad" — as the rocket ascends, the camera stays at the pad and pans up. Then the transition to chase is a big jump from ~(0,10,0) to a point near the rocket at 150 m altitude — that's a rapid move. With damping over ~2 s it will look like a smooth travel. Acceptable.

Let's add a slight damping to the camera's final position for smoothness:
```ts
const desired = new THREE.Vector3().lerpVectors(padPos, chasePos, blend);
camera.position.lerp(desired, 1 - Math.exp(-dtReal * 4));
```
But then in chase mode the lag at high speed is huge. Hmm. Compromise: apply the damping only when the rocket speed is low. Use: `const smooth = blend < 0.999 ? 1 - Math.exp(-dtReal*5) : 1;` and once blend = 1, snap. But blend is computed with smoothstep(alt, 80, 260), and it reaches 1 at 260 m altitude. Then the camera snaps (no lag). Since the rocket is within a few frames near 260 m... it might jump. But at blend ~1 the desired position is already close to the camera position because we lerped with damping. Actually if the camera was damping and blend reached 1 abruptly, the desired position is now chasePos, and the camera lags behind → snapping would cause a jump. Let's keep damping always but with a rate scaled: use `1 - Math.exp(-dtReal * 6)` normally. In chase, the rocket moves at ~1700 m/s at high altitude. The camera lags by v/k where k=6 → 280 m. That exceeds "within about 100 m".

Solution: make the chase camera position derived relative to the rocket in a "co-moving frame" — i.e., always snap to chasePos once blend > 0.99, and rely on the blend damping for smoothness during the transition. The discontinuity: when blend reaches 0.99, the camera position is ~ chasePos already (since desired ≈ chasePos when blend ≈ 1 and the camera has been tracking). The residual lag is ~ v/k where v at 260 m altitude is maybe 80 m/s, k=6 → 13 m. Negligible jump. Good.

So:
```ts
const rate = 6;
const k = 1 - Math.exp(-dtReal * rate);
camera.position.lerp(desiredPos, chaseBlend > 0.98 ? 1 : k);
```
Hmm when blend < 0.98 we damp, giving a lag of v/k. At alt 260 m, v≈80 → 13 m lag, fine. And the look target similarly damped, with snap when blend>0.98.

Actually, simpler: compute desired, then camera.position.copy(desired) if blend>0.98 else lerp. Fine.

Look target: rp + fwd*35 (the rocket mid). Smooth similarly.

Now, is the camera inside the plume? The chase offset has -45 along fwd (below the rocket) and +60 in z. Should be fine.

Also for the pad camera, the rocket at t=0 is 70 m tall; camera at (-70, 9, -62) distance ~93 m, looking at (0,35,0). FOV 55 → the 70 m rocket at 93 m distance subtends ~42° — good.

Now, plume/smoke lighting etc.

Let's write the code fully now, carefully.

Additional consideration: `THREE.MathUtils.smoothstep(x, min, max)` exists. Yes.

Sky uniforms update each frame:
```ts
const a = Math.max(0, rocket.alt);
const atm = Math.exp(-a / 9000);
skyU['rayleigh'].value = 0.02 + 2.4 * atm;
skyU['turbidity'].value = 0.4 + 7.6 * atm;
skyU['mieCoefficient'].value = 0.0005 + 0.0045 * atm;
```
Hmm at ground atm=1: rayleigh 2.42, turbidity 8, mie 0.005. Good. At 100 km: atm≈0 → rayleigh 0.02, turbidity 0.4, mie 0.0005 → dark.

But the Sky shader also has an exposure-ish parameter? It's fine.

Actually the Sky shader output might be very bright near the sun; with bloom threshold 0.9 the sun could bloom. Acceptable.

Stars: Points with random positions on a sphere radius 400000, material PointsMaterial size 300 (world size? PointsMaterial size is in pixels by default unless sizeAttenuation... with sizeAttenuation true (default), size is in world units scaled). Use a custom shader? Simpler: PointsMaterial with sizeAttenuation: false and size: 1.6 (pixels). Then it's screen-space constant. Good.

Stars should be attached to the camera position: set stars.position.copy(camera.position) each frame.

Star opacity: `THREE.MathUtils.smoothstep(alt, 60000, 110000)`. At alt 0-60 km → 0 (invisible). Good. Also fade with the sun? Not needed.

Stars material: transparent, opacity, depthWrite false, depthTest false? If depthTest true and stars are drawn behind the sky? The sky has renderOrder -1000 and is drawn first with depthWrite false, so no depth is written; stars with depthTest true would pass. But the stars' geometry at radius 400000 centered on the camera is inside the sky box (450000 half-size? scale 450000 → box of size 450000? Sky geometry is BoxGeometry(1,1,1) scaled by 450000 → half-extent 225000). Stars at 400000 would be outside the sky box - but since the sky doesn't write depth, the stars still render. OK. Just set stars.renderOrder = -999 and depthTest false to be safe.

Earth sphere: renderOrder default. Fine.

Wait, there's an issue: the sky is drawn first with depthWrite false, but it still might occlude stars if the stars render first. Setting renderOrder: sky=-1000, stars=-999 ensures sky then stars. Both with depthWrite false. Good. And they'd both be overwritten by the Earth/terrain.

Also the Earth sphere at high altitude: with the camera at 100 km, the sphere's near surface is 100 km away, the horizon ~1100 km away. Fog with density ~0 at that altitude. Good.

Now the "curve of the Earth" - the sphere gives it.

One risk: The terrain patch (flat-ish, 40 km) at high altitude will look like a floating square. With fog density going to 0 at high altitude, the square patch will be visible. Hmm. Mitigate by making the terrain patch color match the ocean/land sphere and by keeping some haze. Or attach the terrain patch to the sphere curvature perfectly (we do the curvature formula, so it matches the sphere almost exactly!). Since y = -1.2 - r²/(2R) is the same as the sphere surface (approximately) — a sphere of radius R centered at (0,-R-1.2,0) has surface y = -1.2 - (R - sqrt(R²-r²)) ≈ -1.2 - r²/(2R). So it matches closely. Great, the terrain patch will hug the sphere. Then the color mismatch at the patch edge (green vs ocean blue) is the coastline. Actually the terrain texture includes the ocean on the far side. Good.

Hmm but the terrain patch is 40 km and its texture ocean part is only from z>3.2 km to 20 km. Beyond the patch edge the sphere is ocean-blue. OK.

Let's set the sphere's material color to match ocean deep blue (#1b3f63) with roughness 1, metalness 0. And add subtle clouds? Maybe add a separate cloud layer? Skip.

But wait: the Earth sphere will be visible from the ground? It's under the terrain patch, but for distances beyond 20 km it's above the terrain... hmm the terrain patch only covers ±20 km. Beyond that, we see the sphere surface (curving down). At ground level with a camera at 9 m, the horizon is at sqrt(2*R*h) = sqrt(2*6.37e6*9) ≈ 10.7 km. So beyond 10.7 km we only see sky. So no issue. From the air, the sphere shows ocean blue. Good.

Alright. But careful about the near plane 0.5 and logarithmic depth: fine.

Let's write the code.

For the terrain texture, drawing with a canvas:

```ts
function makeTerrainTexture(): THREE.CanvasTexture {
  const S = 2048;
  const c = document.createElement('canvas');
  c.width = S; c.height = S;
  const ctx = c.getContext('2d')!;
  // ocean gradient top
  const grad = ctx.createLinearGradient(0, 0, 0, S*0.45);
  grad.addColorStop(0, '#123456');
  grad.addColorStop(1, '#2a5f80');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, S, S);   // fill whole with ocean first
  // land
  ctx.fillStyle = '#3f5230';
  ctx.fillRect(0, S*0.42, S, S*0.58);
  // coastline wavy: draw sand strip
  ...
}
```
Wait: canvas top = far (+z) = ocean. So fill the top with ocean, land from y=0.42S down. Good.

Coastline: draw a wavy path along y = 0.42S ± variation, fill the land below with green.

Then noise: draw many small ellipses of varying green/brown. Use a seeded PRNG for determinism.

Roads: draw dark gray lines from the pad area (center of the canvas, which corresponds to the world origin: canvas center = u=0.5,v=0.5 → but wait, the pad is at world (0,0). The terrain patch center is at world (0,0) → canvas center → u=0.5, v=0.5 → canvas y = 0.5S. Good, at y=1024 which is in the land region (land starts at 0.42S=860). Good.

Draw a couple of roads from near the center toward the edges.

Buildings: separate 3D boxes; fine.

Add a "beach" strip: light sand color along the coastline.

Let's write a PRNG:
```ts
let seed = 12345;
function rnd(): number { seed = (seed * 1664525 + 1013904223) % 4294967296; return seed / 4294967296; }
```

Now concrete texture:

```ts
function makeConcreteTexture(): THREE.CanvasTexture {
  const S = 512; ...
  fill '#b9b8b2'; draw noise dots in gray; a few cracks as dark lines; stains.
}
```
Set repeat via texture.wrapS = RepeatWrapping, repeat.set(6, 6) for the pad.

The pad box geometry UVs: BoxGeometry has per-face uv 0..1; with repeat 6 it tiles. Good.

Now vegetation instanced mesh:

```ts
const bushGeo = new THREE.IcosahedronGeometry(1, 1); // scale per instance
const bushMat = new THREE.MeshStandardMaterial({ color: 0x2f4423, roughness: 1 });
const bushCount = 500;
const bushes = new THREE.InstancedMesh(bushGeo, bushMat, bushCount);
for (let i=0;i<bushCount;i++) {
  const a = rnd()*Math.PI*2, r = 30 + rnd()*900;
  const x = Math.cos(a)*r, z = Math.sin(a)*r;
  // avoid pad
  const y = -1.2 - (x*x+z*z)/(2*EARTH_R);
  const s = 1.5 + rnd()*3;
  dummy.position.set(x, y + s*0.4, z);
  dummy.scale.set(s, s*0.6, s);
  dummy.rotation.y = rnd()*Math.PI;
  dummy.updateMatrix();
  bushes.setMatrixAt(i, dummy.matrix);
}
bushes.instanceMatrix.needsUpdate = true;
bushes.castShadow = true; bushes.receiveShadow = true;
```
Careful: if the bush is within the pad area (|x|<100 && |z|<100) skip → just set the scale to 0.

Now lights.

Now the plume light flicker uses real time.

Let me write out the code.

One more thing: The rocket should cast a shadow; with the sun at 38° elevation, shadows are long. Shadow camera ortho ±200 covering the pad.

Directional light:
```ts
const sunLight = new THREE.DirectionalLight(0xfff4e0, 3.2);
sunLight.position.copy(sunDir).multiplyScalar(600);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
const sc = sunLight.shadow.camera as THREE.OrthographicCamera;
sc.left = -200; sc.right = 200; sc.top = 300; sc.bottom = -100; sc.near = 10; sc.far = 2000;
sunLight.shadow.bias = -0.0005;
sunLight.target.position.set(0, 30, 0);
scene.add(sunLight); scene.add(sunLight.target);
```
Hmm with the sun at 600 m and ortho near 10 far 2000, the shadow camera looks from position toward target, covering 400x400 m. Fine.

Intensity 3.2 with ACES exposure 0.9. Hmm, physically correct lighting in three r155+: directional light intensity in "lux"-ish; a value of 3 is like a bright sun with the default. Let's use 3.5 for a sunlit look and hemisphere 0.8.

Now tone mapping exposure 1.0.

Let's write.

For the Sky addon, it's a Mesh with BoxGeometry, and the material is a ShaderMaterial. Set `sky.material.uniforms['sunPosition'].value.copy(sunDir)`.

Actually careful: Sky in newer three versions uses `sky.material.uniforms`. Let's cast.

Let me write everything now.

```ts
// ---------- setup ----------
const renderer = ...
```

Let me write the full code mentally, then output.

Potential TS strict issues:

- `document.getElementById` returns null; avoid.
- `canvas.getContext('2d')` returns `CanvasRenderingContext2D | null` → use `!`.
- Array destructuring of tuples e.g. `const corners: Array<[number, number]>`.
- `for (const c of corners)` fine.
- InstancedMesh `dummy` = new THREE.Object3D().
- `mergeGeometries` import path: 'three/addons/utils/BufferGeometryUtils.js'. Types exist in @types/three? The addons type definitions exist under `three/addons/...` in the three package's own types (three >= 0.160 ships types? Actually three ships `types/three.d.ts`? Hmm. Since r167 or so, three ships TypeScript types in `three/src/Three.d.ts`? There is `three/examples/jsm/...` typings provided by @types/three historically. The import specifier 'three/addons/...' maps to 'three/examples/jsm/...' via package exports. @types/three declares modules for 'three/examples/jsm/...' but maybe not 'three/addons/...'. In @types/three (recent), there's `three/addons/...`? Let me think: @types/three has files at `three/examples/jsm/controls/OrbitControls.d.ts` and also `three/addons/...`? Hmm. Actually, modern three (r169+) ships its own types and the `three/addons/*` path is typed via the package's `exports` map + types field. Since three v0.150+ includes .d.ts in the package? No — three did not ship types until r167? Let me recall: Three.js announced shipping TypeScript types built from JSDoc in r168? I believe three.js started shipping types in r167/r168 (2024). Given the prompt tells us to import from 'three/addons/...', I'll assume types resolve.

To be safest regarding strict compile errors from missing types, I could avoid addons that might not be typed... but the prompt explicitly suggests Sky and UnrealBloomPass. I'll use them.

I'll be careful: for `sky.material`, if the type is `THREE.Material` (base) then `.uniforms` doesn't exist. Cast: `const skyMat = sky.material as unknown as THREE.ShaderMaterial;` That always works regardless.

Similarly, EffectComposer etc. should be typed fine.

- `three/addons/utils/BufferGeometryUtils.js` — `mergeGeometries(geometries, useGroups?)`. Return type `BufferGeometry | null`. Handle null.

Let's write the code now.

Regarding shadow acne on the terrain: set receiveShadow and bias.

Also renderer.shadowMap.autoUpdate default true.

Let's think about the performance of the Earth sphere with 6.37e6 radius and a camera near the surface — the shadow camera far is 2000 so no issue.

One concern: with logarithmicDepthBuffer, custom ShaderMaterial for the smoke won't handle log depth correctly → the smoke points might be occluded incorrectly or render on top. With logarithmic depth buffer, materials must include logdepthbuf shader chunks. Our custom points shader doesn't, so gl_FragDepth isn't written; the depth test uses the interpolated gl_Position.z/w... Actually with logarithmicDepthBuffer, the vertex shader normally modifies gl_Position.z. Without it, depth comparisons would be wrong relative to other objects. Smoke near the pad in front of the ground: could be occluded or not. To avoid issues, set depthTest: false for the smoke? That would draw smoke over everything, including the rocket (bad when the rocket is in front). Alternatively set depthWrite false and depthTest true; the smoke's computed depth would be the standard (non-log) depth, while other materials write log-depth → mismatch → smoke could be hidden behind the ground incorrectly.

Hmm. Options: (a) disable logarithmicDepthBuffer and use a large far plane with camera near = 1 m. Depth precision 24-bit with near=1 and far=5e7: ratio 5e7 → terrible precision at distance but the objects at distance are huge (Earth sphere) so it's fine? Z-fighting would occur for the terrain and pad. Hmm. Near=1, far=5e7. Precision at 100 m: with 24-bit depth, the resolution near z=100 is about z²/(near*2^24) = 10000/(1.67e7) = 0.0006 m. Fine. At 1000 m: 0.06 m. At 10 km: 6 m. Fine. At 1e6 m: 6e4 m — but nothing overlaps there. So actually non-logarithmic depth with near=1 might be OK! The risk of z-fighting is at the pad (distances < 200 m) where precision is sub-mm. Great. So skip logarithmicDepthBuffer and use near = 1? But the camera might be within 1 m of the rocket? No, distance is > 60 m. Use near = 0.5, far = 5e7. Precision at 100 m: 0.0012 m. Fine.

But wait: the smoke particles at 0.5-3 m size... fine.

So set near 0.5, far 5e7 without log depth. Hmm, but the far/near ratio 1e8 → the depth buffer precision for objects near the camera is still fine since depth precision near the camera is good. Yes, with a standard perspective depth buffer, precision is best near the near plane. Objects at 60-200 m: still good.

OK, drop logarithmicDepthBuffer. Simpler and custom shaders work.

Hmm, but the Earth sphere at radius 6.37e6: with far = 5e7 it's fine.

Alright.

Another consideration: the fog affects the Earth sphere at huge distances → fully fogged to fogColor when density > 0, so at ground level the distant Earth is uniformly fog color (pale blue) — that's exactly the haze. 

Now, at high altitude, fog density → 0, so the Earth is visible. Good.

Let me now write the code.

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
```

Now write everything.

Let me carefully define constants:

```ts
const G0 = 9.81;
const EARTH_R = 6_371_000;
const M0 = 550_000;
const M_DRY = 220_000;
const BURN = 200;
const THRUST = 1.3 * M0 * G0;
```

Rocket sim:

```ts
interface TrailPoint { x: number; y: number; z: number; }
interface RocketState { t: number; alt: number; vel: number; acc: number; pitch: number; speed: number; }

let userSpeed: number | null = null;

const rocket = {
  t: 0,
  alt: 0,
  x: 0,
  vx: 0,
  vy: 0,
  acc: 0,
  paused: false,
  trail: [] as TrailPoint[],
  reset(): void {
    this.t = 0; this.alt = 0; this.x = 0; this.vx = 0; this.vy = 0; this.acc = 0;
    this.trail.length = 0;
    userSpeed = null;
  },
  step(dt: number): void { ... },
  state(): RocketState { ... }
};
```
Hmm, `rocket`'s inferred type: with methods using `this`, TS infers fine. But `(window as any).__rocket = rocket` fine.

But I want a typed interface for clarity; not strictly needed. The requirement says window.__rocket = {...}. Fine.

Careful: object literal method `step(dt: number)` with `this` – TS will infer `this` as the object literal type if the object is assigned to a const without annotation? Yes, TS gives `this` the type of the object literal in methods. Should be fine.

Now, `paused` in the object; the render loop reads `rocket.paused`.

Now the scene assembly.

Let me write the texture functions first.

```ts
function makeCanvas(w: number, h: number): HTMLCanvasElement {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  return c;
}
function ctx2d(c: HTMLCanvasElement): CanvasRenderingContext2D {
  const ctx = c.getContext('2d');
  if (!ctx) throw new Error('no 2d context');
  return ctx;
}
```

PRNG for textures:

```ts
function makeRng(seed: number): () => number {
  let s = seed >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}
```

Terrain texture:

```ts
function makeTerrainTexture(): THREE.CanvasTexture {
  const S = 2048;
  const c = makeCanvas(S, S);
  const ctx = ctx2d(c);
  const rnd = makeRng(1234);
  // ocean (top of canvas = far +z)
  const oceanGrad = ctx.createLinearGradient(0, 0, 0, S);
  oceanGrad.addColorStop(0, '#0d2f4a');
  oceanGrad.addColorStop(0.35, '#1d5474');
  oceanGrad.addColorStop(0.46, '#2f7f96');
  ctx.fillStyle = oceanGrad;
  ctx.fillRect(0, 0, S, S);
  // land base
  ctx.fillStyle = '#3d4f2c';
  ctx.fillRect(0, S * 0.45, S, S * 0.55);
  // wavy coastline
  ...
}
```
Simplify: land fill from 0.45S downward, then draw a wavy sand strip at the boundary.

Then vegetation noise: 6000 ellipses of random greens in the land region.

Roads: two gray lines from the center.

Let me just write it.

Actually the terrain texture's aspect: 2048 covering 40 km; near the pad, the visible ground detail is what matters. With 20 m/texel, it'll be blurry but there's the pad and bushes. Acceptable.

Now the code for the rocket body texture:

```ts
function makeBodyTexture(): THREE.CanvasTexture {
  const W = 1024, H = 1024;
  const c = makeCanvas(W, H);
  const ctx = ctx2d(c);
  ctx.fillStyle = '#f4f2ec';
  ctx.fillRect(0, 0, W, H);
  const rnd = makeRng(77);
  // subtle smudges
  for (let i=0;i<400;i++){
    ctx.fillStyle = `rgba(${180+rnd()*40|0},${180+rnd()*40|0},${175+rnd()*40|0},0.06)`;
    ctx.beginPath();
    ctx.ellipse(rnd()*W, rnd()*H, 2+rnd()*30, 20+rnd()*120, 0, 0, Math.PI*2);
    ctx.fill();
  }
  // dark band near top (v=1 -> top of stage -> canvas y=0)
  ctx.fillStyle = '#2c2f35';
  ctx.fillRect(0, 0, W, H*0.05);
  // US flag
  ...
  // lettering rotated
  ctx.save();
  ctx.translate(W*0.62, H*0.55);
  ctx.rotate(-Math.PI/2);
  ctx.fillStyle = '#1f2226';
  ctx.font = 'bold 90px sans-serif';
  ctx.fillText('FALCON', 0, 0);
  ctx.restore();
}
```
Wait, flag orientation: canvas y=0 is v=1 (top of the cylinder). The flag is drawn along the vertical direction of the rocket (v). Draw a flag at (x=200..420, y=400..600) horizontal in canvas = along u = around the circumference. Fine.

US flag drawing:
```ts
const fx = 120, fy = 380, fw = 260, fh = 150;
ctx.fillStyle = '#ffffff'; ctx.fillRect(fx,fy,fw,fh);
for (let i=0;i<13;i+=2) { ctx.fillStyle='#b22234'; ctx.fillRect(fx, fy + i*fh/13, fw, fh/13); }
ctx.fillStyle='#3c3b6e'; ctx.fillRect(fx, fy, fw*0.42, fh*7/13);
// stars: white dots
```
Good.

Now materials.

Let me write the rocket construction function.

```ts
const ROCKET_R = 1.85;

const bodyTex = makeBodyTexture();
bodyTex.wrapS = THREE.RepeatWrapping;
bodyTex.anisotropy = 8; // renderer.capabilities.getMaxAnisotropy()
bodyTex.colorSpace = THREE.SRGBColorSpace;
```
Important: canvas textures used as color maps need `colorSpace = THREE.SRGBColorSpace`.

Now:

```ts
const whiteMat = new THREE.MeshStandardMaterial({ map: bodyTex, roughness: 0.45, metalness: 0.08 });
const whitePlainMat = new THREE.MeshStandardMaterial({ color: 0xf2f0ea, roughness: 0.45, metalness: 0.08 });
const darkMat = new THREE.MeshStandardMaterial({ color: 0x2b2e34, roughness: 0.55, metalness: 0.35 });
const metalMat = new THREE.MeshStandardMaterial({ color: 0x777c84, roughness: 0.35, metalness: 0.9 });
```

Build:

```ts
const rocketGroup = new THREE.Group();
scene.add(rocketGroup);

function cyl(r: number, h: number, y: number, mat: THREE.Material, open = false): THREE.Mesh {
  const g = new THREE.CylinderGeometry(r, r, h, 32, 1, open);
  const m = new THREE.Mesh(g, mat);
  m.position.y = y + h/2;
  m.castShadow = true; m.receiveShadow = true;
  return m;
}
```
Careful: y is the bottom.

- Engine section: cyl(1.85, 4, 0, darkMat) → from y 0..4.
- Nozzles below? There's nothing below y=0. The engines: place 9 cones with apex at y=0 (top) and base at y=-1.6? That would go below the pad. Let's make the nozzles occupy y 0..2 as part of the engine section and start the engine section at y=2. So:
  - nozzles: cones from y=0 to 1.5 (apex up at 1.5).
  - engine section cylinder from y=1.2 to 5.2.
  
Hmm, the rocket total height 70. Let's not fuss; total will be ~70.

Let me define:
- nozzle bells: 9 cones, height 1.6, base radius 0.45, apex at top. Position center y = 0.8. So bell base at 0, apex at 1.6.
- engine section: from 1.4 to 5.4 (h=4), dark.
- stage1: 5.4 to 45 (h=39.6) white with texture.
- band: 44 to 45.2 dark? Let's put a dark band cylinder radius 1.87, h=1.0 at y=44.5.
- interstage: 45 to 50 (h=5) dark.
- stage2: 50 to 58.5 (h=8.5) white plain.
- fairing: 58.5 to 70.5 (h=12) lathe.

Total ~70.5 m. Good.

Fairing lathe: points from (1.85, 0) to (1.85, 4) then a smooth ogive to (0, 12). Build:
```ts
const pts: THREE.Vector2[] = [];
const fairH = 12;
for (let i=0;i<=20;i++){
  const y = i/20 * fairH;
  let r: number;
  if (y < 4) r = 1.85;
  else {
    const u = (y - 4) / (fairH - 4); // 0..1
    r = 1.85 * Math.sqrt(Math.max(0, 1 - u*u)); // elliptical ogive
  }
  pts.push(new THREE.Vector2(r, y));
}
const fairGeo = new THREE.LatheGeometry(pts, 32);
const fair = new THREE.Mesh(fairGeo, whitePlainMat);
fair.position.y = 58.5;
```
Hmm, LatheGeometry with points ordered from bottom to top. The first point r=1.85,y=0. It will revolve around the Y axis. Good. But the top point r=0 at y=12 — that's a degenerate vertex, fine (LatheGeometry handles it).

Wait, an elliptical ogive `sqrt(1-u²)` gives a tangent that's vertical at u=1? derivative → -inf, so near the tip it becomes flat-ish. Whatever, looks fine.

Also the total: 58.5+12 = 70.5. Good.

Grid fins: 4 boxes at y=44, around radius 1.9, size (0.15 thick) — represent as boxes 1.2 x 1.0 x 0.12 positioned at r=2.0 with rotation.

Actually add landing legs? no.

Now the plume.

```ts
const plumeGroup = new THREE.Group();
plumeGroup.position.y = 0.3;
rocketGroup.add(plumeGroup);

function plumeCone(r: number, h: number, color: number, opacity: number): THREE.Mesh {
  const g = new THREE.ConeGeometry(r, h, 20, 1, true);
  const m = new THREE.MeshBasicMaterial({ color, transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
  const mesh = new THREE.Mesh(g, m);
  mesh.position.y = -h/2;
  return mesh;
}
```
Cone apex at top: base at -h/2 relative to the mesh center. With position.y = -h/2, the cone spans from y=0 (apex) to y=-h (base). 

Add:
- core = plumeCone(1.1, 16, 0xfff6d0, 0.95)
- mid = plumeCone(2.0, 28, 0xffb347, 0.55)
- outer = plumeCone(3.0, 44, 0xff5a1a, 0.28)

Mach diamonds: small spheres at y=-2.5, -5.5, -9 along the core, radius 0.55, color 0xffffff, additive.

Set renderOrder for the plume to 5 to avoid weirdness with transparent sorting? They're transparent so rendered after opaque. Fine.

Also the flame light.

Now the smoke points shader.

```ts
const SMOKE_MAX = 1200;
const smokePositions = new Float32Array(SMOKE_MAX * 3);
const smokeSizes = new Float32Array(SMOKE_MAX);
const smokeAlphas = new Float32Array(SMOKE_MAX);
const smokeColors = new Float32Array(SMOKE_MAX * 3);
```
Initialize sizes to 0 and alphas to 0.

Geometry:
```ts
const smokeGeo = new THREE.BufferGeometry();
smokeGeo.setAttribute('position', new THREE.BufferAttribute(smokePositions, 3).setUsage(THREE.DynamicDrawUsage));
...
```
Note: BufferAttribute.setUsage returns this (BufferAttribute). Good.

ShaderMaterial:
```ts
const smokeMat = new THREE.ShaderMaterial({
  transparent: true,
  depthWrite: false,
  uniforms: { uScale: { value: 1 } },
  vertexShader: `...`,
  fragmentShader: `...`
});
```
vertex:
```glsl
attribute float aSize;
attribute float aAlpha;
attribute vec3 aColor;
uniform float uScale;
varying float vAlpha;
varying vec3 vColor;
void main() {
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  gl_Position = projectionMatrix * mv;
  float dist = max(-mv.z, 0.1);
  gl_PointSize = clamp(aSize * uScale / dist, 0.0, 700.0);
  vAlpha = aAlpha;
  vColor = aColor;
}
```
uScale = (canvasHeightPixels) / (2 * tan(fov/2)) ≈ h/(2*tan(27.5°)) = h/1.04. So for h=1000 px, uScale≈960. A particle of size 20 m at 100 m distance → 20*960/100 = 192 px. Reasonable.

Fragment:
```glsl
varying float vAlpha;
varying vec3 vColor;
void main() {
  vec2 p = gl_PointCoord - vec2(0.5);
  float d = length(p);
  float a = smoothstep(0.5, 0.12, d);
  if (a * vAlpha < 0.003) discard;
  gl_FragColor = vec4(vColor, a * vAlpha);
}
```

Update uScale on resize.

Particles update each frame using real dt.

Spawn function:

```ts
function spawnSmoke(count: number, simT: number): void {
  for (let i=0;i<count;i++){
    const idx = smokeCursor;
    smokeCursor = (smokeCursor + 1) % SMOKE_MAX;
    const side = Math.random() < 0.5 ? -1 : 1;
    // trench exits along ±x at the pad edges
    const px = side * (55 + Math.random()*10);
    const pz = (Math.random()-0.5) * 14;
    const py = -0.5 + Math.random()*1.5;
    setPos(idx, px, py, pz);
    const speed = 25 + Math.random()*45;
    setVel(idx, side*speed, 4 + Math.random()*10, (Math.random()-0.5)*12);
    life = 12 + Math.random()*16;
    age = 0;
    size0 = 6 + Math.random()*10;
    // color warm
    ...
  }
}
```
Also spawn some at the pad center rising.

Actually the smoke should roll sideways along the ground then rise: initial velocity mostly horizontal, then buoyancy kicks in. Use buoyancy in the update: vy += (2 + age*0.6) * dt, and drag on horizontal velocity.

Update:
```ts
for each alive:
  age += dt;
  if (age > life) { alpha=0; alive=0; continue; }
  const f = Math.exp(-dt*0.6);
  vel.x *= f; vel.z *= f;
  vel.y += (1.5 + age*0.8) * dt;  // buoyancy
  vel.y *= Math.exp(-dt*0.4);
  pos += vel*dt;
  if (pos.y < -1.0) { pos.y = -1.0; vel.y = Math.max(vel.y, 0); }
  const lifeFrac = age/life;
  alpha = smoothstep-ish: min(age/1.5, 1) * (1 - lifeFrac)  ... 
  size = size0 * (1 + age*0.55)
  color: lerp from warm (1.0, 0.75, 0.45) to white (0.95,0.95,0.95) over 2 s, then to gray with life.
```
Alpha max ~0.55 for softness (overlapping many gives volume).

Set the attributes and needsUpdate.

Only update up to ~1200 particles per frame — fine.

Also, when not launching (t < 0.5), no smoke.

Spawn rate: during sim time 0..25: spawnRate = 60/s → count = floor(dtSim*60 + accumulator). Use an accumulator variable and increment. But if dtSim is large (speed 30 → dt = 1/30*30 = 1 s → 60 particles at once). Fine.

Add a "pre-launch" steam? not needed.

Now the trail line update.

```ts
function updateTrail(): void {
  const tr = rocket.trail;
  const n = tr.length;
  if (n < 2) { trailGeom.setDrawRange(0, 0); return; }
  const step = Math.max(1, Math.ceil(n / TRAIL_MAX));
  let k = 0;
  for (let i = 0; i < n && k < TRAIL_MAX; i += step) {
    const p = tr[i];
    trailPositions[k*3] = p.x; trailPositions[k*3+1] = p.y; trailPositions[k*3+2] = p.z;
    k++;
  }
  // always include the last point
  const lastP = tr[n-1];
  if (k < TRAIL_MAX) { ... }
  trailGeom.attributes.position.needsUpdate = true;
  trailGeom.setDrawRange(0, k);
}
```
Careful: `trailGeom.attributes.position` type is BufferAttribute | InterleavedBufferAttribute; .needsUpdate exists on both? InterleavedBufferAttribute has needsUpdate? It does have `needsUpdate`? I think it doesn't; it has data.needsUpdate. Cast to BufferAttribute.

Now the camera update function and the frame.

Let's write updateScene(dtReal).

```ts
function updateScene(dtReal: number): void {
  const s = rocket.state();
  const alt = s.alt;
  // rocket transform
  rocketGroup.position.set(rocket.x, alt, 0);
  rocketGroup.rotation.z = -s.pitch;

  // plume
  const burning = rocket.t < BURN;
  plumeGroup.visible = burning;
  if (burning) {
    const grow = 1 + alt / 25000;
    const widen = 1 + alt / 60000;
    plumeGroup.scale.set(widen, grow, widen);
    const flick = 0.85 + 0.15 * Math.sin(performance.now() * 0.03) * Math.random(); // hmm
  }
  ...
}
```
Random flicker per frame: use `0.8 + 0.4*Math.random()`.

Flame light: `flameLight.intensity = burning ? 40000 * (0.7 + 0.6*Math.random()) : 0;`

Hmm with physically correct lighting (default useLegacyLights false in r155+), PointLight intensity is in candela; illuminance at distance d = I/d². For the pad at 30 m, I=40000 → 44 lux. Sunlight is ~100k lux. So the flame light is dim compared to sunlight! For a realistic look the flame doesn't need to overpower the sun, but at liftoff the smoke is lit brightly. Let's use intensity 2e6? At 30 m → 2222 lux. That's decent. Hmm, in three's units with directional intensity ~3 for sunlight, the point light needs to be comparable: directional 3.5 corresponds to something; a point light of intensity I at distance d gives irradiance I/d². To match the sun's 3.5 at 30 m: I = 3.5*900 = 3150. So use ~5000-20000 for a strong flame glow. Let's use 30000 for a bright local glow.

Hmm, but at the launch the flame is blindingly bright. Using a point light of 30000 at 30 m = 33 units vs sun 3.5 → 10x brighter → overexposed white. That's actually what we want for the smoke near the flame. Let's use 15000 and let bloom handle the rest. Fine, tune-ish.

Also the flame light should illuminate the pad and rocket. Since the sun is bright, the flame light adds. OK.

Now the camera.

```ts
const padCamPos = new THREE.Vector3(-72, 9, -64);
const lookTarget = new THREE.Vector3();

let chaseBlend = 0;

function updateCamera(dtReal: number): void {
  const s = rocket.state();
  const rp = new THREE.Vector3(rocket.x, rocket.alt, 0);
  const fwd = new THREE.Vector3(Math.sin(s.pitch), Math.cos(s.pitch), 0);
  const chase = rp.clone().addScaledVector(fwd, -46).add(new THREE.Vector3(0, 8, 58));
  const targetBlend = THREE.MathUtils.smoothstep(s.alt, 85, 300);
  chaseBlend += (targetBlend - chaseBlend) * (1 - Math.exp(-dtReal * 3));
  const desired = new THREE.Vector3().lerpVectors(padCamPos, chase, chaseBlend);
  const k = 1 - Math.exp(-dtReal * 5);
  camera.position.lerp(desired, chaseBlend > 0.995 ? 1 : k);
  const look = rp.clone().addScaledVector(fwd, 32);
  lookTarget.lerp(look, chaseBlend > 0.995 ? 1 : k);
  camera.lookAt(lookTarget);
  // sky follows camera
  sky.position.copy(camera.position);
  stars.position.copy(camera.position);
}
```
Wait, `camera.position.lerp(desired, 1)` with chaseBlend > 0.995 — the blend itself is damped, so the desired position already includes the rocket's motion. Good.

But careful: `lookTarget.lerp(look, 1)` sets it exactly. Then lookAt is smooth since the rocket moves smoothly.

Hmm, when chaseBlend is 0 the camera stays at padCamPos (lerping toward padCamPos = no movement). Good.

But `camera.lookAt(lookTarget)` with lookTarget lerping to the rocket's position — at the pad the rocket rises fast (2.9 m/s² → at t=10, 145 m). The look target goes up quickly, but with damping it will lag. Use k=1-exp(-5*dt) → lag ~ 0.2*v. At v=60, lag 12 m. Fine.

Actually the pad camera should track the rocket without lag ideally; but the damping gives a smooth feel. Fine.

Also during the chase phase, if the rocket is at 400 km altitude, the camera at rp + offset. The lookAt is the rocket. Good.

Now the sun/sky/fog update in updateScene:

```ts
  const atm = Math.exp(-alt / 9000);
  skyU['rayleigh'].value = 0.03 + 2.4 * atm;
  skyU['turbidity'].value = 0.4 + 7.6 * atm;
  skyU['mieCoefficient'].value = 0.0006 + 0.0044 * atm;
  skyU['mieDirectionalG'].value = 0.8;
  const fog = scene.fog as THREE.FogExp2;
  fog.density = 0.00016 * atm + 0.0000005;
  fog.color.setRGB(...)  // maybe adjust
  starsMat.opacity = THREE.MathUtils.smoothstep(alt, 60000, 115000);
```
Hmm, `fog.color` stays pale blue; fine.

Wait, FogExp2 density at high altitude 5e-7: over 1000 km distance, exp(-0.5)=0.6. Hmm that's a visible haze. Use 0. Let's set `0.00018 * atm` and clamp to 0 when atm < 1e-4. Fine, just `0.00018*atm`.

But then at 100 km the Earth is crisp — good.

Also the sun light intensity could dim slightly with altitude? No.

Also the exposure: maybe increase at altitude? Not needed.

Now the overlay.

```ts
const overlay = document.createElement('div');
overlay.style.cssText = 'position:fixed;left:12px;top:12px;font:13px/1.4 ui-monospace,monospace;color:#eaf4ff;background:rgba(6,14,24,.55);padding:10px 12px;border-radius:6px;pointer-events:none;white-space:pre;letter-spacing:.4px;';
document.body.appendChild(overlay);
```
Update text each frame (or every 100 ms for perf; fine each frame).

Buttons:
```ts
const btnBar = document.createElement('div');
btnBar.style.cssText = 'position:fixed;left:12px;bottom:12px;display:flex;gap:8px;';
for (const s of [1,10,30]) {
  const b = document.createElement('button');
  b.textContent = 'x' + s;
  b.style.cssText = '...';
  b.addEventListener('click', () => { userSpeed = s; });
  btnBar.appendChild(b);
}
document.body.appendChild(btnBar);
```

Now the render loop and resize.

```ts
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);
  smokeMat.uniforms['uScale'].value = window.innerHeight * renderer.getPixelRatio() / (2*Math.tan(THREE.MathUtils.degToRad(camera.fov/2)));
});
```
Hmm gl_PointSize is in physical pixels (device pixels), so uScale should use the drawing buffer height = innerHeight * pixelRatio. Use `renderer.domElement.height`? Actually `renderer.getDrawingBufferSize`. Simpler: `window.innerHeight * renderer.getPixelRatio()`.

Set it initially too.

Now the composer and bloom:
```ts
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.75, 0.6, 0.85);
composer.addPass(bloom);
composer.addPass(new OutputPass());
```

Also set `renderer.toneMapping` — with OutputPass, the renderer's toneMapping is applied by OutputPass. But RenderPass renders the scene into a render target with the renderer, and materials will apply tone mapping? No—when rendering to a render target that isn't the "output", three disables tone mapping? Actually WebGLRenderer applies tone mapping in the material shader based on renderer.toneMapping regardless of target... Hmm. In three, tone mapping is applied only when rendering to the canvas? Let me recall: `WebGLProgram` includes tonemapping_fragment if `renderer.toneMapping !== NoToneMapping` and the material's toneMapped is true. There's a check: `parameters.toneMapping = material.toneMapped ? renderer.toneMapping : NoToneMapping`. And for render targets, the renderer sets `_currentRenderTarget` — I believe three still applies tone mapping when rendering to a render target in newer versions? No: in `WebGLRenderer.getRenderTarget`, there is logic in `WebGLMaterials`... Actually three.js sets `renderer.toneMapping` in the program cache key; the rendering to a render target does NOT disable tone mapping. Hmm, but EffectComposer's docs say: "If you want tone mapping, use OutputPass; set renderer.toneMapping". The common setup: renderer.toneMapping = ACESFilmic; composer with RenderPass + bloom + OutputPass. That's the standard postprocessing example from three docs. In that example, they do set renderer.toneMapping = ACESFilmicToneMapping and use OutputPass. So three's RenderPass renders to a linear float target and... hmm, if tone mapping were applied in the RenderPass, the OutputPass would apply it twice.

Actually, three's WebGLRenderer skips tone mapping when rendering to a render target? Let me recall the code: in `WebGLPrograms.getParameters`, `toneMapping: material.toneMapped ? renderer.toneMapping : NoToneMapping`. And in `WebGLRenderer.setProgram` there's: `const toneMapping = _currentRenderTarget === null ? _this.toneMapping : NoToneMapping;` Yes! I'm fairly confident there's a check like that in `getProgramCacheKey`/`setProgram`:

```js
const toneMapping = _currentRenderTarget === null ? _this.toneMapping : NoToneMapping;
```
Yes, that exists. So rendering to a render target skips tone mapping, and OutputPass applies it. 

So the setup works.

Now, colorSpace: render targets in EffectComposer are HalfFloat with colorSpace linear; OutputPass converts to sRGB. Good.

Now writing the final code. Let me be careful about details and avoid unused variables (strict doesn't complain about unused locals unless noUnusedLocals is set — `tsc --strict` doesn't include noUnusedLocals). Still, keep clean.

Let me write the file.

Also need `document.body.style.background = '#000'`.

Let me write out everything now, in order.

```ts
/* ---------- renderer ---------- */
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#000';
document.body.appendChild(renderer.domElement);
```

Camera & scene.

Then everything else.

Let me write out helper functions for lattice.

```ts
function beamGeo(a: THREE.Vector3, b: THREE.Vector3, t: number): THREE.BufferGeometry {
  const dir = new THREE.Vector3().subVectors(b, a);
  const len = dir.length();
  const mid = new THREE.Vector3().copy(a).addScaledVector(dir, 0.5);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(1, 0, 0), dir.normalize());
  const mtx = new THREE.Matrix4().compose(mid, q, new THREE.Vector3(1, 1, 1));
  const g = new THREE.BoxGeometry(len, t, t);
  g.applyMatrix4(mtx);
  return g;
}
```
`dir.normalize()` mutates dir after we used it for mid — mid computed before, fine.

Tower builder:

```ts
function latticeTower(width: number, height: number, levelH: number, thick: number): THREE.BufferGeometry {
  const geos: THREE.BufferGeometry[] = [];
  const h = width / 2;
  const corners = [
    new THREE.Vector3(-h, 0, -h),
    new THREE.Vector3(h, 0, -h),
    new THREE.Vector3(h, 0, h),
    new THREE.Vector3(-h, 0, h)
  ];
  // vertical columns
  for (const c of corners) {
    geos.push(beamGeo(c.clone(), c.clone().setY(height), thick));
  }
  const levels = Math.round(height / levelH);
  for (let i = 1; i <= levels; i++) {
    const y0 = (i - 1) * height / levels;
    const y1 = i * height / levels;
    for (let s = 0; s < 4; s++) {
      const a = corners[s], b = corners[(s + 1) % 4];
      geos.push(beamGeo(new THREE.Vector3(a.x, y1, a.z), new THREE.Vector3(b.x, y1, b.z), thick * 0.8));
      geos.push(beamGeo(new THREE.Vector3(a.x, y0, a.z), new THREE.Vector3(b.x, y1, b.z), thick * 0.7));
    }
  }
  const merged = mergeGeometries(geos, false);
  if (!merged) return geos[0]; // fallback
  return merged;
}
```
Careful: `c.clone().setY(height)` works since setY returns this.

Also the diagonal from a at y0 to b at y1 — but should alternate direction each level for a zigzag. Fine.

Then:
```ts
const towerMat = new THREE.MeshStandardMaterial({ color: 0x8e9196, metalness: 0.8, roughness: 0.45 });
const towerGeo = latticeTower(6, 90, 6, 0.35);
const tower = new THREE.Mesh(towerGeo, towerMat);
tower.position.set(-9, 0, 0);
tower.castShadow = true; tower.receiveShadow = true;
scene.add(tower);
```
Hmm, the tower is 6 wide at x=-9, so it spans x from -12 to -6, while the rocket radius is 1.85 → no overlap. Good. But the tower should have umbilical arms connecting to the rocket. Add a couple of horizontal beams from the tower to the rocket at y=40 and y=20 (thin). Nice touch. But they'd need to be removed at liftoff... skip or keep static (fine).

Actually add a "strongback" arm at y=45 that connects. It'd look odd since the rocket flies away. Keep just one arm at the base area (a pipe from the tower to the rocket at y=30 that stays). Eh, skip arms or add one at y=8 (umbilical) that stays. I'll add a couple of small arms to make it look right; they stay attached to the tower (visually fine even after liftoff since they're behind).

Masts: 3 lightning masts at radius ~110 m, angles 0, 120, 240 relative to something. Height 100 m. Use latticeTower(3, 100, 8, 0.25) with a smaller footprint, plus a spike on top.

Let's place them at (-110, 0, -60), (60, 0, -110), (80, 0, 90).

Buildings: a few boxes.

Roads: flat planes.

Let me write the terrain:

```ts
function makeTerrain(): THREE.Mesh {
  const size = 40000;
  const geo = new THREE.PlaneGeometry(size, size, 96, 96);
  geo.rotateX(-Math.PI / 2);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i);
    const r2 = x*x + z*z;
    pos.setY(i, -1.2 - r2 / (2 * EARTH_R) + Math.sin(x*0.004)*Math.cos(z*0.005)*1.5);
  }
  geo.computeVertexNormals();
  const mat = new THREE.MeshStandardMaterial({ map: terrainTex, roughness: 1, metalness: 0 });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.receiveShadow = true;
  return mesh;
}
```
Hmm, adding ±1.5 m noise near the pad would make the ground bumpy under the pad — the pad is at y=0 with terrain at -1.2 ± 1.5. Could poke through. Let's use noise amplitude 0.8 and also fade the noise near the origin: multiply by smoothstep(dist, 200, 800). Simpler: `const fade = Math.min(1, r2 / (400*400));` Multiply noise by fade. Good.

Also `Math.sin(x*0.004)` at x=0 gives 0. Fine.

Now, the Earth sphere:

```ts
const earthGeo = new THREE.SphereGeometry(EARTH_R, 64, 32);
const earthMat = new THREE.MeshStandardMaterial({ color: 0x1a4b6e, roughness: 0.9, metalness: 0.0 });
const earth = new THREE.Mesh(earthGeo, earthMat);
earth.position.y = -EARTH_R - 1.2;
scene.add(earth);
```
Hmm: sphere center at y = -R - 1.2 → top at y = -1.2, matching the terrain base. Good.

The sphere will be lit by the sun; at high altitude it should look like the ocean with a slight atmosphere. Good.

Now, the earth sphere's radius 6.37e6 and 64 segments: each segment is 100 km. Near the camera, the sphere's tessellation makes the surface faceted at maybe 100 km facets — at high altitude that's visible? Probably a bit. Use 128x64 segments → 50 km facets. Sphere vertices: 128*64 = 8192. Fine.

Actually, since the camera is near the sphere's surface, the near part of the sphere is huge. The facets near the camera would be visible as large triangles. But the terrain patch covers ±20 km, and the pad's surroundings, so the sphere is only seen at a distance. Fine.

Now shadow: the earth receives? Set receiveShadow true maybe. Skip.

Buildings etc.

Let's write the code for the pad:

```ts
const concreteTex = makeConcreteTexture();
concreteTex.wrapS = concreteTex.wrapT = THREE.RepeatWrapping;
concreteTex.repeat.set(8, 8);
concreteTex.colorSpace = THREE.SRGBColorSpace;
const concreteMat = new THREE.MeshStandardMaterial({ map: concreteTex, color: 0xcfcec7, roughness: 0.9, metalness: 0.02 });

const padA = new THREE.Mesh(new THREE.BoxGeometry(150, 1.2, 46), concreteMat);
padA.position.set(0, -0.6, -33);
padA.receiveShadow = true; padA.castShadow = true;
```
Wait, the trench should be centered on the rocket at z=0 with width 20: the slab covers z from -56 to -10 (46 deep, centered at -33) and the other from +10 to +56. The trench from -10 to +10 where the trench floor is at y=-2.2.

Trench floor: BoxGeometry(150, 0.4, 20) at y=-2.2 → top at -2.0. Hmm, below the ground (-1.2)? Let's put the trench floor at y=-2.0 with thickness 0.4 → top at -1.8. Fine, it's a hole below ground; the surrounding terrain is at -1.2; the trench walls are the slab's inner faces from 0 down to -1.2, and below that a gap. Whatever, it's visually a dark trench.

Better: make the trench floor at y=-1.6 (top). And the slabs are 1.2 thick from 0 to -1.2; the trench floor extends below to -1.6. There will be a gap between the slab bottom (-1.2) and the trench floor (-1.6) along the trench sides — visible? Only from the side. Add side walls: two boxes 150 x 0.6 x 0.4 at the trench edges. Meh. Simplify: trench floor at y = -1.0 (top), i.e. a shallow trench 1 m deep. Then the trench floor box (150, 0.8, 20) center at -1.4, top at -1.0. And the slabs from 0 to -1.2, so the trench floor is above the slab bottom — the trench is 1 m deep relative to the pad top. Good, no gaps.

So:
- slabs: BoxGeometry(150, 1.2, 46) at y=-0.6, z=±33.
- trench floor: BoxGeometry(150, 1.2, 20) at y=-1.0-0.6=-1.6? No: to have the top at -1.0, center = -1.0 - 0.6 = -1.6 with height 1.2, bottom at -2.2. That's below the terrain (-1.2). Fine, it's underground. It's not visible except from the trench.
Simpler: trench floor box height 1.2 at center y=-1.6, but that's below the terrain surface so the terrain will hide it? The terrain is a plane at -1.2 that passes under the pad... The terrain covers the whole area including under the pad. The trench floor at -1.0 top is above the terrain (-1.2), so it's visible. OK good. The trench "hole" is between the two slabs (z from -10 to +10) and the floor at -1.0. Depth 1 m.

Good. And the terrain at -1.2 sits 0.2 m below the trench floor. Fine.

Add flame deflector: a wedge in the trench center? Under the rocket, a curved deflector. Add a box rotated 45° maybe. Skip.

Launch mount: 4 legs + a ring at y=0. Add a box frame:
- legs: BoxGeometry(1, 1.5, 1) at (±4.5, -0.75, ±4.5).
- beams at y=-0.2: boxes connecting.

Actually, the rocket base is at y=0, sitting above the trench floor (-1.0) with a mount. Let's add a steel table: a ring made of 4 boxes at y=-0.1 forming a square 10x10 around the rocket.

The rocket's base at y=0 would then appear to float above the trench floor with the table below. Good.

Now the tower and masts.

OK, I think it's time to write the final code. I'll be thorough.

For the plume light, add it to rocketGroup:
```ts
const flameLight = new THREE.PointLight(0xffb070, 0, 0, 2);
flameLight.position.set(0, -6, 0);
rocketGroup.add(flameLight);
```
PointLight(color, intensity, distance, decay). distance 0 = infinite. Use decay 2.

But wait: the light is inside the plume; when the rocket is high, the light is irrelevant. Fine.

Also add a light at the pad for the smoke: `padFlameLight` at (0, 2, 0) intensity flickering during burn.

We'll update both each frame.

Now, one more consideration: the smoke should rise and dissipate; the camera at the pad sees it billow. Good.

Time to write it all.

Also the initial pad camera looks at the rocket from (-72, 9, -64) — that's ~96 m away. The rocket is 70 m tall. The camera looks at (0, 32, 0). Good.

Let me consider whether the ocean is behind the pad from this camera: the camera is at z=-64 looking toward +z → the ocean at +z beyond the rocket. 

Now writing the actual code text.

For the overlay update:

```ts
function fmtTime(t: number): string {
  const m = Math.floor(t / 60);
  const s = t - m*60;
  return `${m < 10 ? '0':''}${m}:${s < 10 ? '0':''}${s.toFixed(1)}`;
}
```

Mission data: T+ time, altitude km, velocity m/s (use total speed = sqrt(vx²+vy²)).

I'll include vx in the state? Not in the required interface; but the overlay can read rocket.vx directly. Fine.

Let's write.

One more: the `__ready` flag after the first frame.

Also `(window as any).__scene`, `__camera`, `__renderer`.

Let me now carefully write out the full file.

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

/* =========================================================
   Constants
   ========================================================= */
const G0 = 9.81;
const EARTH_R = 6_371_000;
const M0 = 550_000;
const M_DRY = 220_000;
const BURN_TIME = 200;
const THRUST_MAX = 1.3 * M0 * G0;

/* =========================================================
   Renderer / scene / camera
   ========================================================= */
...
```

Let me write the sim first (it's self-contained) then the scene.

Actually order doesn't matter much.

Writing the sim:

```ts
interface TrailPoint { x: number; y: number; z: number; }
interface RocketState { t: number; alt: number; vel: number; acc: number; pitch: number; speed: number; }

let viewerSpeed: number | null = null;

function massAt(t: number): number {
  if (t >= BURN_TIME) return M_DRY;
  return M0 + (M_DRY - M0) * (t / BURN_TIME);
}

function gravityAt(h: number): number {
  const ratio = EARTH_R / (EARTH_R + h);
  return G0 * ratio * ratio;
}

function pitchAt(t: number): number {
  if (t <= 10) return 0;
  if (t <= 150) {
    const u = (t - 10) / 140;
    return 0.5 * (u * u * (3 - 2 * u));
  }
  return 0.5 + 0.5 * (1 - Math.exp(-(t - 150) / 110));
}

function timeScale(t: number): number {
  if (viewerSpeed !== null) return viewerSpeed;
  return t < 10 ? 1 : 10;
}
```

Rocket:

```ts
const rocket = {
  t: 0,
  alt: 0,
  x: 0,
  vx: 0,
  vy: 0,
  acc: 0,
  paused: false,
  trail: [] as TrailPoint[],
  reset(): void { ... },
  step(dt: number): void { ... },
  state(): RocketState { ... }
};
```

Note: the rocket state's `pitch` should be the current pitch. Good.

Now let me write the rest.

I'm going to write the whole thing now in the final answer. Let me pay attention to details and consistency.

For `mergeGeometries`, geometries must all be indexed or all non-indexed; BoxGeometry is indexed. OK.

One issue: `mergeGeometries` with `useGroups=false` requires matching attributes. BoxGeometry has position, normal, uv. All good.

Let me write the masts with a spike:

```ts
function makeMast(x: number, z: number): THREE.Mesh {
  const g = latticeTower(3.2, 100, 10, 0.22);
  // add a spike: build separately and merge? Just add a mesh.
}
```
Simpler: create the mast mesh + a spike cylinder mesh in a group.

Fine.

Let me write out the buildings:

```ts
const buildingMat = new THREE.MeshStandardMaterial({ color: 0xc8c6bd, roughness: 0.85 });
const roofMat = new THREE.MeshStandardMaterial({ color: 0x7d8a8f, roughness: 0.7 });
function addBuilding(x: number, z: number, w: number, h: number, d: number, rotY: number): void {
  const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), buildingMat);
  const g = -1.2 - (x*x+z*z)/(2*EARTH_R);
  b.position.set(x, g + h/2, z);
  b.rotation.y = rotY;
  b.castShadow = true; b.receiveShadow = true;
  scene.add(b);
}
```
Buildings at (400, -600), (-700, 500), etc. Also a big assembly building far away.

Roads: use plane geometry rotated flat, at y just above terrain. Since the terrain is curved, a flat road plane at a fixed y might sink at distance. Use short roads near the pad (<800 m, sag 0.05 m). Place at y = -1.0 (above the terrain -1.2) with polygonOffset to avoid z-fighting. Actually just y=-1.19? Let's compute the terrain y at distance: at r=500, sag = 0.0196 → terrain y = -1.2196. A road at y=-1.1 would float 0.1 m above. Fine, unnoticeable.

Simplest: roads as thin boxes placed on the terrain with a slight raise. Fine.

OK writing the final code. I'll try to keep it error-free.

Regarding the `state()` returning `speed`: `timeScale(this.t)`.

Also `reset()` must reset the viewer's speed choice: `viewerSpeed = null`.

Now the render loop and `rocket.paused`.

Also expose `(window as any).__rocket = rocket;`.

Let me finalize the smoke shader "uScale" update function:

```ts
function updatePointScale(): void {
  const h = window.innerHeight * renderer.getPixelRatio();
  smokeMat.uniforms['uScale'].value = h / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov * 0.5)));
}
```
Hmm, gl_PointSize is in physical pixels of the drawing buffer, and the camera fov relates to the vertical extent. So size_px = worldSize * (bufferHeight/2) / (dist * tan(fov/2)). Yes: the vertical world extent at distance d is 2*d*tan(fov/2), mapped to bufferHeight pixels. So pxPerWorldUnit = bufferHeight / (2*d*tan(fov/2)). uScale = bufferHeight/(2*tan(fov/2)). Good.

Now let's write everything.

Also, the smoke Points object needs `frustumCulled = false` since positions change.

Let's write the smoke arrays with types.

I'll write:

```ts
const SMOKE_MAX = 1400;
const smokePos = new Float32Array(SMOKE_MAX * 3);
const smokeSize = new Float32Array(SMOKE_MAX);
const smokeAlpha = new Float32Array(SMOKE_MAX);
const smokeCol = new Float32Array(SMOKE_MAX * 3);
const smokeVel = new Float32Array(SMOKE_MAX * 3);
const smokeAge = new Float32Array(SMOKE_MAX);
const smokeLife = new Float32Array(SMOKE_MAX);
const smokeBase = new Float32Array(SMOKE_MAX);
const smokeAlive = new Uint8Array(SMOKE_MAX);
let smokeCursor = 0;
let smokeAccum = 0;
```

Update function:

```ts
function updateSmoke(dtReal: number, dtSim: number): void {
  // spawn
  if (rocket.t < 26 && !rocket.paused) {
    smokeAccum += dtSim * 55;
    while (smokeAccum >= 1) { smokeAccum -= 1; spawnSmoke(); }
  }
  // integrate
  for (let i = 0; i < SMOKE_MAX; i++) {
    if (!smokeAlive[i]) continue;
    const age = (smokeAge[i] += dtReal);
    if (age >= smokeLife[i]) { smokeAlive[i] = 0; smokeAlpha[i] = 0; smokeSize[i] = 0; continue; }
    const i3 = i * 3;
    smokeVel[i3+1] += (2.0 + age * 0.9) * dtReal;
    const drag = Math.exp(-dtReal * 0.7);
    smokeVel[i3] *= drag;
    smokeVel[i3+2] *= drag;
    smokeVel[i3+1] *= Math.exp(-dtReal * 0.35);
    smokePos[i3] += smokeVel[i3] * dtReal;
    smokePos[i3+1] += smokeVel[i3+1] * dtReal;
    smokePos[i3+2] += smokeVel[i3+2] * dtReal;
    if (smokePos[i3+1] < -1.0) { smokePos[i3+1] = -1.0; smokeVel[i3+1] = Math.max(smokeVel[i3+1], 1); }
    const lf = age / smokeLife[i];
    smokeAlpha[i] = Math.min(1, age / 1.5) * (1 - lf) * 0.55;
    smokeSize[i] = smokeBase[i] * (1 + age * 0.6);
    // warm to white
    const warm = Math.max(0, 1 - age / 2.5);
    smokeCol[i3] = 0.95;
    smokeCol[i3+1] = 0.95 - 0.2 * warm;
    smokeCol[i3+2] = 0.95 - 0.45 * warm;
  }
  ...
}
```
Note dtReal should be clamped to avoid huge jumps: min(dtReal, 0.05).

Update attributes.

Spawn:

```ts
function spawnSmoke(): void {
  const i = smokeCursor;
  smokeCursor = (smokeCursor + 1) % SMOKE_MAX;
  const i3 = i*3;
  const side = Math.random() < 0.5 ? -1 : 1;
  const x = side * (52 + Math.random() * 18);
  const y = -0.6 + Math.random() * 1.2;
  const z = (Math.random() - 0.5) * 16;
  smokePos[i3] = x; smokePos[i3+1] = y; smokePos[i3+2] = z;
  const sp = 28 + Math.random() * 40;
  smokeVel[i3] = side * sp;
  smokeVel[i3+1] = 3 + Math.random() * 8;
  smokeVel[i3+2] = (Math.random() - 0.5) * 16;
  smokeAge[i] = 0;
  smokeLife[i] = 14 + Math.random() * 18;
  smokeBase[i] = 5 + Math.random() * 9;
  smokeSize[i] = smokeBase[i];
  smokeAlpha[i] = 0;
  smokeAlive[i] = 1;
  smokeCol[i3] = 1.0; smokeCol[i3+1] = 0.8; smokeCol[i3+2] = 0.5;
}
```

Note x is the trench exit at ±(52..70), the pad is 150 wide so x=±75 is the pad edge. Good.

Also spawn a few at the pad center rising (steam from the flame). Fine, that's enough.

Now: since dtReal is real time and spawning is by sim time, at 10x speed the spawn rate is 550/s → over 16 s of sim time = ~2 s real → 1100 particles. The pool is 1400. OK.

Hmm, that could overflow quickly. Let's rate 30/s sim. Whatever, pool wraps.

Now the camera at the pad will see the smoke, good.

Let me now write out everything, finally.

One more consideration about the plume at altitude: "the plume grows longer and wider as the air thins". Implement with scale. And "contrail stays in the sky and drifts slowly" — I'll just keep the trail line.

Also I should hide the trail line when the rocket altitude is below ~1 m? It's just a point. Fine.

Let me also make the rocket cast a shadow on the pad — with the directional light and shadow camera, yes.

Final check on the Sky addon's `uniforms` typing: `sky.material` — the Sky class in @types/three is:

```ts
export class Sky extends Mesh<BoxGeometry, ShaderMaterial> {
    constructor();
    static SkyShader: object;
}
```
I think it's typed as Mesh with ShaderMaterial. So `sky.material.uniforms` works. But to be safe I cast via `as unknown as THREE.ShaderMaterial`.

Now write.

For the composer's bloom resolution: `new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.85, 0.7, 0.9)`.

Let me now write the final answer.

Also I should handle the case where `rocket.trail` grows unbounded — for a long flight at 10x, over 5 minutes real time = 3000 s sim / 0.02 substeps... but step() is called once per frame with dt*speed, and each call performs substeps and pushes ONE trail point. So the trail grows at ~60 points/s real → 18,000 over 5 min. Fine.

Wait, actually with speed 10 and dt=1/30, dtSim = 0.33 s → 17 substeps, one trail point per call. So the trail is sparse (one point per frame = every ~0.33 s sim = ~500 m at burnout). That's a coarse trail. For the line rendering, sampling by stride is fine since the points are already sparse. The requirement says one per step() call. OK.

Fine.

Now writing.

let me write the final code carefully with correct syntax.

Also `THREE.MathUtils.smoothstep(x, min, max)` returns 0..1.

Also I need `renderer.getPixelRatio()`.

Final code:

```ts
// ============ smoke points ============
const smokeGeo = new THREE.BufferGeometry();
smokeGeo.setAttribute('position', new THREE.BufferAttribute(smokePos, 3).setUsage(THREE.DynamicDrawUsage));
smokeGeo.setAttribute('aSize', new THREE.BufferAttribute(smokeSize, 1).setUsage(THREE.DynamicDrawUsage));
smokeGeo.setAttribute('aAlpha', new THREE.BufferAttribute(smokeAlpha, 1).setUsage(THREE.DynamicDrawUsage));
smokeGeo.setAttribute('aColor', new THREE.BufferAttribute(smokeCol, 3).setUsage(THREE.DynamicDrawUsage));
```
`BufferAttribute.setUsage` returns `this` typed as BufferAttribute? It returns `this`. So `new THREE.BufferAttribute(...).setUsage(...)` gives BufferAttribute. Good.

Then in the update, set needsUpdate on each attribute:
```ts
(smokeGeo.attributes['position'] as THREE.BufferAttribute).needsUpdate = true;
```

OK, write it.

Everything's set. Let me produce the final code.

Also don't forget the `resize` handler updating the smoke scale.

Let me write it out.

One more: the plume should also be visible in front of the pad camera as a bright light — good.

Writing final.

Actually one detail: the `State` function returns `vel: this.vy`, `acc: this.acc`.

Also, the requirement says "vel (m/s)". Vertical velocity is reasonable.

Now write.

For safety in `rocket.step`, use `this.acc` update per substep.

Also handle `dt` being huge: cap the substep loop. If dt is 1000, we'd do 50,000 iterations. Cap at, say, 3600 s. Actually at speed 30 and dt max 1/30 → 1 s → 50 iterations. Fine. But someone could call step(1000). Loop of 50k iterations is fine (fast). Leave it.

Writing now for real.

Also note: `const rocket = {...}` — TS infers `trail: TrailPoint[]` from `[] as TrailPoint[]`. Good.

I'll also add `(window as any).__rocket = rocket;` right after.

Let me finalize the file.