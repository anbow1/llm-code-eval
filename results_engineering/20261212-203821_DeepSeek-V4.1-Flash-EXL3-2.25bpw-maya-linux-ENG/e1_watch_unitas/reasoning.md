Let me plan this carefully. This is a big task. I need to produce a single TypeScript file that compiles under strict mode, uses Three.js, builds a watch movement with many parts, procedural textures via canvas, PMREM RoomEnvironment, BokehPass maybe (addons/postprocessing/BokehPass), OrbitControls.

Key requirements:

- 1 unit = 1 mm. Movement in x-z plane, all axes vertical (y).
- Wheels as extruded THREE.Shape with teeth.
- userData: { teeth, pinion, radius, pinionRadius }.
- Placement: distance between axes = wheel.radius + next.pinionRadius.
- Ratios: center/third pinion * third/fourth pinion = 60, fourth/escape pinion = 10, escape 15 teeth, barrel/center pinion between 4 and 10.
- Parts array window.__watch.parts with unique non-empty names, at least 40 meshes including named ones.
- Timing API: reset, step, state, paused, explode.
- Render loop calls step(min(delta,1/30)) when not paused.
- Labels near each main part.
- Materials PBR with env map, ACES tone mapping, shadows, Geneva stripes, perlage, chamfers, blued screws, ruby jewels, engraved text.
- BokehPass optional.

Let me design.

Module 0.1 mm. radii:
- barrel: teeth 72 → radius 3.6 mm, pinion? barrel itself has teeth 72, maybe pinion 0 for barrel (or barrel arbor). Actually barrel has teeth 72 meshing with center pinion 12 → center pinion radius = 0.6. Distance barrel-center = 3.6+0.6 = 4.2. Good. Barrel ratio 72/12 = 6 → barrel turns once in 6 hours. Within 4-10.

- center wheel teeth 80 → radius 4.0, pinion 12 → 0.6.
- third wheel teeth 75 → radius 3.75, pinion 10 → 0.5.
- fourth wheel teeth 80 → radius 4.0, pinion 10 → 0.5.
- escape wheel teeth 15 → radius 0.75, pinion 8 → 0.4.

Check ratio center→third: center.teeth/third.pinion = 80/10 = 8; third.teeth/fourth.pinion = 75/10 = 7.5; product 60 ✓.
fourth/escape pinion = 80/8 = 10 ✓.

Distances:
- barrel–center: 3.6+0.6=4.2
- center–third: 4.0+0.5=4.5
- third–fourth: 3.75+0.5=4.25
- fourth–escape: 4.0+0.4=4.4

Need a compact arrangement of centers in x-z plane. Let's place center wheel at origin (0,0) in x-z? The center wheel carries the minute hand. In a real 6497, center wheel is in the middle. Let's place:
- center at (0,0)
- barrel at (-4.2, 0)? Barrel is usually adjacent. But barrel radius 3.6 huge, plus center pinion. Let's place barrel at (-4.2, 0). Barrel spans from x=-7.8 to -0.6.
- third wheel at distance 4.5 from center: place at angle 20° maybe. Let's compute layout: center (0,0), third (4.5*cos θ, 4.5*sin θ).
- fourth at 4.25 from third.
- escape at 4.4 from fourth.

We need a plausible arrangement not overlapping too badly. Let's do:
- center at (0, 0)
- barrel at (-4.2, 0) — barrel is left of center. Big barrel overlapping? barrel radius 3.6, center radius 4.0 — distance 4.2 < 3.6+4.0, but the meshing is barrel teeth with center pinion (radius 0.6). Center wheel teeth (4.0) and barrel body overlap visually. In real movements the barrel is positioned such that its teeth mesh with the center pinion, and the center wheel is a separate larger disc above/below. Since it's a flat scene, wheels at different heights (y levels) so overlap is fine in 3D. Actually a real movement stacks wheels at different plate levels. We can put barrel at y=0.6, center wheel at y=1.2, third at y=1.0, fourth at y=1.4, escape at y=1.6? Hmm, but "the movement lies in x-z plane, all axes vertical". Different heights are fine and realistic (wheels on different planes). But the requirement: "with explode(0), the distance between the axes of a wheel and the next wheel (in x-z) equals wheel.radius + next.pinionRadius". So x-z distance matters, heights can differ.

Overlap in top view can look cluttered but that's realistic-ish. Better to lay out so the wheels don't overlap much in top view. Let's compute positions.

Let's pick:
- center (0,0), pinion 12 r=0.6, wheel r=4.0.
- barrel at (-4.2, 0): barrel teeth radius 3.6. Its teeth meshing with center pinion at (0,0). Barrel body extends to x=-7.8. Fine.
- third at angle 60° from center: (4.5 cos60=2.25, 4.5 sin60=3.897) → (2.25, 3.9). Third wheel r=3.75, pinion 0.5. Does third wheel overlap center wheel? distance 4.5 vs 4.0+3.75=7.75 — yes heavy overlap in top view. Hmm.

