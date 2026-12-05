We need to build a huge single TypeScript file that implements a Three.js scene of a watch movement. Requirements are extensive. Let's design carefully to satisfy tests: parts array with unique names, at least 40 meshes including specific names; userData for wheels; state() formulas; step, reset, paused, explode; __watch; __scene, __camera, __renderer, __ready.

Must compile with tsc --strict. No external assets. RoomEnvironment from 'three/addons/environments/RoomEnvironment.js'. BokehPass optional (maybe skip to reduce complexity — "welcome" but optional). OrbitControls from addons.

Let's plan:

Units mm. Movement plate horizontal in x-z plane, axes vertical (y).

Gear geometry: create toothed gear via THREE.Shape: for each tooth, add points. Simple approach: for tooth count N, module m=0.1, pitch radius r = m*N/2. Addendum a = m (0.1), dedendum 1.25m. Build shape with points: for each tooth angle, points at root radius and tip radius with tooth thickness.

Simple gear shape function:

function gearShape(teeth, module): THREE.Shape
 pitch r = module*teeth/2, outer r+module*0.8, root r-module*1.0.
 angular pitch = 2π/teeth. For each tooth i: angle a0 = i*ap. Build polygon: at root radius arc then tooth. Use simple approach: sample points: for each tooth, 4 points: root at a0 - ap*0.5*? Let's do standard: tooth occupies half the pitch. Points sequence per tooth:
 - root point at angle a0 - ap*0.25? Actually easier: define profile with 6 points per tooth:
   rootLeft (a0 - 0.5*ap*? ) Let's just do:
   For tooth i centered at angle c = i*ap:
     root start angle c - ap/2, root end c - ap/4 (tip flank), tip from c - ap/8? Hmm.

Simplify: teeth as trapezoids: half angle at root = ap*0.3, half angle at tip = ap*0.15.
Points per tooth: (rootR, c - ap*0.5+small?) Actually consecutive teeth share root arc. Sequence per tooth:
 p1 = (rootR, c - 0.5*ap) — start of root between teeth... Let me do: for each tooth i:
   a1 = c - ap*0.5 + ap*0.2 → hmm.

Standard: within each pitch sector [c-ap/2, c+ap/2]: root from -ap/2 to -ap*0.2, ramp to tip at -ap*0.1, tip until +ap*0.1, ramp down to root at +ap*0.2, root until +ap/2. So per tooth points: root at c-ap*0.5? Overlapping with previous tooth's root end — fine since same radius; can include both.

Points: (rRoot, c-ap*0.5), (rRoot, c-ap*0.2), (rTip, c-ap*0.1), (rTip, c+ap*0.1), (rRoot, c+ap*0.2), (rRoot, c+ap*0.5). Then line to next tooth start (same as (rRoot, c+ap*0.5) next). Actually last point of tooth i equals first point of tooth i+1's angle? Next c' = c+ap, its first point at c'-ap*0.5 = c+ap*0.5. Same point. So skip duplicates.

