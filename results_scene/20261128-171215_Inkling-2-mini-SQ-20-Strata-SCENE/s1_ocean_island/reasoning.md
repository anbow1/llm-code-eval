We need to build a polished 3D scene: ocean with custom shader (3+ directional waves), boat (group with hull, deck/cabin, mast and sail), procedural island with palms (InstancedMesh leaves, min 30 instances, swaying), sky, lights, fog, ACES tone mapping, camera at (35,12,35), etc.

Key requirements:

Ocean shader: ShaderMaterial with sum of >=3 directional waves; waves visible 0.5–2 units crest-to-trough. Normals from waves; deep/shallow color; Fresnel reflection of sky; specular highlight from sun; foam near crests/shore. Expose heightAt via window.__ocean = { heightAt(x,z,t), time() }.

Important: the time() used by shader must match JS. So we keep a JS-side `waveTime` variable incremented by delta, and pass it to the shader as uniform. Then heightAt(x,z,t) computes the same sum of sines.

For foam near shore: compute distance from origin (island at origin). Shallow color near island, foam when depth small or near crest. We can compute foam based on wave height (crest) and/or proximity to island shore. Island radius ~ 30-50 units... wait island centered at origin about 30–50 units across (diameter). So half-width 15–25. Ocean heightAt foam: if distance to origin < some radius, foam. But island geometry goes into ocean; water plane extends under it. Foam near shore: use distance from origin.

Actually the boat at (12,0,14) — within 25 units of origin constraint. Island is 30–50 units across, so radius 15–25. Boat at (12,14) distance ~18.4 from origin — that would be inside the island! Hmm. Boat must stay within 25 units of the origin but the island is 30-50 across... conflict. Let me pick island diameter ~30 (radius 15), peak 8-10, sloping into sea. Boat at (12, 0, 14): distance = sqrt(144+196)=~18.4. If island radius at water level is ~14-16, boat at 18.4 would be just off the beach. Good: island sloping into sea, sand near water, so island edge at water level radius ~13-15. Boat at 18.4 is in shallow water near shore. Nice — foam near shore visible around boat. Good.

Camera at (35,12,35) looking at (0,2,0). Island radius 15, boat at (12,14) which is on the far side relative to camera? Camera at (+35,+35) quadrant, boat at (+12,+14): also +quadrant, so boat is between camera and island mostly, slightly. Good visibility.

Ocean shader details:

Waves: sum of 3+ sine waves (directional). height h = sum A_i * sin(dot(dir_i, (x,z)) * k_i + speed_i * t + phase_i). Crest-to-trough 0.5–2 units: sum amplitudes: e.g., 3 waves with amplitudes 0.35, 0.28, 0.2 → total crest-to-trough ~ (0.35+0.28+0.2)*2 = 1.66. Good.

Normals: compute analytic partial derivatives: dh/dx, dh/dz. In vertex shader, compute displaced y; compute normal via derivatives analytically (pass normal varying). Then in fragment shader, compute Fresnel with view dir, sun specular (Blinn-Phong), deep/shallow color by... "deep/shallow color" — shallow near island: based on world distance to origin. Use shoreDist = length(worldPos.xz); shallow = smoothstep(shoreRadius, deeper, dist). Shallow color turquoise, deep color blue.

Fresnel: reflect view dir about normal, sample sky gradient (compute sky color in shader: mix based on reflect y). Specular: sun dir dot reflect, pow.

Foam: near crests: smoothstep on waveHeight normalized; near shore: smoothstep on distance to island radius (animate slightly with time).

Vertex shader must displace; normals computed analytically — need high enough segment count: 400x400 at 256 segments → 1.5625 units per segment. Wavelengths should be >= ~20 units for smooth normals. Let's pick wavelengths 18, 9, 5? Grid 1.56 units per cell; wavelength 5 → sampled by ~3 cells, poor. Use wavelengths 26, 14, 8 with amplitudes 0.45, 0.3, 0.22 → crest-to-trough 2*(0.45+0.30+0.22)=1.94. Segment 1.56 vs wavelength 8: ~5 cells per wave — okay-ish. Could do 200 segments to keep it below 256. 400x400 units at 200 segments → 2 units/cell. Waves 26/14/9 → 13/7/4.5 cells. Fine. Or use 256 segments as allowed. 256x256 = 65k vertices, fine for mid-range GPUs. Keep 256.

Actually to reduce aliasing, maybe geometry 400x400 with 220 segments. Let's do 256 as allowed; fine.

heightAt in JS must match: same formula with same constants. Keep constants in a shared array.

Waves definition:
```
const WAVES = [
  { dir: normalize(1, 0.35), amp: 0.45, wavelength: 26, speed: 1.15, phase: 0 },
  { dir: normalize(-0.6, 1), amp: 0.32, wavelength: 13, speed: 1.6, phase: 1.7 },
  { dir: normalize(0.8, -0.7), amp: 0.24, wavelength: 7.5, speed: 2.2, phase: 3.9 },
];
```
heightAt(x,z,t): sum amp * sin(dot(dir,(x,z)) * (2π/wavelength) + t*speed + phase). Hmm speed as angular frequency. Good.

Note: spec says "at least 3 directional waves" and crest-to-trough 0.5–2 units: amplitudes sum 1.01 → 2.02 peak-to-trough. Slightly over 2; reduce to amp 0.42, 0.29, 0.21 → 0.92*2=1.84. Good.

Boat: Group with hull from primitives. Hull: could use a shaped geometry — e.g., a stretched, tapered box or a lathe. "Built from primitives" — hull from a few primitives. Let's build:

- Hull: use a scaled/cut shape. Simplest good-looking: elongated hull via ExtrudeGeometry? Or a half-cylinder capsule. Primitives allowed: use a stretched sphere? A boat hull can be made from a "capsule" scaled: SphereGeometry scaled (length along z, thin), lower half only? Hmm.

Alternative: LatheGeometry or custom hull via BoxGeometry with vertex manipulation — that's still primitives-ish. Let's do a nice hull: create a hull from an elongated shape using a CylinderGeometry with different top/bottom radius and then scale, or use a "boat hull" via parametric geometry. The spec says "A boat built from primitives (hull, deck or cabin, mast and sail; at least 3 meshes in one Group)". I'll construct:

- Hull: use a stretched half-capsule: SphereGeometry(radius=1, 24, 16), scale (1.4, 0.9, 3.2) — but that gives a rounded closed shape; sink it into water, deck on top. Looks acceptable but not boat-like. Better: use a hull made from a box with tapering via custom BufferGeometry? I can modify vertices of a high-seg BoxGeometry to taper — that's "primitives"-ish but maybe cleaner to use ExtrudeGeometry with a hull outline shape. ExtrudeGeometry of a boat-outline shape (top view) with depth, then scale... Hmm.

Simplest robust: build hull via LatheGeometry? No.

Let's do a custom hull geometry procedurally (it's fine — "built from primitives" means composed from basic shapes; a hand-made hull geometry is still fine, but let's keep primitive-based for safety):

Hull approach: THREE.CylinderGeometry(rTop, rBottom, length, 12, 1) rotated so axis along Z, with rTop > rBottom (tapered at bottom), then scale x to flatten? Hmm cylinder gives rounded cross-section; scaled cross-section gives elliptical boat-ish hull. Rotate so axis along boat length. Then add a deck: a flat box on top. Mast: cylinder. Sail: triangle via custom geometry or a plane. Use PlaneGeometry shaped... A sail: create a triangular shape with ShapeGeometry — that's not a primitive but it's a basic shape. Or use a "cone" flattened. Let's use Shape + ShapeGeometry for sails (mainsail and jib), plus boom (cylinder). Cabin: box with slightly rounded? box + cylinder roof (half-cylinder). That looks nice.

Hull alternative which looks quite good: use SphereGeometry with phiStart/phiLength to take a portion? Let's just do: hull from a "capsule-ish" scaled sphere bottom + deck box + inner rim. Simplest good-looking primitives combo:

- Hull base: SphereGeometry(1, 24, 12, ...) — actually let's construct a hull with a CylinderGeometry with radialSegments=16, rTop=1, rBottom=0.35, height=3.6, rotated 90° so the cylinder axis is along boat's Z (length). Then scale: x 0.55 (width), y 0.8 (depth). Cross-section becomes ellipse tapering toward bottom. Top rim is an ellipse ring radius 1 → scale x gives 1.1 wide. Deck: an elliptical disc (CircleGeometry radius 1 scaled same) placed at top of hull, color wood. That looks like a canoe/boat. Also add gunwale rim: a torus scaled? TorusGeometry(1, 0.08) scaled x 0.55? Torus rotated to horizontal, scaled x to match width. That gives rim. 

The hull extends along Z? CylinderGeometry axis is along Y by default; rotate X by 90° to make axis along Z. Length 3.8 (boat about 4 units long). 

Then maybe taper ends... cylinder can't taper along length. Fine — looks like a simple boat; good enough with nice materials and colors. Actually, let me improve: use two stacked shapes: main hull cylinder + a bow wedge? Keep simple; aesthetics matter more via colors/lighting.

Alternatively, I could do a proper parametric hull with BufferGeometry — not a "primitive" but allowed since spec doesn't forbid it; it says "built from primitives" descriptively though ("at least 3 meshes"). Hull, mast and sail = 3 mesh groups. I'll use the cylinder-based hull; it reads as a boat.

Maybe nicer: Use CapsuleGeometry? No.

Let me think about making the hull more boat-like: hull cross-section ellipse with top wider; with radius 1 scaled, 4 units long: fine.