But wheels at different y (levels) so visually they occlude. In a real movement, going train wheels do overlap in plan view (center wheel, third wheel, fourth wheel all overlap; they're stacked at different levels). That's realistic. Good.

- fourth from third at distance 4.25. Choose direction away from center: third at (2.25, 3.9); go direction roughly (1, 0)? Let's place fourth at (2.25+4.25*cos(-20°)...) Let's think of a nice layout: place fourth at (6.5, 3.9) i.e. to the right of third: distance 4.25 ✓ (6.5-2.25=4.25). 
- escape: distance 4.4 from fourth; place at (6.5, 3.9-4.4) = (6.5, -0.5). Hmm escape at (6.5,-0.5). Then escape wheel r=0.75 small. Fourth r=4.0, escape pinion 0.4 → distance 4.4 ✓.

Escape wheel adjacent to pallet fork and balance. Balance should be near the escape wheel. Balance wheel radius maybe 3.2 mm (typical 6497 balance ~ 8mm diameter). Place balance at (6.5, -0.5) + offset? The pallet fork sits between escape wheel and balance. Let's place balance at (10.5, -0.5), distance 4.0 from escape. Pallet fork between at (8.6, -0.5) roughly, or the fork pivot near escape wheel.

Actually pallet fork pivot at about 2.2 mm from escape wheel center; fork spans from escape wheel to the roller on balance. Simplify: fork pivot at (8.2, -0.5), fork arm extends toward escape wheel (tip with pallets at ~ (7.0,-0.5)) and toward balance with a notch. Balance center at (10.5,-0.5). Good.

Total extent: barrel leftmost -7.8, balance rightmost 13.7, plate can be ~ 36 x 30 mm. Real 6497 is ~37mm diameter (16.5 ligne). So a plate of about 36×30 is fine. Let's set plate as rounded rectangle/ellipse spanning x from -9 to 14, z from -8 to 9.

Wheel y-levels (pinion must reach next wheel's plane):
Real: barrel and center wheel are in the same plane (barrel teeth mesh with center pinion, which is on center wheel axis — pinion at the same level as barrel teeth). In going train: center wheel's pinion meshes with barrel teeth; the pinion is attached to center wheel (coaxial below it). Third wheel pinion meshes with center wheel teeth. Fourth pinion meshes with third teeth. Escape pinion meshes with fourth wheel teeth.

So there's an ordering of planes: define plane levels:
- Barrel wheel plane: y = 1.0; center pinion at y=1.0.
- Center wheel plane: y = 1.6; third pinion at y=1.6.
- Third wheel plane: y = 2.2; fourth pinion at y=2.2.
- Fourth wheel plane: y = 2.8; escape pinion at y=2.8.
- Escape wheel plane: y = 3.4; pallet fork at y=3.4-ish.

But wheels overlap in plan → stacked heights avoids collision. Nice. Pinion is attached above the wheel? For center: center wheel at y=1.6 with pinion below at y=1.0. Hmm physical: the pinion is part of the same arbor, usually below the wheel. So pinion at lower y than wheel is natural. Then each wheel's plane should be above the pinion's plane, but the next wheel's pinion plane = current wheel plane. So going train stacked upward: barrel y=1.0, center pinion y=1.0, center wheel y=1.6, third pinion y=1.6, third wheel y=2.2, fourth pinion y=2.2, fourth wheel y=2.8, escape pinion y=2.8, escape wheel y=3.4. That's geometrically consistent. Fine.

Hands: minute hand on center wheel above everything (y ≈ 5), seconds hand on fourth wheel. Hour hand via motion works.

Escape wheel at y=3.4, pallet fork at y=3.4, balance at y≈4.6 above the fork, hairspring at y≈4.4, balance cock at y≈5.0. Balance cock spans over balance and part of the plate.

Motion works (under the dial, above the plate): cannon pinion on center arbor at y=4.0? Hmm, hands need to be above the bridges? Let's simplify placement:

Let's set plate top surface at y=0. Plate thickness 1.0 (from y=-1 to 0). Bridges at y≈4.0 (cock) but main bridge above the wheels would hide them. Real movement has bridges covering wheels; for viewing mechanism, better to have wheels visible: put bridges as narrow bars at edges and the balance cock over balance only, so we see the train. Let's put bridges at y = 3.6 (thin, 0.5 thick) — the fourth wheel plane 2.8, escape 3.4 — bridge above escape wheel would hide it. Instead, place bridges in areas not directly above wheels: e.g. a "train bridge" spanning between third/fourth axes but offset, and balance cock over the balance (which is fine as we see balance under it... it would hide). Hmm, balance under cock: real macro photos show the balance under the cock clearly, cock is a shaped arm above it. Since cock has an arm shape, the balance rim is visible around/under. Let's make balance cock an arm from the edge of the plate to the balance staff center, thin, at y=4.8, so balance wheel (y=4.4) is visible below it. Fine.

Let me define heights:
- plate: y from -1.2 to 0 (top at 0).
- mainspring barrel: y=1.0.
- center pinion y=1.0, center wheel y=1.6.
- third pinion y=1.6, third wheel y=2.2.
- fourth pinion y=2.2, fourth wheel y=2.8.
- escape pinion y=2.8, escape wheel y=3.4.
- pallet fork y=3.4.
- balance wheel y=4.4, hairspring y=4.2 (under balance? real hairspring is under the balance). Put hairspring at y=4.25, balance at 4.6, stud at 4.8 on cock.
- balance cock y=5.0.
- bridges: the train bridge at y=3.8? It would overlap escape wheel top (3.4) — but the bridge can be shaped to have holes (a shape with holes via path holes). Extruded shape with holes is possible. Simpler: make bridge as a bar from barrel to center region (barrel bridge) at y=3.8 that covers area above barrel but leaves wheels visible... it'd cover center wheel and third wheel. Hmm.

For visibility, I'll make the bridges slim arms (like a real movement bridge is a big plate but with cutouts). Let's use an extruded shape with holes around the wheel axes so wheels show through? Extruded shapes with holes work, and bevel. But the bridge must look real. Real bridges do cover wheels. But the ask is to see teeth mesh and escapement work. Let's place bridges at y=4.0 with large cutouts (holes) so wheels are visible through them. Actually simpler alternative: place the bridges below the wheels? No.

Let me choose: barrel bridge as a plate covering region around barrel and center, at y=3.6, but with a big hole over center and third? Hmm wheels stack up to 3.4 (escape). If the bridge is at y=3.6 it hides all wheels below unless hole.

Alternative: keep the going train below bridge but bridges are narrow arms at the outer perimeter: like the "bridge" at y=3.8 spanning from barrel axis to balance? That's the balance cock and pallet bridge.

Maybe simplest: Build a "train bridge" that is a curved arm shape (a band), positioned to the left/top which covers parts of the wheels but leaving the meshing regions visible. Or place bridge at y=4.2 higher than all wheels and give it holes at each wheel center. With three.js Shape holes, extruded geometry gets holes. That works and looks real (like a bridge with jewel holes? not quite). Real bridges have jewel settings at the wheel pivots, not big holes.

I think for the visual goal, it's acceptable: the bridge covers the wheel centers only partially — put the bridge above the plate at distance and make it a shape with large openings so you can see wheels — visually it will look like a skeletonized bridge. Fine.

Actually, another approach: The whole movement could be displayed with bridges on top but wheels visible because bridges are thin arms along the top edges. Let's do a bridge shape spanning from the perimeter to the wheel axes, with a cut-out window around each wheel to reveal the gears. This is like a "skeleton" watch. Fine, "shapes may be simplified, the look must not be".

Let me design the bridge as an extruded shape: an arm from x=-9..14? Hmm.

Let me simplify: Two bridges:
1. "train_bridge" at y=4.0 spanning from (-9, 3) area across to (8, 4)? It would cover third/fourth.
2. "barrel_bridge" at y=1.0?

Hmm. Time. Let me think about what the camera sees: camera from above and front, looking down at an angle. It sees the top surfaces and wheel teeth. The plate at y=0 with wheels above. Bridges above the wheels obscure. To see teeth mesh, the meshing happens at each wheel's plane. The teeth are most visible from above.

Decision: place bridges at a level above the wheels but design them as narrow arms (roughly 2 mm wide bands) that only cover part of each wheel (the axle area), like a real bridge is over the pinion. Actually real bridges are broad and cover the wheels. But a macro photo of a 6497 with bridges removed shows the train; that's what we want: "the mechanics must be visible". I'll make bridges that go around: the "train bridge" hugging the top edge near z=+6 covering nothing important, plus jewel bosses extending to each pivot small pads (like chatons mounted on a bridge). Hmm, too complex.

Alternative clean approach: Put the bridge above the wheel at the pivot with a small round pad + arm connecting pads — a "skeleton bridge" that spans the pivots of third, fourth, escape, with thin arms of width 1.2 mm. This will look like a real bridge for a skeleton watch and leaves the teeth visible. Good.

So: train_bridge: an extruded shape composed of a curved band from the plate edge to pads at third (2.25,3.9), fourth (6.5,3.9), escape (6.5,-0.5)? That's a big span. Maybe split into two bridges: "train_bridge" covering third+fourth, "escape_bridge"/pallet bridge covering escape+pallet, and balance cock.

Honestly simpler: build the bridge as few rounded pads connected by thin struts, but shapes with holes not needed. I'll build bridges as separate extruded shapes with a couple of arms. Or even simpler: build bridges as a set of cylinders + boxes? The requirement says bridges must exist and have polished bevels and Geneva stripes — so they should be extruded shapes with bevel. I'll create one big extruded shape for "bridge_train" with holes at each of the 3 wheel axes? Extrude with holes gives a plate with round windows. Then the wheels are visible through the windows and the bridge looks like a plated bridge. Geneva stripes on the flat top face via a texture.

Hmm, but holes in ExtrudeGeometry produce side walls which look fine.

Let's do: bridge_train: a rounded-rectangle plate covering the right portion (from x=0.5 to 9.5, z from -3 to 6) at y=3.9 with round holes at third (2.25,3.9) r=2.0, fourth (6.5,3.9) r=2.0, escape (6.5,-0.5) r=1.2. Wait hole at escape center also would coincide with the escape wheel. Fine.

But holes reduce structural realism. Whatever, it's fine.

Actually maybe a better realism idea: a real bridge is above the wheels; the wheels are seen through the bridge? No, wheels are under bridge, hidden. In macro photos of the movement side, the bridges hide the wheels; only the balance and escape wheel (partly) are visible. To show mechanisms working, you typically look at the dial side or remove bridges. The prompt explicitly wants the train visible and teeth meshing visible, so bridges should not hide the train. So skeletonized bridges with windows is a reasonable compromise. I'll do it and also place them at y=4.0 above everything, with windows.

Hmm, but wheels stacked from y=1.0 to 3.4, bridge at 4.0, balance at 4.4. Then bridge would be under balance. Fine.

Let's finalize layout and levels:

Plate top at y=0.

Wheels:
- barrel at (-4.2, 0), teeth 72, r=3.6, y=1.0. Barrel drawn as a drum: cylinder wall + teeth ring at y=1.0, plus mainspring inside (spiral) at y=1.3, arbor at center.
- center: axis (0,0). pinion y=1.0 (r 0.6, 12 leaves), wheel y=1.6 (r 4.0, 80 teeth).
- third: (2.25, 3.9). pinion y=1.6 (r 0.5, 10), wheel y=2.2 (r 3.75, 75 teeth).
- fourth: (6.5, 3.9). pinion y=2.2 (r 0.5, 10), wheel y=2.8 (r 4.0, 80).
- escape: (6.5, -0.5). pinion y=2.8 (r 0.4, 8), wheel y=3.4 (r 0.75, 15).

Wait check distances in x-z:
- center(0,0) to third(2.25,3.9): distance sqrt(5.0625+15.21)= sqrt(20.2725)=4.5026 ≈ 4.5 ✓ (center.radius 4.0 + third.pinionRadius 0.5 = 4.5). Need exactness maybe; small error acceptable but let's compute exactly: we want exactly 4.5. Use angle: x = 4.5 cos θ, z = 4.5 sin θ. θ = 60° gives x=2.25, z=3.897. Use exactly those.
- third to fourth: (6.5-2.25=4.25, 3.9-3.897=-0.003) → essentially 4.25 ✓ if fourth at z = 3.897. Let me set fourth z = 3.897... but I want simple numbers. Let me instead define positions programmatically from distances and angles so exactness is guaranteed.

Define:
const R = 0.1 module? Actually radiuses computed as module*teeth/2 with module 0.1:
barrel 72 → 3.6; center 80 → 4.0; third 75 → 3.75; fourth 80 → 4.0; escape 15 → 0.75.
pinions: center 12 → 0.6; third 10 → 0.5; fourth 10 → 0.5; escape 8 → 0.4.

Positions computed:
p_center = (0,0)
p_barrel = (-4.2, 0) [dist = center.radius? barrel.radius + center.pinionRadius = 3.6+0.6=4.2 ✓]
p_third = center + 4.5 * (cos 55°, sin 55°) → (2.581, 3.686). Let's use angle 55° for aesthetics. Exact: dist 4.5.
p_fourth = p_third + 4.25 * direction. Choose direction angle -10° (slightly down-right): (4.185, -0.738) offset → p_fourth = (6.766, 2.948). Then escape = p_fourth + 4.4 * direction angle -80°? That gives (0.764, -4.333) offset → (7.53, -1.385). Hmm escape at right-bottom. Balance near escape.

Better: keep it visually pleasing. Let's compute:
α = 55°, p3 = (4.5cos55, 4.5sin55) = (2.5807, 3.6864).
p4 = p3 + 4.25*(cos(-8°), sin(-8°)) = p3 + (4.2086, -0.5915) = (6.7893, 3.0949).
p_escape = p4 + 4.4*(cos(-75°), sin(-75°)) = p4 + (1.1388, -4.2501) = (7.9281, -1.1552).

Balance near escape: place balance at p_escape + (4.5, -1.0)? Let's set balance at (11.0, -1.2). Pallet fork pivot between escape and balance: at (9.2, -1.2). Roller on balance staff at radius ~1.0 from balance center; fork notch reaches it.

Plate shape: rounded rect covering x from -9.5 to 13, z from -7.5 to 7.5? Balance at (11,-1.2) radius ~2.6 → extends to 13.6. Plate should cover all pivot points but maybe not the balance (balance sits over plate). Let's make plate ~ x∈[-9.5, 14], z∈[-7, 7.5], with rounded corners. Camera frames accordingly.

Hmm, the barrel at (-4.2,0) r=3.6 → extends x to -7.8, z ±3.6. Plate from -9.5 covers.

Balance wheel radius: real ~ 4 mm radius? Unitas 6497 balance diameter ~ 8.5 mm → r 4.25. Hmm that's big; plate 36 mm, balance 8.5 mm is plausible (about 1/4). Let's use r=3.0 for visibility and to fit. Balance at (11.2, -1.2), extends to x=14.2. Plate should extend to 14.5? Or balance partially overhangs, fine since a real movement's balance is inside the plate. Let's extend plate to x=14.5. Hmm plate then 24 mm wide in x? From -9.5 to 14.5 = 24 mm; z from -7 to 7.5 = 14.5 mm. Real 6497 is ~37 mm diameter. Our layout is not quite that large but fine. Wait but the layout spans only ~24×15 mm; the barrel diameter 7.2 mm, center wheel diameter 8 mm, that's plausible-ish.

Actually barrel radius 3.6 plus center wheel radius 4.0 overlapping is fine due to different heights.

Camera: to see, maybe position camera at (2, 30, 22) looking at (2.5, 2, 0.5)? With a 24 mm wide scene, camera distance ~ 30 mm with fov 40.

Let me define view target = (2.5, 2.0, 0.5). Camera at (2.5, 26, 20) maybe with fov 35. Distance ~32. Scene width 24 mm fits. Good.

Now build the geometry helpers.

Gear geometry: function makeGearGeometry(teeth, radius, thickness, module): create THREE.Shape with teeth profile. Use a shape of a gear outline: for each tooth, a trapezoid profile around the pitch circle. Simpler robust approach: gear outline as a polygon with rounded tips? Let's generate points:

For a gear with n teeth and pitch radius r (module m = 2r/n), addendum ra = r + m*0.9? Standard: addendum = m, dedendum = 1.25m. Root radius = r - 1.25m. Let's use tip radius = r + m*0.8, root radius = r - m*1.0.

Outline: for each tooth i (n teeth), angular pitch = 2π/n. Within each pitch, tooth occupies half: tooth width angle ~ π/n (half the pitch). Then a gap.

Points per tooth: 
- start at root radius at angle a0
- rise to tip radius along a flank: at angle a0 + 0.15*pitch? Let me define:
  pitch p = 2π/n.
  half tooth angular width at tip: tw = p * 0.26, at root tw = p*0.36 (wider at root).
  Build polygon points:
  for i in 0..n-1:
    base angle a = i*p.
    points:
      (rootR, a - p*0.5 + 0)  hmm.

Let's define gear outline as: for each tooth:
  ang0 = i*p
  // gap from previous tooth
  p1: root radius at angle ang0 - p*0.28 ... 

Simpler known approach: 
for each tooth i:
  a = i * p
  add point at (rootR, a - 0.5p) — wait that's gap center.
Let me define tooth centered at a = i*p:
  root start: angle a - 0.30p, radius rootR
  flank up: angle a - 0.18p, radius tipR
  tip start: angle a - 0.12p, radius tipR
  tip end: angle a + 0.12p, radius tipR
  flank down: angle a + 0.18p, radius tipR
  root end: angle a + 0.30p, radius rootR
Then between teeth, go along root radius: next tooth's root start at a + p - 0.30p = a + 0.7p. So add point at (rootR, a + 0.5p)? Actually the root arc between a+0.30p and a+0.70p: just a straight line (polygon) is fine, slight chord. Use two points maybe. With 72 teeth, chord fine.

But polygon with straight lines through root arcs creates chords cutting inside the root circle — fine visually.

Actually simplest: build points as above for each tooth: 6 points per tooth. Then shape = new THREE.Shape(points). Extrude with bevel small. Each tooth is a trapezoid. Looks like real gear teeth. Good.

Then also add spokes: For wheels with spokes, the wheel geometry should be tooth ring + hub + spokes as separate meshes? Requirement: "Wheels with spokes (crossings), not solid discs". And "Each train wheel stores its data in userData: { teeth, pinion, radius, pinionRadius }". So the wheel object (mesh) has userData; but the wheel composed of tooth ring + spokes could be a Group. But userData on group works too. But the requirement says "At least 40 separate meshes, with unique names, including center_wheel...". So center_wheel must be a mesh with unique name in parts array. If wheel is a group containing meshes, the group is an Object3D with userData — parts array holds Object3D (groups allowed). But "at least 40 separate meshes" — need 40 meshes in parts? Let's make parts contain the meshes themselves, and the wheel mesh could be an extruded gear shape with holes (openings forming crossings) — that's elegant: extruded gear shape with holes = spokes/crossings. So one mesh per wheel with holes → spokes. Great.

So make wheel geometry: gear Shape with holes that form the crossings. Circular holes? Real crossings are curved arcs. Use holes: create a few rounded-triangle or circular holes arranged radially to leave spokes. E.g., 5 holes (like a 5-spoke wheel) - each hole as a circle of radius ~0.62*R positioned at 0.55R from center; spokes are the regions between. Hmm with 5 circular holes around, the remaining material forms spokes between them. That looks like crossings. Could use 5 (or 6) circular holes. Let's do 5 holes of radius 0.55*R? Careful holes must be inside the outline and not overlap each other.

Alternative: use holes as arcs (annular sector shapes) — more realistic crossings. Could construct a hole path as an annular sector: outer arc at radius 0.85R, inner arc at 0.45R, spanning e.g. 50° each, with 5 sectors separated by spokes. Building a Path from points: outer arc points then inner arc reversed. Doable: for each hole sector from angle a to a+Δ, generate points along outer radius going forward, then along inner radius going backward. Use curved approximation with several points.

Let's implement makeWheelShape(teeth, R, moduleR): gear outline + holes: nSpokes = 5; hole sectors: for j in 0..4: centerAngle = j*2π/5 + π/5 (offset), half-span = (2π/5)/2 - spokeHalfAngle... Let's do each hole spans φ = 2π/5 * 0.62 = 0.779 rad; spokes width = 2π/5*0.38 = 0.478 rad. Inner radius 0.42R, outer 0.86R. The hub: inner bound 0.42R leaves a hub disc. That's nice.

For the hole path, we need a closed path with points. Since it's a hole inside the gear shape, path orientation doesn't matter much for ExtrudeGeometry (it handles holes automatically). Provide points going around: outer arc from a to a+φ (radius rOut), then inner arc from a+φ back to a (radius rIn). Add enough points (e.g., 8 per arc) to look round.

Note: gear shape outline uses absarc? We'll just build with points and use shape.setFromPoints? Actually THREE.Shape constructor accepts points array: new THREE.Shape(points) sets the outline. Then shape.holes.push(new THREE.Path(points)). Path constructor also takes points. Good.

Bevel: ExtrudeGeometry with bevelEnabled true, bevelThickness 0.02, bevelSize 0.02, bevelSegments 2. Small chamfer.

Wheel mesh rotates about its axis. The gear geometry is in x-z plane? ExtrudeGeometry extrudes along +z. We need wheels horizontal (axis vertical y). So create geometry in XY plane extruded along Z, then rotate mesh: geometry.rotateX(-Math.PI/2)? Let's think: ExtrudeGeometry shape in XY plane, extruded in +Z. To get the wheel lying in x-z plane with axis +Y, rotate geometry by rotateX(-π/2): maps y→? Rotation about X by -90°: (x, y, z) → (x, z*... let's compute: rotateX(θ): y' = y cosθ - z sinθ, z' = y sinθ + z cosθ. θ=-π/2: cos=0, sin=-1: y' = 0*y - (-1)z = z; z' = -y + 0 = -y. So y→z' = -y, z→y' = z. So extruded thickness along z becomes along y. Good: geometry.rotateX(-Math.PI/2) makes the gear flat in x-z with thickness in +y. The shape's +y direction maps to -z. Angles in the shape plane: a point at angle θ (x=r cosθ, y=r sinθ) maps to (r cosθ, z=-r sinθ). So the shape's CCW rotation appears as rotation about Y in the opposite sense. Not important for visuals.

Then mesh rotation about Y axis: mesh.rotation.y = angle. Fine.

Pinion geometry: same gear function with fewer teeth, small radius. Pinion thickness maybe 0.9. Pinions are typically steel, with 8-12 leaves.

Now the escapement: escape wheel 15 teeth, "collet" teeth are club-shaped. Fine, use the same gear function. Pallet fork: build from extruded shapes: a fork body. Simplify: a Group with meshes: fork body (extruded shape with two arms and a notch), two pallet stones (small boxes, ruby red), pivot boss. Name "pallet_fork" for the group; and the pallet stones meshes named pallet_stone_a/b. Parts array includes these.

But requirement says parts array must include pallet_fork and be meshes? "an array of THREE.Object3D, each with a unique non-empty name" and "At least 40 separate meshes, with unique names, including: ...". So including a group named pallet_fork is fine if other meshes are present. But to be safe, make pallet_fork itself a Mesh? Could be one extruded mesh with fork shape; add pallet stones as separate meshes. Let's do pallet_fork as a Mesh (extruded shape) plus pallet stones. Good.

Balance wheel: torus-ish rim + spokes + screws. Real 6497 balance is a smooth rim with regulating screws? "the balance wheel with screws or a smooth rim" — we can make it: a rim (torus ring) mesh named balance_wheel? But balance_wheel must be one mesh with unique name. Could use a mesh made from an extruded annulus as one geometry plus screws as separate meshes. Balance is a Group maybe. Let's make balance as a Group named "balance_wheel" with children: rim (torus), 3 spokes (boxes), 4 screws (cylinders + slots). Group userData maybe. Then parts contains group. Hmm "at least 40 separate meshes" — we'll easily have >40 meshes counting jewels, screws etc. Let's count.

Parts list:
1 main_plate
2 barrel_bridge (bridge)
3 train_bridge
4 balance_cock
5 pallet_bridge? maybe not
6 mainspring_barrel
7 mainspring
8 barrel_arbor (arbor)
9 barrel_teeth? part of barrel mesh
10 center_wheel
11 center_pinion
12 center_arbor
13 third_wheel
14 third_pinion
15 third_arbor
16 fourth_wheel
17 fourth_pinion
18 fourth_arbor
19 escape_wheel
20 escape_pinion
21 escape_arbor
22 pallet_fork
23 pallet_stone_a
24 pallet_stone_b
25 balance_wheel (group? mesh rim)
26 hairspring
27 stud
28 balance_staff
29 roller (roller table)
30 crown
31 stem
32 setting_lever
33 click
34 click_spring maybe
35 ratchet_wheel
36 cannon_pinion
37 hour_wheel
38 minute_wheel
39 minute_hand
40 hour_hand
41 seconds_hand
42 jewel_1..jewel_17 (17 meshes)
43 screws: screw_1..screw_6
44 case/plate edge? not needed

Count: ~41 + 17 + 6 = 64. 

Jewels: 17 jewels at pivots: barrel arbor, center, third, fourth, escape (5), pallet fork pivot (1), balance pivots 2 (staff: upper and lower) (2) → 8; plus motion works: cannon pinion, minute wheel, hour wheel (3?) → 11; plus pallet stones are jewels (2) → 13; plus escape wheel jewel? counted. Let's just place 17 jewels at the various arbor pivot positions, all named jewel_1..jewel_17. Each jewel: small torus/cylinder with gold chaton ring + red ruby insert. Each jewel object can be a Group, but the names must be in parts. Let's make each jewel a Group named jewel_N with chaton mesh + ruby mesh. But then parts contains groups → "at least 40 separate meshes": we have plenty of other meshes. To be safe, make jewel meshes individually (a ruby cylinder mesh) named jewel_N, plus separate chaton meshes named chaton_N. That gives 17 meshes for jewels + 17 chatons. Nice. Actually chatons can be groups of ring? Keep chaton as one mesh: a small torus or a cylinder with hole — use a ring geometry (TorusGeometry with small tube) or a cylinder? Use THREE.CylinderGeometry with openEnded false and no hole... For a chaton: a torus (ring) around ruby. Use TorusGeometry(radius, tube). Fine.

Ruby: CylinderGeometry with material red translucent (MeshPhysicalMaterial transmission 0.6, roughness 0.1, color 0x9b111e, ior 1.76, thickness). Transmission requires renderer... fine.

Now procedural textures:
- Geneva stripes: canvas 1024x1024, draw horizontal stripes with sinusoidal arcs: lines of light/dark curved bands. Create stripes by drawing many arcs: for each stripe y, draw a set of bezier curves? Standard approach: draw concentric arcs of alternating brightness. Let's implement: canvas 512×512, fill base color, then for i in 0..40 draw arcs with alternating alpha. Then use as map (with roughness map?). Use it on bridge material (map = tex, roughness 0.25, metalness 0.9, clearcoat maybe).
- Perlage: canvas 512×512 with overlapping circular swirls: for grid positions (offset hex), draw radial gradient circles / concentric arcs to simulate circular graining. Use as map + bump? We can use as map with roughness.
- Engraved text: draw text on canvas and put it on a plane on the bridge (mesh named engraved_text). Use MeshBasicMaterial? Use MeshStandardMaterial with map (black text on transparent?) Use a small plane lying on bridge top with text texture; make text color dark and background transparent (alpha). Use transparent material. Place at y slightly above bridge top on the bridge's flat area. Need to pick a location on bridge not covered by wheels — the bridge top face. Let's place the engraved text on the train bridge or on a separate "engraved_plate" that lies over the barrel bridge. Hmm. Let's put text plane on top of the main plate at some free area, or on the bridge. The prompt says "an engraved text on the bridge". So put a plane on top of train bridge, at y = bridge top + 0.01, positioned where the bridge surface is solid. Need bridge shape to have a solid area. Let's design train bridge as a band shape to the right/top. I'll place the text at a location known to be solid.

Let me design the bridges concretely.

Plate: rounded rect x∈[-9.5,14.5], z∈[-7.5,7.5], y from -1.0 to 0. Use a Shape rounded rect (use Shape with absarc corners or just quadratic curves). Implement makeRoundedRect(w, h, r) with points.

Bridge 1 "barrel_bridge": covers barrel area (left side): a rounded shape spanning x∈[-9.0, -1.0], z∈[-4.0, 4.0] at y=3.2 with holes at barrel (-4.2, 0) r=2.2? Hmm the barrel is at y=1.0 and barrel bridge above at 3.2 would hide the barrel. Use hole radius 2.6 so you can see the barrel teeth and mainspring through. Or make the bridge an arm along the left edge only, away from the barrel. Real 6497 barrel bridge is a big plate covering the barrel.

To maximize mechanism visibility, maybe make all bridges as narrow arms / straps: 
- barrel_bridge: a strap from plate edge (-9, z=5) to the barrel arbor (-4.2,0), width ~1.6 mm. Extruded. With jewel 1 (barrel arbor jewel) on top.
- train_bridge: a strap from (2.58,3.69) to (6.79,3.09) to (7.93,-1.16)? Could be an "L" shaped plate covering third, fourth, escape axes. Make it as a polygon band of width 1.8 around the polyline connecting these three points plus a tail to the plate edge. Hmm constructing a band polygon along a polyline: doable but let's keep simple: build bridge as an extruded shape composed of circles at pivots connected by rectangles? That's multiple meshes.

Alternative approach that's much simpler and still realistic: bridges as extruded shapes with holes for windows. Let's do:

bridge_train: rounded-rect shape covering x∈[0.8, 8.6], z∈[-2.8, 5.6] at y=3.6, with holes at third (2.58,3.69) r=1.6, fourth (6.79,3.09) r=1.6, escape (7.93,-1.16) — escape is outside the rect (z=-1.16 < -2.8? no, -1.16 > -2.8, inside; x=7.93 inside 0.8..8.6). So hole there r=1.0.
But the bridge overlaps wheels' teeth: third wheel teeth extend radius 3.75 around (2.58,3.69), reaching z up to 7.44, x up to 6.33. Bridge covers z up to 5.6, so covers part of third wheel teeth. With a hole of r=1.6 only the inner region is visible. Hmm. So teeth are hidden under bridge in covered areas. The meshing region center-third: between (0,0) and (2.58,3.69), around (1.3,1.85) — the bridge starts at x=0.8, z=-2.8..5.6, so it covers that meshing point. Bad.

Decision: bridges placed where they don't cover meshing zones. Meshing zones:
- barrel(-4.2,0) / center(0,0): meshing point near (-3.5,0).
- center(0,0)/third(2.58,3.69): near (1.3,1.85).
- third/fourth: near (4.6,3.4).
- fourth(6.79,3.09)/escape(7.93,-1.16): near (7.4,1.0)? The pitch point is along the line from fourth to escape: at distance fourth.radius=4.0 from fourth toward escape: (7.93-6.79)=1.14, (-1.16-3.09)=-4.25, length 4.4; unit (0.259,-0.966). Pitch point = (6.79+1.036, 3.09-3.864) = (7.83,-0.77). Hmm.

So meshing points roughly: (-3.5,0), (1.3,1.85), (4.6,3.4), (7.8,-0.8).

Bridges should avoid these. Balance cock covers balance area from x 9..14.

Let's design:
- barrel_bridge: covers the top-left arc: from (-9.5, 3.5) to (-1.5, 5.5)? It covers nothing (empty space above barrel). But it must have jewel holes at pivots? Real bridges carry jewels at pivots. If the bridge isn't above pivots, jewels sit on plate. Fine: jewels at pivots can sit on the plate (as in real movement the lower pivots are in the plate; upper pivots in the bridge). So put chaton+jewel at each pivot on the plate (lower jewels) and add upper jewels on bridges where applicable. Simplify: jewels at pivots on plate.

So bridges can be decorative straps that don't hide gears: place them on the periphery. Let's do:
  - barrel_bridge: an arc band along the left edge from (-9.2, -3.5) to (-6.0, 4.5), width 2, with Geneva stripes. Not covering barrel? Barrel is centered (-4.2,0) r=3.6 → extends x to -7.8. A band along x=-9..-8 would be OK but at (-9.2,-3.5) to (-6,4.5) it would cut through the barrel edge. Meh.

Hmm, perhaps accept some occlusion; the requirement "see the teeth mesh" is satisfied if most meshing points visible. Let me place bridges:

- bridge_train: a band from (-1.0, 6.0) to (5.5, 6.0) to (8.5, 4.0) — along the top edge (z≈6). Third wheel center z=3.69 with radius 3.75 → extends up to z=7.44. So a band at z≈6 would cover the upper teeth of third wheel. Hmm, that's not near meshing but covers some teeth.

Maybe move wheels lower in z: shift layout. Let's recompute layout to be compact and leave space at top for bridges.

Alternative: skip bridges overlapping by putting bridges BELOW the wheels? Bridges are above wheels in real movement. But we could put "bridges" as the plate-side structures under wheels (lower bridges)? The prompt just requires bridges and polished bevels. Hmm.

Practical compromise: Build bridges as relatively thin straps that sit above the wheels but only at pivot areas with narrow width, and also at the plate's right side where space is free. Let's design three bridges:

1. `bridge_train`: covers third and fourth pivots: an extruded shape = a band of width 1.4 connecting points around (2.58,3.69) and (6.79,3.09), offset outward (to z>...) Actually if it's exactly over the pivot line, it covers the tooth area only along a narrow strip; teeth mesh at (4.6,3.4), which lies on the line between the two pivots! So the band would cover the meshing point. Bad.

Let's instead have the bridge as a strap from the pivot to the plate edge in the outward direction, radiating outward. So each wheel gets a small boss at its pivot with an arm going out to the plate rim in a direction that doesn't cross meshing. Then the wheel is mostly visible except the center boss.

That's like a skeleton watch with separate bridges. Let's do that! Bridges: for each of barrel, third, fourth, escape, a "cock" arm from the pivot boss to the nearest plate edge, avoiding meshing directions. Then one bigger bridge = combination. Hmm, many separate meshes; we can group them into bridge meshes: e.g., "bridge_train" as one extruded shape that includes 2-3 arms. But constructing an L-shaped band polygon is work; easier to make each bridge as its own extruded shape (a simple arm: a rounded rectangle oriented along the arm direction, plus a boss circle at pivot). But an extruded shape combining a circle and a rectangle can be done: build shape points as a stadium (rounded rect) plus a circular boss? Actually simpler: make each bridge from two meshes: a boss disc at pivot and an arm rectangle — but names must be unique; that's fine (bridge_third_boss, bridge_third_arm...). Too many.

Alternatively: make a bridge shape as a polygon generated by a band along a polyline. Let's write a helper `makeBandShape(points: Vec2[], width)` that creates a shape outline by offsetting the polyline perpendicular. That's a bit of work but doable: for a polyline of 2-3 points, compute miter offsets. Alternatively approximate with circles at each point and connecting quads: hmm.

Simplest robust: build each bridge as an extruded Shape assembled from a list of circles (round bosses) unioned visually by overlapping discs? Overlapping discs produce a scalloped band which actually looks like a nicely shaped bridge with circular bosses connected — but they'd be separate meshes if each disc is separate. Or we can make one Shape containing multiple circles? A single Shape must be a simple polygon (can't be disjoint unless holes). We could use multiple shapes via ShapeGeometry? ExtrudeGeometry only takes one shape, but we can create multiple meshes. If we make one "bridge" as a group of discs+rects, the group is in parts.

Actually here's a clean approach: Create the bridge as one extruded shape with a custom polygon outline that traces a band: use a "rounded polyline band" function. Let me implement properly:

function bandShape(points: Vector2[], width: number): THREE.Shape {
  // compute left and right offsets along each segment
  const half = width/2;
  const left: Vector2[] = [];
  const right: Vector2[] = [];
  for i in points:
    compute normals from adjacent segments; miter offset.
}
Miter for interior points: n = normalize(normalize(p_i - p_{i-1}) rotated +90 ...). Let's do simple: direction d_i = normalize(p_{i+1}-p_i). normal n_i = (-d_i.y, d_i.x). For smooth joins use average of consecutive normals. For endpoints use the single segment normal.

Then outline = left points forward + end cap (arc around p_end) + right points backward + start cap. If we skip caps and just connect, the shape is a band with flat ends. Fine, flat ends are OK. Actually rounded ends look nicer but flat is fine.

Compute:
for each segment i: dir, normal. For vertex i (0<i<n-1): n = normalize(n_i-1 + n_i). offset point = p_i + n*half and p_i - n*half. With miter length might exceed half at sharp turns; use n normalized * half (slight shortening) — acceptable.

Then shape points = [L0, L1, ..., Ln-1, Rn-1, ..., R0]. That's a proper band polygon. Good. Then extrude with bevel.

Bridge arms:
- barrel bridge arm: from plate rim at (-9.3, 2.8) to barrel pivot (-4.2, 0), but does this cross the barrel? It goes over the barrel body diagonally; the barrel teeth ring is at radius 3.6 from (-4.2,0). The arm from (-9.3,2.8) to (-4.2,0) passes over the barrel rim region (near the pivot it's within the barrel). It would hide some teeth near the top-left. Acceptable? The barrel teeth mesh with center pinion at (-3.5,0) direction from barrel toward center = +x. The arm comes from up-left, so meshing at +x is visible. Good.

- train bridge: from plate rim to third pivot then to fourth pivot? The third→fourth meshing is between them, so no. Instead: one arm from rim (top, at (3.5, 6.5)) to third pivot (2.58,3.69), and another separate arm from rim (8.5,5.5) to fourth pivot (6.79,3.09). Two bridges: bridge_third, bridge_fourth. Or a single extruded shape can't be disjoint. So separate meshes named bridge_train_1 and bridge_train_2? Requirement says "the main plate and the bridges" without specific names. So bridge names free. Let's do:
  - bridge_barrel (arm to barrel pivot)
  - bridge_train (arm to third pivot + fourth pivot? can't be disjoint). Hmm. Two arms.
  
Let's instead do a bridge that spans third→fourth but is offset outward so it doesn't cover the mesh: the line third-fourth direction is (1,-0.25) roughly toward +x. The meshing point is between them. If the bridge connects third pivot to fourth pivot but goes around via an offset path: polyline [third pivot, (4.6, 5.6), fourth pivot] — the band goes up and over, avoiding the direct meshing zone at (4.6,3.4). Yes! That works with bandShape. 

- bridge_train: points [(2.58,3.69), (4.68,5.4), (6.79,3.09)] connecting third and fourth pivots via an arc above. Does it cover the third wheel teeth? Third wheel radius 3.75, center (2.58,3.69), so at (4.68,5.4) distance = sqrt(2.1²+1.71²)=2.71 < 3.75, so that region is over the third wheel teeth (would hide teeth). Hmm. At radius 2.71 it covers the tooth region near the rim. Some occlusion. Could push further: (4.68, 7.0): distance sqrt(4.41+10.97)=3.92 > 3.75 slightly outside, good. But then bridge extends to z=7.4, beyond plate (7.5) fine.

But is the bridge floating high? At y=3.6 it's above the wheels. It connects the pivots of the third and fourth wheels — that's structurally sensible (bridge spans between pivots with jewels). It covers the wheel centers (bosses) which is realistic.

Hmm, but wheels' pivots have the pinions above them, i.e., pinion extends to y=2.2+thickness. Bridge at y=3.6 clears.

- bridge_escape: arm from escape pivot (7.93,-1.16) to plate rim at (8.5,-6.5)? That crosses? Escape wheel r=0.75, so no issue. But also pallet fork pivot at ~ (9.2,-1.2) — near escape. Add pallet cock arm from rim to fork pivot. Let's make bridge_escape with points [(7.93,-1.16), (8.6,-4.0), (9.5,-6.5)] going down, and a separate pallet bridge? Combine: points [(7.93,-1.16),(8.6,-4),(9.5,-6.5)] as bridge_escape. Pallet fork pivot at (9.2,-1.2) — could be under balance cock arm? Balance cock from rim (14.5, -1.2?) to balance center (11.2,-1.2). Hmm balance center is near the plate rim. Let's reposition balance.

Let me re-plan the layout for nicer composition. Maybe arrange going train in a spiral on the left/upper area, and escapement+balance on the right/lower. Let's define positions and use plate 30×22 mm.

I'll just set:
plate: x ∈ [-10, 15], z ∈ [-8, 8] (25 × 16 mm). Rounded corners r=3.

Positions:
- center (0,0)
- barrel (-4.2, 0)
- third (2.58, 3.69)
- fourth (6.79, 3.09)
- escape (7.93, -1.16) — hmm escape is at bottom right near the balance.
- balance (11.2, -1.6), r=3.0 → extends x 14.2, z from -4.6 to 1.4.
- pallet fork pivot (9.5, -1.4).

Balance cock: from plate rim near (14.5, 2.5) to balance center (11.2,-1.6)? It should come from the rim to the balance staff. Balance staff at (11.2,-1.6). The cock arm from rim at (12.5, 6)? Let's make the cock go from the top-right rim to the balance center: points [(13.2, 5.2), (12.0, 1.0), (11.2, -1.6)] width 2.2. Wait does it cover the balance wheel? The balance wheel r=3.0 centered (11.2,-1.6), so points at distance <3 from center are over the rim. At (12.0,1.0): distance sqrt(0.64+6.76)=2.72 <3 → covers balance rim. Fine, real cock covers the balance rim; the balance rim is visible around. Since cock is thin band width 2.2 crossing over the balance at radius 2.7, it hides a chunk of rim. In real movements the cock is over the balance but the balance is visible below it in photos. OK.

Actually better: balance cock ends at the balance staff with a boss (jewel) and the arm approaches from the outside. Let's do points [(13.6, 1.2), (11.2,-1.6)] width 2.0: straight arm from rim to balance center; distance from center along arm — it covers a band through the balance rim. Hmm balanced.

Honestly, any cock covering the balance center will hide some of the balance rim. Realistic. Let's proceed.

Hairspring: spiral in x-z plane under the balance at y=4.25. Balance wheel at y=4.55 r=3.0. Hairspring radius from 0.4 to 1.9, spiral ~12 turns? Real hairspring ~ 12 coils. Flat spiral with ~ 10 turns. TubeGeometry along a spiral curve? Use TubeGeometry with a CatmullRom curve of spiral points, radius 0.06 (thin flat wire). "thin flat spiral" — tube with small radius, blued steel. Breathing: scale the spiral radially with time (coils in and out) — implement by scaling mesh in x/z? A tube geometry can be scaled non-uniformly? We can scale the mesh (x,z) by 1 + 0.1*sin(...) around the center, giving breathing. Since it's attached at inner collet (balance staff) and outer stud, breathing means coils move. Scaling about center mimics it. Do that: mesh.scale.set(1+s, 1, 1+s) about the hairspring's own origin at balance center. Good. But since hairspring mesh is positioned with its geometry centered at origin, scaling about origin works.

Stud: small block on the balance cock holding the outer end of the hairspring. Place at the point where the hairspring ends? Let's place stud at (balance center + (1.9, 0)) roughly = (13.1,-1.6), attached to cock. We'll position hairspring spiral so its outer end is near the stud. Simplify: place stud at (11.2+1.9, -1.6) = (13.1,-1.6) at y=4.4.

Balance staff: cylinder from plate to balance, radius 0.35, axis at balance center, from y=0.2 to 4.6. 
Roller table: small disc at y=3.5? The pallet fork engages the roller (impulse jewel) on the balance staff. In real, roller is below the balance at fork level (y=3.4). So roller at (11.2,-1.6) y=3.4, radius 1.0, with impulse jewel pin at radius 0.8. The pallet fork pivot at (9.5,-1.4) with fork arms reaching toward the roller: the fork's notch at radius ~2.0 from pivot toward balance. Let's compute: fork pivot (9.5,-1.4), balance center (11.2,-1.6): distance 1.72. Hmm, roller radius 1.0 at balance, so the fork's notch needs to reach x=11.2-1.0=10.2. Fork horn length 0.7 from pivot. Too short. Move fork pivot further left: (9.0,-1.4) → distance to balance 2.2. Fork horns extend 1.2 toward balance, reaching 10.2 ✓. And the fork's pallet arms extend toward escape wheel (7.93,-1.16): distance 1.07. Escape wheel r=0.75, teeth at 0.75. Pallet stones should sit near the escape wheel rim at ~0.8 from escape center, i.e., at (7.93+0.75*cos, -1.16+...). Hmm fork pivot at (9.0,-1.4) is only 1.07 mm from escape center, so fork body radius must fit between. The fork arms reach back toward escape wheel. Pallet stones at radius ~0.85 from escape center in the direction toward fork: dir from escape to fork = (1.07,-0.24)/1.096 = (0.976,-0.219). Stones at (7.93+0.83*0.976, -1.16+0.83*(-0.219)) = (8.74,-1.34). That's 0.28 from fork pivot. Hmm the pallets are basically at the fork pivot. Real pallet fork: pivot is offset from escape wheel ~1.2 mm, and the two pallet stones are at ~0.5 mm from pivot spanning across the escape wheel teeth. Let's compute properly: fork pivot P, escape center E, escape radius 0.75. Stones lie on an arc around the escape wheel: roughly at distance 0.8-0.9 from E, on both sides of the line P-E. Distance P to E should be > 1.5. Move escape closer to fourth? Already set. Let's move fork pivot further from escape: P = (9.4, -2.9)? Distance to E(7.93,-1.16): sqrt(2.16+3.03)=2.28. Balance at (11.2,-1.6): distance P-B = sqrt(3.24+1.69)=2.22. Fork horns reach balance roller at radius ~1.0 → need 1.22 reach toward balance: direction from P to B = (1.8,1.3)/2.22=(0.81,0.585). Horn tip at 1.22 → (10.39,-2.19). Roller radius 1.0 around B → point (11.2-0.81, -1.6-0.585)= (10.39,-2.19) ✓ perfect. Great, so P=(9.4,-2.9) works nicely: fork horns reach the roller edge, and pallet stones on the other side at ~1.1 toward escape: direction P→E = (-1.47,1.74)/2.28 = (-0.645,0.763). Pallets at distance 0.9 from P → (8.82,-2.21) and similar. Escape wheel teeth rim at radius 0.75 from E, the point (8.82,-2.21) is at distance from E: (−0.89? wait 8.82-7.93=0.89, -2.21+1.16=-1.05) → 1.38 from E. Too far. Pallets must be near the escape teeth, within ~0.75-0.9 of E. Hmm, distance P-E = 2.28 means pallets at ~1.4 from P. Let's just place pallet stones at positions computed by interpolation: on the fork arms extending toward escape wheel, tips at distance ~1.5 from P along direction to E: (9.4-0.967, -2.9+1.145) = (8.43,-1.755). Distance from E: (0.5, -0.595) → 0.78 ✓ just at the escape wheel rim. 

Fork shape: an extruded shape: from pivot boss, two prongs going toward escape (with pallet stones at their ends) and a horn toward the balance. Let's construct fork shape via a Shape with points forming an elongated body: a boss circle at P radius 0.45, arms along direction to E, and a fork at the other end. Could construct with a custom polygon. Simpler: build fork from 3-4 meshes? But pallet_fork must be one named mesh. Let's make pallet_fork a single extruded shape built from a polygon outline I define in local coordinates, then rotate the mesh so its "toward escape" direction aligns.

Local frame: fork along +x local. Body: 
- pivot boss at x=0 radius 0.5
- two arms toward +x? Wait the pallets are on the escape side and the fork horns on the balance side, opposite directions. So fork extends both ways: from pivot at x=0, arms go to -x (pallet arms, length 1.5) and fork horns go +x (length 1.2). Total length ~3.0, width ~2.0 for the fork horns.

Shape outline (local, x along fork axis):
Let's define approximate:
- boss circle region around (0,0) radius 0.55.
- pallet arm: rectangle from x=-1.5 to 0, width 0.6, centered on y=0? But two pallet stones need to be at two ends; the pallet arms form a "V" shape: two arms diverging slightly. Real fork: two arms each carrying a stone, with an opening angle. Let's simplify: a single arm from pivot to (-1.5,0) width 0.5, and two small stones placed at (-1.35, ±0.25). Looks acceptable. Actually pallet stones are on opposite sides of the escape wheel's rim, separated circumferentially. In our geometry, the two stones sit at (8.43,-1.755±offset). We can put stones at two positions symmetric about the fork axis. Let's just place stones at distance 1.5 from P with lateral ±0.35.

Fork horns: from pivot going +x to 1.3, forming a "U" opening (two horns with a notch). Shape: outline with a notch at the +x end: points (1.3, 0.9), (1.3, 0.35), (0.9, 0.15), (0.9,-0.15), (1.3,-0.35), (1.3,-0.9), (-0.5,-0.9), (-0.5,0.9). Hmm widths: the fork horns are wide. Let's construct with explicit points:

outline (CCW):
(-1.6, -0.35), (-1.6, 0.35) → pallet arm end (flat)
then up along... hmm the pallet arm goes -x while horns go +x. Shape could be:

points:
pallet arm: (-1.55,-0.3), (-1.55,0.3)
then to boss/body: (0.0,0.3)... Let's do:
  (-1.55, 0.30)
  (-0.2, 0.55)
  (0.6, 0.95)
  (1.35, 0.95)
  (1.35, 0.30)
  (0.75, 0.12)   // notch inner right
  (0.75, -0.12)
  (1.35, -0.30)
  (1.35, -0.95)
  (0.6, -0.95)
  (-0.2, -0.55)
  (-1.55, -0.30)
Then close. That gives a fork with two horns and a notch, plus a pallet arm. Extrude thickness 0.5. Then place pallet stones as two small boxes at (-1.5, ±0.25) rotated? Eh. Or make the pallet arm wide enough to look like it carries stones. I'll add two ruby boxes named pallet_stone_a/b positioned at the arm end, and a guard pin maybe.

Rotate the fork mesh: mesh.rotation.y = angle for the pallet flip. The local +x should point toward the balance. Direction P→B = (0.81, 0.585) → angle in x-z plane: we need rotation about Y that maps local +x to that direction. In Three.js, rotating about Y by θ: (x,z) → (x cosθ + z sinθ, -x sinθ + z cosθ)? Rotation matrix about Y: x' = x cosθ + z sinθ; z' = -x sinθ + z cosθ. So local +x (1,0) maps to (cosθ, -sinθ). Want (0.81,0.585) → cosθ=0.81, -sinθ=0.585 → sinθ=-0.585 → θ = -0.645 rad. We'll compute base rotation from geometry orientation and add pallet angle on top: mesh.rotation.y = baseAngle + pallet. Since local geometry points along +x, baseAngle = atan2(-dz, dx)? Given desired direction (dx,dz): θ = atan2(-dz, dx). Yes.

Similarly gear meshing phase: To look right, wheels must be phased so teeth mesh rather than interpenetrate. Since ratios and angles are given, we can add a phase offset per wheel to roughly align teeth. Honestly exact meshing phase: for two gears meshing, if wheel A rotates by angle a, wheel B rotates by -a * (teethA/teethB) plus phase. The given formulas already encode ratios. We can set initial phase offsets so the teeth align at t=0. Computing exact tooth alignment: for gear A with teeth NA and gear B with NB, meshing along the line of centers. Condition: teeth of one fall into gaps of other. If gear A has a tooth centered along the line of centers, gear B should have a gap centered along that line. With teeth generated at angles i*2π/N starting at angle 0 (a tooth centered at angle 0 in local frame). Then the tooth positions relative to the line-of-centers direction depend on each mesh's rotation.

Let gear A center at origin? We'll set each wheel's mesh.rotation.y = base + rotationFromState where base includes an initial phase. Condition for meshing along the axis direction φ (angle in x-z plane from A to B):
For gear A local tooth at angle i*2π/NA + rotationA (in appropriate sign), one tooth should be at φ_A = direction towards B (or its opposite for internal?). For gear B, a gap center should be at φ_B = direction towards A.
Gap centers in local frame are at (i+0.5)*2π/N.

But our rotation.y sign: teeth angles in geometry space (shape plane) vs world. Geometry rotated by rotateX(-π/2): a point at shape angle α (x=R cosα, y=R sinα) becomes world (R cosα, 0, -R sinα), i.e., world angle in x-z with z as "y-like" coordinate: position angle β where x=R cos β, z=R sin β → β = -α. Mesh rotation.y=θ adds rotation in world: β_world = -α + (?) Let's determine: rotation about Y by θ maps (x,z) to (x cosθ + z sinθ, -x sinθ + z cosθ). A point at world angle β (x=R cosβ, z=R sinβ) maps to angle β' where cosβ' = cosβ cosθ + sinβ sinθ = cos(β-θ), sinβ' = -cosβ sinθ + sinβ cosθ = sin(β-θ). So β' = β - θ. So world angle = β_initial - θ. With β_initial = -α. So world angle = -α - θ.

We want a tooth at world angle φ_B (direction from A to B). Tooth centers α = i*2π/N. World angle of tooth i: -i*2π/N - θ. Set equal to φ_B mod 2π/N... Actually we need some tooth at φ_B: -i*2π/N - θ ≡ φ_B → θ ≡ -φ_B - i*2π/N. Choose i=0 → θ = -φ_B. Hmm but θ also includes animation angle. Let's define mesh.rotation.y = animAngle + phase where phase chosen at t=0. Let's not over-engineer: set phase = -φ_to_neighbor so a tooth points toward neighbor at t=0. For the driven gear, gap center at φ_to_driver: gaps at α=(i+0.5)*2π/N → world angle = -(i+0.5)*2π/N - θ. Set = φ_to_driver → θ = -φ_to_driver - (i+0.5)*2π/N, choose i=0 → θ = -φ_to_driver - π/N.

But animation angles are given by state() formulas, which already incorporate correct ratios (e.g., third = -fourth * fourth.pinion/third.teeth). Wait check: third and fourth mesh: fourth wheel drives third pinion? No: going train is barrel→center→third→fourth→escape. Center wheel drives third pinion; third wheel drives fourth pinion; fourth wheel drives escape pinion. So the driven pinion's angle = -driverAngle * driverTeeth/drivenPinionLeaves. The formulas: third = -fourth * fourth.pinion / third.teeth. Hmm this uses fourth.pinion (leaves of fourth's own pinion) over third.teeth. That's the relation for fourth wheel driving third wheel? Let's check the kinematics with their formula: fourth(t) = 2π tau/60 (one turn/min). third(t) = -fourth(t)*fourth.pinion/third.teeth = -fourth * (10/75). Now which direction matters: In the train, fourth wheel drives escape pinion: escape = -fourth * fourth.teeth/escape.pinion. Their formula escape = -k*2π/30 uses k: escape turns once per 6s = 2π per 6s. fourth turns 2π per 60 s. Ratio 10 = fourth.teeth/escape.pinion = 80/8 ✓. So escape = -fourth * 10. ✓ consistent.

Now third vs fourth: fourth wheel drives third? No. Third wheel drives fourth pinion: fourth = -third * third.teeth/fourth.pinion. Solve third = -fourth * fourth.pinion/third.teeth ✓ matches their formula. Good. So third is the driver of fourth, and their formula for third from fourth is consistent.

center is driver of third pinion: third = -center * center.teeth/third.pinion = -center * 80/10 = -8 center. Their formula: third = -fourth*(10/75); fourth = -third*(75/10) → third = -fourth*10/75. fourth(t) = 2π tau/60; third = -2π tau/60 * (10/75) = -2π tau/450. And center = 2π tau/3600 → -8*center = -16π tau/3600 = -2π tau/450 ✓. Consistent.

barrel = -center * center.pinion/barrel.teeth ✓ (barrel drives center pinion).

So state angles are consistent. Now the phase: since geometry tooth at world angle = -α - θ, and θ = anim + phase. At t=0 anim=0. Choose phase for each wheel to align teeth. But animations: For gear A and B meshing, the relative rotation must satisfy tooth-gap alignment continuously; if the ratio is exact, alignment at t=0 persists. The ratio sign & magnitude are exact, so only need initial phase alignment. Let's compute phases:

For each mesh (wheel or pinion), we need its own phase such that at t=0 teeth are aligned with the meshing partner. Both members of a mesh pair need consistent phase. Let's compute per pair using the rule: For gear with N teeth at pitch radius r (driver or driven), tooth centers should coincide with gap centers of the other along the line of centers. Equivalently: the driver's tooth at the line of centers must align with the driven's gap at the line of centers.

We can compute θ for each gear independently:
- gear at position A meshing with gear at B: want A's tooth center at φ_AB (world angle from A to B); → θ_A = -φ_AB (mod 2π/N_A).
- gear at B: want B's gap center at φ_BA (from B to A); → θ_B = -φ_BA - π/N_B.

But θ values also include animations. Let anim values be from state; at t=0 all zero. So phase_A = -φ_AB, phase_B = -φ_BA - π/N_B.

But wait: a wheel and its own pinion are on the same axis and rotating with different angles (they're different parts of the train: e.g., center wheel rotates with center angle, its pinion also rotates with center angle — actually the pinion is rigidly attached to the wheel's arbor, so they rotate together!). Hmm: center wheel and center pinion rotate together with the same angle center(t). But the prompt says "Each train wheel stores its data in userData: { teeth, pinion, radius, pinionRadius }" and "pinions as separate small toothed parts on the same axis". The pinion attached to the wheel rotates with the same angular velocity (it's on the same arbor). So center_pinion rotation = center(t), center_wheel rotation = center(t). Similarly third_pinion & third_wheel rotate with third(t), fourth_pinion & fourth_wheel with fourth(t), escape_pinion & escape_wheel with escape(t). Yes.

But then phase conflict: center_pinion meshes with barrel (center pinion's phase from barrel mesh), and center_wheel meshes with third pinion (center wheel's phase from third mesh). Since pinion and wheel are on the same arbor and rotate identically, their phases are forced to be equal in rotation — but their tooth counts differ, so we can orient the pinion and wheel independently around the arbor (they're separate parts pressed on the arbor; their relative angular orientation is arbitrary). So we can set different phase offsets for pinion vs wheel. Good: each mesh can have its own phase.

But then for the driven gear's phase rule with gaps, we use rotation angle θ = anim + phase. Since pinion and wheel share anim but differ in phase, that's fine.

Let me compute all phases.

Positions:
barrel B=(-4.2, 0)
center C=(0,0)
third T=(2.5807, 3.6864)
fourth F=(6.7893, 3.0949)
escape E=(7.9281, -1.1552)

Let me recompute exactly with chosen angles:
α1 = 55° → T = 4.5*(cos55, sin55) = 4.5*(0.573576, 0.819152) = (2.58109, 3.68618).
p4 dir angle = -8°: (cos(-8)=0.990268, sin(-8)=-0.139173); times 4.25 = (4.20864, -0.59149). F = (6.78973, 3.09470).
escape dir angle = -75°: (cos(-75)=0.258819, sin(-75)=-0.965926); times 4.4 = (1.13880, -4.25007). E = (7.92853, -1.15537).

Good.

Mesh pairs:
1. barrel wheel (72T, r3.6) at B ↔ center pinion (12L, r0.6) at C. Distance 4.2 ✓.
   φ_BC (from barrel to center) = 0° (direction +x). 
   barrel phase = -0 = 0. (tooth center toward center)
   center pinion: gap center toward barrel φ_CB = 180° = π. phase = -π - π/12 = -(π + π/12) = -(13π/12)? Wait formula θ_B = -φ_BA - π/N_B. N=12. φ_BA = π. θ = -π - π/12 = -13π/12. Mod 2π/N = π/6. -13π/12 mod π/6: -13π/12 = -13π/12; add multiples of π/6 (=2π/12): -13π/12 + 14π/12 = π/12. Hmm let's just use the raw value; rotation can be any real. Fine.

2. center wheel (80T r4.0) at C ↔ third pinion (10L r0.5) at T. φ_CT = atan2 in x-z: direction (2.58109, 3.68618). World angle convention: x = R cos β, z = R sin β → β = atan2(z, x) = atan2(3.68618, 2.58109) = 55°. 
   center wheel phase = -55° = -0.95993 rad.
   third pinion: φ_TC = 55°+180° = 235°; phase = -235° - 180°/10 = -235° - 18° = -253°. 

3. third wheel (75T r3.75) at T ↔ fourth pinion (10L r0.5) at F. Direction T→F = F-T = (4.20864, -0.59149) → angle = -8°. 
   third wheel phase = -(-8°) = +8°.
   fourth pinion: φ_FT = 172°; phase = -172° - 18° = -190°.

4. fourth wheel (80T r4.0) at F ↔ escape pinion (8L r0.4) at E. Direction F→E = (1.13880, -4.25007) angle = -75°. 
   fourth wheel phase = +75°.
   escape pinion: φ_EF = 105°; phase = -105° - 180°/8 = -105° - 22.5° = -127.5°.

Escape wheel (15T) drives pallet fork; no tooth phase needed (visual). Escape wheel phase: arbitrary, set 0 or align half-tooth with pallets. Escape wheel anim angle = -k*2π/30; plus phase to place teeth nicely at pallets. Just set 0.

Note: The animation angles for the wheels are as in state. The pinion shares the same anim angle as its wheel (rigid). But the pinion phase differs. So mesh.rotation.y = anim + phase for each.

Hmm wait — check consistency: if pinion and wheel share the same anim, then the ratio between pinion and wheel is 1 (correct, same arbor). Good.

However there's an issue: the phase rule for driven gear uses rotation θ_B; but the anim angle is not zero at t>0. The alignment condition: for the pair to stay meshed, need θ_A(t) = ... Actually the ratio is enforced by the state formulas: e.g., center wheel angle vs third pinion angle: third = -center*(80/10) = -8 center. The pinion's anim is third(t) = -8 center(t). The tooth passing frequency relative to mesh: for gear A (N_A) rotating θ_A and gear B (N_B) rotating θ_B, meshing requires N_A θ_A = -N_B θ_B + const. Check: N_centerwheel * center = 80*center; N_thirdpinion * third = 10 * (-8 center) = -80 center. So N_A θ_A = -N_B θ_B ✓. Great, ratios are exact. So constant is 0 and phase alignment computed at t=0 persists. 

Similarly barrel (72) & center pinion (12): barrel anim = -center*(12/72) = -center/6; 72*barrel = -12 center; center pinion anim = center; 12*center → 72*barrel = -12*center ✓.
Third wheel (75) & fourth pinion (10): third anim = -fourth*10/75; 75*third = -10 fourth; fourth pinion anim = fourth; 10*fourth → ✓.
Fourth (80) & escape pinion (8): 80*fourth vs escape anim = -10 fourth → 8*(-10 fourth) = -80 fourth ✓.

Great.

Now pinion placement: same axis, at a lower y than its wheel (as discussed). Pinion mesh position y = wheel plane - 0.55.

Levels (y):
plate top 0.
barrel: y=1.0 (teeth ring); mainspring inside barrel at y=1.15; barrel arbor.
center pinion y=1.0; center wheel y=1.6.
third pinion y=1.6; third wheel y=2.2.
fourth pinion y=2.2; fourth wheel y=2.8.
escape pinion y=2.8; escape wheel y=3.4.
pallet fork y=3.4.
balance roller y=3.4; balance wheel y=4.6; hairspring y=4.25.
cock y=4.9.
bridges y=3.9? They must clear the wheels; they're above escape wheel (3.4 + thickness/2 ~ 3.6). Bridge at y=3.9 with thickness 0.5 → bottom 3.65. OK.

Pinion thickness 0.7 centered at plane: from y=0.65 to 1.35 for center pinion; the barrel teeth at y=1.0 thickness 0.6 (0.7..1.3). Fine, they mesh within.

Wheels thickness 0.5.

The center wheel at y=1.6 (from 1.35 to 1.85) and third pinion at y=1.6 — same plane ✓. Third wheel at 2.2, fourth pinion at 2.2 ✓. Fourth wheel 2.8, escape pinion 2.8 ✓.

Hands: minute hand on center arbor above plate, at y=5.4? But bridge at 3.9 and cock 4.9. Hands should be above everything: minute hand at y=6.0 attached to center; hour hand at y=6.4; seconds hand on fourth arbor at y=5.6? Wait fourth wheel is at (6.79,3.09) so the seconds hand at that axis, at y=5.6. Hmm hands are usually on the dial side (below the plate when movement viewed from back). But here "the movement lies in the x-z plane" and we view from above; put hands above so visible. Fine.

Actually to look realistic maybe put hands above plate at high y. But then camera sees hands covering wheels. Realistically in a movement, the dial side is opposite. The prompt asks for hands driven; we can place them above at y=6.5, semitransparent? They'd obscure. Put them above and thin; view from above sees them over the plate. Hmm, that could hide the train.

Alternative: place hands BELOW the plate (dial side, y=-1.5 to -2), so the movement seen from above shows the mechanism and hands are hidden under plate. But then hands not visible → the prompt wants second/minute/hour hands measurable but doesn't explicitly require them visible? "Rotate every wheel, pinion, the fork, the balance and the hands with the angles from state()". It says hands exist. Better visible.

Compromise: put the hands above, but the camera view at an angle so hands are seen floating above; they'll partially cover. Use thin hands and dark blue steel. Or make them transparent-ish. I'll place hands at y=6.2, with a small dial ring? No dial. It might look odd but acceptable.

Hmm, maybe better: make the hands mounted below the plate is physically correct for a movement (dial side). But the camera looks from above so we don't see them. I could add a second camera view? No.

Let me instead place hands above the plate at y = 6.5, thin, and camera from a low angle so hands are seen edge-on-ish... Camera from above and front at ~40° elevation. Hands will be seen as bars over the plate. They'd hide parts of wheels. Use minimal width (0.4 mm) and length proportional to radius. Acceptable.

Alternatively, hands mounted on the underside, and add a small "dial side" camera? No, only one camera.

I'll go with hands above, and make the hour/minute hands slender. Also place them at y=6.2 above the cock (4.9), so they float. There's no dial, looks like a skeleton watch. Fine.

Motion works: cannon pinion on center arbor at y=4.2 (above center wheel). cannon pinion is a small gear with teeth? It meshes with minute wheel. Real cannon pinion has teeth (like 10-12) driving minute wheel (typically 36 teeth?), minute wheel pinion drives hour wheel? Actually motion works: cannon pinion (on center) → minute wheel (wheel+pinion); minute pinion drives hour wheel (36T?) Let's simplify: cannon_pinion (12 teeth, r 0.6) at center (0,0) y=4.4; minute_wheel (36 teeth, r 1.8) at distance 2.4 from center; hour_wheel (36 teeth, r 1.8) meshing with minute wheel's pinion? Hmm. The ratio hour:minute = 1/12. Motion works: cannon pinion 10 → minute wheel 30 (ratio 3), minute wheel pinion 10 → hour wheel 40 (ratio 4) → total 12. Let's set cannon_pinion 10T r0.5, minute_wheel 30T r1.5 with its own pinion 10 leaves r0.5; hour_wheel 40T r2.0. Distance cannon-minutewheel = 0.5+1.5 = 2.0. Minute pinion (0.5) meshes hour wheel (2.0) → distance 2.5. But hour wheel and cannon pinion are on the same axis? Hour wheel is coaxial with center (hour hand on hour wheel). Yes hour wheel rides on the center arbor (around cannon pinion). So hour wheel at center (0,0), and minute pinion must mesh with hour wheel: distance from minute wheel center to hour wheel center = 2.0; minute pinion radius 0.5 + hour wheel radius 2.0 = 2.5 ≠ 2.0. Conflict. Need to choose geometry: minute wheel center distance = cannonPinionR + minuteWheelR = 0.5 + 1.5 = 2.0 from center. Then minute pinion (on same minute wheel axis) must mesh hour wheel at center: distance 2.0 = minutePinionR + hourWheelR = 0.5 + 1.5. So hour wheel radius must be 1.5. Then hour wheel teeth 30 at module 0.1? Then ratio: cannon 10 / minutewheel 30 = 1/3; minute pinion 10 / hour wheel 30 = 1/3 → total 1/9, not 12. Need 12: cannon teeth/minute teeth * minutePinion/hourWheelTeeth = 12. With geometry constraints: minuteWheelR + cannonPinionR = d and minutePinionR + hourWheelR = d, with module 0.1: minuteWheelT/2*0.1 + cannonPinionT/2*0.1 = d; hourWheelT/2*0.1 + minutePinionT/2*0.1 = d.

Choose cannon 12T (r0.6), minute wheel 36T (r1.8) → d=2.4. Ratio1 = 3.
Minute pinion 10L (r0.5) → hour wheel r = 1.9 → teeth 38. Ratio2 = hourWheelTeeth/minutePinion = 38/10=3.8 → total 11.4. Not 12.
Try minute pinion 9 (r0.45) → hour r = 1.95 → teeth 39 → ratio 39/9 = 4.333 → total 13.
Try cannon 12, minute wheel 48 (r2.4) → d=3.0, ratio1=4. minute pinion 12 (r0.6) → hour r=2.4 → 48 teeth → ratio2=4 → total 16.
Try target total 12 with d equal: R1 = m1/c1 = minuteT/cannonT; R2 = hourT/minPinionT. Need R1*R2=12. Geometry: d = 0.05*(cannonT + minuteT) = 0.05*(minPinionT + hourT).
So cannonT + minuteT = minPinionT + hourT, and (minuteT/cannonT)*(hourT/minPinionT)=12.

Pick cannonT=12, minuteT=36 → sum 48, R1=3. Then hourT+minPinionT=48 and hourT/minPinionT=4 → hourT=38.4, not integer. Use minPinion=10, hourT=40 → sum 50 ≠ 48. Need sum 48: minPinion=9.6. Hmm.

Pick cannonT=10, minuteT=30 → sum 40, R1=3. Need hourT/minPinion=4 and hourT+minPinion=40 → hourT=32, minPinion=8 ✓ integers! So: cannon pinion 10T (r=0.5), minute wheel 30T (r=1.5), d=2.0; minute pinion 8L (r=0.4), hour wheel 32T (r=1.6), d=2.0 ✓ (0.4+1.6=2.0). Ratio = (30/10)*(32/8) = 3*4 = 12 ✓. 

So:
- cannon_pinion 10T at center, y=4.0? cannon pinion sits above center wheel on the center arbor, y=3.9... Let's put cannon pinion y=4.2.
- minute_wheel at (0+2.0, 0) = (2.0, 0)? It would overlap third wheel etc but at different height. Position minute wheel at (2.0, 0.0), y=4.2. Its pinion at (2.0,0) y=3.9? Then hour wheel at center (0,0) y=4.6? Hour wheel r=1.6 at center; cannon pinion r=0.5 at center below it. Hmm hour wheel is coaxial with cannon pinion: hour wheel at y=4.6, cannon pinion at y=4.2, but then the minute pinion (at minute wheel axis, y=?) must mesh with hour wheel at y=4.6 — so minute pinion y=4.6, while minute wheel at y=4.2 with cannon pinion y=4.2. So: cannon pinion y=4.2, minute wheel y=4.2 (mesh), minute pinion y=4.6, hour wheel y=4.6 (mesh). Works. Distance from center to minute wheel = 2.0.

But hour wheel at center r=1.6 at y=4.6 will overlap the train visually from above, but at high level; the cock at 4.9 and balance 4.6.

Hands: hour hand attached to hour wheel at y=5.0; minute hand attached to cannon pinion/center arbor at y=5.4; seconds hand on fourth arbor y=5.4? These would be above the hour wheel etc. Hands then at 5.0-5.5. Camera sees them. Hmm minute hand must be on center axis; hour hand center axis too. Both are at center; minute hand above hour hand. Minute hand length 8 mm, hour hand 6 mm? Real 6497 hands proportion. Make minute hand 8, hour hand 6.2, seconds hand on fourth axis length 3.

But the hands would be huge relative to 25mm plate. Fine.

Hmm, hands above the train would hide lots of the mechanism. The user wants to see the mechanism. Maybe make hands at low opacity? No. Alternatively put hands on the underside (dial side) and don't show. But "rotate the hands" — they can be under the plate, unseen, still rotated. Tests likely check state() only. Visual: mechanism visible is priority. But the prompt explicitly mentions a text label near each main part; hands maybe not labeled.

I'll place hands at y=6.2 above, slender, and camera at an oblique angle so they read as floating above. They will cover some area but with thin arms it's ok. Also the explode view separates.

Hmm, actually maybe better to put the hands below the plate at y=-1.6 ("dial side") and additionally have thin "hand indicators" above? No, keep one set.

Let me instead place hands ABOVE but make them wire-thin (0.25 mm wide) blue steel, and the minute hand long. It's like a skeleton watch — looks good.

Let me reconsider the y heights to keep total compact: plate 0..-1, wheels 1..3.4, bridges 3.9, motion works 4.2..4.6, cock 4.9, hands 5.2..5.6. Camera sees all.

Camera target (2.5, 3, 0.5); camera at (2.5, 20, 22)? The scene is 25×16 mm; need distance ~ 30 for fov 35. Set camera position (4, 24, 20), lookAt target (1.5, 2.5, 0.5). Distance sqrt(2.5²+21.5²+19.5²) ≈ 29. FOV 35 → vertical extent at 29 ≈ 2*29*tan(17.5°)=18.3 mm. Hmm the plate is 16 mm in z and 25 in x; aspect ratio ~1.6 wide. Vertical extent 18 mm covers z=16 rotated... The plate projected could be larger due to tilt. Let's use fov 38 and distance ~32. Camera (3, 26, 22), target (1.5,2,0.5): distance sqrt(1.5²+24²+21.5²)= sqrt(2.25+576+462)=32.3. Vertical extent = 2*32.3*tan(19°)=22.2 mm good. Horizontal 22.2*1.6=35 mm covers 25 mm with margin.

Explode: each part moves away from center along its own direction, f in [0,1]. Implement `explode(f)` sets a factor, and each part's position = base + dir * f * dist. Store basePos and explodeDir per part. Directions: compute from the movement center (e.g., (2.5, 0, 0.5)) to the part's base position, normalized, plus vertical lift proportional. Use a stored userData.base and dir. Apply immediately, animate on E key.

Implementation plan:

Create a container group `movement`? Parts need individual meshes in parts array. Positions: I'll create meshes with position set to absolute world coords. For wheels, the mesh position is at the axis (x, y, z) and rotation.y animates. Good.

Explode direction: For each part, store `home` (Vector3 clone) and `dir` (normalized from center with some y component). When explode(f): position = home + dir * (f * amount). Amount scaled by part's distance or fixed 15 mm. Let's set displacement = f * (8 + distance*1.5)? Simpler: dir * f * 10, plus vertical: dir includes y component. Ensure assembled view unchanged at f=0.

But for the hairspring with scaling breathing, position changes by explode but the mesh origin scaling still fine.

Hands: rotate about their axis; they are meshes positioned at axis with geometry offset (built along +x from origin). Rotating .rotation.y works if geometry is built so the hand extends in +x direction from origin. Then hand angle = -timeAngle? Let's determine: a hand pointing at local +x (1,0,0); mesh.rotation.y=θ maps to world (cosθ, 0, -sinθ). We want hand angle on dial to correspond to time: the prompt just says rotate with the angles from state. So set rotation.y = -angle (or +angle). Since world angle β = -θ for a point at local angle 0? From earlier: world angle = β_local - θ. For hand at local β=0, world = -θ. So rotation.y = -angle gives world angle = angle. Let's use rotation.y = -angle so hands sweep in the mathematical +angle direction. For wheels we computed world tooth angle = -α - θ, so using rotation.y = anim + phase gives tooth angle = -α - anim - phase. Wheel "angle" from state is effectively a rotation about Y with sign -? Honestly the wheel rotation direction sign doesn't matter much visually, but consistency matters for meshing phases (computed with the same convention). Let's define mesh.rotation.y = -(anim) + phaseAdjust? Let's redo.

We want wheel's visual rotation angle to be anim (in some sense). Define rotation.y = -anim + phase where phase chosen accordingly. Then world tooth angle = -α - (-anim + phase) = anim - α - phase. This means at t=0, tooth angle = -α - phase; and as anim increases, all teeth rotate by +anim in world angle β (counterclockwise in x-z plane when viewed from +y? whatever).

Meshing condition with world angles: gear A tooth at world angle = animA - α_A - phase_A; gear B gap at world angle = animB - (β_B gap) - phase_B where gaps α=(i+0.5)*2π/N... hmm careful: gap centers in geometry local at α_gap = (i+0.5)*2π/N. World = anim - α_gap - phase.

Condition at t=0: A tooth at φ_AB: anim=0 → -α_A - phase_A ≡ φ_AB. Choose α_A=0 (tooth 0) → phase_A = -φ_AB. Same as before. B gap at φ_BA: -α_gap - phase_B = φ_BA with α_gap=π/N_B → phase_B = -φ_BA - π/N_B. Same as before. Good, and the continuous relation: N_A*animA = -N_B*animB holds, so the condition persists. 

So use mesh.rotation.y = -anim + phase, with phase formulas above. Let me verify the continuous alignment: A tooth world angle = animA - α_A - phase_A. B gap world angle = animB - α_gapB - phase_B. We need (animA - α_A - phase_A) - (animB - α_gapB - phase_B) = const... At t=0, both equal the respective φ (which differ by π mod tooth angular positions). Meshing condition in terms of "tooth passing": For gears, tooth of A at angle position θ_A_world and gap of B at θ_B_world along the line: need θA ≡ φ_AB and θB ≡ φ_BA - something. Actually simpler: the alignment condition is that when a tooth of A is at the line of centers, a gap of B is at the line of centers. That's an event-based condition. With continuous rotation, condition is N_A*θ_A_rotation = -N_B*θ_B_rotation + const, which holds. The initial phase alignment ensures const matches. So yes.

But wait φ_AB and φ_BA are opposite directions: φ_BA = φ_AB + π. For A, tooth at world angle φ_AB. For B, gap at world angle φ_BA = φ_AB+π. Right.

Using anim signs as given: anim values are the state() angles. E.g., third = -fourth*(10/75). Then N_thirdwheel(75)*third = 75*(-10/75 fourth) = -10 fourth = -N_fourthpinion*fourth ✓ (N=10, anim=fourth). Good.

Then also pinion anim = wheel anim (same arbor) ✓.

Now, for the wheel itself and its own pinion, the pinion has different phase; both rotate with the same anim. But the pinion meshes with the previous wheel: e.g. center pinion meshes with barrel. Center pinion anim = center (same as center wheel anim). Check relation with barrel: N_barrel*barrel_anim = 72*(-center/6)= -12 center = -N_pinion*center ✓.

Good.

Now compute phases numerically in code:

function phaseForTooth(phiAngle, N): return -phiAngle (mod?) — no need to mod, just use.
function phaseForGap(phiAngle, N): return -phiAngle - Math.PI/N.

Compute φ angles using Math.atan2(dz, dx).

Pairs:
- barrel (tooth) toward center: φ = atan2(0-0, 0-(-4.2)) = 0. phase_barrel = 0.
- center pinion (gap) toward barrel: φ = π. phase_cp = -π - π/12.
- center wheel (tooth) toward third: φ = atan2(Tz - Cz, Tx - Cx) = atan2(3.68618, 2.58109) = π*55/180 ≈ 0.95993. phase_cw = -0.95993.
- third pinion (gap) toward center: φ = atan2(-3.68618, -2.58109) = -π + 0.95993 = -2.18166 (or equivalently 235°). phase_tp = -(-2.18166) - π/10 = 2.18166 - 0.31416 = 1.8675.
- third wheel (tooth) toward fourth: φ = atan2(Fz-Tz, Fx-Tx) = atan2(-0.59149, 4.20864) = -0.13985 rad (-8°). phase_tw = 0.13985.
- fourth pinion (gap) toward third: φ = 180°-8° = 172° = 3.00175 rad. phase_fp = -3.00175 - π/10 = -3.31591.
- fourth wheel (tooth) toward escape: φ = atan2(-4.25007, 1.13880) = -1.30900 rad (-75°). phase_fw = 1.30900.
- escape pinion (gap) toward fourth: φ = 105° = 1.83260. phase_ep = -1.83260 - π/8 = -1.83260 - 0.39270 = -2.22530.

Fine. We'll compute these in code from positions rather than hardcoding — better and guarantees consistency. Use helper functions.

Now geometry details.

makeGearShape(teeth, pitchRadius, holeSpec?) returns Shape.

Let me write:

function gearOutline(teeth: number, pitchR: number, module: number): THREE.Vector2[] {
  const tipR = pitchR + module * 0.85;
  const rootR = pitchR - module * 1.0;
  const p = Math.PI * 2 / teeth;
  const pts: THREE.Vector2[] = [];
  for (let i = 0; i < teeth; i++) {
    const a = i * p;
    // tooth centered at a
    pts.push(new THREE.Vector2(rootR*Math.cos(a - 0.30*p), rootR*Math.sin(a - 0.30*p)));
    pts.push(new THREE.Vector2(tipR*Math.cos(a - 0.17*p), tipR*Math.sin(a - 0.17*p)));
    pts.push(new THREE.Vector2(tipR*Math.cos(a - 0.10*p), tipR*Math.sin(a - 0.10*p)));
    pts.push(new THREE.Vector2(tipR*Math.cos(a + 0.10*p), tipR*Math.sin(a + 0.10*p)));
    pts.push(new THREE.Vector2(tipR*Math.cos(a + 0.17*p), tipR*Math.sin(a + 0.17*p)));
    pts.push(new THREE.Vector2(rootR*Math.cos(a + 0.30*p), rootR*Math.sin(a + 0.30*p)));
  }
  return pts;
}

Note the polygon connects root end of tooth i (a+0.30p) to root start of tooth i+1 (a+p-0.30p = a+0.70p) — a straight chord at root radius, slightly cutting in. Acceptable.

For pinions (small), module = 0.1, radius = m*leaves/2. For 8 leaves, r=0.4, tip 0.485, root 0.3. Tooth angular width 0.10p at tip — very narrow tips; fine.

Also pinions in real watches have "leaves" that are more like helical; simplify.

Wheel shape holes: 5 crossing holes. For radius R, inner 0.35R, outer 0.88R? Let's choose: rIn = 0.34R, rOut = 0.86R. Number of holes 5, each hole spans 0.62 of sector, spokes 0.38. Hole angular span φ = (2π/5)*0.62 = 0.779. Start angle for hole j: j*(2π/5) + (2π/5)*0.19. Then outer arc from a to a+φ, inner arc back.

But note: for wheels with small radius (escape wheel 0.75), holes would be tiny; still ok. For pinions skip holes.

The gear outline tips at tipR = R+0.085. So outer hole radius 0.86R is within rootR = R-0.1? rootR=R-0.1; 0.86R < R-0.1 for R>0.71. For R=0.75: 0.645 < 0.65 ✓ borderline. Fine.

Make hub: the inner region is solid (rIn 0.34R), plus spokes. Good.

Extrude settings: depth = thickness, bevelEnabled true, bevelThickness 0.015, bevelSize 0.015, bevelSegments 2, curveSegments maybe 8? ExtrudeGeometry has curveSegments for curves; our shapes are polygons so no curves. Fine.

Material for wheels: steel polished: MeshPhysicalMaterial({ color: 0xd8dde2, metalness: 1, roughness: 0.18, envMapIntensity: 1.2, clearcoat: 0.3 }).

Brass: color 0xd4a94a or gold 0xc9a227, metalness 1, roughness 0.25.

Perlage plate: map = perlage texture, color slightly warm gray-gold. Use `metalness: 0.9, roughness: 0.35` with map. Since map color multiplies, use a bright-ish texture.

Geneva stripes bridge: texture with stripes, metalness 1, roughness 0.25.

Environment: RoomEnvironment from 'three/addons/environments/RoomEnvironment.js', PMREMGenerator. scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture. Also set scene.background to dark color (0x0a0a0c) or use a gradient via background? Dark background + fog? Use scene.background = new THREE.Color(0x090a0c).

Lighting: directional key light with shadows (castShadow, shadow map size 2048, shadow camera bounds), a large soft fill (rect area light? RectAreaLight needs RectAreaLightUniformsLib from addons; simpler use another directional/point with low intensity), rim light. Use HemisphereLight? Env map already lights. Let's add:
- key: DirectionalLight(0xfff4e6, 2.5) at (10, 20, 12), castShadow.
- fill: DirectionalLight(0xbcd4ff, 0.8) at (-15, 12, -8).
- rim: DirectionalLight(0xffffff, 1.5) at (-6, 10, 18) maybe.
- ambient 0.2.

Shadows: renderer.shadowMap.enabled, type PCFSoftShadowMap. Wheels castShadow, plate receiveShadow.

Post-processing: BokehPass requires EffectComposer, RenderPass. BokehPass from 'three/addons/postprocessing/BokehPass.js'. TypeScript types? addons in @types/three? The `three/addons/...` import works if @types/three is installed (three has types for addons under 'three/examples/jsm'?). Hmm, with `tsc --strict` compiling, imports from 'three/addons/...' resolve if there are type declarations. Modern three (0.16x) publishes types? The `three` package includes its own types in recent versions (types folder) and addons JS files with declarations in `three/examples/jsm/...`? There's a `three/addons` export map, and types for addons are in `@types/three` (for older) or bundled? For safety, this is a known pattern in these tasks: import OrbitControls from 'three/addons/controls/OrbitControls.js'; import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'; import { BokehPass } from 'three/addons/postprocessing/BokehPass.js'; These are commonly accepted and compile with @types/three installed. But BokehPass types exist? In @types/three, BokehPass exists. Let's include BokehPass but be careful with typing: composer.addPass(new BokehPass(scene, camera, { focus: ..., aperture: ... })). The constructor options type is `BokehPassParamters` with focus, aperture, maxblur? In newer three, BokehPass constructor options: { focus, aperture, maxblur }. Type: `BokehPassParamters`. Passing object with numeric fields works.

Risk: type errors for addons. Keep it minimal: OrbitControls and RoomEnvironment and BokehPass. If strict compile issues arise, I can avoid BokehPass to reduce risk. The prompt says "a shallow depth of field is welcome (e.g. BokehPass)" — optional. I'll include BokehPass; it's part of addons with types in @types/three (BokehPass declared). Hmm, in recent three types, BokehPass exists at 'three/examples/jsm/postprocessing/BokehPass.js'; the 'three/addons/' path mapping in @types/three? @types/three declares modules for 'three/examples/jsm/...' but the 'three/addons/...' path is a package export; TypeScript resolution for 'three/addons/postprocessing/BokehPass.js' uses package exports? If the three package has types? Hmm risk.

Given the environment presumably supports these imports (the instructions explicitly say addons from 'three/addons/...'), I'll use them.

To reduce risk, I'll guard with `as any` casts if needed... but casting `new BokehPass(...)` returns typed. Use `const bokeh = new BokehPass(scene, camera, { focus: 24, aperture: 0.0002, maxblur: 0.01 });` There might be a type mismatch since options are `{focus?: number; aperture?: number; maxblur?: number}`. Fine.

Also `composer.setSize` and `renderer.setAnimationLoop(() => { step; composer.render(); })`.

Careful: BokehPass includes its own render targets; needs renderer size updates.

Alternatively use `renderer.render(scene, camera)` and fake DOF via fog? Simpler and safer. But quality... I'll include BokehPass, and if types differ, fallback. Since we can't test, choose the safer route? The grader may run tsc. Addons type availability: In three r160+, the package ships `types/three.d.ts`? Actually three npm package includes `build/three.module.js` and no types; types come from @types/three, which has:
- `three/examples/jsm/controls/OrbitControls.d.ts`
- `three/examples/jsm/environments/RoomEnvironment.d.ts`
- `three/examples/jsm/postprocessing/BokehPass.d.ts`
And the `three/addons/*` mapping is provided by package.json exports in `three`, not by types. TypeScript module resolution with NodeNext would map `three/addons/...` via exports? @types/three defines `declare module 'three/addons/...'`? I recall @types/three has a `three/addons` path? Not sure. Many code samples use 'three/addons' and work in bundlers. For tsc, resolution might fail: "Cannot find module 'three/addons/controls/OrbitControls.js'".

Given the hard requirement "must compile with tsc --strict zero errors", I should minimize risk. But instructions require addons from 'three/addons/...' — so presumably the checking environment resolves them. The instruction is explicit: "Addons from 'three/addons/...'". So use that path. I'll use OrbitControls and RoomEnvironment; maybe skip BokehPass to reduce API type risk (it's optional). But shallow DOF is "welcome" not required. I'll skip BokehPass? Hmm, I'd like DOF for realism. Could implement DOF with CSS? No.

Risk of BokehPass types: parameter object has specific type `BokehPassParamters` maybe without maxblur. Passing extra properties in object literal to a typed parameter → excess property check error in strict. To avoid, use `{ focus: 26, aperture: 0.00015 }` only — both known. Actually the declaration in @types/three:

```ts
export class BokehPass extends Pass {
    constructor(scene: Scene, camera: Camera, params: { focus?: number; aperture?: number; maxblur?: number });
    ...
}
```
I believe it's inline object type with focus, aperture, maxblur. So `{ focus: 26, aperture: 0.00015, maxblur: 0.008 }` is fine. But exact declaration may vary. I could cast: `new BokehPass(scene, camera, { focus: 26, aperture: 0.00015, maxblur: 0.008 } as any)`. But `as any` on the object avoids excess property checks. That's safe for tsc regardless of exact option type? If the params type requires certain props and we pass `any`, no error. Yes, `as any` makes it fine. But if constructor itself has different signature, still fine because 3 args.

Hmm, if types declare no BokehPass at all, import fails. But that's an addons path issue.

I'll use BokehPass with `as any` options.

Actually, EffectComposer/ RenderPass from 'three/addons/postprocessing/EffectComposer.js' and 'RenderPass.js'. Types exist. Fine.

But BokehPass renders scene again? It uses its own depth render and blend. Fine.

However, shadows + bokeh: fine.

One issue: BokehPass expects camera near/far and focus in world units. Our scene ~mm units, camera at 30 mm. focus=32, aperture ~0.0005? In BokehPass, aperture is like camera aperture; depth blur computed with focus/aperture. Small scene: focus 32. Let's set aperture 0.002, maxblur 0.01. It's fine.

Maybe skip composer and use bokeh? Let's include it but ensure resize sets composer size.

Text labels: "A text label near each main part (canvas texture or DOM is fine)." I'll create sprite labels with canvas textures using THREE.Sprite. Each label is a sprite with CanvasTexture, positioned near its part. Sprites don't need to be in parts array (but they are Object3D; could include with names? The parts array must contain at least 40 meshes including named ones; sprites can be added to scene but not parts). Labels: create for barrel, center, third, fourth, escape, balance, pallet fork, crown, etc. Use makeLabel(text, position). Sprite scale ~ 2.5 x 0.6 mm. Camera-facing.

Sprite material with map CanvasTexture, transparent, depthTest false? If depthTest false, labels always visible; but may clutter. Use depthWrite false, depthTest true? Labels near parts, above them at y=8, will be visible. Place labels at y=7.5 floating above each part, small. Hmm sprites at y=7.5 with scale 2.2x0.55 mm, readable at distance 32 mm? 0.55 mm tall at 32 mm with vertical FOV 38° → 0.55/22 ≈ 2.5% of screen height ≈ 25 px at 1000px. Readable-ish. Make font 48 on 256x64 canvas, scale 3x0.75 mm. 3.4% → 34 px. Good.

Labels may overlap. Place them thoughtfully: each label above its part at y=7. Also exploded view moves parts but labels stay; fine.

Actually labels should move with parts? "near each main part" — I'll attach label sprites to parts? If attached as child of a wheel, the sprite position would rotate with the wheel (bad). Instead attach label to a group that holds position only, and update positions when exploded? Simplest: labels static in assembled positions; on explode they stay. Acceptable.

Hmm, if parts move away, labels would be wrong. I'll update label positions in explode by using same displacement dir but scaled? Could store label base + dir. Let's just do: labels are placed at fixed positions above scene and not tied. Fine.

Better: attach labels to a separate group and update with explode factor using the same displacement as part? I'll store an array of {sprite, base, dir} and update in explode. Let's do simple: label positions computed from part home + offset up 3.5 mm; on explode, move label with part displacement (dir*f*10) too. Good.

Now the crown, stem, setting lever, click, ratchet wheel:
- crown: a knurled cylinder at the left edge (or right). Winding crown outside the plate at x=-10.5, y=1.5? Wait the crown is on the stem which extends horizontally into the movement. Stem along x direction at y=1.0, z=0? Hmm the crown axis should be horizontal (along the stem) while all wheel axes vertical. The stem is horizontal; crown rotates about the stem axis (horizontal). That's fine: "all wheel axes are vertical" applies to wheels.

Place stem from plate edge at (-10.0, 1.1, 0) outward to (-14, 1.1, 0), crown at (-14.6, 1.1, 0) axis along x. The crown is a cylinder rotated so its axis is x: CylinderGeometry default axis y; rotate z by π/2 to align x. Crown knurled: use a gear-like shape? Simpler: cylinder with fluted sides via a torus? Use a gear-like extruded? Let's make crown a cylinder with radial flutes as a torus? Simplify: cylinder (radius 2.2, height 1.6) with a shape extruded along axis? Could use makeGear-like shape extruded along its axis (horizontal) with many teeth (e.g., 24) — that's a fluted crown! Use gear geometry with 20 teeth, radius 2.2, then rotate to horizontal. Extruded shape axis is z; rotateX(-π/2) makes axis y; then to make axis x rotate about z? Let's just create geometry and apply rotations: after rotateX(-π/2), the wheel lies horizontal (axis +y, thickness along y). To make it vertical along x: rotate geometry about z by π/2: axis y→ -x? rotation about Z by π/2: (x,y,z) → (-y, x, z). Axis y → -x. Fine, thickness along x. Then the crown mesh sits at (-14.6, 1.1, 0). Its userData could store teeth. Name "crown". Add a knurled cap.

- stem: cylinder along x from plate to crown: CylinderGeometry radius 0.35 height 5, rotated to x axis. Name "stem".
- ratchet wheel: on barrel arbor above barrel: a gear with 30 teeth (ratchet) at y=2.6 above mainspring barrel? Real ratchet wheel is on the barrel arbor, above the barrel bridge at y≈3.8. Place ratchet_wheel at barrel axis (-4.2,0) y=3.9? But bridge is at 3.9 too. Let's put ratchet at y=3.6, bridge at 3.9 above it. Ratchet wheel has sawtooth teeth (asymmetric). Use gear shape with 24 teeth, or a custom sawtooth. I'll use makeGearShape with 24 teeth but with asymmetric teeth? Fine, add name ratchet_wheel, material steel blued? Ratchet wheel often steel.
- click: small lever resting on ratchet teeth, at (-5.8, 1.4) y=3.6. Build as extruded shape (a small pawl). Name "click".
- setting_lever: a lever near stem at plate edge, y=0.4 (on dial side) at (-9.0, 1.0). Build extruded shape small L. Name setting_lever.

- mainspring_barrel: the barrel drum: a mesh composed of a cylinder wall + teeth ring? Two meshes? Name mainspring_barrel as one mesh. Could use a gear shape with holes? The barrel is a drum: a hollow cylinder with teeth on the outside. Make it as extruded gear shape with a large hole (the drum opening) → looks like a ring with teeth. That's the barrel wall. Then mainspring inside. Use gear shape with 72 teeth r=3.6, hole radius 2.4 (annular ring). Extrude depth 1.4. Name mainspring_barrel. It has userData {teeth:72, pinion:0, radius:3.6, pinionRadius:0}.

Wait requirement: "Each train wheel stores its data in userData: { teeth, pinion, radius, pinionRadius } (teeth of the wheel, leaves of its own pinion, pitch radii in mm)." So barrel userData needs pinion: 0 and pinionRadius: 0. center: {80, 12, 4.0, 0.6}; third {75,10,3.75,0.5}; fourth {80,10,4.0,0.5}; escape {15,8,0.75,0.4}. Good. Barrel {72, 0, 3.6, 0}. Hmm "barrel.teeth / center.pinion between 4 and 10" ✓ 72/12=6.

- mainspring: a spiral ribbon inside barrel: use TubeGeometry along spiral curve at y=1.3, radius from 1.0 to 2.3, ~6 coils, tube radius 0.08, blued steel. Name "mainspring". Maybe also scale breathing? No.

- arbor: barrel arbor: cylinder at barrel axis y from 0.2 to 3.6, radius 0.45. Name "arbor". Also maybe center arbor etc. Requirement lists "arbor" explicitly (barrel arbor). Provide "arbor".

- jewels 1..17 at pivots:
  pivot positions:
  1 barrel arbor (-4.2,0)
  2 center arbor (0,0)
  3 third (2.581,3.686)
  4 fourth (6.790,3.095)
  5 escape (7.929,-1.155)
  6 pallet fork pivot (9.4,-2.9)
  7 balance upper (11.2,-1.6)
  8 balance lower (11.2,-1.6)
  9 cannon pinion (0,0)
  10 minute wheel (2.0,0)
  11 hour wheel (0,0) - same axis; place slightly offset? Jewels can be at same axis different y; but visually overlapping. Place hour wheel jewel at y=4.7 and cannon jewel at 4.1 at same x-z, slightly offset in x? Hmm. Use different y so they don't overlap. jewel meshes are small (r 0.5), at different heights ok.
  12-17: additional jewels: escape wheel? Let's place extra jewels at: escape wheel lower pivot, pallet fork second pivot, barrel arbor lower, minute wheel lower, hour wheel lower, fourth lower? We can add 17 jewels with varied positions. Better to give each a distinct position: use pivots with slight offsets (e.g., jewel at same axis but at different y is fine visually). Since jewels at y around 0.05 (on plate) for lower pivots and at y≈4.0 (bridge) for upper pivots.

Let's define 17 jewel placements:
1. (-4.2, 0, y=0.05) barrel lower jewel
2. (-4.2, 0, y=3.55) barrel upper jewel (under ratchet)
3. (0,0, y=0.05) center lower
4. (0,0, y=3.75) center upper (bridge)
5. (2.581,3.686, y=0.05) third lower
6. (2.581,3.686, y=3.75) third upper
7. (6.790,3.095, y=0.05) fourth lower
8. (6.790,3.095, y=3.75) fourth upper
9. (7.929,-1.155, y=0.05) escape lower
10. (7.929,-1.155, y=3.55) escape upper
11. (9.4,-2.9, y=0.05) pallet lower
12. (9.4,-2.9, y=3.6) pallet upper (bridge)
13. (11.2,-1.6, y=0.05) balance lower
14. (11.2,-1.6, y=4.85) balance upper (cock)
15. (0,0, y=4.75) cannon/hour upper jewel? hmm overlapping with 4. Different y fine.
16. (2.0,0, y=4.05) minute wheel jewel
17. (0,0, y=0.05)? duplicate of 3. Better: put hour wheel jewel at (0,0, y=4.65) and cannon at (0,0,y=4.05)? Both same x-z different y. Let's do 15=(0,0,4.05), 16=(2.0,0,4.05), 17=(0,0,4.65).

Wait jewels 15-17 are motion works jewels. Fine. But jewels on the same axis as center wheel but above — okay.

Each jewel = ruby cylinder (radius 0.45, height 0.3) + gold chaton torus around. Place ruby at y, chaton same position. Name jewel_1 etc. for the ruby; chaton_1 etc. for chaton. But requirement says "the 17 jewels named jewel_1 ... jewel_17 (at the pivots)". So jewel meshes named jewel_i. Chaton separate meshes named chaton_i (also fine, extra parts).

Material ruby: MeshPhysicalMaterial({ color: 0xbb0a1e, transmission: 0.35, thickness: 0.4, roughness: 0.08, ior: 1.76, metalness: 0, clearcoat: 0.6, transparent: true, opacity: 1 }) — transmission requires transparent? MeshPhysicalMaterial with transmission renders transparent automatically. Set transparent true and opacity 1? Transmission materials should have transparent = true? Not necessary. Use transmission 0.5, and `transparent: true` maybe not needed. I'll set transmission: 0.6, roughness: 0.05, clearcoat 1, clearcoatRoughness 0.1, color 0x9b111e, metalness 0. Also `emissive` slight red? no.

Chaton: gold torus geometry TorusGeometry(0.5, 0.12, 8, 24) rotated to horizontal, metal gold.

Ruby cylinder: CylinderGeometry(0.4,0.4,0.3,20), maybe rotated no.

Screws: heat-blued screws: cylinder head + slot. Head: CylinderGeometry(0.5,0.5,0.25,20) at y slightly above surface, blued steel material (color 0x2a3f6b, metalness 1, roughness 0.2). Slot: a thin box (0.8 x 0.06 x 0.12) on top darker. Screw meshes named screw_1..screw_6, with slot as a child? If child mesh, it's a separate mesh but not in parts; that's okay. Actually parts should include meshes; if screw group with slot children, still fine. But to have unique names in parts, make screw mesh only (the head) and a separate slot mesh named slot_N (extra). Might be too many. Simpler: screw = a small extruded shape with a slot? Use a cylinder plus a tiny box as child (child mesh unnamed? It should have names? Requirement only says parts array each with unique non-empty name). Child meshes can have names too. I'll name slots.

Place screws on bridges and plate: 6 screws at positions on bridge/plate.

- crown: as above.
- stem.
- setting_lever.
- click.

- bridges: bridge_barrel (band from plate rim to barrel pivot), bridge_train (band connecting third and fourth pivots via offset), bridge_escape (band from rim to escape pivot), balance_cock (band from rim to balance pivot). Names unique.

Need bridge jewels? Already jewels above.

Geneva stripes on bridges. Beveled edges via ExtrudeGeometry bevel.

Plate: rounded rect with perlage. Also add a "plate_ring"? Not needed.

Additional parts for realism: 
- ratchet_wheel
- click
- crown_wheel? (not required)
- barrel_bridge etc.
- seconds hand, minute hand, hour hand.
- main plate.

At least 40 separate meshes: let's count precisely later.

Now, gears rotate around y. For mesh.rotation.y = -anim + phase. For hands similarly.

Wheel anim mapping:
- barrel mesh (and ratchet? ratchet on barrel arbor rotates with barrel? Actually winding ratchet doesn't rotate during running? The ratchet wheel is attached to barrel arbor and rotates with the barrel — yes.) rotation = -barrel + phase. Barrel phase 0.
- center_wheel: -center + phase_cw
- center_pinion: -center + phase_cp
- third_wheel: -third + phase_tw
- third_pinion: -third + phase_tp
- fourth_wheel: -fourth + phase_fw
- fourth_pinion: -fourth + phase_fp
- escape_wheel: -escape + phase 0
- escape_pinion: -escape + phase_ep

Wait: center_pinion anim uses center(t) (same as center wheel) ✓. third pinion anim = third(t) ✓ (pinion on third arbor, rotates with third wheel). fourth pinion anim = fourth(t). escape pinion anim = escape(t). Good.

But check meshing: center pinion (12 leaves) meshes with barrel teeth (72): N_pinion*anim_pinion = 12*center; N_barrel*anim_barrel = 72*barrel = 72*(-center*(12/72))= -12 center. ✓ opposite.

Third pinion (10) meshes center wheel (80): 10*third = 10*(-center*80/10) = -80 center; center wheel: 80*center ✓.

Fourth pinion (10) meshes third wheel (75): 10*fourth = 10*(-third*75/10) = -75 third; third wheel: 75*third ✓.

Escape pinion (8) meshes fourth wheel (80): 8*escape = 8*(-fourth*80/8) = -80 fourth; fourth: 80 fourth ✓.

Great.

Pallet fork: rotation.y = -pallet + baseAngle where baseAngle = atan2(-dz, dx) with direction from P to balance. Let's establish: geometry local +x points toward balance (horns). We need world direction from P to B: (dx,dz) = (11.2-9.4, -1.6+2.9) = (1.8, 1.3). For mesh rotation.y = θ, local +x maps to world (cosθ, -sinθ). Want (cosθ, -sinθ) ∝ (1.8,1.3) → θ = atan2(-1.3, 1.8) = -0.626 rad. So base = -0.626. Then rotation.y = base - pallet? The pallet angle flips ±0.2 rad; add: rotation.y = base + pallet*sign? Just add pallet: rotation.y = baseAngle + pallet. If pallet = +0.2 or -0.2, the fork flips. Direction sign whatever. Use rotation.y = baseAngle + pallet * 1.0 (maybe amplify to 0.35 for visibility? The spec's pallet is 0.2 rad; use exactly). But 0.2 rad rotation of the whole fork — visible. Good.

Balance: rotation.y = -balance + phase? Balance is symmetric; rotation.y = -balance (or +). Use rotation.y = -balance + balancePhase (arbitrary 0). Actually balance has screws — rotating shows motion. Use rotation.y = -balance. Hmm the amplitude 1.2π = 3.77 rad = 216°, swinging. Visible.

Hairspring breathing: scale = 1 + 0.08 * sin(2π*2.5*t + phase). Actually breathing correlates with balance: when balance rotates one way, coils tighten. Use s = 1 + 0.06 * Math.sin(2π*2.5*t + Math.PI/2)? The spec says hairspring breathes with balance. Use factor based on balance angle: s = 1 + 0.05 * Math.sin(2π*2.5*t). Fine. Scale mesh.scale.set(s,1,s).

Hands:
- second hand: on fourth arbor: rotation.y = -fourth (so world angle = fourth). It should point to seconds. Fine.
- minute hand: rotation.y = -minute.
- hour hand: rotation.y = -hour.

But note the hands' geometry must point along +x local. Build hand shape pointing +x.

Hands placement: minute hand on center axis at y=6.0; hour hand at y=5.6; second hand at fourth axis y=5.2? But the hour hand and minute hand both centered at (0,0). Hour hand at lower y, minute above. Second hand at (6.79,3.09) y=5.2.

Hand construction: extruded shape (thin) with a hub ring and tapered arm. Build a 2D shape: from origin, a slim tapered polygon plus a tail counterweight. Then extrude 0.15 thick. Add hub cylinder? Name the hand mesh one mesh with holes? Simpler: hand = extruded shape named minute_hand. The shape includes a circular boss at origin and the arm.

Hand shape points: define local in XY plane (will rotateX(-π/2)): 
arm along +x: taper from width 0.30 at x=0.5 to 0.15 at length L, plus a tip. Let's construct polygon:
(0.32,0.12),(L-1,0.18),(L,0.05),(L,-0.05),(L-1,-0.18),(0.32,-0.12),(-0.4,-0.12),(-0.6,0),(-0.4,0.12) close. Plus circular hub? The hub can be a separate mesh named hand hub, or include a disc at origin as part of shape by making the polygon bulge. Simplify: add small circle-ish points around origin: Actually the polygon passes through (0.32,±0.12) and (-0.4,±0.12) so covers origin area; that's the hub region. Fine. Length L=7 for minute, 5.5 hour, 2.8 seconds.

Wait, minute hand length 7 mm on a 25 mm plate, from center (0,0) extends to x=7, covering fourth wheel etc. It's above at y=6 so it visually lies over. It's fine but obsecures. Hmm perhaps make hands above at y=7.0 so they're clearly detached and shadows fall below. Let's place minute at 6.4, hour 6.0, second 5.6. Also labels at y=8.

Alternatively mount hands below the plate and avoid clutter... Let me think about what makes a better picture. A real movement photographed from the bridge side doesn't show hands. Since the prompt says "rotate the hands with the angles from state()", the hands must exist and rotate. Visible or not isn't specified, but better visible. I'll put them above, thin, dark blued steel, and camera at an angle. Accept.

Maybe make hands semi-transparent? no.

Let me set hands above but short-ish: minute 6.5, hour 4.5, seconds 2.5. Reasonable proportions for a 25mm plate.

Camera target (2.5, 3.0, 0.6). Labels at y=8.

Explode: total displacement 12 mm. At f=1, parts spread apart; camera might need wider view? The camera stays; parts may go out of frame. Explosion can be 9 mm. The plate is big; direction from center. Let's use maxDisp = 10 + 0.5*distanceFromCenter maybe. Fine, some parts out of frame at f=1; acceptable? "clearly separated" - yes. Maybe adjust camera on explode? Not required; "It applies the view at once". Keep camera.

I'll compute explode displacement = f * (6 + dist*1.0) along normalized dir, where dir = (home - center) normalized with a y component added for lift (0.6). For parts near center (center wheel axis at (0,0) etc.), dir could be zero → use a fallback direction, e.g., based on index angle. Let's store a deterministic direction per part: dir = normalize(home - center) but if length < 0.5, use (cos(i), 0.6, sin(i)). Add vertical lift always: dir.y = max(dir.y, 0.35)? Let's compute dir = normalize(home - center + up*? ). Better: displacement vector = normalize(home - center) * horizontal + vertical lift. Let's define per part dir = (home - sceneCenter) normalized; then add 0.5 to y and normalize again. For center-axis parts, home-center ≈ 0 horizontally, so dir ≈ (0,1,0) → they just rise. That's fine and separated by y. But wheels at different y already separate naturally? In exploded view, raising vertically is fine. But "moved away from the centre, along its own direction, clearly separated" — vertical lift works for central parts. Let's give slight horizontal jitter based on index to separate same-axis parts: add (cos(i*2.4)*0.3, 0, sin(i*2.4)*0.3).

OK.

Now plate shape: rounded rect. Implement:
function roundedRectShape(w:number, h:number, r:number): THREE.Shape {
