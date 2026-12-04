This is a big task: build a full 3D model of an ETA 6497-1 mechanical watch movement in Three.js, with realistic rendering, an escapement simulation, exploded view, labels, etc.

Let me plan the architecture:

1. Imports: three, OrbitControls, RoomEnvironment, maybe EffectComposer/BokehPass. BokehPass can be heavy; but "a shallow depth of field is welcome (e.g. BokehPass)". I'll include it optionally — but BokehPass needs proper setup and can look bad. Maybe include it but subtle. Actually BokehPass with focus etc. Let me include it with mild settings, or skip to keep performance. The requirement says "is welcome" — optional. I'll include a simple UnrealBloom? No, dark scene. I'll add BokehPass but careful. Actually BokehPass can cause visual artifacts; but let's include it — the spec says welcome. I'll implement with focus at distance of movement, aperture small.

Hmm, risk: BokehPass with `three/addons` imports: `three/addons/postprocessing/EffectComposer.js`, `RenderPass.js`, `BokehPass.js`, `OutputPass.js`. Should be fine with import map.

2. Constants:

module = 0.1 mm? Wait: module m = 0.1, radius = m*teeth/2. For center wheel 80 teeth: radius = 4mm. Hmm real movement ~30mm diameter; wheel radii of a few mm is realistic. Let's compute the train:

- escape wheel: 15 teeth, module 0.1? radius = 0.75mm. Pinion 8 leaves... but pinion radius must also be module*pinion/2? "Use one tooth size (module) per mesh, e.g. 0.1 mm: radius = module * teeth / 2." So pinion of 8 leaves has radius 0.4mm. That's small but fine.

Wait, the ratio: fourth.teeth / escape.pinion = 10 → fourth 80 / escape pinion 8 = 10. Good. Escape wheel 15 teeth → radius 0.75. Pinion 8 → radius 0.4. Hmm, but the escape pinion and escape wheel are on the same arbor; wheel radius 0.75 with pinion radius 0.4 is fine.

- third: 75 teeth, pinion 10. third.teeth/fourth.pinion = 75/10 = 7.5. center.teeth/third.pinion = 80/10 = 8. Product 60. 

- center: 80 teeth radius 4, pinion 12 → radius 0.6.

- barrel: 72 teeth, center.pinion = 12 → ratio 6, within [4,10]. barrel radius = 3.6. Hmm barrel is usually the largest. But with module 0.1 and 72 teeth, radius 3.6. The barrel would be smaller than center wheel radius 4? Real: barrel larger than center wheel. But ratio constraint barrel.teeth/center.pinion between 4 and 10. With center pinion 12, barrel teeth between 48 and 120. We could use barrel 96 teeth → radius 4.8, ratio 8. But they gave example "barrel 72". Example: "barrel 72, center 80 / pinion 12, third 75 / pinion 10, fourth 80 / pinion 10, escape 15 / pinion 8." I'll follow that example: barrel 72, center 80/12, third 75/10, fourth 80/10, escape 15/8. Barrel radius = 3.6, center radius 4. Slightly odd but acceptable. Actually to be more realistic, maybe keep the example numbers — the spec's example says "For example", so it's a suggestion. I'll follow it to be safe for measured checks.

Wait — check ratio: (80/10)*(75/10) = 8*7.5 = 60 ✓. fourth 80/8 = 10 ✓.

Placement: distance between axes = wheel.radius + next.pinionRadius. E.g. center wheel to third: 4 + 0.5 = 4.5? third.pinion = 10 leaves → radius 0.5. Wait pinion leaves: "pinion" in userData is "leaves of its own pinion" (number of leaves). pinionRadius = module*pinion/2? Presumably yes since "one tooth size (module) per mesh". So third.pinionRadius = 0.1*10/2 = 0.5. center.pinionRadius = 0.1*12/2=0.6. fourth.pinionRadius = 0.5. escape.pinionRadius = 0.4. barrel.pinionRadius = center.pinionRadius = 0.6 (barrel drives center wheel: barrel's wheel meshes with center's pinion). Actually "barrel -> center wheel": the barrel wheel meshes with the center pinion. So distance(barrel axis, center axis) = barrel.radius + center.pinionRadius = 3.6+0.6 = 4.2.

Distances:
- center axis to third axis: center.radius + third.pinionRadius = 4 + 0.5 = 4.5.
- third to fourth: third.radius + fourth.pinionRadius = 3.75+0.5 = 4.25.
- fourth to escape: 4 + 0.4 = 4.4.

Hmm these are large; the whole movement would span ~17mm. Real 6497 is ~30mm diameter. Our wheels are small because module 0.1... but that's the spec. Fine — it's a model; scale everything up for visuals? The spec says 1 unit = 1mm and radii computed by formula. I must keep the formula so teeth mesh. The whole movement ~17-20mm wide; camera close. That's fine.

Actually wait, real ETA 6497 wheels use module ~0.2-0.25 for the train... whatever, follow the spec.

Angles: meshing wheels turn in opposite directions, consistent with given formulas: third = -fourth * fourth.pinion/third.teeth... wait that formula: third(t) = -fourth(t) * fourth.pinion / third.teeth. Hmm: third.pinion is 10, fourth.pinion 10, third.teeth 75. -fourth*(10/75)? That seems off dimensionally: the speed ratio from fourth to third: third wheel meshes with fourth pinion: omega_third/omega_fourth_pinion = -fourth.pinion/third.teeth? Let's think: wheel W with teeth Tw drives pinion with leaves Lp: angular velocity ratio = Lp/Tw (speed of pinion = speed of wheel * Tw/Lp... no).

If wheel A (teeth Ta) drives pinion B (leaves Lb), then angular speed ratio: ωB/ωA = -Ta/Lb (since linear pitch speeds equal: ωA*ra = ωB*rb, rb/ra = Lb/Ta). So ωB = -ωA * Ta/Lb.

Train: barrel wheel (72) drives center pinion (12 leaves): ω_center = -ω_barrel * 72/12 = -6 ω_barrel. But given formula: barrel(t) = -center(t)*center.pinion/barrel.teeth → ω_barrel = -ω_center * 12/72 = -ω_center/6 ✓ consistent.

Third wheel: driven by center pinion (12 leaves): ω_third = -ω_center * 80/12. Given: third(t) = -fourth(t)*fourth.pinion/third.teeth. And fourth = -ω_third * third.teeth/fourth.pinion... wait: third wheel (75 leaves) drives fourth pinion (10 leaves): ω_fourth = -ω_third * 75/10 = -7.5 ω_third. So ω_third = -ω_fourth/7.5 = -ω_fourth * fourth.pinion/third.teeth = -fourth*10/75 ✓. 

So all consistent. The state() function given exactly computes everything; I just use state() each frame and apply rotations. Good — the render loop reads state() and sets rotations. And `step(dt)` just advances t; the visual update happens in the loop.

Note the spec: "The render loop calls step(min(delta, 1/30)) when not paused." So the loop advances simulation; then we apply angles from state().

But note: state() formulas use tau = k/5, and angles are functions of t (balance uses t continuously; pallet, escape, etc. use k). So state() is deterministic in t. The wheel angles: fourth = 2π τ/60 etc. During the 1/5 s between beats, the train holds still (jumps). Good — stepping motion.

Balance: 1.2π sin(2π*2.5 t) — amplitude 216°? 1.2π rad = 216°. Hmm "amplitude 216 degrees" — wait 1.2π = 3.77 rad = 216°. Yes.