That gives decent gear look. With 80 teeth and module 0.1, radius 4mm — teeth are tiny visually. Hmm, movement diameter ~ 30mm real for 6497 (it's big, 40mm? Unitas 6497 is 37mm-ish? Actually 6497 diameter 37.9mm? It's large: 37.9? Let's not worry). With 0.1 module, radii: center 4mm, third 3.75, fourth 4, escape 0.75 (15 teeth). Wheel distances: center-third = 4+0.5=4.5mm etc. These are real proportions; teeth will be small but visible with close camera. Fine. Maybe scale up visually? Requirement: "distance between axes equals wheel.radius + next.pinionRadius" and "use one module 0.1mm, radius = module*teeth/2". So must follow. OK, camera close.

Maybe use module larger for display? No — tests may compute radius from userData vs positions. Keep to spec: module 0.1.

Actually could scale entire scene up (scene units mm but camera mm) — fine, camera near/far small values.

Layout: place parts. Barrel at origin? In 6497, center wheel at center. Let's define positions:

Center wheel at origin (0,0). Barrel around center (coaxial in real movement — barrel surrounds center wheel, barrel's pinion? Actually barrel teeth drive center pinion, and they are roughly coaxial-ish offset slightly). Simpler: barrel placed at distance barrel.radius + center.pinionRadius from center, in some direction. barrel radius = 72*0.05=3.6mm, center pinion = 12*0.05=0.6mm → distance 4.2mm. Place barrel at angle 180° (negative x).

Third wheel: distance from center = center.radius + third.pinion = 4 + 0.5 = 4.5. Direction: say 30° below? Place at angle -60° from center maybe. Let's choose directions to keep compact.

Fourth: distance from third = third.radius + fourth.pinion = 3.75+0.5=4.25.
Escape: distance from fourth = fourth.radius + escape.pinion = 4+0.4=4.4.
Pallet fork between escape and balance. Balance wheel radius ~ 4.6mm (6497 big balance ~ 9.2mm diameter). Balance at distance from escape ~ escape radius + pallet length... pallet fork pivot between escape wheel and balance. Place balance opposite.

Let's compute coordinates:

center at (0,0).
third at angle -35°: dir (cos(-35°), sin(-35°))? In x-z plane use (x = d*cosθ, z = d*sinθ).
Let's just pick directions:
- barrel: θ=170° from center, d=4.2.
- third: θ=-50°, d=4.5.
- fourth: from third θ=20°, d=4.25.
- escape: from fourth θ=80°, d=4.4.
- pallet pivot: from escape toward some direction.
- balance: further.

Compute numbers:
third = (4.5cos(-50°), 4.5 sin(-50°)) = (2.893, -3.447).
fourth = third + 4.25*(cos20°, sin20°) = (2.893+3.993, -3.447+1.454) = (6.886, -1.993).
escape = fourth + 4.4*(cos80°, sin80°) = (6.886+0.764, -1.993+4.333) = (7.650, 2.340).
pallet pivot: escape + 2.2*(cos140°, sin140°)? Let's place pallet between escape and balance. Balance center: escape + ~7mm. Let pallet pivot at distance ~2.5 from escape, balance at ~7.5 from escape, roughly collinear. Direction θ=150°: pallet = escape + 2.5*(cos150°, sin150°) = (7.650-2.165, 2.340+1.250)=(5.485,3.590). Balance at escape + 8*(cos150°...)=(7.650-6.928,2.340+4.0)=(0.722,6.340). Hmm balance might overlap barrel region? Barrel at (4.2cos170°, 4.2sin170°)=(-4.136,0.729). Balance radius ~4.6; distance from barrel center to balance = sqrt((0.722+4.136)²+(6.34-0.729)²)=sqrt(4.858²+5.611²)=7.4 > 3.6+4.6=8.2? 7.4 < 8.2, slight overlap visually (balance above plate, barrel below? In real movement balance is above plate, barrel too; overlap in x-z would collide). Move balance further: distance 9 from escape: balance = (7.650-7.794, 2.340+4.5)=( -0.144, 6.840). Distance to barrel = sqrt(3.992²+6.111²)=7.31 still. Hmm barrel is near origin; balance near (0,6.8). distance to center = 6.84 > 4 (center radius) +4.6 = 8.6? overlap with center wheel too. Real movements have balance overlapping other wheels in x-z? Yes! Balance is at a higher y level; wheels are on different planes. Barrel is under the plate partially. Actually in 6497, balance is off to the side; overlapping projections exist between wheels on different levels (e.g., ratchet wheel overlaps barrel). It's fine if different y. But "distance between axes equals radius sum" only required between wheel and next pinion. Balance/pallet not wheels with meshing requirement. We just need plausible.

Simpler: choose directions to spread out. Let's place:
- center at origin, y at plate top.
- third at θ = -60°, d=4.5 → (2.25, -3.897).
- fourth at θ=0 from third, d=4.25 → (6.5, -3.897).
- escape at θ=60°, d=4.4 → (6.5+2.2, -3.897+3.810) = (8.7, -0.087).
- pallet at θ=150° from escape, d=2.6 → (8.7-2.252, -0.087+1.3)=(6.448,1.213).
- balance at θ=150° from escape, d=8.5 → (8.7-7.361, -0.087+4.25)=(1.339,4.163). Distance to center=4.37 < 4+4.6 → overlaps center wheel in projection but different y (balance high above). Barrel at θ=170°, d=4.2: (-4.136,0.729), distance to balance = sqrt(5.475²+3.434²)=6.46 <8.2 overlap again. Eh. Real 6497: balance is indeed near center-ish? In Unitas 6497, balance at one side, center wheel center. Balance overlaps the... Let me check real 6497 layout: barrel and ratchet on the side opposite the balance; center wheel middle; the balance is at the edge near the crown? The balance overlaps the fourth wheel region? Whatever — overlaps at different heights are physically fine and common. We'll accept; ensure y separation: plate y=0..1.2, wheels stacked above plate, balance near top y~3.

Actually to be safe make balance not overlap: put balance at θ=120° from escape d=8.5: (8.7-4.25, -0.087+7.361)=(4.45,7.274). Distance to center = 8.53 > 8.6? ~equal; fine. Barrel distance = sqrt(8.586²+6.545²)=10.8 fine. Good, use that. Pallet at θ=120°, d=2.6: (8.7-1.3, -0.087+2.252)=(7.4,2.165).

Heights: plate top y=1.2? Let's set: main plate from y=0 to y=1.2 (thickness 1.2? real ~1.2mm). Barrel sits below plate (in 6497 barrel is between plate and bridges?). Simplify: barrel below plate: barrel y center = -1.6 (under plate), with its teeth at y ~ -1.6 meshing with center pinion which extends below plate. Center wheel above plate.

Simplify: keep everything above plate except barrel/arbor/mainspring below? Mainspring barrel below plate is realistic (barrel under the plate). Center pinion must reach down to barrel teeth. OK.

Levels (y):
- main plate: y from -0.6 to 0.6? Let's set plate mid at y=0, thickness 1.0 (y -0.5..0.5). Actually simpler: plate top at y=0.5, bottom y=-0.5. Barrel below: barrel center y=-1.5, barrel wheel teeth at y=-1.5; center pinion (leaves) extends from y=-2 to y=+? Center pinion long arbor. Barrel teeth mesh center pinion at y=-1.5.

- third/fourth/escape wheels above plate at y=1.0, pinions below? Simplify: each wheel at y=1.2, its pinion at y=0.9 (teeth meshing between). For meshing, wheel A's teeth at same y as wheel B's pinion teeth. So place all wheels at y=1.2 and pinions at y=0.8? Then barrel teeth (y=-1.5) mesh center pinion which must span down to -1.5. OK: center pinion is long (from -1.8 to 1.0). Others: wheel at 1.2, pinion centered at 0.85 spanning ±0.3. Meshing distances: center wheel (y=1.2) meshes third pinion (y=0.85)? They must share y. So put all train wheel teeth at y=1.2 and all pinion teeth at y=0.8, and meshing pairs: center wheel (1.2) ↔ third pinion — mismatch. So instead put each pinion at the same y as the wheel it drives: third pinion at y=1.2 (driven by center wheel), third wheel at y=1.8, fourth pinion at 1.8, fourth wheel 2.4, escape pinion 2.4, escape wheel 3.0? That's a stacked staircase like real movements. Balance above at y~4. Pallet fork at escape wheel level y=3.0. Good:

- barrel: y = -1.5 (teeth), below plate.
- center pinion: long, from -2.0 to 2.0, on center arbor.
- center wheel: y=1.2.
- third pinion: y=1.2, third wheel y=1.8.
- fourth pinion y=1.8, fourth wheel y=2.4.
- escape pinion y=2.4, escape wheel y=3.0.
- pallet fork y=3.0 (pallets engage escape wheel), pivot above.
- balance: y=3.9, balance cock above y=4.6..5.4.
- hairspring between balance and cock y~3.5.
- ratchet wheel on barrel arbor above? In real movement ratchet wheel is on the barrel bridge side (above barrel). Put ratchet wheel on barrel arbor at y=-0.9? Barrel bridge above plate... Simplify: crown/stem on side at x negative near barrel. Motion works: cannon pinion on center arbor top y=2.6? minute wheel and hour wheel offset from center. Place minute wheel between center and... hour wheel coaxial with center. Minute wheel at some offset position. For simplicity place minute wheel small between center and edge, hour wheel coaxial with center (larger radius, above).

Hands: small seconds hand on fourth wheel arbor (above dial side? In 6497 sub-seconds at ... small seconds above fourth). We have fourth wheel position (6.5,-3.897). Add small seconds hand there and minute hand at center, hour hand at center. Hands above everything at y~5.5-6.

Jewels: 17 named jewel_1..jewel_17: at pivots on plate/bridges: center(2), third(2), fourth(2), escape(2), balance(2), pallet(2) = 12, plus barrel arbor (2? barrel usually no jewel but click...) add barrel, ratchet, minute wheel, cannon = 17. Place as small red cylinders with gold chatons on plate top and bridge tops.

Screws: several named screw_1..screw_8, blued steel with slots.

Click, setting lever, crown, stem: on edge.

Engraved text on bridge: canvas texture with text "UNITAS 6497 17 JEWELS SWISS MADE" applied to barrel bridge or a plate bridge. Use a canvas texture mapped on top of a bridge.

Procedural textures:
- Geneva stripes: canvas with diagonal stripes, use as roughness/normal? Use as map on bridge top with subtle color variation + roughnessMap. Keep simple: create canvas 512, draw stripes gradient.
- Perlage: canvas with overlapping circles.
- Use as `map` with metalness ~1, roughness ~0.3, and envMap from RoomEnvironment via scene.environment.

Materials: MeshPhysicalMaterial with metalness 1, roughness 0.35, color brass (0xd8b25a?) gilded plate gold-ish; steel color 0xcfd4d8. Jewels: MeshPhysicalMaterial color 0xd01030, transmission 0.6, thickness, roughness 0.05.

Blued hairspring: color 0x2244aa metalness 0.9 roughness 0.25; geometry: flat spiral from TubeGeometry? Thin flat ribbon: use custom shape via extrude of spiral? Use THREE.Curve (spiral) with TubeGeometry radius small, but "thin flat spiral" — can use a ribbon: build a BufferGeometry strip. Simpler: use TubeGeometry with small radius (0.03) — acceptable but spec says thin flat. Could make a flat spiral via ExtrudeGeometry of a shape? A spiral line shape... Use Shape: spiral outer path then inner path offset → create shape with hole. Let's do: build spiral points for centerline, offset ±width/2 normal to get closed polygon (outer forward, inner backward) → THREE.Shape → ExtrudeGeometry depth 0.05. That's a flat ribbon. Good.

Balance wheel breathing: scale hairspring? "hairspring breathes (coils in and out) with balance" — we can animate by rotating outer collet or scaling. Simple: rotate the hairspring mesh with balance? In reality inner end attaches to balance. Simplest: scale hairspring xy slightly with sin? We can rotate hairspring with a fraction of balance angle, e.g., rotate by balance*0.5 to suggest breathing, or scale. Do scale: s = 1 + 0.03*sin(...) and rotate slightly. Fine.

Explode: each part has userData.assembledPos and explodedPos = assembled direction from center * factor + maybe y separation. explode(f) sets position = lerp(assembled, exploded, f). Keys and button animate: on E press, animate target explode 0↔1 over ~1s using clock. "It applies at once (only the E key and button animate)" — i.e., function explode(f) applies instantly; animation handled by UI.

state(): compute from t per formulas. Note pallet(t)=0.2*(k even?1:-1). escape=-k*2π/30. fourth=2π tau/60 where tau=k/5. third=-fourth*fourth.pinion/third.teeth — pinion/teeth values from userData; use constants: fourth.pinion=10, third.teeth=75 → third = -fourth*10/75. center=2π tau/3600. barrel=-center*center.pinion/barrel.teeth = -center*12/72. second=fourth, minute=center, hour=minute/12.

Return object with t and angles not wrapped.

step(dt): t += dt. reset(): t=0 (angles derived anyway). paused boolean.

Rotation application: each frame, s=state(); rotate:
- barrel.rotation.y = s.barrel; mainspring, ratchet wheel (ratchet on barrel arbor? ratchet turns with barrel when winding; set same as barrel), arbor same as barrel? The arbor is wound... set arbor rotation = barrel too. Crown/stem maybe rotate with... leave.
- center wheel + cannon pinion + minute hand + hour? center group rotation = s.center. Minute hand = s.minute = center. hour wheel = s.hour.
- third wheel group = s.third; fourth group = s.fourth; seconds hand = s.second; escape = s.escape; pallet fork rotation.y = s.pallet; balance = s.balance.

Direction check: meshing wheels opposite directions — third = -fourth*..., center positive, barrel negative. escape = -k*2π/30 negative. fourth positive. center positive. third negative. OK matches spec.

Grouping: For each wheel, create a THREE.Group at axis position containing wheel mesh, pinion mesh, arbor, and hand if any; rotate the group around y. But pinions are at different y — fine within group. Names: individual meshes named. userData on wheel meshes with {teeth,pinion,radius,pinionRadius}. Maybe also on group. Requirement: "Each train wheel stores its data in userData: {teeth,pinion,radius,pinionRadius}". Put on the wheel mesh (and maybe group). We'll put on both the group and mesh to be safe? Put on the mesh named center_wheel etc. Also maybe tests read __watch.parts and find by name and check userData. Put userData on both group and mesh? Group named "center_wheel"? and mesh also "center_wheel" — names must be unique! So group "center_wheel_group"? Parts array should contain meshes with unique names. I'll add meshes to parts, groups not. Ensure unique names for all meshes.

Naming: center_wheel, center_pinion, third_wheel, third_pinion, fourth_wheel, fourth_pinion, escape_wheel, escape_pinion, mainspring_barrel (barrel drum), mainspring, barrel_arbor (called "arbor"? requirement lists "arbor" — name it "arbor"? ambiguous; list says "mainspring_barrel, mainspring, arbor, center_wheel..." I'll name it "barbor"? No—use "arbor"? But barrel arbor. The list includes generic "arbor" maybe meaning barrel arbor. I'll name "barrel_arbor" AND maybe also "arbor"? Unique names needed; I'll include "barrel_arbor". Hmm the test might look for exact name "arbor". To be safe, name it "arbor" since listed. But there are other arbors (wheel arbors) — name those "center_arbor" etc. And barrel arbor named "arbor"? Wait list: "mainspring_barrel, mainspring, arbor, center_wheel, third_wheel, fourth_wheel, escape_wheel, their pinions, pallet_fork, balance_wheel, hairspring, balance_cock, stud, crown, stem, setting_lever, click, ratchet_wheel, cannon_pinion, hour_wheel, minute_wheel, jewel_1..17, main plate, bridges, screws". So "arbor" likely barrel arbor. Name barrel arbor mesh "arbor". Also add "center_arbor","third_arbor","fourth_arbor","escape_arbor" as extras (unique, fine).

Main plate name "main_plate". Bridges: "barrel_bridge", "train_bridge", "balance_bridge"? balance_cock separate. So bridges: "barrel_bridge", "center_bridge" (train bridge), maybe "pallet_bridge". Screws: "screw_1".."screw_8". Chatons maybe "chaton_1..". Count meshes ≥40: let's count: wheels: barrel drum, mainspring, arbor, ratchet wheel, center wheel, center pinion, third wheel, third pinion, fourth wheel, fourth pinion, escape wheel, escape pinion, pallet fork (1-2 meshes: pallet_fork + 2 pallet stones), balance wheel, hairspring, balance cock, stud, crown, stem, setting lever, click, cannon pinion, minute wheel, hour wheel, hands (3), main plate, 2-3 bridges, 17 jewels, 8 screws, 17 chatons, balance staff, pallet staff, roller jewel... plenty > 40.

Gear geometry function: build ExtrudeGeometry from shape. For wheel with crossings (spokes): shape with teeth outline, then holes: center hole + 4-5 spoke cutouts. Create holes as circular sectors? Simpler: cut holes: center hole radius ~0.3, plus 4 "kidney" holes approximated by circles? Spokes: use holes as rounded rectangles arranged radially. Simplify: make 5 holes: circles of radius (rRoot*0.55) placed at distance rRoot*0.5? Overlapping? Non-overlapping circles look like drillings not spokes but ok-ish. Better: create spoke cutouts as annular sectors: path with two arcs (inner radius r1, outer r2) spanning angle minus spoke width. Let's write function sectorHole(r1,r2,a0,a1): THREE.Path with absarc. That's doable:

const hole = new THREE.Path();
hole.absarc(0,0,r2,a0,a1,false);
hole.absarc(0,0,r1,a1,a0,true);
hole.closePath();

Shape holes array. Then extrude depth = thickness (0.15). Center the extrude: translate z by -depth/2 then rotateX(-π/2) to lie in x-z plane with axis y. ExtrudeGeometry extrudes along z; rotateX(-π/2): z→? rotateX(-90°) maps z axis to ... point (0,0,1) → (0,1,0)? Rotation about x by -90°: y→ -z? Let's compute: Rx(θ): y' = y cosθ - z sinθ; z' = y sinθ + z cosθ. θ=-90°: cos=0,sin=-1 → y' = z, z' = -y. So (0,0,1)→(0,1,0)? y'=z=1, z'=-y=0 → yes (0,1,0). Good: extrude depth becomes +y. Shape xy-plane becomes x, y→z'=-y so z=-y_shape. Mirror in z; irrelevant for symmetric gears, but tooth angular phase matters for meshing visuals—not tested strictly. Fine.

Pinions: small gear with more pointed teeth; use same gear function with fewer teeth and module such that pinion pitch radius = 0.1*leaves/2 (same module). Pinion leaves look pointy; ok use same.

Balance wheel: torus rim + spokes + screws on rim. Use THREE.TorusGeometry (radius 4.6? too big vs distances; real balance ~9.2mm dia → radius 4.6, thickness). Hmm balance radius 4.6 with pallet between: pallet fork length ~ escape radius + ~2. Balance at distance 8.5 from escape... real: balance diameter 9.2, escape 0.75? escape wheel radius = 15*0.05=0.75mm?? Real escape wheel ~ 15 teeth module... escape wheel diameter real ~ 7-8mm. With module 0.1 and 15 teeth, radius 0.75 — much smaller than real, but spec mandates formula. Fine.

Wait: module 0.1 gives center wheel radius 4mm (real center wheel ~ 10mm+ dia... 6497 center wheel radius maybe 5.5). OK proportionally small but fine.

Pallet fork: build from boxes: fork body + two pallet stones (red? pallet stones are ruby — yes reddish). Keep pallet_fork as group with meshes "pallet_fork", "pallet_stone_entry", "pallet_stone_exit". Rotate group around y by s.pallet.

Balance wheel group "balance_group"? meshes: balance_wheel (rim+spokes merged? one mesh named balance_wheel), balance_screws? Add "balance_screw_1..4". Roller table + impulse jewel on balance staff: "roller_jewel".

Hairspring: flat spiral mesh named "hairspring", parented to scene at balance position (not rotating with balance fully; rotate a bit). Collet small cylinder.

Balance cock: an elongated arm from edge over balance, y~4.8, with Geneva stripes and jewel (balance jewel) + stud on it. Stud: small cylinder named "stud" at end where hairspring attaches.

Crown & stem: on -x side near barrel at y? Stem along x axis (horizontal), crown at x=-edge. Stem is a cylinder rotated to lie along x. Position at plate level y=0? In real movement the stem enters the plate edge and connects to cannon pinion via motion works — but our cannon pinion is above. Simplify: stem at y=0 (plate mid) going from x=-8 to x=-4.5 (toward barrel/center). Setting lever: small flat part near stem. Click: small lever near ratchet wheel. Ratchet wheel: toothed wheel on barrel arbor, larger than barrel? place above barrel at y=-0.7? Barrel below plate (y=-1.5), arbor extends up through plate? Barrel arbor holds ratchet wheel above plate? In real movement, ratchet wheel is on the barrel bridge (the side with hands? the dial side). We have no dial; put ratchet wheel above plate at y=0.8 coaxial with barrel axis, rotating with barrel. Click near it.

Motion works: cannon pinion on center arbor at y=2.8 (above train bridge?) hour wheel coaxial above y=3.2, minute wheel between center and cannon: minute wheel at distance center? For simplicity: cannon pinion (tube) at center, y=2.9; minute wheel small at (2.2, 0, 2.2) y=2.9; hour wheel larger radius at center y=3.3. Their meshing isn't geometrically exact but fine (not tested per ratios). Hands: seconds hand at fourth wheel top y=3.6; minute hand center y=5.9? above balance cock? In reality hands are on dial side. We don't have a dial; place hands at top y=5.6 and 5.9. Might clutter. Alternatively skip hands? "second(t), minute(t), hour(t)" returned; "Rotate every wheel, pinion, the fork, the balance and the hands". Include hands: minute_hand at center y=5.8 (blued steel), hour_hand y=5.5 shorter, small seconds hand at fourth y=3.6.

Bridges: barrel bridge (covers barrel area, a disc-ish plate at y=0.8 with hole?), train bridge (covers third/fourth/escape, y=3.5?) — but wheels are at y 1.2-3.0 with pinions at different heights; a bridge at 3.5 above escape wheel ok. Balance cock at y=4.8. Bridges need holes for arbors? Visual only; make bridges shaped via Shape with circular holes. Barrel bridge: big rounded shape covering barrel + center? Keep simple: rounded rectangle-ish shapes using Shape with bezier or just circles/extruded polygons. I'll build bridges from Shape: circle sectors etc. Use ExtrudeGeometry with holes for jewels? Jewels placed as separate meshes on top.

Given complexity, keep bridges as extruded rounded polygons:

function plateShape: use THREE.Shape with absarc segments. E.g., barrel bridge: circle radius 5 centered at barrel pos union center? Just circle radius 5.2 at barrel position, thickness 0.5, at y=0.75, with hole for ratchet wheel arbor (small). Train bridge: capsule covering third, fourth, escape: build shape as union? Just use a rounded polygon through the three points: Shape from points with quadratic curves. Simpler: three overlapping discs? Must be one mesh per bridge ideally. Use Shape with moveTo + absarc? We can approximate "stadium" shape: elongated rounded rect along the line from third to escape. Compute angle of line, make a rounded rectangle in shape space then rotate/position mesh. Rounded rect via Shape with quadraticCurveTo. Holes: three small holes for pivots. Good.

Text engraving: put canvas texture with text on top face of train bridge (or barrel bridge). Use a plane slightly above bridge with transparent text texture? Simplest: create canvas with transparent background and text, map onto a thin plane placed on bridge top, material transparent, color dark. Or apply as `map` to bridge material with stripes? Combining stripes+text in one canvas: draw Geneva stripes then text. Then map on whole bridge (extrude UVs weird though). ExtrudeGeometry UVs are based on shape coords — for top face, UV = shape x,y coords (in world-ish units) → need texture repeat scaled. Set texture.repeat = 1/size, offset. Could be fiddly. Easier: separate plane mesh "bridge_text"? But parts list wants engraved text on the bridge — a decal plane satisfies "engraved text on the bridge" visually. I'll do a plane with canvas text texture (transparent), placed just above train bridge, rotated flat, material MeshBasicMaterial? Use MeshStandardMaterial with transparent map, polygonOffset. Good enough.

Labels: "A text label near each main part (canvas texture or DOM is fine)". Use sprites with canvas text labels for main parts (~12 labels). Sprites always face camera. Create makeLabel(text) → THREE.Sprite with canvas texture. Positions above parts.

Lighting: key directional light with shadows, fill, rim. Background dark (0x0a0a0c). Scene.environment = pmrem RoomEnvironment. Tone mapping ACESFilmic, shadowMap PCFSoft.

Camera: position close, e.g., (10, 14, 14) looking at center of movement (~(2,2,0)?). Movement spans x -8..9, z -4..8. Center ~ (0.5, 2, 1). Camera position maybe (0, 16, 16) with fov 35. OrbitControls target set.

DOF BokehPass: optional; skip to avoid issues? "welcome". BokehPass with composer adds complexity but fine. But composer + __renderer... tests just need renderer. I'll skip BokehPass to reduce risk (it's optional). Hmm "shallow depth of field is welcome" — optional. Skip.

Resize handler.

Explode animation: variables explodeTarget, explodeCurrent; on keydown 'e' toggle target; in loop, if animating, move current toward target; apply explode positions each frame via applyExplode(f). explode(f) exposed sets current & applies.

applyExplode(f): for each object in explodeList: obj.position.lerpVectors(assembled, exploded, f). Exploded position: direction from movement center (in x-z) * (distance + extra) plus y offset maybe by layer index to separate vertically: exploded.y = assembled.y + layer*3? Let's do: exploded = assembled + normalize(assembled - center in xz) * 8, plus y offset sign? "moved away from the centre, along its own direction, clearly separated". So radial outward. Add slight y lift proportional to height to avoid collisions: y += (assembled.y)*0.8? Keep simple: radial push of 10 units and y*1.5.

Which objects to explode: parts that have position set (groups and top-level meshes). Keep a registry: for each top-level object added to scene with a base position, register. But wheels inside groups: group position is the axis location; explode the group. Hands inside groups rotate; explode group too.

Implementation: create groups at positions, add meshes with local positions. Register groups for explode. For scene-level meshes (plate, bridges, screws, crown, stem, jewels...), register them.

Jewels: place at pivots on plate top (y=0.55) and under bridges — visible ones on top. jewel_1..17: assign positions: center(2): plate & bridge; third(2), fourth(2), escape(2), pallet(2), balance(2), barrel arbor(1), ratchet(1), cannon(1), minute wheel(1) = 17. Good.

Chatons: gold rings around jewels on plate top — small torus/cylinder. Name chaton_i. 12 chatons maybe.

Screws: screw_1..8: cylinders with slot (box cut? just add a thin dark box on top to fake slot, or use cylinder + a thin box slot mesh). Make screw = group? Parts must be meshes; group fine as long as meshes named. Keep screw as a single mesh: cylinder head + shank merged? Use a cylinder for head; add slot as a thin dark box child mesh named screw_slot_i? That adds meshes (good for count). I'll make screw head cylinder with a small box across top (same blued material) — child named e.g. "screw_slot_1".

Mainspring: spiral ribbon inside barrel, like hairspring but thicker, steel color. Barrel: drum = open cylinder (walls) + bottom: use CylinderGeometry open-ended? Build with LatheGeometry: profile of a cup. Lathe: points from axis: bottom disc then wall up. Points (x=radius, y): (0,-h)→(R,-h)→(R,h). LatheGeometry rotates around y. That gives open-top cup. Good. Barrel teeth: gear ring? Barrel has internal teeth in reality (teeth on drum outside? Barrel teeth are on the drum's outer rim, external? No—barrel teeth are external on the drum? Actually the barrel has teeth cut on its outer circumference (external gear) that mesh with the center pinion. Yes external.) So add gear ring around barrel drum: gear shape with hole = big hole (radius R-0.3). Use gear function with hole.

Mainspring spiral: flat ribbon spiral inside barrel.

Ratchet wheel: gear with teeth, on barrel arbor above.

Crown: knurled cylinder at x=-10.

Now state and timing: window.__watch = { reset, step, state, paused, explode, parts, t? }. Also maybe expose `t` via state. Provide `paused` as property; render loop reads it.

Angles applied: groups rotation.y.

Check sign conventions for meshing direction visuals — skip exactness.

Balance animation amplitude 1.2π rad = 216°, freq 2.5Hz: rotation.y = balance.

Pallet fork rotation 0.2 rad.

Escape rotation = s.escape.

Fourth: s.fourth; third: s.third; center group (center wheel + pinion + cannon + minute hand): s.center. Hour wheel separate group rotating s.hour. Barrel group s.barrel. Ratchet same s.barrel. Mainspring inside barrel — rotates with barrel group (or keep static; put in barrel group).

Seconds hand at fourth: child of fourth group? Fourth group contains fourth wheel, pinion, arbor, seconds hand. Rotation s.fourth covers all. Good.

Minute wheel: rotates with? It's driven by cannon pinion; give rotation = s.center * something? Just rotate at s.center? Eh: minute wheel rotation not specified; rotate at s.minute * (some ratio) — just use s.center? It should be opposite. Use -s.center*2? Not tested; set minute_wheel rotation = s.center (driven) fine.

Hairspring: breathing: scale = 1 + 0.04*Math.sin(2π*2.5*t)? Balance angle = A sin(...); breathing correlates with balance angle: scale xy = 1 + (balance/(1.2π))*0.05. Also rotate hairspring by balance*0.15? Keep: hairspring.rotation.y = s.balance*0.1; scale breathing subtle.

Explode list and base positions: maintain array of {obj, pos: Vector3, dir: Vector3}. For explode f: obj.position.copy(pos).addScaledVector(dir, f*dist). dir computed radially from center (0, y?, 1?) in xz; if near center (center wheel at origin), dir = some fixed direction (e.g., +x? choose (1,0,0)? maybe (0.3,0,1)). Also add y separation: dir.y = (obj world y)*0.6 to fan out vertically. Implement at registration: dir = (pos - center) normalized in xz, plus y component = pos.y*0.35 normalized overall, then scaled by explode distance D=9.

Now materials & textures:

function makeStripesTexture(): canvas 512x512, background gold (#d9b46a?) with diagonal bands alternating lighter/darker with soft gradient. Return CanvasTexture with wrap repeat.

function makePerlpageTexture(): canvas, base color, draw many overlapping circles with radial gradient strokes.

function makeTextTexture(): canvas 1024x256 transparent, draw text dark gray.

Env: import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'; pmrem.

Materials:
- matBrass (plates/bridges gilded): MeshPhysicalMaterial color 0xcfa64e? metalness 0.9, roughness 0.35, map stripes (for bridges), clearcoat maybe.
- matPlate (perlage): color 0xc9a24f with perlage map.
- matSteel: color 0xd7dade metalness 1 roughness 0.25 (wheels maybe 0.3).
- matGilt wheel: steel for train wheels (real nickel/steel). Wheels steel; barrel brass? Barrel is usually steel/brass; make barrel brass.
- matBlue: color 0x1b3a8f metalness 0.9 roughness 0.3 (screws, hairspring, hands).
- matRuby: MeshPhysicalMaterial color 0xc4123f, metalness 0, roughness 0.05, transmission 0.5, thickness 0.5, ior 1.76, clearcoat 1. Transmission with transparent? transmission works without transparent flag.
- matGold chaton: color 0xd4af37 metalness 1 roughness 0.2.

Shadows: directional light castShadow, meshes castShadow/receiveShadow. With many small meshes fine.

Camera near 0.1 far 200? Movement ~20mm; camera distance ~25. near 0.5? Use near 0.1.

OrbitControls: import from 'three/addons/controls/OrbitControls.js'. target (0.5,1.5,1). camera position (6, 15, 17)? Let's compute movement bounds: x from -11 (crown) to 9.5 (escape/fourth), z -4.5..7.5, y -3..6. Center approx (0,2,1.5). Camera at (0, 14, 15) gives top-front view. fov 40. Distance ~20 → movement spans ~20 units; at fov 40 visible height at 20 distance = 2*20*tan20° ≈ 14.6. Slightly tight; use position (2,16,18) and fov 40, distance ~24 → 17.5 visible. OK.

Now code structure (~700 lines). Must be strict TS. Types: use THREE types. Avoid unused vars.

Gear geometry function:

function makeGearGeometry(teeth: number, mod: number, thickness: number, holes: 'spokes'|'solid'|number[]... ) Let's design:

interface GearOpts { teeth:number; mod:number; thickness:number; hub?:number; crossings?:number; }

function gearGeometry(teeth, mod, thickness, opts: {crossings?: number; hub?: number} = {}): THREE.BufferGeometry {
  const r = mod*teeth/2;
  const rTip = r + mod*0.9;
  const rRoot = r - mod*1.1;
  const ap = 2*Math.PI/teeth;
  const shape = new THREE.Shape();
  // build points
  const pts: THREE.Vector2[] = [];
  for (let i=0;i<teeth;i++){
    const c = i*ap;
    pts.push(polar(rRoot, c - ap*0.5));
    pts.push(polar(rRoot, c - ap*0.22));
    pts.push(polar(rTip,  c - ap*0.10));
    pts.push(polar(rTip,  c + ap*0.10));
    pts.push(polar(rRoot, c + ap*0.22));
  }
  shape.setFromPoints(pts);
  // center hole
  const hub = opts.hub ?? 0.25;
  add circle hole radius hub... but if crossing, hub bigger.
  if (opts.crossings && opts.crossings>0){
    const n = opts.crossings;
    const r1 = (opts.hub??0.4)+0.15; const r2 = rRoot - 0.25;
    for i in n: sector hole from a0 to a1 with gaps for spokes: spoke angular width sw = 0.12 rad? gap = sw/2 on each side.
      a0 = i*2π/n + sw/2? Actually hole spans between spokes: start = i*step + sw/2, end = (i+1)*step - sw/2 where step=2π/n. Use Path with absarc.
  }
  geometry = ExtrudeGeometry(shape, {depth:thickness, bevelEnabled:false});
  geometry.rotateX(-Math.PI/2);
  geometry.translate(0, thickness/2, 0)? After rotateX(-π/2), extrude z∈[0,thickness] maps to y∈[0,thickness]. Then translate y by -thickness/2 to center. Do geometry.translate(0,-thickness/2,0).

polar(r,a) = new THREE.Vector2(r*cos a, r*sin a). Note after rotate, z = -y_shape; symmetric fine.

Pinion: same function with fewer teeth; maybe sharper teeth; fine.

Rounded-rect bridge shape helper:

function roundedRectShape(w,h,r): THREE.Shape centered at origin.

Train bridge: length L = distance third→escape plus margins, width ~ 5. Position at midpoint between third and escape, rotate around y to align. Shape in x-y (x = local along bridge). Then extrude thickness 0.5, rotateX(-π/2) so thickness along y; but then shape y maps to -z. Rotate mesh around y by -angle to align with line direction? Let's define: bridge local x along length. After rotateX(-π/2), shape x stays x, shape y → -z. So bridge length along world x. To align with direction angle θ (in xz, from +x toward +z: dir=(cosθ, sinθ) meaning x=cosθ, z=sinθ), we need rotation about y by φ such that local +x maps to (cosθ, 0, sinθ). Rotation about y by φ: x' = x cosφ + z sinφ; z' = -x sinφ + z cosφ. Local (1,0,0) → (cosφ, 0, -sinφ). Want (cosθ,0,sinθ) → cosφ=cosθ, -sinφ=sinθ → φ = -θ. So mesh.rotation.y = -θ.

Holes in bridge: circles at pivot positions (transform into local coords). For simplicity, place holes at local positions: third at local (-d1,0), fourth at local (0,0)? The bridge covers third, fourth, escape points; compute local coords: local = R(θ)*(world - midpoint) with mapping... easier: just compute in code with helper. Or skip holes and let arbors poke through? Arbors are thin; a bridge without holes would intersect arbors visually but arbors pass through bridge solid — looks wrong. Add holes: for each pivot world (x,z), local x = ((wx-mx)cosθ + (wz-mz) sinθ)? Since world = mid + Rot(φ=-θ)*local, inverse: local_x = (dx cosθ + dz sinθ)?? Let's verify: local (lx, lz→ shape y = -lz?) ugh.

Alternative simpler: build bridge as circle-based shapes? Or skip holes: place jewels on top of bridge (not through). Arbors end below bridge top? Real arbors pass through jewels in bridges. Visual approximation: bridges with holes look better. Let me handle the math carefully but simply: I'll write helper to add holes given world x,z:

After constructing shape in local (sx, sy) coordinates, geometry rotateX(-π/2) maps (sx, sy, z) → (sx, z, -sy). So world offset (dx, dz) corresponds to sx = dx, sy = -dz. Then mesh rotation y by φ: world = Rot(φ)·(sx, ·, sz') where sz' = -sy. Rot(φ): x' = sx cosφ + sz' sinφ; z' = -sx sinφ + sz' cosφ.

If I set φ = -θ and choose holes accordingly, messy. Instead: skip rotating mesh; instead build the bridge shape directly in world x,z coordinates! I can construct the shape in (x, z) plane directly: create shape points as (wx, wz) pairs, but holes via absarc center (wx, wz). Then rotateX(-π/2) maps (sx,sy)→(x, -z): so shape coordinate sy maps to world z = -sy. So use sy = -wz, sx = wx when adding points. Then mesh at origin (no rotation), position y = bridgeY. 

So rounded polygon bridge covering third/fourth/escape: compute convex hull-ish: take the three points expanded. I'll make a "capsule" polygon: offset each point by width perpendicular. Simple approach: build polygon as convex hull of circles around each pivot (radius 2.6): approximate with sampled points: for each pivot, sample arc points facing outward. Simpler: compute hull manually by sampling many points around each circle (say 24 each) and compute 2D convex hull (small function). That's ~30 lines. Alternatively design bridges as unions of overlapping circles via multiple meshes — but each bridge one mesh. Convex hull function is fine and general; also use for barrel bridge (circle) and balance cock (use rounded rect via capsule between two points). Let me just write convexHull(points) and bridgeFromPivots(pivots, radius, thickness, y).

Convex hull (Andrew monotone chain) ~25 lines. Shape from hull points (sx=wx, sy=-wz). Ensure winding CCW for shape? THREE.Shape handles holes regardless? Shape holes: triangulation via ShapeUtils handles winding automatically (it checks). Usually fine.

Barrel bridge: pivots = [barrel], radius 5.2, with hole for arbor.

Balance cock: pivots=[balance, (point toward edge)] — capsule from balance center to edge anchor e.g. (balance.x+?, ...). Use pivots [balancePos, anchor] radius 1.8. Add hole at balance for jewel. Stud: small cylinder on cock above hairspring.

Jewel placement: On plate top (y=0.5+0.05): for each wheel pivot: small cylinder radius 0.35 height 0.15 ruby, plus chaton torus radius 0.5 gold. On bridge tops: balance jewel under cock etc. Let's just distribute 17 jewels: positions list of (x,z,y) with y = plate top (0.55) or bridge top.

Pallet fork geometry: group at pallet pivot position, y=3.0 (escape wheel level). Body: elongated box from pallet end to fork end toward balance, length ~ (balanceDist - escapeDist) ~ 8.5-? Pallet pivot at distance 2.6 from escape; fork extends to balance at 8.5 → fork length ~5.9 + pallet arms toward escape. Simplify: main beam length 5.5 along direction toward balance (local +x), two pallet stones angled near escape end (local -x side). Build: beam box (4.5 x 0.18 x 0.5) centered offset +1.2; two stones (boxes 0.5x0.2x0.25) at local (-0.6, ±0.55) rotated; fork horns: two small boxes at +x end; guard pin tiny cylinder. Rotation group y = s.pallet. Orientation: local +x should point toward balance: direction angle θpb from pallet to balance = same as escape→balance direction (120°). So group rotation.y base = -θpb? Using same mapping: for a group with rotation.y = φ, local +x → (cosφ,0,-sinφ). Want (cos120°,0,sin120°): φ = -120°. But pallet rotation adds s.pallet: group.rotation.y = -θpb + s.pallet. Hmm but state formula gives pallet in radians as rotation; sign fine.

But wait: spec says rotate fork with s.pallet; we can compose base orientation + s.pallet. Good.

Balance wheel: group at balance pos, y=3.9. Rim: torus radius 4.0? Let's scale: balance radius maybe 3.6 (7.2mm dia, fine). Tube radius 0.25. Two crossing arms (boxes), hub cylinder, staff cylinder long down to pallet area. Screws on rim: 4 small cylinders radial. Roller: small disc below + impulse jewel.

Hairspring: spiral ribbon, radius from 0.5 to 2.6, ~6 coils, flat, at y=3.5 (between balance and cock). Stud at cock: cylinder at spiral outer end, on cock bottom... cock at y≈4.7; stud hangs below. Fine.

Hands: minute hand: elongated box + counterweight, blued. Hour hand similar shorter. Seconds hand thin at fourth.

Cannon pinion: tube (cylinder with hole? use cylinder radius 0.5 height 0.8, steel) at center y=2.9. Hour wheel: gear with big hole, radius 2.8? Hour wheel must be > minute wheel... hour wheel teeth 12*? Real hour wheel ~ 36 teeth. Make gear teeth 36 module 0.1 → r=1.8, with big center hole (radius 0.8) and thin. Minute wheel: teeth 24? place between center and hour? Just place at (2.0,?,2.0)? Distance from center must be ~ cannon(0.5)+minute pinion... whatever, place at (2.2, 2.9, 0) small gear r=1.0. It won't perfectly mesh; acceptable.

Crown/stem: stem cylinder along x from x=-10.5 to -6 at y=0, radius 0.35; crown: cylinder radius 1.6 height 1.2 along x at x=-11, knurled (use gear geometry? use cylinder with many radial segments + slight bumps? just cylinder). Setting lever: small flat plate near stem. Click: small lever near ratchet.

Ratchet wheel at barrel axis, y=0.9 (above plate? plate top 0.5, ratchet above plate y=0.85), teeth 48 module 0.1 r=2.4, with spokes? plain. It rotates with barrel group? Barrel group at (bx, y=-1.5?) — hmm group positions: I planned barrel group containing drum at y=-1.5 and ratchet at y=0.85; group origin at (bx, 0, bz), children at local y offsets. Rotation of group about y fine.

Wait barrel below plate: drum y=-1.5 means below plate bottom (-0.5). Barrel bridge should be below plate then; but bridges usually on top for ratchet side... we put ratchet on top (y=0.85) — that's the "dial/motion works side". Contradiction but visually fine. Actually let me flip: put barrel ABOVE plate? In 6497 the barrel is on the side opposite the hands... The barrel sits between main plate and barrel bridge; ratchet wheel on top of barrel bridge. If barrel above plate (y=1.5) then it covers center wheel? Barrel radius 3.6 centered at distance 4.2 from center — center wheel radius 4 at origin: barrel overlaps center wheel projection (3.6+4 >4.2). Real movement: barrel and center wheel are close but barrel has hole? Actually real: barrel teeth mesh center pinion; the barrel overlaps center wheel in projection? Center wheel is above barrel? In real movement the center wheel is on the dial side of the plate... The barrel occupies the space where center wheel also is but different heights. It's fine: barrel at y=1.6 (above plate), center wheel at y=... center wheel must mesh third pinion etc. Center wheel at 1.2 conflicts with barrel at 1.6 (barrel thickness 1.2?). Let barrel drum y=1.7 thickness 1.4 (y 1.0..2.4)? Then center wheel below at y=... center wheel meshes third pinion; third pinion at 1.2. Barrel would collide with center wheel (both above plate, overlapping xz, both near y 1.2-2.4). Keep barrel below plate: drum y=-1.6. Barrel bridge below plate at y=-2.6 (a disc). Ratchet wheel on barrel arbor: arbor goes through plate? In real movement barrel arbor is fixed to plate? Actually barrel arbor is held by the plate/bridge on the back side; ratchet wheel is on the front (barrel bridge side). With barrel below, ratchet below too: put ratchet wheel at y=-2.5 under barrel bridge? Then click near it also below. Hmm, simpler and more visually clear: put ratchet ABOVE plate on the arbor (y=0.9), click above plate too. The arbor extends up through plate (visual). Barrel bridge below plate at y=-2.7 covering barrel. Fine.

Mainspring inside barrel drum.

Now positions summary (x,z):
- center: (0,0)
- barrel: θ=170°, d=4.2 → (-4.136, 0.729). Let me compute: cos170°=-0.9848, sin170°=0.1736 → (-4.136, 0.729).
- third: θ=-60°, d=4.5 → (2.25, -3.897)
- fourth: from third θ=0°, d=4.25 → (6.5, -3.897)
- escape: from fourth θ=60°, d=4.4 → (8.7, -0.087)
- pallet: from escape θ=120°, d=2.6 → (7.4, 2.165)
- balance: from escape θ=120°, d=8.5 → (4.45, 7.274)

Check pallet-escape distance 2.6 vs escape radius 0.75 + pallet stone reach ~1.5: ok. Balance radius 3.6; pallet fork length from pallet to balance ~5.9; balance rim at 8.5-3.6=4.9 from escape — fork tip near rim. ok.

Heights:
- plate: y center 0, thickness 1.0 (top 0.5). Plate shape: big rounded shape covering everything: pivots list [center, barrel, third, fourth, escape, pallet, balance] radius 2.2? That makes huge plate; use hull of circles radius ~2.0 around each pivot plus center. Balance radius 3.6 — plate under balance fine. Let's compute hull radius 2.4. Actually plate should extend to crown at x=-11: add pivot at (-9,0). Let's include (-9.5, 0.2).

Hmm plate huge ~ 22 x 14. Camera framing accordingly.

Alternatively shrink: maybe scale down the whole layout? No, keep.

- barrel: drum y center -1.6, gear ring same y; arbor from y=-2.6 to 1.2; ratchet at 0.85; barrel bridge below: y=-2.6 disc radius 5.2 at barrel xz, with hole. Click at y=-2.4? Place click above near ratchet (y=0.85 level) — fine: click small lever at y=1.0 near ratchet edge.

Wait if ratchet above plate at 0.85 and barrel below, arbor long. ok.

- center wheel y=1.2 (above plate). third pinion y=1.2, third wheel y=1.9, fourth pinion 1.9, fourth wheel 2.6, escape pinion 2.6, escape wheel 3.3. Pallet fork y=3.3. Balance y=4.2. Hairspring y=4.7. Cock y=5.3. Train bridge: covers third, fourth, escape pivots at y=3.8 (above escape wheel 3.3). Barrel bridge below. Balance cock over balance at 5.3.

Hmm train bridge at 3.8 would cover escape wheel & pallet? Pallet fork at 3.3 below bridge; pallet cock separate small bridge at y=3.8 near pallet. Fine — add "pallet_bridge" small capsule over pallet pivot. Balance staff passes through train bridge? Balance at (4.45,7.27) far from third-fourth-escape line; ok.

Hands: seconds hand above fourth wheel: y=3.0? but train bridge at 3.8 covers area... seconds hand below bridge at 2.95, visible through? Bridge is solid; hand hidden. Hmm. Maybe place train bridge only partially (it is solid covering third/fourth/escape). Real movement: you see the back; the "front" shows hands. We're showing one side. Simplify: put train bridge BELOW? Or omit covering fourth? Alternative: skip separate seconds hand above bridge; put seconds hand below train bridge (y=3.0), visible from side gaps? Meh.

Alternative layout: bridges on bottom side (we're viewing the train side which in real movements is covered by bridges...). For visual clarity, maybe place bridges at the BOTTOM (below plate? no...).

Pragmatic approach: Make bridges partial/ skeletonized so wheels visible: train bridge as a slim bar with holes; the wheels are visible around it. Put train bridge at y=3.9, a capsule radius 1.6 (narrow) over the three pivots — wheels (radius 3.75-4) stick out beyond the narrow bridge, visible. Pallet fork and escape wheel visible. Good — narrow bridges like real 3/4 plate edges. Similarly barrel bridge narrow capsule over barrel arbor + one extra point.

Seconds hand: place at y=4.4 above train bridge? Then it's above everything except cock. Or skip: requirement says hands rotate; place minute & hour hands high (y=5.8, 6.1) above balance cock (cock 5.3, height .5 → 5.55). Seconds hand at y=4.3 above train bridge (3.9+0.25=4.15) — visible. But seconds hand over balance region? Fourth at (6.5,-3.9), hand radius ~3. Fine.

Cannon pinion at center y=3.3? Center arbor goes up; cannon pinion above train bridge: y=4.2? Then minute wheel & hour wheel at 4.2-4.6, minute/hour hands at 5.9/6.2 above cock (cock top 5.55). OK.

This is getting elaborate; but fine. Let's finalize y levels:

- plate: y ∈ [-0.5, 0.5]
- barrel gear/drum: y=-1.6 (center), barrel bridge y=-2.5 (thickness 0.5)
- ratchet wheel: y=0.9, click y=0.9
- center wheel: 1.2; third pinion 1.2; third wheel 1.9; fourth pinion 1.9; fourth wheel 2.6; escape pinion 2.6; escape wheel 3.3
- pallet fork 3.3; pallet bridge 3.9
- train bridge 3.9 (capsule over third/fourth/escape + pallet?) Include pallet pivot? If pallet bridge separate small capsule at 3.9 over pallet only. Actually merge: train bridge over third, fourth, escape, pallet pivots → one capsule radius 1.5. But balance staff? not covered. Fine: "train_bridge". Also "barrel_bridge" over barrel arbor at 3.9? Barrel arbor top... put barrel bridge below at -2.5. Add "center_bridge"? The spec: "the main plate and the bridges" plural — barrel_bridge, train_bridge, balance_cock (counted as bridge-ish) + pallet maybe. Good enough: barrel_bridge, train_bridge, balance_cock.
- balance 4.3; hairspring 4.9; cock 5.5; stud under cock at 5.2 near hairspring outer end.
- seconds hand y=4.35 (above train bridge top 4.15). Hmm balance at 4.3 also; seconds hand at fourth (6.5,-3.9) far from balance. ok.
- cannon pinion y=4.5, minute wheel y=4.5, hour wheel y=4.8, minute hand 6.1, hour hand 5.8. Balance cock top 5.75; hour hand 5.8 ok; minute 6.1.

Camera far enough.

Explode: radial dirs.

Now labels: sprites for: mainspring_barrel, center_wheel, third_wheel, fourth_wheel, escape_wheel, pallet_fork, balance_wheel, hairspring, balance_cock, crown, ratchet_wheel, main_plate, cannon_pinion, hour_wheel. Position above each part y+1.5. Sprite scale ~ (3, 0.75). Text canvas 256x64.

Simplify label creation: canvas 512x128, font 48px sans-serif, white text with slight shadow, texture on SpriteMaterial (depthTest false? keep true). scale (4,1).

Now the __watch API:

const watch = {
  t: 0,
  paused: false,
  parts: partsArray,
  reset(){ this.t=0; /* angles derived */ },
  step(dt){ this.t += dt; },
  state(){ const t=this.t; const k=Math.floor(5*t); const tau=k/5; const fourth=2*Math.PI*tau/60; const third=-fourth*10/75; const center=2*Math.PI*tau/3600; const barrel=-center*12/72; const balance=1.2*Math.PI*Math.sin(2*Math.PI*2.5*t); const pallet=0.2*(k%2===0?1:-1); const escape=-k*2*Math.PI/30; return {t, balance, pallet, escape, fourth, third, center, barrel, second: fourth, minute: center, hour: center/12}; },
  explode(f){ ... apply ... },
};
(window as any).__watch = watch;

Note third formula uses fourth.pinion/third.teeth = 10/75. center.pinion/barrel.teeth = 12/72.

Rotation application each frame from state.

Explode implementation: registry entries {obj, base: THREE.Vector3, dir: THREE.Vector3, dist}. applyExplode(f): obj.position.copy(base).addScaledVector(dir, f). Precompute full displacement vector = dir*dist; then position = base + disp*f.

Compute dir: v = (base.x - cx, 0, base.z - cz) where center of movement C = (1.5, 0, 1.5)? choose centroid of pivots. If |v|<0.01 use (1,0,0)? center wheel at origin would then shoot +x. Use fixed fallback dir (0.6,0,1)? Fine. Add y lift: disp.y = base.y * 0.5 + 1.5? Let's do disp = normalize(v)*8; disp.y = 1 + Math.max(0, base.y)*0.4. Hmm exploded view should separate clearly. Let disp radial 9, y lift = base.y*0.6 (keeps layering). For plate (base y 0) y lift 0 — plate stays; wheels rise. Good.

Groups to register: barrelGroup, centerGroup, thirdGroup, fourthGroup, escapeGroup, palletGroup (rotation applied but position explodes), balanceGroup, hairspring (in balanceGroup? hairspring should not rotate fully with balance; make it separate top-level at balance xz), cock, stud, trainBridge, barrelBridge, palletBridge?, plate, screws, jewels (on plate—keep with plate? explode separately), crown, stem, setting_lever, click, cannonGroup, minuteWheel, hourWheel, hands (children of groups, fine).

Jewels: keep them with plate (don't explode individually)? They're at pivots; if wheels explode but jewels stay on plate, fine. Register jewels too for completeness (they'll move outward radially). Simpler: register all registered top-level objects.

I'll create helper `add(obj, name?)` that adds to scene and registers.

Now counts: let's tally meshes:
1 main_plate
2 barrel_bridge
3 train_bridge
4 balance_cock
5 stud
6 mainspring_barrel
7 barrel_gear_ring (teeth) — or barrel drum includes teeth as one mesh: name "mainspring_barrel" for drum-with-teeth? Requirement: name mainspring_barrel exists. Make barrel drum (lathe cup) named mainspring_barrel, plus separate gear ring mesh "barrel_teeth".
8 barrel_teeth
9 mainspring
10 arbor (barrel arbor)
11 ratchet_wheel
12 click
13 click_spring? skip
13 center_wheel
14 center_pinion
15 center_arbor
16 third_wheel
17 third_pinion
18 third_arbor
19 fourth_wheel
20 fourth_pinion
21 fourth_arbor
22 escape_wheel
23 escape_pinion
24 escape_arbor
25 escape_arbor? already
25 pallet_fork
26 pallet_stone_entry
27 pallet_stone_exit
28 balance_wheel
29 balance_staff
30 roller_jewel
31 balance_screw_1..4 (4) → 31-34
35 hairspring
36 hairspring_collet
37 cannon_pinion
38 minute_wheel
39 minute_pinion
40 hour_wheel
41 minute_hand
42 hour_hand
43 seconds_hand
44 crown
45 stem
46 setting_lever
47 jewel_1..17 → 47-63
64 chaton_1..12 → 64-75
76 screw_1..8 → 76-83 (+slots maybe skip slots or add 8 slot meshes → more)
Labels sprites not meshes counted? fine.

Plenty.

Screws positions: on bridges and plate: near barrel bridge, train bridge ends, balance cock, plate edges.

Now code writing. Careful with strict TS: type all. Use `const` where possible.

Potential TS pitfalls: ExtrudeGeometry options types; Shape.holes expects Path[]. absarc returns Path (this). TorusGeometry fine.

CanvasTexture colorSpace: set texture.colorSpace = THREE.SRGBColorSpace for color maps.

Renderer: antialias true, shadowMap enabled, toneMapping ACESFilmic, toneMappingExposure ~1.1, outputColorSpace default sRGB.

Env: 
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
RoomEnvironment constructor in newer three takes no args (renderer arg removed). Use new RoomEnvironment(). Types: fromScene(scene: Scene...). RoomEnvironment extends Scene. OK.

Version pinning unknown; RoomEnvironment() no-arg is current. Fine.

OrbitControls: enableDamping.

Lights:
- key: DirectionalLight white 2.5 at (10, 20, 8), castShadow, shadow camera ortho bounds ±15, mapSize 2048.
- fill: DirectionalLight 0.6 at (-12, 10, -6).
- rim: DirectionalLight 1.2 from (0, 6, -18) slightly blue.
- ambient/hemisphere small.

Background: scene.background = new THREE.Color(0x0b0b0e). Maybe add subtle fog none.

Now write gear UV? Not needed.

Bridge material with stripes: MeshPhysicalMaterial({color:0xd7b25e, metalness:0.85, roughness:0.35, map:stripesTex, clearcoat? }) For extruded side faces UVs also use shape coords — fine.

Plate perlage similar.

Text decal on train bridge: plane 8x1.6 at train bridge top, rotation.x=-π/2, material MeshBasicMaterial? Use MeshStandardMaterial({map:textTex, transparent:true, metalness:0.4, roughness:0.6, color:0x333333? }) Actually texture has dark text on transparent; set material color white, map, transparent. depthWrite false, polygonOffset. Position above bridge slightly. But bridge is capsule over third/fourth/escape — text along it. Plane size ~10x1.2. Rotate plane so text aligns with bridge direction θ. θ for third→escape: third(2.25,-3.897) to escape(8.7,-0.087): direction (6.45,3.81) angle = atan2(3.81,6.45)=30.6°. Plane rotation: rotate.x=-π/2 then rotation.z? For a plane rotated -π/2 about x, its local x→world x, local y→world -z? Then apply rotation about y... Use mesh.rotation.order default XYZ; set rotation.x=-π/2, rotation.z = ... hmm. Easier: mesh.rotation.set(-Math.PI/2, 0, 0) then wrap in group with rotation.y=-θ? Or compute: we want plane's local +x along (cosθ,0,sinθ). Set rotation order 'YXZ': mesh.rotation.order='YXZ'; mesh.rotation.y=-θ; mesh.rotation.x=-π/2. With YXZ, applies Y then X? Order 'YXZ' means R = Ry * Rx * Rz. Local x (1,0,0) → Rx(-90°): (1,0,0) stays; Ry(-θ): (cos(-θ),0,-sin(-θ)) = (cosθ,0,sinθ). 

Text texture: canvas 2048x256, transparent, fillText dark (#2a2a2a), font "bold 120px serif"? no external fonts; use generic 'serif'/'sans-serif' fine (system fonts ok — "no fonts from network" system fonts fine).

Now balance wheel: group balanceGroup at (4.45, 0, 7.274). Children:
- balance_wheel: torus radius 3.4 tube 0.22 at y=4.3 (local y = 4.3 since group at y=0). Use group at y=0 and children at absolute y — simpler: all groups positioned at (x, 0, z), children at their y. Then explode moves group position (x,z) outward. Good, consistent.

But hairspring separate object: also group? Make hairspring mesh at (bx,4.9,bz) top-level; register.

Balance screws: 4 small cylinders on rim, radial: position (3.4cos a, 4.3, 3.4 sin a), rotated to axis radial. Cylinder default axis y; rotate z by π/2 to make axis x, then rotate y by a. Set mesh.rotation via Euler: rotation.order default XYZ... To point cylinder along radial direction in xz plane: rotate about z by π/2 (axis → x), then about y by -a? Let's just use quaternion: mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), radialDir). Clean.

Balance staff: cylinder r=0.12 from y=3.0 to 4.5 (center 3.75, height 1.5). Roller jewel small cylinder below at 3.35.

Balance rotation: balanceGroup.rotation.y = s.balance. Hairspring separate.

Pallet group at (7.4, 0, 2.165), base rotation -θpb where θpb = 120° = 2.0944 rad. rotation.y = -θpb + s.pallet.

Escape group at (8.7,0,-0.087), rotation.y=s.escape. Contains escape wheel (y=3.3), pinion (2.6), arbor.

Center group: center wheel 1.2, pinion long, arbor up to 4.6, cannon pinion? Cannon pinion is friction-fit, rotates with center anyway: put in center group at y=4.5. Minute hand also rotates with center (minute hand = s.minute = s.center): put minute_hand in center group. Hour wheel rotates at s.hour = center/12 — different speed, so separate group "hourGroup" at center xz, rotation.y = s.hour, containing hour_wheel and hour_hand.

Fourth group: fourth wheel, pinion, arbor, seconds_hand (y=4.35). rotation s.fourth.

Minute wheel group at (2.3,0,1.2)? place between center and edge: position (2.3, 0, -1.0)? any. rotation.y = s.center*2? whatever: s.center * (12/?) — just set s.center. Actually minute wheel driven by cannon pinion (r~0.6) and drives hour wheel; rotate opposite: -s.center*? Not tested; use -s.center.

Crown/stem at x negative: stem from (-10.8,0,0.3?) to barrel area: place along x at z=0.729 (barrel z) y=0? Stem should align with ratchet/crown wheel axis... visual only. Put stem at y=-0.0? Let's put stem at (center between) y=0, z=0.7, x from -11 to -6. Crown cylinder at x=-11.4 axis along x (quaternion setFromUnitVectors y→x). Setting lever: small flat box near (-6,0.7, 1.6). Click near ratchet: small angular box at ratchet edge (-4.136+? ) at (-2.2? ) ratchet center (-4.136,0.729) radius 2.4; click at (-2.0, 1.0, 0.2) small box.

Wait barrel is below plate; ratchet above plate at same xz. Click above plate near ratchet.

Jewels positions (17): on plate top y=0.55 (height 0.12 → center 0.56):
1 center (0,0), 2 third (2.25,-3.897), 3 fourth (6.5,-3.897), 4 escape (8.7,-0.087), 5 pallet (7.4,2.165), 6 balance (4.45,7.274) — balance jewel should be in the cock though; but place lower jewel on a "balance bridge"? Just place at plate? Weird. Alternatively place balance jewel on cock top. I'll place 2 balance jewels: one at y=4.05 (under balance? floating) hmm.

Simplify: jewels at pivots: lower jewels on plate (y=0.56) for center, third, fourth, escape, barrel arbor, minute wheel; upper jewels on bridge tops: center (train bridge top 4.15+0.06), third, fourth, escape, pallet (on train bridge), balance (on cock top 5.75+0.06), ratchet (on... plate? y=0.56 near barrel xz), cannon (on center arbor y=4.9? small jewel on top), hour? Let's enumerate:

Plate-top (y=0.56): jewel_1 center, jewel_2 third, jewel_3 fourth, jewel_4 escape, jewel_5 barrel_arbor, jewel_6 minute_wheel, jewel_7 ratchet (at barrel xz? same as 5; offset slightly? both on barrel axis—ratchet jewel could be on a small cock; place at (barrel.x, 0.56, barrel.z) and barrel at same point z-fight. Move ratchet jewel to barrel bridge below? plate top is 0.5; barrel arbor passes through. Put barrel jewel at y=0.56 and ratchet jewel... skip; reassign: plate jewels: center, third, fourth, escape, pallet? pallet pivot is above (3.3). Hmm.

Fine—precision isn't tested; just place 17 jewels at plausible pivot locations, some on plate top, some on bridge tops:
1. center — plate (0,0,0.56)
2. third — plate (2.25,-3.897,0.56)
3. fourth — plate (6.5,-3.897,0.56)
4. escape — plate (8.7,-0.087,0.56)
5. barrel — plate (-4.136,0.729,0.56)
6. minute_wheel — plate (mw)
7. pallet — train bridge top (7.4,2.165,4.21)
8. third — train bridge top (2.25,-3.897,4.21)
9. fourth — train bridge top (6.5,-3.897,4.21)
10. escape — train bridge top (8.7,-0.087,4.21)
11. center — train bridge top (0,0,4.21)
12. balance — cock top (4.45,7.274,5.81)
13. balance lower — y=3.95 under balance? place at (4.45, 3.05, 7.274) (a small balance bridge? skip) — place at y=3.06 floating on nothing... Put on plate? The balance staff ends at ~3.0 (roller). Place lower balance jewel at (4.45, 3.06, 7.274) attached to a tiny "pallet/balance cock" — we have pallet_bridge maybe. I'll add a small "balance_bridge" capsule at y=3.9? That plus train bridge... Let me add "balance_bridge" small capsule covering pallet and balance lower pivot? Not typical but fine. Actually simpler: skip lower balance jewel; count elsewhere:
13. cannon_pinion — on top of cannon (0,0,5.0) small.
14. hour_wheel — (0,0,4.95)? overlaps cannon. place hour jewel at (0,0,5.0) and cannon jewel... eh.
14. ratchet — barrel bridge below (-4.136,0.729,-2.76) (bridge top -2.76+0.25=-2.51... barrel bridge at y=-2.5 thickness 0.5 → top -2.25; jewel at -2.19).
15. click pivot — near click (small) at (-2.0, 1.0, 0.2)? jewel on plate y=0.56.
16. setting_lever pivot — plate.
17. seconds — ? place small jewel at fourth plate already counted (3). Use spare: "fourth lower" duplicate? Just place jewel_17 at balance lower position (4.45, 3.06, 7.274) — visually a floating jewel under balance; add tiny gold chaton so it reads as a jewel in a chaton. OK.

Good enough. Chatons: add to plate-top jewels (1-6,15,16): gold torus around.

Screws: positions: train bridge ends (2), balance cock (1), barrel bridge (2 below), plate edge (3). 8 total.

Now mainspring: spiral ribbon inside barrel: spiral radius 0.6→3.2, 8 turns, thickness 0.5 height? Flat ribbon vertical? Real mainspring is a vertical ribbon (height ~ barrel depth) coiled. Make it a vertical ribbon spiral: build via TubeGeometry? Use a flat spiral but extruded in y: create spiral curve in xz and use ExtrudeGeometry? A vertical coil: use THREE.CylinderGeometry? Simplest: create a "spiral tube": use CatmullRomCurve3 of helix-ish points in xz plane at constant y, TubeGeometry radius 0.06 — looks like a coiled wire, not ribbon. Better: custom ribbon: for each spiral sample, quad from y-0.5 to y+0.5 (vertical ribbon). Build BufferGeometry manually: points along spiral (N), two vertices each (bottom, top), triangle strip. ~25 lines. Do it — looks like a mainspring. Steel color.

Hairspring similar but flat (horizontal ribbon, thickness in y 0.05, width radial 0.08): flat spiral ribbon: vertices at (inner,outer) × angle? Horizontal flat spiral: for each angle, inner point and outer point on spiral; ribbon between successive... Build as: spiral centerline r(θ), ribbon offset ±w along normal in xz plane, extrude y thickness. Simplest: use the same vertical-ribbon generator but with small height and it lies flat? A flat spiral needs ribbon lying in xz with width radial: vertices: for each θ sample, two points r_in(θ), r_out(θ) at y=const, triangle strip. That's easy: r(θ)=r0+(r1-r0)*θ/θmax; inner/outer offset ±0.05. I'll write makeSpiralRibbon(fn) generic? Write two small functions.

Mainspring vertical ribbon: for each θ, points (r cosθ, y0, r sinθ) and (r cosθ, y1, r sinθ), strip. Good.

Now code size ~800 lines. Let's write.

Also handle `explode` UI button: create a DOM button "Explode (E)" bottom-left. Key 'e' toggles target; animate explodeCurrent toward target with speed 1.2/s.

paused: also maybe key 'p'? Not required but nice. Add 'p' toggles paused. Keep simple; maybe include.

Ready flag: after first render in loop: if (!ready) { ready=true; (window as any).__ready = true; }

Now write the code.

Details for gear shape holes when teeth small (pinion 8 teeth): hub radius 0.2, no crossings. For wheels: crossings 4 or 5, hub 0.35, r1 = hub+0.2, r2 = rRoot-0.3. For center wheel r=4: r2=3.6, ok. For hour wheel: big hole: pass hub 0.9 and no crossings? hour wheel thin ring: custom opts {hub: 0.8, crossings: 0}? Just center hole.

gearGeometry signature:

function gearGeometry(teeth:number, mod:number, thickness:number, hub:number, crossings:number): THREE.ExtrudeGeometry

If crossings>0 add sector holes else if hub>0.3 add small circle hole? Always add center hole radius hub.

Watch out: ExtrudeGeometry with holes: shape.holes.push(path).

Escape wheel teeth: real escape wheel teeth are slanted; our gear function gives symmetric teeth; acceptable "simplified".

Now materials envMapIntensity maybe 1.

Text: also engrave on barrel bridge? one is enough.

Camera framing: bounds x -12..10, z -4..9 → width ~22, depth 13. Camera pos (0.5, 17, 16), target (0.5, 1, 2), fov 40. distance ≈ sqrt(0+256+196)=~21.3. visible height = 2*21.3*tan(20°)=15.5; width with aspect 16/9 ~27.6. Fits 22-wide movement. Good.

OrbitControls target (0.5,1,2).

Shadow camera: directional light position (12, 25, 10), target (0,0,2); ortho ±16, near 1 far 60.

Now labels: make text sprite function; scale (5,1.25,1). positions above parts (y+1.2). Sprites may clutter; fine.

Label list: main_plate (on plate edge), mainspring_barrel, ratchet_wheel, center_wheel, third_wheel, fourth_wheel, escape_wheel, pallet_fork, balance_wheel, hairspring, balance_cock, cannon_pinion, hour_wheel, minute_wheel, crown, train_bridge. ~16 labels.

Sprite material: depthTest true; sizeAttenuation true.

Now write all code. Also ensure `(window as any).__scene` etc.

Strict TS: careful with possibly-null; use non-null assertions sparingly.

Let me draft:

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// ---------- constants ----------
const MOD = 0.1;
const TEETH = { barrel:72, center:80, centerPinion:12, third:75, thirdPinion:10, fourth:80, fourthPinion:10, escape:15, escapePinion:8 };
const pitchR = (t:number)=> MOD*t/2;
const P = { ... positions ... };
```

Positions:

const barrelPos = polar(4.2, deg(170)); etc. Use helper function ax(thetaDeg, d): [x,z] measured in xz: x=d*cos, z=d*sin.

Let me just hardcode via helper at runtime.

const deg=(d:number)=>d*Math.PI/180;
function pol(d:number,aDeg:number):THREE.Vector2 { return new THREE.Vector2(d*Math.cos(deg(aDeg)), d*Math.sin(deg(aDeg))); }
const centerPos = new THREE.Vector2(0,0);
const barrelPos = pol(4.2,170);
const thirdPos = centerPos.clone().add(pol(4.5,-60));
const fourthPos = thirdPos.clone().add(pol(4.25,0));
const escapePos = fourthPos.clone().add(pol(4.4,60));
const palletPos = escapePos.clone().add(pol(2.6,120));
const balancePos = escapePos.clone().add(pol(8.5,120));

Note Vector2 (x,y) with y meaning z.

Movement center for explode: centroid of [center,barrel,third,fourth,escape,pallet,balance] ≈ compute.

Now building blocks:

function gearGeometry(teeth, mod, thickness, hub, crossings): as planned.

function ribbonSpiral(r0,r1,turns,y0,y1,segments): vertical ribbon (mainspring): BufferGeometry.

function flatSpiralRibbon(r0,r1,turns,width,y): hairspring: BufferGeometry with strip.

Convex hull function for bridges:

function hull(points: THREE.Vector2[]): THREE.Vector2[] — monotone chain.

function bridgeMesh(name, pivots: Vector2[], radius, y, thickness, mat, holes: {p:Vector2, r:number}[]): Mesh
 build points: for each pivot sample 20 around circle radius; hull; shape from hull (sx=x, sy=-z); holes circles (sx, -z) radius. Extrude, rotateX(-π/2), translate y -thickness/2? After rotateX(-π/2) y∈[0,thickness]; translate -thickness/2 then set mesh.position.y = y. Wait mapping: shape (sx,sy) with sx=worldX, sy=-worldZ; rotateX(-π/2): (sx,sy,sz)→(sx, sz, -sy) → worldX=sx ✓, worldZ=-sy=worldZ ✓, y=sz∈[0,thickness]. 

Holes in shape: Path absarc(sx, sy, r). Note hole circle fine.

Also barrel bridge is just one pivot + extension: pivots [barrelPos], radius 5.0? radius should cover drum (3.6)+arbor: 4.6. But plate below... barrel bridge under plate at y=-2.5 radius 4.6 covers drum bottom. Add extension pivot toward click? fine single circle.

Balance cock: pivots [balancePos, anchor] radius 1.6, anchor = balancePos + pol(3.5, 60)? Anchor toward edge away from movement: balance at (4.45,7.27); edge anchor at angle... movement extends +z; put anchor at balancePos + pol(3.0, 30) → (7.05, 8.77). Hole at balancePos r 0.5, hole at anchor r 0.3 (screw). Stud: on cock above hairspring outer end: hairspring at y=4.9, outer end at radius 2.6 from balance center at some angle; stud cylinder from cock bottom (5.5-0.25=5.25) down to 4.85 at that xz. Place stud at balance center + pol(2.6, 200°)? any.

Train bridge pivots: [thirdPos, fourthPos, escapePos, palletPos], radius 1.5, y=3.9, thickness 0.5, holes r 0.45 at each. Also maybe center? no (center wheel big). 

Wait: train bridge at 3.9 must clear escape wheel (3.3 + half thickness 0.075 → 3.38) ok, pallet fork at 3.3 ok, seconds hand at 4.35 above bridge top 4.15 ok, balance at 4.3 with rim radius 3.4 around (4.45,7.27): distance from bridge (covers up to pallet (7.4,2.17)) to balance center: sqrt(2.95²+5.1²)=5.9 > 3.4+1.5 ok.

Barrel bridge at y=-2.5 radius 4.6: includes center? barrel at (-4.14,0.73) radius 4.6 reaches x=0.46 — overlaps center arbor hole; fine add hole at center? barrel bridge hole at barrel center r 0.3.

Plate: pivots [centerPos, barrelPos, thirdPos, fourthPos, escapePos, palletPos, balancePos, new Vector2(-9.5,0.5)], radius 2.0, thickness 1.0, y=0, holes at each pivot r 0.25? plus stem hole. OK.

Main plate perlage material.

Now meshes creation with helpers:

function addMesh(geo, mat, name, x,y,z): mesh; castShadow/receiveShadow; scene.add; register for explode; return.

Groups: create group, add to scene, register; add children (not registered separately).

Explode registry: const explodeParts: {obj:Object3D, base:Vector3, disp:Vector3}[].

function registerExplode(obj){ const base=obj.position.clone(); const v=new THREE.Vector3(base.x-cx,0,base.z-cz); if(v.lengthSq()<1e-4) v.set(0.7,0,0.7); v.normalize(); const disp=v.multiplyScalar(9); disp.y = 1.2 + Math.max(0,base.y)*0.55; explodeParts.push({obj, base, disp}); }

applyExplode(f): for each: obj.position.copy(base).addScaledVector(disp, f).

Note: groups at y=0 with children high: disp.y uses base.y (0) → 1.2 lift. Fine.

Materials:

const stripesTex = makeStripes(); const perlageTex = makePerlpage();

makeStripes(): canvas 512; base fill '#caa14f'; draw diagonal stripes: for x bands width 64 with linear gradient light→dark; rotate? draw vertical bands then set texture.rotation? Just draw vertical bands (stripes) — on bridge they'll appear as straight bands; "Geneva stripes" are curved/straight overlapping; vertical bands fine. Add subtle noise. Return CanvasTexture wrapS/T repeat, repeat.set(0.15,0.15)? Extrude UVs equal shape coordinates (mm), so with repeat 1 texture spans 1 unit → 512px per mm, too fine. Set repeat.set(0.25,0.25) → one tile per 4mm → stripes ~1mm. Good.

makePerlpage(): canvas 512, base gold, draw grid of circles radius 30 spacing 22, each stroked arc gradient. repeat (0.5,0.5)? perlage circles ~2mm: tile 512px = 2mm → repeat 0.5 (1 tile per 2mm). ok.

Steel material no map.

Jewel material: MeshPhysicalMaterial color 0xd01840, metalness 0, roughness 0.05, transmission 0.6, thickness 0.4, ior 1.76, clearcoat 1, attenuationColor? keep simple. Note transmission needs transparent? Not necessarily; but with transmission, set `transparent: true`? Transmission works with opaque. Keep transparent false to avoid sorting issues? Use transmission 0.5, thickness 0.5.

Blue steel: color 0x24418c metalness 0.95 roughness 0.3.

Gold: 0xd9b566? For chatons: 0xe0b95c metal 1 rough 0.25.

Now screws: head cylinder r 0.45 h 0.25, slot box 0.8x0.06x0.12 on top, blued. Group? Make head mesh named screw_i, add slot child mesh screw_slot_i (child of head, so it moves with explode automatically). Good.

Crown: cylinder r1.7 h1.3 along x: quaternion. Plus small cone? keep cylinder + knurl skip.

Stem: cylinder r0.3 length 5 along x at (-8.4, 0, 0.7)? from x=-10.9 to -5.9: center -8.4 length 5. z = barrel z 0.729? Use z=0.7. y=0.

Setting lever: box 2.2x0.15x0.5 at (-6.2, 0.62, 1.8) slight rotation.

Click: box 1.6x0.2x0.5 at (-2.1, 1.0, -0.6) rotated; plus tiny cylinder pivot.

Ratchet wheel: gear teeth 48 mod 0.1 r 2.4 thickness 0.25 hub 0.3 crossings 0? give it crossings 4? ratchet wheels are solid with saw teeth; solid fine (hub hole). At y=0.9 in barrel group (barrel group at (barrelPos, 0)). Barrel group children: drum (mainspring_barrel) at y=-1.6, barrel_teeth at -1.6, mainspring at -1.6, arbor cylinder y from -2.5 to 1.1 (center -0.7, height 3.6) r 0.28, ratchet_wheel y 0.9, click? click separate top-level (not rotating).

Wait click should be near ratchet: ratchet at barrel xz radius 2.4; click at (-4.14+2.0, 1.05, 0.73+1.4)? place (-2.3,1.05,1.9).

Cannon pinion in center group: cylinder r 0.5 h 0.7 at y=4.5, with slot? fine.

Hour group at center: hour_wheel gear teeth 36 mod 0.1 r1.8 thickness 0.15 hub 0.7 at y=4.8; hour_hand at y=5.85.

Minute wheel group at (2.4, 0, -0.2)? Must not collide with center wheel (r4) — minute wheel at distance 2.4 from center is inside center wheel radius; place at (2.4,0,2.4)? distance 3.39 still < 4. Put minute wheel outside center wheel: distance 5.2 at angle 200°? But then not near cannon. Real minute wheel meshes cannon pinion (small) — distance ~ cannon r + minute pinion r ~ 0.5+0.4. So minute wheel close to center; it sits above center wheel (y=4.5 vs wheel 1.2) no collision. Place minute wheel at (1.6, 0, 0.9): distance 1.83 from center; gear r 0.9 (27 teeth? teeth 20 mod .1 r1). ok.

Hands: minute hand: group? child of center group: mesh minute_hand: box 0.25 x 0.08 x 7? Hand along z? Make along +x? Any: box (length 7 along x centered offset +2.5) + tail. Keep single box 6.5 long, 0.3 wide, 0.08 thick at y=6.1 offset x=+2 (so it extends from -1 to 5). Hour hand shorter 4.5 at y=5.85 in hour group. Seconds hand: box 5 long 0.12 wide at y=4.35 in fourth group offset 1.5. Blued.

Also add counterweight circle? skip.

Labels positions: above each part y+1.5.

Now the animation loop:

const clock = new THREE.Clock();
let explodeCur = 0, explodeTarget = 0, animating=false;
renderer.setAnimationLoop(()=>{ const dt = clock.getDelta(); const et = clock.elapsedTime; if(!watch.paused){ watch.step(Math.min(dt, 1/30)); } // explode animation
 if (explodeCur !== explodeTarget){ const dir = Math.sign(explodeTarget-explodeCur); explodeCur += dir*dt*1.5; if ((dir>0&&explodeCur>explodeTarget)||(dir<0&&explodeCur<explodeTarget)) explodeCur=explodeTarget; applyExplode(explodeCur); }
 const s = watch.state();
 // apply rotations
 ...
 controls.update();
 renderer.render(scene, camera);
 if(!ready){ready=true;(window as any).__ready=true;}
});

Apply rotations:
centerGroup.rotation.y = s.center;
hourGroup.rotation.y = s.hour;
minuteWheelGroup.rotation.y = -s.center*3;
barrelGroup.rotation.y = s.barrel;
thirdGroup.rotation.y = s.third;
fourthGroup.rotation.y = s.fourth;
escapeGroup.rotation.y = s.escape;
palletGroup.rotation.y = -PALLET_BASE + s.pallet;
balanceGroup.rotation.y = s.balance;
hairspring.rotation.y = s.balance*0.12;
const breathe = 1 + 0.05*Math.sin(2*Math.PI*2.5*s.t); hairspring.scale.set(breathe,1,breathe);
crown/stem maybe rotate with ... skip.

Keyboard: window.addEventListener('keydown', e=>{ if(e.key==='e'||e.key==='E') explodeTarget = explodeTarget>0.5?0:1; if(e.key==='p'||e.key==='P') watch.paused=!watch.paused; });

Button: document.createElement('button'), style, onclick toggles.

Explode function in watch: explode(f:number){ explodeCur = clamp; applyExplode; also set explodeTarget=explodeCur (so animation stops). }

But watch defined before applyExplode? define functions first.

state formula uses constants; note "third(t) = -fourth(t) * fourth.pinion / third.teeth" → fourth.pinion=10, third.teeth=75. Use TEETH constants.

Reset: watch.t=0. Also maybe reset explode? No.

state must compute from t each call — pure.

Also `watch.parts`: array of all part meshes with names. Collect parts array as we create meshes: helper `part(mesh)` pushes. Ensure unique names — I'll be careful.

Now write text label function:

function makeLabel(text:string): THREE.Sprite {
 const c=document.createElement('canvas'); c.width=512;c.height=128; const g=c.getContext('2d')!;
 g.fillStyle='rgba(0,0,0,0)'; g.clearRect...
 g.font='bold 56px sans-serif'; g.textAlign='center'; g.textBaseline='middle';
 g.shadowColor='rgba(0,0,0,0.9)'; g.shadowBlur=8;
 g.fillStyle='#ffffff'; g.fillText(text,256,64);
 const tex=new THREE.CanvasTexture(c); tex.colorSpace=THREE.SRGBColorSpace;
 const m=new THREE.SpriteMaterial({map:tex, transparent:true, depthTest:false});
 const s=new THREE.Sprite(m); s.scale.set(4.6,1.15,1); return s;
}

Add labels as children? Add to scene at positions (not registered for explode; or register? keep static, fine — maybe attach to scene and move with explode? leave static).

depthTest false so always visible.

Now geometry details:

makeMainspring: vertical ribbon spiral: r from 0.7 to 3.1, turns 7, y from -2.05 to -1.15 (height 0.9 inside drum at y=-1.6). segments 400. Build positions and indices.

function spiralRibbonVertical(r0,r1,turns,y0,y1,seg): geometry:
 positions: for i in 0..seg: t=i/seg; a=t*turns*2π; r=r0+(r1-r0)*t; x=r cos a, z=r sin a; push (x,y0,z),(x,y1,z). indices: for i in 0..seg-1: a=2i, b=2i+1, c=2i+2, d=2i+3: tris (a,b,c),(b,d,c). computeVertexNormals.

Hairspring flat: r 0.4→2.5, turns 6, width 0.09, at y=0 (mesh positioned y=4.9): for i: a, r; dir radial (cos a, sin a); but spiral ribbon: offset perpendicular to spiral tangent approximated by radial. points: p1 = ((r-w/2)cos a, 0,(r-w/2) sin a), p2 = ((r+w/2)cos a,0,...). strip. Fine.

Mainspring is inside barrel; barrel drum cup: LatheGeometry points: (0.0? ) Lathe rotates points (x,y) around y. Points: [(0.3,-0.7),(3.4,-0.7),(3.4,0.7)] gives bottom + wall (open top). Add lid? Barrel has lid with arbor hole: add points continuing: (3.4,0.7)→(0.3,0.7)? That closes top with hole radius 0.3: points [(0.3,-0.7),(3.5,-0.7),(3.5,0.7),(0.3,0.7)] wait lathe profile from bottom inner? Let's define profile: start (0.3,-0.65) bottom inner edge, (3.5,-0.65) bottom outer, (3.5,0.65) top outer, (3.35,0.65)? then lid inward: (0.35,0.65). So closed cup with arbor hole. LatheGeometry(points, 48). Material brass, side DoubleSide.

Barrel teeth ring: gear teeth 72 mod 0.1 → r 3.6 thickness 0.35 hub 3.3 (big hole so it's a ring around drum r3.5? teeth root r=3.49, hub 3.45?) rRoot=3.6-0.11=3.49; hub hole 3.4. Ring thin. Place at y=-1.6. Hmm hub 3.4 vs drum r 3.5: ring inside drum. Fine.

Actually simpler: barrel teeth gear with hub 3.4, crossings 0.

Ratchet wheel gear 48: r 2.4, hub 0.3, crossings 0 (solid). Steel.

Crown knurling skip.

Pallet fork: group at palletPos. Local +x toward balance (angle from pallet to balance = 120°, same as escape→pallet direction). Base rotation -deg(120). Children:
- beam: box(4.6, 0.16, 0.45) at (1.6, 0, 0) — extends from -0.7 to 3.9 toward balance.
- Actually fork should reach near balance (distance 5.9). Beam center 1.9 length 5 → from -0.6 to 4.4. ok.
- pallet stones: two boxes (0.55,0.22,0.3) at local (-0.5, 0, ±0.75), rotated y ±0.5. Material ruby. Names pallet_stone_entry/exit.
- fork horns: two boxes (0.5,0.16,0.14) at (4.4,0,±0.22).
- guard pin: tiny cylinder at (4.4,0,0)? skip or include.
- pallet staff: cylinder r 0.12 h 1.2 at (0,0,0) — include as part of fork? name "pallet_staff" (child of pallet group).
Balance roller jewel: in balance group: small cylinder r0.1 at (−0.9? ,3.5,0) offset toward pallet: direction from balance to pallet is 120+180=300°. Local coords: balance group base rotation 0; place roller jewel at local (cos(300°)*0.8, 3.55, sin(300°)*0.8). Fine.

Escape wheel: gear 15 teeth mod 0.1 → r 0.75, tip 0.84. teeth tiny! With camera ~20 units away, 0.8mm teeth barely visible. It's per spec. ok.

Wheel thickness: train wheels 0.12, pinions 0.35 (pinion taller), escape pinion 0.4.

Pinion leaves 8: rRoot = 0.4-0.11=0.29, hub 0.12.

Arbors: cylinders r 0.12 spanning from below plate to above bridge: center wheel arbor from -2.0? center arbor: from -0.9 (to reach barrel? barrel meshes center PINION at y=-1.6; center pinion long from -1.9 to -1.3 (leaves), then arbor continues up through wheel at 1.2 to 4.7. So center_pinion: gear 12 teeth at y=-1.6; also a small pinion at each pivot? Keep one long pinion mesh (gear 12, thickness 3.0 centered at 1.5? no). Simpler: center_pinion gear at y=-1.6 (thickness 0.6) + separate "center_pinion2"? Avoid; make center arbor cylinder from -1.9 to 4.7 (center 1.4, height 6.6, r 0.14). The gear at -1.6 is the meshing pinion. Good enough.

Third arbor: from 0.5? third pinion at 1.2 meshes center wheel at 1.2 ✓. Third wheel 1.9. Arbor from 0.55 to 4.15. Similarly fourth: pinion 1.9, wheel 2.6, arbor 0.55→4.15. Escape: pinion 2.6, wheel 3.3, arbor 0.55? escape arbor from 2.2? Make from 0.55 to 4.15 for all — but escape pinion at 2.6 means arbor passes through wheel positions fine.

Wheel userData: on wheel mesh: {teeth, pinion, radius, pinionRadius}. Also set on group maybe. I'll set on the wheel mesh and also on group (same values).

center_wheel userData {teeth:80, pinion:12, radius:4, pinionRadius:0.6}. third {75,10,3.75,0.5}, fourth {80,10,4,0.5}, escape {15,8,0.75,0.4}. barrel maybe {72,?,3.6,?} not required.

Check mesh distances: center-third: 4+0.5=4.5 ✓ (we used 4.5). third-fourth: 3.75+0.5=4.25 ✓. fourth-escape: 4+0.4=4.4 ✓. barrel-center pinion: 3.6+0.6=4.2 ✓.

Now labels: also name tags via sprite; fine.

Engraving text plane: "UNITAS 6497-1 · 17 JEWELS · SWISS MADE" on train bridge. Train bridge direction θ30.6°, midpoint of third-escape ≈ (5.475,-1.992). Plane 11x1.4 at y=4.16, rotation order YXZ, y=-θ, x=-π/2. Text canvas 2048x160.

Also maybe engrave on balance cock? one is enough.

Perlage on plate, stripes on bridges & cock.

Bevels: "polished bevels on bridges" — approximate with clearcoat and slightly different material? Skip geometry bevels; maybe mention via envmap. Could add bevelEnabled true on extrude with small bevel — ExtrudeGeometry bevel would bevel the whole outline, nice! Use bevelEnabled:true, bevelThickness:0.04, bevelSize:0.04, bevelSegments:2 for bridges. That gives chamfered edges. But then thickness extends; account: total depth = thickness + 2*bevelThickness. Fine, minor. Use for bridges and plate.

Note: with bevel, y range becomes [-bevelThickness, thickness+bevelThickness] after translate -thickness/2? Extrude with bevel: z from -bevelThickness to depth+bevelThickness. Center approx. Fine.

Shadows: enable castShadow on meshes; plate receiveShadow.

Performance: many meshes fine.

Now write the final code. Also `(window as any).__watch = watch;` with parts array.

Also ensure `state()` returns fresh object each call.

Double-check pallet sign: k even → +0.2.

Potential issue: Math.floor(5*t) for large t fine.

DOM button styling minimal.

Let me now also double check RoomEnvironment import path & constructor. In three r160+: `new RoomEnvironment()` (renderer param removed in r162? It was `RoomEnvironment(renderer)`? Historically constructor took no args; some versions accepted renderer optionally). No-arg works across versions.

PMREMGenerator: `const pmrem = new THREE.PMREMGenerator(renderer); scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;`

Now, writing hull:

function convexHull(pts: THREE.Vector2[]): THREE.Vector2[] {
  const p = pts.slice().sort((a,b)=> a.x===b.x ? a.y-b.y : a.x-b.x);
  const cross=(o,a,b)=> (a.x-o.x)*(b.y-o.y)-(a.y-o.y)*(b.x-o.x);
  const lower: THREE.Vector2[]=[]; for(const q of p){ while(lower.length>=2 && cross(lower[lower.length-2],lower[lower.length-1],q)<=0) lower.pop(); lower.push(q);}
  const upper:THREE.Vector2[]=[]; for(let i=p.length-1;i>=0;i--){const q=p[i]; while(upper.length>=2 && cross(upper[upper.length-2],upper[upper.length-1],q)<=0) upper.pop(); upper.push(q);}
  upper.pop(); lower.pop(); return lower.concat(upper);
}

Shape from hull: shape.moveTo(h[0].x, h[0].y); lineTo rest; closePath. Winding: hull returns CCW? monotone chain with cross<=0 pop gives CCW hull. Shape fine either way mostly.

bridgeGeometry(pivots, radius, y, thickness, holes): 

function makeBridge(name, pivots, radius, y, thickness, mat, holeSpecs): THREE.Mesh {
  const pts:THREE.Vector2[]=[];
  for(const pv of pivots){ for(let i=0;i<24;i++){const a=i/24*Math.PI*2; pts.push(new THREE.Vector2(pv.x+radius*Math.cos(a), -(pv.y+radius*Math.sin(a)))); } }
  const h=convexHull(pts);
  const shape=new THREE.Shape(); shape.moveTo(h[0].x,h[0].y); for(let i=1;i<h.length;i++) shape.lineTo(h[i].x,h[i].y); shape.closePath();
  for(const hs of holeSpecs){ const p=new THREE.Path(); p.absarc(hs.p.x, -hs.p.y, hs.r, 0, Math.PI*2, true); shape.holes.push(p); }
  const geo=new THREE.ExtrudeGeometry(shape,{depth:thickness, bevelEnabled:true, bevelThickness:0.05, bevelSize:0.05, bevelSegments:2});
  geo.rotateX(-Math.PI/2); geo.translate(0,-thickness/2,0);
  const m=new THREE.Mesh(geo,mat); m.name=name; m.position.y=y; ...
}

Hole arc direction: for holes, opposite winding recommended; absarc with clockwise=true param. Fine.

Plate with perlage.

Now screws list positions: 
screw_1 (-6.5, 0.56, -3.0)? place on plate top near edge; let's pick plausible: on train bridge: (3.0,4.2,−3.6)? bridge covers third(2.25,-3.9) radius1.5 → screw at (2.25+? ) place screw on bridge near third: (1.2, 4.2, -3.2)? Must be on bridge: bridge hull around pivots radius 1.5; point (1.4,4.2,-3.4) distance to third (2.25,-3.9): sqrt(0.85²+0.5²)=0.98 <1.5 ✓.
screw_2 near escape: (9.6,4.2,0.6)? distance to escape (8.7,-0.087): sqrt(0.9²+0.69²)=1.13 ✓.
screw_3 near pallet end of bridge: (6.6,4.2,3.0)? distance to pallet (7.4,2.165): sqrt(0.8²+0.835²)=1.15 ✓.
screw_4 on balance cock: anchor (7.05,8.77) → screw at anchor y=5.8.
screw_5, screw_6 on barrel bridge below: (-4.14±3, -2.75, 0.73±3)? barrel bridge radius 4.6 at y=-2.5 top -2.25: screws at (-6.5,-2.3,2.5) and (-1.8,-2.3,-1.8): distances from barrel center: sqrt(2.36²+1.77²)=2.95 ✓; sqrt(2.34²+2.53²)=3.45 ✓.
screw_7 plate edge (-9,0.56,0.5)? near crown ✓ (plate covers). screw_8 plate edge (0,0.56,-5.2)? distance to third (2.25,-3.9): sqrt(2.25²+1.3²)=2.6 >2.0 plate radius → off plate. Choose (-2,0.56,-4.5)? distance to third sqrt(4.25²+0.6²)=4.3 off. Plate is hull radius 2 around pivots; near third extends to z=-5.9 at x=2.25. Choose (2.25,0.56,-5.4): distance to third 1.5 ✓ but that's under bridge? bridge at 3.9, plate screw at 0.56 visible from side. ok.

Screw y: head sits on surface: head height 0.22, center at surface+0.11.

Now jewels & chatons:

const jewelDefs: {p:[x,y,z]}[] as enumerated. Create mesh jewel_i: cylinder r 0.32 h 0.14 ruby. Chaton for plate jewels: torus r 0.45 tube 0.09 gold at same y. Only for first 6 + setting lever/click jewels maybe. Chatons named chaton_1...

Count jewels 17 exactly: list:
1 center plate (0,0.57,0)
2 third plate (2.25,0.57,-3.897)
3 fourth plate (6.5,0.57,-3.897)
4 escape plate (8.7,0.57,-0.087)
5 barrel plate (-4.136,0.57,0.729)
6 minute wheel plate (1.6,0.57,0.9)
7 pallet bridge-top (7.4,4.21,2.165)
8 third bridge-top (2.25,4.21,-3.897)
9 fourth bridge-top (6.5,4.21,-3.897)
10 escape bridge-top (8.7,4.21,-0.087)
11 center bridge-top (0,4.21,0)
12 balance cock-top (4.45,5.81,7.274)
13 balance lower (4.45,3.05,7.274)
14 cannon top (0,5.0,0) — cannon pinion top y=4.5+0.35=4.85 → jewel at 4.92.
15 hour (0,4.95? ) conflict with 14. Change 14 to "cannon jewel at (0,0,5.3)"? Hmm cannon pinion height 0.7 center 4.5 top 4.85. jewel_14 at (0, 4.93, 0). hour wheel at 4.8 center with hole; hour jewel skip.
15 ratchet jewel on barrel bridge bottom: (-4.136,-2.27,0.729)? barrel bridge top at -2.5+0.25+bevel=-2.2; jewel center -2.13. ok.
16 click pivot: (-2.3,1.05,1.9)→ jewel small at plate? place at (-2.3,0.57,1.9).
17 setting lever pivot: (-6.2,0.57,1.8).

14 conflicts? 11 at (0,4.21,0) and 14 at (0,4.93,0) fine.

Chatons on plate jewels 1-6: torus at same xz, y 0.57.

Screws done.

Now hands in groups:
- fourth group: seconds_hand box(4.6,0.06,0.14) at (1.6,4.35,0) blued.
- center group: minute_hand box(6.8,0.08,0.24) at (2.2,6.1,0) blued; counterweight cylinder at (-1.2,6.1,0) r0.5? include mesh "minute_hand_weight"? optional; skip.
- hour group: hour_hand box(4.2,0.08,0.3) at (1.4,5.85,0).

Balance cock at y=5.5 thickness 0.5 → top 5.75(+bevel). Hour hand at 5.85 just above — collides visually with cock? hour hand at center (0,0) radius extends to 3.5; cock covers balance area far away. fine.

Hairspring at 4.9, balance at 4.3, cock 5.5: stud from cock down at hairspring outer end: stud cylinder r0.15 h0.6 at (balance + pol(2.5, angle)) y=5.15. Choose angle 210°: pos (4.45+2.5cos210, 7.274+2.5 sin210) = (4.45-2.165, 7.274-1.25)=(2.285,6.024). Hairspring outer end should be at same angle: our hairspring spiral ends at angle turns*2π mod 2π; set spiral so end at 210°? just place stud at hairspring end approximately — visual. Fine.

Now crown position: stem along x at z=0.7? But barrel bridge etc. Crown at (-11.6, 0, 0.7). Plate extends to pivot (-9.5,0.5) radius 2 → covers to -11.5 ✓.

Setting lever near stem: (-7.5,0.6,1.6) box.

Click: near ratchet: ratchet center (-4.136,0.729) r 2.4; click at (-2.6,0.95,2.6)? distance from ratchet center sqrt(1.54²+1.87²)=2.42 edge ✓. Click box(1.5,0.18,0.45) rotated y ~ -0.7, y=0.95.

Labels: position list.

Now camera & controls.

Also `renderer.shadowMap.enabled=true; renderer.shadowMap.type=THREE.PCFSoftShadowMap;`

Key light: castShadow; shadow.camera left/right/top/bottom ±16; near 1 far 60; bias -0.0005; mapSize 2048.

Set position (14,26,12), target default (0,0,0) → add target to scene at (0,0,1)? just leave (0,0,0).

Now the code. Also must ensure `parts` unique names: I'll list carefully.

Meshes list with names:
- main_plate
- barrel_bridge, train_bridge, balance_cock
- bridge_text (plane; name "bridge_engraving")
- mainspring_barrel, barrel_teeth, mainspring, arbor, ratchet_wheel
- click
- center_wheel, center_pinion, center_arbor
- third_wheel, third_pinion, third_arbor
- fourth_wheel, fourth_pinion, fourth_arbor
- escape_wheel, escape_pinion, escape_arbor
- pallet_fork, pallet_staff, pallet_stone_entry, pallet_stone_exit
- balance_wheel, balance_staff, roller_jewel, balance_screw_1..4, balance_hub? (add balance_hub cylinder) 
- hairspring, hairspring_collet, stud
- cannon_pinion, minute_wheel, minute_pinion, hour_wheel
- minute_hand, hour_hand, seconds_hand
- crown, stem, setting_lever
- jewel_1..17, chaton_1..6, screw_1..8, screw_slot_1..8

Total: 4+1+5+1+3*4+4+ (1+1+1+1+4+1+1+1... let's not count; > 40 easily (~75).

parts array: push all these meshes.

userData on wheels: also set on group? I'll set on wheel mesh and on its group: centerGroup.userData = {...}. Fine (group not in parts).

Now, one nuance: "Each wheel drives the PINION of the next one" — visually center wheel (y1.2) meshes third pinion (y1.2) ✓; third wheel (1.9) meshes fourth pinion (1.9) ✓; fourth (2.6) meshes escape pinion (2.6) ✓; barrel teeth (-1.6) mesh center pinion (-1.6) ✓. 

Balance/pallet geometry: escape wheel at 3.3, pallet stones at y 3.3 ✓.

Now writing final. Also add a ground? No, dark background only. Maybe a subtle dark disc under? skip.

Explode note: groups' positions base (x,0,z). disp radial from movement center C. Compute C = average of pivots: let me approximate in code.

Edge case: explode(0) must give exact distances — yes since base positions are exact.

Also "explode applies at once" — our applyExplode sets positions directly. Good.

Write the code now. Also handle resize.

One more: `watch.state()` angles not wrapped — fine.

Also expose `(window as any).__watch.parts` etc.

Potential strict issue: `document.body` fine.

CanvasTexture: `new THREE.CanvasTexture(canvas)`.

Let me write makeStripes:

function makeStripesTexture(): THREE.CanvasTexture {
  const c=document.createElement('canvas'); c.width=c.height=512; const g=c.getContext('2d')!;
  g.fillStyle='#c9a04f'; g.fillRect(0,0,512,512);
  const w=86;
  for(let i=-1;i<7;i++){
    const x=i*w;
    const gr=g.createLinearGradient(x,0,x+w,0);
    gr.addColorStop(0,'rgba(255,235,180,0.55)');
    gr.addColorStop(0.5,'rgba(120,85,30,0.0)');
    gr.addColorStop(1,'rgba(90,60,15,0.45)');
    g.fillStyle=gr; g.fillRect(x,0,w,512);
    g.strokeStyle='rgba(80,55,15,0.6)'; g.beginPath(); g.moveTo(x,0); g.lineTo(x,512); g.stroke();
  }
  // subtle diagonal sheen
  ...
  const t=new THREE.CanvasTexture(c); t.wrapS=t.wrapT=THREE.RepeatWrapping; t.colorSpace=THREE.SRGBColorSpace; t.repeat.set(0.22,0.22); return t;
}

Perlage:

function makePerlageTexture(){ base '#c7a052'; draw circles grid: for y step 26, x step 26 offset: stroke circle radius 16 with gradient... Use:
 for(let row=0; row<22; row++) for(let col=0; col<22; col++){ const x=col*24+(row%2)*12, y=row*24; const g2=radial gradient center (x,y) r 2→18: 'rgba(255,240,200,0.5)'→'rgba(60,40,10,0.25)'; g.fillStyle=g2; g.beginPath(); g.arc(x,y,18,0,2π); g.fill(); }
 repeat 0.5.

Text texture:

function makeTextTexture(text){ canvas 2048x160; transparent; font '700 92px Georgia, serif'; fillStyle '#3a2c10'; textAlign center; fillText(text,1024,110); }

Now code assembly. I'll write it out.

Also note: for ExtrudeGeometry UV of plate/bridges — map repeat uses shape coords; good.

For MeshPhysicalMaterial with map + metalness 0.9: map acts as base color multiplied. ok.

Jewel transmission: renderer needs nothing special.

Let me also set `scene.environmentIntensity`? not needed.

Camera: PerspectiveCamera(38, aspect, 0.1, 300). position.set(1.5, 17, 17). controls.target.set(0.5, 1.2, 1.5).

Check fit: distance ~24.6; visible height 2*24.6*tan19°=16.9; movement z extent -6..10 =16 → fits with margin; x extent -12..10 = 22 → width = 16.9*aspect(1.78)=30 ✓.

Lights: key DirectionalLight(0xffffff, 2.2) pos (14,26,12); fill (0xbfd4ff, 0.5) pos (-16,10,-8); rim (0xfff0dd, 1.4) pos (-4, 8, -20); hemisphere (0x334, 0x110, 0.3)? Use AmbientLight 0x223 low? env provides ambient. Add small ambient 0.15.

Now final code writing. Also careful: `const s = watch.state();` each frame.

Also crown maybe rotate slowly? skip.

Minute wheel rotation: -s.center * 6? whatever.

Let me write the whole file.

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

/* ============ tunables ============ */
const MOD = 0.1;
const T = { barrel:72, center:80, cp:12, third:75, tp:10, fourth:80, fp:10, escape:15, ep:8 };
const R = (teeth:number)=> MOD*teeth/2;

const deg = (d:number)=> d*Math.PI/180;
const pol = (d:number, a:number)=> new THREE.Vector2(d*Math.cos(deg(a)), d*Math.sin(deg(a)));

const centerPos = new THREE.Vector2(0,0);
const barrelPos = pol(4.2,170);
const thirdPos  = centerPos.clone().add(pol(4.5,-60));
const fourthPos = thirdPos.clone().add(pol(4.25,0));
const escapePos = fourthPos.clone().add(pol(4.4,60));
const palletPos = escapePos.clone().add(pol(2.6,120));
const balancePos= escapePos.clone().add(pol(8.5,120));
```

Wait: pol returns Vector2 where y is z. barrel distance: barrel radius + center pinion radius = 3.6+0.6=4.2 ✓.

Pallet base angle: direction escape→balance is 120°, so fork local +x toward balance requires group rotation.y = -deg(120).

Now scene setup, textures, materials, geometry helpers, build functions, labels, watch API, loop.

Given size, write carefully.

Gear function:

function gearGeometry(teeth:number, mod:number, thickness:number, hub:number, crossings:number): THREE.BufferGeometry {
  const r = mod*teeth/2;
  const rTip = r + mod*0.85;
  const rRoot = Math.max(r - mod*1.05, hub+0.15);
  const ap = (Math.PI*2)/teeth;
  const pts:THREE.Vector2[] = [];
  for(let i=0;i<teeth;i++){
    const c = i*ap;
    pts.push(pol(rRoot, c*180/Math.PI - teeth*0? ...
```

Hmm pol takes degrees; easier use local polar2: const pv=(rad:number,a:number)=>new THREE.Vector2(rad*Math.cos(a), rad*Math.sin(a));

Continue:
    pts.push(pv(rRoot, c-ap*0.5), pv(rRoot, c-ap*0.22), pv(rTip, c-ap*0.10), pv(rTip, c+ap*0.10), pv(rRoot, c+ap*0.22));
  }
  const shape=new THREE.Shape(); shape.setFromPoints(pts);
  const hole=new THREE.Path(); hole.absarc(0,0,hub,0,Math.PI*2,true); shape.holes.push(hole);
  if(crossings>0){
    const r1=hub+0.25, r2=rRoot-0.3;
    if(r2>r1+0.2){
      const step=(Math.PI*2)/crossings; const sw=0.16; // spoke half-width rad
      for(let i=0;i<crossings;i++){
        const a0=i*step+sw, a1=(i+1)*step-sw;
        const p=new THREE.Path();
        p.absarc(0,0,r2,a0,a1,false);
        p.absarc(0,0,r1,a1,a0,true);
        p.closePath();
        shape.holes.push(p);
      }
    }
  }
  const geo=new THREE.ExtrudeGeometry(shape,{depth:thickness,bevelEnabled:false,curveSegments:6});
  geo.rotateX(-Math.PI/2);
  geo.translate(0,-thickness/2,0);
  return geo;
}

curveSegments 6 for arcs ok.

Spiral functions as planned.

Balance wheel: torus (radius 3.3, tube 0.22, 12, 48) rotateX(π/2) so it lies flat? TorusGeometry lies in xy plane with axis z; rotate x by π/2 → axis y. geometry.rotateX(Math.PI/2). Then mesh at y=4.3.

Crossings: two boxes (6.4,0.14,0.3) crossing at center (rotate second by π/2). Hub cylinder r0.3 h0.3. Staff r0.12 from 3.0 to 4.55.

Balance screws: 4 cylinders r0.16 h0.3 radial at rim angles 45,135,225,315, at y=4.3. quaternion from (0,1,0) to radial dir.

Roller: small cylinder r0.35 h0.12 at y=3.45 (local offset 0), roller jewel at radius 0.7 direction 300°: position (0.7cos300, 3.45, 0.7 sin300) cylinder r0.09 h0.25.

Wait balance group base rotation 0; but pallet direction: from balance to pallet: pallet at (7.4,2.165), balance (4.45,7.274): delta (2.95,-5.109) angle = atan2(-5.109,2.95) ≈ -60°. So roller jewel toward -60°: (0.7cos(-60),3.45,0.7 sin(-60)) = (0.35, 3.45, -0.606). Good; use that.

Hairspring at balance xz.

Now groups:

function axisGroup(name, x, z): THREE.Group { const g=new THREE.Group(); g.name=name; g.position.set(x,0,z); scene.add(g); registerExplode(g); return g; }

barrelGroup children:
- drum: lathe, y=-1.6, name mainspring_barrel, brass mat, DoubleSide.
- barrel_teeth: gearGeometry(72,MOD,0.35,3.35,0) at y=-1.6, brass.
- mainspring: spiral ribbon vertical r 0.8→3.1 turns 7 y -2.05..-1.15, steel darker, y offset 0 (geometry absolute y). Actually spiralRibbonVertical takes y0,y1 absolute; mesh at (0,0,0) local → world y as given. Set mesh position y=0 and geometry built with absolute y values (-2.05..-1.15). ok.
- arbor: cylinder r0.28 from -2.5 to 1.05: height 3.55 center -0.725. steel.
- ratchet_wheel: gear 48 solid thickness 0.22 hub 0.3 at y=0.95, steel.

centerGroup (0,0):
- center_pinion: gear(12) thickness 0.6 at y=-1.6 steel.
- center_arbor: cylinder r0.14 from -1.9 to 4.75: height 6.65 center 1.425.
- center_wheel: gear(80,0.12,0.35,4) y=1.2 steel (gilded? steel). userData set.
- cannon_pinion: cylinder r0.5 h0.7 at y=4.5, steel, + slot? skip.
- minute_hand: box at y=6.1 blued.

hourGroup (0,0): hour_wheel gear(36, 0.14, 0.8, 0) y=4.8 brass; hour_hand y=5.85.

Wait hour wheel radius 1.8 with hole 0.8; cannon pinion r0.5 at 4.5; hour wheel above at 4.8 ✓.

minute wheel group at (1.7,0,0.9): minute_wheel gear(20,0.12,0) y=4.5? minute wheel meshes cannon pinion (r0.5) → distance 0.5 + r(1.0)=1.5; our distance sqrt(1.7²+0.9²)=1.92 — close enough. minute_pinion gear(10,0.5,0) below y=4.1. brass/steel.

thirdGroup (2.25,-3.897): third_pinion gear(10,0.35,0.12) y=1.2; third_arbor cylinder 0.55..4.15 (h3.6 c2.35); third_wheel gear(75,0.12,0.35,4) y=1.9.
fourthGroup (6.5,-3.897): fourth_pinion gear(10) y=1.9; fourth_wheel gear(80) y=2.6; arbor; seconds_hand y=4.35.
escapeGroup (8.7,-0.087): escape_pinion gear(8,0.4,0.1) y=2.6; escape_wheel gear(15,0.1,0.08) y=3.3; arbor 0.55..4.15.

Escape wheel tiny (r0.84 tip) — thickness 0.08.

palletGroup at palletPos rotation -deg(120): children as above at y=3.3.

balanceGroup at balancePos: children at y levels.

hairspring mesh at (balancePos.x, 4.9, balancePos.y) top-level; collet cylinder r0.25 h0.15 at same y child? separate mesh hairspring_collet.

cock: bridge mesh pivots [balancePos, anchor], anchor=balancePos+pol(3.2,30). radius 1.7, y=5.5, holes: balance r0.45, anchor r0.3. stripes mat.
stud: cylinder r0.16 h0.7 at (2.285, 5.1, 6.024)? compute: balancePos + pol(2.5, 210): (4.45-2.165, 7.274-1.25)=(2.285,6.024). y from 4.8 to 5.5 center 5.15. steel.

Wait cock is above hairspring (4.9) at 5.5 ✓ stud connects cock to hairspring outer end ✓.

train_bridge: pivots [thirdPos, fourthPos, escapePos, palletPos], radius 1.5, y=3.9, thickness 0.45, holes at each r0.4.
barrel_bridge: pivots [barrelPos], radius 4.6, y=-2.5, thickness 0.5, holes: barrel arbor r0.35.

Hmm barrel bridge radius 4.6 around barrel extends toward center under plate; fine.

main_plate: pivots [center, barrel, third, fourth, escape, pallet, balance, (-9.5,0.5)], radius 2.1, y=0, thickness 1.0, holes: none (or pivot holes r0.2 each). Add pivot holes r0.22 for each except (-9.5,0.5).

Check plate covers everything: balance radius 3.4 around balancePos; plate circle radius 2.1 at balancePos → balance rim overhangs plate edge slightly; acceptable (real balance overhangs). ok.

Text engraving plane above train bridge at y=4.14, position midpoint of third&escape: ((2.25+8.7)/2, -3.897+-0.087 /2 )=(5.475,-1.992). size 10x1.2? Bridge width 3 (radius 1.5) — text height 1.2 fits. θ=atan2(escape.z-third.z, escape.x-third.x)=atan2(3.81,6.45)=30.58°.

Screws as described.

Crown: cylinder r1.7 h1.4 axis x at (-12.0,0,0.7)? plate extends to -11.6; crown at -12.3. stem cylinder r0.3 length 4.5 axis x center (-9.6,0,0.7)? stem from -11.85 to -7.35. Hmm crown should attach to stem end: crown center x=-12.2 (h1.4 → -12.9..-11.5), stem from -11.5 to -7.0 center -9.25 length 4.5.

setting_lever: box(2.4,0.16,0.5) at (-7.0,0.62,1.9), rotation.y 0.5.

click: box(1.6,0.2,0.5) at (-2.5,0.95,2.6) rotation.y -0.8.

Labels: create for list with positions:
['main_plate',(-9,1.6,3)], ['mainspring_barrel',(-4.14,3.0,0.73)]? barrel is below plate; label above at y=-? put at y=1.8. Let's just place labels at sensible spots:
- mainspring_barrel: (-4.14, -3.4, 0.73)? below bridge; better above: y=2.2 near barrel. It'll overlap ratchet label. fine.
- ratchet_wheel: (-4.14, 2.0, 0.73)
- center_wheel: (0, 2.6, 0)
- third_wheel: (2.25, 2.9, -3.9)
- fourth_wheel: (6.5, 2.9, -3.9)
- escape_wheel: (8.7, 4.6, -0.09)
- pallet_fork: (7.4, 4.6, 2.17)
- balance_wheel: (4.45, 5.0, 7.27)
- hairspring: (2.3, 5.6, 6.0)
- balance_cock: (7.0, 6.4, 8.8)
- cannon_pinion: (0, 5.6, 0)? conflicts hour hand. y=5.4.
- hour_wheel: (-1.8, 5.4, 0)?
- minute_wheel: (1.7, 5.2, 0.9)
- crown: (-12.2, 2.0, 0.7)
- train_bridge: (5.5, 4.8, -2.0)
- mainspring_barrel: (-6.5, 2.0, 2.5)

Labels at 4.6 might overlap bridge; fine.

Now watch API & loop.

Also ensure `paused` toggles rendering? "when true, the render loop must not call step(); it keeps rendering." ✓.

Also maybe expose watch.explode with clamp.

Let me also make sure `state()` uses exact formulas:

balance = 1.2π sin(2π·2.5 t)
pallet = 0.2 * (k even ? 1 : -1)
escape = -k * 2π/30
fourth = 2π τ /60
third = -fourth * 10/75
center = 2π τ/3600
barrel = -center * 12/72
second=fourth, minute=center, hour=minute/12.

Return {t, balance, pallet, escape, fourth, third, center, barrel, second, minute, hour}.

Now write out. Also the DOM button.

One more consideration: `registerExplode` for scene-level meshes like plate (position (0,0,0)): dir fallback (0.7,0,0.7) normalized, disp 9 radial + y 1.2. Plate lifts up 1.2 — okay but plate would collide with wheels? They also move. Fine.

For screws/jewels base y>0 → lift more.

Write `applyExplode`.

Also initial: explodeCur=0, applyExplode(0) not needed.

Edge: `explode` key animation speed 1.2 per second.

Now let me also double check torus rotation for balance rim: TorusGeometry default in xy-plane; rotateX(π/2) → xz-plane? Rotating about x by 90°: (x,y,z)→(x, -z, y)? Points (cos,sin,0)*R → (cosR, 0, sinR)*R. Yes lies in xz. ✓.

Cylinder quaternion for crown/stem: q.setFromUnitVectors(up, (1,0,0)).

For balance screws radial: dir=(cos a,0,sin a).

Now write the final answer code. Aim for completeness & correctness.

Also `(window as any).__watch = watch;` — define watch object with properties.

Let me write:

interface WatchAPI { t:number; paused:boolean; parts:THREE.Object3D[]; reset():void; step(dt:number):void; state():WatchState; explode(f:number):void; }

Use `as any` casts minimal.

Potential strict error: unused variable warnings aren't errors in tsc (noUnusedLocals off by default; but `tsc --strict` doesn't include noUnusedLocals). Fine, but keep clean anyway.

ExtrudeGeometry types: options {depth, bevelEnabled, ...} ok.

shape.setFromPoints(pts) exists ✓.

Path.absarc(aX,aY,aRadius,aStartAngle,aEndAngle,clockwise) ✓.

LatheGeometry(points: Vector2[], segments) ✓.

Now, spiral ribbon geometry builder:

function verticalSpiralRibbon(r0,r1,turns,y0,y1,seg): THREE.BufferGeometry {
 const pos:number[]=[]; const idx:number[]=[];
 for(let i=0;i<=seg;i++){ const t=i/seg; const a=t*turns*Math.PI*2; const r=r0+(r1-r0)*t; const x=r*Math.cos(a), z=r*Math.sin(a); pos.push(x,y0,z, x,y1,z); }
 for(let i=0;i<seg;i++){ const a=i*2; idx.push(a,a+1,a+2, a+1,a+3,a+2); }
 const g=new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos,3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}

flatSpiralRibbon similar with y const and radial offsets:

for i: t, a, r; const w2=width/2; x1=(r-w2)cos, z1=(r-w2)sin, x2=(r+w2)... push (x1,y,z1, x2,y,z2).

Mainspring mat: steel darker 0x9aa0a8.

Now the jewels with chatons:

const jewelSpots: [number,number,number][] = [...17 entries...];
jewelSpots.forEach((p,i)=>{ const m=new THREE.Mesh(jewelGeo, matRuby); m.name='jewel_'+(i+1); m.position.set(...p); scene.add(m); parts.push(m); registerExplode(m); if(i<6){ const ch=new THREE.Mesh(new THREE.TorusGeometry(0.45,0.09,10,24).rotateX(Math.PI/2)? — TorusGeometry rotateX returns geometry; do const cg=new THREE.TorusGeometry(0.45,0.09,10,24); cg.rotateX(Math.PI/2); const c=new THREE.Mesh(cg,matGold); c.name='chaton_'+(i+1); c.position.set(p[0],p[1]-0.02,p[2]); ...}});

jewelGeo = CylinderGeometry(0.32,0.32,0.14,20) shared.

Screws:

const screwSpots: [x,y,z][] 8 entries; each: head cylinder r0.42 h0.22 + slot box(0.7,0.05,0.1) child at y=0.11. name screw_i, slot child name screw_slot_i; add slot as child of head mesh; push head to parts (slot maybe too, but name unique anyway). Push both? parts count grows; fine push head only... push both for count. Push head and slot both.

Screw positions (final):
1 (1.4, 4.22, -3.4) train bridge (top 3.9+0.225+bevel≈4.17 → head center 4.28? place y=4.25)
Let me set bridge top = y + thickness/2 + bevel(0.05) = 3.9+0.225+0.05=4.175. Screws head center = 4.175+0.11=4.285. Use 4.29.
2 (9.6,4.29,0.6)
3 (6.6,4.29,3.0)
4 cock anchor (7.05,6.06,8.77)? cock top=5.5+0.25+0.05=5.8; head center 5.91.
5 (-6.5,-2.14,2.5) barrel bridge top=-2.5+0.25+0.05=-2.2; head center -2.09.
6 (-1.8,-2.09,-1.8)
7 (-9.5,0.66,0.5) plate top 0.55; head 0.66.
8 (2.25,0.66,-5.4)

Check screw8 within plate: distance to third pivot (2.25,-3.897) = 1.5 < 2.1 ✓.

Screw 4 anchor: anchor=balancePos+pol(3.2,30) = (4.45+2.771, 7.274+1.6)=(7.221,8.874). Use (7.22, 5.91, 8.87).

Jewels final list (x,y,z):
1 (0,0.62,0) plate top 0.55+bevel? plate thickness 1.0 bevel .05 → top 0.55. jewel center 0.55+0.07=0.62.
2 (2.25,0.62,-3.897)
3 (6.5,0.62,-3.897)
4 (8.7,0.62,-0.087)
5 (-4.136,0.62,0.729)
6 (1.7,0.62,0.9)
7 (7.4,4.245,2.165) bridge top 4.175+0.07
8 (2.25,4.245,-3.897)
9 (6.5,4.245,-3.897)
10 (8.7,4.245,-0.087)
11 (0,4.245,0)
12 (4.45,5.87,7.274) cock top 5.8+0.07
13 (4.45,3.05,7.274)
14 (0,4.92,0) cannon top (4.5+0.35=4.85) +0.07
15 (-4.136,-2.13,0.729)
16 (-2.5,0.62,2.6) click pivot on plate
17 (-7.0,0.62,1.9) setting lever

Good, 17.

Wait jewel 5 at barrel arbor passes through plate at y0.55 — arbor r0.28 vs jewel r0.32 ok.

Now label sprites: not in parts (or could be; keep out).

Loop applies rotations.

Also rotate crown/stem? skip.

I think ready to write. Length ~600-700 lines. Ensure no syntax errors.

One concern: `registerExplode` for meshes whose position is set — all parts have position set directly. Groups too. Children of groups don't register.

But labels: skip registration.

Let me write the code now, being careful.

Also: `const up = new THREE.Vector3(0,1,0);`

For crown quaternion: mesh.quaternion.setFromUnitVectors(up, new THREE.Vector3(1,0,0)).

For stem same.

Also plate geometry: pivots array includes Vector2s; holes: for each pivot except last, hole r0.22 at (p.x, -p.y).

Bridge hole param uses Vector2 p; hole absarc(p.x, -p.y, r).

Now, train bridge covers pallet pivot at (7.4,2.165); escape at (8.7,-0.087); fine.

Explode center C: compute average of pivots: x: (0-4.136+2.25+6.5+8.7+7.4+4.45)/7 = 25.164/7=3.595; z: (0+0.729-3.897-3.897-0.087+2.165+7.274)/7=2.287/7=0.327. C=(3.6,0.33). Center wheel at origin: dir=(0-3.6,0-0.33)→ points -x. ok.

disp magnitude 9; y lift 1.2+max(0,base.y)*0.55.

For plate base (0,0,0): dir from C = (-3.6,-0.33) normalized ≈ (-0.995,-0.09) *9 → (-8.96,·,-0.82), y 1.2. ok.

Now finalize code. Also add `renderer.setClearColor`? scene.background color.

Write answer.

One more check: ExtrudeGeometry `curveSegments` affects absarc holes resolution; 6 segments per circle might look chunky for plate holes but fine; set 12.

For gear shape with many teeth, shape from points — no curves, fine.

Balance torus segments (16, 64).

Also set `matSteel` etc with envMapIntensity 1.2.

Jewels: transmission requires `transparent:false`? Actually MeshPhysicalMaterial transmission works in opaque pass. Keep.

Also add `depthWrite` default fine.

Write it.

Also the button: 
const btn=document.createElement('button'); btn.textContent='Explode / Assemble (E)'; btn.style.position='fixed'; btn.style.left='12px'; btn.style.bottom='12px'; ... document.body.appendChild(btn); btn.onclick=()=>{explodeTarget = explodeTarget>0.5?0:1;};

Also 'p' key pause toggle; update button? skip.

Final: code.

Careful with TypeScript: `polar` helper name conflicts; define `pv`.

Also `WatchState` interface.

Now write final answer.