Boat details:
- hull: CylinderGeometry(1, 0.45, 3.8, 18, 1) rotateX(PI/2), scale(0.55, 0.7, 1)? After rotation, Y is up? rotateX(Math.PI/2) maps cylinder axis (Y) to Z. Y becomes... rotateX by 90°: Y→Z, Z→−Y. So the cylinder's circular cross-section plane was XZ... wait cylinder cross-section is in XZ plane (radius in X and Z), height along Y. After rotateX(PI/2), height axis Y→Z, and cross-section plane XZ→XY? Let's compute: rotation about X by +90°: (x,y,z) → (x, y cosθ − z sinθ, y sinθ + z cosθ) = (x, −z, y). So original Y axis (0,1,0) → (0,0,1): along Z. Original cross-section plane (y=const, x horizontal, z depth): x stays x; z→ y: (0,0,1) → (0,−1? wait (0,0,1) → (0, −1? compute: x=0,y=0,z=1 → (0, −1*? ... y' = y cosθ − z sinθ = 0 − 1 = −1; z' = y sinθ + z cosθ = 0. So (0,0,1)→(0,−1,0): along −Y. So cross-section: x (width) and z→y (vertical). Good: cross-section is horizontal width x, vertical y. After rotate, scale (x: 0.55, y: 0.75, z: 1) to taper? No taper applied to length axis.

Hmm, cylinder radius taper is along its length axis (top radius vs bottom radius) which after rotation is along Z (boat length) — tapering hull along its length! Wait no: CylinderGeometry(radiusTop, radiusBottom, height): radius varies from top to bottom along axis. After rotateX(PI/2), axis along Z, so radius varies along Z from one end to the other — that makes the boat taper toward one end (radiusTop at z=+h/2, radiusBottom at z=−h/2). That gives a tapered hull — like a bow! rTop=0.55 (bow end), rBottom=1 (stern)? Hmm, that tapers one end — a boat tapers toward bow. Stern slightly narrower. Set radiusTop=0.45 (at front), radiusBottom=1.0 (stern)? Actually both ends should taper; a single taper is okay-ish: bow narrow. Alternatively use LatheGeometry: revolve a profile along the length with a profile curve that's widest in the middle — LatheGeometry rotates around Y axis; we can rotate to Z and scale x. Lathe profile: points (radius, height) from bottom bow... Lathe gives a radially symmetric body — an ellipsoid-ish hull. With radius varying along length: r(t) = sin(π*t)^0.5-ish → pointed ends. That gives a nice hull! LatheGeometry(points, 24) with profile from bottom... Lathe rotates around Y: points = (r, y) with y from −L/2 to +L/2, r(y) = 0.15 + sin(...)*0.85? But lathe is radially symmetric (circular cross-section) which after scale x=0.55 gives elliptical cross-section — boat-like, pointed ends. But the hull top would be open? Lathe from y=−1.9.. gives closed top/bottom if r→0 at ends... Cross-section ellipse with r(y) varying along length gives a plump fish shape — like a canoe. Then sink it: deck covers the top. Nice.

Simplest: do lathe hull + deck ellipse + rim torus scaled. Let's define profile:
```
pts = []
for i in 0..20: t = i/20 (0..1): y = (t-0.5)*3.6; r = 1.02 * Math.sin(Math.PI * (0.08 + 0.84*t)) ... 
```
Hmm let's just do r = Math.sin(Math.PI * t) ** 0.6 with slight offset. At t=0 and t=1, r=0 → closed ends (pointed bow/stern). Max r=1 at t=0.5. Good. Then scale: x*0.5 (width ~1.0 total? r=1 → width 1.0? scale 0.5 → width 1.0). Length 3.8. Height of hull: after rotation, cross-section radius r in (x,y) plane; scale y by 0.55 → hull depth ~1.1 (diameter 2*r*0.55 = 1.1 at max). Sink so waterline ~0.35 below top: position hull group y so that top of hull ~0.45 above water.

Deck: ellipse disc: CircleGeometry(1, 24) scaled (0.5, 0.28 after world?) place at y = hullTop − 0.05, scaled (0.5? ...) Hmm deck: CircleGeometry radius 1 scaled (0.48, 1, 1.6)? Deck should match hull interior: width ~0.9, length ~2.6. Use CircleGeometry(1, 28) → rotateX(-PI/2), scale (0.46, 1, 1.55). Wood color.

Rim: TorusGeometry(1, 0.06, 8, 32), rotateX(PI/2), scale(0.5, 1, 1.7)? Torus rotated to horizontal: torus default lies in XY plane with axis Z. rotateX(90°) → lies in XZ plane. Then scale x=0.5, z=1.7 → ellipse rim. Position at hull top. Good.

Mast: CylinderGeometry(0.06, 0.08, 3.4), at (0, y, 0.2?). Position z=0.15, y from deck up: deck at ~0.35, mast center y=0.35+1.7.

Sail: mainsail triangle: Shape with (0,0), (0, 2.6), (1.5, 0.15)? Actually a sloop rig: mainsail behind mast (along boom) and jib in front. Mainsail: vertices (0,0) at mast base of boom, up the mast, back to boom end: shape: moveTo(0, 0.02) lineTo(0, 2.4) lineTo(-1.6, 0.06) close. Boom: cylinder along z behind mast? Let's orient boat along Z: bow toward −Z or +Z? Let's say bow toward +Z... Place jib in front (bow): jib triangle from mast top-ish to bow tip: shape in local XY... Sails should be along the boat's length axis (Z). So sails lie in the YZ plane. Create ShapeGeometry in XY plane then rotateY(90°) to make it lie in ZY plane? ShapeGeometry lies in XY plane (x horizontal, y vertical). rotateY(Math.PI/2): x→ -z? (x,y,z)→(x cosφ + z sinφ, y, −x sinφ + z cosφ); φ=90°: (z, y, −x). So x-axis maps to −z; the sail in XY becomes z = −x, y vertical: sail extends along z. Good: shape with x from 0 (mast) to length (aft/forward), y up.

Mainsail (behind mast, toward stern): shape: (0,0) → (0, 2.3) → (1.5, 0.1) close (mast at origin, extends aft). After rotateY(90°), extends toward −z (stern if bow is +z). Good. Boom: cylinder radius 0.05 along z: CylinderGeometry rotateX(PI/2), length 1.55, at z = −0.78, y = deck+0.12.

Jib (forward of mast): shape: (0,0) → (0, 1.9)?? jib from mast top to bow: but jib has different shape: (0,0) top of bow? Let's do: shape (0, 0.15) → (0, 1.95) → (−1.9, 0.0)?? Forward direction after rotateY(90°) is +z? x→−z, so shape x positive → z negative. For jib extending forward (+z), shape x negative: shape: moveTo(0,0.1) lineTo(0,1.95) lineTo(−2.1,0.35)? Hmm jib attaches at bow tip (low, forward) and mast top (high, at mast). Points: bow tip at (0, ~0.15, z=+1.85); mast top at (0, 2.5, 0). In shape space (x=−z): bow tip x=−1.85, y=0.15; mast top x=0, y=2.5; mast base y=0.3ish. Triangle: (0,0.35) → (0,2.45) → (−1.85,0.15). After rotateY(90°) maps x→−z: −1.85 → +1.85 z. 

Also add hull interior: darker inset ellipse slightly below deck? Deck disc covers top. Add a small cabin? Optional: small box cabin behind mast. Keep: hull, deck, rim, mast, boom, mainsail, jib, maybe a cabin box — ≥3 meshes easily. Group all: hull, deck, rim, mast, boom, sails (2 meshes), cabin. Also maybe a small flag at mast top: tiny triangle.

Boat scale ~4 units long: hull length 3.8, mast up to ~2.8 above deck. Good.

Boat float logic: boat group at (x=12, z=14) with drift: maybe gentle drift: x = 12 + sin(t*0.05)*1.5, z = 14 + cos(t*0.04)*1.5 — drift slowly, staying within 25 units: distance sqrt(12²+14²)=18.4; drift ±1.5 keeps ~19.9 max. Good. Better keep tiny drift (1.0).

Each frame:
```
t = waveTime
y = heightAt(x,z,t) + offset (e.g., deck should sit such that hull sits in water: offset ~0.35? hull center: hull geometry centered at origin, max depth 1.1 (radius 1*0.55*2?). Let's set hull lathe profile radius max 1.0, scaled y by 0.5 → vertical half-extent 0.5. Deck at y≈0.35? Let's define geometry so that boat origin is waterline-ish: hull spans y from −0.55 (keel) to +0.45 (gunwale). Deck at y=0.28. Hull lathe: profile points y from −0.55..0.45? Hmm lathe rotates around Y axis with points (r, y). Points = (r(t), y(t)) where y from −0.45..0.45? Then we scale whole mesh y by 0.55? Let's simply build lathe with max radius 1.0, then scale y 0.5 → vertical half-extent 0.5 (radius 1). But the lathe profile's y is along its own axis which after rotateX(PI/2) becomes z (boat length). The vertical (cross-section) is r in x and y (after rotation). So vertical extent = r_max * scale.y. r_max=1.0 at mid-length, so vertical extent 0.55 with scale y=0.55. Width extent = r_max * scale.x = 0.55 (scale x 0.55 → width 1.1).

So hull geometry: LatheGeometry(points from t=0..1, y along original axis...) — wait lathe axis is Y; points (r, y). The hull length along lathe axis Y. After rotateX(PI/2), axis Y→Z? rotateX(+90°): Y→Z? earlier computed (0,1,0)→(0,0,1): yes axis along Z (length). Good: length 3.8 means y range −1.9..1.9 → wait lathe uses points' y as position along axis; so y range −1.9..1.9 gives length 3.8. Cross-section radius r(t) ∈ [0, 1]. Scale (x=0.55, y=0.55, z=1). Vertical extent = 0.55 at center, tapering to 0 at ends — like a canoe. 

Profile r(t): r = Math.sin(Math.PI * Math.pow(t, 0.9))? Let's just use sin(πt)^0.7, plus tiny minimum 0.02 to avoid degenerate. Also maybe make the bottom flatter by scaling y asymmetrically? Skip.

Hull position: boat origin at waterline. Hull mesh position y=0 (center) → vertical extent −0.55..+0.55. We want waterline at ~0.05 above keel... waterline cuts through hull at y=0 → hull visible from 0 to +0.55, keel below water 0.55. Reasonable. Deck at y=0.30 (inside hull top region). Rim torus at y=0.42. Hull max width 1.1 at center; deck ellipse scaled width 0.5*2=... deck CircleGeometry(1) scaled (0.47, 1, 1.6) → width 0.94, length 3.2. Rim torus radius 1 scaled (0.5, 1, 1.7): width 1.0, length 3.4, tube 0.06*? tube radius scaled... torus tube radius in torus's local XY? After rotateX(PI/2) and scaling, tube becomes ellipse-ish; fine, tube 0.07.

Mast at (0, y deck.., 0) with z=0.3? Rower: mast slightly forward of center: z=0.35. Boom behind mast: z=−0.75, length 1.6 → spans z −1.55..0.05. Mainsail behind mast from boom to mast: triangle with vertices (0, 0.45) mast base.. Let's place sail meshes as children of boat group with positions.

Sail vertices in local shape space (x=aft positive? we rotateY(90°) so shape x→−z; shape x positive → z negative (aft)). Mainsail: (0,0) mast base (at boom height), (0,2.35) mast top-ish, (1.55,0.12) boom end aft. After rotation, spans z from −0.? x=1.55 → z=−1.55. Boom spans to −1.55. Good.

Jib: (0,0.1), (0,2.0), (−1.9,0.18): after rotateY(90°): x=−1.9 → z=+1.9 (forward). Bow at z=+1.9. Good. Jib from deck ~0.45: position shape at y=0.5, z=0.35 (mast z)? Hmm sail meshes children of boat; sail local origin at mast position: set sail mesh position (0, deckY + 0.12, 0.35). Mainsail boom y = 0.42 (just above deck 0.30). Mast: cylinder from y=0.35 to y=2.9: height 2.55, center y=1.62, at z=0.35.

Jib shape from mast top 2.0 down to bow tip: bow tip at z=+1.85 (hull end 1.9). Sail local: (0, 0.05), (0, 1.85), (−1.75, 0.15)? After rotateY(90°), −1.75 → z=+1.75: from mast (z=0.35) to z=2.1? Hmm mast z=0.35, sail local origin at (0, deckY+0.12, 0.35). Jib shape x from 0 (mast) to −1.75 → world z from 0.35 to 0.35+1.75 = 2.1. Hull bow at z=+1.9. Slightly over — set jib x to −1.5 → z=1.85. Good. Height: y from 0.05 to 1.85 local → world 0.47..2.32. Mast top 2.9. Jib top 2.32 < mast top. Fine.

Mainsail local x 0→1.55 → z 0.35→−1.2. Boom at z −0.42? boom spans z=0.35−1.5=−1.15..0.35? boom length 1.5, center z=0.35−0.75=−0.4, y=0.42.

Flag: small triangle at mast top: shape (0,0) (0.45, 0.12) (0, 0.25)? Place at mast top (0, 2.85, 0.35), rotateY so it streams sideways? Flags stream aft: along z. Shape in XY; we want the flag extending along −z with flutter... keep static-ish, rotateY(90°): x→−z, extends aft along −z? shape x positive → z negative: flag from mast extending aft. Good: (0,0) → (0, 0.3) → (−? ) hmm flag: moveTo(0,0) lineTo(−0.55? ) Let's: shape triangle: (0,0),(0,0.26),(−0.5,0.13)? x positive → z negative: flag extends aft. whatever.

Boat materials: wood (hull) #7a4a2b-ish, deck lighter #c9a06a, sails cream #f3ead8 with slight translucency? MeshStandardMaterial with flatShading? Nice: hull color #a34d2a (red-brown), deck #d8b98a, mast dark #5a3a22, sails #f5eeda double-side.

Boat dynamics: sample heightAt ahead/behind (z ±1.4) and beside (x ±0.9): pitch = atan2(h_front − h_back, 2.8); roll = atan2(h_left? ...). Forward vector: boat could yaw slowly? Add slow yaw oscillation: boatYaw = sin(t*0.1)*0.15? Yaw adds complexity but fine: rotate group around Y by yaw; sample heights along yaw direction. Keep yaw small (e.g., 0.35 rad base + slow oscillation) so boat points roughly toward camera/island. Let's set baseYaw = Math.atan2 of... boat at (12,14), want bow pointing toward... toward camera-ish or along shore. Camera at (35,12,35) looks at origin; boat in front of island. Pointing bow toward camera-ish means bow toward (35,35) dir = yaw ~ 45°: forward vector (sin(yaw), cos(yaw))? If boat local +Z is forward, group.rotation.y = yaw rotates +Z to (sin(yaw), 0, cos(yaw)). Yaw = atan2(35−12, 35−14) = atan2(23, 21) ≈ 0.83 rad. Let's have boat slowly wander: yaw = 0.83 + sin(t*0.07)*0.25.

Sample: fwd = (sin(yaw), cos(yaw)); aft = −fwd; right = (cos(yaw), −sin(yaw))? right vector: rotate forward by −90°? In three.js, for rotation.y = yaw, local +X maps to (cos(yaw), 0, −sin(yaw)). Local +Z maps to (sin(yaw), 0, cos(yaw)). Right = +X local = (cos(yaw), 0, −sin(yaw)). OK.

hFront = heightAt(x + fwd.x*1.4, z + fwd.z*1.4, t); hBack = heightAt(x − fwd.x*1.4, ...); hRight = heightAt(x + right.x*0.9, ...); hLeft similar. y = heightAt(x,z,t) + offsetY (0.15?). Hull center at origin: keel at −0.55, gunwale +0.55. Waterline should sit slightly above keel: waterline at hull origin + 0.05? If boat origin at waterline: group y = height + 0.02. Hull sinks 0.55 below water at keel (fine, hull is elliptical; waterline at center → half submerged). Maybe raise: group y = height + 0.30 → waterline at hull's lower third, hull shows 0.25 above water + rim. Hmm — hull vertical extent at center is 0.55 (scale y 0.55 with r=1). Waterline at 0.05 above center: visible hull height 0.5, keel submerged 0.5. Looks okay. Deck at 0.30 above water. Fine: group y = h + 0.02; hull center 0 → waterline ~0.02 slightly above center.

Pitch: group.rotation.x? Boat forward along +Z with pitch rotation about X axis: rotation.x positive rotates +Z downward? Rotation about X by θ: (0,0,1) → (0, −sinθ? compute: y' = y cosθ − z sinθ = −sinθ; z' = y sinθ + z cosθ = cosθ. So +Z tips down (y negative) for positive θ. Pitch = atan2(h_back − h_front, 2.8) → if front higher (h_front > h_back), boat should pitch nose up = rotation.x negative. rotation.x = atan2(h_back − h_front, 2.8). Check: h_front > h_back → numerator negative → rotation.x negative → +Z tips up. Yes.

Roll: rotation.z? For rotation about Z: (1,0,0) → (cosθ, sinθ, 0): +X tips up for positive θ. If right side higher (h_right > h_left), boat should roll so right side up → rotation.z positive? local +X is right; tips up means rotation.z positive (as computed (1,0,0)→(cosθ, sinθ, 0)). Yes: rotation.z = atan2(h_right − h_left, 1.8). But combined with yaw; order 'YXZ' maybe: set group.rotation.order = 'YXZ'; rotation.y=yaw, rotation.x=pitch, rotation.z=roll. With order YXZ, yaw applied first then pitch then roll — good (boat pitches/rolls in its own frame).

Offset constant: offsetY = 0.15? Let's use +0.10 and hull sinking a bit into water (looks sturdy). Actually hull bottom at center depth 0.55; if waterline at +0.10 above center, keel is 0.45 below water, visible hull 0.45 tall above water: good.

Add slight bobbing extra? The heightAt handles it.

Island: procedural. Build via a radial height function: radius r, height h(r) = peak * smooth profile. Island ~36 units across at waterline (radius ~18), peak ~7. Let's define island mesh: CircleGeometry? Better: custom radial grid: rings × sectors. Use PlaneGeometry(50, 50, 96, 96), then for each vertex compute d = length(x,z); height = islandHeight(d). islandHeight(d) = peak * max(0, 1 − (d/R)^2)? That gives parabolic cone. Make it nicer: h = peak * (cos(d/R * π/2))^1.5 for d<R, else 0? With R=20, peak=7: beach ring near d=14-18 (height ~0.3-1.5). Sink base below water: h can be negative: make island rise from depth: h(d) = peak * profile(d) − baseDepth*(1−...)? Simpler: h(d) = (peak + 2.5) * (cos(clamp(d/R,0,1) * π/2))^1.3 − 2.5 → at d=0: peak; at d=R: −2.5 (below water). Waterline ~ (peak+2.5)*cos(...)−2.5 = 0 → cos(...) = 2.5/(peak+2.5). With peak 7: cos = 2.5/9.5 = 0.263 → angle 74.7° → d/R ≈ 0.83 → R=20 → waterline radius ~16.6. Good: ~33 units across at waterline, R=20 total footprint 40, peak 7. 

Vertex colors: sand near water/low: color lerp from sand (#e8d8a8) low → grass (#4f9e4a) mid → rock/gray at high? Peak above water 7; grass 2–5, rock on the peak? Tropical island: sand at beach, lush grass higher, maybe rock at peak. Also foam/wet sand near water line. Use smoothstep blends.

Add noise for variation: h += noise(x*0.15, z*0.15) * 0.6 scaled by (1−d/R)? Textureless noise: simple pseudo-random value noise via sin combos — deterministic. Use a small value-noise function in JS: n = sin(x*12.9898 + z*78.233)*43758.5453 % 1... For smoother noise use layered trig. Fine.

Also maybe two-tone rock: mix grass→rock by height.

Island geometry: PlaneGeometry(50,50,110,110) → ~12k verts, fine. Rotate to horizontal, displace y. Then compute normals via computeVertexNormals. Vertex colors assigned per vertex by height & d. Material: MeshStandardMaterial({ vertexColors: true, roughness: 0.95 }). receiveShadow = true. Also castShadow maybe (island casting on water? water is ShaderMaterial; receiveShadow won't work on ShaderMaterial easily. Island casting shadow onto ocean requires shadow map support in custom shader — skip; island casts onto itself; boat casts shadow onto... ocean can't receive. Hmm — boat shadow on water: could fake with an ellipse blob shadow under boat. Let's add a soft circular dark gradient mesh (radial texture via canvas? no textures... generate via CanvasTexture — that's not a network asset, allowed; "no external assets" — canvas-generated is fine). Or simpler: a flat dark ellipse transparent mesh following boat at water surface height, slightly below waterline to avoid z-fighting with waves — but waves move; put blob at boat x,z at y = heightAt+0.02, rotated flat, with opacity ~0.35, size ~ 3x2. That grounds the boat on the water. 

But note boat near shore (distance 18.4 from origin, island radius ~16.6 at waterline): boat is in shallowest zone near beach — foam near shore will look great around it.

Palms: at least 5 palms, positioned on island. Each: curved trunk (stacked segments or a curved tube) + leaf crown. Draw ALL leaves of all palms as ONE InstancedMesh with ≥30 instances, sway in wind by updating instance matrices every frame. Trunks could also be instanced, or regular meshes (5-6 trunks) — trunks can be individual meshes or an InstancedMesh too; only leaves must be one InstancedMesh with ≥30 instances. 6 palms × 8 leaves = 48 instances. Good (≥30).

Trunk: curved — use TorusGeometry segment? Better: custom curved tube via TubeGeometry along a quadratic bezier curve — but that's fine (not a leaf). Or stack of cylinders slightly offset — "a curved trunk". TubeGeometry along CatmullRomCurve3 with tapered? TubeGeometry has constant radius. Could use custom: create trunk via LatheGeometry? Simpler: curved trunk from stacked cylinder segments (6 segments) with slight offsets and decreasing radius — looks stylized-good. Or TubeGeometry with constant radius 0.14 — fine with bark color brown. Add slight taper: scale by making two tubes? Keep TubeGeometry constant radius, radius 0.16 → fine. Trunk height ~3.2, curved: base at (x,y,z), tip offset by ~0.8 toward random direction.

Alternatively, trunk via ConeGeometry with bend... TubeGeometry is cleanest.

Leaves: each leaf is a tapered shape — use a PlaneGeometry(0.5, 2.2, 1, 6) bent downward? Leaf shape: elongated diamond/leaf. Create leaf geometry: PlaneGeometry with custom curve: vertices along length, width tapering (sin curve), bend downward along z (droop). Then instance it with rotations: 8 leaves around crown, each tilted outward ~50-70° from vertical, random roll. Leaf color: green gradient — use two greens via vertex colors? MeshStandardMaterial color green with vertexColors maybe. Keep simple: single-tone green with roughness; maybe two-tone by second InstancedMesh? Only one InstancedMesh allowed? Not allowed to exceed... spec says draw ALL leaves as ONE InstancedMesh — one instanced mesh total. So one geometry, one material. Use vertex colors on leaf geometry for gradient (darker at stem, lighter at tip) — works with vertexColors:true.

Leaf geometry: PlaneGeometry(0.55, 2.3, 1, 8) → vertices: for each vertex, let t = (y + 1.15)/2.3 (0 at base, 1 at tip). width factor = sin(π * min(t*1.15, 1))^0.8 * ... width = 0.55 * sin(π * (0.15 + 0.85t))? Let's design: leaf base narrow, mid wide, tip pointed: width(t) = 0.55 * sin(π * (0.12 + 0.88*t))? At t=0: sin(0.12π)=0.37; at t=0.5: sin(0.56π)=0.98; at t=1: sin(π)=0 → pointed tip. Hmm at t=1 width 0 → tip pointed. Base: 0.37*0.55=0.2 — narrow base. Good.

Bend: z = −(droop): y-length axis is plane's Y; we rotate leaf so length points outward-down; bend along length: set z = −(2.3^1.5? ) Let's do bend = -(t*t)*1.1 (droop downward in leaf local space, +y length axis, bend toward −z). Also ripple: z += sin? Keep z = -1.15 * t*t. And vertex colors: lerp dark green (#1e6b2f) at base to bright (#57b33f) at tip? Actually tip darker? Leaf looks better gradient from dark stem to vivid mid to dark tip? Keep: base #2f8f3e → tip #7fce4e? Something vibrant.

Matrix per leaf per frame: compose from position (crown tip), rotation (yaw around trunk + tilt + droop), sway = sin(t*windSpeed + phase)*amp. Implementation: for each leaf i, store base params: palm tip position (world? or local?). InstancedMesh added to scene (not island group) at origin; instance matrices in world space. Palm tips: compute palm positions on island (deterministic pseudo-random), each palm has crown tip position (x, y, z) computed from trunk curve endpoint. Each frame compute swayed rotation quaternion and set matrix. 48 leaves × per-frame matrix compose — trivial.

Per leaf: quaternion = qYaw(leafAngle) * qTilt(tilt) * qRoll? Order: start with rotation that maps leaf +Y axis to outward-down direction. Simplest: build leaf local: length along +Y. For each leaf: m = Matrix4().makeRotationY(leafYaw).multiply(makeRotationX(tilt)) → rotate around X by tilt: +Y tilts toward +Z? Rotation about X by θ: (0,1,0) → (0, cosθ, sinθ). So leaf tips toward +Z and down as θ increases. Then add sway: rotate about X by (tilt + sin(time)*swayAmp). And roll around leaf axis: add yaw... Let's compose: 
```
const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt + swayAngle*swaySpeedPhase, leafYaw, 0, 'YXZ'))? 
```
Order matters. Let's do Euler(tilt + sway, leafYaw, roll, 'YXZ'): applies yaw then tilt then roll? Euler order 'YXZ' applies... In three.js Euler 'YXZ' means rotation applied as Y then X then Z (intrinsic?). THREE.Euler order 'YXZ': the rotation matrix is R = Ry * Rx * Rz. So vector v → Ry(Rx(Rz v)). So with yaw=leafYaw, tilt=θ, roll=0: leaf +Y → Rx(θ)*(0,1,0) = (0,cosθ,sinθ) → then Ry(leafYaw): (sin(yaw)*sinθ*? ...) → direction (x: sinθ*sin? ...). Ry(θ): (x,y,z) → (x cosθ + z sinθ, y, −x sinθ + z cosθ). So (0,cosθ,sinθ) → (sinθ sin(yaw), cosθ, sinθ cos(yaw)). Good: leaf points outward at yaw, tilting down. 

Sway: θ_eff = tilt + sin(time*1.6 + phase)*0.12 (plus wind gust: + sin(time*0.7 + palmPhase)*0.15 per palm). Also sway around the other axis slightly: extra roll = sin(time*1.3 + phase2)*0.08. And maybe slight position bob: position y unchanged.

Position: crown tip pos + stem offset along leaf dir small (0.05). Actually position leaf base at crown tip exactly; leaf base at center of leaf geometry? Leaf geometry: length 2.3 along +Y centered at origin? PlaneGeometry centered → y from −1.15 to +1.15. We want leaf base at crown: translate leaf geometry so base at origin: geometry.translate(0, 1.15, 0). Then instance position = crown tip. Then rotation tilts it outward. 

Also add small coconuts? Optional spheres at crown — adds charm: one coconut mesh per palm (individual meshes fine). Trunk: shared TubeGeometry? Trunks are individual meshes (5-6) — fine, not required to be instanced. Trunk geometry: TubeGeometry along QuadraticBezierCurve3 from base (x, baseY, z) to tip with control for curve. baseY = island height at base position (sample our islandHeight function). Trunk radius 0.16, radialSegments 8, tubularSegments 12. Also add a slightly larger "collar" at base? skip.

Island height sampling for palms: h_island(x,z) = our function. Palms at radius 4–11 from center. Compute y = islandHeight(px, pz).

Palm positions: 6 palms: angles/radii: e.g., (r=5.5, a=0.5), (r=7.5, a=1.9), (r=4.5, a=2.8), (r=9.5, a=3.7), (r=6.5, a=4.8), (r=10.5, a=5.6). Check island height > 0.5 there. IslandHeight: peak 7 at center; at r=10: cos(π/2 * 10/20)=cos(45°)=0.707; 0.707^1.3 ≈ 0.64; h = 9.5*0.64 − 2.5 = 6.08−2.5 = 3.58? Wait formula: h = (peak+2.5)*profile − 2.5 where profile = cos(clamp(d/R,0,1)*π/2)^1.3. At d=10, R=20: profile = cos(45°)^1.3 = 0.707^1.3 ≈ 0.636. h = 9.5*0.636 − 2.5 = 3.54. At d=15: profile=cos(67.5°)... wait π/2*15/20 = π*0.375 = 67.5°; cos=0.383; ^1.3 = 0.383^1.3 ≈ 0.283; h = 9.5*0.283−2.5 = 0.19. So beach at ~14-16. Palm at r=10.5: h≈3.1. Good.

But wait — noise added; palm base y should account noise: use same function.

Palms must be on the island and cast shadows. castShadow = true for trunks and leaves instanced mesh. InstancedMesh castShadow = true works.

Sky: use Sky addon ('three/addons/objects/Sky.js') — nice and realistic with sun position. Then DirectionalLight positioned at sun direction * distance. Sky uniforms: turbidity, rayleigh, mieCoefficient, mieDirectionalG, sunPosition. Exposure via renderer.toneMappingExposure ~0.55 (Sky is bright). Typical example: turbidity 10, rayleigh 3, mieCoefficient 0.005, mieDirectionalG 0.7, elevation ~20°, azimuth ~180? Choose sun elevation ~25°, azimuth such that sun light direction from ~ (0.6, 0.5, 0.5)? Let's compute sun vector: elevation 22°, azimuth 135°? Sky shader's sunPosition: from elevation/azimuth: position = new Vector3().setFromSphericalCoords(1, phi, theta) where phi = (90−elevation)° in rad, theta = azimuth° in rad. Let's just pick sun direction dir = normalize((−0.55? ...). We want the sun roughly behind camera so the scene is lit from camera side and shadows fall away from camera: camera at (35,12,35) looking at origin → light from direction (35,25?,35) roughly. Choose sunDir = normalize(vec3(0.62, 0.45, 0.62))? Actually directional light position = sunDir * 120. Shadow camera covers island+boat: set orthographic bounds ~ ±35.

Fog: scene.fog = new THREE.Fog(color, 80, 260)? Ocean extends to 400/2=200; fog from ~90 to ~230 blends horizon into sky. Sky dome radius? Sky is a huge sphere; fog would affect sky if sky material responds to fog — Sky material has fog: false by default I think. Set fog color similar to horizon color (#cfe8ef / light blue). Tone mapping ACES, exposure ~0.6? Sky example uses exposure 0.5. We'll tune: ACESFilmic, exposure 0.55.

But wait: our ShaderMaterial ocean — tone mapping applies to it (material.toneMapped default true for ShaderMaterial? For ShaderMaterial, tone mapping is not applied automatically! ShaderMaterial ignores toneMapping unless you include tonemapping_fragment chunk. Actually the tonemapping applies in the output via `#include <tonemapping_fragment>` which is in built-in materials; ShaderMaterial doesn't include it automatically. Similarly sRGB encoding output: r-output... In modern three.js (r152+), renderer.outputColorSpace = SRGBColorSpace; built-in materials include colorspace_fragment. ShaderMaterial must include those chunks manually. To keep consistent look, I'll add `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` at end of fragment shader and set material.toneMapped... hmm. The chunks operate on gl_FragColor / outColor. In newer three (r155+): chunks: `#include <tonemapping_fragment>` applies toneMapping(gl_FragColor.rgb) if material.toneMapped and renderer.toneMapping != None — the chunk is compiled conditionally based on defines set from renderer state? For ShaderMaterial, does the renderer inject tonemapping_fragment define? The chunk uses `#if defined( TONE_MAPPING )` — TONE_MAPPING define is set by the renderer for materials with toneMapped=true... For ShaderMaterial, the program is built with standard defines including... I believe ShaderMaterial does get tonemapping/colorspace defines? Hmm.

Safer: in my fragment shader, do the color math in linear space, then apply manual ACES tone mapping and sRGB conversion manually with a simple formula — that's deterministic regardless. Use: color = pow(color, ...) hmm ACES fit: use common approximation:
```
vec3 aces(vec3 x){ return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14), 0.0, 1.0); }
```
and then linear→sRGB: pow(c, 1/2.2) or proper sRGB function. Then no colorspace chunks needed. And set renderer.outputColorSpace = SRGBColorSpace (default) — but then the renderer will ALSO convert? No — renderer's colorspace conversion happens via material chunks; a raw ShaderMaterial whose gl_FragColor we've already encoded to sRGB would be passed straight through. But wait: the final renderer output pass doesn't re-encode; the material is responsible. So doing manual sRGB encode in my shader is correct and avoids double conversion. But careful: three.js r152+ outputColorSpace sRGB → renderer expects materials to output sRGB via colorspace_fragment; ShaderMaterial default? The renderer checks material.toneMapped? For ShaderMaterial, `tonemapping_fragment` chunk is included in template only if you write it. If you don't include it, the raw output is written. But there's a subtlety: the WebGLRenderer may enable an sRGB8 framebuffer? No — default is linear drawing buffer; colorspace conversion are material-side. So manual encode is right.

Alternatively use onBeforeCompile on MeshStandardMaterial for ocean — more "real" but more fiddly. Manual ShaderMaterial with manual tonemapping is fine and fully controlled. For built-in materials (island, boat, palms), three handles ACES via renderer.toneMapping + outputColorSpace automatically. Good.

Foam: `float foam = smoothstep(...)` based on wave height normalized + shore distance. Compute normalized height hn = h / maxAmp(0.92). Crest foam: smoothstep(0.55, 0.9, hn) * 0.5 with noise flicker (use 4-octave-ish sin noise on world pos + time). Shore foam: d = length(worldPos.xz); foam = smoothstep(16.5, 14.0, d)?? Islands waterline radius ~16.6; foam band at d in [13.5, 17.5]: foam = smoothstep(17.8, 15.5, d) * 0.8 → stronger near shore. Animated: offset by sin(time*2 + d*2)*0.5. Mix into color, white.

Also shallow color near shore: shallow factor = 1 − smoothstep(10.0, 26.0, d). Shallow color: turquoise #35c4b5 / teal; deep: #0b3d5c or #06263f. Blend. Nice.

Fresnel: viewDir = normalize(cameraPosition − worldPos). fresnel = pow(1 − max(dot(viewDir, normal), 0), 5)? Standard: f0 0.02-ish, schlick: F = 0.02 + 0.98*pow(1−cosθ, 5). Then sky reflection color: gradient: mix(horizonColor, zenithColor, reflectY^0.5) where reflectY = max(reflectDir.y, 0). Also could add sun glint: spec = pow(max(dot(reflectDir, sunDir),0), 200) * sunColor * 2. Actually specular should reflect sun: reflect view about normal; spec = pow(max(dot(reflect(-viewDir, n)? ... standard: half vector H = normalize(viewDir + sunDir); spec = pow(max(dot(n, H), 0), 220) * strength. Both fine. Use Blinn-Phong.

Sky color gradient function shared with Sky dome? Sky addon renders its own shader sphere; pick horizon color manually (#bfd9e4?) to match Sky's look; close enough since fog blends far ocean. Let me choose Sky params: elevation 24°, azimuth 155°? Directional light direction should match Sky sun. Sky addon: `sky.material.uniforms['sunPosition'].value.copy(sunDirection)` where sunDirection from spherical coords. DirectionalLight position = sunDirection * 100.

sun elevation: 20°, azimuth: 130°? Let's compute desired: camera at (35,12,35) i.e., azimuth ~45° (southeast-ish? camera azimuth in (x,z): atan2(x=35,z=35) = 45°). Sun direction should light the scene from camera side so island/boat front faces (facing camera) are lit: put sun azimuth ~40° (same direction as camera azimuth) with elevation 28°. Sun from direction (sin(40°)*cos(28°), sin(28°), cos(40°)*cos(28°)) = (0.643*0.883, 0.47, 0.766*0.883) = (0.568, 0.47, 0.676). Elevation: angle of vector above horizon = asin(0.47) ≈ 28°. For Sky addon, sunPosition is direction from zenith... The Sky shader's sunPosition is a direction vector; elevation/azimuth params: phi = (90 − elevation) * DEG2RAD; theta = azimuth * DEG2RAD. setFromSphericalCoords(1, phi, theta) gives Vector3 with x = r sin(phi) sin(theta), y = r cos(phi), z = r sin(phi) cos(theta). So for sunDir (0.568, 0.47, 0.676): y = 0.47 → cos(phi)=0.47 → phi=62° → elevation 28°. sin(phi)=0.883; x/ (sinφ) = 0.643 = sin(theta) → theta = 40°. z/sinφ = 0.766 = cos(theta) → theta=40°. So elevation 28°, azimuth 40°. setFromSphericalCoords(1, phi, theta) — yes.

Sky uniforms: turbidity 6, rayleigh 1.8, mieCoefficient 0.006, mieDirectionalG 0.78, sunPosition = sunDir. Exposure: renderer.toneMappingExposure = 0.55? Sky expects exposure ~0.5-0.7. Let's use 0.55... hmm with ACES and sRGB, typical three.js Sky example uses toneMappingExposure 0.5. Good.

But my ocean shader does manual tonemapping + sRGB with exposure param — replicate constants: aces(color * exposure) then sRGB. Set uniform exposure = 0.55. And scene.fog color must match Sky's horizon: use #cfe0e6-ish. Fog: THREE.Fog(new THREE.Color(0.83, 0.88, 0.90), 90, 240)? Fog applied to built-in materials (island, palms, boat) automatically; sky unaffected. Ocean ShaderMaterial: implement fog manually in fragment: fogFactor = smoothstep(fogNear? Use classic linear fog: f = clamp((dist − 90)/(240−90)), mix(color, fogColor, f). distance = length(worldPos − cameraPosition). Include fogColor uniform matching scene.fog.color. Good.

Manual tonemapping in ocean vs three's ACES in other materials: three's ACESFilmicToneMapping uses a slightly different implementation (RRTAndODT fit). My approx is close enough visually.

Now camera: PerspectiveCamera(fov 50? maybe 45), position (35,12,35), lookAt (0,2,0). OrbitControls with target (0,2,0) — allowed, starts there. Add damping. Fine.

Shadow: renderer.shadowMap.enabled = true; type PCFSoftShadowMap. DirectionalLight castShadow, shadow.mapSize 2048, shadow camera left/right/top/bottom ±40, near 10 far 250, bias −0.0005, normalBias 0.02? position at sunDir*90 + target (0,0,0). Add light.target at origin (default target is a Object3d at origin; adding light.target to scene needed for target position changes — default target at (0,0,0) is fine without adding? Actually DirectionalLight.target must be added to scene if its position needs to be non-default; default target position (0,0,0) works if the target object isn't in the scene? The light uses target.matrixWorld; if target isn't in the scene graph, its matrixWorld stays identity → position (0,0,0) — works. Add light.target to scene anyway.)

Ambient/hemisphere: HemisphereLight(skyColor 0xbfe3ff? , groundColor 0x2e5d43? , 0.5) + maybe small ambient. Hemisphere gives nice fill.

Boat casts shadow: each mesh castShadow = true. Islands receive: island.receiveShadow = true; island castShadow = true too (self-shadow on water? water doesn't receive; island onto itself fine — might cause acne; use bias). Boat castShadow onto... water can't receive standard shadows (ShaderMaterial). Blob shadow under boat handles that. Also maybe boat shadow onto... island far away. Fine.

Leaves: MeshStandardMaterial with vertexColors, side: DoubleSide, roughness 0.8. InstancedMesh count = palms*leaves. castShadow = true.

Trunks: MeshStandardMaterial color #7b5233, roughness 0.9.

Hull etc. castShadow.

Island also should receive shadows (boat won't be over island). Palm shadows fall on island — nice with PCFSoft.

Performance: ocean 400x400 at 256x256 verts (65k) fine. PlaneGeometry(400,400,256,256) = 257*257 = 66k verts, ~131k tris. Fine.

Sky: Sky addon at scale... Sky mesh is a big sphere (radius 450000?) — Sky material handles big scale; typical usage: sky.scale.setScalar(450000) with camera far 2000000. Camera far must be large enough: camera.far = 2000? Sky sphere radius is 450000 by default? Let's check Sky addon: Sky geometry is a BoxGeometry(1,1,1)? Actually Sky is a BoxGeometry(1,1,1) with the shader mapping direction from position. In the example: `sky.scale.setScalar(450000)`. Camera far 2000000. Hmm — that's heavy far plane but fine. Alternatively avoid Sky addon and write my own gradient sky dome — but spec explicitly allows Sky addon; using it is "allowed", not required. Custom gradient dome gives me full control and matches fog color exactly; but Sky addon is nicer looking. Let's use Sky addon with scale 1000 and camera far 5000? The Sky shader computes direction from position regardless of scale? Let me recall Sky shader: `vWorldDirection = worldPosition.xyz;` in vertex (after modelMatrix?) Actually:

```
vec4 worldPosition = modelMatrix * vec4( position, 1.0 );
vWorldDirection = worldPosition.xyz;
```
and fragment computes based on vWorldDirection normalized... and sunPosition uniform direction. Scale 1000 works (any scale). Camera far 10000 fine. Let me set scale 1000, far 5000. Fog on sky: Sky material has fog: false. Good.

Sky horizon color roughly: with elevation 28°, rayleigh 1.8, the horizon is whitish-cyan. Fog color pick #c9dbe4. Tune.

Hmm, but renderer clear color: scene.background not needed since sky covers everything. Fog blends far ocean edge (at 200 units away ~ distance from camera up to ~250) into horizon color #cfe0ea; sky at horizon similar. Should blend smoothly.

Now the ocean vertex shader: displace position.y? PlaneGeometry rotated -90° about X so it lies in XZ plane (x → x, y=0, z → z). I'll create PlaneGeometry(400,400,256,256) then rotateX(-Math.PI/2) so it's horizontal in XZ with y up. Then in vertex shader, position is local: x = position.x, z = position.z, y=0. Compute displacement:

```
float totalHeight = 0.0;
vec2 grad = vec2(0.0); // dH/dx, dH/dz
for each wave:
  float k = 2π/λ;
  float phase = k * dot(dir, pos.xz) + t * speed + phase0;
  totalHeight += amp * sin(phase);
  grad += amp * k * dir * cos(phase);
pos.y += totalHeight;
normal = normalize(vec3(-grad.x, 1.0, -grad.y));
```
Pass worldPos and normal to fragment. But note: rotateX is applied to geometry, so position attribute already horizontal — good, in shader position.xz are world (mesh at origin).

I need waves consistent in JS heightAt: same formula: h(x,z,t) = Σ amp * sin(k*(dir.x*x + dir.z*z) + speed*t + phase). Yes.

In shader, pass t as uniform waveTime, and also pass same constants. To keep single source of truth, build shader source string from the WAVES array via template literal. 

Fragment: 
```
vec3 V = normalize(cameraPosition - vWorldPos);
vec3 N = normalize(vNormal);
vec3 L = normalize(sunDir); // uniform
float ndl = max(dot(N, L), 0.0);
vec3 R = reflect(-L, N); // hmm for spec we use half-vector approach:
vec3 H = normalize(V + L);
float spec = pow(max(dot(N, H), 0.0), 240.0) * 2.2;
vec3 F = fresnel: float f = 0.02 + 0.98*pow(1.0 - max(dot(N,V),0.0), 5.0);
sky reflect color: R = reflect(-V, N); vec3 skyCol = mix(horizon, zenith, pow(max(R.y,0.0), 0.6));
vec3 base = mix(deepColor, shallowColor, shallowFactor);
base *= (0.75 + 0.45 * ndl?) hmm light the water: base *= 0.55 + 0.45*ndl;
vec3 col = mix(base, skyCol, clamp(f*0.85,0.0,1.0));
col += spec * sunColor * 1.5;  // glitter
+ foam: foam factor; col = mix(col, vec3(0.95,0.99,1.0), foam);
+ fog: fogFactor from distance; col = mix(col, fogColor, fogFactor);
+ tonemap + sRGB encode;
```
Also add subtle normal-perturbed noise for sparkle: perturb normal with small sin-based noise for texture: N = normalize(N + smallPerturb). Add ripple: high-frequency normal detail: e.g., `vec2 ripple = vec2(sin(worldPos.x*6.1 + t*2.3), sin(worldPos.z*5.3 - t*1.9)) * 0.03;` N = normalize(N - ripple.xy?) fine.

Foam animation: 
```
float shoreDist = length(vWorldPos.xz);
float shoreFoam = smoothstep(19.0, 15.2, shoreDist + sin(t*1.8 + shoreDist*1.5)*0.8);
float crest = smoothstep(0.45, 0.85, vHeight/0.92); // vHeight normalized 0..1-ish
float foam = clamp(shoreFoam * 0.9 + crest*0.35*crestNoise, 0.0, 1.0);
```
crestNoise: `n = sin(dot(vWorldPos.xz, vec2(2.7,3.3)) + t*3.0)*0.5+0.5` combine with another to break uniformity.

Manual aces: apply exposure first: col *= exposure (0.55? no — that's for sky). Hmm: built-in materials get toneMapped with exposure renderer.toneMappingExposure = 0.55. My manual pipeline: col *= uExposure; color = aces(col); sRGB encode. Set uExposure = 0.55 to match. Sky also exposure 0.55. Consistent.

sRGB encode function: 
```
vec3 srgb(vec3 c){ return mix(c*12.92, 1.055*pow(c, vec3(1.0/2.4))-0.055, step(0.0031308, c)); }
```

Note: in linear space, color choices: define deepColor = new Color('#0a4d68')... Colors specified in hex are sRGB; three's THREE.Color with ColorManagement enabled converts to linear automatically (r152+ default: ColorManagement.enabled = true, new THREE.Color(hex) converts). When passing colors to ShaderMaterial via uniforms, pass as Vector3/Color — uniform colors are passed as-is (linear values if color management converted). I'll pass new THREE.Color(...) and use directly as linear. For built-in materials, colors passed also convert. Consistent.

Simplest: pass colors as THREE.Color objects to uniforms, use in shader as linear (three passes .r,.g,.b — these are linear-srgb values after management). Good.

Sun specular tint: warm white.

Now fog uniform: uFogColor = scene.fog.color (linear after management — pass color object), uFogNear 90, uFogFar 240.

Ocean mesh: receiveShadow false (standard shadows not supported); castShadow false. Fog manual. Note: boat blob shadow mesh: CircleGeometry radius 1, MeshBasicMaterial with alpha map? Use canvas-generated radial gradient texture for soft ellipse. CanvasTexture from offscreen canvas: 128x128, radial gradient rgba(0,0,0,0.45)→0. Mesh: PlaneGeometry(3.4, 4.6) rotated flat, scaled? Rotation: align with boat yaw; position y = waveHeight + 0.03, following boat. It should sit slightly above water surface (waves displace ±1) — waves at boat: height ≈ h; the blob at h+0.03 with size 3.4x4.6: waves near boat ±0.5 could poke through blob. Blob could clip with waves. Alternative: skip blob; put boat shadow via a dark transparent ellipse that also conforms? Simpler: attach a Mesh (plane with radial gradient texture) to the boat group at y = −(heightAt offset)+0.05? It would rotate with pitch/roll — bad. Attach to scene, update each frame: position (x, heightAt(x,z,t)+0.06, z), rotation.y = yaw, rotation.x = −90°, opacity 0.35. Waves nearby may intersect; accept — the blob at center where wave height equals h, waves rise/fall; the ellipse plane at h+0.06 will be partially submerged by higher peaks — visually it's a soft shadow, fine.

Alternatively disable blob; rely on... hmm "Boat meshes cast shadows" — onto what? The island/water can't receive (water custom shader). Boat shadow falling on water would be nice but needs shadow-receiving in ocean shader — doable but complex. Blob shadow is a good fake. Keep blob + also shadow from boat onto island? Boat is away from island; no.

Actually — maybe better: make ocean receive shadows by using onBeforeCompile on MeshStandardMaterial instead of raw ShaderMaterial? That's the "built-in material extended with onBeforeCompile" option. That supports shadows (ReceiveShadow with custom vertex displacement — normals from analytic waves; shadows on water would work with built-in receiveShadow and standard shadow chunk). But combining complex fresnel/sky spec into standard material requires patching many chunks — messy. I'll keep ShaderMaterial + blob shadow. The spec demands boat meshes cast shadows — they will (shadow map rendered); receiving on water is not required.

Hmm, but "Boat ... Its meshes cast shadows" — satisfied.

InstancedMesh leaves castShadow: true. Note: instanced shadow rendering is supported.

Now wave time: use a global `waveTime` variable incremented each frame by clock delta (clamp delta ≤ 0.05). Uniform 'uTime' = waveTime. time() returns waveTime. heightAt uses same waveTime when t param passed... heightAt(x,z,t) — t is explicit. Boat uses heightAt(x, z, waveTime) directly. Good.

Sun uniform for ocean: sunDirection (normalized vector3).

Lights: DirectionalLight color 0xfff2dd, intensity ~2.6? With ACES and exposure 0.55, sun intensity ~2.5-3 looks good. Hemisphere intensity 0.5.

Let me now think about colors more carefully:

- Sky: Sky addon, elevation 28, azimuth 40, turbidity 6, rayleigh 1.6, mieCoefficient 0.005, mieDirectionalG 0.85. Exposure 0.58.
- Fog: #d8e6ea near 95 far 250.

Ocean colors (linear-ish sRGB chosen then converted by THREE.Color):
- deep: #0a3d5c → maybe #0b4767
- shallow: #2ec4b6 → teal; near beach maybe #56d8c4
- foam: #f4faf7
- sun color: #fff3d6

Boat wood: #6e4326 hull, deck #caa06b, mast #4e3320, sails #f2e9d5, cabin maybe skip (has mast/boom/jib/mainsail + deck = plenty).

Actually add a small cabin box with slightly rounded roof (cylinder half) for looks: box 1.1x0.55x1.3 + roof cylinder radius 0.28... roof: CylinderGeometry(0.34, 0.34, 1.15) rotated to lie along z, half? Use full cylinder half-sunk into box — looks like rounded cabin. Position z=−0.9 (aft of mast, above deck 0.30+0.3). Mast at z=0.35. Cabin from y=0.30 to 0.85, z center −0.85, size (0.95 wide, 0.5 tall, 1.15 long). Rounded roof at y=0.85. Good — adds "cabin" detail. Total meshes: hull, deck, rim, cabin, roof, mast, boom, mainsail, jib, flag, + coconuts? (island). ~10. 

Sail material: MeshStandardMaterial({color cream, side: DoubleSide, roughness 0.9, metalness 0}) — nice.

Flag: small triangle ShapeGeometry, colored #e4573d, at mast top (0, 2.78, 0.35).

Nav light? skip.

Island vertex colors: 
```
h = islandHeight(x,z)  (with noise)
d = length(x,z)
if (h < 0.6) color = wet sand→sand: mix(#c8b280, #e6d7a8, smoothstep(-0.4,0.6,h))? 
beach band: if h < 1.4: sand
grass: h between 1.4 and 4.6: mix sand→grass smoothstep(1.2, 2.2), grass color varied by noise: mix(#3f8f3e, #57b34a, n)
rocky peak: h > 4.6: mix grass→rock #7d7469 by smoothstep(4.6, 6.5, h)
Underwater: h < 0: sand → seabed color mix toward #b7a77e with depth? Underwater ring visible through shallow water (alpha?) — water is opaque shader; island underwater part invisible mostly. Set h<0 color = sandy brown.
```
Add slight color noise: variation = noise2D(x*0.3,z*0.3)*0.12.

Island geometry: PlaneGeometry(46, 46, 120, 120) rotateX(-π/2). Positions: y = islandHeight(px, pz). computeVertexNormals. MeshStandardMaterial({vertexColors: true, roughness: 1.0, flatShading: false}). receiveShadow. Also island castShadow = true.

Island height function (JS shared):
```
function islandHeight(x:number, z:number): number {
  const d = Math.hypot(x, z);
  const R = 20, peak = 7.5;
  if (d >= R+1) return -2.6; // far below? Actually need to extend to plane edge 23 units; ocean plane covers everything anyway, island sits under ocean plane; island edge below water at d=R → -2.5.
  const t = clamp(d / R, 0, 1);
  const prof = Math.pow(Math.cos(t * Math.PI / 2), 1.25);
  let h = (peak + 2.6) * prof − 2.6;
  // noise
  const n = Math.sin(x*0.35 + z*0.21) * Math.sin(z*0.31 − x*0.13) * 0.5 + Math.sin(x*0.9+z*0.7)*0.5; // smooth-ish
  h += n * 0.55 * prof; // noise scaled with profile
  return h;
}
```
At d=0: h = 10.1 − 2.6 = 7.5 + noise*0.55 → peak ~7.5-8. Good, 5-15 range ✓.

Hmm wait: with noise, island edge: at d=R: prof=0 → h = −2.6 (independent of noise) ✓. At d between R and plane edge: return −2.6 constant (flat seabed ring). Ocean plane at y≈0 above it; water depth grows... visually island fades into water at ~16.5. Good.

Plane size 46: island radius 20 → half-diagonal 32.5; corners show flat −2.6 — underwater, invisible. Fine. Could reduce to 44. OK.

Noise: deterministic, no random. Good.

Palms positions & heights: y = islandHeight(px, pz).

Leaf sway: store per-palm: tip position (computed from trunk curve), leaf base yaw per leaf, tilt per leaf, phase per leaf. Per frame: update each leaf instance matrix. InstancedMesh count = palms.length * LEAVES_PER_PALM. Use dummy Object3D for matrix compose.

Leaf geometry built once:
```
function buildLeafGeometry(): BufferGeometry {
  const geo = new THREE.PlaneGeometry(1, 2.3, 1, 10); // width 1 scaled later
  const pos = geo.attributes.position;
  const colors: number[] = [];
  const base = new THREE.Color('#2c7a37'); const tip = new THREE.Color('#6fd14f');
  for (let i=0;i<pos.count;i++){
    const x = pos.getX(i), y = pos.getY(i);
    const t = (y + 1.15) / 2.3; // 0 base → 1 tip
    const width = Math.sin(Math.PI * (0.12 + 0.88*t));
    pos.setX(i, x * 0.62 * Math.max(width, 0.0001) ); // width
    // bend droop
    pos.setZ(i, -1.15 * t * t + Math.sin(t*Math.PI)*0.12);
    const c = base.clone().lerp(tip, Math.pow(t, 0.7));
    colors.push(c.r, c.g, c.b);
  }
  geo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
  geo.translate(0, 1.15, 0); // base at origin
  geo.computeVertexNormals();
  return geo;
}
```
Wait: width at t=1 → sin(π*1) = 0 → tip point. Good. Width at t=0: sin(0.12π)=0.368 → base width 0.62*0.368=0.23... narrow stem-ish. OK.

PlaneGeometry(1, 2.3, 1, 10): 2 columns (width segments 1) → vertices 2 × 11. computeVertexNormals after bending. DoubleSide material.

Instanced matrix per leaf: position = palmTip + small offset; rotation Euler(tilt + sway, leafYaw, roll, 'YXZ'); scale maybe 1.0 with per-leaf scale 0.85–1.15. 

trunk curve tips: quadratic bezier: base (px, baseY, pz), control (px + lean*0.4, baseY + h*0.6, pz + leanZ*0.4), tip (px + leanX, baseY + h, pz + leanZ) where lean ≈ (rand dir)*0.9, h ≈ 3.0–3.5. tipX etc. Crown at tip. Trunk mesh via TubeGeometry(curve, 12, 0.16, 7). Also radius taper? TubeGeometry constant — acceptable; add coconuts: 2 small spheres (r 0.14) at tip base, MeshStandardMaterial brown — individual meshes or merged; 6 palms × 2 = 12 tiny meshes fine. Or skip coconuts... keep them, cute.

Crown tip world position: need it for instanced leaves. Compute tip from bezier.

Leaf per palm: 8; total 48 instances. LEAVES_PER_PALM = 8. Total = 48 ≥ 30 ✓.

Sway per frame loop (48 iterations, cheap).

Trunk-side leaf droop angle: tilt ~ 0.9 rad (~52° from vertical) per leaf with per-leaf variance ±0.15. leafYaw = (i/8)*2π + randomish offset per palm (deterministic). Scale 0.85 + 0.3 * hash(i).

Colors on drum: leaf material color white with vertexColors true.

Island also: maybe add 2-3 rocks? Extra flair; optional. Keep scope; maybe a few small rocks: IcosahedronGeometry random squashed, gray, on beach. Nice touch, cheap. Add 5 rocks, castShadow. Optional — include for looks; must not be needed for requirements. Fine.

Also seagulls? Extra; skip.

Renderer: antialias true, setPixelRatio(min(devicePixelRatio, 2)), shadowMap enabled, PCFSoft.

Resize handler.

__ready flag after first render.

Camera exactly (35,12,35), lookAt (0,2,0). OrbitControls: new OrbitControls(camera, renderer.domElement); target (0,2,0); enableDamping; no auto-rotate.

Boat drift: x = 12 + sin(t*0.05)*1.4; z = 14 + cos(t*0.037)*1.3; max distance ~ 18.4+1.9 = 20.3 < 25 ✓.

Wait — drift could put boat over island edge? Island waterline radius ~16.6; boat at 18.4+ drift up to 20.3... boat distance min 18.4−1.9 = 16.5 — right at beach! Hmm. Make drift smaller: 12 + sin*1.0, 14 + cos*0.9 → distances 18.4 ± 1.36 → 17.0..19.8 — hmm 17.0 is at the beach edge (16.6). Tight. Choose base (13.5, 14.5)? Distance = sqrt(13.5²+14.5²) = sqrt(182+210.25) = sqrt(392.25) = 19.8. Drift ±1.3 → 18.5..21.1, always off the beach (>16.6 ✓) and within 25 ✓. Boat at (13.5, 0, 14.5).

Alternatively make drift radial-safe: also could keep constant. Fine with small drift.

Camera distance: camera at (35,12,35) looking at (0,2,0): boat at (13.5,14.5): vector camera→boat ≈ (21.5, -12, 20.5); angle from camera→origin (35,10,35)... fine, boat in lower-leftish? Compute screen position roughly: camera looks toward origin; boat at (13.5, 0+, 14.5) is in front of island (between camera and island, slightly off-center toward camera side). Good — boat visible in foreground.

Sun direction (0.568, 0.47, 0.676): light from +x,+z quadrant, i.e., from camera side. Shadows fall toward −x,−z (behind island, away from camera) — island shadow mostly hidden behind island; boat shadow blob under boat still fine. Maybe sun more from the side so boat shadow is visible: azimuth 75°? camera azimuth 45°; sun azimuth 70° elevation 30°: direction = (sin(70°)cos(30°), sin30°, cos(70°)cos(30°)) = (0.94*0.866, 0.5, 0.342*0.866) = (0.813, 0.5, 0.296). Light from right-front. Shadows fall left-back. Good. Sky azimuth 70°.

Hmm wait, check Sky addon sunPosition: it uses `sunPosition` as direction vector; the Sky shader computes elevation implicitly from the direction. So set sunPosition = new Vector3(0.813, 0.5, 0.296).normalize().

DirectionalLight.position = sunDir * 120 → (97.6, 60, 35.5); target origin. Shadow camera: ±38, near 20, far 250.

Ocean shader sun uniform: normalized sunDir.

Hemisphere: sky #cfe5ef, ground #3d6b4f? ground color = grass-ish dark. intensity 0.55. Also ambient? Hemisphere enough.

Now — boat cabin roof via CylinderGeometry rotated: CylinderGeometry axis Y; rotateX(π/2) → axis Z. radius 0.30, length 1.15. position y = 0.86, z = −0.85. Box cabin: BoxGeometry(0.95, 0.5, 1.1), position y = 0.55? deck at 0.30; cabin from 0.30 to 0.80: box height 0.5 center y=0.55, z −0.85. Roof center y = 0.80 (sits on top) — cylinder radius 0.30 → spans y 0.50..1.10?? No — cylinder axis along Z, cross-section radius in XY: center y=0.80, spans 0.50..1.10 with box in middle 0.30..0.80 — half the cylinder floats above box like a rounded roof. Looks okay-ish (rounded roof). Make radius 0.42 → spans 0.38..1.22 hmm too much bulge. Use radius 0.3, center y=0.85: spans 0.55..1.15; box top at 0.80 → roof sits 0.55..1.15 → roof sticks 0.35 above box. Looks like a barrel roof. Fine.

Actually simpler and cleaner: skip roof; use box + flat smaller roof box with slight overhang. Meh — rounded roof via cylinder looks nice. Keep.

Also add stern deck box? skip.

Mast: CylinderGeometry(0.05, 0.07, 2.6, 8), position (0, 0.3+1.3, 0.35) = y 1.6, z 0.35. Top at 2.9. Boom: CylinderGeometry(0.045, 0.045, 1.55) rotateX(π/2), position (0, 0.72, −0.42). Wait boom should be at sail base ~ deck+0.12? Mainsail local origin at (0, 0.55, 0.35)? Let's align: deck 0.30; boom y = 0.66; mainsail base y 0.66. Mainsail shape (x along aft, y up): (0,0) → (0, 2.05) → (1.45, 0.08). After rotateY(90°): x→−z. Mesh position (0, 0.66, 0.35). Spans z 0.35→−1.10, y 0.66→2.71. Mast top 2.9. Jib mesh: position (0, 0.42, 0.35); shape (0,0) → (0, 1.9) → (−1.45, 0.10): spans z 0.35→1.80, y 0.42→2.32. Bow tip at hull end z=1.9 with radius 0.1 — sail tip at 1.80 lands near bow — good.

Flag at (0, 2.72, 0.35): shape triangle (0,0) → (0.02, 0.24?) Let me do flag: moveTo(0,0) lineTo(0.5,0.11) lineTo(0,0.24) close — at rotation: rotateY(π/2): x→−z so flag extends aft. Mesh position (0, 2.62, 0.35). Note flag should flutter with wind — make it a child of boat and rotate slightly? Skip animation (or cheap: scale/rock via rotation.y sin). Small flutter: flagMesh.rotation.y = sin(t*6)*0.3 in frame loop — cute. Need reference. Fine.

Also crow's nest? skip.

Hull lathe profile: 
```
const pts: THREE.Vector2[] = [];
const N = 24;
for (let i=0;i<=N;i++){
  const t = i/N;
  const y = (t - 0.5) * 3.8;              // length axis (becomes z after rotateX)
  let r = Math.pow(Math.sin(Math.PI * t), 0.65);
  r = Math.max(r, 0.015);
  // slight deck flare: nothing
  pts.push(new THREE.Vector2(r, y));
}
const hullGeo = new THREE.LatheGeometry(pts, 28);
hullGeo.rotateX? 
```
Wait LatheGeometry(points) rotates around Y axis using points' (x=r, y). Hull length along Y originally; after rotateX(π/2), length along Z. Also cross-section: circle in XZ plane pre-rotation → post-rotation circle in XY. Scale (0.55, 0.55, 1.0): width 1.1, depth 1.1. Wait scale x 0.55: width max 1.0*0.55*2? Lathe r max 1.0 (sin(π/2)^0.65 = 1) → after scale x 0.55: half-width 0.55, full width 1.1. After scale y 0.55: half-depth 0.55, full 1.1. Length 3.8. Boat proportions: 1.1 wide × 3.8 long — slender. Good.

But lathe surface includes both top and bottom of ellipsoid — full closed hull; deck covers the top. Deck ellipse: CircleGeometry(1, 24) rotateX(-π/2), scale (0.5, 1, 1.62), y=0.34. Hull top point at center: y=0.55 → deck at 0.34 is INSIDE hull (hull top 0.55 at center). Deck must sit near gunwale: y=0.42? Hull at center height 0.55; at z=±1.5, hull radius sin(π*t)... at t where y=(t−0.5)*3.8 = 1.5 → t = 0.5+1.5/3.8 = 0.895; r = sin(π*0.895)^0.65 = sin(160.9°)^0.65 = (0.327)^0.65 ≈ 0.48. So hull narrows near ends — deck ellipse of length 3.2 (z −1.6..1.6) width 0.94 fits inside hull interior at center (hull half-width 0.55 → deck half-width 0.5 ✓). Deck at y = 0.38. Rim torus at y = 0.40: TorusGeometry(1, 0.055, 10, 40) rotateX(π/2) scale (0.5, 1, 1.7)? Torus after rotateX(π/2): ring lies in XZ plane with major radius 1 in XY→XZ: major circle in XZ plane radius 1, tube 0.055. Scale x=0.5, z=1.7 → ring ellipse width 1.0, length 3.4, tube elliptical-ish (0.055 scaled? tube cross-section in local XY: tube circle in the XZ... the torus tube after rotateX: tube cross-section spans... tube radius 0.055 in torus local XY-plane directions mapped... simply scale x by 0.5 → tube horizontal squish; fine.)

Wait: torus rotateX(π/2): torus originally in XY plane (axis Z). rotateX(π/2) → axis Z→−Y? Rotation about X by +90°: (0,0,1)→(0,−1,0). Axis along −Y (i.e., Y). Ring in XZ plane ✓.

Deck wood: color #caa06b roughness 0.7; hull: #8a4a2a? Let's use nice teal hull? Tropical: white hull with teal stripe? Keep wood brown hull with cream deck. Actually a modern white sailboat reads "realistic": hull white #f2ede2 with teal stripe? Stripe hard with primitives. Let's do hull coral red #d96459? Hmm. Choose hull #e8e3d8 (white) with wood deck, brown mast, cream sails — classic. Rim dark brown #6b4a2f.

Boat scale: overall ~3.8 long × 1.1 wide — about 4 units ✓.

Boat bob & shadow: group added to scene; castShadow on meshes.

Foliage sway also on tiny per-palm phase.

Ocean foam near shore: island at origin; foam formula above.

Wave time only advances; on beforeRender? Use clock in animate.

Ocean geometry position: mesh at origin; displacement in shader local (same as world).

One more: boat waterline — boat y = height + 0.10. hull half-depth 0.55 → waterline at boat y; hull submerges 0.55 below group origin... group origin at waterline; hull center at origin → hull bottom at −0.55, top at +0.55 → ~50% submerged — looks like a big tub. Better: raise hull: hull mesh position y = +0.18 → bottom at −0.37, waterline at 0 → submerged 0.37, gunwale at 0.73. Deck at 0.30 local... hmm set deck y=0.46, rim 0.48, cabin y 0.30→? Recompute: hull mesh at (0, 0.18, 0). Gunwale top (center) at 0.18+0.55 = 0.73. Deck (ellipse, center visible flat) should sit at y ≈ 0.45 (inside hull). Deck: circle scaled (0.44, 1, 1.5) at y=0.45. Rim torus at y=0.55. Mast base on deck: mast center y = 0.45+1.3 = 1.75? Mast from 0.45 to 2.9: height 2.45, center 1.675, position z=0.35. Cabin: box 0.9w × 0.45h × 1.05l, center (0, 0.45+0.225=0.675, −0.85), top 0.9. Roof cylinder radius 0.26 center y 0.9, spans 0.64..1.16. Mainsail: position (0, 1.05, 0.35) with shape y up 2.05 → top 3.1?? Too tall. Let's scale sails down: mainsail base at boom y = 0.98; shape (0,0) (0,1.75) (1.35,0.07) → top at 2.73, boom from y 0.98. Mast top 3.0. Jib shape (0,0) (0,1.55) (−1.42,0.10) at position (0,0.55,0.35): spans y 0.55..2.10, z 0.35→1.77 ✓. Flag at (0, 2.86, 0.35).

Boom: length 1.4, position (0, 0.98, 0.35−0.70=−0.35), spans z 0.35→−1.05 (x aft since rotateX(π/2) axis Y→Z symmetric length; center at z = 0.35−0.70 = −0.35 spans −1.05..0.35 ✓).

Cabin top 0.9 + roof to 1.16 vs mainsail boom 0.98 — mainsail overlaps cabin region? Mainsail spans z −1.0..0.35 (x aft→z) from y 0.98 up. Cabin spans z −1.37..−0.32, height up to 0.90 (box) roof 1.16 at z −1.37..−0.32. Roof at z −0.85 radius 0.26: spans y 0.64..1.16. Mainsail (y≥0.98) overlaps roof region z −1.0..−0.32, y 0.98..1.16 — sail plane at x=0 (centered), roof centered x=0 — the sail would slice through the roof! Fix: raise mainsail above cabin: boom y = 1.25, shape (0,0)(0,1.55)(1.3,0.07) top 2.8. Mast top 3.0. Mainsail spans z 0.35→−0.95, y 1.25→2.80 — clears cabin (roof top 1.16) ✓ barely; raise boom to 1.30, shape height 1.45 → top 2.75. OK.

Hmm, alternatively move cabin fully aft and shorten sail... current plan fine.

Hull has pointed bow/stern; deck/boom fine.

Blob shadow: plane ellipse scaled (2.6, 4.4) rotated flat at wave height. opacity 0.32. Canvas radial gradient texture.

Now lighting: with ACES exposure 0.58, directional 3.0 warm, hemi 0.55: built-ins fine.

Boat shadow on water faked by blob.

Island shadows: palms onto island ✓.

Ocean shadow: boats don't shadow on ocean; acceptable.

Let me consider the Sky addon import path: 'three/addons/objects/Sky.js'. ✓. OrbitControls: 'three/addons/controls/OrbitControls.js'. ✓.

Check three version assumptions: r150-r160 API: 
- renderer.outputColorSpace = THREE.SRGBColorSpace (default) — set explicitly.
- renderer.toneMapping = THREE.ACESFilmicToneMapping.
- Color management: THREE.ColorManagement.enabled = true default.

Sky usage:
```
const sky = new Sky();
sky.scale.setScalar(900);  // camera far 20000? Sky's box is size 1; scaled 900 → 900 units; camera far must exceed ~1200.
sky.material.uniforms... 
scene.add(sky);
```
Sky material is a ShaderMaterial with `side: BackSide`. ✓.

Camera far: 4000. Sky scale 900 — fine.

Fog: #d7e4e9, near 90, far 260. Ocean extends to 200 from origin; camera at (35,12,35): far ocean edge at distance up to 35√2? camera to far corner of ocean plane: ocean plane is 400x400 centered origin; max distance from camera ≈ from (35,12,35) to (−200,0,−200): ≈ sqrt(235²+12²+235²) ≈ 333 — beyond fog far 260 → fully fog colored at edges — good blends into sky horizon.

Hmm wait: fog far 260 means beyond 260 fully fog color; sky horizon at 900 distance — the ocean edge disappears into fog color; sky at horizon must roughly equal fog color for smooth blend. Sky horizon color depends on sun/turbidity; with low sun near horizon it's whitish. Fog color #d7e4e9 plausible. Fine.

Ocean sizes: 400×400 with 256 segments → 1.56u cells. Wavelength min 7.5 → ~5 cells — normals moderate. Visual: fine crests.

Now let me write heightAt in JS precisely matching shader:

```
const WAVES = [
  { dir: new THREE.Vector2(1.0, 0.35).normalize(), amp: 0.42, wavelength: 26, speed: 1.15, phase: 0.0 },
  { dir: new THREE.Vector2(-0.6, 1.0).normalize(), amp: 0.29, wavelength: 13, speed: 1.65, phase: 1.7 },
  { dir: new THREE.Vector2(0.8, -0.7).normalize(), amp: 0.21, wavelength: 7.5, speed: 2.25, phase: 3.9 },
];
function heightAt(x, z, t){
  let h = 0;
  for (const w of WAVES){
    const k = (2*Math.PI)/w.wavelength;
    h += w.amp * Math.sin(k*(w.dir.x*x + w.dir.y*z) + w.speed*t + w.phase);
  }
  return h;
}
```

Shader built from same array:
```
const waveGLSL = WAVES.map(w => `
  {
    float k = ${(2*Math.PI/w.wavelength).toFixed(6)};
    float phase = k * dot(vec2(${w.dir.x.toFixed(6)}, ${w.dir.y.toFixed(6)}), p.xz) + ${w.speed.toFixed(6)} * uTime + ${w.phase.toFixed(6)};
    total += ${w.amp.toFixed(6)} * sin(phase);
    grad += ${w.amp.toFixed(6)} * k * vec2(${w.dir.x.toFixed(6)}, ${w.dir.y.toFixed(6)}) * cos(phase);
  }`).join('\n');
```

Vertex shader:
```
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vHeight;
void main(){
  vec3 p = position;
  vec2 p2 = p.xz;
  float total = 0.0;
  vec2 grad = vec2(0.0);
  ${waveGLSL}
  p.y += total;
  vHeight = total;
  vNormal = normalize(vec3(-grad.x, 1.0, -grad.y));
  vWorldPos = (modelMatrix * vec4(p,1.0)).xyz;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0);
}
```

Fragment:
```
uniform vec3 uSunDir;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyHorizon;
uniform vec3 uSkyZenith;
uniform vec3 uSunColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
uniform float uTime;
uniform float uExposure;
varying ...
void main(){
  vec3 V = normalize(cameraPosition - vWorldPos);
  vec3 N = normalize(vNormal);
  // ripple detail
  N = normalize(N + vec3(sin(vWorldPos.x*5.1+uTime*2.1), 0.0, sin(vWorldPos.z*4.7-uTime*1.7)) * 0.035);
  float d = length(vWorldPos.xz);
  float shallowFactor = 1.0 - smoothstep(11.0, 26.0, d);
  vec3 base = mix(uDeepColor, uShallowColor, shallowFactor * 0.85);
  vec3 L = normalize(uSunDir);
  float ndl = max(dot(N, L), 0.0);
  base *= 0.55 + 0.55*ndl;
  // fresnel sky reflection
  float cosV = max(dot(N, V), 0.0);
  float fres = 0.03 + 0.97 * pow(1.0 - cosV, 5.0);
  vec3 R = reflect(-V, N);
  float ry = max(R.y, 0.0);
  vec3 skyCol = mix(uSkyHorizon, uSkyZenith, pow(ry, 0.55));
  vec3 col = mix(base, skyCol, clamp(fres * 0.9, 0.0, 1.0));
  // sun specular (Blinn-Phong)
  vec3 H = normalize(V + L);
  float spec = pow(max(dot(N, H), 0.0), 260.0) * 3.0;
  col += uSunColor * spec;
  // foam
  float hn = vHeight / 0.92; // normalized crest-ness approx
  float crestFoam = smoothstep(0.55, 0.9, hn);
  float shoreFoam = smoothstep(19.5, 15.8, d + sin(uTime*1.7 + d*1.6) * 0.9);
  float n1 = sin(dot(vWorldPos.xz, vec2(2.3, 3.1)) + uTime*2.6)*0.5+0.5;
  float n2 = sin(dot(vWorldPos.xz, vec2(-3.7, 1.9)) - uTime*1.9)*0.5+0.5;
  float crestN = 0.4 + 0.6*(n1*0.6+n2*0.4);
  float foam = clamp(shoreFoam*0.95 + crestFoam*0.55*crestN, 0.0, 1.0);
  col = mix(col, vec3(0.93, 0.98, 0.97), foam*0.85);
  // fog
  float dist = length(vWorldPos - cameraPosition);
  float fogF = smoothstep(uFogNear, uFogFar, dist);
  col = mix(col, uFogColor, fogF);
  // tonemap + encode
  col *= uExposure;
  col = vec3(aces(col.r), aces(col.g), aces(col.b));
  col = srgb(col);
  gl_FragColor = vec4(col, 1.0);
}
```
aces:
```
float aces(float x){ return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14), 0.0, 1.0); }
```
srgb:
```
vec3 srgb(vec3 c){ return mix(c*12.92, 1.055*pow(c, vec3(1.0/2.4))-0.055, step(0.0031308, c)); }
```

Alpha: opaque. water depth-based alpha? skip transparency.

Wait — crestFoam uses hn normalized by 0.92 (max sum amp = 0.42+0.29+0.21 = 0.92). vHeight/0.92 in [−1,1]. smoothstep(0.55,0.9,hn) → only near max crests. Good.

Shore foam: d near 15.8-19.5. Noise adds wobble. Nice.

Also "shallow": with island waterline at radius ~16.5: shallowFactor at d=16.5 ≈ 1-smoothstep(11,26,16.5) = 1 - ((16.5-11)/15) smooth ≈ 1 − smoothstep... compute: t = 5.5/15 = 0.367; smoothstep = t²(3−2t) = 0.135*(3−0.733)=0.135*2.267=0.306 → factor 0.69. Boat at ~19-20: t=(8/15)=0.53→ 0.53²(3−1.07)=0.28*1.93=0.54 → factor 0.46. Ocean around boat teal-ish — nice.

Underwater island visible? Water is opaque → island's underwater part hidden, fine.

Now the Sky + fog: Sky mesh is unaffected by fog (its material doesn't include fog). Horizon color of sky near azimuth... should be fine.

DirectionalLight shadow settings: 
```
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -42; right 42; top 42; bottom -42;
sun.shadow.camera.near = 20; far = 260;
sun.shadow.bias = -0.0006; normalBias = 0.6? 
```
normalBias 0.05? Let's use bias −0.0003, normalBias 0.5? Hmm typical values: shadow.bias = -0.0005; shadow.normalBias = 0.03. Try normalBias 0.5 (island bumpy). Use 0.3.

Ocean won't receive — island does.

Renderer.setAnimationLoop with delta from clock; waveTime += delta; update uniforms, boat, leaves, flag, blob, controls.update(), render.

__ready = true after first frame (inside loop after render).

Also note OrbitControls with damping needs update each frame; keep target (0,2,0).

Now island geometry creation — need islandHeight defined before building. Vertex colors via THREE.Color lerp. Note colors: `new THREE.Color('#e0d098')` etc. (in linear after management). Vertex colors in geometry: set attribute 'color' with linear values? THREE.ColorManagement converts hex to linear in Color; assigning c.r/g/b gives linear — vertex colors are expected in linear space by the renderer (multiplied with... for standard material with vertexColors, color is multiplied in linear) ✓.

Also add slight per-vertex height-based rock noise.

Island material flatShading false; geometry has smooth normals.

Rocks: 4-5 icosahedrons, random scale/rotation deterministic, color #8d8579, positions on beach/grass. castShadow.

Let me also double check the boat drift constraint "staying within 25 units of the origin (it may drift slowly)" ✓ ~20.

Now tree trunks as TubeGeometry: TubeGeometry(curve, 12, 0.15, 7, false). Base y = islandHeight − 0.15 (sink into ground). Curve: base (px, by, pz), control (px+leanX*0.5, by+h*0.55, pz+leanZ*0.5), tip (px+leanX, by+h, pz+leanZ), h = 3.1..3.7. Leaf crown at tip. Coconuts: at tip + small offsets (0.18 along down-forward). trunk material #6e4a2e roughness 1.

Leaf instances: matrix per leaf. Position = tip + down offset 0.05. Rotation: Euler(tiltLeaf, yawLeaf, rollLeaf, 'YXZ') with tiltLeaf base 0.95 + sin(time*1.4 + phase)*0.10 + palmWind, rollLeaf = 0.15*sin(time*1.15 + phase2). scale per leaf 0.9..1.2.

Also global wind gust: palmWind = sin(time*0.6 + palmPhase)*0.18; per-leaf extra sin(time*1.9 + leafPhase)*0.10.

Also leaves should droop more on lower side? The droop is in the geometry (bent down via z, then rotated to point outward with droop perpendicular?) Hmm — leaf geometry bends toward −Z of leaf local space. Rotation: leaf +Y → outward-down direction via Rx(tilt) then Ry(yaw). Local −Z (bend direction) after Rx(tilt): local −Z → world rotate by Rx(tilt): (0,0,−1) → (0, −(−1)*? ) compute Rx(θ) applied to (0,0,−1): y' = y cosθ − z sinθ = sinθ; z' = y sinθ + z cosθ = −cosθ. So (0, sinθ, −cosθ). For tilt θ=0.95: (0, 0.81, −0.58)?? That's bend upward in world. Hmm wait — I want leaves bending downward. Let me reconsider: leaf local +Y is length axis; bending toward local +Z or −Z? I want the tip to droop downward. After rotation, the leaf's local Z axis maps to some world direction. Local +Z → Rx(θ): (0, −sinθ, cosθ); then Ry(yaw): (x: ?) Ry(yaw)·(0, −sinθ, cosθ) = (z sin? ) Ry(yaw): (x, y, z) → (x cos+ z sin, y, −x sin + z cos). So (0, −sinθ, cosθ) → (cosθ sin(yaw), −sinθ, cosθ cos(yaw)): local +Z points horizontally-outward and DOWN (y negative) — good! So bend toward local +Z makes tip droop down. But wait geometry: bend sets z = −1.15*t*t in local coords → bends toward local −Z, which maps to world up-ish — wrong! Change geometry bend: z = +1.2*t*t? Hmm but leaf base at origin and tip at +Y; tip should droop: local +Z is outward-down. So z_bend = +1.2*t^1.5. But also the leaf should hang down: after Rx(tilt), +Y goes to (0, cosθ, sinθ) → outward and still upward for tilt < 90°. tilt 0.95 rad = 54° → leaf points outward and up at 54°?? Rx(θ): (0,1,0) → (0, cosθ, sinθ): θ=54° → y=0.59, z=0.81: pointing outward mostly horizontal, slightly up. droop added via geometry bend tips it down. Tip position: local (0, 2.3, z_bend(2.3)) with bend z = 1.2*1 = 1.2 at t=1 → tip local (0, 2.3, 1.2) → rotated Rx: y' = 2.3*cos(54°) − 1.2*sin(54°) = 2.3*0.59 − 1.2*0.81 = 1.36−0.98=0.38; z' = 2.3*sin54 + 1.2*cos54 = 1.86+0.71=2.57. Tip at 2.57 outward and 0.38 up — droopy arc. Good enough; also add tilt variance per leaf.

Also rotate leaves around local Z (roll) for natural look: small.

Leaf count per palm 8; around crown at yaw_i = i*(2π/8) + palmOffset. Leaf length 2.3 scaled — pretty big relative to trunk 3.3 — palm-like canopy ~2.3*2 = 4.6 across — good vs island 40 across.

Coconuts: small spheres at crown base. 2 per palm.

Instance matrix update: use dummy Object3D:
```
const dummy = new THREE.Object3D();
dummy.position.set(tip.x, tip.y + 0.05, tip.z);
dummy.rotation.set(tiltEff, leafYaw, roll, 'YXZ'); // set order once via dummy.rotation.order = 'YXZ'
dummy.scale.setScalar(s);
dummy.updateMatrix();
leaves.setMatrixAt(k, dummy.matrix);
```
Note: Object3D default rotation order 'XYZ'; set after creation: dummy.rotation.order = 'YXZ'.

Euler.set with order string works: dummy.rotation.set(x,y,z,'YXZ').

Fine.

Palm trunk curve and tip:
```
const curve = new THREE.QuadraticBezierCurve3(base, control, tip);
const tube = new THREE.TubeGeometry(curve, 14, 0.16, 7, false);
```
Trunk color; maybe two-tone via second thin tube? skip.

Palm trunk castShadow = true; receiveShadow = false.

Island receives palm shadows ✓ (receiveShadow).

Rocks on grass: 5.

Ocean normal usage for boat? Not needed (uses heightAt + slope sampling).

Now — flag mesh reference for animation: keep flagMesh; in loop: flag.rotation.z? Flag is ShapeGeometry in XY, rotateY(π/2) once at setup? If we set rotation via rotateY on geometry at build time (geometry.rotateY(π/2)), then per-frame we can rotate around... flag wave: mesh.rotation.y = Math.sin(t*7)*0.35 with base rotation? If geometry rotated, mesh.rotation.y=0 base. Set mesh.rotation.y = −0.4 + sin(t*6.5)*0.3 — hmm direction: flag extends aft (−z local after rotateY? earlier: shape x→−z; geometry.rotateY(π/2): points x→−z... wait geometry.rotateY applies to vertices: x' = x cosθ + z sinθ = z? hold on. rotateY(θ): vertex (x, y, z) → (x cosθ + z sinθ, y, −x sinθ + z cosθ). With θ=90°: (z, y, −x). Flag shape points (0,0,0),(0.5,0.11,0),(0,0.24,0) → after: (0,0,0),(0,0.11,−0.5),(0,0.24,0). Flag extends along −z (aft) ✓. Then mesh.rotation.y = sin(t*6.5)*0.35 — but if mesh extends along −z, rotating y by small angle rotates flag around mast — flutter. Good. But flag also needs to not clip mast — it extends aft, fine.

DoubleSide for shape geometry (thin). Flag material DoubleSide.

Now camera: fov 45? Use 42 for less distortion; spec says PerspectiveCamera at exactly (35,12,35) looking at (0,2,0) — set camera.position and camera.lookAt; OrbitControls sets target (0,2,0) and calls lookAt each update. ✓.

Check camera distance: |(35,12,35)−(0,2,0)| = sqrt(1225+100+1225) = sqrt(2550) ≈ 50.5. Island 40 across fills nicely.

Also add subtle floating particles? skip.

Blob shadow texture: 
```
const c = document.createElement('canvas'); c.width=c.height=128;
const g = c.getContext('2d')!;
const rg = g.createRadialGradient(64,64,4,64,64,62);
rg.addColorStop(0,'rgba(0,0,0,0.5)'); rg.addColorStop(0.6,'rgba(0,0,0,0.28)'); rg.addColorStop(1,'rgba(0,0,0,0)');
g.fillStyle = rg; g.fillRect(0,0,128,128);
const blobTex = new THREE.CanvasTexture(c);
```

Blob mesh: PlaneGeometry(3.2, 5.2) rotateX(-π/2); MeshBasicMaterial({map: blobTex, transparent: true, depthWrite: false, opacity: 0.9}). Hmm opacity via gradient; use transparent with opacity 0.85. Also polygonOffset not needed (depthWrite false, renderOrder maybe). It sits slightly above water; waves near it could clip — acceptable.

renderOrder: blob renderOrder = 1.

Blob also needs to be excluded from fog? MeshBasicMaterial with fog default true — fog color on dark shadow fades it in distance — fine/good.

Boat cabin hatch? enough.

Performance check: 6 palms × tube (14×7 seg ≈ 200 tri) fine. Ocean 65k verts. All good.

Now the __ocean export: { heightAt, time: () => waveTime }.

Also __boat (Group), __leaves (InstancedMesh), __island (Mesh), __sun (DirectionalLight), __scene, __camera, __renderer, __ready.

Edge case: leaves instanced castShadow — InstancedMesh castShadow = true ✓.

One more check — "draw ALL leaves of all palms" — exactly one InstancedMesh for leaves ✓.

Also ensure the leaves' positions update AFTER trunks created (trunk curve known). Order: build island → palms (trunks + crown data) → leaves instanced mesh.

InstancedMesh update per frame; instanceMatrix.setUsage(THREE.DynamicDrawUsage).

Reflection sky colors: uSkyZenith #7fb2e0? sky zenith from Sky addon ~ deeper blue #5a94d4, horizon #dce8ec. Pick uSkyHorizon #d9e8ec, uSkyZenith #6ba3d6. Exposure/fog consistent-ish.

Water deep color: #0b4256 or slightly richer #0a3b5c; shallow #3fd3c4. Let's pick deep #073b5c, shallow #2ec4b6.

Sun color #fff1cf, spec strength 2.5.

Tone mapping in my shader with exposure uExposure = renderer.toneMappingExposure (0.58). Hardcode 0.58 sync.

Now island colors (hex, linear converted):
- wet sand: #b89a6d? At beach: sand #e3d29b; wet band #c4ac7d
- grass: #4da244 / #5cb85c variant → use base #3f9142 with noise toward #6cc24a
- rock peak: #7f7a70
- underwater: #cbb583

Compute per vertex:
```
let col: THREE.Color;
if (h < 0.25) col = mix(wet, sand, smoothstep(-0.6, 0.25, h));
else {
  col = sand.clone().lerp(grassA, smoothstep(1.1, 2.4, h));
  // grass variation
  const g = noiseish; col = col.lerp(grassB, g*0.6);
  // rock at top
  col.lerp(rock, smoothstep(4.8, 6.6, h));
}
Underwater (h<0): mix toward seabed color with depth: col = mix(col, #a89872? , smoothstep(0.0, -2.2, h)*? ) — just start sand always; underwater region hidden by opaque water. skip.
```
Sand→grass transition at 1.1–2.4 with peak 7.5. Underwater not visible; fine.

Lerp code: clone colors per vertex — 120*120 = 14.6k verts, fine.

Also add color noise: n = sin(x*1.7+z*2.3)*sin(x*0.43-z*1.13); ±0.06 lightness multiplier.

Island geometry normals: computeVertexNormals ✓ (smooth).

Also: castShadow on island — might produce weird self-shadow acne with smooth normals; set shadow bias appropriately. Use normalBias 0.35, bias −0.0002.

Rocks: IcosahedronGeometry(1, 0) scaled randomly, flatShading? MeshStandardMaterial flatShading true gray — nice stylized rocks.

Boat materials: hull white with slight clearcoat? MeshStandardMaterial({color: #f1ece1, roughness: 0.35, metalness: 0.05}). Deck #c99e63 roughness 0.75. Rim #5f3d24. Cabin #f5f0e4. Roof #d96b4f? cute terracotta roof... or stay wood: roof #a8613c. Use terracotta #cf6a44. Mast/boom #5a3a22. Sails #f6efdd. Flag #e4573d. Coconuts #6b4a2e. 

Sail vertex slight curve? Flat is fine; maybe give sail slight belly: ShapeGeometry with more segments? Keep flat + slight rotation (sails take wind: rotate mainsail slightly around mast y by sin? nah skip; maybe tiny constant tilt).

Flag flutter: rotation.y = 0.35 + sin(t*7)*0.25.

Sun spec on sails: default.

Renderer clear color: not needed (sky covers). Set anyway #cfe0e8.

Now, sizes: island 46x46 plane but geometry param width 46 — plane sizes with 120 segments = 11.1k verts OK. Let me use 110 segments (12k).

Island geometry rotateX(-π/2). Then displace: pos attribute: x = pos.getX(i), z = pos.getZ(i), setY. Note after rotateX, y=0 for all.

PlaneGeometry(46, 46, 110, 110) rotated -90° about X: local (x, y=0, z). z of vertex = original plane's −y? rotateX(-π/2): (x,y,z) → (x, y cos(−90) − z sin(−90), y sin(−90)+z cos(−90)) = (x, z, −y). Original plane z=0, so new y=0? Hmm: rotateX(-90°) maps y→ −z? Let's be careful: rotation about X by angle θ: y' = y cosθ − z sinθ; z' = y sinθ + z cosθ. For θ = −90°: cosθ = 0, sinθ = −1: y' = y*0 − z*(−1) = z; z' = y*(−1) + z*0 = −y. Plane originally in XY (z=0): (x, y, 0) → (x, 0, −y). So new coords: x' = x, y' = 0, z' = −y. Good — horizontal plane in XZ. Then set y per vertex = islandHeight(x, z').

Ocean geometry same approach.

Sky azimuth: camera at azimuth 45° (x=z). sun azimuth 70° → sun direction (sin70, ?, cos70) in x,z = (0.94, 0.34): sun toward right-front of camera. Sun elev 30°: dir = normalize((sin70*cos30, sin30, cos70*cos30)) = (0.814, 0.5, 0.296).

uSunDir = that normalized.

DirectionalLight position = dir*130; sky sunPosition = dir.

Shadow camera: light at (106, 65, 36) + shadow camera ortho — need to cover island r=20 + boat at 19: half-width 34 → ±34 with padding 38. far: distance light-to-origin = 130; far 130+60=190; near 50? near plane distance from light toward origin: 130−40 = 90. Set near 60, far 220.

Hmm shadow camera near/far relative to light position: light at 130 units away; island spans ±20 from origin → depth range 130∓20*? roughly 95..165. near 60 far 220 fine. mapSize 2048 ✓.

Hemisphere light: intensity 0.45, sky 0xcfe4ef, ground 0x3a5a40.

Maybe also subtle ambient 0.15? Hemisphere suffices.

Let me now also double check Sky addon constructor: new Sky() creates mesh with BoxGeometry(1,1,1) and ShaderMaterial with uniforms turbidity, rayleigh, mieCoefficient, mieDirectionalG, sunPosition, up. In the official example:
```
sky.material.uniforms['turbidity'].value = 10;
sky.material.uniforms['rayleigh'].value = 2;
...
sky.material.uniforms['sunPosition'].value.copy(sun);
```
✓ scale 450000 typical — I'll use 900 (far 2000+ ok; let's set camera far 4000 and scale 1200).

Exposure 0.58 in both Sky material? Sky uses renderer.toneMappingExposure ✓.

Check potential problem: scene.fog affects boat/island/palms — good; distant ocean edge fogged too via my uniform fog.

Sky unaffected by fog ✓.

Boat tilt: apply rotation order 'YXZ' once at setup.

Blob shadow y: heightAt(boatX, boatZ, t) + 0.07. Also rotate blob rotation.y = yaw.

Boat rotation: group.rotation.order = 'YXZ'; set y=yaw, x=pitch, z=roll each frame. Position (bx, hullY?, bz): hullY = h + 0.02.

Blob rotation.y = yaw — blob plane rotated -π/2 about X at build; rotation.y on mesh after that: mesh.rotation set with order? Set mesh.rotation.x = -π/2 at build and mesh.rotation.y = yaw per frame — default order XYZ: rotation.x applied... Euler XYZ: R = Rx*Ry*Rz? In three, order 'XYZ' means R = Rx·Ry·Rz? Actually three.js Euler order 'XYZ' = rotation matrix Rz? Let's avoid confusion: set blob rotation via rotation.set(-Math.PI/2, yaw, 0, 'YXZ')? Hmm for a flat ellipse, spinning about world Y after lying flat: with YXZ, R = Ry * Rx * Rz. Vector flat plane normal +Z... plane geometry normal is +Z (PlaneGeometry faces +Z). After rotation.x = −90°, normal → (0, 1? ) Rx(−90): (0,0,1) → (0, z? ) Rx(θ): (0,0,1) → (0, −sinθ, cosθ) with θ=−90° → (0, 1, 0) ✓ up. Then yaw: Ry(yaw) rotates about Y — but yaw applied before? 'YXZ' = Ry*Rx*Rz applied to v: v' = Ry(Rx(Rz(v))). With Rz=0. Fine — set order 'YXZ', rotation.set(-π/2, yaw, 0) — wait rotation.set(x,y,z,order) sets components (x,y,z) with order; x=−π/2, y=yaw, z=0. Good.

Simplest alternative: put blob in a Group: group.rotation.y = yaw; mesh child with rotation.x=−π/2. Cleaner. Use a small wrapper Group? That adds a group; wrap blob in THREE.Group. Cheap.

Also: blob length 5.2 across... the plane geometry (3.2, 5.2): with wrapper rotation.y = yaw, plane's local X is world-ish... fine.

Also add a soft shadow under island into water? Not needed (opaque ocean hides).

Alright — also the requirement "shade the water well: normals from the waves, a deep/shallow color, Fresnel reflection of the sky, a specular highlight from the sun; foam near crests or near the shore is a plus." ✓ all covered.

Now write the code carefully.

One more detail: `heightAt` uses WAVES with normalized dir — shader must use the same normalized components. I'll store dir as Vector2 normalized; in both JS (dot in heightAt) and shader (hardcoded floats). ✓.

Wave speed: angular speed rad/s: 1.15 etc. At t seconds of wave time (continuous). Crest-to-trough 1.84 ✓ (0.5–2).

Let me also double-check shader constant injection: toFixed(6) floats — fine. Alternatively pass as uniforms — injection simpler.

Potential GLSL issue: integers in for-loops — no loops; explicit blocks fine.

Vertex: `vec3 p = position;` then displacement `p.y += total;`. modelMatrix is mesh's world matrix — mesh at origin, identity — still include. cameraPosition uniform auto-provided in fragment? cameraPosition is a built-in uniform in vertex AND fragment for ShaderMaterial? Yes, three.js provides `cameraPosition` uniform in both vertex and fragment for ShaderMaterial. ✓

Fog in fragment: manual (fine).

Sun uniform vector: new THREE.Vector3(0.814, 0.5, 0.296).normalize() — compute once.

For the island: color management — new THREE.Color(hex) auto-converts. ✓

Palm crown: tip computed in world space as (bx + lean, baseY + h, bz + leanZ). Islands at origin — palm base = world coords.

Trunk base y: islandHeight(px, pz) − 0.12.

Leaf instanced mesh added to scene root.

Wind: each palm has phase = deterministic hash.

Time uniform: waveTime for ocean + flag + leaves + boat use same waveTime? Leaves sway can use elapsed clock time (separate since sway is wind not water). Use `time` from clock for sway.

Boat drift uses time too. ✓

Now code layout:

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Sky } from 'three/addons/objects/Sky.js';

// ---------- deterministic hash ----------
const hash = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

// ---------- waves ----------
const WAVES = [...];
function heightAt(x,z,t){...}

// ---------- renderer/scene/camera ----------
...

// ---------- lights ----------
sun light, hemi

// ---------- sky ----------
sky, params, add

// ---------- ocean ----------
geometry, shader material, mesh, add

// ---------- island ----------
function islandHeight(x,z){...}
geometry with colors, mesh, add

// ---------- rocks ----------
5 rocks

// ---------- palms ----------
palm data array; trunks; coconuts; leaves InstancedMesh; leaves data

// ---------- boat ----------
...

// ---------- blob shadow ----------

// ---------- controls/resize ----------

// ---------- animation loop ----------
```

Let me write islandHeight:
```
function islandHeight(x: number, z: number): number {
  const d = Math.hypot(x, z);
  const R = 20, peak = 7.5;
  if (d >= R) return -2.6;
  const t = d / R;
  const prof = Math.pow(Math.cos(t * Math.PI * 0.5), 1.25);
  let h = (peak + 2.6) * prof - 2.6;
  const n = Math.sin(x * 0.33 + z * 0.21) * Math.sin(z * 0.29 - x * 0.17) + Math.sin(x * 0.83 + z * 0.63);
  h += n * 0.55 * prof;
  return h;
}
```

Island colors:
```
const cSand = new THREE.Color('#e6d39b');
const cWet = new THREE.Color('#bfa87c');
const cGrassA = new THREE.Color('#2f7f3a');
const cGrassB = new THREE.Color('#62b84a');
const cRock = new THREE.Color('#7f7a70');
const tmpC = new THREE.Color();
for each vertex:
  h = y (after displacement)
  const t = smoothstep JS
  if (h < 1.1) { tmpC.lerpColors? use tmp.copy(cWet).lerp(cSand, smoothstep(-1.2, 0.9, h)) }
  else { tmpC.copy(cSand).lerp(cGrassA, smoothstep(1.1, 2.3, h)); const g = noise; tmpC.lerp(cGrassB, 0.35 + 0.3*g); rock mix smoothstep(4.9, 6.4, h) }
  multiply slight noise 0.95..1.05: tmpC.multiplyScalar(0.92 + 0.16*(hash(x*3.1+z*7.7)))
```
JS smoothstep helper.

Island material: MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0 }). 

Rocks positions: 5 rocks at radius 13.5–17.5, angle random; y = islandHeight − 0.1; scale 0.5–1.3; gray.

Hmm rocks on beach where h ~0.2–1.5: rock sits half-sunk. Icosahedron radius 1 scaled (sx, sy*0.7, sz) random rotations.

Palms: 6 entries with params:
```
const palmDefs = [
  { r: 4.6, a: 0.6 }, { r: 6.8, a: 1.85 }, { r: 5.2, a: 2.7 },
  { r: 8.8, a: 3.55 }, { r: 7.2, a: 4.6 }, { r: 10.2, a: 5.5 },
];
```
Compute px = cos(a)*r? Use px = Math.sin? Any. px = Math.cos(a)*r, pz = Math.sin(a)*r.

leaf count per palm 8; leaves total 48.

Leaf crown data: tip Vector3, plus per-leaf yaw[], tilt[], phase[], scale[].

Trunk: quadratic bezier base→tip; control offset toward lean (lean length 0.55 + rand*0.5, random angle; all lean same-ish direction? Palm trunks lean away from wind? Just random.) lean dir angle = hash(i*3.7)*2π; lean mag 0.5–0.9; h 3.1–3.6. 

Trunk color: use two materials? Single material; give slight variation by per-trunk material clone with lightness offset — use shared material; variation via 6 clones cost trivial. Simpler: single shared.

Trunk rotation? TubeGeometry already aligned with curve. ✓

Coconuts: 2 spheres per palm at tip + offset (±0.16, -0.12, 0). 12 meshes; or one InstancedMesh — spec only requires leaves instanced; individual meshes fine.

Leaves InstancedMesh:
```
const leafGeo = buildLeafGeometry();
const leafMat = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.75, metalness: 0.0 });
const leaves = new THREE.InstancedMesh(leafGeo, leafMat, totalLeaves);
leaves.castShadow = true;
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(leaves);
```

Leaf data arrays: tipVec, yaw, tilt, phase, scale, palmPhase, palmWind.

frame update leaves:
```
let k = 0;
for (const L of leafData) {
  const gust = Math.sin(elapsed * 0.55 + L.palmPhase) * 0.22;
  const sway = Math.sin(elapsed * 1.7 + L.phase) * 0.10 + Math.sin(elapsed * 0.9 + L.phase * 1.7) * 0.06;
  dummy.position.copy(L.tip); dummy.position.y += 0.06;
  dummy.rotation.set(L.tilt + gust*0.55 + sway, L.yaw, Math.sin(elapsed*1.3 + L.phase)*0.12, 'YXZ');
  dummy.scale.setScalar(L.scale);
  dummy.updateMatrix();
  leaves.setMatrixAt(k++, dummy.matrix);
}
leaves.instanceMatrix.needsUpdate = true;
```
Wait rotation Euler(x,y,z,order) with order 'YXZ': dummy.rotation is Euler; .set(x,y,z,'YXZ') sets order too — that's allowed (set accepts order). But default order set at creation could persist; using set with order each frame is safe.

Note: dummy.rotation.set(x,y,z,'YXZ') — Euler.set(x,y,z,order) — signature Euler.set( x, y, z, order? ) ✓.

Per-frame allocations: dummy reused ✓, leafData holds plain objects + Vector3 tips — no per-frame alloc except rotation vector none. ✓

Boat build details:

```
const boat = new THREE.Group();
boat.rotation.order = 'YXZ';
```
Materials:
```
const hullMat = new THREE.MeshStandardMaterial({ color: '#efe8db', roughness: 0.4, metalness: 0.08 });
const deckMat = new THREE.MeshStandardMaterial({ color: '#caa36f', roughness: 0.8 });
const rimMat = new THREE.MeshStandardMaterial({ color: '#5f3d24', roughness: 0.7 });
const mastMat = ... '#54371f'
const sailMat = new THREE.MeshStandardMaterial({ color: '#f6efdc', roughness: 0.92, side: THREE.DoubleSide });
const cabinMat = white-ish '#f2ede0'
roofMat = '#cf6a44'
flagMat = '#e4573d'
```

Hull lathe:
```
const hullPts: THREE.Vector2[] = [];
const segN = 26;
for (let i = 0; i <= segN; i++) {
  const t = i / segN;
  const r = Math.max(Math.pow(Math.sin(Math.PI * t), 0.62), 0.02);
  hullPts.push(new THREE.Vector2(r, (t - 0.5) * 3.9));
}
const hullGeo = new THREE.LatheGeometry(hullPts, 26);
hullGeo.rotateX(Math.PI / 2); // lathe axis Y -> Z
```
Wait: rotateX(π/2): (x,y,z) → (x, −z, y). Lathe: circle in XZ-plane? Lathe revolves points around Y axis: point (x=r, y=y0, z=0) rotated → (r sinφ, y0, r cosφ)? Actually LatheGeometry generates vertices: (x = r*sin(φ), y = point.y, z = r*cos(φ))? In three.js LatheGeometry: vertex.x = points[i].x * sinφ; vertex.y = points[i].y; vertex.z = points[i].x * cosφ. So axis Y, length along Y, circular cross-section radius r in XZ. rotateX(π/2): (x,y,z)→(x,−z,y): new y = −z = −r cosφ; new z = y = point.y (length); new x = r sinφ. So cross-section circle lies in XY plane (x = r sinφ, y = −r cosφ) radius r ✓, length along Z ✓. 

Scale (0.55, 0.6, 1): half-width 0.55, half-depth 0.6 (r max 1) → full 1.1 wide × 1.2 deep × 3.9 long. hull mesh position y = 0.18 (so center at origin-ish).

Deck: CircleGeometry(1, 26); rotateX(-π/2); scale (0.47, 1, 1.55); position y = 0.42. Hmm deck should be below gunwale: gunwale top = 0.18 + 0.6 = 0.78 (center). Deck at 0.44 — inside hull (interior). At z=±1.5: hull radius → r(0.905) = sin(π*0.905)^0.62: sin(162.9°)=0.294 → ^0.62 → 0.48; half-width = 0.55*0.48 = 0.26 → deck ellipse at that z: ellipse x radius 0.47*0.47? Deck ellipse scale (0.47, 1, 1.55) — at z=1.5 (local z, deck local coords: deck mesh position z=0, spans z −1.55..1.55): deck half-width at z=1.5: ellipse: (z/1.55)^2 + (x/0.47)^2 = 1 → x = 0.47*sqrt(1−(1.5/1.55)^2) = 0.47*sqrt(1−0.936) = 0.47*0.25 = 0.118 < hull half-width 0.26 ✓ inside.

Deck edge vs hull interior: hull interior surface at y=0.44 (global 0.44): hull center y 0.18, cross-section circle radius 0.6 scaled: half-height 0.6 at z=0. At y_offset 0.44−0.18=0.26 → cosφ*(−?) hull circle radius in y: points y = −r' cosφ*? just trust: at center, hull surface y from −0.42 to +0.78 (0.18±0.6). Deck at 0.44 across width 0.94 (x ±0.47): hull surface at x=0.47: x = r sinφ *0.55 → sinφ = 0.47/(0.55 r)... at center r=1: x = 0.55 sinφ → sinφ = 0.47/0.55 = 0.855 → φ=58.8° or 121°: y = −0.18? y = 0.6 * (−cosφ)*? Let me not over-engineer; deck at y 0.44 inside hull interior (hull interior spans y from 0.78 down to 0.18±...). At x=0.47 (near center cross-section), hull surface y: circle (x/0.55)² + (y_offset/0.6)² = 1 with x=0.47: (0.47/0.55)² = 0.733 → (y/0.6)² = 0.267 → y = ±0.31 → hull surface y = 0.18 ± 0.31 (0.18+0.31=0.49 top). Deck at 0.44 < 0.49 ✓ fits inside, cutting across hull slightly below top surface → deck visible from above with rim visible around it ✓.

Rim torus: radius 1, tube 0.06 → after scale x 0.52, z 1.62: ring width 1.04, length 3.24, at y = 0.60? Place rim at hull top edge y = 0.70: torus ellipse x radius 0.52 (deck 0.47 + margin) hmm hull half-width 0.55 — rim ring radius 0.52 in x (x extent 0.52+tube) sits along hull edge. Tube 0.06 → spans 0.46..0.58 horizontally, hull edge 0.55 — rim embedded slightly in hull — good look. y = 0.55 (slightly below top 0.78 to sit on hull surface midway)? Hull silhouette at y=0.78 is x=0 point (top center) — hull is ellipsoid; rim at 0.60 with x extent 0.55 → intersects hull surface (hull surface at y=0.60 → x = 0.55*sqrt(1−((0.60−0.18)/0.6)²) = 0.55*sqrt(1−0.49) = 0.55*0.714 = 0.39. Hull surface at 0.60 is x=0.39, so rim at x=0.46+ is outside hull → floating! Hmm. Rim sits ON hull: place rim at height where hull surface x ≈ 0.52: x/0.55=0.945 → (y/0.6)² = 1−0.893 = 0.107 → y/0.6 = 0.327 → y = 0.18+0.196 = 0.376. So rim at y=0.376, x radius 0.52 → but deck at 0.44 above rim — deck pokes through rim? Deck is a filled ellipse at 0.44; rim at 0.376 slightly wider. Deck edge (x=0.47) inside rim (0.52+cone?) hmm rim ring x extent 0.46..0.58 → 0.47 inside the tube. Deck at 0.44 above rim top 0.376+0.06=0.436 → deck just above tube — looks like deck sits on gunwale ✓ close enough. Better: rim at y=0.38.

Alternatively simplify hull to an open-top canoe shape... too complex. Keep; fine at small scale.

Let me instead use flat-bottom-ish truncation: lathe with r tapered — enough.

Mast: CylinderGeometry(0.055, 0.075, 2.5, 10) position y = 0.44+1.25 = 1.69, z = 0.35. Top at 2.94.
Boom: CylinderGeometry(0.045, 0.045, 1.45, 8) rotateX(π/2), position (0, 1.02, 0.35−0.72=−0.37): spans z 0.35..−1.09, y 1.02. Hmm boom slightly below mainsail base? Mainsail base y at 1.06 (position 1.06) so boom at 1.02 just below ✓.

Mainsail: Shape: moveTo(0,0) lineTo(0,1.55) lineTo(1.32,0.06) close. Geometry: ShapeGeometry(shape); geometry.rotateY(π/2) → extends −z. Mesh position (0, 1.06, 0.35). Top y 2.61 < mast top 2.94 ✓. z extent 0.35→−0.97 ✓ within boom span ✓.

Jib: Shape: moveTo(0,0.05) lineTo(0,1.62) lineTo(−1.42,0.08) close. rotateY(π/2): x→−z; points: (0,0.05,0) etc; point (−1.42,0.08) → z=+1.42. Mesh position (0, 0.55, 0.35): spans z 0.35..1.77, y 0.60..2.17 ✓. Bow tip at hull end z=1.95 (hull length 3.9 → z ±1.95). Sail tip at 1.77 above water — slight gap; acceptable, or extend jib to −1.55 → z=1.90 ✓. Use −1.5.

Jib top at 2.17 vs mast top 2.94 — mast rises above sail ✓ classic.

Flag: shape moveTo(0,0) lineTo(0.5,0.11) lineTo(0,0.24) close → geometry.rotateY(π/2) extends −z. position (0, 2.74, 0.35). scale? tiny. Flag DoubleSide. Mesh position: base at mast top region: y 2.72..2.96 — above mast top 2.94... place y 2.66: spans 2.66..2.90 ✓.

Cabin: box (0.85, 0.42, 1.0) at (0, 0.65, −0.85): spans y 0.44..0.86, z −1.35..−0.35, x ±0.425. Roof: CylinderGeometry(0.24,0.24,1.05,12) rotateX(π/2) position (0, 0.86, −0.85): spans y 0.62..1.10 ✓. Mainsail at z −0.97..0.35, y ≥1.06 — roof top 1.10 at z −1.35..−0.35 overlapping sail z range −0.97..−0.35: sail at y 1.06..1.10 vs roof 1.10 — sail plane at x=0 vertical slice through roof (roof half-width 0.24). Sail cuts at x=0 — roof center x=0 — sail surface intersects roof top region slightly (1.06 > 0.86 but roof spans up to 1.10 at x=0!). Sail at x=0 passes through roof tip region (roof surface at x=0 has y=1.10). Sail bottom edge y=1.06 at x=0 → slice through. Fix: raise mainsail base to 1.14 & boom y 1.10; shape (0,0) (0,1.42) (1.25,0.06) → top 2.56. Mast OK. Boom spans z 0.35−1.42=−1.07..0.35 at y 1.10 ✓ above roof (1.10 = roof top... exactly touching). Raise boom to 1.15, sail base 1.19: sail top 2.61, boom 1.15 > roof 1.10 ✓. Shape height 1.42: y 1.19..2.61 ✓ under mast top 2.94.

Jib clearance from deck (0.44): jib base 0.55 OK.

Coconut? that's island. Skip boat extra.

Stern lantern? skip.

Boat meshes castShadow = true (loop over meshes). Boat initial pos (13.5, 0, 14.5), base yaw 0.83.

Now — sky & fog: Fog near/far: camera to island ~50.5; boat ~52. Fog start beyond scene: near 70, far 240. Ocean extends 200 (distance ~ up to 333 from camera) → far parts fade ✓.

Sun light intensity: 3.0? Test with ACES 0.58: typical example uses 3.0 with exposure 0.5 and sky 10/2 — looks good. Use 2.8.

Hemisphere 0.5.

Island receiveShadow + castShadow. Palms: trunk castShadow; leaves castShadow; leaves receiveShadow? Leaves DoubleSide standard — receiveShadow true ok? InstancedMesh receiveShadow works ✓ set true.

Rocks castShadow.

Boat castShadow & receiveShadow? receive on boat — meh set receive true on hull/deck — fine.

Now the animation loop:
```
const clock = new THREE.Clock();
let waveTime = 0;
function tick(){
  const delta = Math.min(clock.getDelta(), 0.05);
  const t = clock.elapsedTime; // elapsed includes clamped? clock.elapsedTime updated by getDelta ✓
  waveTime += delta;
  ...updatas
  renderer.render(scene, camera);
  if (!readyFlag){ (window as any).__ready = true; readyFlag = true; }
}
renderer.setAnimationLoop(tick);
```

Clock: THREE.Clock.getDelta updates elapsedTime ✓.

Blob shadow follows boat.

Let me also ensure the leaves update matrices before first render? They get set in first tick before render ✓. But instanceMatrix initial identity until first update — tick runs before render ✓. However, `needsUpdate=true` set in tick ✓.

__ready after first frame ✓ set bool.

Height function shared; boat:
```
const bx = 13.5 + Math.sin(t * 0.05) * 1.0;
const bz = 14.5 + Math.cos(t * 0.037) * 0.9;
const yaw = 0.83 + Math.sin(t * 0.062) * 0.22;
const fwd = new THREE.Vector2(Math.sin(yaw), Math.cos(yaw));
const right = new THREE.Vector2(Math.cos(yaw), -Math.sin(yaw));
const hC = heightAt(bx, bz, waveTime);
const hF = heightAt(bx + fwd.x * 1.5, bz + fwd.y * 1.5, waveTime);
const hB = heightAt(bx - fwd.x * 1.5, bz - fwd.y * 1.5, waveTime);
const hR = heightAt(bx + right.x * 0.8, bz + right.y * 0.8, waveTime);
const hL = heightAt(bx - right.x * 0.8, bz - right.y * 0.8, waveTime);
boat.position.set(bx, hC + 0.02, bz);
boat.rotation.y = yaw;
boat.rotation.x = Math.atan2(hB - hF, 3.0);
boat.rotation.z = Math.atan2(hR - hL, 1.6);
```
Check sign of roll: local +X right tip: h_right greater → rotate z positive (right up) → rotation.z = atan2(hR−hL, 1.6) ✓ matches earlier (R about Z: +X tips up for positive angle ✓).

Pitch sign: rotation.x positive tips +Z down (bow down). h_front > h_back (bow higher) → want bow up → rotation.x negative → rotation.x = atan2(hB−hF, 3.0) ✓ (h_B < h_F → negative ✓).

Blob: position (bx, hC + 0.05, bz); wrapper.rotation.y = yaw.

Flag: flagMesh.rotation.y = 0.4 + Math.sin(t * 6.5) * 0.3.

Boat yaw also rotate hull? no.

Ocean uniform update: uTime.value = waveTime; (waveTime only advances with delta — fine).

Camera controls: enableDamping, dampingFactor 0.05, target (0,2,0), minDistance 15 maxDistance 200? allow zoom. maxPolarAngle = 1.5 (just above horizon) — prevent going under water: maxPolarAngle ~1.45 rad (83°). minPolarAngle 0.15.

Now — UI text? No other HTML. Good.

Double-check the Sky uniform access with TS: `sky.material.uniforms` typed as { [uniform: string]: THREE.IUniform } ✓ any-ish. Actually Sky's material is a ShaderMaterial; TS types: `sky.material.uniforms['turbidity'].value = 6`. ✓

Sky geometry scale: sky.scale.setScalar(1200).

Camera far 4000 ✓.

Ocean material fog: manual; ensure uniform uFogColor uses linear values: scene.fog = new THREE.Fog(0xd8e6ec, 70, 250); fog color via scene.fog.color — THREE.Color with ColorManagement converts to linear ✓ pass same object to uniform.

Hmm — one subtlety: scene.fog.color used by built-in materials is linear; my manual fog uses the same Color object ✓ consistent.

Water reflections: skyHorizon #d9e8ec → slight mismatch with actual Sky gradient at horizon (which depends on azimuth); acceptable.

Edge: ocean geometry's `position` attribute local — mesh at origin, so world == local ✓ (no modelMatrix scaling). vWorldPos = p (plus modelMatrix identity) ✓.

One risk: 65k-vert ocean + shadows: shadow map render of palms/boat/island ✓ cheap.

Pixel ratio cap 2 ✓.

Now write the leaf geometry more carefully:

```
function buildLeafGeometry(): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(1.0, 2.3, 1, 9);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  const colors: number[] = [];
  const cBase = new THREE.Color('#1e6b2f');
  const cTip = new THREE.Color('#6fd14f');
  const tmp = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i); // -0.5..0.5
    const y = pos.getY(i); // -1.15..1.15
    const t = THREE.MathUtils.clamp((y + 1.15) / 2.3, 0, 1);
    const widthFactor = Math.sin(Math.PI * (0.12 + 0.83 * t));
    pos.setX(i, x * 0.62 * Math.max(widthFactor, 0.0001));
    pos.setZ(i, 1.25 * t * t); // droop toward local +Z
    tmp.copy(cBase).lerp(cTip, Math.pow(t, 0.75));
    colors.push(tmp.r, tmp.g, tmp.b);
  }
  geo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
  geo.translate(0, 1.15, 0);
  geo.computeVertexNormals();
  return geo;
}
```
Width: max 0.62 * sin(π*(0.12+0.83*0.5))=0.62*sin(0.535π)=0.62*0.992=0.615 full width 0.62 (x ∈ ±0.5*0.62*2?) wait x range is −0.5..0.5 (width 1) → scaled: x*0.62*widthFactor → ±0.31*widthFactor → full width 0.62 at mid. Long 2.3. Good proportions (palm frond).

Droop 1.25 at tip.

Leaf tip at (0, 2.3, 1.25) after translate: base at origin ✓ (translate(0,1.15,0) → tip y = 2.3, z stays 1.25). Base y=0 ✓ z=0 ✓.

Vertex norm: computeVertexNormals with bent plane ✓. DoubleSide handles lighting both sides (normals one-sided but DoubleSide lights backface with flipped normal ✓).

Tip color: maybe tip brighter toward yellow-green: fine.

Total heights: trunk tip ~ 3.2 + leaf extension — island peak 7.5, palms on ~3-5 heights → tips ~7-9. Island peak 7.5. Nice layering.

Check total mesh counts: 6 trunks + 12 coconuts + 1 leaves instanced + island + ocean + boat(~10) + sky + 5 rocks ≈ 40 draw calls ✓.

Shadow: island castShadow with 110x110 seg plane — fine.

Also ensure palms' trunk receiveShadow? cast + receive both on island is enough; trunks castShadow true, receiveShadow true? Trunk self-shadow minimal; set receive true anyway.

Let me also double check the sun shadow camera near/far: light at dir*130. Let me compute dir: elev 30° az 70°: cos(elev) = cos(30°) = 0.866; dir = (sin(az)*cos(elev), sin(elev), cos(az)*cos(elev)) = (0.94*0.866, 0.5, 0.342*0.866) = (0.814, 0.5, 0.296). Position = (105.8, 65, 38.5). Distance to origin ~ 130. Shadow ortho ±36: covers island (r 20) + boat (r ~20) ✓. near = 130−60 = 70 → 60; far = 130+60 = 190 → 200. ✓

renderer.shadowMap.type = THREE.PCFSoftShadowMap.

Now the Sky: maybe adjust rayleigh to make warmer horizon, e.g., rayleigh 2.5, mieCoefficient 0.004, mieDirectionalG 0.8, turbidity 7. Exposure 0.55.

Fog color: pick #d6e4ea. Hmm the Sky horizon color under rayleigh 2.5 might be slightly cyan-white; fog #d6e4ea blends fine.

Write final code with care about TS strictness:

- attributes typing: geo.attributes.position as THREE.BufferAttribute ✓.
- uniforms object typing: use THREE.ShaderMaterial with a literal object cast: new THREE.ShaderMaterial({ uniforms: {...}, vertexShader, fragmentShader }) ✓.

Uniform Color: `uDeepColor: { value: new THREE.Color('#073b5c') }` etc.

GLSL: declare `uniform vec3 uSunDir;` etc.

In fragment shader, using functions defined before main ✓ define above main.

`#include <common>` not needed.

One more check — PlaneGeometry rotateX(-π/2): new plane's y=0, z = −originalY ✓ (computed). Position as Vector3 read (x, y=0, z) ✓.

Ocean segments 256: `new THREE.PlaneGeometry(400, 400, 256, 256)` then rotateX. In shader `position` is local; fine.

Also ocean mesh: `mesh.frustumCulled = false`? Displaced y max ±1.0 — culling fine. Leave default true; bounding sphere computed from flat plane — displacement adds ±1 — still inside. ✓

Boat blob: also add faint darkening under island? no.

Now the leaves sway loop reads L.tip as Vector3 — created once.

InstancedMesh frustumCulled = false (instances move, but static within small volume — set false to avoid culling bugs).

Trunks: TubeGeometry with bezier — curve type QuadraticBezierCurve3 ✓.

Coconuts: SphereGeometry(0.15, 8, 6), color #6b4a2e — 12 meshes.

Rocks: 
```
const rocks = [...{x,z,sx,sy,sz,rot}...]
for each: Mesh(IcosahedronGeometry(1, 1), rockMat); pos y = islandHeight(x,z) + 0.15*sy; scale (sx, sy*0.66, sz); rotation.y = rot; castShadow.
```
rock positions deterministic: 6 rocks at r 13–18, a random-ish.

Also maybe a small beach ring color band — already done via height.

Check requirement "about 30 to 50 units across" — island waterline radius ~16.5 → diameter 33 ✓. "peak 5 to 15 units above the water" — peak 7.5+noise ≈ 8 ✓.

Boat "about 4 units long" ✓ 3.9.

Palm count "at least 5" ✓ 6. Leaves "at least 30" ✓ 48.

Ocean "at least 400 x 400" ✓ size 400.

Ocean segments ≤ 256 ✓ 256. Shadows ≤ 2048 ✓.

Camera exactly (35,12,35) ✓. (OrbitControls starts there — do not move by themselves: no autoRotate ✓.)

"Opening angle... looking at (0,2,0)" ✓ controls.target + camera.lookAt initial.

Sun exposed as __sun ✓. Hemisphere added ✓.

fog + ACES + sRGB ✓ (outputColorSpace = SRGBColorSpace explicit).

__ocean heightAt/time ✓.

Let me write the whole thing now. Also careful: `THREE.MathUtils.clamp`.

One question: ocean ShaderMaterial — need `side: THREE.FrontSide` default ✓ (plane normal +Y after rotateX? PlaneGeometry faces +Z; rotateX(−π/2) → normal → +Y ✓).

Boat sail ShapeGeometry normals: ShapeGeometry faces +Z; after rotateY(π/2) faces +X? Normal (0,0,1) → ry(90): (sin90*1? ) (x,y,z) → (x cosθ + z sinθ, y, −x sinθ + z cosθ) with θ=90° → (z, y, −x). Normal (0,0,1) → (1, 0, 0) → +X world (boat's local +X right side). DoubleSide handles either side ✓.

Flag: same pattern, DoubleSide ✓.

Let me also add a gentle idle rotation to boat? No — height follows waves; yaw slow drift ✓.

One more aesthetic: ocean shader should add slight wave color banding — fine as is.

Also boat wake? small white foam trail behind boat — a stretched ellipse blob (foamy)? Could reuse blob texture with white color: thin gradient streak behind boat. Nice touch: foam trail: plane (1.2 x 3.5) with gradient white→transparent, positioned behind boat (opposite of yaw), drifting? Since boat barely moves, a static-ish wake looks odd but a subtle one with pulsing opacity adds life. Keep simple: skip wake to reduce risk. Actually — a small white ripple ring around hull? Skip. Good as is.

Now — writing code. Length ~350 lines. Careful with TS strict mode & noUnusedLocals (assume strict with noUnusedLocals?) — "tsc --strict" — strict doesn't include noUnusedLocals. Fine but keep tidy.

Sky import type: `import { Sky } from 'three/addons/objects/Sky.js';` — TS types exist in three's addon typings ✓ (types/three/examples? In newer three versions, addons typed via three/examples/jsm with @types? Actually three ships its own types now (r150+ includes types for addons via "three/addons" path mapping). Fine.

Write the ocean fragment shader string with template literal — careful about backticks inside (none) and ${} interpolation for wave constants — fine.

The JS heightAt must use EXACTLY the same math as the shader: shader uses k*(dot(dir2, xz)) + speed*t + phase — same.

Also - in heightAt, the phases: shader: phase = k*dot + speed*uTime + phase0. JS: w.speed*t + w.phase. ✓ 

Let me now also double check `Sky` needs `up` uniform? Defaults fine.

Writing scene: 
```
const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xd6e4ea, 80, 260);
const camera = new THREE.PerspectiveCamera(42, w/h, 0.1, 4000);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.56;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
```

Ocean uniforms:
```
uniforms: {
  uTime: { value: 0 },
  uSunDir: { value: sunDir.clone() },
  uSunColor: { value: new THREE.Color('#fff1cf') },
  uDeepColor: { value: new THREE.Color('#0a4260') },
  uShallowColor: { value: new THREE.Color('#2ec4b6') },
  uSkyHorizon: { value: new THREE.Color('#d4e4ea') },
  uSkyZenith: { value: new THREE.Color('#5f94c9') },
  uFogColor: { value: scene.fog!.color.clone() }, // careful null type
  uFogNear: { value: 80 }, uFogFar: { value: 260 },
  uExposure: { value: 0.56 },
}
```
scene.fog possibly typed | null — assign `const fogColor = new THREE.Color(0xd6e4ea)` and use for both fog and uniform — cleaner:
```
const fogColor = new THREE.Color('#d8e6ec');
scene.fog = new THREE.Fog(fogColor, 80, 260);
```
uniform uFogColor value: fogColor (share object — fine, read-only).

Note: fog Color created from '#d8e6ec' — THREE.Color normalizes hex to linear (with CM enabled) ✓. Same object instance → both consistent ✓.

Vertex shader string:
```
varying vec3 vWorldPos; varying vec3 vNormal; varying float vHeight;
uniform float uTime;
void main() {
  vec3 p = position;
  float total = 0.0; vec2 grad = vec2(0.0);
  ${waveGLSL}
  p.y += total;
  vHeight = total;
  vNormal = normalize(vec3(-grad.x, 1.0, -grad.y));
  vec4 wp = modelMatrix * vec4(p, 1.0);
  vWorldPos = wp.xyz;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
```
viewMatrix available as built-in uniform in ShaderMaterial ✓ (three provides modelMatrix, viewMatrix, projectionMatrix in vertex).

Fragment: (see above). Note: `vHeight / 0.92` — max sum amps 0.92.

Shore foam animation wobble uses d (distance) in the smoothstep arg — smoothstep with noisy arg fine.

Foam crest term with crestN factor computed.

Everything glsl-compatible (floats with decimals).

Ocean draw order: default.

Double check crestFoam smoothstep(0.55, 0.9, hn): hn∈[−1,1] ✓.

Manual ACES:
```
float aces(float x){
  const float a = 2.51, b = 0.03, c = 2.43, d = 0.59, e = 0.14;
  return clamp((x*(a*x+b))/(x*(c*x+d)+e), 0.0, 1.0);
}
```

sRGB:
```
vec3 toSRGB(vec3 c){
  return mix(c*12.92, 1.055*pow(c, vec3(1.0/2.4))-0.055, step(0.0031308, c));
}
```

OK.

One more consideration: the Sky sphere + fog color in front: Sky at scale 1200, BackSide — fine.

Also add `renderer.setClearColor(fogColor)`? Sky covers everything — not needed.

Now — the actual HTML page: no other HTML. Our script appends canvas ✓.

Potential issue: module script with imports — fine (three from 'three').

Let me now write the final file end-to-end.

Also decide azimuth: sun azimuth 70° gives light from the right-front; camera azimuth 45° (camera on +x+z diagonal). Light direction dir = (0.814, 0.5, 0.296). Light from right side mostly +x. Camera at (+x,+z) diagonal; light from +x side — boat shadow (blob anyway) fine; palm shadows fall to the left (−x) and slightly toward −z — visible on island from camera ✓.

Sun elevation 28-30: long-ish shadows. elevation 30° fine.

Now, palms leaf sway should look like wind — amplitude 0.1-0.22 rad with gust — good.

Boat hull inner? Hull is closed ellipsoid; deck inside it; top hidden by deck; from above you see deck ✓. From side, white hull ✓.

Check the boat length 3.9 with mast — overall "about 4 units long" ✓.

Camera fov 42 — island (33 wide at r 16.5) at distance 50 with fov 42: vertical half fov 21°, visible height at island distance ≈ 2*50.5*tan(21°) = 38.8 — island diameter 33 fits nicely ✓.

Let me also set OrbitControls minPolarAngle = 0.9? No: let user look from slightly above horizontal: maxPolarAngle = 1.42 (≈81°), minDistance 18, maxDistance 140. EnablePan false? Allow pan but keep default target — fine: enablePan false to keep framing.

Edge case: `controls.update()` needed for damping ✓.

Write the code:

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Sky } from 'three/addons/objects/Sky.js';

/* ================= waves ================= */
interface Wave { dir: THREE.Vector2; amp: number; wavelength: number; speed: number; phase: number; }
const WAVES: Wave[] = [
  { dir: new THREE.Vector2(1.0, 0.35).normalize(), amp: 0.42, wavelength: 26, speed: 1.15, phase: 0.0 },
  { dir: new THREE.Vector2(-0.6, 1.0).normalize(), amp: 0.29, wavelength: 13, speed: 1.62, phase: 1.7 },
  { dir: new THREE.Vector2(0.8, -0.7).normalize(), amp: 0.21, wavelength: 7.5, speed: 2.25, phase: 3.9 },
];
const MAX_AMP = WAVES.reduce((s, w) => s + w.amp, 0);

export? no export.

function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (let i = 0; i < WAVES.length; i++) {
    const w = WAVES[i];
    const k = (Math.PI * 2) / w.wavelength;
    h += w.amp * Math.sin(k * (w.dir.x * x + w.dir.y * z) + w.speed * t + w.phase);
  }
  return h;
}
```

Then constants for sun etc.

Wave GLSL injection:
```
const waveGLSL = WAVES.map((w) => {
  const k = (Math.PI * 2) / w.wavelength;
  return `{
    float k = ${k.toFixed(6)};
    float ph = k * dot(vec2(${w.dir.x.toFixed(6)}, ${w.dir.y.toFixed(6)}), p.xz) + ${w.speed.toFixed(6)} * uTime + ${w.phase.toFixed(6)};
    total += ${w.amp.toFixed(6)} * sin(ph);
    grad += ${w.amp.toFixed(6)} * k * vec2(${w.dir.x.toFixed(6)}, ${w.dir.y.toFixed(6)}) * cos(ph);
  }`;
}).join('\n');
```

Sky setup:
```
const sunDir = new THREE.Vector3(Math.sin(70*DEG)*Math.cos(30*DEG), Math.sin(30*DEG), Math.cos(70*DEG)*Math.cos(30*DEG)).normalize();
```
Hmm let me just compute directly: Math.sin(70*Math.PI/180) = 0.9397; cos(30°) = 0.8660 → x = 0.8136; y = 0.5; z = 0.3420*0.8660 = 0.2961. So (0.8136, 0.5, 0.2961) → normalize: length = sqrt(0.662+0.25+0.0878) = sqrt(0.9998) ≈ 1.0 ✓ ~already normalized.

Light position = sunDir * 130 → (105.8, 65, 38.5).

Sky uniforms:
```
sky.material.uniforms['turbidity'].value = 7;
sky.material.uniforms['rayleigh'].value = 2.2;
sky.material.uniforms['mieCoefficient'].value = 0.0045;
sky.material.uniforms['mieDirectionalG'].value = 0.8;
sky.material.uniforms['sunPosition'].value.copy(sunDir);
sky.material.uniforms['up'].value.set(0, 1, 0);
sky.scale.setScalar(1200);
```

Directional light:
```
const sun = new THREE.DirectionalLight(0xfff1dc, 2.9);
sun.position.copy(sunDir).multiplyScalar(130);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -38; ... 38 etc.
sun.shadow.camera.near = 50; far = 260? distance light→origin 130, depth range ~110..150. near 60 far 220 safe.
sun.shadow.bias = -0.0004; normalBias = 0.3;
scene.add(sun); scene.add(sun.target);
```

Hemi:
```
const hemi = new THREE.HemisphereLight(0xcfe4f2, 0x3a5a44, 0.5);
scene.add(hemi);
```

Island building code as planned.

Rocks:
```
const rockMat = new THREE.MeshStandardMaterial({ color: '#8a8378', roughness: 0.95, flatShading: true });
const rockData = [ {a: 0.4, r: 14.8, s: 1.15}, {a: 1.5, r: 15.6, s: 0.75}, {a: 2.4, r: 13.9, s: 0.95}, {a: 3.3, r: 15.2, s: 0.6}, {a: 4.4, r: 14.2, s: 1.0}, {a: 5.3, r: 16.1, s: 0.7} ];
for each: x = cos(a)*r, z = sin(a)*r; y = islandHeight(x,z) + s*0.1; mesh scale (s, s*0.62, s*1.15); rotation.y = a*2.3; castShadow.
```
Keep 6 rocks.

Palms:
```
const PALM_COUNT = 6, LEAVES_PER_PALM = 8;
interface LeafData { tip: THREE.Vector3; yaw: number; tilt: number; phase: number; delay: ...; scale: number; palmPhase: number; }
const leafData: LeafData[] = [];
const trunkMat = ...
const coconutMat = ...
for (let i = 0; i < PALM_COUNT; i++) {
  const def = palmDefs[i];
  const px = Math.cos(def.a) * def.r;
  const pz = Math.sin(def.a) * def.r;
  const baseY = islandHeight(px, pz) - 0.15;
  const h = 3.0 + hash(i * 3.7 + 1.3) * 0.7;
  const leanAng = hash(i * 7.3 + 0.7) * Math.PI * 2;
  const lean = 0.45 + hash(i * 5.1 + 2.9) * 0.55;
  const tip = new THREE.Vector3(px + Math.cos(leanAng) * lean, baseY + h, pz + Math.sin(leanAng) * lean);
  const base = new THREE.Vector3(px, baseY, pz);
  const control = new THREE.Vector3(px + Math.cos(leanAng) * lean * 0.35, baseY + h * 0.62, pz + Math.sin(leanAng) * lean * 0.35);
  const curve = new THREE.QuadraticBezierCurve3(base, control, tip);
  const tube = new THREE.TubeGeometry(curve, 12, 0.15, 7, false);
  const trunk = new THREE.Mesh(tube, trunkMat);
  trunk.castShadow = true; trunk.receiveShadow = true;
  scene.add(trunk); // or island group? add to scene (island separate export). Use scene.
  // coconuts
  for (let j = 0; j < 2; j++) { sphere at tip + offsets }
  const palmPhase = hash(i * 11.3 + 4.1) * Math.PI * 2;
  for (let l = 0; l < LEAVES_PER_PALM; l++) {
    leafData.push({
      tip,
      yaw: (l / LEAVES_PER_PALM) * Math.PI * 2 + hash(i * 17 + l * 5.5) * 0.5,
      tilt: 0.78 + hash(i * 23 + l * 7.7) * 0.42,
      phase: hash(i * 29 + l * 3.1) * Math.PI * 2,
      scale: 0.85 + hash(i * 37 + l * 9.9) * 0.35,
      palmPhase,
    });
  }
}
```
Note: leafData tip shared Vector3 — fine.

Trunk base radius 0.15 constant — slimmer at top would be nicer: TubeGeometry can't taper; acceptable. Maybe scale: trunk radius 0.16 base? Keep.

Coconuts: 
```
const coco = new THREE.Mesh(new THREE.SphereGeometry(0.15, 8, 6), coconutMat);
coco.position.set(tip.x + (hash(i*13+j*7)-0.5)*0.4, tip.y - 0.18, tip.z + (hash(i*17+j*11)-0.5)*0.4);
castShadow.
```

Leaves instanced mesh with total count leafData.length (48) ✓ ≥30.

Trunk lean — actually trunk tip vs leaf crown: crown at tip — leaves spread from there ✓.

Boat:
```
const boat = new THREE.Group(); boat.rotation.order = 'YXZ';
...build meshes with castShadow...
scene.add(boat);
```
hull mesh no shadow onto water — blob handles.

Flag: flagMesh variable.

Blob wrapper group.

Ocean:
```
const oceanGeo = new THREE.PlaneGeometry(400, 400, 256, 256);
oceanGeo.rotateX(-Math.PI/2);
const oceanMat = new THREE.ShaderMaterial({...});
const ocean = new THREE.Mesh(oceanGeo, oceanMat);
scene.add(ocean);
```

Now potential shader compile issues: `p.xz` where p is vec3 — fine. `total` declared as float ✓. `grad` vec2 ✓.

Loop variable naming inside waveGLSL block: `{ ... }` scoped ✓.

Compute hShadow? no.

JS smoothstep helper:
```
const smoothstep = (a: number, b: number, x: number) => { const t = Math.min(Math.max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t); };
```

Island colors per vertex:
```
const geo = new THREE.PlaneGeometry(46, 46, 110, 110);
geo.rotateX(-Math.PI / 2);
const pos = geo.attributes.position as THREE.BufferAttribute;
const colors = new Float32Array(pos.count * 3);
const c = new THREE.Color();
for (i...) {
  const x = pos.getX(i), z = pos.getZ(i);
  const y = islandHeight(x, z);
  pos.setY(i, y);
  const h = y;
  const noise = hash(Math.floor? no — use smooth noise: n = Math.sin(x*1.7+z*2.3)*Math.sin(x*0.43 - z*1.13);
  // colors
  if (h < 1.15) {
    c.copy(cSandWet).lerp(cSand, smoothstep(-1.0, 1.0, h));
    if (h < 0.15) c.multiplyScalar(0.92);
  } else {
    c.copy(cSand).lerp(cGrassA, smoothstep(1.15, 2.3, h));
    c.lerp(cGrassB, 0.25 + 0.35 * (0.5 + 0.5 * n));
    c.lerp(cRock, smoothstep(4.8, 6.5, h));
  }
  const v = 0.94 + 0.10 * (0.5 + 0.5 * Math.sin(x * 2.9 + z * 3.7 + Math.sin(x*0.8)*2.0));
  c.multiplyScalar(v);
  colors[i*3] = c.r; colors[i*3+1] = c.g; colors[i*3+2] = c.b;
}
geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
geo.computeVertexNormals();
```
Under-water part color: sand color slightly darkened — hidden anyway.

cSandWet = '#b3986e'? wet sand darker: '#b0946a'. cSand '#e6d39b'. cGrassA '#2f7f3a', cGrassB '#5fbf4d', cRock '#7f7a70'.

Hmm grass shouldn't fully replace sand in 1.15–2.3 band ✓ smoothstep.

Peak rock band 4.8–6.5 ✓ (peak ~7.5 + noise).

Ocean material: also need `side: THREE.FrontSide` default; make `transparent: false`.

Then animation loop with all updates.

Now, __ready and __ocean etc.:
```
(window as any).__ocean = { heightAt, time: () => waveTime };
(window as any).__boat = boat;
(window as any).__leaves = leavesMesh;
(window as any).__island = island;
(window as any).__sun = sun;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
```
(Everything defined before loop.)

Resize:
```
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
```

Loop:
```
const clock = new THREE.Clock();
let waveTime = 0;
let ready = false;
renderer.setAnimationLoop(() => {
  const delta = Math.min(clock.getDelta(), 0.05);
  const elapsed = clock.elapsedTime;
  waveTime += delta;
  oceanMat.uniforms.uTime.value = waveTime;
  // boat
  const t = elapsed;
  const bx = 13.5 + Math.sin(t * 0.05) * 1.0;
  const bz = 14.5 + Math.cos(t * 0.037) * 0.9;
  const yaw = 0.83 + Math.sin(t * 0.062) * 0.22;
  const fwdX = Math.sin(yaw), fwdZ = Math.cos(yaw);
  const rgtX = Math.cos(yaw), rgtZ = -Math.sin(yaw);
  ...
  const hC = heightAt(bx, bz, waveTime);
  ...
  boat.position.set(bx, hC + 0.02, bz);
  boat.rotation.y = yaw;
  boat.rotation.x = Math.atan2(hBack - hFront, 3.0);
  boat.rotation.z = Math.atan2(hRight - hLeft, 1.6);
  flagMesh.rotation.y = 0.4 + Math.sin(t * 6.5) * 0.3;
  blob.position.set(bx, hC + 0.05, bz);
  blobGroup.rotation.y = yaw;
  // leaves
  let k = 0;
  for (const L of leafData) { ... }
  leavesMesh.instanceMatrix.needsUpdate = true;
  controls.update();
  renderer.render(scene, camera);
  if (!ready) { (window as any).__ready = true; ready = true; }
});
```

Blob: create group `blobGroup`; add blob mesh child with rotation.x = −π/2; mesh geometry PlaneGeometry(2.9, 4.9). Wait plane (width, height) → after rotateX(−π/2): width x, height→z. Plane (2.9, 4.9): width 2.9 across, length 4.9 along z ✓ matches boat.

Blob material opacity 0.75; transparent; depthWrite false.

Boat drift: max distance from origin: |(13.5,14.5)| = sqrt(182.25+210.25)=sqrt(392.5)=19.81; + drift ≤ 1.36 → ≤ 21.2 ✓ within 25.

Everything checks out. Now write final answer code carefully. Also DoubleSide for palm leaves; frustumCulled = false for leavesMesh. Also canopy leaves castShadow with instanced — ok.

One more consideration on shadows: island castShadow + receiveShadow with 120-seg geometry — ok.

Leaf instanced mesh castShadow → shadow map renders instances ✓.

Now also the requirement "island ... receives shadows" ✓ receiveShadow true.

Water: set ocean.receiveShadow = false (can't anyway).

Flag as child of boat: mesh at mast top — the rotation.y flutters around mast ✓.

Total code — write it. Also double-check LatheGeometry argument order: LatheGeometry(points: Vector2[], segments, phiStart, phiLength) ✓.

Hull lathe points (r, y): r≥0.02 ✓.

Wait — one thing about hull scale (x=0.55, y=0.6, z=1.0): horizontal half-width 0.55*1 = 0.55 (r max 1). Vertical half-depth y = 0.6. Length z ±1.95 ✓. Position y 0.18 → hull spans y −0.42..+0.78 ✓.

Deck at y=0.44 ✓ (between 0.44? hull interior spans... from above you see through open top? Hull is CLOSED (lathe surface full ellipse). Deck ellipse sits INSIDE the closed hull — visible only from above if hull top is open or deck above hull top... PROBLEM: lathe surface is a closed double-sided ellipsoid; deck at y=0.44 is below hull top (0.78) and INSIDE the closed surface — deck would be hidden by the hull! Hull top surface covers the deck from above!!! 

Fix: hull must be open-topped. Options: make lathe only cover lower portion of profile: profile from bottom (r=0 at keel ends) ... The lathe surface spans full length (z) with r(t) from 0 (ends) to 1 (mid). The "top" of the hull is the upper half-angle of the ellipse cross-section, not the ends. Hmm — the lathe generates FULL cross-sections (all φ from 0..2π) — full ellipsoid including top dome. Deck inside is hidden.

Solution: modify lathe generation to only generate lower portion: phiStart/phiLength! LatheGeometry(points, segments, phiStart, phiLength) — phiStart=0, phiLength=π covers half cross-section (e.g., lower half from φ=0..π covering one side). Typically lathe phi starts at +Z? In three.js LatheGeometry: x = r sin(φ), z = r cos(φ), φ from phiStart to phiStart+phiLength. φ=0 → (0, y, r) → +Z side; φ=π → (0, y, −r). φ from 0 to π covers +X half? x = r sin φ ≥0 for φ∈[0,π] → covers +X half-section (right side). To cover BOTTOM half (−Y?) — cross-section circle in XZ pre-rotation (x horizontal, z depth). After rotateX(π/2), cross-section circle in XY (x = r sinφ, y = −r cosφ). For hull bottom: y ≤ 0 → −cosφ ≤ 0 → cosφ ≥ 0 → φ ∈ [−π/2, π/2]. To cover bottom: phiStart=−π/2, phiLength=π → φ from −π/2 → π/2: x = r sinφ spans −r..r, y = −r cosφ ∈ [−r, 0]?? At φ=0: y=−r (keel). At φ=±π/2: y=0 (gunwale edge). ✓ bottom half covering full width. phiStart = -Math.PI/2? LatheGeometry phiStart defaults 0; set phiStart = Math.PI/2 gives φ∈[π/2, 3π/2]: x = r sinφ spans 0→−r→0, y = −r cosφ: at π/2 → 0; at π → r; at 3π/2 → 0 → top half wrong. So phiStart = −Math.PI/2, phiLength = π → bottom half ✓ (y ∈ [−r, 0]) — but then gunwale edge at y=0 constant across length — deck at y=0.44 above hull (0.44 > hull edge 0 + 0.18 offset = 0.18) → deck floats above hull top edge!

Hmm. Let me simplify: hull bottom half spans y −r..0 (local). gunwale edge at local y=0 (full length). With hull mesh at position y=0.55: gunwale edge at 0.55, keel bottom at 0.55−0.6 = −0.05. Deck at y = 0.50 (near gunwale). Deck ellipse covers the opening (full ellipse at 0.50). Rim torus at y=0.55 radius 0.52. Deck half-width 0.47 at center fits inside gunwale half-width (0.55 scaled? wait hull scale y 0.6: local cross-section y scales to 0.6 — but gunwale edge at local y=0 unaffected by scale ✓). Deck width 0.47 < gunwale 0.55 ✓ deck slightly recessed from rim ✓ nice.

Hull vertical extent: keel at 0.55−0.6 = −0.05 (just below water at boat origin (waterline = group origin)). Visible hull: 0.55 tall with rounded keel — looks like a sleek hull ✓. But hull bottom keel at −0.05 means it barely submerges; boat floating "on the water" with only gunwale-ish hull visible — half submerged? Waterline at group y=0; hull keel −0.05, gunwale 0.55 → visible hull ≈ 0.55 above water — good, modest draft.

Deck: circle scaled (0.47, 1, 1.55) at y=0.50 — but ellipse z-length 3.10; hull length 3.9 with r(t)→0 near ends; at z=±1.5 hull half-width = 0.55*r(0.895)... r(0.895) = sin(π*0.895)^0.62 = (0.327)^0.62 ≈ 0.48 → half-width 0.26. Deck x half-width at z=1.5: 0.47*sqrt(1−(1.5/1.55)²) = 0.47*0.251 = 0.118 < 0.26 ✓ inside hull ✓.

Rim torus at y=0.55, ring x radius 0.55? x extent = 0.52+tube(0.06)=0.58 ≈ hull max width 0.55 ✓ rim slightly proud of hull — good.

Deck color wood ✓. Cabin sits on deck y 0.50: box center y = 0.50+0.21 = 0.71 (height 0.42 → spans 0.50..0.92), z=−0.85 center, size (0.85, 0.42, 1.0) spans z −1.35..−0.35 ✓ within deck length ✓ width 0.85 vs deck inner width at z −0.85: ellipse x at z −0.85: 0.47*sqrt(1−(0.85/1.55)²) = 0.47*sqrt(1−0.30) = 0.47*0.836 = 0.39 → half-width 0.39×2=0.78 < cabin 0.85? Cabin slightly wider than deck at that z! Fix cabin size 0.72 wide → half 0.36 < 0.39 ✓ and length 0.85, z center −0.8, spans z −1.22..−0.37 ✓.

Roof: cylinder radius 0.21, length 0.8, at (0, 0.92, −0.8) spans z −1.2..−0.4, y 0.71..1.13 ✓ over cabin ✓.

Mast at z=0.35: deck at z=0.35: x half-width 0.47*sqrt(1−(0.35/1.55)²) = 0.47*0.974 = 0.457 — mast base fine ✓. Mast from y 0.50 to 2.94: height 2.44 center 1.72.

Boom z from 0.35 aft 1.45: center z = 0.35−0.725 = −0.375, spans −1.10..0.35 ✓ (over cabin? cabin at z −0.8 top 0.92; boom at y 1.15 ✓ clears roof top 1.13 — boom 1.15 vs roof top 1.13 — clears by 0.02 ✓ barely; set boom y 1.20, sail base 1.24, sail top 2.66, mast top 2.94 ✓.

Mainsail shape (0,0)→(0,1.42)→(1.25,0.06): position (0, 1.24, 0.35): top y 2.66 ✓, z aft 0.35→−0.90 ✓ clears cabin ✓.

Jib: shape (0,0.05) → (0,1.62) → (−1.5,0.08): position (0, 0.60, 0.35): spans z 0.35→1.85, y 0.65→2.22 ✓. Bow tip z = 1.95 — jib tip at 1.85 ✓.

Flag position (0, 2.70, 0.35): spans y 2.70..2.94 ✓ mast top 2.94 ✓ — mast center y=1.72 height 2.44: top = 1.72+1.22 = 2.94 ✓.

Deck y=0.50 vs hull gunwale 0.55: rim at 0.55 — deck slightly recessed ✓.

Boat total: keel −0.05, top 2.94 — 4-unit-ish ✓.

Now — colors of sail: cream #f6efdc ✓.

Also add tiny tiller? skip.

One more: blob shadow plane at water level; the boat yaw rotates blob; but blob length 4.9 vs hull 3.9 — blob slightly bigger ✓.

Instanced leaves count: 48 ✓ static? no updated per frame ✓.

Palm leaves sway pivot: leaf base at crown tip ✓.

Instanced leaves rotation Euler with order — handled.

Now let me also double-check leaf data structures with proper TS types.

The buildLeafGeometry uses PlaneGeometry — for DoubleSide + shadows ok.

The leaves' material side: THREE.DoubleSide ✓ vertexColors ✓.

Shadow quality: leaves double-sided shadow — default shadowSide for DoubleSide is... shadow uses material.side; doublesided shadow may cause acne — set material.shadowSide = THREE.FrontSide maybe. Default shadowSide = null → uses material side (DoubleSide) → acne possible. Set leafMat.shadowSide = THREE.DoubleSide? Default when shadowSide null: for DoubleSide materials, shadow renders both sides (can cause self-shadow acne) — set shadowSide: THREE.FrontSide. Good. Same for sailMat (DoubleSide) shadowSide FrontSide to avoid sail acne. Fine-tune: sails cast shadows subtly — ok.

Now the sky: check Sky import name — three/examples/jsm/objects/Sky.js exports { Sky } ✓.

Fog: THREE.Fog with fogColor object — Fog constructor (color | Color representation, near, far) — passing the Color instance works ✓.

Ocean shader fog: implement with uFogColor uniform — but I set scene.fog for other materials ✓ separate ✓.

Now write fragment shader fully:

```glsl
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vHeight;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyHorizon;
uniform vec3 uSkyZenith;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
uniform float uTime;
uniform float uExposure;

float aces(float x) {
  return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
}
vec3 toSRGB(vec3 c) {
  return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
}

void main() {
  vec3 V = normalize(cameraPosition - vWorldPos);
  vec3 N = normalize(vNormal);
  float t = uTime;
  float d = length(vWorldPos.xz);

  // fine-scale ripple normals
  N = normalize(N + vec3(
      sin(vWorldPos.x * 5.3 + t * 2.1) * 0.045 + sin(vWorldPos.x * 11.7 - t * 2.9) * 0.02,
      0.0,
      sin(vWorldPos.z * 4.7 - t * 1.8) * 0.045 + sin(vWorldPos.z * 9.9 + t * 2.4) * 0.02));

  float shallowFactor = 1.0 - smoothstep(11.0, 26.0, d);
  vec3 base = mix(uDeepColor, uShallowColor, shallowFactor * 0.85);

  vec3 L = normalize(uSunDir);
  float ndl = max(dot(N, L), 0.0);
  base *= 0.50 + 0.60 * ndl;

  float cosV = max(dot(N, V), 0.0);
  float fres = 0.03 + 0.97 * pow(1.0 - cosV, 5.0);
  vec3 R = reflect(-V, N);
  vec3 skyCol = mix(uSkyHorizon, uSkyZenith, pow(max(R.y, 0.0), 0.55));
  vec3 col = mix(base, skyCol, clamp(fres * 0.9, 0.0, 1.0));

  vec3 H = normalize(V + L);
  float spec = pow(max(dot(N, H), 0.0), 260.0) * 3.0;
  col += uSunColor * spec;

  float hn = vHeight / ${MAX_AMP};  // can't inject float via template? MAX_AMP in scope — inject
  float crestN = 0.4 + 0.6 * (0.5 + 0.5 * sin(dot(vWorldPos.xz, vec2(2.3, 3.1)) + t * 2.6) * 0.6 + 0.4 * (0.5 + 0.5 * sin(dot(vWorldPos.xz, vec2(-3.7, 1.9)) - t * 1.9)));
  // simpler crestN:
  float n1 = sin(dot(vWorldPos.xz, vec2(2.3, 3.1)) + t * 2.6) * 0.5 + 0.5;
  float n2 = sin(dot(vWorldPos.xz, vec2(-3.7, 1.9)) - t * 1.9) * 0.5 + 0.5;
  float crestNoise = 0.35 + 0.65 * (n1 * 0.6 + n2 * 0.4);
  float crestFoam = smoothstep(0.55, 0.92, hn) * 0.55 * crestNoise;
  float shoreFoam = smoothstep(19.5, 15.6, d + sin(t * 1.7 + d * 1.6) * 0.9);
  float foam = clamp(shoreFoam * 0.95 + crestFoam, 0.0, 1.0);
  col = mix(col, vec3(0.92, 0.97, 0.95), foam * 0.85);

  float dist = length(vWorldPos - cameraPosition);
  float fogF = smoothstep(uFogNear, uFogFar, dist);
  col = mix(col, uFogColor, fogF);

  col *= uExposure;
  col = vec3(aces(col.r), aces(col.g), aces(col.b));
  col = toSRGB(col);
  gl_FragColor = vec4(col, 1.0);
}
```
Careful with crestFoam smoothstep: hn up to 1 (MAX_AMP 0.92 → 0.92/0.92=1). smoothstep(0.55, 0.92, hn) ✓.

Remove the messy crestN line. ✓ (I wrote two versions; keep one.)

MAX_AMP injected via template: `const MAX_AMP = WAVES.reduce((s,w)=>s+w.amp,0)` = 0.92; in fragment template: `${MAX_AMP.toFixed(3)}`. ✓

Vertex shader:

```glsl
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vHeight;
void main() {
  vec3 p = position;
  float total = 0.0;
  vec2 grad = vec2(0.0);
  ${waveGLSL}
  p.y += total;
  vHeight = total;
  vNormal = normalize(vec3(-grad.x, 1.0, -grad.y));
  vec4 wp = modelMatrix * vec4(p, 1.0);
  vWorldPos = wp.xyz;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
```

Good. Note unused varying warnings none.

Mesa: maybe include `uMaxAmp` uniform instead? Template injection fine.

Now check the island underwater: water covers y≈0; island at y from −2.6 to 7.5; below water parts invisible (opaque ocean) ✓ but the island's underwater slope could z-fight? No — water is opaque; island underneath not visible; at shore intersection the island surface crosses y=0 around r≈16.6 — outlines clean ✓.

Also island edge (46-unit plane at y=−2.6) — at the plane's extreme corners (r=32): flat −2.6 — invisible ✓.

Rocks y: islandHeight at beach r~14-16: h ≈ 0.3–1.5 ✓.

Boat near beach r~19.8: hull just offshore ✓.

Let me also think about whether boat may clip the island: at r 21.2 max, island edge at ~16.6 — never overlap ✓.

Wait — island noise can push beach outward: h(16.6) ≈ 0 — noise ±0.55*prof — at d=16.6, t=0.83, prof = cos(74.7°)^1.25 = (0.265)^1.25 ≈ 0.187 → noise ±0.10 — beach radius shifts ±0.5. Fine.

Now write the full file. Also `THREE.MathUtils.clamp` used.

Potential TS strict issues:
- `sky.material.uniforms` — Sky.material typed as ShaderMaterial → uniforms: { [uniform: string]: IUniform } ✓.
- InstancedMesh setMatrixAt ✓.
- PlaneGeometry translate returns this ✓.

Set `leafData` types.

Camera exact (35,12,35) ✓ and controls.target (0,2,0) — but camera.lookAt will be applied... OrbitControls on init calls update → looks at target ✓.

One more check — `renderer.setAnimationLoop` + `clock.getDelta()` ✓.

Let me also set `renderer.setClearColor(fogColor.clone())`? Not needed.

Now, lastly, verify no double-toning: my ocean shader applies ACES+sRGB manually; renderer.toneMapping also applies to built-in materials only — ShaderMaterial ignores renderer.toneMapping (its chunks not included) ✓ no double tonemap. But wait — three r152+: for ShaderMaterial, does the renderer inject tonemapping automatically? The WebGLProgram adds `#define TONE_MAPPING` and includes...? Actually tone mapping is applied via the fragment shader chunk `tonemapping_fragment` which is included in built-in material shaders. ShaderMaterial's fragment shader is exactly what you write (plus prefix). The prefix for vertex includes common attributes; for fragment, three prepends a bunch of #defines and uniforms but does NOT append tonemapping/colorspace chunks (those must be included by user). Hmm — actually in newer three versions, ShaderMaterial DOES get `#include <tonemapping_fragment>` auto-appended? No — the renderer does NOT auto-append; you must include chunks manually. Right — so my manual approach ✓.

But wait — newer three (r160+): WebGLRenderer applies outputColorSpace transform by creating a special render target? No — not for direct canvas renders; colorspace_fragment chunk in materials. Manual ✓.

Also raw ShaderMaterial with `gl_FragColor` — fine.

Now double check the flag flutter — flagMesh variable referenced in loop ✓.

Let me also add a small detail: dark keel stripe on hull? skip.

Time to write the final code.

One additional nice touch: distant "birds"? skip.

Write now. Also ensure `window` references typed (browser env) fine.

Also `devicePixelRatio` cap at 2 ✓.

For the leaves' per-frame update, getting `leavesMesh.instanceMatrix.needsUpdate = true` every frame ✓.

Also initial calls: everything computed in first tick ✓.

Final check of requirement "exposed as __leaves ... Exposed it as (window as any).__leaves" ✓.

Now write the answer.

Actually one more: renderer.setSize from window.innerWidth/innerHeight ✓ on resize too ✓.

Also OrbitControls import type OK.

Edge: boat shadow blob should probably not receive fog? fine.

Let me write out the file.

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Sky } from 'three/addons/objects/Sky.js';

/* ---------------- deterministic hash ---------------- */
function hash(n: number): number {
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
  return s - Math.floor(s);
}

/* ---------------- waves ---------------- */
const WAVES = [
  { dir: new THREE.Vector2(1.0, 0.35).normalize(), amp: 0.42, wavelength: 26.0, speed: 1.15, phase: 0.0 },
  { dir: new THREE.Vector2(-0.6, 1.0).normalize(), amp: 0.29, wavelength: 13.0, speed: 1.62, phase: 1.7 },
  { dir: new THREE.Vector2(0.8, -0.7).normalize(), amp: 0.21, wavelength: 7.5, speed: 2.25, phase: 3.9 },
];
const MAX_AMP = WAVES.reduce((s, w) => s + w.amp, 0);

function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of WAVES) {
    const k = (Math.PI * 2) / w.wavelength;
    h += w.amp * Math.sin(k * (w.dir.x * x + w.dir.y * z) + w.speed * t + w.phase);
  }
  return h;
}
```

etc. Then everything.

Careful: `scene.add` etc. — fine.

Let me also add subtle water color banding: skip.

Write mast sails with slight bend? Keep flat.

Final code below. Also note leaves InstancedMesh shadow — instanced shadow maps work ✓.

One concern: PlaneGeometry(400,400,256,256) → position count 66,817 — shader loop over 3 waves — trivial.

Ocean in front of sky with fog — ✓.

Let me also double-check that with `renderer.outputColorSpace = THREE.SRGBColorSpace`, the ShaderMaterial output (already sRGB) is passed through without further conversion — for direct canvas rendering with default framebuffer (no drawing buffer space conversion) — three handles this by material chunks; ShaderMaterial doesn't include the chunk; whatever we write is what the user sees ✓.

Let me now write out everything.

Also check: `new THREE.CanvasTexture(canvas)` — default colorSpace? For correct color, set `blobTex.colorSpace = THREE.SRGBColorSpace` — it's used as alpha-ish gradient (black with alpha). Set colorSpace SRGB to be safe — actually it's grayscale black; colorSpace irrelevant-ish. Set anyway.

Flag material double side.

Also flag shape geometry — ShapeGeometry normals +Z; rotateY(π/2) → +X normal; DoubleSide ✓.

Boat group position init: set in first tick; initial (13.5, 0, 14.5) set at creation too ✓.

Fine — write it.

One more thought on leaves geometry: PlaneGeometry(1, 2.3, 1, 9) — segments 1 across → 2 columns of verts ✓ each column has 10 verts (rows 0..9). ✓ computeVertexNormals later ✓.

leaf scale up to 1.2 → length up to 2.76.

Now, potential GLSL pitfall: `${waveGLSL}` inside main() — string contains braces and lowercase identifiers — fine (vec2 etc.).

In the waveGLSL I reference variable `p` and `total` and `grad` — declared before injection ✓.

Let me make sure `p.xz` — p defined ✓.

In fragment, variable `t` shadows nothing ✓.

Also unused uniform uFogNear/uFogFar both used ✓.

OK writing final answer now. Also add `renderer.setAnimationLoop` — done.

Also add: `(window as any).__ready = true;` inside loop after render ✓.

Let me carefully write island geometry colors — underwater region hidden. Good.

Also the `hash` for palm positions etc. — all deterministic ✓.

One more consideration: leaves sway per palm with gust synchronized per palm (same gust*0.55 added to all leaves of palm) ✓ natural.

Also I realize the boat drift uses `t*0.05` — very slow ✓.

Total visible sun: Sky addon shows sun disk ✓ with elevation 30° — nice.

Write it.