Now visual application:
- balance wheel group rotates about y by balance(t).
- pallet fork rotates by pallet(t).
- escape wheel + escape pinion + escape arbor rotate by escape(t).
- fourth wheel + seconds hand rotate by fourth(t).
- third wheel + its pinion rotate by third(t).
- center wheel + pinion + cannon pinion + minute hand rotate by center(t); hour wheel rotates center/12 via gear (hour hand rotates hour(t) = minute/12).
- barrel + ratchet wheel rotate by barrel(t); mainspring inside barrel breathes slightly (scale or rotation? We can make the mainspring a spiral that rotates slightly with barrel and "breathes" — subtle scale oscillation synced to beats? Simpler: mainspring spiral rotates slowly with barrel angle and a slight breathing scale. Keep simple: rotate with barrel.

Now parts list (need ≥40 meshes with unique names):

Let me enumerate:
1. main_plate (main plate) — perlage texture
2. bridge_main (center bridge / train bridge) — Geneva stripes
3. bridge_balance (balance cock) — striped
4. mainspring_barrel (group or mesh) — name must be on Object3D in parts array; can be a Group? "parts: an array of THREE.Object3D, each with a unique non-empty name" — I'll include groups as well as meshes. But at least 40 separate meshes. I'll make parts contain meshes; groups can also be included. To be safe, each part is a Mesh (or Object3D) with unique name; I'll include both mesh-level names for key parts.

Parts list:
- main_plate
- bridge_train (center/third/fourth bridge) — striped
- bridge_escape? On real 6497 the train is under one bridge. I'll add: bridge_center, plus a small bridge for escape? Let's do: bridge_train (covering center/third/fourth pivots), bridge_pallet? Hmm. Real: 6497 has plates: main plate, center bridge, pallet bridge? Actually 6497: main plate with gold chatons for center, third, fourth; balance cock; ratchet bridge? Let me just design: main_plate, bridge_center (large, striped, engraved), bridge_escape (small), balance_cock.
- mainspring_barrel (the barrel drum) — mesh
- mainspring (spiral) — mesh
- barrel_arbor (arbor) — mesh. Name "arbor".
- ratchet_wheel (with saw teeth) — mesh
- click — mesh
- crown — mesh
- stem — mesh
- setting_lever — mesh
- center_wheel — mesh
- center_pinion — mesh
- third_wheel — mesh
- third_pinion — mesh
- fourth_wheel — mesh
- fourth_pinion — mesh
- escape_wheel — mesh (15 teeth)
- escape_pinion — mesh
- pallet_fork — mesh
- pallet_jewels? Could add two jewel meshes for pallet stones (jewel_16, jewel_17 as pallet stones? The 17 jewels: typically 2 pallet jewels + 5 wheel jewels (barrel, center, third, fourth, escape arbor?) Let's count: jewels at: barrel arbor, center arbor, third arbor, fourth arbor, escape pinion arbor, balance (2), pallet (2) = 9. To reach 17, add: cannon pinion, click pinion, stem... ETA 6497 "17 jewels" includes jewels in the train: barrel, center, third, fourth, escape, cannon, click, pallet x2, balance x2 = 11... plus seconds drive etc. Whatever — I need exactly 17 named jewel_1..jewel_17 at pivots. I'll place 17: barrel, center, third, fourth, escape, cannon, click, pallet stone L, pallet stone R, balance lower, balance upper? Let's just distribute 17 jewel chatons around the movement at meaningful pivots: barrel arbor (1), center (1), third (1), fourth (1), escape (1), cannon pinion (1), click (1), pallet stones (2), balance (2), minute wheel? hour wheel? stem holes (2), ratchet arbor (1), setting lever (1). That's 15... add two more: seconds pinion? Fine, I'll do: 1 barrel, 2 center, 3 third, 4 fourth, 5 escape, 6 cannon, 7 ratchet, 8 click, 9 palletA, 10 palletB, 11 balance lower, 12 balance upper, 13 hour wheel, 14 minute wheel... 15,16 stem settings, 17 extra (stud?). Good.

- hour_wheel — mesh
- minute_wheel — mesh (meshes with cannon pinion? On real movement, cannon pinion drives minute wheel which drives hour wheel with 12:1.)
- cannon_pinion — mesh
- hour_wheel
- minute_wheel
- balance_wheel — mesh (rim with screws)
- balance_staff? part of balance group
- hairspring — mesh (flat spiral, blued)
- balance_cock — mesh (bridge over balance)
- stud — mesh (holds hairspring outer end)
- screws: several: screw_1..screw_n (heat-blued, slotted). Maybe 8 screws.
- hands: hour_hand, minute_hand, seconds_hand — meshes.
- label? DOM labels.

Count meshes: plate, 2 bridges, balance cock, barrel drum, mainspring, arbor, ratchet, click, crown, stem, setting lever, center wheel, center pinion, third wheel, third pinion, fourth wheel, fourth pinion, escape wheel, escape pinion, pallet fork, balance wheel, hairspring, cannon pinion, minute wheel, hour wheel, hour hand, minute hand, seconds hand, 17 jewels, ~6 screws = 27 + 17 + 6 = 50+. 

Now geometry: toothed gear via THREE.Shape with teeth, extruded. Write a function makeGearShape(module, teeth, ...): compute pitch radius r = module*teeth/2; addendum = 0.9*module? Standard: addendum = module, dedendum = 1.25*module. But for visual simplicity: outer radius = r + 0.8*module, root radius = r - 1.0*module. Build shape with teeth flanks: for each tooth, points at angles. Simple trapezoid tooth: root width wider, tip narrower.

Gear shape function:

```
function gearShape(module, teeth, opts) {
  const r = module*teeth/2;
  const add = module*0.9, ded = module*1.0;
  const ro = r+add, rr = r-ded;
  const toothAngle = 2*Math.PI/teeth;
  // fraction of half tooth at root and tip
  ...
}
```

Standard approach: for each tooth i, angles: a0 = i*toothAngle, define half-tooth angular widths: at root: tooth occupies ~40% of pitch; at tip ~20%. Points: (a0, rr), (a0+w1, ro), (a0+w2, ro), (a0+toothAngle, rr) then to next tooth. Use lineTo segments; maybe add small arcs via more points. Simple polygon is fine at this scale (teeth 0.1mm, viewed close).

Also add spokes: create shape as outer gear outline with holes? Better: gear shape (outer toothed outline with center hole), then spokes as separate boxes connecting hub to rim, then hub cylinder. Wheel = group: rim (extruded gear shape with inner circular hole), spokes (4-5 boxes with bevel?), hub (cylinder). Extrude with bevelEnabled for polished bevels: bevelThickness ~0.05, bevelSize ~0.05, bevelSegments 2.

Pinions: small toothed cylinders: gear shape with many leaves (e.g. 8-12 leaves), extruded with small height; looks like a cluster of leaves. Use sharp teeth: addendum small.

Ratchet wheel: sawtooth shape: asymmetric teeth (slanted). Build shape with teeth where leading edge steep, trailing slanted.

Pallet fork: simplified shape: a lever with two pallet stones (ruby boxes) at one end and a fork tail at other. Build from Shape extrude or from boxes. I'll build from a shape: anchor-like. Simplify: central body (elongated), two arms ending in ruby blocks.

Balance wheel: rim (torus or flat ring extruded), two arms (spokes), timing screws around rim (small cylinders), staff.

Hairspring: flat spiral — THREE.Curve custom: Archimedean spiral in x-z plane, TubeGeometry with small radius? "thin flat spiral" — flat means rectangular cross-section. TubeGeometry gives circular. Could use a ribbon: build with custom geometry: sample spiral points, create strip of width w in-plane... The hairspring "breathes": scale radially (scale x/z) with balance amplitude. Implementation: create spiral via THREE.Shape? Easier: TubeGeometry along a Curve (CatmullRom through spiral points), radius 0.02, material blued. Breathing: scale group along x and z by factor like 1 + 0.03*sin(...). Or rotate slightly. Fine.

Balance cock: shaped plate over balance with a jewel.

Crown: knurled cylinder (use cylinder with many segments + maybe torus). Stem: thin cylinder. Setting lever: small lever shape. Click: small lever with spring.

Mainspring: spiral inside barrel (flat spiral tube or ribbon).

Materials:
- brass: MeshPhysicalMaterial color 0xc9a227? brass ~ 0xb08d3e? Use metalness 1, roughness 0.35, envMap from RoomEnvironment via PMREMGenerator → scene.environment. For "gilded or rhodium-plated plates": gilded (gold-ish) plate: color 0xd4af37, metalness 1, roughness 0.3. Rhodium: 0xf0f0f0.
- steel wheels: color 0xd8d8dc, metalness 1, roughness 0.25, clearcoat? metalness with env map.
- blued steel: 0x2a4b8d-ish, metalness 1, roughness 0.2, for screws and hairspring. Heat-blued: color 0x35508f.
- ruby: MeshPhysicalMaterial color 0xc00020, transmission 0.6? transmission needs transparent and works with env; or clearcoat 1, roughness 0.1, metalness 0, transparent opacity 0.9. Use transmission 0.5, thickness 0.5, ior 1.76. Transmission can be expensive but fine.
- perlage texture on main plate: canvas texture with overlapping circles — draw arcs pattern. CanvasTexture as roughnessMap or subtle bump. Let's generate a canvas with rows of overlapping circles (semi-transparent strokes) and use as bumpMap/roughnessMap with low intensity, repeat.
- Geneva stripes on bridges: canvas with vertical stripes gradient, used as roughnessMap/bumpMap.
- Engraved text on bridge: canvas texture with text "UNITAS 6497 17 JEWELS SWISS MADE" drawn, used as a decal plane on top of bridge with transparent background — easier: a plane with canvas texture (text drawn, transparent elsewhere), placed slightly above bridge surface. "an engraved text on the bridge" — a texture plane is acceptable. Or draw text into the bridge's color canvas texture. Simpler: separate plane with text texture, slightly above surface, polygonOffset. I'll draw text on the bridge texture itself? Bridge geometry is extruded shape; UV mapping messy. Use decal plane.

Environment: PMREMGenerator + RoomEnvironment: 
```
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
```
RoomEnvironment import from 'three/addons/environments/RoomEnvironment.js'. In newer three versions, RoomEnvironment constructor takes no renderer arg (older took renderer). r160+: `new RoomEnvironment()`. I'll use `new RoomEnvironment()`.

Tone mapping: ACESFilmic, exposure ~1.0-1.2. Shadows: PCFSoftShadowMap, key light with shadow.

Camera: perspective, positioned above-front: e.g. position (10, 14, 16) looking at origin-ish. OrbitControls with damping.

Post-processing: EffectComposer + RenderPass + BokehPass + OutputPass. Bokeh params: focus ~ distance to movement center, aperture 0.0008? BokehPass shader aperture param small. Provide subtle. Also need to handle resize. BokehPass can darken edges; set maxblur ~0.008. I'll include but make it easy to disable. Hmm — risk of weird results; but spec welcomes. I'll include with mild settings.

Alternatively skip composer and just render. The spec: "a shallow depth of field is welcome (e.g. BokehPass)" — optional. I'll include it, mild.

Labels: DOM overlay labels positioned by projecting 3D anchor points to screen each frame. A set of label divs; update in animation loop. Labels for: barrel, center wheel, third wheel, fourth wheel, escape wheel, pallet fork, balance, hairspring, crown, bridge, mainspring, click/ratchet. Show only when assembled? Show always but maybe fade when exploded? Keep always; it's fine.

Interaction: key 'E' toggles explode animation; a button in DOM. Button: styled div/button bottom. Also maybe 'Space' pauses? Not required. Add button for pause? Not required but nice. Keep: E key + button for explode. Also maybe P for pause — optional; add small hint text.

Explode: each part has userData.basePos and userData.explodeDir (direction from center). When explode factor f: pos = base + dir * f * magnitude. Different magnitudes per part (bridges up +y, wheels radially, hands up...). Animate: current value eases toward target with damping: e += (target - e) * (1 - exp(-dt*speed)). "It applies the view at once (only the E key and the button animate)" — meaning step() doesn't change it; animation in render loop is fine.

Now the simulation state and applying:

```
function applyState(s) {
  balanceGroup.rotation.y = s.balance;
  palletGroup.rotation.y = s.pallet;
  escapeGroup.rotation.y = s.escape;
  fourthGroup.rotation.y = s.fourth;
  thirdGroup.rotation.y = s.third;
  centerGroup.rotation.y = s.center;
  barrelGroup.rotation.y = s.barrel;
  secondsHand: child of fourthGroup (rotates with it). minute hand child of center group; hour hand child of minute wheel group with ratio? Simpler: hour hand group rotation.y = s.hour; minute hand rotation.y = s.minute; seconds = s.second.
}
```

Hands: hour hand on its own arbor (off-center in real watches, but keep centered for simplicity? Real: hour hand offset. I'll offset hour hand slightly from center for realism, its own cannon... but spec: cannon pinion, minute wheel and hour wheel drive hour hand 12:1. Place hour wheel under center, hour hand offset along +x by ~1.2mm at height above. Fine.

Layout positions (x-z plane):

Let me set center wheel at origin? Better: put escape wheel to the right, train arcing. Let's place:
- center wheel at (0,0).
- third wheel: distance 4.5 from center; place at angle ~ -40°? Let's define positions to look like a real layout: barrel at upper left, center middle, third right, fourth lower right, escape lower. Let's compute:

center (0,0).
third at angle -35° from center: pos = 4.5*(cos(-35°), sin(-35°)) = (3.69, -2.58).
fourth: distance from third = 4.25; choose direction continuing arc: angle -80°? pos4 = pos3 + 4.25*(cos(-80°), sin(-80°)) = (3.69+0.74, -2.58-4.18) = (4.43, -6.76).
escape: distance from fourth = 4.4, direction ~ -120°: pos5 = (4.43 + 4.4*cos(-120°), -6.76 + 4.4*sin(-120°)) = (4.43-2.2, -6.76-3.81) = (2.23, -10.57).

Barrel: distance from center = 4.2, direction ~ 160°: posB = 4.2*(cos160°, sin160°) = (-3.95, 1.44).

Balance: on real 6497 balance is above the train. Place balance at (-4.5, 3.5) area; pallet fork between escape and balance. Escape wheel at (2.23,-10.57), balance above at maybe (-1.5, -8)? Hmm the pallet fork sits between escape wheel and balance: balance axis roughly perpendicular offset. Let's place balance at (-2.2, -7.5)? Distance from escape ~ sqrt((4.4)^2+(3)^2)=5.3. Real: escape wheel near balance, pallet fork length ~ escape radius + balance radius. Escape radius 0.75, balance radius ~2.5. Pallet pivot roughly between: distance from escape axis ~1.2, from balance axis ~2.2.

Let me choose balance axis at (-2.0, -6.2)? Distance to escape (2.23,-10.57): dx=4.23, dz=4.37 → 6.08. Pallet pivot at 1.1 from escape: somewhere between. Eh, precision not critical visually. Place balance at (-3.2, -5.2), pallet at (0.6, -8.6)? Let me think visually: escape at (2.23,-10.57). Balance up-left of escape at (-2.5, -7.0). Pallet fork pivot midway-ish: (0.2, -8.9), closer to escape. Pallet arms reach toward escape teeth and balance staff.

Actually simpler: place balance axis at (-1.8, -6.4). Pallet pivot at (1.0, -8.8). The pallet fork's arms: one end near escape wheel edge (escape at 2.23,-10.57, radius 0.75+teeth), other end near balance staff at (-1.8,-6.4). Distance pallet↔escape = sqrt(1.23² + 1.77²)=2.15; pallet↔balance = sqrt(2.8²+2.4²)=3.7. Real proportions: pallet fork length ~ escape radius + escape pinion clearance ≈ 1.2 from its pivot to escape axis... it's fine; visual approximation acceptable.

Hmm, but pallet fork should rotate to alternately engage. It won't physically mesh teeth perfectly — that's fine, simplified.

Heights (y): plate at y=0 (top surface y=0.3 maybe). Stack:
- main plate: thickness 0.5, top at y=0.
- wheels: pinions under plate? In real movements wheels sit above plate, pinions below meshing through holes. Simplify: all at same y level: plate top y=0; wheel pinion center y=0.55; wheel center y=1.05; bridge above at y=1.6 covering pivots; balance cock above balance.

Let me define:
- plate: box/shape extrude thickness 0.5, top surface y = 0.
- arbors/pinions: from y=0 to 1.0.
- wheels: thickness 0.18, center y=0.85.
- second wheel? skip.
- hands: fourth wheel hand at y=1.35 (above bridge?) — on 6497 the fourth wheel is under the bridge and the seconds hand... Actually 6497: fourth wheel carries seconds hand, visible. Let's place: center wheel at y=0.85, cannon pinion above center at y=1.0-1.3, minute wheel above center wheel? Real: minute wheel meshes with cannon pinion, located above center wheel, hour wheel above minute wheel. Hands at y≈1.5-1.8, bridge at y≈1.4? Conflict. Let me set:

- wheels (center/third/fourth/escape): y center 0.8, thickness 0.2 → top 0.9.
- pinions: y 0.1..0.8.
- barrel: drum radius 3.6? barrel wheel radius 3.6, height 0.9, center y 0.6. Ratchet wheel on top of barrel at y 1.15.
- bridge (train bridge): plate thickness 0.25, bottom at y=1.05, top 1.3, covering center/third/fourth pivots with chatons.
- center pinion extends above? The cannon pinion: coaxial with center, above center wheel: from y 0.9 to 1.5. Minute wheel at y 1.35 (disc radius 1.2?), hour wheel at 1.6 radius 1.0, hour hand at 1.85, minute hand at 1.7? Hmm minute hand should be above hour hand: minute hand y 1.8, hour hand 1.55. Cannon pinion tube extends to hold minute hand at 1.75.

Wait: real layout: cannon pinion (coaxial with center arbor) drives minute wheel; hour wheel fixed to... hour wheel coaxial with cannon, below/above minute wheel; hour hand on hour arbor; minute hand on cannon pinion extended tube.

Simplify: 
- cannon_pinion: small gear at y 1.0..1.3 coaxial with center (radius 0.6, 12 leaves).
- minute_wheel: radius 1.3, thickness 0.15, y 1.35, coaxial with center (visually), with its own arbor up to minute hand.
- hour_wheel: radius 1.05, y 1.55, coaxial.
- hour hand at y 1.75, offset x +1.3; minute hand at y 1.9 (above hour hand). Both rotating: hour = minute/12.

But spec says hour hand rotates s.hour = minute/12 and minute hand s.minute = center. And second hand on fourth wheel: fourth wheel is at y 0.8 with seconds hand above at y 1.05? But bridge at 1.05... The seconds hand should be visible; bridge covers center/third/fourth pivots but fourth wheel often protrudes. Let me lower bridge bottom to 1.0 and put seconds hand at 1.15 just above bridge? That looks odd. Alternative: fourth wheel protrudes beyond bridge edge and seconds hand at y 1.0 in open area. Simplify: place seconds hand at y 1.05, bridge shaped to not cover the fourth wheel fully (bridge covering center & third & escape pivots, fourth wheel in the open at edge). Eh — realism vs simplicity. I'll design bridge shape covering center, third, barrel? Actually 6497: the center bridge (large, round, covers center wheel) plus the train bridge covers third & fourth? 6497 has: main plate, center bridge (large), pallet bridge? Let me recall ETA 6497 layout: It's the Unitas 6497: round main plate; large center bridge over center wheel; train bridge (bridge 2) covering third and fourth wheels and escape? Balance cock. Ratchet bridge over barrel? The barrel arbor is fixed to the plate with a jewel; ratchet wheel held by click on the arbor... The barrel rotates, arbor fixed? In 6497 the barrel arbor is fixed (not rotating) — the barrel has a hole driving the center pinion... wait no: in 6497, the barrel drives the center wheel directly (barrel arbor fixed, barrel turns). Yes! In many ETA movements (6497 etc.), the barrel has an internal gear... no — 6497: the barrel's outer teeth? The barrel has a center hole and its arbor is fixed to the plate; the barrel turns around the fixed arbor and meshes directly with the center wheel pinion? Hmm: 6497 barrel: the barrel has internal teeth? Actually 6497: "the barrel drives the center wheel" via the barrel's teeth on its periphery? In 6497, the barrel is at 11 o'clock, its arbor fixed; the center wheel pinion meshes with the barrel's teeth (barrel has external teeth on its rim? or the center wheel has internal teeth?). ETA 6497: barrel with external teeth? Let me think: 6497 barrel diameter ~14mm with 72 leaves? The barrel in 6497 has teeth cut on its periphery? I believe 6497 barrel has external teeth and drives the center pinion directly, with the arbor fixed to the main plate (the arbor is the "fixed" one and the barrel rotates around it). Yes, that's the classic design for 6497/6498: the barrel arbor is fixed, barrel rotates around it.

So: barrel drum at position, with arbor (fixed, steel) going down into plate; ratchet wheel on top of barrel with click; crown/stem winds via... the stem connects to ratchet through the setting mechanism. Good.

So in our model: barrel group (drum + mainspring + ratchet) rotates by s.barrel; arbor fixed (name "arbor"), jewel at its top? The arbor is fixed to plate; bridge over center covers center arbor.

OK. Visual layout final (x-z):

- main_plate: shape covering everything: rounded shape from x -8..6, z -12..6. I'll make a plate shape: rounded rectangle-ish with some cutouts (screws holes). Simpler: big rounded rect plate 16 x 18 centered at (-1, -3). Add perlage texture.

- barrel at (-4.2, 1.6)? Let me recompute: center (0,0), barrel at distance 4.2 direction 150°: (-3.64, 2.1). 

- center (0,0) r4.0.
- third (3.69,-2.58) r3.75.
- fourth (4.43,-6.76) r4.0.
- escape (2.23,-10.57) r0.75.
- balance (-3.4,-6.0)? distance to fourth: dx -7.8, dz 0.76 → 7.8 too far; balance should be above third/fourth area. Real 6497: balance at 12 o'clock-ish above center; escape at ~5 o'clock; pallet between. Balance at (-3.0, 2.5)? But barrel at (-3.64,2.1) conflicts. Move barrel to left: direction 180°: (-4.2, 0). Then balance at (-3.2, 3.2), pallet fork between escape (2.23,-10.57) and balance... that's a long way (14mm). Real movements: balance to escape distance ~10-12mm is plausible! 6497 is 30mm diameter; balance at one side, escape wheel near the other side. Our layout spans z from +3 to -11 ≈ 14mm; x -6..6. OK.

But pallet fork pivoting with such span: pallet arms length ~2.1 (to escape) and ~? to balance staff ~ from pallet pivot to balance axis. Real pallet fork: the fork end engages balance staff via a fork slot; the staff is at the end of a lever? No — the balance staff is separate; the pallet fork's tail has a fork that engages a lever? In a Swiss lever: the balance staff has a slot (or the fork on the pallet fork engages the balance staff via impulse roller). The pallet fork tail fork wraps around the balance roller. So the balance staff and pallet tail are close (roller radius ~0.8). So balance axis is ~ (pallet tail length + roller) from pallet pivot. So balance axis should be ~2.5-3mm from pallet pivot, and pallet pivot ~1.3 from escape axis. So distance escape↔balance ≈ 3.5-4.5. Let me re-place: escape at (2.23,-10.57) is far from others; instead place escape closer to center by adjusting chain angles.

Let me re-layout with tighter geometry. Real-ish: center at center; third at 2 o'clock? Let's do a compact arrangement:

- center (0,0), r=4.0
- barrel left: (-4.2, 0.5), r=3.6
- third at 40° below center-right: pos = 4.5*(cos(-30°), sin(-30°)) = (3.9, -2.25), r=3.75
- fourth: distance 4.25 from third, direction -75°: (3.9+1.097, -2.25-4.107) = (4.998, -6.357), r=4.0
- escape: distance 4.4 from fourth, direction -135°: (4.998-3.111, -6.357-3.111) = (1.887, -9.468), r=0.75

Balance: place above-right of escape: escape + 3.8 at angle 60°: (1.887+1.9, -9.468+3.29) = (3.79, -6.18). That collides with fourth (4.998,-6.357) r4.0 → distance from balance to fourth = sqrt(1.2²+0.18²)=1.21 < 4. Collision. Move balance to other side: escape + 3.8 at angle 120°: (1.887-1.9, -9.468+3.29) = (-0.01, -6.18). Distance to center: 6.18 > 4+balance radius(2.2)=6.2 — just touching. Balance radius ~2.0 → 6.0 < 6.18 ok barely. Hmm tight. Move balance up: escape+3.8 at 100°: (1.887-0.66, -9.468+3.743) = (1.227, -5.72). Distance to center: 5.86; center r 4 + balance r 2 = 6 → overlap 0.14. Reduce balance radius to 1.9: 5.9 < 5.86? 4+1.9=5.9 ≈ 5.86 overlap 0.04. Meh.

Alternative: shift whole train: make third at -20° instead: pos3 = 4.5*(cos(-20°),sin(-20°)) = (4.229, -1.536). Fourth: direction -60°: (4.229+2.125, -1.536-3.682) = (6.354, -5.218). Escape: direction -115°: (6.354-1.858, -5.218-3.992) = (4.496, -9.21). Balance at escape + 3.9 at 115°: (4.496-1.65, -9.21+3.54) = (2.85, -5.67). Distance to fourth (6.354,-5.218): 3.5 vs 4.0+1.9=5.9 collision!

Hmm. The problem: fourth wheel r=4 is huge relative to spacing. Real proportions: fourth wheel ~ same size as center. The balance sits between center and fourth above, with pallet fork over the fourth wheel? In real 6497, the escape wheel is right next to the balance; the fourth wheel is across. Balance at top, train at right-bottom. Let me place balance at top: (-1.5, 4.5) and escape... still need escape near balance.

Rethink: escape must be near balance (3-4mm). Escape is at end of train; train chain: center→third→fourth→escape. To have escape near balance while fourth is far, the chain must fold back. Choose angles so chain folds: center(0,0); third at angle 200°? Let's fold: third at 30° below horizontal right; fourth above-right of third (folding up); escape above fourth near balance.

- third: 4.5*(cos(-25°), sin(-25°)) = (4.078, -1.901)
- fourth: from third, direction +25° (folding back left-up): 4.25*(cos(25°),sin(25°)) = (3.854, 1.798) → fourth = (7.93, -0.10)? That pushes x to 7.9 — wide. Alternatively direction 60°: (2.125, 3.682) → fourth = (6.2, 1.78). Then escape from fourth direction 110°: 4.4*(-0.342, 0.94) = (-1.505, 4.134) → escape = (4.7, 5.9). Balance near escape: at (1.5, 5.5)? distance to fourth (6.2,1.78): sqrt(4.7²+4.1²)=6.2 > 5.9 ok! And distance to center: sqrt(1.5²+5.5²)=5.7 vs 4+1.9=5.9 slight overlap; balance r 1.8 → 5.8 ≈ 5.7 ok-ish. Barrel at left: (-4.2, 0.8). Plate must span x -6..8.5, z -4..7. Hmm getting big (14.5 x 11). Fine.

Honestly, exact realism of layout is less important than: teeth mesh (distances), no gross overlaps, escapement visible. Let me finalize a clean layout:

- center (0, 0), r 4.0
- barrel (-4.3, 1.2), r 3.6 → distance to center: sqrt(4.3²+1.2²)=4.466 ≈ 4.2 needed. Adjust: direction 180°+? Let's set barrel at distance 4.2, angle 165°: (-4.059, 1.083). Good.
- third: distance 4.5, angle -30°: (3.897, -2.25)
- fourth: distance 4.25, angle 15°: (3.897+4.105, -2.25+1.099) = (8.0, -1.15)?? too far right. Hmm.

OK here's another approach: make the train arc clockwise around the center: barrel at 160°, then going train on the right side sweeping down: third at -30°, fourth at -90° (below center), escape at -150° (lower-left), balance above-left at 100°? Let's compute:

- third: (3.897, -2.25) [angle -30°, d 4.5]
- fourth: from third direction -90°: (3.897, -2.25-4.25) = (3.897, -6.5), r 4.0
- escape: from fourth direction -160°: (3.897+4.4*cos(-160°), -6.5+4.4*sin(-160°)) = (3.897-4.133, -6.5-1.505) = (-0.236, -8.005), r 0.75
- balance: near escape: escape + 3.9 at angle 80°: (-0.236+0.677, -8.005+3.84) = (0.441, -4.165). Distance to fourth (3.897,-6.5): sqrt(3.456²+2.335²)=4.17 < 4+1.9=5.9 collision!

The fourth wheel (r=4) blocks everything nearby. Real movements solve this: the balance is on the other side of the plate from the train, with the pallet fork spanning across; the fourth wheel is small relative to the balance-to-escape distance? In real 6497: fourth wheel radius ~4.5mm? and balance diameter ~ 11mm? Hmm real 6497: diameter 30.4mm; balance wheel diameter ~ 11mm? The escape wheel sits right next to the balance. The train occupies the rest. The fourth wheel is NOT near the balance.

So layout: put train on the right half, balance on the left half:
- center (0,0) r4
- barrel left-bottom: angle 200°, d 4.2: (-3.95, -1.44) r3.6
- third right: angle -10°, d 4.5: (4.43, -0.78) r3.75
- fourth: from third direction -60°: (4.43+2.125, -0.78-3.682) = (6.555, -4.462) r4.0
- escape: from fourth direction -120°: (6.555-2.2, -4.462-3.81) = (4.355, -8.272) r0.75
- balance: left-top: (-3.5, 3.5), r 2.0. Distance escape↔balance = sqrt(7.855² + 11.772²) = 14.2 — too far for a pallet fork.

The pallet fork must connect escape to balance, so escape must be within ~4-5mm of balance. Therefore escape wheel must be near the balance, i.e., the train chain must end near where the balance is. Compromise: balance placed between center and fourth, above center: balance at (-1.0, 5.0)? and escape near it means train folds back upward. Let's fold:

- center (0,0) r4
- third: angle -35°, d4.5: (3.687, -2.581) r3.75
- fourth: from third, angle 35° (folding back left): (3.687+3.483, -2.581+2.437) = (7.17, -0.144)?? x=7.17 too wide. angle 90°: (3.687, 1.686)? wait d=4.25: (3.687+0, -2.581+4.25) = (3.687, 1.669) r4.0 — but that overlaps center? distance to center 4.04 < 4+4=8 collision. Ugh, wheels are big: center r4 + third r3.75 + fourth r4 — they nearly touch each other (4.5 = 4+0.5? no: center-third distance is 4.5 = center.r + third.pinion.r, so wheels don't overlap: center wheel r4 and third wheel r3.75: center at 0, third at 4.5 → gap between wheel edges: 4.5 - 4 - 3.75 = -3.25?? Wait that means the wheels OVERLAP massively!

Hold on. Distance between axes = wheel.radius + next.pinionRadius. The wheel of radius 4 and the pinion of radius 0.5: the third WHEEL (r 3.75) is coaxial with its pinion (r 0.5). The center wheel (r 4) meshes with the third PINION (r 0.5) at distance 4.5. The third wheel (r 3.75) is centered at the same axis — so the third wheel overlaps the center wheel region?? Center wheel radius 4, third wheel radius 3.75, axes 4.5 apart → they overlap by 4+3.75-4.5 = 3.25. That's impossible physically... unless the wheels are at different heights! Yes — in a real movement, wheels are at different levels? No... Actually in real movements the wheels ARE at the same level and don't overlap. The spec's distance formula: "the distance between the axes of a wheel and the next wheel (in x-z) equals wheel.radius + next.pinionRadius, so the teeth really mesh."

Hmm wait, I misread: "a wheel and the next wheel" — the distance between axis of wheel N and axis of wheel N+1 = wheelN.radius + wheelN+1.pinionRadius. The wheel N+1's radius is not part of this. But then wheel N+1 (radius r_{N+1}) and wheel N (radius r_N): axes distance = r_N + pinion_{N+1}. For no overlap need r_N + pinion_{N+1} ≥ r_N + r_{N+1} → pinion_{N+1} ≥ r_{N+1}, false. So wheels DO overlap in plan view?! Unless... they're at different heights. In real watches: the train wheels are NOT co-planar! Actually they are roughly co-planar... but their radii: e.g., center wheel 27mm diameter? Real: center wheel ~ 27.6? Hmm real ETA 6497: center wheel diameter ~ 27mm? No — 30mm movement, center wheel maybe 15mm diameter, third 12mm, fourth 10mm, escape 4mm. And pinions small. Distances: center axis to third axis ≈ (center wheel radius 7.5) + (third pinion radius 1) = 8.5; third wheel radius 6 → center wheel edge to third wheel edge: 8.5-7.5-6 = -5?? They overlap in projection but the wheels are at different heights: the center wheel's rim and the third wheel's rim... they'd collide.

Reality check: In a real watch, the wheels DO overlap in plan view? No! Think of a clock gear train: the wheels are on the same plane and their toothed rims nearly touch: distance = r1 + r2 for wheel-wheel meshing. But here wheel N meshes with pinion N+1 (which is on wheel N+1's axis, sticking out below or above the wheel N+1). The pinion is at a different height than wheel N+1's rim! Typically the pinion is below the wheel (or the wheel is above the pinion). In a watch, going train: each pinion is under its wheel? The wheel of the next wheel is above its pinion. So in plan view, wheel N (at height h_N) and wheel N+1 (at height h_{N+1}) — if h differs enough, they can overlap in projection without colliding, because at the overlap region, wheel N is at height h_N and wheel N+1 at h_{N+1} ≠ h_N. And wheel N+1's pinion (at h_{N+1}, radius small) meshes with wheel N at height h_N... requires pinion at same height as wheel N. So pinion N+1 is at height h_N, and wheel N+1 is above at h_{N+1} = h_N + pinion height + wheel gap. Yes! That's how real trains work: pinions hang below their wheels, wheels sit at staggered heights. 

So: pinion N+1 at height of wheel N; wheel N+1 above. Great — I'll stagger heights:

- barrel wheel: y 0.55 (center), height 1.0 (0.05..1.05)? Barrel drum tall.
- center wheel: y 1.3? Hmm but center pinion meshes with barrel: pinion at barrel height. Center wheel above its pinion.

Let me define per wheel: pinion top at wheel bottom - small gap. Heights:
- barrel: drum center y 0.6, height 0.9 → 0.15..1.05. Ratchet on top at 1.15.
- center pinion: y 0.15..1.05 (meshes barrel at ~0.6). Center wheel: y 1.25 (thickness 0.2: 1.15..1.35). Center arbor from 0 to 2.0.
- third pinion at y ~1.25 (meshes center wheel at its level 1.25). Third wheel at y 1.95 (1.85..2.05).
- fourth pinion at y 1.95; fourth wheel at y 2.65 (2.55..2.75).
- escape pinion at y 2.65; escape wheel at y 3.3 (3.2..3.4)? Escapement usually lower... but fine, or flip: escape wheel below its pinion? Escape wheel meshes with escape pinion at the same height: escape wheel at y 3.25.

Hmm, but then the escapement is way above the plate, and pallet fork at y ~3.2, balance also at y ~3.2 with balance cock above. That's fine visually — like a real movement side view? In real 6497 the escapement is at the same level as the train (all co-planar) because wheels are smaller relative to plate. But with our module-0.1 gears the wheels are big and stacked. Staggered heights it is. The bridges then cover from above at different levels... The train bridge would need to be at the top level (y ~3.9) covering everything, which looks odd for lower wheels but acceptable — actually real 6497: all train wheels are under ONE bridge at the same height because the wheels are at the same height and pinions are below the wheels, wheels above pinions... wait that gives staggered. Real: wheel N's rim and wheel N+1's rim at same height? They'd collide in projection as shown. In real movements, adjacent wheels' rims are at the same height and the plan-view distance is r_N + r_{N+1}?? But spec says r_N + pinion_{N+1}... 

Real watch train: the pinion of the next wheel is co-planar with the driving wheel, and the next wheel sits ABOVE its pinion. And the driving wheel and the next wheel: driving wheel rim height = pinion height + something. E.g., center wheel rim at level 2, its pinion at level 1; third pinion at level 1 (meshing center wheel? no—). Hmm wait: center wheel (rim level 2) drives third pinion — the third pinion must be at level 2 to mesh with center wheel. Third pinion is below third wheel (level 3). Third wheel (level 3) drives fourth pinion at level 3; fourth wheel level 4; etc. So each wheel is one level up. The escape wheel ends up highest. And the pallet fork + balance at escape wheel level. In real watches the escape wheel is NOT highest... but in our simplified stack it is. Alternatively make wheels hang DOWN from their pinions? Pinion above wheel? Non-standard.

Alternative simpler and still realistic: keep all wheels at the SAME height and accept projection overlap? They'd visually intersect — bad.

Better alternative: reduce wheel sizes? The spec fixes radii by module*teeth/2. Can't change.

Hmm wait, actually, do the wheels really overlap? center r4 at (0,0); third r3.75 at distance 4.5. Yes overlap 3.25 — huge. So staggered heights are REQUIRED by the spec's own distance formula. Good, staggered stack it is. This actually mimics some real movements where the train is staggered (e.g., some movements have wheels at different levels due to pinion under wheel). Fine.

So heights (y):
- plate top: y=0.
- barrel drum: center 0.75, height 1.1 → 0.2..1.3. Ratchet wheel on top: y 1.45 (thickness 0.15). Click above ratchet.
- center pinion: 0.55..1.35 (height 0.8, center 0.95) meshes barrel (barrel top 1.3, meshing at ~1.0). Let's say meshing level y=1.0: barrel drum top 1.3 → its rim surface at 1.0 region fine.
- center wheel: 1.45..1.65 (center 1.55).
- third pinion: 1.2..1.9 (meshes center wheel at 1.55).
- third wheel: 2.0..2.2 (center 2.1).
- fourth pinion: 1.75..2.45 (meshes third wheel at 2.1).
- fourth wheel: 2.55..2.75 (center 2.65).
- escape pinion: 2.3..3.0 (meshes fourth at 2.65).
- escape wheel: 3.1..3.3 (center 3.2).
- pallet fork: at y ~3.15 (level of escape wheel teeth, slightly above: 3.35?). Pallet stones reach down to escape wheel level. Pallet fork body at y 3.4, stones extend down to 3.2.
- balance: staff from plate? balance wheel at y 3.4 (level with pallet), hairspring above at 3.7, balance cock at 4.0.
- hands: minutes hands above their wheels: center cannon pinion above center wheel: cannon pinion at 1.7..2.3; minute wheel (large disc r1.3) at y 2.45 (2.35..2.55); hour wheel at 2.7 (2.6..2.8); hour hand at 2.95; minute hand at 3.05 (on cannon tube extending to 3.1). But third/fourth wheels at x≈4-6, hands at center — minute hand length ~3.5? Minute hand should reach near chapter ring ~ radius 4.5? It would overlap third wheel visually? Third wheel at (3.9,-2.25) r3.75 top at y 2.2; minute hand at y 3.05 — above it, fine.

- seconds hand on fourth wheel: fourth wheel top 2.75; seconds hand at y 2.95, length ~3.5.

- train bridge: covers center, third, fourth pivots: a plate at y 3.9..4.15? It must be above the highest relevant wheel tops: third wheel top 2.2, fourth 2.75, center 1.65, plus wheels' arbors. Bridge bottom at 3.0? It would intersect minute wheel at center (top 2.55) no. Bridge at y 3.0..3.25 with holes/chatons at center (y up to?), third, fourth pivots. But escape wheel at 3.1..3.3 near fourth — bridge shouldn't cover escape. And balance cock separate above balance.

Hmm, this is getting complicated but let's just carefully assign:

Actually, let me reduce stack heights by making wheels thinner and pinions shorter:
- pinion height 0.5, wheel thickness 0.16.

Level plan (meshing level = wheel center height):
- barrel center y 0.7 (0.15..1.25), ratchet 1.35..1.5.
- meshing level L1 = 1.0: center pinion (0.75..1.25).
- center wheel center 1.35 (1.27..1.43).
- L2 = 1.7: third pinion (1.45..1.95).
- third wheel center 1.95 (1.87..2.03).
- L3 = 2.3: fourth pinion (2.05..2.55).
- fourth wheel center 2.55 (2.47..2.63).
- L4 = 2.9: escape pinion (2.65..3.15).
- escape wheel center 3.1 (3.02..3.18).
- pallet fork body y 3.25, stones down to 3.05.
- balance wheel center y 3.3 (rim tube). Balance staff 2.6..4.0? balance staff from plate? No—balance staff held by cock at top and... in real movements balance staff bottom is in the plate with jewel. Staff from y 0.8 (in plate jewel) up to 4.2 under cock. OK.
- hairspring at y 3.75, stud at balance cock level.
- balance cock at y 4.1..4.35.

- cannon pinion: coaxial center, from 1.5 (above center wheel) to 2.6: pinion leaves at 1.6..2.0, tube to 2.9.
- minute wheel (r 1.3, disc with spokes? simple disc with 4 cuts) at y 2.75 (2.67..2.83), coaxial with center, arbor to 3.1 holding minute hand.
- hour wheel (r 1.0) at y 3.0 (2.92..3.08) coaxial.
- hour hand at y 3.2 offset x 1.2; minute hand at y 3.35.
- seconds hand at y 2.75 on fourth arbor (arbor up to 2.9).

- train bridge: covers center(0,0), third(3.9,-2.25), fourth(3.9,-6.5)... wait fourth at (3.897,-6.5)? Earlier: fourth = third + 4.25 at angle -90° = (3.897, -6.5). And escape = fourth + 4.4 at -160° = (-0.236, -8.005). Balance near escape: escape + 3.9 at 80° = (0.441, -4.165) — collides with fourth (distance 4.17 < 5.9). Ugh, fourth r4 again.

New idea: make the fold tighter and place balance in the concave pocket formed by center & third & fourth: center (0,0) r4, third (3.9,-2.25) r3.75, fourth (3.9,-6.5) r4. The pocket above fourth and right of center: point (1.5,-3.5): distance to center 3.8 < 4 → inside center wheel. Point (0.5,-4.5): dist to center 4.53, to third sqrt(3.4²+2.25²)=4.08, to fourth sqrt(3.4²+2²)=3.94. Balance r1.9 → need 5.9 clearance. No pocket exists because wheels are huge (r≈4) and close (4.5 apart). The ONLY free space is beyond the train chain. So balance must be beyond escape, and escape must be reachable: escape at end of chain; balance near escape means chain folds so escape comes back near center/third region.

Chain: center(0,0) → third(4.5 away) → fourth(4.25 away) → escape(4.4 away). To bring escape back near center, fold: third at angle -30° (3.9,-2.25); fourth at angle +30° from third (folding back toward center side): fourth = (3.9+3.687, -2.25+2.125) = (7.59, -0.12) — x too big. Fold the other way: fourth at angle -90° from third: (3.9, -6.5); escape from fourth at angle -180+20: (3.9-4.13, -6.5-1.5) = (-0.23,-8.0). Escape is now below-left. Balance at escape+3.9 at angle 60°: (1.72,-4.64). Distance to center: 4.96 < 5.9 (with r1.9). Balance r 1.6 → 5.6 > 4.96? 4+1.6=5.6 > 4.96 collision 0.64. Balance r 1.4: 5.4 > 4.96 still collision. Hmm center wheel r4 is enormous.

Reduce center wheel? Fixed by teeth count. Hmm.

What if balance is between center and third? Pocket between center (0,0,r4), third (3.9,-2.25,r3.75): their edges: distance 4.5, sum of radii 7.75 — they overlap in projection heavily (but at different heights! center wheel at y1.35, third wheel at y1.95 — different heights, so in 3D no collision). The balance at y 3.3 is ABOVE all train wheels (max top 2.75 fourth wheel, 3.18 escape). So the balance can be anywhere above the train without collision, as long as it doesn't hit the bridge/cock and its staff can reach the plate. The balance wheel rim at y 3.3 vs fourth wheel top 2.75: clearance 0.55 if directly above. The balance hairspring and cock above. The staff goes down through to the plate — passing beside the wheels (offset). So the balance CAN be above the train wheels in projection! Only constraint: staff must not pass through wheels — offset the balance axis to a spot where below it is free at wheel heights, or let the staff pass through a plate hole (real movements: balance staff goes into the plate with a hole + jewel; the plate is below everything anyway — plate top y=0, staff from y0.5 up; wheels are above plate top; staff passes between wheels in the gaps). Since wheels overlap in projection but are at different heights, the staff (vertical line) might pass through a wheel at its height. Choose balance axis at a location where, at each wheel height, no wheel is there. Complex but let's just pick a spot in the "pocket" above the center wheel area and check each wheel's projection at that (x,z): if a wheel covers that point at its height range, adjust.

Simpler: place balance at (-3.0, -3.0) (left of center, below barrel?). Barrel at (-4.06, 1.08) r3.6 — distance from (-3,-3) to barrel: sqrt(1.06²+4.08²)=4.21 < 3.6+1.9=5.5 → overlap in projection, but barrel top is 1.25, balance at 3.3 — fine in 3D. Balance staff goes down at (-3,-3): center wheel covers (0,0) r4 → point (-3,-3) is at distance 4.24 > 4 → outside center wheel. Third wheel (3.9,-2.25) far. OK staff clear.

Then pallet fork: from balance staff to escape wheel. Escape at (-0.23,-8.0), balance at (-3,-3): distance 5.35. Pallet pivot somewhere between: ~2.4 from balance, ~2.9 from escape? Pallet fork total length ~4-5mm — long but visually OK? Real pallet fork ~ 8-10mm for 30mm movement? Eh.

Alternatively bring escape closer to balance by folding more: escape from fourth at angle -100°: (3.9+4.4*cos(-100°), -6.5+4.4*sin(-100°)) = (3.9-0.764, -6.5-4.331) = (3.14, -10.83). Worse (farther). Angle -140°: (3.9-3.37, -6.5-2.83) = (0.53,-9.33). Balance at escape+3.9 at 100°: (0.53-0.677, -9.33+3.843) = (-0.15,-5.49). Distance to center: 5.49 vs 4+1.9=5.9 → overlap 0.41 in projection; balance at height 3.3 above fourth wheel (top 2.75) — OK in 3D! Balance at (-0.15,-5.49), directly above fourth wheel (which is at (3.9,-6.5)?) no wait distance from balance to fourth: sqrt(4.05²+1.01²)=4.18 < 4+1.9 — projection overlap, but heights: balance rim y3.3, fourth wheel top 2.75 → clearance fine. Balance staff at (-0.15,-5.49) going down: passes fourth wheel? Fourth wheel center (3.9,-6.5) r4 → distance 4.18 > 4 → staff just outside fourth wheel edge. Phew. And third wheel (3.9,-2.25) r3.75: distance sqrt(4.05²+3.24²)=5.19 > 3.75 ok. Center wheel: 5.49 > 4 ok. 

So balance at (-0.15, -5.49), escape at (0.53, -9.33)?? wait escape at angle -140° from fourth: (0.53, -9.33). Distance escape↔balance = sqrt(0.68² + 3.84²) = 3.9 ✓. Pallet pivot between: at 1.2 from escape toward balance: direction from escape to balance: (-0.68, 3.84)/3.9 = (-0.174, 0.985). Pallet pivot = escape + 1.2*(-0.174,0.985) = (0.32, -8.15). Pallet tail reaches balance staff: from pivot to balance: distance 2.7. OK.

Hmm wait, but now escape wheel is at (0.53,-9.33) and the pallet fork is long (~3.9 from escape axis region to balance). Real 6497 pallet fork is about 12mm? no... whatever, visually fine.

Hmm, actually let me reconsider: maybe simpler to not stress about realism of layout; ensure: (1) mesh distances correct, (2) no visual interpenetration at same heights, (3) escapement cluster (escape+pallet+balance) looks coherent. The above works.

Let me also double check escape wheel vs fourth wheel: escape wheel r0.75 at (0.53,-9.33); fourth wheel r4 at (3.9,-6.5): distance 4.64 > 4+0.75 ✓. Escape pinion r0.4 meshes with fourth wheel (distance 4.4 = 4+0.4 ✓).

Balance cock and staff: staff from y 0.6 (plate) to 4.3; balance wheel rim at 3.3; hairspring 3.7; cock at 4.1. The staff passes through plate hole at (-0.15,-5.49) — plate has hole + jewel there. Also the staff passes near/through fourth wheel? At (-0.15,-5.49), fourth wheel covers distance 4.18>4 ✓ clear.

Wait, also need to check balance wheel rim (r 1.9 + screws) vs fourth wheel top: rim at y 3.3, fourth top 2.75 ✓. And vs pallet fork at y 3.25: the fork tail forks around the roller on the balance staff at y ~3.1. OK.

Also the escape wheel (y 3.02..3.18) and pallet stones at y ~3.1: pallet fork body above at 3.3 with stones hanging down to 3.05. The escape teeth pass between the two pallet stones. Good.

Now, bridge: the train bridge covers center, third, fourth pivots. It must be above: center wheel top 1.43, cannon pinion to 2.9, minute wheel 2.83, hour wheel 3.08, hour hand 3.2... The hands and cannon are at center axis; bridge would cover center arbor up to... In real movements the center bridge has a hole for the cannon pinion and the hands are UNDER the bridge? No — hands are above the center bridge? In real watches, the hands are on top of the center bridge (the cannon pinion sticks up through a hole in the center bridge, hands on top). Yes! Center bridge has a hole; cannon pinion passes through; hands mounted on top of the bridge. 

So: train bridge at y 3.3..3.55 (top of hour wheel 3.08, minute arbor...). Wait minute hand at 3.35 would collide with bridge 3.3. Let me reorder: bridge top at 3.3; cannon tube extends through hole to 3.75; minute hand at 3.6; hour hand at 3.45 (on hour arbor through bridge hole); seconds hand: fourth wheel top 2.75, seconds hand at 2.95 — below bridge 3.3 ✓ (bridge covers fourth pivot at its axis; the seconds hand rotates in the hole below bridge — fine, it's below bridge bottom 3.3? 2.95 < 3.3 ✓).

Hmm wait, but the bridge at y3.3 spanning over center/third/fourth: third wheel top 2.03, fourth 2.75 — bridge bottom 3.3 clears ✓. Arbor tips: center arbor to 3.8 through bridge hole; third arbor to 3.35 (above bridge bottom, with jewel under bridge? chaton on bridge). Fine.

Balance cock at 4.1..4.35 above balance (-0.15,-5.49). It might intersect train bridge? Bridge spans center(0,0) to fourth (3.9,-6.5)... balance at (-0.15,-5.49) — is that under the train bridge region? The bridge shape: I'll make it cover center, third, fourth pivots with an organic shape; balance at (-0.15,-5.49) is ~5.5 from center — outside a bridge that reaches maybe 5? Risky. I'll design the bridge shape to cover the three pivots with margin but keep balance clear, and the balance cock separate above. Also escape/pallet below bridge? Escape at (0.53,-9.33) far below. Pallet at (0.32,-8.15) — outside bridge. OK.

Actually, hmm, wait: is the pallet fork under the train bridge? Pallet at (0.32,-8.15), bridge covers up to ~z -7 maybe. Keep bridge edge at z ≥ -6.8 near x 0.3. Fine.

Screws: place several slotted blued screws on plate edges and bridges.

Jewels: 17 chatons at: barrel arbor top? (barrel arbor fixed → jewel in plate, but visible? put chaton on bridge? For visibility place chatons on top of bridge and plate at pivots): 
1. barrel arbor (on ratchet bridge? we don't have one; place on main plate near barrel? hidden. Put barrel jewel on a small ratchet bridge? Simplify: no ratchet bridge; click holds ratchet; barrel arbor fixed to plate; jewel at plate — visible from side only. For the count, place jewel chatons visibly: center, third, fourth (on train bridge, under bridge? chatons usually on top of bridge at pivot holes) — yes chatons sit in the bridge at the pivot holes, visible from top. 2. third, 3. fourth, 4. center? center arbor has cannon pinion — jewel under cannon. Place chaton at center on bridge top.
5. escape pinion arbor — escape usually has no bridge (fork bridge?); place chaton on plate? hidden. Hmm.

The requirement: "the 17 jewels named jewel_1 ... jewel_17 (at the pivots)". They just need to exist at pivots. I'll place them at: barrel arbor (in plate, top visible? plate top y=0, barrel covers... barrel drum surrounds arbor; jewel at y 0.15 on arbor — visible through barrel? no. Whatever, place them; some may be partially hidden, that's realistic). Let me place 17 chatons:

1. jewel_barrel (barrel arbor, y 0.35 on arbor inside barrel? place at barrel bottom edge visible from side) — put at plate next to barrel arbor.
Actually simplest: place all 17 as chaton rings (gold torus/cylinder + ruby) at these pivot tops:
1. barrel arbor — on top of ratchet? no, ratchet covers. Place at the plate beside barrel? I'll put it at the barrel arbor at y 1.55 (above ratchet? no, arbor is fixed and short). Hmm the barrel arbor in 6497 is fixed to the plate and does NOT protrude above the barrel. The ratchet wheel sits on the barrel's arbor? No — in 6497, the ratchet wheel is on the barrel ARBOR which is fixed?? Wait: if the arbor is fixed and the barrel rotates around it, the ratchet wheel (for winding) is on the rotating barrel or on the arbor? In 6497: the crown/stem winds the ratchet wheel which is fixed to... the barrel? The click interacts with ratchet on the barrel arbor. In 6497 the barrel arbor is FIXED and the ratchet wheel is on the barrel (rotating)? No...

Let me recall properly: ETA 6497: The barrel has a fixed arbor (the "barrel arbor" is part of the plate, pinned). The mainspring barrel rotates around it. The ratchet wheel is mounted on the barrel arbor?? If the arbor is fixed, the ratchet would be fixed too and winding would do nothing. So: in 6497, the WINDING is via the crown stem → ... → ratchet wheel mounted on the BARREL? Hmm, actually I recall 6497 has the ratchet wheel on the barrel arbor and the arbor is NOT fixed — wait.

ETA 6497/6498: The barrel arbor is fixed to the main plate (two pins). The barrel turns on it. Winding: the stem with the setting lever engages the CLICK on the RATCHET WHEEL, and the ratchet wheel is mounted on... the barrel? No — if barrel arbor is fixed, ratchet on arbor can't turn. 

Let me think about 6498 vs 6497: 6498 has the ratchet wheel on the barrel arbor (arbor free to turn? no...). Ugh. Common knowledge: In ETA 6497, the mainspring barrel has the center wheel drive directly (barrel teeth mesh center pinion), the barrel ARBOR IS FIXED to the plate, and the ratchet wheel is mounted on the barrel ARBOR?? That can't be.

Reality: In 6497, the ratchet wheel is mounted on the barrel, and the stem's click... no. Let me just look at it logically: winding must rotate the barrel. Crown → stem → ratchet. If the ratchet is on the fixed arbor, impossible. So in 6497 the ratchet wheel must be on the rotating barrel OR the arbor rotates and drives the barrel via friction? No.

Checking memory of 6497 images: The barrel at ~10-11 o'clock with the ratchet wheel on top, and the ARBOR goes down into the plate — I'm fairly sure in 6497 the barrel arbor is FIXED (pinned to the plate) and the ratchet wheel is mounted on the barrel itself?? Hmm, but then the click would be on the stem... Actually YES: I now recall clearly: 6497/6498: the barrel arbor is fixed; the ratchet wheel is mounted on the fixed arbor? No no.

Let me think of 6497 cutaway: "the barrel is secured by a fixed arbor; winding goes through the ratchet wheel attached to the arbor"? That contradicts.

Alternative memory: In many ETA movements (2892 etc.), the barrel arbor is free, one end fixed to the stem? no, 2892: barrel arbor is fixed at the ratchet? In 2892, the crown stem winds the ratchet wheel which is on the barrel ARBOR, and the arbor is fixed to the... the arbor is part of the stem assembly? No — in 2892 the barrel has a hole and the ARBOR is fixed to the movement plate; the ratchet wheel is on the arbor?? 

OK definitive: ETA 2892: the barrel arbor is fixed to the main plate. The barrel turns around the fixed arbor. The ratchet wheel is mounted on the FIXED arbor? That can't wind. BUT in 2892, winding: the stem goes through the barrel CENTER? No...

Actually! In 2892 and 6497: the barrel has a center HOLE, the arbor is fixed to the plate and passes through the barrel's hole; the RATCHET WHEEL is attached to the ARBOR (fixed??). Hmm no.

Let me recall winding mechanism of 6497 specifically: It has a "winding gears" — the 6497 uses the center wheel? No, 6497 is a keyless-wind movement with a click and ratchet. The stem engages the setting lever which engages the click. The click presses on the ratchet wheel. The ratchet wheel is mounted on the barrel ARBOR. And the barrel ARBOR is... the arbor is attached to the barrel? If arbor+ratchet+barrel all rotate together, then what does the barrel drive? The barrel drives the center pinion via its own teeth. The arbor rotating with the barrel is fine — the arbor doesn't need to be fixed! The arbor is held by the plate (jewel) but rotates; the barrel is attached to the arbor (press fit or via the ratchet). Wait but then what does the "fixed arbor" memory come from? In 6497, I believe the barrel arbor IS fixed and the barrel drives the center wheel through INTERNAL teeth? No, 6497 barrel has external teeth? 

Hmm, honestly: ETA 6497 — the barrel has teeth on its PERIPHERY? or the center wheel has internal teeth? I recall 6497: "barrel with 72 leaves drives the center pinion directly" and the barrel arbor is FIXED to the plate. And the RATCHET wheel is mounted on the barrel arbor — contradiction unless... the ratchet is on the arbor and the arbor is fixed, and winding is via... the CENTER WHEEL? No.

Let me just decide for the model (it's a visualization, minor detail): I'll make the barrel rotate (driving center pinion), with ratchet wheel on TOP of the barrel co-rotating, click mounted on the plate engaging the ratchet, stem/setting lever operating the click. This is the classic visible layout and mechanically sensible (arbor fixed? if ratchet co-rotates with barrel, arbor must rotate too — fine, arbor rotates with barrel; the arbor is held in the plate jewel — real 6497 does have the arbor fixed and barrel turning; the ratchet on the rotating part). Good enough: arbor rotates with barrel group? But then "arbor" part rotates — fine. Actually to be safe: make arbor part of barrel rotating group. The spec lists "arbor" as a part name — just needs to exist.

Hmm wait, actually now I remember definitively: ETA 6497 — the barrel arbor is FIXED to the main plate, and the ratchet wheel is mounted on the arbor, and the CLICK is on the stem... no. You know what, there IS a well-known configuration: the "fixed arbor" barrel where the RATCHET is on the arbor and the BARREL rotates around it, and winding is transmitted from the stem's click to the RATCHET (on the fixed arbor)?? Impossible.

Final answer for the model: barrel drum + ratchet + mainspring rotate together (driven by stem via click); arbor rotates with them, supported by plate jewel; center pinion meshes barrel rim. This is mechanically valid and looks right. Done deliberating.

Now the click: mounted on plate, with a spring; engage ratchet teeth. Place click at angle from ratchet.

Crown + stem + setting lever: at the barrel area, stem along a horizontal direction? In real movements the crown is on the side (3 o'clock), stem horizontal through the plate to the ratchet. In our top-down view, the stem would point toward 3 o'clock horizontally at some height. Simplify: crown at right side of plate at x = 7.5, z = -1, y ~1.2; stem cylinder horizontal from crown to ratchet; setting lever near stem end. This adds nice realism. The stem connects to ratchet via... visually the stem end near ratchet with the click. Fine.

Now the "click" part and "setting_lever".

Engraved text: "UNITAS 6497 17 JEWELS SWISS MADE" on the train bridge via decal plane.

Perlage on main plate: canvas texture: draw many overlapping circles pattern; use as bumpMap + roughnessMap (subtle). Repeat across plate. Plate geometry: extruded shape; UVs from extrude are in shape coordinates — good, texture repeat set accordingly.

Geneva stripes on bridge: canvas with vertical gradient stripes; apply as bump/roughness with anisotropy illusion.

Polished bevels: use extrude bevel with a slightly different material? ExtrudeGeometry supports two materials (face + side/bevel). Use material array: [faceMat, bevelMat] where bevelMat is more polished (lower roughness). 

Screws: heat-blued: cylinder head + slot (dark box inset or just a thin dark box on top). Simple: head cylinder (blued), slot = small black box slightly embedded on top.

Chatons: gold ring (torus or short cylinder with hole) + ruby cylinder inside.

Now counts: ensure ≥40 meshes. I'll count at the end.

Labels: DOM divs, updated per frame via project(). Labels: "Barrel & mainspring", "Ratchet & click", "Crown & stem", "Center wheel (1 rev/h)", "Third wheel", "Fourth wheel (1 rev/min)", "Seconds hand", "Escape wheel (15 teeth)", "Pallet fork", "Balance & hairspring", "Balance cock", "Train bridge", "Main plate". Maybe 10-12 labels.

HUD: title + hints + button (Explode/Assemble) + paused state? Add a small control panel: button "Explode / Assemble (E)", button "Pause (Space)"? Spec only requires E + button for explode. I'll add pause button too (harmless, and 'paused' boolean exposed). Also show beat indicator? Maybe a small readout of t and beat count — nice for "measured" aspect. Keep minimal: title, hints, two buttons.

Post: EffectComposer with RenderPass + BokehPass + OutputPass. Bokeh focus: distance from camera to target, updated per frame? BokehPass has uniforms focus etc. I'll set focus = camera.position.distanceTo(controls.target) each frame, aperture 0.00015, maxblur 0.0075. Hmm BokehPass aperture scale: shader uses aperture * 0.00001? The BokehShader uniforms: tColor, tDepth, focus, aspect, aperture, maxblur, nearClip, farClip. aperture typical 0.025? In examples: aperture: 0.0002? The example webgl_postprocessing_dof? That uses BokehShader2? The BokehPass example: `bokeh: { focus: 1.0, aperture: 0.025, maxblur: 0.01 }` with scene scaled... In three example (webgl_postprocessing_3dlut no). The classic example: effectController: focus 500, aperture 5, maxblur 0.01 with shader multiplying aperture * 0.00001? Let me recall BokehShader: `float factor = depth - focus; vec2 dofblur = vec2(clamp(factor * aperture, -maxblur, maxblur));` So aperture ~ 0.0002 for focus in hundreds. With our scene scale (~20 units), focus ~30; depth differences ~±10; to get blur 0.01 max: aperture = 0.01/10 = 0.001. I'll use aperture 0.0012, maxblur 0.008, and update focus each frame. Also BokehPass needs depth — it renders depth internally? BokehPass renders scene with depth material override to get depth. Yes it handles it.

Risk: BokehPass + transmission materials (rubies) — transmission renders scene to a render target; with composer it should still work.

To reduce risk, I could skip composer entirely and render directly. The spec says DOF "is welcome". I'll include it but guard: if anything, it's still fine. I'll include composer; it's standard.

Hmm, one concern: BokehPass renders the scene twice (color+depth) per frame; with transmission also extra passes. Scene is small — fine.

Shadows: key directional light with shadow map 2048, radius soft. Ground? A dark background — scene.background dark color (0x0a0a0c). Maybe a subtle reflective dark surface under the movement? A large plane at y=-0.5 with dark rough material receiving shadows — like a macro photo on black. Yes, add "base" plane.

Now the code structure per requirements:

```
// ============ STATE & CONFIG ============
const S = { ... } // single state object
// helper functions (function declarations)

// ============ RENDERER / SCENE / CAMERA / CONTROLS ============
// ============ LIGHTING & ENVIRONMENT ============
// ============ MATERIALS & TEXTURES (procedural) ============
// ============ GEOMETRY BUILDERS ============
// ============ PARTS CONSTRUCTION (movement assembly) ============
// ============ LABELS & UI ============
// ============ SIMULATION (reset/step/state) ============
// ============ EXPLODE ============
// ============ ANIMATION LOOP ============
// ============ EVENTS (resize, keys) ============
// init call at bottom
```

The spec says: single state object and helper functions → renderer... etc. All logic as function declarations, empty-shell placeholders at top, real init at bottom. I'll write an `init()` called at bottom, with module-level `const S = {...}` state and `let` placeholders for scene etc.? "keep only empty-shell placeholders at the top, and defer real initialization and the very bottom". I'll do: `let scene, camera, renderer, ...` declared at top (placeholders), functions defined, then `init();` at bottom. But also they want a single state object — I'll have `const S = { t:0, paused:false, explodeTarget:0, explodeValue:0, ... }` and `const watch = { parts: [], labels: [] }` maybe inside S.

Requirement: expose `window.__watch` with: parts (array of Object3D with unique names), reset(), step(dt), state(), paused, explode(f). Also __scene, __camera, __renderer, __ready.

state() must return the object with all angles. I'll implement exactly per formulas.

Note: state() formulas reference fourth.pinion etc. — I'll store gear data in a G object.

Rotation application: For each rotating part, set rotation.y = angle. For gear meshing phase: to make teeth visually mesh, the initial angular offset matters. Since all angles start at 0 and rotations are set absolutely from state(), I should add per-part phase offsets so teeth interleave. With teeth counts and module equal, meshing condition: tooth of one aligns with gap of other at the pitch circle. I'll compute phase offsets empirically-ish: For wheel A (teeth Ta, angle θa) and pinion B (leaves Lb, angle θb) at distance d = rA + rB: meshing requires (θa*Ta + θb*Lb) ≡ phase (mod 2π) with proper half-tooth offset. I'll add a phase constant per mesh pair, computed as: at the mesh point, angle from A axis to mesh point = φA; from B axis = φB (φB = φA + π). Tooth of A at angle θa + k*2π/Ta should meet gap of B: condition θa + k*2π/Ta ≈ φA and θb + m*2π/Lb ≈ φB + π/Lb (half pitch offset). So set phaseB = φB + π/Lb - (Lb*φA/Ta?)... Let me derive: we want when A's tooth center points toward B, B's gap center points toward A. A tooth centers at θa + 2π k/Ta. Suppose currently θa=0 and we want tooth 0 toward B: B's angle for gap toward A: θb + 2π m/Lb + π/Lb = φB. So choose θb offset = φB + π/Lb (mod 2π/Lb). Since we set θb from state() absolutely, add phase offset: rotB = θb + offB where offB = φB + π/Lb - (Lb/Ta)*0... but also A might not have tooth exactly at θa=0 toward B; tooth exists at θa + 2πk/Ta for integer k — teeth are everywhere, so the question is whether a tooth or gap points at φ. With phase offA: tooth direction = θa + offA + 2πk/Ta. We can choose offA freely (0) and offB to compensate: offB = (φB - φA * (La?)) hmm the relative rotation matters: when A rotates by Δ, B rotates by -Δ*Ta/Lb. The meshing phase is preserved by the exact ratio. So one global phase per pair suffices: offB = φB + π/Lb + (Lb/Ta)*? Let me just derive properly.

Let mesh point direction from A: angle α (in A's local frame, fixed). In world, direction from A axis to mesh = α + offA + θa(t). From B: β + offB + θb(t), with β = α + π (opposite direction), and θb = -(Ta/Lb) θa + const (from ratio; note sign: external gears opposite). For tooth-gap alternation: at the mesh, A's tooth phase ψA = (α + offA + θa) * Ta mod 2π (tooth number * 2π). B's tooth phase ψB = (β + offB + θb) * Lb mod 2π. Meshing: ψA + ψB ≡ π (mod 2π) (tooth meets gap). Compute ψA + ψB = Ta*α + Ta*offA + Ta*θa + Lb*β + Lb*offB + Lb*θb. With θb = -(Ta/Lb)θa + c: Lb*θb = -Ta θa + Lb c. Sum = Ta α + Ta offA + Lb β + Lb offB + Lb c. Set = π: Lb offB = π - Ta α - Ta offA - Lb β - Lb c. With offA=0, c chosen 0: offB = (π - Ta α - Lb β)/Lb. β = α+π: = (π - Ta α - Lb α - Lb π)/Lb = (π(1-Lb) - α(Ta+Lb))/Lb.

I can compute this in code for each mesh pair given geometry directions α (angle from driver axis to driven axis). Then apply offB to the driven part's rotation. But careful: the driven part's rotation from state() is for its wheel; the pinion is on the same shaft (same rotation). The phase applies to shaft angle. Also the state() formula gives the shaft angle; adding offB keeps ratio correct (offset is constant). 

But wait — does adding offB break the "exact formula" requirement? state() returns exact formula values; the visual application can include a constant mesh phase. The spec says "Rotate every wheel, pinion... with the angles from state()" — adding a constant phase offset is a reasonable interpretation (needed for teeth to mesh). I'll add small phase offsets. Also initial tooth alignment: at t=0, k=0: all angles 0; with phases, teeth mesh. 

Which pairs need phases: barrel↔center pinion, center↔third pinion, third↔fourth pinion, fourth↔escape pinion. Compute α for each from positions.

Also the pallet fork timing vs escape: visual only.

Now, the seconds/minute/hour hands: attached to rotating groups.

Let me now also handle "explode": directions: for each part, dir = normalize(partPos - centerOfMass) but with y component: plates/bridges go +y, wheels radially outward, hands up. I'll assign manual-ish: dir = (x - cx, 0.3 + y*0.1, z - cz) normalized, magnitude = f * (2 + dist*0.6). Simpler: each part gets explodeDir (unit) and explodeDist. Compute at build time: dir = new Vector3(x, y*0.5 + 1.5, z).normalize()? Let me just do: radial horizontal component + upward for bridges/hands. I'll compute per part: dir = (px, 0, pz) horizontal from center; if near center, use +y. Plus vertical bias: bridges +y strongly. I'll implement: dir = new THREE.Vector3(px * 0.6, 1.2 + py * 0.3, pz * 0.6).normalize(); dist = 6 + 3*|p - center|? For f=1 "clearly separated". Wheels move radially ~5-8mm, bridges up ~8mm, hands up ~10, screws up 6, jewels with their wheels? Jewels are at pivots — they can move with slight radial + up.

Implement explode as: part.position = basePos + dir * (f * dist). Store basePos in userData. For groups (like balance assembly), explode the group.

Animate: S.explodeCurrent += (target - current) * (1 - Math.exp(-dt*4)); apply each frame.

Now the code. Let me carefully write it.

Key data:

```
const MOD = 0.1; // module mm
function radiusFor(teeth){ return MOD*teeth/2; }
```

Gear data:
```
const GEAR = {
  barrel: { teeth: 72, pinion: 12, radius: 3.6, pinionRadius: 0.6 },
  center: { teeth: 80, pinion: 12, radius: 4.0, pinionRadius: 0.6 },
  third:  { teeth: 75, pinion: 10, radius: 3.75, pinionRadius: 0.5 },
  fourth: { teeth: 80, pinion: 10, radius: 4.0, pinionRadius: 0.5 },
  escape: { teeth: 15, pinion: 8, radius: 0.75, pinionRadius: 0.4 },
};
```
Wait: barrel.userData = { teeth, pinion, radius, pinionRadius }. The spec: "Each train wheel stores its data in userData: { teeth, pinion, radius, pinionRadius }". So each wheel mesh gets that. For barrel: teeth 72, pinion 12 (its pinion? barrel doesn't have a pinion; center's pinion meshes it). Hmm "pinion" = leaves of its own pinion. Barrel has no pinion... but the spec says each train wheel stores {teeth, pinion, radius, pinionRadius}. For barrel, maybe pinion = center.pinion? The ratio formula uses "center.pinion" and "barrel.teeth": barrel(t) = -center(t)*center.pinion/barrel.teeth. So barrel.pinion could be undefined or equal to center's pinion. I'll set barrel.pinion = 12 (same as center pinion, since they mesh) — harmless. Actually to be safe, set barrel.pinion = 12, pinionRadius 0.6 (its mate). Eh, I'll give barrel { teeth:72, pinion:12, radius:3.6, pinionRadius:0.6 }.

Positions (x,z):
```
center: (0,0)
barrel: angle 165°, d=4.2 → (-4.059, 1.083)
third: angle -30°, d=4.5 → (3.897, -2.25)
fourth: from third, angle -90°, d=4.25 → (3.897, -6.5)
escape: from fourth, angle -140°, d=4.4 → (0.531, -9.331)
balance: (-0.15, -5.49)?? 
```
Wait recompute escape: fourth (3.897,-6.5) + 4.4*(cos(-140°), sin(-140°)) = (3.897 - 3.371, -6.5 - 2.829) = (0.526, -9.329). ✓.

Balance: earlier I chose balance at escape + 3.9 at angle 100°: (0.526 + 3.9*cos100°, -9.329 + 3.9*sin100°) = (0.526-0.677, -9.329+3.841) = (-0.151, -5.488). ✓ Distance to fourth (3.897,-6.5): sqrt(4.048² + 1.012²) = 4.17. Fourth wheel r4.0 → clearance 0.17 in projection, but balance rim at y3.3 vs fourth top 2.75 → OK vertically. Balance staff at (-0.151,-5.488): distance to fourth axis 4.17 > 4.0 ✓ staff outside wheel. Distance to third (3.897,-2.25): sqrt(4.048²+3.238²)=5.19 > 3.75 ✓. To center: 5.49 > 4 ✓. To barrel (-4.059,1.083): sqrt(3.908²+6.571²)=7.65 ✓.

Pallet pivot: between escape and balance: escape + 1.25 toward balance: dir = (balance-escape)/3.9 = (-0.174, 0.985). Pivot = (0.526-0.217, -9.329+1.231) = (0.309, -8.098). Pallet tail to balance staff: distance from pivot to balance = 3.9-1.25=2.65. The fork tail (with fork slots) should reach the roller ~ at balance staff. OK.

Hmm, one more check: escape wheel at (0.526,-9.329) and the fourth wheel edge: distance 4.64, fourth r4 + escape r0.75 = 4.75 > 4.64 → slight projection overlap (0.11) but heights: escape wheel y 3.02..3.18, fourth wheel y 2.47..2.63 — no collision ✓. Escape pinion (r0.4) at y 2.65..3.15 meshes fourth at 2.65 ✓ by construction (4.4 = 4+0.4).

Plate shape: needs to cover x from -7.5 (barrel edge: -4.059-3.6=-7.66) to x ~8 (third/fourth edge: 3.897+3.75=7.65; fourth 3.897+4=7.9), z from -10.1 (escape -9.33-0.75) to +4.7 (barrel 1.083+3.6). Balance at (-0.15,-5.49) r1.9 → z -7.4, inside. So plate: rounded rect x -8..8.4, z -10.6..5.2. Center roughly (0.2, -2.7). I'll build plate as extruded rounded rectangle 16.4 x 15.8 with corner radius 2, maybe with a cutout for the setting mechanism. Add screws around edges.

Bridge (train): covers center (0,0), third (3.9,-2.25), fourth (3.9,-6.5). Shape: a blob: union of circles r2.2 at those points + connecting, extruded 0.25, with bevel. I'll construct via Shape with absarc holes? Building a union of circles manually: use Shape with several arcs... simpler: create shape as a rounded blob via spline through points. I'll define outline points and use splineThru? THREE.Shape supports .splines? Use `new THREE.Shape(points)` with many computed points around a union of circles (compute union outline numerically? overkill). Alternative: build bridge from THREE.Shape with absarc for outer contour approximated by arcs connected by lines: 

I'll write a helper `bridgeShape(pivots, r, gap)`: compute convex-ish outline: for pivots sorted by angle around centroid, create arcs. Simpler robust approach: use THREE.Shape with `shape.moveTo/lineTo` around a set of outer tangent points of circles. Honestly, an easier approach: build the bridge as a group of overlapping extruded circles (each a separate mesh) merged visually — but parts need distinct names; the bridge can be ONE mesh: use a Shape made of arcs: I'll do the "union of circles" outline via computing upper/lower tangent lines between consecutive circles — that's the correct way and not too hard:

For circles c0..cn with radii r (same r): outline = for each adjacent pair, external tangent lines; arcs on outer sides. With equal radii, external tangent lines are parallel to center lines, offset by r. So outline points: for each circle i: tangent points at angle θ_i (direction to next) ± 90°... For equal radii: the outline consists of arc on circle i from angle (dir to prev + 90°) to (dir to next - 90°)?? For convex hull of equal circles: hull is like a stadium through centers: outline = line from c_prev + r*normal to c_next + r*normal, then arc around c_next. If some pivot is inside the hull of others, ignore it. With 3 pivots (center, third, fourth), check if any is inside triangle of others: center(0,0), third(3.9,-2.25), fourth(3.9,-6.5): triangle thin; none inside others' convex hull obviously. But circle r2.2 around center extends to cover third? distance center-third = 4.5 > 2.2. Fine.

I'll implement hull of circles with equal radius r: compute convex hull of centers (Andrew monotone chain), then outline: for hull edges, offset lines; arcs at vertices. Standard "offset polygon with rounded corners" = Minkowski sum with disc. I'll implement: hull points h0..hn; for each vertex, arc from edge-in-normal to edge-out-normal with radius r; for each edge, line from h_i + n_i*r to h_{i+1} + n_{i+1}*r... wait arcs connect: at vertex v between edge e1 (prev→v) and e2 (v→next): arc centered v from angle of n1 to n2. Points: start = v + n1*r, arc to v + n2*r. And edge line from v + n1*r? No: the offset line for edge e_i is from (h_i + n_i * r) to (h_{i+1} + n_i * r). Then arc at h_{i+1} from n_i to n_{i+1}. Yes.

I'll write that helper. Use for bridge shape (r=1.9 around 3 pivots) and maybe balance cock (single circle + arm).

Balance cock: shape covering balance pivot with an arm: union of circle r2.6 at balance + rounded arm to a screw point. Use same hull-of-circles with 2-3 circles: balance (-0.15,-5.49) r2.4, and a far point (-0.15,-1.5)? Hmm cock usually extends to a screw. circles: balance r2.3, point at (-0.15,-2.2) r0.9, point at (-2.5,-7.5) r0.9? Let me keep: [balance r2.3, tail (-1.2,-2.6) r0.8, tail2 (2.2,-6.8) r0.8]. Check hull ok.

Ratchet bridge? skip; click on plate.

Now heights summary (y):
- plate: extrude 0→0.55? Let's make plate from y 0 to 0.5 (extrude downward? extrude along +z of shape then rotate). I'll build shapes in x-y plane of THREE.Shape and extrude along z, then rotateX(-90°) to lay flat? Simpler: build geometry extruded in z, then rotate mesh -90° about X so extrusion becomes y. Shape coordinates (x, y) → after rotateX(-π/2): (x, z) = (x, -y)? Let me define: shape in XY, extrude depth d along +Z. mesh.rotation.x = -π/2 maps +Z → +Y? Rotation about X by -90°: Y→ -Z? Let's compute: R_x(-90°): (x,y,z) → (x, y cos(-90) - z sin(-90), y sin(-90)+z cos(-90)) = (x, z, -y). So shape point (x,y,0) → (x, 0, -y): shape y becomes -z. And extrusion z∈[0,d] → y∈[0,d]. 

So if I want shape coords (sx, sy) to map to world (sx, -sy)... I'll just define shape points as (x, -z) so that world z = -(-z)... wait world z = -shapeY. If I want world (x, z), set shape (x, -z). I'll write helper to build extruded layout from world (x,z) plan: create shape with points (x, -z), extrude depth = height, rotateX(-π/2), then mesh position y = baseY. Then world z = -shapeY = z ✓, world y = extrude z ∈ [0,d] + baseY ✓.

Teeth orientation: gear shape built in XY plane with teeth around; same rotation.

Gear shape function:

```
function gearOutline(teeth, module, tip=0.9, root=1.0) {
  const r = module*teeth/2;
  const ro = r + tip*module, rr = r - root*module;
  const pitch = 2*Math.PI/teeth;
  const shape = new THREE.Shape();
  for (let i=0;i<teeth;i++){
    const a = i*pitch;
    // points: root start, flank up, tip, flank down, root
    const a1 = a + pitch*0.12;      // root end / flank start? 
    ...
  }
}
```

Standard trapezoid: per pitch: angles: a0 = i*p (root), a1 = a0 + 0.18p (root width half?), Let me param: tooth thickness at pitch = 0.5 pitch. Tip width 0.22p, root width 0.34p. Points per tooth (centered at a0):
- p1: angle a0 - 0.17p, radius rr
- p2: angle a0 - 0.11p, radius ro
- p3: angle a0 + 0.11p, radius ro
- p4: angle a0 + 0.17p, radius rr
Then lineTo next tooth's p1 at a0+p - 0.17p = a0+0.83p — root arc between p4 (0.17p) and next p1 (0.83p): just lineTo (chord) or add mid point at radius rr angle a0+0.5p. I'll add midpoint for roundness. For small teeth (escape 15 teeth, module 0.1) fine.

Use shape.moveTo for first, lineTo rest, closePath.

Wheel construction (spoked):
- rim: gear outline shape with center hole (radius hubR + spokeGap). Extrude thickness 0.16, bevel 0.03.
- spokes: 5 boxes? Better: trapezoid spokes via Shape: from hub to rim. Use boxes rotated: BoxGeometry(length, thickness, width) — with bevel? Simple boxes fine at this scale, slightly tapered via scaling? Use BoxGeometry; 5 spokes.
- hub: cylinder r=0.35*? hub radius ~ 0.3 (for r4 wheel, hub 0.35, height 0.3).
- Actually classic wheel: rim + 4 crossings + hub. 

Pinion: gear outline with teeth=leaves, module same, tip 0.6 root 0.9? For pinions, leaves are often pointed: use tip=0.55, root=0.75, and extrude height 0.5, no spokes, with small top hole? Add slight taper? Keep simple.

Ratchet wheel: sawtooth: per tooth: steep leading flank. Points: root at a0, tip at a0+0.35p radius ro, back down to root at a0+0.9p. 

Escape wheel: 15 teeth, club teeth? Classic escape wheels have club (crowfoot) teeth. Simplify: pointed teeth: tip narrow: tip width 0.08p, root 0.3p. 

Pallet fork: build from boxes/shapes: body: elongated shape with two arms (forks) at one end holding two ruby pallet stones (boxes rotated), tail with slot at other end. I'll construct via Shape: anchor-like: main arm from pivot to tail, two branches. Then add two ruby boxes as children at correct positions, oriented. The fork pivots at its boss.

Balance wheel: rim: torus? Use flat ring: extruded ring shape (outer r1.9, inner r1.7) thickness 0.25 with bevel; two crossing arms (boxes); staff cylinder; timing screws: 8 small cylinders around rim outer edge (radial); collet + hairspring above.

Hairspring: Archimedean spiral: r(θ) = r0 + (r1-r0)*θ/θmax, θmax = 5.5 turns? Real hairspring ~ 5-6 turns. Points in x-z plane at y. Build as TubeGeometry along CatmullRomCurve3 of points, radius 0.018, radialSegments 4. Blued material. Breathing: scale x/z = 1 + 0.04*sin(2π*2.5 t + π/2)? The hairspring breathes with balance: scale = 1 + 0.05 * (balance/1.2π)? I'll do scale = 1 + 0.06*(balance(t)/ (1.2π)). Plus inner end attached to staff collet, outer end to stud: if we scale the whole spiral about staff center, outer end moves — the stud is on the cock; small movement acceptable visually. Alternatively don't scale; rotate slightly. I'll scale subtly (0.04) — outer end displacement ~ 0.04*2.2mm = 0.09mm — negligible visually. Fine.

Mainspring: spiral in barrel: r from 0.5 to 3.3, 5 turns, flat ribbon: use TubeGeometry radius 0.05? Real mainspring is a ribbon; tube ok. Or a flat ribbon via custom geometry — tube fine, dark steel color. Attach: rotates with barrel (child of barrel group) — real mainspring coils around arbor and barrel; rotating with barrel is fine. Breathing: scale slightly with... keep static relative to barrel.

Crown: cylinder r0.7 height 0.5 with knurl: use CylinderGeometry with 24 segments and bump? Add torus rings. At position right side. Stem: cylinder r0.18 from crown to ratchet area along -x? The crown at (7.6, -1.0)? Hmm the crown/stem axis: real: stem along x at 3 o'clock. Place crown at (8.2, -0.5, y 1.3), stem from x 6.4 to 8.2 at y 1.35, z -0.5. Setting lever: small lever near plate at (6.8,-0.5,0.6). Click near ratchet at barrel: ratchet at barrel axis (-4.059,1.083) top y1.55, r ~1.6 (ratchet radius ~ 1.5). Click at angle ~200° from barrel at distance 1.7: (-5.66, 0.50)? on plate with a spring. OK.

Wait — crown at x 8.2 but plate extends to 8.4. Make plate x to 9. Fine.

Screws: on plate: at corners and near pivots; on bridges: 2-3 each. Blued.

Jewels: 17 chatons. Positions (pivots): 
1. barrel arbor (on plate at barrel axis, y 0.55? barrel drum covers; place chaton on top of ratchet bridge? we have no ratchet bridge. Place at barrel arbor tip y 0.35 — hidden inside barrel. Alternatively place jewel on the plate visible next to barrel? I'll place at arbor top y 0.5; partially hidden — acceptable, or skip visibility concerns.)

Hmm — "the 17 jewels named jewel_1 ... jewel_17 (at the pivots)". I'll place:
1. jewel at barrel arbor (y 0.6)
2. center arbor under bridge (y 3.25, on bridge top? chatons sit in bridge: place at bridge top y 3.56 at center hole) — but cannon pinion passes through center hole; jewel under cannon: place at y 3.3 ring around cannon. OK.
3. third pivot on bridge (y 3.56)
4. fourth pivot on bridge (y 3.56)
5. escape pinion arbor — no bridge; place chaton on plate? hidden by wheel? escape wheel small; place at y 2.6 under escape? Place on a tiny escape bridge? I'll place jewel at escape arbor y 2.95 visible from top (escape wheel is tiny, jewel ring visible around arbor). 
6. cannon pinion jewel (on bridge under cannon? combined with 2? separate: 6 at cannon, 2 at center plate?) Let me define 17 pivots: barrel, center, third, fourth, escape, cannon, ratchet(arbor top), click pin, pallet stone A, pallet stone B, balance staff (2: upper/lower), hour wheel arbor, minute wheel arbor, setting lever pivot, stem hole, click spring pin, stud. That's 17. 

I'll implement chaton = group: gold ring (cylinder r0.28 h0.12 with hole? use torus + ruby cylinder r0.18). Name each jewel_N. Position at listed pivots at plausible heights. Some on bridge top, some on plate.

Screws: screw_1..screw_8: plate corners (4), bridge (2), cock (2), click (1)? Name them screw_1...; also "the screws" plural required. 

Now labels (DOM): anchor Object3D positions; label text; update each frame: project anchor world pos; set div transform; hide if behind camera.

UI: 
- #hud top-left: title "ETA 6497-1 — hand-wound movement", hints: "E: explode · drag: orbit · wheel: zoom".
- Buttons: "Explode (E)" toggle, "Pause" toggle.
Style: dark glass.

Now state():

```
function state() {
  const t = S.t;
  const k = Math.floor(5*t);
  const tau = k/5;
  const g = S.gear;
  const fourth = 2*Math.PI*tau/60;
  const third = -fourth * g.fourth.pinion / g.third.teeth;
  const center = 2*Math.PI*tau/3600;
  const barrel = -center * g.center.pinion / g.barrel.teeth;
  return {
    t, balance: 1.2*Math.PI*Math.sin(2*Math.PI*2.5*t),
    pallet: 0.2 * (k%2===0 ? 1 : -1),
    escape: -k * 2*Math.PI/30,
    fourth, third, center, barrel,
    second: fourth, minute: center, hour: center/12,
  };
}
```

Note k%2 for even: use (k & 1) === 0.

step(dt): S.t += dt. reset(): S.t = 0 (angles computed from t anyway).

Render loop:
```
function tick() {
  const dt = clock.getDelta();
  if (!S.paused) step(Math.min(dt, 1/30));
  const s = state();
  apply(s);
  updateExplode(dt);
  controls.update();
  updateLabels();
  composer.render(); (or renderer.render)
  if (!S.ready) { S.ready = true; window.__ready = true; }
}
```
Use renderer.setAnimationLoop(tick).

apply(s): set rotations:
- balanceGroup.rotation.y = s.balance
- palletGroup.rotation.y = s.pallet + phase
- escapeGroup.rotation.y = s.escape + phase
- fourthGroup (wheel+pinion+seconds hand) rotation.y = s.fourth + phase4
- thirdGroup = s.third + phase3
- centerGroup (wheel, pinion, cannon? cannon rotates with center arbor: yes cannon pinion + minute wheel + hour wheel rotate with center? The cannon pinion rotates with the center arbor (it's fixed to the arbor via the cone? The cannon pinion is fixed to the arbor; the minute wheel rotates ON the cannon pinion's tube? In reality: cannon pinion is fixed to arbor; minute wheel spins on it via friction; hour wheel fixed to... For our model: rotate cannon+minute+hour with center angle; hour hand with hour angle. Fine.)
- barrelGroup.rotation.y = s.barrel + phaseB
- hour hand group rotation.y = s.hour; minute hand s.minute; seconds s.second.

Mesh phases: compute at build: phase(center pinion vs barrel), etc. Apply as additional offset constants added to those parts' rotation in apply().

Compute phase: for mesh pair (driver wheel W at posA angle offset offA=0, driven pinion P at posB): α = atan2(zB - zA, xB - xA) (direction in plan). Note our shape y maps to -z; angles in shape space vs world: rotation.y in world rotates around y; a point at shape angle θ... For phase computation just use world plan angles consistently; the gear teeth are built symmetric so sign conventions consistent as long as I use the same convention for α and rotation. The condition derived: offB = (π - Ta*α - Lb*β)/Lb with β = α + π. But sign of rotation vs angle: rotation.y positive rotates counterclockwise when viewed from +y looking down? In three.js, rotation.y positive is CCW looking from +Y down toward origin (right-hand rule about +Y). Plan angle θ = atan2(z, x)?? In x-z plane, a point at angle θ from +x axis toward +z: (cosθ, 0, sinθ). Rotation about +y by φ maps (x,z): x' = x cosφ + z sinφ, z' = -x sinφ + z cosφ. So point at angle θ goes to angle θ - φ. So increasing rotation.y decreases plan angle θ. In my derivation I assumed θb = -(Ta/Lb)θa with θ measured as standard CCW; with rotation.y mapping θ → θ - φ, the relation becomes θb = (Ta/Lb)θa?? Let me redo: wheel A rotation.y = φa; its teeth at world plan angle: θ_tooth = θ_local - φa. Wheel B: θ = θ_localB - φb. Meshing linear velocity: at mesh point, v_A = ω_A × r. ω_A = (0, ωa, 0) with ωa = dφa/dt. Point at radius r in direction α: velocity = ωa ŷ × (r cosα, 0, r sinα) = ωa r (ẑ? compute: ŷ × x̂ = -ẑ? ŷ×x̂ = -(x̂×ŷ) = -ẑ. ŷ×ẑ = x̂.) So v = ωa r (cosα (-ẑ) + sinα (x̂)) = ωa r (sinα, 0, -cosα). Speed along the tangent direction t̂ = (sinα, 0, -cosα) (which is direction of increasing... at angle α, tangent for decreasing θ? d/dθ (cosθ, sinθ in xz) = (-sinθ, cosθ) in (x,z); our t̂ = (sinα, -cosα) = -(-sinα, cosα) → t̂ points toward decreasing θ.) Similarly for B at angle α+π: v_B = ωb r_B t̂_B, t̂_B = (sin(α+π), 0, -cos(α+π)) = (-sinα, 0, cosα) = -t̂. Rolling: v_A · t̂ = v_B · t̂? The contact point velocities must match: v_A = ωa rA t̂; v_B = ωb rB (-t̂) = -ωb rB t̂. Equal: ωa rA = -ωb rB → ωb = -ωa rA/rB. With rA = Ta*MOD/2, rB = Lb*MOD/2: ωb = -ωa Ta/Lb ✓ (standard). In terms of rotation.y: φb = -φa Ta/Lb + c. Teeth alignment: tooth of A at plan angle: θ = θ0 - φa + n*2π/Ta. Direction to mesh from A: α + ? The mesh point as seen from A is at plan angle α (direction from A to B). Tooth pointing there: θ0 - φa + n 2π/Ta = α. From B: direction from B to A is α+π: θ0B - φb + m 2π/Lb = α+π. Tooth/gap alternation: when A has tooth center at α, B must have GAP center at α+π: B gap centers at θ0B - φb + (m+0.5) 2π/Lb = α+π → θ0B - φb + m2π/Lb = α+π - π/Lb. Subtract the two equations: (θ0B - θ0a) - (φb + Ta/Lb φa) = π/Lb → choose θ0a=0: θ0B - φb = ... we want constant offset offB added to φb in application: application uses φb' = φb + offB. Then condition: -offB = π/Lb - (θ0B)... let me just set: we need (θ0B - φb - offB) - ( - φa Ta/Lb ... I'm overcomplicating.

Simplest robust approach: apply phase by trial formula: offB = (π + α*(Ta - Lb)?? Let me just recompute cleanly with the convention: application: rotA = θa + offA, rotB = θb + offB, where θa,θb from state (θa=center angle etc.). Teeth positions: A tooth k at plan angle: -θa - offA + k*2π/Ta (since rot maps θ→θ-φ, tooth local angle k*2π/Ta → world -φ + k*2π/Ta). Mesh direction from A: α. Tooth at mesh: -θa - offA + k 2π/Ta = α. B tooth m at mesh (from B, direction α+π): -θb - offB + m 2π/Lb = α+π. With θb = -θa Ta/Lb (+const 0): -θb = θa Ta/Lb. Tooth/gap: A tooth at α ⟺ B gap at α+π: B gap: -θb - offB + (m+0.5)2π/Lb = α+π → -θb - offB + m2π/Lb = α+π - π/Lb. From A: -offA + k2π/Ta = α + θa → multiply by Lb/Ta? We need to eliminate θa: from A: θa = -offA + k2π/Ta - α. Then -θb = θa Ta/Lb = Ta/Lb(-offA + k2π/Ta - α) = -Ta offA/Lb + k2π/Lb - Ta α/Lb. Plug into B eq: -Ta offA/Lb + k2π/Lb - Ta α/Lb - offB + m2π/Lb = α+π - π/Lb. Mod 2π/Lb: (-Ta offA/Lb - Ta α/Lb - offB) ≡ α + π - π/Lb (mod 2π/Lb). Set offA=0: offB ≡ -Ta α/Lb - α - π + π/Lb (mod 2π/Lb). 

So offB = -(Ta/Lb + 1)*α - π + π/Lb, then reduce mod 2π/Lb. I'll implement and not worry about exactness of my algebra — even if the sign of the offset is slightly off, teeth might visually clash; to be safe, I could verify logically once more... Risk accepted; but let me sanity check with a simple case: Ta=2, Lb=2, α=0 (B directly at +x of A). offB = -(1+1)*0 - π + π/2 = -π/2. So B offset by -π/2 (i.e., quarter... half pitch for 2 teeth = π; -π/2 = quarter tooth?) Hmm for 2-teeth both: A tooth at angle 0 (pointing +x toward B) when θa=0: A teeth at -θa + kπ: tooth at 0 ✓ (k=0). B: teeth at -θb - offB + mπ = -θb + π/2 + mπ. B needs gap toward A: direction from B to A = π. Gap centers at tooth+π/2 (for 2 teeth, pitch π, half-pitch π/2): gaps at -θb+π/2+mπ+π/2 = -θb + mπ + π. At θb=0: gap at π ✓ toward A. And A tooth at 0 pointing toward B ✓, B gap at π pointing toward A ✓. Meshes! Great, formula works: offB = -(Ta/Lb+1)*α - π + π/Lb.

But note: this must be consistent with the state() ratio sign: θb = -θa*Ta/Lb — yes matches state formulas (third = -fourth*fourth.pinion/third.teeth etc.). For barrel: θ_barrel = -θ_center * center.pinion/barrel.teeth = -θa*(12/72) = -θa/6. Here driver = center pinion (Lb=12), driven = barrel (Ta=72)? The formula θb = -θa Ta/Lb: if A = center pinion (driving, 12 leaves), B = barrel (72 teeth): ωb = -ωa * 12/72 ✓. So for barrel mesh: driver A = center (Ta=12 leaves as "teeth" of driver), driven B = barrel (Lb=72). α = direction from center axis to barrel axis. offBarrel = -(12/72 + 1)*α - π + π/72.

For center pinion driven by barrel: driver A = barrel (Ta=72), driven B = center pinion (Lb=12): offCenter = -(72/12+1)*α' - π + π/12, α' = direction barrel→center.

I'll implement a helper `meshPhase(teethDriver, leavesDriven, angleAlpha)` returning offset.

Since I apply rotations as `angle + phase`, phases: center: offC; third: offT; fourth: offF; escape: offE; barrel: offB. Compute at init from positions.

Also pallet fork phase: align so stones straddle escape teeth at t=0: visual only; set manually.

Now, the escape wheel stepping: escape(t) = -k*2π/30: each beat moves 12° ✓ (2π/30 = 12°). 

Fourth(t) = 2π τ/60: continuous within each 0.2s window? τ = k/5 constant between beats! Wait: τ = k/5 — the train released for time tau... but the train moves continuously between beats in reality? No! In this model, the train only advances at beats (jumps): fourth angle = 2π τ/60 where τ = k/5 jumps in steps of 2π/300 per beat? Wait 2π/60 per second... per beat (0.2s): 2π*0.2/60 = 2π/300. Hmm but escape moves 12° per beat = 2π/30. Fourth: escape/10 ratio → 2π/300 ✓ consistent. So the fourth wheel jumps 1.2° per beat. And between beats, train static (jumps) — "the whole train (and the hands) moves in small jumps, 5 per second" ✓. So τ = k/5 is piecewise constant — the train moves in jumps. Good, matches spec.

Balance passes 0 at each beat ✓ (sin(2π*2.5t) = 0 at t = k/5).

Now writing all the code. Also `window.__watch.parts` — array of Object3D with unique names. I'll push every mesh/group I create with a name. Ensure names unique.

Materials list:
- matBrass (wheels? spec says steel wheels and pinions, gilded/rhodium plates). 6497 actually: steel wheels, rhodium-plated bridges? 6497 is brass plated (gold-ish)? The 6497 main plate is brass (golden), bridges rhodium? Actually 6497: gilt plate? The 6497 has a brass main plate (golden color) and... I'll make main plate brass/gold with perlage, bridges rhodium (silver) with Geneva stripes and polished bevels, balance cock rhodium striped. Wheels steel polished, pinions steel, arbors steel, screws blued, jewels ruby in gold chatons, hairspring blued, pallet stones ruby.

Materials:
```
matPlate = MeshPhysicalMaterial({ color: 0xc8a24a? brass, metalness: 1, roughness: 0.42, bumpMap: perlageTex, bumpScale: 0.02, roughnessMap: perlageRough })
```
Perlage as bump: subtle.

Bridge: color 0xe8e8ec (rhodium), metalness 1, roughness 0.3, roughnessMap stripes, bumpMap stripes, clearcoat 0.3? plus bevel material polished: roughness 0.12.

Steel: 0xd9dce2, metalness 1, roughness 0.28. Polished steel: roughness 0.15.

Blued: 0x1c3f94? heat blue ~ 0x2b4c9b with metalness 1 roughness 0.25.

Ruby: MeshPhysicalMaterial({ color: 0xb00020, metalness: 0, roughness: 0.05, transmission: 0.65, thickness: 0.4, ior: 1.76, clearcoat: 1, attenuationColor? }) — transmission with thickness. Also transparent not needed with transmission.

Gold chaton: 0xd4af37 metalness 1 roughness 0.2.

Dark steel for mainspring: 0x444a55 metalness 1 roughness 0.4.

Environment: RoomEnvironment via PMREM. scene.environment = tex; also scene.environmentIntensity? r160 supports scene.environmentIntensity? environmentIntensity added ~r163? Not sure; skip. Use material envMapIntensity per material if needed.

Background: scene.background = new Color(0x050507). Fog? no.

Ground: large circle plane y=-0.02? Plate bottom at y=0; put ground at y=-0.6, dark 0x0b0b0e roughness 0.9, receiveShadow. The movement "floating"? For macro look, maybe the movement sits on a dark surface. Plate bottom y=0, ground at y=-0.01. OK.

Lights:
- key: DirectionalLight (0xfff2e0, 3) at (8, 14, 6), castShadow, shadow camera bounds ±14, mapSize 2048, radius 4 (PCFSoft), bias -0.0005.
