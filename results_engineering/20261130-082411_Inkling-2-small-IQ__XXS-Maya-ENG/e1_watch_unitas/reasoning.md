The user wants a complex Three.js scene of an ETA/Unitas 6497 movement. Let me build it carefully.

Key requirements:
- One TypeScript file
- Import Three.js as `import * as THREE from 'three'`, addons from 'three/addons/...'
- tsc --strict zero errors
- WebGLRenderer appended to body
- Resize handling
- renderer.setAnimationLoop
- (window as any).__scene, __camera, __renderer, __ready
- No external assets

The watch simulation:
- step(dt), state() with exact formulas, reset(), paused, explode(f)
- window.__watch exposed

Parts list with unique names, at least 40 meshes. Names: mainspring_barrel, mainspring, arbor, center_wheel, third_wheel, fourth_wheel, escape_wheel, pinions, pallet_fork, balance_wheel, hairspring, balance_cock, stud, crown, stem, setting_lever, click, ratchet_wheel, cannon_pinion, hour_wheel, minute_wheel, jewel_1...jewel_17, main plate, bridges, screws.

Materials: PBR, environment map via RoomEnvironment + PMREMGenerator, ACES tone mapping, soft shadows. Procedural canvas textures: Geneva stripes, perlage, engraved text.

Gear shape: extruded THREE.Shape with teeth. Shape with teeth: for each tooth, compute arc points. Simpler approach: create a gear shape with teeth by alternating radius (outer radius and root radius). Use shape.moveTo/lineTo with many points.

Let me write a gear function:

```ts
function gearShape(teeth: number, module: number): THREE.Shape {
  const pitchR = module * teeth / 2;
  const outerR = pitchR + module * 0.9; // addendum ~0.9? Standard addendum = module. Use pitch + module/2? 
  ...
}
```

Actually for meshing with distance = r1 + r2 where r = module*teeth/2, the teeth outer radius should be slightly less than pitch + module/2 to avoid overlap... whatever, visual. Use addendum = module*0.8, dedendum = module*0.8.

Gear shape with teeth: for N teeth, each tooth spans angle 2π/N. Draw trapezoidal teeth: angles: root, tooth tip. Use points:

per tooth: 4 points (root start, tip start, tip end, root end). Generate shape via lineTo around full circle. That gives a gear polygon. Extrude with depth, bevel enabled small.

Spokes: wheel with spokes - build rim + hub + spokes as separate meshes merged? We can create a group per wheel: extruded gear ring (annulus with teeth) + spokes + hub + pinion. But requirement says meshes with unique names — each part in parts array. The wheel can be a Group? "parts: an array of THREE.Object3D, each with a unique non-empty name" — Object3D, so groups allowed. But it says at least 40 separate meshes. Make sure there are >=40 meshes (mesh count). Let me count meshes: barrel, mainspring, arbor, center_wheel, center_pinion, third_wheel, third_pinion, fourth_wheel, fourth_pinion, escape_wheel, escape_pinion, pallet_fork, balance_wheel, hairspring, balance_cock, stud, crown, stem, setting_lever, click, ratchet_wheel, cannon_pinion, hour_wheel, minute_wheel, motion works..., 17 jewels, plate, bridges (2-3), screws (say 8), hands (hour, minute, second). That's well over 40.

Wheel with spokes: create gear ring as extruded shape with hole? Extruded shape with teeth plus a central hole (shape.holes). Then spokes: boxes connecting hub to rim. Hub: cylinder. So center_wheel = Group containing gear mesh + spokes + hub. But the name must be on the part. I'll set group.name = 'center_wheel' and add children. Rotation applied on the group.

Actually simpler: make the wheel a single mesh via merging? Without BufferGeometryUtils merge it's fine to use groups. parts array can contain groups and meshes. "at least 40 separate meshes" — I'll count actual Mesh instances.

Explode: each part gets stored original position and an explode direction (from center, normalized, or per-part custom direction, mostly radial + up). explode(f) sets position = orig + dir * f * distance. Need mapping part -> explode offset. For each part in parts, compute direction from (x, 0?, z) center of movement... but parts above plate also move along y. I'll do: explodeOffset = (dirXZ * some, up * some). Simpler: for each part, store base position and an explode vector (dx, dy, dz). Compute dx,dz from part position relative to center normalized; dy based on part index stacking (each part rises by some amount). To make it look nice: explode lifts parts vertically by level and spreads radially.

I'll assign each part an "explodeHeight" and radial factor. Simplest: explodeVec = normalized(pos.x, 0, pos.z) * 25 * f + y-boost based on rank. Hmm, but wheels nested on same axis would overlap. Let me define per-part explode vectors manually-ish: For each part, dy = its current y plus extra lift proportional to layer index; dx/dz = horizontal radial push.

I'll do: for each part, compute horizontal dir from origin in x-z; if near zero (e.g., center wheel at origin? center wheel is at center...). The center wheel is typically at center. At exact origin dir is zero — give small up boost. I'll handle: if length < 0.5, dir = (0.7,0,0.7) normalized or something.

Explode distances: radial push ~ 18 * f for outer parts, and vertical lift by a per-part "lift" value assigned at creation (e.g., plate 0, wheels 12, bridges 26, balance cock 34, etc.). That gives a nice layered explosion.

Labels: "A text label near each main part (canvas texture or DOM is fine)". Use DOM labels? DOM labels would need projection each frame. Alternatively canvas sprite textures in 3D. Use THREE.Sprite with canvas-generated text. That's fine and avoids DOM layout. Sprites always face camera. I'll add labels for main parts: barrel, center, third, fourth, escape, balance, pallet, crown, hands. Maybe 8-10 labels. Toggle? Just keep them; maybe small. Could add slight opacity. I'll add labels as sprites with canvas text, positioned near parts, and in explode they should follow? Labels attached to the parts so they move along. I'll parent labels to parts... but parts rotate; sprite inside rotating group still faces camera, position fine. Parent to part group at offset.

Text engraved on bridge: canvas texture with text drawn, applied to bridge top face? Bridge is an extruded shape; applying a canvas texture with text to all faces would look odd. Alternative: separate thin plane with transparent canvas text texture placed just above the bridge. That reads as engraving. I'll do a small plane with dark engraved-looking text (drawn with shadow) sitting on the bridge surface.

Geneva stripes: canvas texture with vertical gradient stripes, used as map/roughnessMap on bridge material. Perlage: canvas with overlapping circles pattern on plate. Blued hairspring: canvas-drawn spiral? Hairspring geometry: create spiral tube or flat spiral line. "a blued hairspring as a thin flat spiral" — make a flat spiral using THREE.Shape? Better: create points along archimedean spiral, TubeGeometry with small radius, or a flat ribbon. Use TubeGeometry (radius 0.08) with many segments — looks like wire. Blued steel material (dark blue, metalness). Attach to balance; rotate/breathe: the "breathing" — scale the spiral slightly with balance motion. I can scale hairspring group by 1 + 0.06*sin(...). Or vary coil radius via scale. Do scale breathing.

Mainspring: flat spiral inside barrel — similar spiral tube, dark steel. Could rotate slowly with barrel.

Barrel: cylinder with toothed gear outer edge? The barrel is a wheel with teeth (barrel.teeth=72). Extruded gear as barrel drum + side. I'll make barrel a gear-shaped extrusion with a top lid, and mainspring visible? If barrel has lid, spring not visible. Make barrel as open drum: gear ring + bottom + spring inside + arbor. Maybe a semi-open top ring so spring visible. Simplify: barrel gear ring (72 teeth extrusion), barrel arbor cylinder, mainspring spiral flat inside, no lid or partial lid. Good enough.

Pallet fork: shape with two pallet stones — extruded shape, steel. Balance wheel: rim (torus or ring extrusion) + spokes + screws around rim (small cylinders) + staff. Balance cock: bridge above balance. Stud: small cylinder on cock where hairspring attaches.

Crown & stem: at side, crown = ridged cylinder, stem = thin cylinder horizontal along x? In a horizontal plate movement, stem axis is horizontal (side). Place at e.g. +x or back side. Crown axis horizontal. Setting lever near. Ratchet wheel on top of barrel arbor (with click). Cannon pinion, minute wheel, hour wheel: motion works on center axis — minute wheel meshes with cannon pinion, hour wheel... Simplify: stack on center axis: cannon pinion (drives minute hand via center shaft?), hour wheel & minute wheel. Real 6497: cannon pinion driven by center wheel, minute wheel friction... I'll place cannon_pinion at center axis top, minute_wheel on top, hour_wheel below/above with hour hand. Hands: hour and minute hands as thin boxes/shapes above, second hand at fourth wheel axis (with long shaft).

6497 is a pocket-watch style with sub-second at 6 o'clock. Fine.

Jewels: 17 small red cylinders (translucent, transmission) with gold chatons (torus/cylinder rings). Place at pivots: barrel (1? barrel usually no jewel... whatever, name them at pivot locations), center (2), third (2), fourth (2), escape (2), pallet (2), balance (2), plus motion works... just place 17 at sensible positions: barrel arbor 1? Let me just place: barrel 1, center 2, third 2, fourth 2, escape 2, pallet 2, balance 2, cannon 1, hour wheel 1, ratchet 1 = 16... need 17: add one more at minute wheel. Fine.

Screws: blued slotted screws — cylinder with a slot (small dark box on top or a slot drawn via... simplest: cylinder + thin dark box slightly above top face to fake slot, or canvas texture on cap). Use cylinder + small dark box. ~8 screws around bridges.

Bridges: shape extruded with rounded ends — classic bridge shape: elongated rounded rectangle with lobe ends. Create shape with arcs. Bridge over escape/balance area, another over center ("balance cock" is separate). Two bridges: "center_bridge"? Names required: balance_cock, bridges plural. I'll name bridge_1, bridge_2 maybe plus "mainspring barrel bridge"? Keep names: 'bridge_going_train' and 'bridge_balance' (balance_cock separate). Names must be unique non-empty; fine.

Main plate: big cylinder (or extruded rounded shape) with perlage texture, brass/rhodium. Movement is round — a disc. Radius ~30 mm (6497 is ~16.5 lignes ≈ 37mm? Actually 6497 is about 16.5''' ≈ 37 mm diameter? 6497 diameter is 36.6mm? Let's use radius 17, so 34mm diameter). Scale: 1 unit = 1 mm.

Layout positions (x-z plane, y up), radius ~16.5:

Let me design gear layout. Module 0.15? Requirement: "Use one tooth size (module) per mesh, e.g. 0.1 mm". Barrel 72 teeth: pitch radius = 0.1*72/2 = 3.6 mm. Center 80 teeth → r=4. But distance barrel→center = 3.6 + centerPinionR. Center pinion 12 leaves, pinionRadius = module*12/2 = 0.6 (using same module 0.1? pinions typically different module but keep same). Distance = 4.2. Chain: center pinion radius 0.6; third 75 teeth → r 3.75; center→third distance = 3.75 + centerPinion(0.6)? No: center_wheel drives third_pinion? No wait: "Each wheel drives the PINION of the next one". Barrel wheel meshes with center pinion: barrel radius 3.6 + center pinion radius 0.6 = 4.2 distance. Center wheel meshes with third pinion: center radius 4.0 + third pinion radius 0.5 = 4.5. Third wheel meshes with fourth pinion: 3.75 + fourth pinion 0.5 = 4.25. Fourth wheel meshes with escape pinion: 4.0 + escape pinion 0.4 = 4.4. Escape wheel 15 teeth r=0.75.

These are small (radius 4). So movement radius 16.5 is way bigger; that's fine, add more empty plate. Real 6497 ~37mm. Good.

Positions: put barrel at left (-6, z=-2)? Let me lay out in a fan: barrel at (-7.5, -1), center at (0, 0)? distance barrel-center should be 4.2. Let me place:

- barrel at (-4.2, 0) with center at (0,0): distance 4.2 ✓. Barrel radius 3.6 — barrel at center of movement, overlapping? Movement radius 16.5 ok.
- third: center radius 4.0 + third pinion 0.5 = 4.5 from center: place third at angle 100° from barrel direction: third at (4.5*cos(100°), 4.5*sin(100°)) = (-0.78, 4.43). Hmm let me keep chain going up-left to up-right. Let's set barrel at left, train spreading to the right and up.

Simpler layout:
- barrel: (-6.5, -3.5)
- center: (0, 0)? distance = sqrt(6.5²+3.5²)=7.4 ≠ 4.2. 

Let me just do explicit positions satisfying distances:
- center at (0, 0)
- barrel at (-4.2, 0) (distance 4.2 ✓)
- third at (0, 4.5)? distance 4.5 ✓ (direction up)
- fourth: third radius 3.75 + fourth pinion 0.5 = 4.25 from third. Place fourth at (4.25 * sin(60°)...). Direction away from center: place at angle 55°: (4.25*cos(55°)?) Let me place fourth at (3.4, 6.9)? direction (0.44,0.9): dist 4.25 check: 3.4²+ (6.9-4.5)² = 11.56+5.76=17.3, sqrt=4.16 close. Let me be precise: third at (0,4.5). Choose fourth direction angle 60° from vertical: fourth = third + 4.25*(sin60, cos60) = (0+3.68, 4.5+2.125) = (3.68, 6.63).
- escape: fourth radius 4.0 + escape pinion 0.4 = 4.4 from fourth, direction angle 120°: escape = fourth + 4.4*(sin120? ) hmm escape typically near balance. escape = fourth + 4.4*(cos(150°)?, ...). Let me choose escape = fourth + 4.4*(0.94, 0.34)?? Let me just pick direction 30°: escape = (3.68 + 4.4*cos(30°)?, ...) Actually let me use angle: escape at direction (sin(-30°)?...). 

Let me simplify with angles:
- barrel angle 180° from center: barrel = (4.2*cos(180°), 4.2*sin(180°)) = (-4.2, 0) ✓ (in x,z)
- third angle 75°: third = (4.5*cos75°, 4.5*sin75°) = (1.16, 4.35) ✓ distance 4.5 ✓
- fourth angle 20° relative to third, i.e. position = third + 4.25*(cos(-25°), sin(-25°))? Direction away from center-ish. Let me do direction perpendicular chain: from center to third is angle 75°. Turn by -60°: angle 15°. fourth = third + 4.25*(cos15°, sin15°) = (1.16+4.10, 4.35+1.10) = (5.26, 5.45). Distance check: sqrt(5.26²+5.45²)=7.6 — fine within plate.
- escape: direction angle 75°-70°... from fourth, direction angle -40°: escape = fourth + 4.4*(cos(-40°), sin(-40°)) = (5.26+3.37, 5.45-2.83) = (8.63, 2.62). Hmm that heads back toward center-right. Real layouts snake. OK but plate radius 16.5 fine.

Alternatively make chain more compact/snake-like: barrel at angle 200°, third 100°, fourth 30°, escape -30°. Eh — my numbers are fine. But z is "back" in screen; camera from front-above. Fine.

Balance/pallet: pallet fork near escape wheel, balance near pallet. Pallet at escape + small offset toward balance: place pallet between escape and balance. Balance at escape + direction * 2.6. Place balance at escape + 2.8*(cos(-10°)?...). Balance is big (radius ~5). Position balance at (escape + (1.5, 3.2))? Place balance at (9.5, 6.2)? Let me just place balance above escape area: balance at (7.6, 5.6)?? Must check balance not overlapping fourth at (5.26,5.45) — 2.4 apart, balance radius 5 would overlap visually. Move balance further: balance at (9.8, 6.3), distance from fourth (5.26,5.45) = sqrt(4.54²+0.85²)=4.6 — still close but balance is above (y higher), overlapping is fine since different heights (balance sits on cock above plate). Real movements have balance over the plate area. OK.

Pallet at midpoint between escape (8.63, 2.62) and balance (9.8, 6.3): place at (9.1, 4.3). Good, escape teeth r 0.75, pallet near escape: pallet should be closer to escape. Pallet at (8.9, 3.6).

Crown/stem at right side (x positive), at z = 0? Stem axis horizontal along x, entering from +x side at plate height. Place at (16, 0.8, -?) Hmm crown at side of movement right: stem along x at z = -3 (near barrel side?). Typical crown at 3 o'clock. Place at (15.5, 0, -2), stem axis horizontal (rotate cylinder z? cylinder default along y; rotate to align x). Setting lever inside near edge.

Ratchet wheel on barrel arbor: above barrel, radius 2.2, with click next to it. Ratchet at barrel axis, y above barrel top.

Motion works above center wheel: cannon_pinion at center axis, minute_wheel, hour_wheel, minute hand, hour hand. Second hand long post on fourth wheel.

Y layers (plate top at y=0? Let's set plate thickness 2.5, plate top y=0; parts above):
- plate: cylinder from y=-2.5 to 0. Top surface y=0.
- barrel: y 0.8 (sitting on plate), height ~2. Gear extrude depth along z then rotate? Extrude is along z; rotate x by -90° so extrusion along y. I'll create gear meshes rotated so thickness along y.
- train wheels at y: center 1.2 (above plate), third 2.6, fourth 4.0? Real movement: wheels stacked at different heights with bridges. Pinions mesh: barrel(0.8..2.8) & center pinion, center wheel & third pinion at same height band, etc. For simplicity visual stacking:
  - mainspring/barrel: wheel plane y≈1.5 (barrel drum height 2.4)
  - center wheel: y≈2.2? but center wheel meshes with barrel teeth — needs same plane. Barrel teeth plane y≈1.5; center pinion spans y 1.0-2.5; center wheel at y≈1.5? No wait: barrel drives center pinion: barrel gear ring and center pinion mesh at barrel height. Center wheel itself (80t) at center axis at same height? No — center wheel on same arbor as center pinion; both at similar heights: pinion below wheel? Typically wheel and pinion are at different heights but both on same axis; meshing is at the pinion's plane.

Let me set: barrel gear plane y = 1.3. center pinion plane y = 1.3 (meshes with barrel). center wheel (80t) plane y = 3.2. third pinion plane y = 3.2 (meshes with center). third wheel plane y = 1.6? Hmm that collides with barrel plane visually but different x-z location, fine — wheel at its axis, meshes with pinion.

Actually simpler consistent scheme:
- Level A (lowest, y=1.3): barrel gear (72t), center pinion, third wheel?, ... 

Chain heights: barrel meshes center pinion → plane Ys. center wheel meshes third pinion → plane Yc. third wheel meshes fourth pinion → plane Yt. fourth wheel meshes escape pinion → plane Yf. escape wheel plane Ye.

Alternate two heights: Y_low = 1.2, Y_high = 2.9.
- barrel gear at y=1.2 (drum from 0.3 to 2.1)
- center pinion at y=1.2 (spans 0.7-1.7), center wheel at y=2.9? But center pinion on center arbor and center wheel at y=2.9 — fine (arbor tall).
Wait but center wheel at y=2.9 meshes with third pinion at y=2.9. ✓. third pinion spans 2.2-3.4 on third arbor. third wheel at y=1.2. third wheel meshes with fourth pinion at y=1.2 ✓. fourth pinion on fourth arbor. fourth wheel at y=2.9. fourth wheel meshes with escape pinion at y=2.9? escape pinion spans 2.2-3.4. escape wheel at y=1.6? Escape wheel meshes at its pinion (second pinion) — the escape wheel is driven by fourth wheel via escape pinion: escape pinion at y=2.9 meshes with fourth wheel at 2.9 ✓, escape wheel at y=1.8 (lower, sticking through? no—escape wheel on same arbor lower). Hmm escape wheel at 1.8 vs third wheel at 1.2 vs barrel at 1.2 — different x-z so OK.

Heights get complex; visually it's fine as long as meshing pairs are coplanar. Let me finalize:

- plate top y = 0
- barrel: gear extrusion centered y=1.25 (thickness 1.6 tall drum: from 0.45 to 2.05). Teeth visible.
- mainspring inside barrel at y=1.25 (flat spiral, thickness 0.25) — place at y=1.0 inside drum; drum open top? Give barrel a lid ring at y=2.1 but with big center hole showing spring. Arbor through center.
- center_pinion at y=1.25, height 1.0.
- center_wheel (80t, spokes) at y=3.0.
- third_pinion at y=3.0.
- third_wheel (75t) at y=1.35.
- fourth_pinion at y=1.35.
- fourth_wheel (80t) at y=3.0.
- escape_pinion at y=3.0 (8 leaves).
- escape_wheel (15t) at y=1.5.
- pallet_fork at y=1.5 (above escape wheel, engaging) — pallet at y≈1.5.
- balance_wheel at y=3.2? Balance typically above. Balance at y=3.4 on its own staff with hairspring above at y=4.1, balance_cock at y=4.6.
- ratchet_wheel at y=3.3 above barrel (barrel arbor top).
- cannon_pinion at center axis y=3.7 (above center wheel), minute_wheel at y=4.1? hour_wheel below minute wheel... motion works above plates: hour_wheel y=3.5, minute_wheel y=4.0, cannon pinion y=3.6. Hands at y=5.0 (above everything): minute hand y=5.15, hour hand y=4.9? Hour hand below minute hand. Second hand on fourth axis long post up to y=5.0.
- Bridges: going-train bridge covering center/third/fourth at y=4.4 with cutouts? Simplify: a long bridge shape covering from barrel area to escape, at y=4.3, supported by 2-3 screws and jewels on top? But center/third/fourth wheel top pivots need bridges — put bridge above them. But then hands above bridge... Hands are above bridge? No, hands are above the dial side; bridge side is plate side. For visual, stack: plate, wheels, bridges on top with jewels/screws, then balance cock on very top, then hands above all at y≈5+. It'll look busy but fine.

Hmm, but if bridge covers wheels, wheels' tops hidden — that's realistic (bridges cover them). Bridge at y=4.2 covering center-third-fourth axes. Escape/pallet not under bridge (balance cock covers balance). Bridge with rounded shape; jewels on bridge at center/third/fourth axes at y=4.35.

Balance cock at y=5.2 (above balance). Hands at y=6.0/6.3? Getting tall. Maybe drop hands high but camera frames fine. Alternatively hands above balance area... real 6497 hands are above dial not above movement. Whatever—visually nice.

Simplify heights:
- balance wheel y=2.6 (rim plane), staff from 1.5 to 4.2.
- hairspring y=3.5, stud at side.
- balance_cock y=4.3.
- bridge_train y=4.0 over center/third/fourth (long rounded shape from (0,0) to (3.7,5.5)-ish covering axes). Hmm center at (0,0), third at (1.16,4.35), fourth at (5.26,5.45) — a long bent bridge; make two bridges: bridge_center (covers center & third) and bridge_fourth (covers fourth & escape). Two tapered rounded bridges. OK.
- hands: hour y=5.4, minute y=5.7, second y=5.9? second post from fourth axis tall: second hand y=5.9. Hmm balance at 2.6 with cock 4.3 — hands at 5.4+ above everything. Camera will see. Fine.

Explode direction: mostly radial + per-part lift. part.userData.explode = Vector3. Set explode(f): for each part: pos = basePos + explodeVec * f. Store basePos at setup.

Jewels: 17 positions at pivots (both ends? one per axis on bridge side + balance). Just place 17 jewels: barrel(1 top? place at barrel arbor top on bridge? barrel not under bridge...). List placements:
1. jewel_1: center axis on bridge (0, 4.15, 0) gold chaton
2. jewel_2: center axis... maybe on plate side? Not visible. Place all on visible side: 
Let me place 15 on bridges/top pivots + 2 for pallet/balance:
1 center, 2 third, 3 fourth (bridge tops), 4 escape (bridge top? escape not under bridge — escape has its own small bridge? put jewel on a small bridge over escape: bridge_escape? That adds part). I'll place escape jewel on... Let me have bridge_2 cover fourth and escape: from fourth (5.26,5.45) to escape (8.63,2.62). OK escape jewel on bridge_2 top.
4 escape, 5 pallet (on plate near pallet pivot, small bridge? just jewel on plate), 6 balance top (on balance cock), 7 barrel arbor (on... barrel not bridged; place jewel set into plate next to barrel? put on barrel bridge? I'll add small bridge over barrel? Hmm.

Simplest: 17 jewels placed: barrel 1 (on a small bridge over barrel arbor — name bridge_barrel? yes, add third bridge covering barrel), center 2 (tube? just two: one on bridge_center, one on plate under? hidden), ... I'll place 17 visible red jewels: on three bridges: bridge over barrel (1), bridge_center covering center+third (2 jewels), bridge over fourth+escape (2), balance cock (1), pallet (1 small on plate), plus decorative? No—keep honest: pivot jewels: barrel 2, center 2, third 2, fourth 2, escape 2, pallet 2, balance 2 = 16, cannon pinion 1 = 17. 

I'll place top-side jewels all visible: barrel top on bridge_barrel, center top on bridge_center, third top on bridge_center, fourth top on bridge_2, escape top on bridge_2, pallet top (small bridge? place on tiny cock or directly), balance top on balance_cock, ratchet side... and "bottom" jewels visible from top not possible. Just stack: I'll place 17 jewels as visible ruby dots with gold chatons at: barrel bridge 1, center bridge 1, third bridge 1, fourth bridge 1, escape bridge 1, balance cock 1, pallet plate 1, + on the bridge screws area? No more pivots left on top.

Decision: add bottom jewels as visible from side? They'd be under plate. Alternative: The movement shown without dial, bridges on top: top jewels = barrel, center, third, fourth, escape, balance = 6. Other pivot jewels can be on the plate sides or on wheels... Real 6497 has jewels only for escapement/balance mostly plus some train. 17 jewels typical: balance 2, pallet 2? (pallet usually 2: both pallet arbor and... ) eh.

I'll place 17 jewels at mixed visible locations: top pivots (6), plus on the plate next to each train axis at plate level under the wheels (visible through wheel gaps? somewhat hidden but meshes exist) — being visible isn't strictly required. I'll place them at plate level adjacent to axes: barrel plate jewel, center plate, third plate, fourth plate, escape plate = 5 (total 11), pallet plate 2 (total 13), balance plate jewel 1 (14), cannon 1 (15), ratchet... hmm. Add hour wheel pivot? motion works not jeweled typically. Add two more: minute wheel? I'll do: cannon_pinion 1 (15), minute_wheel 1 (16), second/fourth already counted... 

Final (17): barrel_bridge, center_bridge, third_bridge, fourth_bridge, escape_bridge, balance_cock (6), plate-level: barrel, center, third, fourth, escape (5 → 11), pallet 2 (13), balance plate 1 (14), cannon pinion 1 (15), minute wheel 1 (16), ratchet... one more: hour_wheel 1 (17). 

Names jewel_1..jewel_17 in that order.

Screws: 8 blued screws: 2 on bridge_barrel, 2 on bridge_center (one each end?), 2 on bridge_2, 2 on balance cock. Each screw = group(cylinder + slot box). "the screws" required as part of list — just make several screw meshes named screw_1..screw_8.

Ratchet wheel & click: ratchet on barrel arbor top at y=3.0 (above barrel, below bridge? barrel bridge covers center arbor...). Barrel arbor: arbor cylinder from barrel; ratchet at y=2.6, click beside it pivoting. Click = small lever shape, static-ish (could wiggle but keep static or slight oscillation). I'll rotate click slightly with... keep static.

Crown: knurled/ridged cylinder at x=18, axis horizontal. Ridges: torus stack? Use cylinder with canvas texture? Simpler: cylinder + many small boxes around? Use a ridged look via cylinder with radial segments 24 and flatShading plus darker material; plus a crown tube (smaller cylinder) and stem (thin long cylinder) going to movement edge, setting lever inside near edge.

Hands: hour (short wide), minute (long thin), second (thin with counterweight, blued). Shape: extruded shapes from Shape (lance-like), rotate around y. Hand rotation: mesh with rotation.y = -angle (since clock hands rotate clockwise looking down). Sign: looking from above (+y), clockwise = negative rotation around y. state gives angles increasing; minute/hour increase; we rotate hands by -angle. Wheels rotate by whatever sign; use rotation.y = angle (fine).

Wheel rotation directions: barrel negative, center positive (2π τ/3600), third negative, fourth positive, escape negative. In render: set rotation.y = state value. Since gears in x-z plane with y up, rotation about y.

Gears meshing: rotation signs match formula signs (third = -fourth*pinion/teeth etc.). ✓.

Mainspring rotation: follows barrel (rotation.y = barrel). Ratchet: fixed-ish (rotates with barrel? ratchet is on arbor, turns with arbor = barrel direction). Set ratchet rotation.y = barrel too.

Cannon pinion: rotates with center? Cannon pinion = center motion. cannon rotation = center... minute hand = center angle. hour = center/12. Set minute_hand.rotation.y = -center, hour_hand.rotation.y = -center/12, second.rotation.y = -fourth.

Note hands: direction — set negative so they sweep clockwise viewed from above.

Camera: position (14, 26, 30)? Movement radius ~17. Camera above and front: pos (10, 24, 34), lookAt (0, 1, 0). OrbitControls target (0,1.5,0). minDistance 8, maxDistance 80.

Lighting: key DirectionalLight with shadows (soft: shadow.mapSize 2048, radius), fill directional/hemisphere lower intensity, rim directional from behind. Dark background: scene.background dark (0x0a0c10) plus fog? Fog subtle. Environment: RoomEnvironment via PMREMGenerator for reflections; scene.environment = pmrem.fromScene(new RoomEnvironment()).texture. RoomEnvironment import from 'three/addons/environments/RoomEnvironment.js'.

Shadows: plate receives; wheels cast. renderer.shadowMap.enabled = true, type PCFSoftShadowMap.

ACES tone mapping: renderer.toneMapping = THREE.ACESFilmicToneMapping; exposure ~1.1.

Procedural textures via canvas:
1. Geneva stripes: canvas 512x512, vertical gradient bands with sinusoidal shading, slight noise. Use as map on bridge materials (with metalness ~0.9, roughness 0.35, envMap). Also use as roughnessMap maybe. Texture wrap repeat.
2. Perlage: canvas 512, overlapping circles pattern (grid of circles with radial gradient), for plate top. Plate top as separate circle mesh with this texture? Plate cylinder with material array? Simpler: plate cylinder side material + top disc mesh with perlage texture slightly above? I'll make plate = cylinder (rhodium/gilt), plus a top disc mesh (circle) with perlage map at y=0.01. Name them 'mainplate' and 'mainplate_perlage'? Requirement: "the main plate" — name 'main_plate'. Both parts can have names.
3. Engraved text plane: canvas with transparent bg, dark text "UNITAS 6497 17 JEWELS SWISS MADE", drawn with slight emboss (light offset shadow). Plane on bridge_center top.
4. Hairspring: geometry spiral, no texture needed.
5. Label sprites: canvas text with small dot/line? Just text with subtle background.

Gear generation details:

```ts
function createGearGeometry(teeth: number, module: number, thickness: number, opts?): THREE.ExtrudeGeometry {
  const pitchR = module * teeth / 2;
  const addR = pitchR + module * 0.75;
  const dedR = pitchR - module * 0.85;
  const shape = new THREE.Shape();
  const N = teeth;
  const step = (Math.PI * 2) / N;
  // trapezoid tooth: angles within step
  const aRoot = 0.18 * step, aTip = 0.32 * step; // fractions
  for (let i = 0; i < N; i++) {
    const a = i * step;
    const pts = [
      [dedR, a], [addR, a + step*0.14], [addR, a + step*0.34], [dedR, a + step*0.48],
    ];
    ...
  }
}
```

Better: build full outline: for each tooth, points: rootA=(dedR, a+0), tipA=(addR, a+0.15step), tipB=(addR, a+0.35step), rootB=(dedR, a+0.5step), then connect with arc-ish lineTo. Polygon with straight lines fine. Then closePath. Extrude with bevel (bevelThickness 0.06, bevelSize 0.05, bevelSegments 2) — chamfered edges look nice. Extrude depth = thickness - 2*bevel. Rotate to horizontal: geometry.rotateX(-Math.PI/2)? Extrude runs along +z; rotateX(-90°) maps z→y. Then y offset.

Wheel with spokes: Shape with teeth outline + hole circle (inner radius = pitchR*0.62?) then spokes as separate boxes + hub cylinder + ring? If gear outline has hole, it's a ring with teeth — good, with 6-8 box spokes crossing. Spokes: box width 0.5, length from hub to rim. Rotate copies around y. Pinion (leaves): small gear with fewer teeth, thicker teeth (lantern pinion look): gear shape with teeth 8-12, radius module*leaves/2, cylinder-ish tall. Just use same gear generator with bigger addR? Fine.

Escape wheel: special shape — 15 pointed teeth (triangle-ish). Use gear generator with narrower tip fraction for pointy teeth. Add option tipSharp. Good enough.

Mainspring & hairspring spiral: 

```ts
function spiralPoints(turns, r0, r1, y): THREE.Vector3[] {
  const pts = [];
  const total = turns * Math.PI*2;
  for (let i=0;i<=200;i++){
    const t=i/200; const a=t*total; const r=r0+(r1-r0)*t;
    pts.push(new THREE.Vector3(Math.cos(a)*r, y, Math.sin(a)*r));
  }
}
```
TubeGeometry along CatmullRomCurve3(pts), radius 0.07 for hairspring (blued), mainspring radius 0.18 dark steel. For mainspring lying flat (in x-z), points in x-z plane — fine, tube flat.

Balance wheel: rim = torus (radius 2.6, tube 0.35) or extruded ring; 6497 balance is a smooth rim with screws. Use torus + 8 small cylinders (screws) around rim + 4 spokes? Balance usually has 2-3 arms. I'll do ring (torus) + cross spokes (2 boxes? actually a bar) + hub + staff cylinder + 8 gold screw studs around rim. Name balance_wheel group.

Pallet fork: extruded shape: heel + two arms with pallet stones (small red-ish? pallet stones usually not red; steel or purple — use steel with subtle). Shape: from origin, draw fork: I'll make simple shape: long thin body with two stone boxes at end. Build group: body (extruded shape), 2 stones (small boxes, dark red/steel). Rotate around y at pallet position pivot. pallet angle = state.pallet (rotation.y = pallet? pallet fork rotates about vertical axis here since plate horizontal — yes pallet swings in x-z plane). rotation.y = pallet.

Balance rotation.y = balance angle. hairspring rotation follows balance (attached to staff) and breathes scale. To breathe: hairspring.scale.set(s,1,s) where s = 1 + 0.08*sin(2*π*2.5*t)... amplitude relate to balance angle. Use s = 1 + 0.05*sin(2*PI*2.5*t). Parent hairspring to balance staff group so rotates with balance. Stud: separate small cylinder at cock, stationary, hairspring outer end near stud. If hairspring rotates with balance, its outer end moves away from stud... visually fine since subtle angle (216° amplitude?? that's large — 1.2π = 216°! Balance amplitude 216° total? sin amplitude 1.2π rad = 216°?? No: balance = 1.2*π*sin(...) → amplitude 216 degrees of rotation? That's ±216°, huge but it's what formula says. Actual watch ~270°. Visual will spin oddly but follow spec. Hairspring rotating ±216° would look weird attached to stud; but okay. Alternatively parent hairspring to balance and accept. Or counter-rotate stud end... keep simple: hairspring in balance group rotating with balance. Fine.

Wait — rotating the balance wheel ±216° with spokes: symmetric so fine.

Explode implementation:
parts: push {obj, base:Vector3, dir:Vector3(lift-weighted)}. On explode(f): obj.position.copy(base).addScaledVector(dirvec, f). Compute dirvec per part: horizontal radial from (0,0) normalized * radialAmount + up * liftAmount. radialAmount maybe 6 for outer parts? "every part moved away from the centre, along its own direction" — radial explosion. lift: plate stays (0), wheels rising staggered. I'll assign lift per part manually via helper arg.

Also jewels/screws attached to bridges should move with bridge? If jewels are separate parts with own explode vectors, they'd separate from bridge — that's fine for exploded view ("every part moved away"). But keeping sub-part hierarchy (jewel as child of bridge) would move with bridge — simpler for coherence but then explode lift must differ per bridge, and "every part" individually... The requirement: "explode(f): every part moved away from the centre, along its own direction, clearly separated". So each of the 40+ parts gets own vector. Independent parts explode individually — good.

But labels: parent label sprites to their part → they move with part. Good.

Structure: each part is a top-level Object3D (added to scene or a watchGroup). Positions set via part.position. Gear geometry rotated so mesh centered at its y position? I'll set mesh.position.y = level, geometry centered vertically at origin (translate after rotateX by -depth/2? Extrude from z=0..depth; after rotateX(-π/2), y from 0..-depth? rotateX(-90): z→y? Let's compute: rotateX(-π/2) maps +z to... rotation about x by -90°: y→ -z? Let me just: geometry.rotateX(Math.PI/2)? rotateX(π/2): (y,z) → (z? ...) Point (0,0,1) under rotateX(π/2): y' = y cosθ - z sinθ = -1? For θ=π/2: y' = -z? Using rotation matrix: y' = cosθ*y - sinθ*z = -z; z' = sinθ*y + cosθ*z = y. So (0,0,1) → (0,-1,0). Extrude along z becomes along -y. Then translate y by thickness/2 to center. Or use rotateX(-π/2): y' = z, z' = -y: (0,0,1) → y=1. Extrude along +y, geometry y from 0..depth; translate by -depth/2 to center. I'll do rotateX(-Math.PI/2) then translate(0, -depth/2?, 0)... actually translate(0, -(depth)/2, 0) makes it centered. Fine. Simpler: after rotateX(-π/2), call geometry.translate(0, -thickness/2, 0)? That centers around 0? extrude z∈[0,thickness] → y∈[0,thickness], translate -thickness/2 → centered. But bevel adds above/below slightly — fine.

Spokes in wheel group: boxes along x rotated by k*π/3 (6 spokes), length = pitchR - hubR, centered at radius (hubR+pitchR)/2... box along x centered then rotate group. y same plane as gear.

Hub: cylinder radius hubR(0.9?), height slightly more than gear.

Pinion: separate part on same axis at different plane.

Ratchet wheel: gear 45t r=2.25? on barrel arbor. y=2.6. With a hole? fine solid with spokes? Give it gear+hub.

Crown position: right side +x, at z=-2, y=1.2, axis along x: cylinder rotated z by 90°? Cylinder y-axis default; rotate to x: rotation.z = π/2. Crown radius 1.6, length 1.4, ridged: use flatShading with 20 segments + darker grooves via texture? I'll make ridges via a canvas bump/roughness? Simplest good look: two cylinders (crown + tube) with metal material + 18 small boxes around crown as reeded edge? That's 18 meshes — increases count fine. But keep simpler: crown cylinder with radialSegments=36 flatShading metalness, plus 2 thin torus grooves. Good enough with nice material.

Stem: cylinder along x from crown to movement edge, y=1.2, z=-2, thin radius 0.35, length from x=16 to x=10.

Setting lever: small angled lever near (12, 1.5, -2)? Inside edge. Make shaped extrude, steel, static.

Click: near ratchet: small lever at barrel axis offset. y=2.9? on top of ratchet? Place beside barrel: click pivot at (bx+1.8, 2.75, bz+1.0), angled. Static rotation slight.

Arbor: cylinder through barrel center y 0..3.3, radius 0.45, steel. Arbor name 'arbor'. Barrel arbor rotates? Arbor rotates with barrel (they're fixed). Set rotation.y = barrel for arbor? Arbor is a cylinder (symmetric) — rotation invisible unless square. Add a square-ish top? Fine, rotate anyway.

Barrel toothed gear: gear with 72 teeth r 3.6 thickness 1.5, plus bottom disc + spring.

Actually wait — barrel has 72 teeth with module 0.1 → radius 3.6. That's small relative to plate radius 16.5. The movement will look sparse. Real 6497 barrel is huge (~half the movement). Our scale: plate radius 15, barrel r 3.6? 6497 barrel almost fills. But spec fixes teeth/module ratios: barrel72 module0.1 → 3.6mm radius. So plate can't be 16.5 or barrel looks tiny. Make plate radius 12, and camera closer. Radii: barrel 3.6, spacing barrel-center 4.2; escape end at ~9. Plate radius 11.5. OK.

Let me set plate radius 11.5, thickness 2.4. Background dark.

Layout (final, x,z):
- center (0,0)
- barrel at angle 160° from center: barrel = (4.2*cos160°, 4.2*sin160°) = (-3.95, 1.44)
- third at angle 80°: (4.5*cos80°, 4.5*sin80°) = (0.78, 4.43)
- fourth = third + 4.25*(cos25°, sin25°) = (0.78+3.85, 4.43+1.795) = (4.63, 6.22)
- escape = fourth + 4.4*(cos(-35°), sin(-35°)) = (4.63+3.60, 6.22-2.52) = (8.23, 3.70)
- balance at (8.6, 7.2)? distance from escape (8.23,3.7): 3.5 — balance staff near escape, pallet between: pallet at (8.5, 5.3). Hmm pallet should be adjacent escape wheel edge. Pallet at (8.4, 5.0), balance at (8.2, 6.9)? Balance radius 2.8 → extends to 9.7 in z, plate edge 11.5 ok. Distance pallet to escape 1.3 ok. 

Plate radius 11.5 covers: barrel extends to (-3.95-3.6=-7.55) ok; escape 8.23+0.75 ok; fourth 4.63; all within 11.5 ✓. Sub-second at ~(4.6,6.2) — position for subdial nice.

Bridges:
- bridge_barrel: rounded bar over barrel: from (-3.95,1.44) toward direction... barrel bridge spans barrel arbor to a screw point: make a tapered shape from barrel axis to (-7.5, 4.5)? Length ~5. Covers arbor. y=3.4 (above barrel top 2.05 + ratchet? barrel bridge under ratchet?). Ratchet at y=2.6 — bridge over barrel at y=3.4 would clash with ratchet (2.6 top ~3.0). Barrel bridge at y=3.5, ratchet top 3.1, ok. But then arbor above bridge? Arbor top at 3.3... ok whatever, visual.

Hmm, actually let me reduce complexity: bridge_barrel holds barrel arbor jewel; ratchet above bridge (y=3.8)? Real: ratchet on top of barrel arbor above everything. Set ratchet y=4.0, arbor height to 4.3. OK:

- barrel gear y=1.2 (from 0.4 to 2.0)
- barrel arbor y center ~2.3, height 4 (0.3..4.3)
- mainspring y=1.15
- ratchet y=4.0 (on arbor top)
- click on plate next to ratchet at y=3.7? click beside barrel arbor at y=3.7 pivoting... click must contact ratchet: place click at barrel axis offset, y=4.0. Click pivot at (-5.9, 4.0, 0.2), angled toward ratchet.
- bridge_barrel at y=3.45? If ratchet at 4.0 above bridge, ok bridge at 3.45. Bridge spans barrel to plate edge. Jewel on bridge at barrel axis y=3.6.

- center wheel y=2.9, center pinion y=1.2, center arbor. bridge_center at y=4.1 covering center & third axes? Center axis (0,0), third (0.78,4.43) — bridge shape connecting them (bent). Make bridge shape: two lobes (circles) connected by body — classic. I'll build bridge shape via Shape with absarc lobes. y=4.1. Jewels at center & third axes on bridge y=4.28. Screws at both lobes' outer ends.

- bridge_2 over fourth (4.63,6.22) and escape (8.23,3.7). y=4.1. Jewels 4.28. Screw each end.
- balance_cock: over balance (8.2,6.9), y=4.5. Jewel 4.68. Screw. Stud mounted on cock near balance rim.
- cannon_pinion y=3.5 (above center wheel 2.9)? Cannon pinion on center axis. minute_wheel y=3.9? hour_wheel y=3.3 adjacent meshing with cannon... For looks: hour_wheel at y=2.0? The motion works on top of center wheel: hour wheel (48t? small) y=3.3, cannon pinion y=3.75, minute wheel y=4.0? overlapping bridge at 4.1 — clash. Lower: center wheel 2.4? Let me shift: wheels lower.

Ugh, heights. Let me restructure with cleaner stack:

- plate top y=0
- barrel gear: y=1.1 (0.3..1.9)
- spring inside y=1.05
- center pinion: y=1.1 (0.6..1.6)
- center wheel: y=2.15 (1.85..2.45)
- third pinion: y=2.15
- third wheel: y=1.05
- fourth pinion: y=1.05
- fourth wheel: y=2.15
- escape pinion: y=2.15
- escape wheel: y=1.0
- pallet fork: y=1.0 (same plane as escape wheel, engaging) — pallet stones at y≈1.0
- balance: rim plane y=2.6; staff from y=1.6 to 3.6; hairspring y=3.25; stud at y=3.25 offset; balance_cock y=3.9
- bridges (train + barrel + fourth/escape): y=3.0? They must sit above wheels (center wheel top 2.45) → bridge y=2.75 (thickness 0.5, top 3.0). But balance staff at 2.6... balance is outside bridge area (balance at (8.2,6.9), bridge_2 covers fourth/escape at (4.6..8.2, 3.7..6.2) — close to balance; keep bridge lower, balance rim at 2.6 above bridge_2 (top 3.0)?? balance rim would be under bridge top — collides visually if overlapping x-z. Balance at (8.2,6.9), bridge_2 lobe at escape (8.23,3.7) radius ~1.8 → up to z=5.5; balance rim inner edge z=4.1..9.3 — overlap z 4.1-5.5 in x 6-10. Hmm overlap. Move balance further out: balance at (8.6, 8.6)? plate r 11.5 ok. Distance escape→balance 4.9. Pallet at (8.3,5.9)? Pallet between: at midpoint (8.4,6.1)? distance escape→pallet 2.4, pallet needs to touch escape wheel (r 0.75): pallet stones reach toward escape. Place pallet at (8.15, 4.9), balance at (8.5, 7.6). Balance rim z from 4.8 to 10.4, bridge_2 escape lobe z 1.9..5.5 x 6.4..10 — balance x 5.7..11.3 z 4.8..10.4: overlap region exists (z 4.8-5.5). Raise balance above: balance rim y=3.4, above bridge_2 top (3.0) ✓ visually fine (balanced above bridge — actually realistic, balance sits above). Set balance rim y=3.4; staff 2.2..4.6; hairspring y=4.3; cock y=4.9. Hands above all: hour 5.6, minute 5.9, second 6.2? Long. Camera far enough. OK let me just go with it; heights are arbitrary as long as no bad intersections.

Bridges y=2.75 (main), barrel bridge y=2.75 as well (above barrel top 1.9). Ratchet on barrel arbor at y=3.2 (above bridge). Arbor top 4.6? Arbor from 0.3 to 4.4.
Click at y=3.2 near ratchet.

Motion works on center axis:
- hour_wheel y=2.7? bridge at 2.75 covers center at (0,0) radius ~1.9 lobe → hour wheel under bridge? Motion works usually above bridge on dial side. Put motion works above bridge: cannon_pinion y=3.15, minute_wheel y=3.45 (meshes with hour wheel), hour_wheel y=3.0? They need meshing: minute wheel meshes with cannon pinion? Spec: "The cannon pinion, minute wheel and hour wheel (the motion works, 12:1)". Place: cannon_pinion on center axis y=3.15; hour_wheel on idler offset? In 6497, cannon pinion drives minute wheel which drives hour wheel. Layout: minute_wheel on offset axis? That adds an axis... simpler classic: minute wheel loose on center axis, hour wheel on center axis? Hour wheel is on center axis concentric; minute wheel also center axis? Then minute wheel rotates with center and hour wheel with hour angle — concentric is correct! hour_wheel radius 2.6 at y=3.3, cannon_pinion radius 0.9 at y=3.3? They'd overlap visually concentric — that's actually how: hour wheel has internal teeth driven by cannon... simplify: hour_wheel (48t? draw teeth 40) flat ring y=3.3; minute_wheel? hmm "minute wheel" separate — In real watches minute wheel is on the cannon pinion... It's fine, artistic license: 
- cannon_pinion: small pinion at center axis y=3.2 (drives, rotates with center) — but bridge covers center at 2.75..3.0 top. Cannon above bridge y=3.25.
- minute_wheel: y=3.6, on center axis? Then it must rotate with center too (friction). minute_wheel = center angle.
- hour_wheel: y=3.1, center axis, rotates hour (center/12). Concentric rings look nice: hour_wheel outer ring, minute wheel above it, cannon pinion hub. Radius: hour_wheel 2.4, minute_wheel 1.6, cannon 0.8. All on center axis. Good visual stack.
- Hands: hour y=5.3 (on hour wheel post? hour post from y=3.3 to 5.3), minute y=5.7 (post from cannon), second hand long post on fourth axis to y=5.5? fourth axis at (4.63,6.22) — second hand there, y=5.5. hour/minute hands at center (0,0).

Total height ~5.7, diameter 23. Camera at (13, 16, 22) target (0,1.5,1) — fits.

Second hand: thin blued lance with counterweight circle. Hour/minute: steel/brass hands, dauphine-ish shapes (extruded triangle-ish shape). Second hand blued.

Also sub-second dial? No dial (open movement). Fine.

Text engraving on bridge_center: plane with text "UNITAS 6497" + "17 JEWELS" + "SWISS MADE" — two lines small. Place on bridge top between lobes, rotated flat. Also "name" — requirement says engraved text "UNITAS 6497 17 JEWELS SWISS MADE". Good.

Labels (sprites) for main parts: BARREL, CENTER, THIRD, FOURTH, ESCAPE, BALANCE, PALLET, CROWN. Attach small canvas text sprites above parts (y +2). Use scale ~ (4,1.2). Sprites with depthTest false? If depthTest false they render through — maybe keep depthTest true, they float above parts, fine. I'll set depthTest true but renderOrder... keep simple: sprite at y+2.5 above part, always visible from top camera.

Explode vectors: For each part, dir = normalize(x, 0, z) (if near zero, use up only / small random fixed). magnitude = 5..9 radial + lift j*? To get "clearly separated", radial push 6-9 and vertical lift scaled by an index so layers separate: lift = baseLift + layerIndex*1.5? Simplest: per-part custom: I'll give each part an "explodeUp" value (its role layer) and radial amount; final vector = dir*radial + up*(up). With f in [0,1].

Let me define helper: addPart(obj, name, opts={radial, lift, basePosition}). Store base = obj.position.clone() at end of build (after positioning). explodeVec computed then.

Jewel explode: they move up with 2× bridge lift? Just give jewels high lift so they float above bridges.

Now code the gear shape function:

```ts
function gearShape(teeth:number, module_:number, pointy=false): THREE.Shape {
  const pitchR = module_ * teeth / 2;
  const add = module_ * (pointy ? 1.0 : 0.75);
  const ded = module_ * 0.9;
  const rt = pitchR + add, rd = pitchR - ded;
  const step = Math.PI*2/teeth;
  const shape = new THREE.Shape();
  for (let i=0;i<teeth;i++){
    const a=i*step;
    const tipHalf = step*(pointy?0.12:0.16);
    const tipStart = a+step*0.28 - tipHalf... 
```

Let me define fractions: root occupies most; tooth tip centered at a+step/2. Points:
- p0 = polar(rd, a + step*0.02)
- p1 = polar(rt, a + step*0.30)
- p2 = polar(rt, a + step*0.44)  (tip flat)
- p3 = polar(rd, a + step*0.72)
then next tooth at a+step continues from p3... gap from p3 to next p0 is arc along rd (lineTo fine, polygonal).
Start: shape.moveTo(polar(rd, 0)); loop teeth lineTo each; closePath. For pointy escape wheel: p1,p2 closer together & rt higher → triangular teeth.

Holes for wheel (not pinion/barrel/ratchet): center hole radius = hubR*0.55 (for arbor) — for wheels with crossings, hole circle radius = pitchR*0.55 to make ring. Shape holes: path circle absarc. Gear ring extruded with hole + spokes boxes + hub cylinder (hub radius 0.8) covering hole center... hub cylinder separate mesh radius 1.0, then center hole in gear ring radius 1.0? spokes connect hub to rim. OK: wheelRing hole r = pitchR*0.55; spokes from hub r=0.9 to rim inner r=pitchR*0.55+. 

For small fourth wheel same approach (pitchR 4). Escape wheel (r 0.75): too small for spokes — solid disc wheel with pointy teeth + center hub boss + 4 tiny... just solid with hole. Escape wheel real has 4 crossings; make small hole + 4 spoke boxes. OK include.

Pinions: gear generator with teeth=leaves, module same, but thicker (depth) and slightly larger teeth height: leaves should mesh into wheel teeth spaces. Pinion radius = module*leaves/2. Use same generator pointy? Pinion leaves rounded — use normal trapezoid with tip flat. Lantern pinion: tall leaves, addR = pitch + module*0.9.

depths: gears thickness: barrel 1.6, center 0.7, third 0.7, fourth 0.7, escape 0.55, pinions 0.9, ratchet 0.55, hour/minute wheels 0.5, cannon 0.7.

Materials:
- brass: MeshPhysicalMaterial color 0xc9a227? "gilt": 0xd4af37-ish, metalness 1.0, roughness 0.3, clearcoat 0? envMap handles reflections. For wheels steel: 0xd8d8dc metalness 1 roughness 0.22.
- bridge material: brass with Geneva stripes map, roughness 0.4, metalness 0.9. Rhodium option: 0xcfd2d6 with stripes. I'll use golden bridges (rhodium? 6497 usually gilt/nickel). Use warm gold bridges + rhodium plate? Plate: rhodium/nickel with perlage. Bridges: gold stripes. Screws blued (0x2a4d8f? blued steel ~ 0x1f3a93 with high metalness... blued screws color 0x243b6b, roughness 0.35).
- jewels: MeshPhysicalMaterial color 0xc01030, transmission 0.6? Transmission needs transparent scene... transmission works with env. Use color 0xd21f3c, metalness 0.1, roughness 0.05, clearcoat 1, emissive 0x400010 slight, opacity... "translucent red jewels (transmission or clearcoat)" → use transmission: 0.5, thickness 0.5? Transmission may look dark without proper env; RoomEnvironment gives good env. Use transmission 0.75, ior 1.7, color red. Plus gold chaton: torus around jewel (gold).
- hairspring: MeshPhysicalMaterial color 0x2e4a8a (blued), metalness 0.9, roughness 0.3.
- hands blued for second; hour/minute hands: polished steel or blued? Use dark polished steel.

Canvas textures:

Geneva stripes (512²): vertical bands: for x, shade = base + sin(x/λ)*amp with sharp-ish band edges: draw linear gradients per stripe. Implementation: fill background gradient gray; for each stripe (width 64), draw linearGradient horizontal from light to dark with curve. Simple: for x in steps compute color via function and fillRect 1px columns — 512 fillRects fine.

Perlage (512²): background dark steel; draw grid of circles (spacing 46, radius 40) offset alternate rows; each circle radial gradient from rgba(255,255,255,0.10) center to transparent, plus stroke arc dark? Classic perlage: circular grains. Draw concentric-ish arcs. Keep simple: radial gradients + slight stroke. Plate material map with perlage, metalness moderate, plus roughnessMap same canvas maybe.

Engrave text canvas (512×128): transparent, text in dark brown/grey with light offset for emboss: draw text twice: offset light (rgba(255,255,255,0.35)) then dark (rgba(60,40,20,0.9)). Font: 'bold 44px Georgia, serif'. Text: "UNITAS 6497" big and "17 JEWELS · SWISS MADE" smaller, or single line "UNITAS 6497 17 JEWELS SWISS MADE". Requirement string exactly: "UNITAS 6497 17 JEWELS SWISS MADE". I'll draw it as one or two lines containing that exact string. I'll put line1 "UNITAS 6497" line2 "17 JEWELS SWISS MADE"? Then the exact contiguous string not present. Keep single line: "UNITAS 6497  17 JEWELS  SWISS MADE" — contains "UNITAS 6497 17 JEWELS SWISS MADE" if single spaces: "UNITAS 6497 17 JEWELS SWISS MADE". Yes single line that exact string, small font (32px) to fit 512 → use 512x64 canvas, font 30px. Fit width: ~34 chars × ~18px = 612 too wide at 32px Georgia? Use font 24px, or canvas 1024x64 font 36px. Fine.

Label sprite canvas: per label, canvas 256x64, text white with dark outline, small circle marker? Just text with slight background pill (rgba(10,10,10,0.55)) rounded rect. Sprite scale (3.2, 0.8).

Numbers check: parts list & names (unique):
plate: 'main_plate', 'mainplate_perlage'? counts as separate mesh, name 'perlage_top'? I'll name plate 'main_plate' (cylinder) and top disc 'perlage' — hmm "the main plate" singular ok. Give top disc name 'plate_perlage' — unique non-empty ok.
bridges: 'bridge_center', 'bridge_fourth_escape', 'bridge_barrel', 'balance_cock', screws: 'screw_1'..'screw_8'
train: 'barrel'? required name 'mainspring_barrel' — use that for barrel group: 'mainspring_barrel' (gear+drum), 'mainspring', 'arbor', 'center_wheel','center_pinion','third_wheel','third_pinion','fourth_wheel','fourth_pinion','escape_wheel','escape_pinion','ratchet_wheel','click','cannon_pinion','minute_wheel','hour_wheel','minute_hand','hour_hand','second_hand'
escapement: 'pallet_fork','balance_wheel','hairspring','stud','balance_cock'
crown: 'crown','stem','setting_lever','crown_wheel'? not needed.
'mainplate' done.
jewels jewe_1..17: 'jewel_1'..'jewel_17' (each group chaton+ruby? "translucent red jewels" — jewel mesh ruby; chaton separate named 'chaton_1'.. or same group). Parts array entries can be groups; meshes inside count toward 40+ meshes. 
hands, 'movement_base'? enough.

Count meshes: plate2 + bridges4 + balance_cock1 = 7; train wheels 7 groups × (ring+6spokes+hub) ≈ 7×8=56... way over 40. 

Unique names: part names unique — groups get names, children mesh names auto (mesh names can duplicate? requirement: each part with unique non-empty name; parts array = objects with names; children names irrelevant but I'll keep them named too or default).

Jewel chatons: gold ring torus + ruby cylinder. Both in jewel group named jewel_N.

Screws: blued cylinder + slot (dark thin box) → group 'screw_N'.

Explode: parts list = all top-level parts with base positions; screws/jewels are top-level too (not children of bridges) so they fly separately. 

Now code structure:

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
```

Maybe BokehPass for DOF — adds complexity; "welcome" but optional. I'll skip Bokeh, keep good lighting. Or include simple? Skip to reduce risk.

Scene setup, camera, renderer with shadows, PMREM environment.

Materials via helpers.

Build functions:
- polar(r, a): [x, z]
- makeGearRing(teeth, module, thickness, hubR, pitchR): returns group with gear mesh (with hole), hub, spokes.
  holeR = hubR*0.9? For ring: hole radius = pitchR*0.58; spokes from hubR=1.05 to holeR+0.25; hub cylinder radius 1.0, height thickness+0.4.
- makePinion(leaves, module, thickness): solid-ish gear (no hole) with center hole small (arbor) holeR 0.42? With hole in shape: yes holes.
- makeEscapeWheel: gear shape pointy teeth + spokes(4).
- makeBridge(length, lobeR end1, lobeR end2, thickness, material): Shape: rounded capsule with circular lobes: path: start at (-L/2,0) ... classic bridge: two circles connected. Shape: moveTo, arc left lobe 180°, line to right, arc right lobe, close. Simpler: capsule = rounded rectangle: use shape with absarc at both ends. I'll do: shape.absarc? For an extruded capsule: build via moveTo(-L/2, -w/2), lineTo(L/2, -w/2), absarc(L/2, 0, w/2, -π/2? ...). Let me just do stadium shape: two semicircles radius r= w/2 at x=±L/2 connected by lines. Extrude. Plus slight bevel via extrude bevel → chamfered look ✓ ("polished bevels on the bridges").
- bridge slightly different widths: param width, plus taper? Stadium fine.
- Geneva stripes via canvas texture with repeat wrapping; rotation along bridge length maybe. fine default.

Hairspring spiral tube: turns 6, r0 0.35, r1 1.9, y 0 in group; group positioned at balance axis; attach other end to stud (stud at cock edge, not rotating). hairspring rotates with balance (add to balance assembly group? but balance_wheel is a part that rotates; hairspring separate part rotating too — set hairspring.rotation.y = balanceAngle (same). Breathing: scale.

Stud: small cylinder on balance_cock edge at balance axis + r_offset, plus tiny pin. Place at angle: stud position = balance pos + (2.1, 0, 1.3)? Stud holds outer end; place at (bx+1.9, cockY? no—hairspring at hairspring y). Stud vertical cylinder at hairspring height near cock. It's a part 'stud' fixed.

Pallet fork shape: extruded shape from points: a long fork: draw shape like: narrow rectangle from pivot toward escape, two prongs... I'll draw polygon: 
coords (local x forward): pivot circle at 0; body from 0.2 to 2.2 length, width 0.5; at end two pallet stones angled. Simplify visual: group: pivot cylinder; body box angled; two stone boxes (dark) at tip; counterweight box behind. Looks like fork. Good with materials.

Setting lever: small extruded L-shape near stem inside plate edge at (10.5, 1, -2)? plate radius 11.5 at angle... z=-2, x=10 ok inside. Lever steel.

Click: small lever with angled tip near ratchet: group: pivot + shaped body, positioned at radius from barrel axis; rotation slight static.

Ratchet: gear 46t r 2.3? Ratchet on barrel arbor above barrel bridge: barrel at (-3.95,1.44); ratchet y=3.3. Click pivot near it at (-6.6, 1.44+?) ... click beside ratchet at distance 2.5: position (-6.3, 3.3, 0.6). fine.

Crown at x = +13.8 (plate edge 11.5, crown outside), y=0.8, z=-3. Hmm z=-3 near edge: stem from crown into plate to z=-3. Setting lever near. Crown ridges: cylinder radius 1.5 length 1.6 along x + torus grooves + knurl via 24-segment flat shading. stem radius 0.32 from x=9 to x=13.

Jewel positions (y just above surfaces):
Bridges top y = 2.75+0.25=3.0. jewels at 3.05 on bridges:
- jewel_1 barrel on bridge_barrel (barrel axis) y=3.05
- jewel_2 center, jewel_3 third on bridge_center (lobes)
- jewel_4 fourth, jewel_5 escape on bridge_2
- jewel_6 balance on balance_cock y=4.95... balance cock top? cock at y=4.35..4.85. jewel_6 y=4.9.
Plate-level jewels (y=0.06, at axes, partially visible under wheels — fine):
- jewel_7 barrel, jewel_8 center, jewel_9 third, jewel_10 fourth, jewel_11 escape
- jewel_12 pallet (pallet arbor), jewel_13 pallet (pallet... one pallet jewel? pallet fork has pivot + arbor jewel? place two near pallet) 
- jewel_14 balance plate jewel (under balance axis, y=0.06? balance at 3.4... plate side jewel hidden; still ok)
- jewel_15 cannon pinion axis jewel on bridge_center? bridge_center top between lobes? place at center axis y=3.05 but center lobe occupied by jewel_2. Put jewel_15 on bridge_center third? Hmm. Place jewel_15 minute wheel? I'll place: jewel_15 at cannon pinion (bridge center top, offset near center lobe edge) — visually a second red dot near center. jewel_16 hour wheel? Place near center too?? Too many dots same spot. Instead place remaining: jewel_15 on hour_wheel axis? same axis...

Alternative: jewels on plate sides visible around edges? I'll place:
- jewel_12, jewel_13: pallet fork pivot (on plate) and balance plate jewel
- jewel_14: pallet? Let me just define positions list:
  jewel_12: pallet pivot (8.15,0.06,4.9)
  jewel_13: balance bottom (balance axis, y=0.06)
  jewel_14: barrel? counted...
Let me recount: 6 bridge jewels + 5 plate train (barrel,center,third,fourth,escape) = 11; + pallet 1 (12) + balance plate 1 (13) + cannon on cannon? cannon is above bridge center; put jewel on cannon? "jewels at the pivots" — cannon on center axis = same as center pivot. Use minute_wheel pivot? I'll put jewel_14 on setting area? no.

14: cannon_pinion axis top on bridge?? I'll place jewel_14 at minute_wheel axis = center axis again — visually overlapping jewel_2 at bridge top. Offset y: minute_wheel at 3.6, jewel at 4.05 above minute wheel with tiny chaton — looks like jeweled center. OK: jewel_14 at (0, 4.1, 0) on top of cannon pinion. jewel_15 at hour? hour wheel ring center empty... place at (0, 3.0?) inside hour wheel ring: y=2.95 hidden under minute hand hub. fine: jewel_15 at (0, 3.62, 0)?? overlapping jewel_14... 

Simpler: jewels 14,15,16,17: four jewels on the flow: put two on setting lever area? No.

Honest approach: top pivots = barrel, center, third, fourth, escape, balance (6) + pallet fork pivot (1) + plate-side train 5 (6+5=11) + plate side pallet lower? = 12, + plate center lower = 13, + plate fourth lower? included... Ugh.

Decided list (17):
1 barrel bridge, 2 center bridge, 3 third bridge, 4 fourth bridge, 5 escape bridge, 6 balance cock,
7 plate barrel, 8 plate center, 9 plate third, 10 plate fourth, 11 plate escape,
12 pallet plate, 13 balance plate,
14 cannon (center axis top, y≈4.05), 15 minute_wheel (center axis, y≈3.6)?? overlapping... 

OK fine — 14: cannon at (0,4.02,0); 15: ratchet? ratchet isn't jeweled IRL but whatever: place jewel_15 on barrel arbor top at ratchet center? Ratchet has square hole. No.

New plan: put 15,16,17 on the sub-seconds / motion side: minute_wheel jewel at (0,3.62,0), hour_wheel jewel at (0,3.28,0) buried in hour wheel ring — visible as red dot in ring center ✓, cannon at (0,4.02,0). Three concentric red dots at center at different heights — actually looks nice (like real watch center stack? not really but pretty). And pallet 12, balance 13 stay. Total 17 ✓. Unique names jewel_1..17 ✓.

Explode lifts:
- plate: 0 (and perlage disc stays)
- wheels/pinions: lift 2 + stagger; radial push depends on distance from center: radial = 7; but center is at origin → center wheel barely moves radially; give it lift only. Good: "moved away from the centre, along its own direction" — for center (at origin) direction undefined; lift only, fine.
- bridges lift 7; jewels lift 9 (float above bridges); screws lift 8.5; balance assembly lift 12; hands lift 10; cock lift 11; stud 11; ratchet lift 6, click lift 6; crown/stem/lever lift 4 with radial dir (crown far → big radial move; nice).
- lift formula: I'll pass explicit `lift` and `radial` per part.

Implementation: after creating part at position p, store base=p, dir = (p.x,0,p.z) normalized (if len<0.6, use (0.0) → only lift; maybe use hash direction (0.7,0,0.7)*small), vec = dir*radial + (0,lift,0). explode(f): pos = base + vec*f.

Render loop: 
```
const dt = clock.getDelta();
if (!watch.paused) watch.step(Math.min(dt, 1/30));
const s = watch.state();
apply rotations: balance_wheel.rotation.y = s.balance; hairspring rotation & scale; pallet; escape_wheel (and its arbor?) rotation.y = s.escape; fourth_wheel & pinion? rotation of fourth: fourth wheel and pinion rotate together = s.fourth; but fourth wheel is separate part from escape pinion... the escape pinion rotates with fourth wheel? No — escape pinion is on the escape axis, driven by fourth wheel. Wait: fourth wheel meshes into escape PINION; escape pinion on escape arbor; escape wheel also on escape arbor. So escape pinion & escape wheel rotate together = s.escape? s.escape = -k*2π/30 — that's escape wheel angle. And s.fourth = fourth wheel angle. fourth pinion rotates with fourth wheel → s.fourth. escape pinion with escape wheel → s.escape. Arbors rotate with their wheels.
```
Rotation assignment:
- barrel: mainspring_barrel group, mainspring, arbor, ratchet_wheel → s.barrel
- center_wheel, center_pinion, cannon_pinion, minute_wheel, hour_wheel? hour = s.hour, minute = s.minute = s.center. minute_wheel & center_wheel & cannon → s.center. hour_wheel → s.hour.
- third_wheel & third_pinion → s.third
- fourth_wheel & fourth_pinion → s.fourth
- escape_wheel & escape_pinion → s.escape
- pallet_fork → s.pallet
- balance_wheel, hairspring → s.balance; hairspring scale breathe
- minute_hand → -s.minute; hour_hand → -s.hour; second_hand → -s.second
- click: small oscillation? static.

Set rotation.y values. Note groups positioned at x,z with children at local origin — rotation about own y ✓.

Hands geometry: shapes in x-z? Build hand shape in XY (like extruded) then rotate flat? Build hand pointing +z? I'll create hand shape in 2D (x,y), extrude thickness 0.12, rotateX(-π/2) to lie flat, and shape drawn along +y→ becomes -z? After rotateX(-π/2), shape's y-axis maps to -z? rotateX(-π/2): (0,1,0) → (0, cos(-90)*1, ... ) y'=z? recompute: rotation about X by angle θ: y' = y cosθ - z sinθ; z' = y sinθ + z cosθ. θ=-π/2: cos=0, sin=-1 → y' = z, z' = -y. So (0,1,0)→(0,0,-1): shape's +y becomes -z. If hand drawn along +y (pointing up in canvas), after rotate it points -z. Then rotating about y by -angle makes it sweep clockwise viewed from +y? Clock hands rotate clockwise viewed from above (+y looking down -y). Clockwise from above = rotation about y negative? Standard: from above (looking down), clockwise means moving from +z toward +x... rotation.y positive rotates counterclockwise looking from +y (right-hand rule: thumb +y, fingers ccw viewed from above... actually viewed from +y looking down at origin, positive rotation goes from +x toward -z? Right-hand rule: positive rotation about +y takes +z→+x? Let's not overthink: minute hand angle increases with time; I'll rotate hands rotation.y = -s.minute etc. If 12:00 pointing -z (drawn +y→-z after rotate), at minute=π/2 (15 min), want hand pointing +x (3 o'clock). rotation.y = -π/2: rotation about y by -90°: z→? θ=-π/2 about y: x' = x cosθ + z sinθ = -z; z' = -x sinθ + z cosθ = x. Point (0,0,-1) → x' = -(-1)=1? compute: x' = x cosθ + z sinθ = 0*0 + (-1)(-1) = 1; z' = -x sinθ + z cosθ = 0. So (0,0,-1)→(1,0,0) = +x ✓ pointing at 3 o'clock. So rotation.y = -angle works. 

Hand shapes: hour hand: length 2.6, width 0.28, dauphine (tapered); minute: length 3.9, similar; second: length 4.4 thin with circle counterweight — build from extruded shape (tapered needle) + small torus/cylinder at back. Meridian ok.

Cannon/minute/hour posts on center axis: hour post cylinder from y=3.1 to 5.4 (rotation axis for hour hand at y=5.3), minute post from 3.6→5.7. These are visual; add as meshes 'hour_post'? add to hands parts? Keep hands simple: hour_hand includes post? Posts are steel cylinders named 'hour_hand' includes hand+post; minute similar. OK.

Second hand post: from fourth axis y≈2.2 up to 5.5; include in second_hand group. Wait hands at center (0,0) are high (5.3-5.7) and second hand at (4.63,6.22) at 5.5 — visually fine.

Crown placement: x=14.2, y=0.9, z=-3.0. stem from x=11.3 (plate edge at angle where z=-3: x = sqrt(11.5²-9)= ~9.9... plate boundary at z=-3: x_max = sqrt(132.25-9)=11.1) stem from 10 to 13.6. crown at 13.6-14.4. Kinematic: fine, floating crown connected by stem ✓. stem y=0.9.

Setting lever at (10.6, 1.1, -3.0) angled, inside plate near stem. lever length 1.6.

ratchet at barrel axis y=3.3; but bridge_barrel top at 3.0; ratchet radius 2.1, teeth 42? Ratchet fine 46t r=2.3. Click pivot at barrel axis + (cos 200°... place click at (bx-2.1, 3.3, bz-1.3) angled. Fine.

Plate: cylinder r=11.5 h=2.4, top y=0 → center y=-1.2. Chamfer? Cylinder with bevel? Use cylinder with 64 segments + separate perlage top disc at y=0.02. Plate material gold-ish rhodium? "gilded or rhodium-plated plates" — rhodium: color 0xd9d9de, metalness 1, roughness 0.35 with perlage map. Perlage canvas: light silver circles on gray.

Bridges: gold with stripes: color 0xd8b95a? stripes map multiply. MeshPhysicalMaterial({map: stripesTex, metalness:0.95, roughness:0.38, clearcoat:0.25}).

Balance cock: gold too, maybe with perlage? stripes fine.

Screws blued: color 0x2b3f7f? Blued steel looks almost black-blue: 0x1d2f5e, metalness 0.9, roughness 0.25, clearcoat 0.5.

Jewels: MeshPhysicalMaterial color 0xd4143c? with transmission 0.6, roughness 0.05, ior 1.8, thickness 1, clearcoat 1, metalness 0, emissive 0x2a0006? slight. Chatons: gold torus.

Steel wheels: 0xd6d9de, metalness 1, roughness 0.18, clearcoat 0.35. Brass wheels (barrel, ratchet? ratchet steel; barrel brass; center/third/fourth brass? Swiss: often steel or brass; make wheels gold-toned brass (0xd6b25e) and pinions steel, escape steel, ratchet steel. Nice contrast: wheels warm brass, pinions silver steel.

Background: scene.background = new THREE.Color(0x07080b). Add subtle fog? FogExp2 0.015? Might dim movement; use fog far. Add ground? A dark reflective surface below? "dark background, studio macro" — add big circle plane at y=-2.6 dark (0x0d0e12) roughness 0.6 metalness 0.3 for soft shadow catch. Yes.

Lights:
- key: DirectionalLight (0xfff2e0, 2.2) pos (8, 18, 12), castShadow, shadow.mapSize 2048, camera bounds ±16, bias -0.0003, radius? (PCFSoft). 
- fill: DirectionalLight (0xbfd4ff, 0.55) pos (-14, 10, -6)
- rim: DirectionalLight (0xffffff, 1.1) pos (-6, 14, -18)
- ambient/hemisphere: HemisphereLight(0x9db4d8, 0x1a140e, 0.35)
- small warm point near front? optional.

Environment: pmrem RoomEnvironment, scene.environment = tex; environment intensity? MeshPhysicalMaterial uses scene.environment automatically; set envMapIntensity per material ~0.9.

Tone mapping ACES, exposure 1.15. renderer.outputColorSpace default srgb.

Shadows on plate/disc receive; wheels cast (castShadow true on meshes). Set castShadow for gear meshes, hubs, etc. Plate receiveShadow.

Labels: sprites — create via canvas; add to parts (add as children of part groups). For plate/bridges skip labels. Labels: mainspring_barrel "MAINSPRING BARREL", center_wheel "CENTER", third "THIRD", fourth "FOURTH", escape "ESCAPE", balance_wheel "BALANCE", pallet_fork "PALLET", crown "CROWN", second? "SMALL SECONDS"? Keep 9 labels. Position above part y+? Sprite as child of part at local (0, 2.2, 0)? For plate-level parts camera sees fine. Sprite size ~ (3.4, 0.85, 1). Depth test true; they might be occluded by bridges (center label above bridge 3.0 → place at y local? center wheel part at y=2.15, label local y=2.0 → world 4.15 above bridge ✓. balance label local y=1.6 (balance at 3.4 → 5.0, above cock? cock at 4.9 → put 1.9). Fine tune-ish; ok.

Also requirement: "A text label near each main part" — main parts covered.

Engraving plane: on bridge_center top (bridge at y 2.5..3.0). Text plane at y=3.02, size 5×0.9, position at midpoint between center (0,0) and third (0.78,4.43): (0.39, 3.02, 2.2)? The bridge is stadium along that direction; rotate plane -yaw matching bridge direction (angle from +x axis: direction (0.78,4.43) → angle atan2? in x-z, rotation.y = -atan2(dz,dx)? For plane rotated to lie flat (rotateX(-π/2)) with texture along its local x; set plane rotation.z? Easier: create canvas texture, plane geometry, mesh.rotation.set(-π/2,0,0) then rotate around y: set rotation order... Use mesh.rotation.y = -angle then rotateX? With Euler default XYZ order, set mesh.rotation.set(-Math.PI/2, 0, 0) then mesh.rotation.y? That's applied in order... Instead: wrap in group: group.rotation.y = -angle; plane inside rotated flat. angle = Math.atan2(dz, dx) = atan2(4.43-0, 0.78-0) ≈ 1.394. For plane text along bridge axis: group rotation.y = -angle? If plane rotated flat with local +x pointing world... let me just: textMesh = plane; textMesh.rotation.x = -π/2; then wrap group rotated y by -angle where angle = atan2(dz,dx)... In three, rotation.y positive rotates +x toward -z. We want text local x aligned with (dx,dz) dir. rotation.y = -atan2(dz, dx). ok.

Bridges orientation: bridge_center group at midpoint M, rotated -atan2. Stadium length along local x. Also barrel bridge from barrel (-3.95,1.44) to (-7.8,4.6)? Direction from barrel away from center: outward = normalize(barrel pos) = (-0.94,0.34); end = barrel + outward*4 → (-7.7, 2.8). bridge_barrel from (-3.95,1.44) to (-7.7,2.8), length ~4.4, at y=2.5..3.0. Stadium centered at midpoint, length 5.2, width 2.6.

Wait barrel bridge covers barrel ARBOR (at barrel pos) — bridge from barrel outward. But jewel at barrel axis on bridge ✓.

bridge_2 from fourth (4.63,6.22) to escape (8.23,3.7): midpoint (6.43,4.96), dir=(3.6,-2.52), length 5.0 + lobe width 2.4. Screws at both ends beyond lobes: screw positions at ends offset perpendicular? Place screws at bridge ends: barrel bridge screws at both ends of bridge length offset outward. Eh, place screws manually: e.g. bridge_center screws at M ± dir*(L/2) with perpendicular offset 0 (through lobe center? lobe center is where jewel is for center/third). Screws typically at outer tips: place at ends: screw_1 at barrel bridge outer end, screw_2 at its inner end? inner end near barrel axis is jewel... outer end screw ✓. bridge_center: screw at center end (dir from center to third: ends at center lobe and third lobe; screws at... the lobes hold jewels; add screws at far sides: place screw_3 at just beyond center lobe outer side, screw_4 beyond third lobe outer side? "Screw at each bridge end" typical. OK screw positions: 
- bridge_barrel from barrel(-3.95,1.44) to (-7.7,2.8): screw_1 at barrel+(dir*0? no that's heart) place at end (-7.55,2.75). One screw + one at barrel end? barrel end has arbor/jewel. Put two screws on barrel bridge: at both ends offset perpendicular ±: simpler place at both stadium tips: (-7.7,2.8) and... other tip is over barrel axis (jewel there) — still put screw slightly off-axis? I'll place screws: bridge_barrel: 1 screw at outer tip; bridge_center: 2 (one at each tip outer sides? tips at center(0,0) outward → outward means away from (0,0)?? barrel end is at barrel position itself... 

Stop overthinking. Screw placement (8 screws): 
s1 (-7.5,2.75) on bridge_barrel tip
s2 (4.9,7.2) on fourth lobe tip (beyond fourth lobe outward)
s3 (9.3,3.1) on escape lobe tip
s4 & s5 on bridge_center tips: tips at (0,0)?? outward from center beyond (0,0) back along dir: tip beyond center = -dir*1.1 → (-0.88,-5.0)?? that's far outside... bridge spans (0,0)-(0.78,4.43) length ~4.9? stadium length = distance + lobe diameter. Tips at axis points. Screws at screws hold bridge ends: place at the two tips: tip1 = center axis pos → that's on jewel? Tip = axis exactly; jewel at center axis on bridge; screw would clash. Real bridges have screws beside jewel. Offset screws perpendicular to bridge direction by ±width/2+? Place at tip but offset perpendicular 0.85: 
s4: center tip offset (0,0) ± perp*0.9 — place 1 screw at center tip perp-offset 0.9, and at third tip perp-offset -0.9? Different sides look natural. perp = (-dz, dx)/|d| = (-4.43,0.78)/4.5 ≈ (-0.984,0.173). s4 = (0,0)+perp*1.15 = (-1.13,0.20)?? bridge width/2 ≈ 1.1; offset 1.15 puts screw at bridge edge—ok on bridge surface. s5 = third + perp*(-1.15) = (0.78+1.13, 4.43-0.20) = (1.91,4.23). Hmm perp side relative... fine visually.
bridge_2: tips = fourth & escape; screws: s6 = fourth + perp2*1.15; s7 = escape + perp2*(-1.15); perp2 = (2.52,3.6)/4.4 ≈ (0.573,0.819). s6=(4.63+0.66,6.22+0.94)=(5.29,7.16); s7=(8.23-0.66,3.7-0.94)=(7.57,2.76). Within bridge ends ✓.
balance_cock: screw s8 at outer tip beyond balance: balance at (8.5,7.6); cock from balance toward plate center-ish or outward? cock tip extends away: offset dir (0.8,0.65) normalized? Let cock span from balance axis outward to (10.9,9.3)? off plate? plate edge 11.5, ok inside-ish; maybe cock short: length 3.2, from balance toward (10.3,8.9)?? near edge. Or cock tip at angle toward (0,0)? Real cock tips point outward. Place screw at cock tip (10.35,8.83)? r=13.6 > 11.5 outside plate. Use dir from center to balance normalized (8.5,7.6)/11.4=(0.745,0.667); cock tip = balance + 2.6*(0.745,0.667) = (10.4,9.3) — off plate (r=13.7? no: sqrt(10.4²+9.3²)=13.9? 10.4²=108, 9.3²=86.5 → 194 → 13.9 > 11.5). Too far. Shorten cock: tip at balance + 1.9*dir = (9.9,8.87) r=13.2 still off. Cock must span from edge anchor (on plate, at r≈11) — anchor point at plate edge toward balance: balance r=sqrt(8.5²+7.6²)=11.4 — balance is already at plate edge! balance rim radius 2.6 extends to 14 — off plate! Problem: balance at plate edge sticks out. Move balance inward: balance at (6.8, 6.9)? distance from escape (8.23,3.7): sqrt(1.43²+3.2²)=3.5 ✓ ok. balance r from origin: sqrt(6.8²+6.9²)=9.6 ✓ plate ok. Balance rim 2.6 → extends to 12.2?? 9.6+2.6=12.2 > 11.5 slightly — reduce balance rim to 2.3, or move balance to (6.5,6.6) r=9.25 +2.3=11.55 ~ok. Or plate radius 12. Set plate radius 12.0. Then balance (6.8,6.9), rim to 12.0 ok barely; balance (6.6,6.7) rim edge 11.5 <12 ✓. Update bridge_2 screws accordingly? Keep.

Recheck escape (8.23,3.7) r=9.0 ✓ inside 12. fourth (4.63,6.22) ✓. 

Balance click/stud on cock: stud at balance + (1.7,0,0.9) local near cock edge; cock tip at balance + dir*2.4 = (8.1,8.4) (dir from origin to balance (0.697,0.707)… cock spans balance axis to tip; screw at tip: s8 = (8.35,8.55)?? r=11.8>12? 8.35²+8.55²=139 → 11.8 <12 ✓ but close to edge, fine.

Hmm wait: escape at (8.23,3.7) and balance at (6.6,6.7): escape-to-balance distance sqrt(1.63²+3²)=3.4 ✓ fine. Pallet at midpoint-ish (7.6,5.1)? Should be right at escape wheel edge: escape edge toward balance: place pallet at escape + 1.05*(balance-escape).normalized: dir=( -1.63,3.0)/3.4=(-0.48,0.88); pallet at (8.23-0.5,3.7+0.92)=(7.73,4.62). Distance escape→pallet 1.04 — escape r 0.75 + pallet stone reach ok. Pallet pivot at (7.73,4.62). Pallet fork rotation about y at pivot.

Fine. Final positions:
- barrel (-3.95, 1.44)
- center (0,0)
- third (0.78,4.43)
- fourth (4.63,6.22)
- escape (8.23,3.70)
- pallet (7.73,4.62)
- balance (6.6,6.7)
- crown (14.2, z=-3) y .9 — plate r12, crown outside ✓ stem from 11→13.6 at z=-3.

Heights final (y):
- plate top 0; plate cylinder center -1.2 (h 2.4)
- barrel gear center y=1.15 (h1.6 → 0.35..1.95); spring y=1.1; barrel hub; arbor 0.3..4.3
- center pinion y=1.15 (h 1.1); third wheel y=1.15; fourth pinion y=1.15; escape wheel y=1.0; pallet y=1.0 (stones at 1.0); third pinion y=2.55; center wheel y=2.55; fourth wheel y=2.55; escape pinion y=2.55
- barrel bridge y=2.45 (h .5 → 2.2..2.7)?? barrel top 1.95 ✓ bridge above. But center wheel at 2.55 vs barrel bridge at 2.45 — different x-z ✓. Bridge center/2/cock all at y=2.45 top 2.7; jewels at 2.75.
- motion works: hour_wheel y=3.0, minute_wheel y=3.45, cannon_pinion y=3.75; center axis posts.
- ratchet y=2.95 (h .5) on arbor above bridge ✓. click y=2.95.
- balance rim y=3.6; staff 2.3..4.5; hairspring y=4.15; stud y=4.15; balance_cock y=4.95 (h .45) above hairspring; jewel_6 on cock y=5.2
- hands: hour 5.5, minute 5.85, second 6.05? second at fourth axis: second_hand y=5.3? Let me set hour 5.35, minute 5.7, second 5.95 (second highest). Posts: hour post cylinder to 5.35, minute to 5.7. second post at fourth axis to 5.95.

Bridge z-fighting with motion works? bridge center at center axis y 2.2..2.7; hour wheel 3.0 above bridge ✓.

Camera target (0,1.5,1); camera pos (13.5,17.5,21). FOV 40.

Explode lift values (f=1 displacements), radial 7:
- plate 0; barrel 1.5, mainspring 6 (spring flies out high? spring inside barrel; explode: spring should rise above barrel: lift 5.5), arbor 8
- center wheel 3, center pinion 2, third wheel 1.5? Stagger: alternating heights for separation: barrel 2, spring 6.5, arbor 9, center pinion 3.5, center wheel 6.5, third pinion 6, third wheel 2.5, fourth pinion 4, fourth wheel 6.5? overlapping heights fine (different x-z).
Let me just assign:
mainspring_barrel lift 2.0, radial 7
mainspring lift 5.0 (spring rises out), radial 7
arbor lift 8.5, radial 2 (arbor near center-ish? barrel at -3.95 → radial there ok, use 4)
ratchet lift 6.5, radial 5
click lift 6, radial 7
center_wheel lift 4.5, radial 1.5 (at origin → tiny radial) → just lift
center_pinion lift 3.0, radial 1.5
third_wheel lift 3.0, radial 6.5
third_pinion lift 6.0, radial 6.5
fourth_wheel lift 5.0, radial 5.5
fourth_pinion lift 2.8, radial 5.5
escape_wheel lift 3.4, radial 6
escape_pinion lift 6.2, radial 6
pallet_fork lift 4.2, radial 6.5
balance_wheel lift 7.5, radial 6
hairspring lift 9.5, radial 6
balance_cock lift 11.5, radial 6
stud lift 10.5, radial 7
bridges lift 5.2 (barrel), 5.6(center), 5.8(2)... bridges: 5.5/6/6.5; screws 8-ish (+ they separate): screws lift 7.5, radial 7
jewels lift 8, radial 7
cannon 6.8, minute_wheel 7.6, hour_wheel 5.5, minute_hand 10.5, hour_hand 9.5, second_hand 10, radial from their positions
hour_post/minute_post parts of hands groups.
crown lift 1.2 radial 5; stem lift 1.0 radial 5; setting_lever lift 2 radial 6
perlage disc: follows plate (lift 0) — but if plate doesn't move, fine.

All explode dirs: radialDir = normalize(x,0,z); for origin parts use small fixed dir (0.15,0,0.1)? Only lift then. hour_wheel at origin uses lift only.

Labels: as children of parts — they translate with explode ✓.

Sprites might block view; make them small and semi-transparent; maybe only show when not exploded? Keep always.

Performance: many extrude geometries — fine.

Shadow: set castShadow on most meshes, plate receive.

Now write code carefully with strict TS. Avoid unused vars. Let me write.

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
```

Renderer:
```ts
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
document.body.appendChild(renderer.domElement);
```

Scene, camera, controls.

Env:
```ts
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
```
RoomEnvironment constructor in newer three: `new RoomEnvironment()` ok.

Textures via canvas helpers. Write makeCanvas(size, draw): returns canvas.

Geneva stripes canvas:
```ts
function genevaStripes(): THREE.CanvasTexture {
  const c = document.createElement('canvas'); c.width = 512; c.height = 512;
  const g = c.getContext('2d')!;
  // base
  g.fillStyle = '#b9b0a0'; ... actually gold tint stripes: base #b78a3f? Let bridges gold: base gradient between #8a6a2c and #e8c97a.
  for x in 0..512: band = x mod 128? stripe width 64 with soft edge: t = (x % 96)/96; v = 0.55 + 0.45*Math.pow(Math.sin(Math.PI * t), 0.8)?? That gives soft stripes. color = lerp between dark #6f5322 and light #f2d98a.
  g.fillStyle per column, fillRect(x,0,1,512).
  add subtle noise: for i in 3000 random dots low alpha.
  texture.wrapS/T = RepeatWrapping; repeat 2,1?
}
```
Since bridge UV of extruded geometry: extrude UVs are in world coords of shape (x,y) — shape coordinates ~ mm, texture repeat: set stripes texture repeat 0.25 so stripes scale across bridge (uv coords in mm → stripe density: with repeat .3, over 8mm → 2.4 stripes?) Hmm: ExtrudeGeometry UV = shape coords (mm). If texture repeat=1, one canvas (512) spans 1 uv unit = 1 mm → stripes 1/8 mm — invisible dense. Set texture.repeat = 1/6 (stripe period over ~6mm?) With wrapping repeat, uv 8mm * (1/6) = 1.33 canvases ✓. Set repeat (0.18, 0.18) so uv 8mm→1.4 tiles ✓. Stripe direction along bridge length: canvas vertical stripes x-direction; bridge long axis is local x of shape — canvas x maps to u = shape x ✓ stripes perpendicular to length? Geneva stripes run across bridge typically (perpendicular to length). Vertical canvas stripes → varying along x = along bridge length. I'd want stripes across width → stripes varying along x means bands perpendicular... stripes appear as bands whose long axis is y. Along the bridge, bands repeat along length — that's "wave" pattern, looks like Geneva stripes ✓ actually yes: stripes run across the bridge width, repeating along length — like real Côtes de Genève. 

Perlage canvas: circles grid:
```ts
const cell = 64; for row, col: draw circle at (col*cell + (row%2?32:0), row*cell) radius 46; radial gradient rgba(255,255,255,0.28)→rgba(255,255,255,0); also stroke arc dark.
base fill #8f9296 (rhodium dark) with slight gradient.
```

Text canvas (1024×64): transparent; font '600 34px Georgia'; fillStyle dark '#1c1408' with shadowColor light: draw twice for emboss: first offset (0,2) fill 'rgba(255,235,180,0.5)', then main 'rgba(30,20,8,0.85)'. Text centered: 'UNITAS 6497 17 JEWELS SWISS MADE'.

Label canvas per text: 320×80: rounded rect bg rgba(8,10,14,0.6), text '#e8e2d0' font 28px, plus small underline? keep simple.

Gear geometry function:

```ts
interface GearOpts { teeth: number; module: number; thickness: number; pointy?: boolean; holeRadius?: number; }
function gearGeometry(teeth, module_, thickness, pointy, holeRadius): ExtrudeGeometry
```
Shape with root radius rd=rp-0.85m, tip rt=rp+ (pointy?1.05:0.78)m. Fractions: root halfwidth 0.31step, tip halfwidth (pointy?0.07:0.14)step around tooth center at a+0.5step. Points (starting at angle 0):
for each i: a=i*step; 
p1=sph(rd, a+0.03step)? Let me define:
a0 = a + step*0.04 (root start), a1 = a + step*0.24 (tip start)... simpler symmetric:
rootL = a + step*0.06? Let me just: 
p0 = polar(rd, a + step*0.02)
p1 = polar(rt, a + step*0.30)
p2 = polar(rt, a + step*0.44)  -- for pointy: p1 = polar(rt, a+step*0.36), p2 = polar(rt, a+step*0.38) hmm pointy wants narrow tip: p1 a+0.36, p2 a+0.40 (tip width 0.04*step) and add higher. For normal: p1 0.28, p2 0.46 (tip 0.18 step).
p3 = polar(rd, a + step*0.54)... then root continues to next tooth at a+step+0.02 — root arc between p3 and next p0: lineTo ok.
Also root before first tooth: moveTo(polar(rd, 0))? Start at a=0 p0=polar(rd, 0.02step)... closePath connects last p3 of last tooth (a=(N-1)*step+0.54step = N*step-0.46step = 2π-0.46step) to first point 0.02step via root arc ✓ fine.

Extrude settings: depth = thickness - bevel*2, bevelThickness=0.05, bevelSize=0.045, bevelSegments=2, steps=1, curveSegments? shape is polygonal lines, fine. Then rotateX(-π/2), translate(0, -(thickness)/2 +? ) After rotateX(-π/2): z (0..depth) → y? computed earlier (0,0,1)→(0,1,0) (for rotateX(-π/2): y'=z? cos(-90)=0 sin(-90)=-1: y' = y*0 - z*(-1)?? formula y' = y cosθ - z sinθ = -z sin(-90)= -z*(-(-1))... let me just carefully: sin(-π/2) = -1. y' = y*cos(-π/2) - z*sin(-π/2) = 0 - z*(-1) = z. z' = y*sin(-π/2) + z*cos(-π/2) = -y. So +z→+y ✓, +y→-z. Extrude depth from z=0..d → y=0..d. Bevel extends z from -bt to d+bt → y -bt..d+bt. Then translate y by -(d)/2 to center. OK.

Hole: shape.holes push Path circle at origin radius holeRadius.

Spoke wheel builder:
```ts
function buildWheel(name, teeth, module_, thickness, opts {spokes, hubR, ringHole, pointy, spokeCount}): Group
```
group.add(ringMesh (gear w/ hole), hubMesh(cylinder r=hubR h=thickness+0.5), spokes: n boxes (box: length = rim inner - hub, w=0.42, h=thickness*0.8) rotated). castShadow all.

Pinion builder: gear solid with tiny hole 0.32? leaves visible; add small hub on top? Keep gear with hole holeR 0.3 (for arbor pass visual). Name pinion part.

Escape wheel: pointy gear teeth=15, thickness 0.5, ring with 4 spokes? escape wheel is solid-ish: tip rt small (r 0.75+0.08). teeth small — ring pitchR 0.75, hole r 0.28, spokes 4 thin. hub small.

Material reuse: matBrassWheel, matSteel (pinions, escape, ratchet), matGoldBridge, matRhodium (plate), matBlue (screws, hairspring, second hand), matJewel, matGold (chatons), matSteelDark (arbor? arbor polished steel), matBlack (click? click steel), matSpring (mainspring dark steel 0x3a3a40 rough 0.5 metal 0.9).

Bridge builder:
```ts
function bridgeShape(len, width): Shape {
  const r = width/2, hl = len/2 - r;
  const s = new THREE.Shape();
  s.moveTo(-hl, -r);
  s.lineTo(hl, -r);
  s.absarc(hl, 0, r, -Math.PI/2, Math.PI/2, false);
  s.lineTo(-hl, r);
  s.absarc(-hl, 0, r, Math.PI/2, Math.PI*1.5, false);
  return s;
}
```
Extrude depth thickness with bevel (chamfer). rotateX(-π/2), position y = bridgeY. group with mesh; name; add engraving on bridge_center.

Also bridge lobe for jewels: fine.

balance_cock: similar stadium shorter (len 4.6, width 2.6) positioned spanning balance axis to tip; orientation: dir from balance toward plate center? Cock anchored at plate edge beyond balance: anchor at balance + dir*2.3 where dir=normalize(balance) (from origin) → (6.6,6.7)/9.35=(0.706,0.716) → anchor=(8.2,8.35) r=11.7 ~ plate edge 12 ✓ ok. Bridge from balance (6.6,6.7) to anchor tip (8.23,8.36): center M=(7.4,7.5), len=2.6+2.2=~3.4 +lobes. Stud on cock near balance at local position... stud part separate at (7.3,4.15? no stud at hairspring height 4.15, but cock at 4.95 — stud mounts on cock and extends down to hairspring: stud = thin vertical cylinder from cock underside to hairspring plane at balance + (1.35,0,0.75) offset: position stud at (7.6,4.5,7.1)? must be near hairspring outer radius end (r≈1.9 from balance axis): hairspring centered at balance (6.6,6.7); stud at angle 140°: offset (cos, sin)*1.85 = (-1.42,1.19) → stud at (5.18,6.7+1.19)= hmm choose stud offset (1.55,-1.15) → (8.15,5.55)?? That's between escape and balance — might collide visually with pallet; pallet at (7.7,4.6) ok distance. Stud at (8.15,5.55), y 4.5 (cylinder 3.9..4.9) with small pin at 4.15. Hmm overlapping balance rim? rim r 2.3 at (6.6,6.7): stud at dist sqrt(1.55²+1.15²)=1.93 < 2.3 — inside rim circle but at different height (rim 3.6, stud spans 3.95-4.9) ok visually fine (stud sits above rim plane).

Hairspring spiral: turns 5.5, inner r 0.32, outer r 1.85, y local 0. Tube radius 0.055. Hairspring group at (balance, 4.15). Add terminal curve? skip.

Balance wheel: rim torus radius 2.3 tube 0.3, rotated flat (torus default in x-y plane; rotateX(π/2) → in x-z). flat rim with screws: 8 small gold cylinders around rim top? Rim top at 3.6+0.3. Add 8 screw cylinders (r 0.14, h 0.12) at r=2.3 on rim, on top, gold. Spokes: 2 crossing boxes? 6497 balance has 4-spoke? Use 2 boxes crossing (4 arms). hub cylinder r 0.55 h 0.7. staff: cylinder r 0.22 from -1.5 to +0.9 relative (world 2.1..4.5). Include staff in balance group. balance_wheel part = group.

Escape wheel fingers? skip.

Pallet fork group: 
- pivot cylinder r 0.3 h 0.9 at y local 0
- body: extruded shape: points (local, pointing +z toward escape?) Escape at (8.23,3.7), pallet at (7.73,4.62): direction escape-pallet = (0.5,-0.92) normalized (0.47,-0.87) — fork points toward escape. I'll draw pallet shape pointing +x (local), and set group rotation.y = -atan2(dz,dx) with dx=escape-pallet → rotate so local +x faces escape: rotation.y = -atan2(dz,dx)?? For object with local +x, to align to direction (dx,dz): rotation.y = -atan2(dz, dx) (since positive y rotation maps +x→... earlier: rotation.y = θ maps +x to (cosθ,0,-sinθ). Want that = (dx,0,dz)/L: cosθ=dx/L, -sinθ=dz/L → θ = -atan2(dz,dx) ✓.)
Pallet shape: heel at back (counterweight circle), two arms forward with stones. Polygon:
(-0.9,-0.18)→(0.15,-0.18)→(0.55,-0.42)→(1.35,-0.42)? Let me draw a simple fork: 
s.moveTo(-1.0,-0.22); s.lineTo(0.2,-0.22); s.lineTo(0.35,-0.5); s.lineTo(1.15,-0.28)? too fussy. Simpler: body = box (1.5×0.4×0.3) + fork tip: two prongs (boxes angled ±25°) at front; stones: two small boxes (0.32×0.22×0.42) red-ish? stones steel-purple: color 0x7a4d8a? Traditional pallet stones often purple/red. Use dark red transparent. counterweight: cylinder at back. Group them, center pivot at origin. Good enough visually.

fork rotation = s.pallet (rotation.y base + s.pallet? The fork must be oriented toward escape AND oscillate: group.rotation.y = baseAngle + s.pallet. Store base angle in userData, or: outer group positioned at pallet pos with rotation.y=base; inner group rotates by pallet? Simpler: palletGroup rotation.y = baseAngle + s.pallet.

reset(): t=0; angles 0; update? reset just sets; state() computes. Also hands etc update in loop each frame from state so no stale.

The watch object:
```ts
const watch = {
  paused: false,
  t: 0,
  reset() { this.t = 0; },
  step(dt) { this.t += dt; },
  state() { const t=this.t; const k=Math.floor(5*t); const tau=k/5; ... return {...}; },
  explode(f) {...},
  parts: partsArray,
};
(window as any).__watch = watch;
```
Note: step could be called with negative? any dt, fine. floor handles.

Explode function stores f; applying positions immediately in explode().

parts array of {obj, base, dir} — store base positions after build: traverse parts list.

Explode(f): validate f clamp 0..1; for each: obj.position.copy(base).addScaledVector(vec, f). If obj has lifted children? parts are top-level (added to scene). Hands, jewels all top-level parts. Hairspring top-level? It rotates (rotation only, position independent) ✓. Bridge children none.

Render loop applies rotations; explode only sets positions.

Hands rotate around y at their positions (center axis) ✓.

Second hand at fourth axis (4.63,6.22) rides on long post. hour/minute at (0,0).

Now jewelry positions & screws & parts list assembly. Let me now write the code. I must be careful with strict TS: no unused imports/vars.

Canvas textures function:

```ts
function makeCanvas(w: number, h: number, draw: (g: CanvasRenderingContext2D) => void): HTMLCanvasElement {
  const c = document.createElement('canvas'); c.width=w; c.height=h;
  const g = c.getContext('2d')!; draw(g); return c;
}
function tex(c: HTMLCanvasElement): THREE.CanvasTexture { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
```

Geneva:
```ts
const genevaTex = tex(makeCanvas(512,512,g=>{
  for (let x=0;x<512;x++){
    const t = (x % 92)/92;
    const v = Math.pow(Math.sin(Math.PI*t), 1.4); // 0..1
    const r = Math.round(120 + v*110), gg = Math.round(95 + v*95), b = Math.round(45 + v*70);
    g.fillStyle = `rgb(${r},${gg},${b})`; g.fillRect(x,0,1,512);
  }
  // subtle circular brushing noise
  g.globalAlpha=0.08;
  for(let i=0;i<900;i++){ g.fillStyle = i%2? '#fff':'#000'; g.fillRect(Math.random()*512, Math.random()*512, 2, 2);} g.globalAlpha=1;
}));
genevaTex.wrapS = genevaTex.wrapT = THREE.RepeatWrapping; genevaTex.repeat.set(0.22,0.22);
```
Hmm repeat on extrude UV in mm: bridge length ~6mm → u 0..6 *0.22 = 1.3 tiles ✓ stripe period 92px/512 → within tile ~5 stripes. good.

Perlage:
```ts
const perlageTex = tex(makeCanvas(512,512,g=>{
  g.fillStyle='#7d8085'; g.fillRect(0,0,512,512);
  const cell=52, r=44;
  for(let row=0; row<11; row++){
    for(let col=0; col<11; col++){
      const cx=col*cell + (row%2? cell/2 : 0), cy=row*cell;
      const grad=g.createRadialGradient(cx-8,cy-8,4, cx,cy,r);
      grad.addColorStop(0,'rgba(255,255,255,0.34)');
      grad.addColorStop(0.55,'rgba(255,255,255,0.07)');
      grad.addColorStop(1,'rgba(0,0,0,0.28)');
      g.fillStyle=grad; g.beginPath(); g.arc(cx,cy,r,0,Math.PI*2); g.fill();
    }
  }
}));
repeat 3,3 on disc.
```

Engrave canvas: 1024×96:
```ts
const engraveTex = tex(makeCanvas(1024,96,g=>{
  g.clearRect(0,0,1024,96);
  g.textAlign='center'; g.textBaseline='middle';
  g.font='600 44px Georgia, "Times New Roman", serif';
  g.fillStyle='rgba(255,240,200,0.4)'; g.fillText('UNITAS 6497 17 JEWELS SWISS MADE', 512, 52);
  g.fillStyle='rgba(40,26,8,0.9)'; g.fillText('UNITAS 6497 17 JEWELS SWISS MADE', 512, 48);
}));
```
transparent: plane material transparent:true, polygonOffset to avoid z-fight, or place y above bridge +0.012.

Labels: function makeLabel(text): THREE.Sprite with canvas 320×84: bg rounded rect, text; sprite.scale.set(3.1,0.82,1). depthTest true. Actually for readability from above, sprites always face camera ✓.

Materials:
```ts
const matBrass = new THREE.MeshPhysicalMaterial({ color: 0xcfa14f, metalness: 1.0, roughness: 0.32, clearcoat: 0.35, clearcoatRoughness: 0.25, envMapIntensity: 1.0 });
const matBrassDark? ratchet steel: matSteel = { color:0xd7dae0, metalness:1, roughness:0.19, clearcoat:0.4 }
const matPinion = steel slightly darker 0xc9ccd2
const matEscape = matSteel
const matBridge = MeshPhysicalMaterial({ map: genevaTex, color: 0xd9b265? — map multiplies color; set color 0xffffff-ish? map already goldish; set color 0xffffff, metalness 1.0, roughness 0.42, clearcoat 0.5, envMapIntensity 1.1 });
```
Wait metalness 1 with map: fine, metallic gold with stripe luminance variation ✓.
```ts
const matPlate = MeshPhysicalMaterial({ map: perlage repeat on side? plate cylinder side uses same map ok, color 0xffffff, metalness:1, roughness:0.34, envMapIntensity:1.0 });
const matBlued = MeshPhysicalMaterial({ color:0x24365f? blued screws: 0x1f2c55, metalness:0.9, roughness:0.28, clearcoat:0.6 });
const matHairspring = MeshPhysicalMaterial({ color:0x2b3f74, metalness:0.85, roughness:0.35, clearcoat:0.4 });
const matJewel = MeshPhysicalMaterial({ color:0xc2152f, metalness:0.15, roughness:0.05, transmission:0.55, thickness:1.2, ior:1.77, clearcoat:1, clearcoatRoughness:0.05, emissive:0x1a0005 });
transmission on small jewels might render dark; add emissive slight red 0x33000a.
const matGold = chatons gold 0xd4af37 metal 1 rough 0.25
const matSpring = { color:0x3a3d44, metalness:0.95, roughness:0.45 }
const matSteelDark = arbor 0xb9bcc2 rough 0.25
```

Env intensity default 1; fine.

Build helpers:

```ts
function polar(r:number, a:number){ return new THREE.Vector2(Math.cos(a)*r, Math.sin(a)*r); }
function gearShape(teeth:number, module_:number, pointy:boolean): THREE.Shape {
  const rp = module_*teeth/2;
  const rt = rp + module_*(pointy?1.0:0.8);
  const rd = rp - module_*0.85;
  const step = Math.PI*2/teeth;
  const tipHalf = step*(pointy?0.045:0.15);
  const shape = new THREE.Shape();
  const pt = (r:number,a:number)=>[Math.cos(a)*r, Math.sin(a)*r] as const;
  for (let i=0;i<teeth;i++){
    const c = i*step + step/2;
    const p0 = pt(rd, i*step + step*0.02)... 
```
Hmm let me define angles: tooth centered at i*step (i.e., teeth centered at i*step). Points:
root start angle a0=i*step - step*0.44; tip from c-tipHalf to c+tipHalf where c=i*step. Sequence per tooth: lineTo(root before tip) ... Standard: for each tooth: 
p_a = (rd, c - step*0.40)
p_b = (rt, c - tipHalf)
p_c = (rt, c + tipHalf)
p_d = (rd, c + step*0.40)
Start: moveTo(polar(rd, -step/2)) i.e. previous tooth's p_d continuity. Simply: moveTo(p_a of tooth 0) then loop teeth lineTo p_b,p_c,p_d. closePath connects last p_d (c=(N-1)step + step*0.4 = 2π-0.6step+... c+0.4step = i*step+0.4step; last i=N-1: (N-1)step+0.4step = 2π -0.6step) back to first p_a (=-0.4step) via root arc ✓.
pointy tip: tipHalf small & rt bigger → triangular; use lineTo only ✓.

Extrude:
```ts
function extrudeShape(shape: THREE.Shape, depth:number, bevel=0.06): THREE.ExtrudeGeometry {
  const g = new THREE.ExtrudeGeometry(shape, { depth: depth-2*bevel, bevelEnabled:true, bevelThickness:bevel, bevelSize:bevel*0.9, bevelSegments:2, steps:1 });
  g.rotateX(-Math.PI/2);
  g.translate(0, -(depth-2*bevel)/2 - bevel + depth/2, 0); 
```
hmm simplify: after rotateX(-π/2), geometry spans y ∈ [-bevel, depth-bevel]?? extrude z from -bevel? ExtrudeGeometry z: 0..depth param = depth-2b, with bevel extending to -bevelThickness and depth+bevelThickness? Actually bevel extends beyond: z from -bevelThickness to depth+bevelThickness = (d-2b)+b = d-b. and -b. So span -b..d-b i.e. total d. Center: translate y by -(d)/2 +? midpoint = ( -b + d-b )/2 = d/2 - b. translate y by -(d/2 - b) → centered at 0? that yields span ±d/2 ✓ roughly. close enough: g.translate(0, b - d/2, 0)?? midpoint d/2 - b; subtract midpoint → translate -(d/2 - b) = b - d/2. Yes g.translate(0, b - depth/2, 0).

Hole in shape: shape.holes.push(circle path) for wheels (ring) and pinions (arbor hole 0.28), barrel? barrel solid bottom? Barrel: ring too (open drum? barrel gear ring + bottom plate disc? If open, spring visible from top ✓ with arbor through; bottom disc at y low to enclose: separate disc mesh (cylinder r=barrel pitchR-ish h 0.15 at bottom). I'll give barrel a bottom disc so spring sits on it.

Spoke builder:
```ts
function spokes(count, rInner, rOuter, w, h, material): Group
```
bus: box length L=rOuter-rInner, centered at (rInner+rOuter)/2 along x; rotate k*2π/count around y; boxes castShadow.

Wheel assembly:
```ts
function makeWheel(name, teeth, spokes, thickness, opts): THREE.Group {
  group
  ring = mesh(gearGeom, mat)
  hub = cylinder(r= hubR, h=thickness+0.5)
  spokes group
  group.name = name
}
```
params: teeth 72/80/75/80/15; hubR: 1.0/1.0/0.9/1.0/0.5; ring hole: 0.55*pitchR? for barrel ring hole big (barrel: hub 1.2, hole = pitchR*0.62=2.23 → spring visible from top ✓); center wheel hole 2.2 hub 1.05; third hole 2.0 hub 0.95; fourth hole 2.15 hub 1.05; escape hole 0.3? escape pitch 0.75 with teeth; hole 0.32; 4 spokes; hub 0.45.

Ratchet: gear 46 teeth module 0.1 → r 2.3, thickness 0.45, pointy? ratchet teeth square-ish: use pointy=false with deeper ded? fine normal with hole 0.34, hub none (fits over arbor).

Barrel drum: ring (gear 72) thickness 1.5, plus bottom disc: cylinder r=3.6-ish? disc radius = rd (root radius) 3.0? barrel root rd = 3.6-0.085=3.52; disc radius 3.45, h 0.12 at y local -0.69 (barrel group at y=1.15, disc at bottom). Spring inside above disc: spiral flat at local y +0.1..? Spring y local 0? Put spring at barrel group y local -0.25 world 0.9. Spring outer 3.2, inner 0.55, turns 5.5, tube 0.16.

Escape pinion: 8 leaves module 0.1 → r 0.4 ✓ matches spec (pinionRadius 0.4; escape.pinion=8 ✓). fourth pinion 10 leaves r=0.5 ✓ (distance fourth→escape = 4.0+0.4=4.4 ✓ matches earlier 4.4 dist? I set escape pos from fourth at 4.4 ✓). third pinion 10 leaves r 0.5; fourth.pinion=10 ✓ (spec: fourth_pinion=10, escape.pinion=8 ✓, third_pinion=10 ✓ center.pinion=12 → r 0.6 ✓; center.teeth 80 r 4.0 ✓; distances: center→third = 4.0+0.5=4.5 ✓ matches! third→fourth = 3.75+0.5 = 4.25 ✓ matches! barrel→center = 3.6+0.6=4.2 ✓.)

userData on train wheels: { teeth, pinion, radius, pinionRadius }: 
center_wheel: {teeth:80, pinion:12, radius:4.0, pinionRadius:0.6}
third: {teeth:75, pinion:10, radius:3.75, pinionRadius:0.5}
fourth: {teeth:80, pinion:10, radius:4.0, pinionRadius:0.5}
escape: {teeth:15, pinion:8, radius:0.75, pinionRadius:0.4}
barrel: {teeth:72, pinion:0?, radius:3.6, pinionRadius:0} — barrel has no pinion; spec: "Each train wheel stores ... pinion" — give barrel pinion:0? "barrel.teeth / center.pinion" — barrel itself doesn't have pinion. Set barrel userData {teeth:72, pinion:0, radius:3.6, pinionRadius:0}. Hmm requirement: userData { teeth, pinion, radius, pinionRadius } for wheels — I'll set barrel pinion 0. Barrel turns once per? ratio: barrel/center: center per hour 1 turn → barrel slower: barrel = center * center.pinion/barrel.teeth = center*12/72 = center/6 → barrel turns once per 6 hours ✓ (between 4-10 ✓).

Ratchet userData? not required.

userData also for pinions? Requirement says wheels store it; pinions get same maybe. I'll set on wheels only.

Ratios check: center teeth/third pinion * third teeth/fourth pinion = 80/10 * 75/10 = 8*7.5=60 ✓. fourth teeth/escape pinion = 80/8=10 ✓. 

Now the winding direction signs in state(): matches formula exactly ✓.

Pallet geometry – build shape:
```ts
const s = new THREE.Shape();
s.moveTo(-1.05, -0.32);       // heel back
s.lineTo(0.15, -0.32);
s.lineTo(0.28, -0.55);        // arm lower
s.lineTo(1.05, -0.62);        // lower pallet end? 
```
Simpler fork: main body box + two prong arms angled + counterweight circle box. Compose from primitives (boxes/cylinder) — easier & robust:
- shaft cylinder r=0.26 h=0.8 (pivot)
- counterweight: cylinder r=0.42 h=0.35 offset back (-0.75) 
- arms: two boxes (0.95×0.28×0.28) rotated ±22° at front, offset
- stones: two small boxes dark red at arm tips (0.2×0.35×0.25)
Group at pallet pos. Looks like fork ✓.

Setting lever: box 1.5×0.18×0.5 rotated ~ -30°, + small cylinder pivot; steel. At (10.3, 1.0, -3.0) — inside plate near stem z=-3. plate r=12 → inside ✓.

Winding stem: cylinder r=0.3 h=4.2 rotated z? axis along x: rotate z by π/2 (y→x). position (12.6,0.9,-3.0). Crown at (14.8,0.9,-3.0): group crown: main cylinder r=1.35 h=1.5 axis x + 16 ridges? Use cylinder radialSegments=18 flatShading → faceted crown ✓ + two torus grooves? Keep: crown cylinder + 2 thin torus at ends + small tube connecting. Torus rotated to axis x. 

Stem connects crown to movement ✓.

Screws: build function makeScrew(name): group: cylinder r=0.42 h=0.32 (blued) + slot: box (0.62×0.06×0.12) dark (0x0a0a12) on top y+0.16; random rotation of slot. positions on bridges at y = bridge top 2.72? bridge top y: bridge mesh y center 2.45 + thickness/2 0.25 → top 2.70; screw sits at 2.70 (its base) → screw y=2.75 center. Similarly cock jewel/screw y = cock top +.

Bridge Ys: bridges at y=2.45 (h 0.5, bevel adds). barrel bridge spans above barrel (barrel top 1.95) ✓. center top at 2.45? wheels: center wheel y=2.55 (h? thickness 0.75 → 2.17..2.92) — wait center wheel at 2.55 vs bridge 2.45 → wheel INSIDE bridge! Fix: bridge above wheels: bridge y=3.1 (2.85..3.35). Wheels center/third/fourth y=2.3 (thickness 0.7 → 1.95..2.65); bridge 3.1 bottom 2.85 ✓ clear. Pinions h 1.0 at y=2.3? Pinion must mesh with barrel gear at y=1.15?? No — center pinion meshes with BARREL (barrel gear y=1.15) — center pinion at y=1.15?? but center pinion is part of center axis; center wheel at y=2.3. Different heights on same axis ✓ fine:
- center pinion y=1.15 (meshes barrel)
- center wheel y=2.3
- third pinion y=2.3 (meshes center wheel)
- third wheel y=1.15
- fourth pinion y=1.15
- fourth wheel y=2.3? wait third wheel y=1.15 meshes fourth pinion y=1.15 ✓; fourth wheel y=2.3 meshes escape pinion y=2.3 ✓; escape wheel y=1.15.

Barrel bridge over barrel: y=3.1 ✓. Ratchet on barrel arbor y=3.5. click y=3.5 beside.

Motion works above center bridge: hour_wheel y=3.6, minute_wheel y=4.0, cannon y=4.25? but hands at 5.35+; and bridge top 3.35. Balance cock higher y=5.1; hands 5.5-6.0; ok. Jewels on bridges at y=3.4.

Hands: hour 5.6, minute 5.9, second 6.15. Second post from fourth axis base y=2.65 to 6.15: long thin cylinder.

Heights ok. Balance: rim y=3.7, hairspring y=4.4, staff 2.5..4.9, cock y=5.1. Escape wheel y=1.15 — pallet y=1.15 engaging; pallet pivot visible ✓.

Wristwatch 6497 lays flat; all good.

Camera: target (0.5, 1.6, 0.8); camera (14.5, 15.5, 20.5). FOV 38.

Explode f default at start? Start assembled f=0 ✓ "starts ASSEMBLED and running".

Button for explode toggle + E key: create button via document.createElement('button') styled fixed top-left, text "Explode (E)"; click toggles target (0/1) with animation? "the key E (and a button) animates between the assembled and the exploded view" — animate: store explodeTarget & explodeCurrent; in loop, lerp explodeCurrent toward target (speed 2.5/s? duration ~1.2s) and call applyExplode. But explode(f) "applies the view at once" for direct calls; E/button triggers animation using internal tween. Implement: let explodeAnim = {from, to, t} ... simple: watch.explodeTarget = 1|0; in loop, current += sign*dt*0.8 clamp; applyExplode(current). watch.explode(f) sets both current & target? "explode(f): f in [0,1]... It applies the view at once (only the E key and the button animate)." So watch.explode(f) sets position instantly (current=f, target=f, applies). E key toggles target animated. Good.

Also a pause button? Requirement mentions paused property; not required UI. I'll add pause button too? Only E and toggle button required; keep one button "Explode view". Maybe also small hint text bottom. Keep minimal: button + hint div.

Pause when hidden? no.

Delta clamp: step(min(delta,1/30)) ✓ as required.

Rotations each frame from state().

Special: hairspring breathing: hairspring.scale.set(s,1,s), s = 1 + 0.055*sin(2*PI*2.5*t) — visible breathing. Also rotation.

Pallet rotation: base + pallet: store baseAngle on pallet group userData.baseRot. rotation.y = base + s.pallet.

Wheels rotation.y = s.x (sign as formula). barrel group rotation = s.barrel etc. For groups containing meshes at local origin ✓.

Ratchet rotation = s.barrel; mainspring rotation = s.barrel*?? spring coiled — rotating invisible except end; fine rotate with barrel. arbor rotation = s.barrel.

hour_wheel rotation.y = -s.hour? Wheels: formula signs already account meshing; use directly: hour_wheel.rotation.y = s.hour (monotonic small). Actually hands use negative; hour_wheel as a wheel could use s.hour; sign irrelevant visually. I'll use rotation.y = s.hour.

Cannon & minute_wheel: rotation.y = s.center; hour_wheel: s.hour.

Second hand: rotation.y = -s.second. minute: -s.minute, hour: -s.hour.

Test hooks: __watch with parts incl all. (window as any).__scene etc ✓.

Shadows: directional light target (0,0,0). shadow camera box ±16, near 2 far 60, mapSize 2048, bias -0.0002, normalBias 0.02? 

Ground disc: circle radius 60 at y=-2.45, color 0x101116, roughness 0.55, metalness 0.25 — receives shadow. Also faint radial gradient backdrop? scene.background color enough with fog. scene.fog = new THREE.Fog(0x07080b, 55, 110)? camera dist ~29; fog 45..90 subtle.

Plate side material: plate cylinder with perlage? side uses same map stretched — use two materials? Cylinder accepts material array [side, top, bottom]: side: matPlateSide (plain rhodium dark), top: matPerlageDisc? but we also have separate disc; make cylinder with side material and top covered by disc; use array: [sideMat, topMat(perlage small repeat), bottomMat]. Perlage texture on top of cylinder: UV of cylinder top cap = circle mapped 0..1 — perlage repeat 4? set perlageTex.repeat 4? Same texture used where? Use separate instance for top: perlageTop = perlageTex.clone() with repeat 4, needs .needsUpdate. Cylinder top UV maps unit circle → texture repeat 4 → dense circles ✓. And drop separate disc; plate = cylinder with material array. Simpler & fewer meshes. Beveled edge? Cylinder flat — fine with chamfer look via slightly larger thin torus at bottom? skip.

Cylinder material array with MeshPhysicalMaterial works ✓.

Plate thickness 2.4, r=12.0. Add plate bevel ring: torus at top edge r=12, tube 0.18? Torus rotated flat, rhodium — subtle chamfer ✓ nice. Also decorative plate edge? fine.

Screws on plate near edge? skip.

Jewel function:
```ts
function makeJewel(name, x, y, z, chatonR=0.34, jewelR=0.24): Group {
  chaton: torus gold rotated flat (rotateX(π/2)) r=chatonR tube 0.1? plus small gold cylinder cup h 0.18? Use cylinder gold r=chatonR h=0.16 + jewel cylinder r=jewelR h=0.3 (transmission red) + tiny table cylinder? keep: gold cup cylinder + ruby cylinder on top + gold torus rim. 3 meshes.
}
```
Jewels sit on bridges at y=3.4 (top 3.35 +0.08) etc. plate jewels y=0.09 (plate top 0 → jewel half heights). Bridge jewels: bridge top y = 3.35: jewel y=3.43. cock top y=5.32: jewel 5.4. cannon jewel on top of cannon pinion y=4.35? cannon pinion y center 4.25 h 0.7 → top 4.6; jewel at 4.68. minute wheel top 4.28; hour wheel ring center occupied... hour jewel at hour_wheel y? hour_wheel at 3.6 top 3.85; jewel at 3.93 — sits within minute wheel radius? minute_wheel r 1.6 at y 4.0-4.3 — jewel inside minute wheel hub area, might intersect: hour wheel r 2.3 with ring hole? give hour_wheel spokes + hub; center post passes through; hour jewel would be hidden inside. Drop hour jewel at center? Instead place 15th/16th/17th jewels: minute_wheel top jewel (y 4.32, on minute wheel hub — minute wheel hub exists ✓), cannon top jewel 4.68. hour_wheel: skip. Remaining: pallet pivot plate jewel (y 0.09 at pallet pos) = jewel_12; balance plate jewel (y 0.09 at balance) = jewel_13. cannon=14? wait count:
1 barrel bridge (3.43), 2 center bridge (3.43), 3 third bridge, 4 fourth bridge, 5 escape bridge, 6 cock (5.4), 7 plate barrel (0.09), 8 plate center, 9 plate third, 10 plate fourth, 11 plate escape, 12 pallet plate, 13 balance plate, 14 minute_wheel top (4.36), 15 cannon top (4.68), 16 hour_wheel: put hour jewel on center axis BELOW bridge? Not visible. Put 16 on ratchet? no.

16: on setting lever? no. Ok: 16 & 17: pallet fork gets TWO jewels? Real pallet fork jewels: none (pallet stones not jewels). Hmm.

16: jewel on fourth wheel top bridge? already #4 on bridge. Second jewel at escape: escape pivot has upper & lower jewel — plate (#11 counted escape) + bridge (#5). For center: bridge #2 + plate #8. Third: #3+#9 ✓. Fourth: #4+#10 ✓. Barrel: #1+#7 ✓. Pallet: #12 + ??? second pallet jewel #16 at pallet y=0.09 same spot? can't stack.

Ballance both sides: #6 + #13 ✓. So 5 train×2 =10, escape included, + pallet 2 (#12, #16 — place #16 slightly offset as "pallet arbor upper" at y on... pallet fork pivot only at plate; upper jewel would be on... there's no bridge over pallet; place #16 on plate near second pivot hole at (7.9,0.09,5.2)? between pallet and escape, depicting escape's lower? escape counted.

I'll place jewel_16 on the plate under the fifth-wheel? no fifth wheel. Fine: pallet has two pivot holes? Place jewel_16 at pallet thumb? OK arbitrary placement: jewel_16 at pallet pivot but it's #12... offset: create TWO jewels at pallet: #12 at pivot point, #16... no.

Simplest legitimate: pallet fork pivot uses ONE jewel, but the balance has upper+lower (2), each of the 5 train axes has upper+lower where barrel/ratchet side only one each... you know what, count: barrel(2: #1,#7), center(2: #2,#8), third(2: #3,#9), fourth(2: #4,#10), escape(2: #5,#11), balance(2: #6,#13), pallet(1: #12), cannon(1: #14), minute_wheel(1: #15), hour_wheel(1: #17). That's 17 with #16 = ?? recount: 2+2+2+2+2+2 =12 (barrel,center,third,fourth,escape,balance ×2 = 12), +pallet 1 =13, +cannon 1 =14, +minute 1 =15, +hour 1 =16. Plus one more: ratchet? I'll add jewel_17 on the bridge of barrel as decorative? Instead: screw? Add "pallet lower jewel" as #16 at pallet pos slightly offset in same hole area? Place two small red dots at pallet pivot (looks fine, like a jeweled pivot with two dots)? Eh.

Better #17: minute_wheel? counted. Make #17 = hour wheel, and minute_wheel AND cannon BOTH: barrel side… I'm going in circles. FINAL:

jewel_1 barrel bridge, jewel_2 center bridge, jewel_3 third bridge, jewel_4 fourth bridge, jewel_5 escape bridge, jewel_6 balance cock, jewel_7 barrel plate, jewel_8 center plate, jewel_9 third plate, jewel_10 fourth plate, jewel_11 escape plate, jewel_12 pallet plate, jewel_13 balance plate, jewel_14 minute wheel top, jewel_15 cannon top, jewel_16 hour wheel (placed on center axis at y=3.35 just above hour wheel hub? hour wheel is ring; center hole has post... place at hour_wheel hub y 3.92? collides minute wheel bottom (4.0). hour_wheel y=3.55 h 0.4 → top 3.75; hour jewel at 3.8 (minute wheel bottom 4.0 ✓). jewel_17: on winding stem?? "at the pivots" — winding crown not pivot... acceptable: place on ratchet? I'll place jewel_17 on the barrel bridge as a decorative endstone next to barrel jewel? Double jeweled barrel arbor: jewel_1 at barrel axis on bridge_barrel, jewel_17 = second barrel arbor jewel on bridge_barrel at tip? no.

FINAL DECISION: jewel_17 on the third-wheel plate side as "cap jewel" next to #9? Fine—placing adjacent chaton pairs is realistic (cap jewels exist!). So: jewel_16 = hour wheel cap at 3.8, jewel_17 = pallet fork cap jewel on plate next to pallet pivot (y 0.09) offset 0.55 — like cap jeweling. Two adjacent dots = "jeweled and capped" — looks intentional. Done: 17 jewels placed.

Screws (8): positions computed above: s1 barrel bridge tip (-7.75? compute: barrel (-3.95,1.44), tip = barrel + dir*(len/2) where bridge len 4.6 → local x along dir; tip at barrel + dirOut*2.3 where dirOut = normalize(barrel)?? barrel direction from origin: (-0.94,0.34). tip1 = (-3.95-2.16, 1.44+0.78) = (-6.11,2.22)? that's only 2.3 from barrel center; bridge length: spans from barrel axis outward 3.6 → half 1.8; bridge center at barrel + dir*0.9? Bridge should cover barrel arbor: from barrel axis outward 3.2: bridge from t=0 (at barrel) to t=3.2: center = barrel + dir*1.6 = (-5.45,1.99), length 4.2 (includes lobe over barrel). Screw at tip = barrel + dir*3.5 = (-7.24,2.63) near plate edge (r=7.7 ✓). s1 = tip ± perp. Place s1 at tip directly (screw in lobe center? arbor jewel is at barrel axis; tip free for screw) ✓.

Bridge barrel: from barrel center outward; but then barrel arbor jewel at barrel center = bridge lobe ✓.

bridge_center: stadium from (0,0) to third (0.78,4.43): dir d=(0.173,0.983); len 4.43+2.2 (lobes) → geometry len param = distance + width? My bridge fn takes len (center span?) — I'll param: bridge(span, width): stadium of radius width/2, straight section = span, total len = span + width. For bridge_center: span = dist(0,0→0.78,4.43)=4.5, width 2.1 → extrude len overall 4.5, centered at midpoint, lobes radius 1.05 covering both axes ✓. Rotation.y = -atan2(dz,dx)?? bridge local x along dir. angle = atan2(dz,dx)=atan2(4.43,0.78)=1.395; rotation.y = -angle (positive y rotation moves +x toward -z; we want +x→(0.173,0,0.983): rotation.y = -atan2(4.43,0.78)? Check: rotation.y=θ maps +x→(cosθ,0,-sinθ). Want (0.174,0,0.985): cosθ=0.174, -sinθ=0.985 → θ = -atan2(0.985,0.174)= -1.394. ✓ rotation.y = -1.394.

bridge_2: from fourth (4.63,6.22) to escape (8.23,3.70): d=(3.6,-2.52), len 4.4, width 2.0. rotation.y = -atan2(-2.52,3.6) = 0.611. midpoint (6.43,4.96).
bridge_barrel: dir= normalize(barrel-0) = (-0.94,0.34); length span 2.2 (from barrel axis outward tip at 2.2+? anchor: span 2.0, width 2.4): covers barrel axis (lobe radius 1.2 covers) and extends to barrel + dir*2.0: tip at (-5.83,2.12)? for screw-in-tip place s1 at dir*2.6 beyond tip? just place s1 at tip coordinate M + dir*(span/2 + width/2 - 0.6)? = M + dir*(1+1.2-0.6=1.6)?? Let me: bridge from t=0 to t=3.4 (tip): center M = barrel + dir*1.7, span=3.4, width 2.4. Screw at tip = barrel + dir*3.0 = (-6.77,2.46) r=7.2 ✓.

balance cock: from balance (6.6,6.7) toward edge anchor: dir=normalize(balance)=(0.706,0.716); span from balance to tip at t=2.6: tip=(8.44,8.56) r=12 > 12 slightly off plate — reduce span 2.0: tip=(8.01,8.13), r=11.4 ✓. cock: center M=(7.3,7.4), span 2.0+ lobes width 2.4. Screw s8 at tip (8.01,8.13) y at cock top.

balance_cock height y=5.0 (hairspring 4.4 ✓ above). cock top ~5.25; jewel_6 y=5.32; screw_8 y=5.32.

bridge y=3.1, top 3.35; jewels y=3.42; screws bridges y=3.42.

Ratchet y=3.6? arbor to 4.6: ratchet y=3.75, click y=3.75. Arbor from 0.3 to 4.6 (crank for winding). hands: hour 5.5, minute 5.85, second 6.1. balance cock below second hand circle? second hand at fourth axis (4.63,6.22) — cock near balance; fine.

Wait minute/hour hands on center axis rise above bridge (3.35): posts from hour wheel (3.55) up: minute post to 5.85. Dial side... fine.

Canon: hour_wheel y=3.62 (h 0.35), hour jewel on hour hub: r small hub 0.5; hour post to 5.5; minute_wheel y=4.12 (h 0.3), hub post to 5.85; cannon_pinion y=4.35 (h 0.75). hour hand at 5.5 (post from 3.62→5.5), minute hand 5.85 (post from 4.12). second hand post from fourth arbor (y from 2.6? fourth wheel 2.3, arbor up to 6.1) post at fourth axis, second hand 6.1. All posts = thin cylinders steel, part of respective hand groups.

Sub-second hand: thinner, blued.

Now labels (sprites): attach to part groups:
- barrel: "MAINSPRING BARREL" at local y +2.2
- center: "CENTER WHEEL" y 2.2 (world ~4.5 above bridge)
- third: "THIRD WHEEL"
- fourth: "FOURTH WHEEL" 
- escape: "ESCAPE WHEEL"
- balance: "BALANCE" local y 2.3 (world ~5.9)
- pallet: "PALLET FORK" y 1.5
- crown: "CROWN" y 2
- hands? skip hands.

Sprite positions: labels face camera ✓. Scale ~ (3.0,0.75). Font 26px on 320×80.

Alright — also wheel userData set. And parts array: push {obj, name...}; names via obj.name set. Collect: all top-level parts pushed with base positions & explode vectors computed from userData.lift & radial factor stored at creation: helper `register(obj, name, lift, radial)` sets name, computes dir, pushes {obj, base: obj.position.clone(), vec: dir*radial + up*lift}.

explode(f): clamp; for each entry: obj.position = base + vec*f. Also update stored current.

E key: toggle explodeTarget; button likewise. In loop: if explodeCurrent !== explodeTarget: move toward; applyExplode.

Now — code size large but fine. Watch TypeScript strict: define interfaces.

Edge cases: THREE.ExtrudeGeometry typing ok. Sprite material map from canvas.

Check escape pinion+wheel rotation direction same (both s.escape) ✓. fourth wheel & pinion same (s.fourth) ✓. Barrel gear & pinion of center counter-rotate ✓.

Spiral tube: CatmullRomCurve3 points; TubeGeometry(curve, 220, radius, 6, false). For hairspring blued. Mainspring radius 0.16, hairspring 0.05. Hairspring turns=5, r from 0.45→1.85; mainspring turns 5.5, r 0.7→3.3.

TubeGeometry flat spiral: points at y=0 local; hairspring group at y=4.4; mesh tube lies in x-z? Points computed as (cos*r, 0, sin*r) ✓ flat.

Breathing scale on hairspring: uniform y stays 1 ✓.

One more: "stud" attach hairspring end: tiny cylinder + ball at hairspring outer end position: outer end at angle = turns*2π mod 2π: turns=5 → ends at angle 5*2π → same as 0 → end at angle 0 at r=1.85: point (1.85,0,0) local. Place stud at balance + (1.85, 4.4, 0)?? stud part at (6.6+1.85, ~4.4, 6.7+0) = (8.45, 4.4, 6.7)? That overlaps balance rim area? rim radius 2.3 > 1.85, stud above rim plane (rim 3.6, stud at 3.9-4.9) fine. But stud must be on cock: cock spans balance→tip direction (0.706,0.716) — stud at angle 0 offset (1.85,0) is within cock width? Cock centerline passes through balance center toward (8.0,8.1); stud at (8.45,6.7) is off to side, not on cock. Better orientation: align stud along cock direction: end the spiral at angle matching cock dir: rotate hairspring group rotation.y to set outer end toward cock tip: rotation.y = -angleOf(dir) makes local +x point along dir (0.706,0.716): then outer end (local (1.85,0,0)) sits along dir at (1.85,0) world → (6.6+1.31, 6.7+1.32)=(7.9,8.0) near cock tip ✓. stud at (7.95,4.5,8.05) cylinder from cock to hairspring, with small ball at bottom (y 4.35). Hairspring rotation = that base rotation + balance rotation? If hairspring rotates with balance around its own axis, outer end sweeps — real hairspring outer end fixed to stud, inner end to staff; breathing via scale from center. Approximation: hairspring is child of balance rotation... if hairspring in balance group, it rotates fully with balance (outer end sweeps ±216°) vs stud fixed — mismatch visible. Alternative: hairspring rotation.y = balance rotation is typical visual cheat. To make end stay near stud, better: hairspring NOT rotated; only breathes (scale). Real hairspring appears stationary-ish from afar? No—it rotates with balance obviously. Compromise: rotate hairspring with balance but also... it's fine — visually, spiral rotating is what happens (coils rotate), stud holds outer terminal; with 216° swing the outer would detach from stud visually. Real balance amplitude ~200°T — the outer terminal IS fixed; the spring rotates via winding/unwinding not rotation?? Actually the balance staff rotates back & forth ±100°; the hairspring inner collet attached to staff rotates with it; outer end fixed at stud. The spring doesn't "rotate" as rigid body; it winds/unwinds. Our breathing scale + slight rotation? Do: hairspring.rotation.y = s.balance * 0.35 (partial, winding) — hmm simplest visually pleasing: hairspring rotates fully with balance (it's mounted on staff) and breathes. The outer/stud mismatch acceptable at this fidelity? I'll do rotation = balance*0.9 and breathing; looks alive. Stud placed at outer end angle of START; small mismatch during swing. Fine.

Actually cleaner: put hairspring inside balance_wheel group (rotates with balance exactly), stud fixed — visually standard for watch animations. Yes: hairspring as child of balance group? But hairspring must be independent part ('hairspring' in parts). It can still be child of scene with rotation set = s.balance each frame — same thing. Set position (balance axis). rotation.y = s.balance. Breath scale. Good; skip over-thinking.

Spiral orientation: rotate hairspring mesh so its end point aims toward stud; set base rotation via geometry rotation offset — set hairspring.rotation.y = s.balance each frame would override base. Incorporate: hairspring.rotation.y = hairspringBase + s.balance. compute base = -atan2(dirZ, dirX). Store.

Balance_wheel group rotation = s.balance (includes rim, spokes, staff). Hairspring separate part same rotation baseline.

Pallet: rotation.y = palletBase + s.pallet where palletBase = -atan2(escape-pallet). Wait pallet rotates ±0.2 rad only.

Now writing all code. Also remember: escape wheel rotation = s.escape; escape pinion same; but escape wheel SOULS: meshing requires escape rotation step; fine.

second hand rotation: -s.second where second=fourth=2π*τ/60. τ steps at 5Hz? τ=k/5 increments 0.2s per beat; second hand jumps 6° per beat ✓ (1.2°? 2π/60=0.1047 rad = 6° per 0.2s?? 2π*τ/60 with τ in seconds: per 0.2s step: 0.1047*0.2? No: fourth turns 2π per 60s → per second 0.1047 rad; τ steps by 0.2s → 0.0209 rad per beat = 1.2° per beat, 5 beats/sec → 6°/s ✓ sweeping jump. ✓ ("moves in small jumps, 5 per second" ✓).

Escape half tooth per beat: 12° per beat ✓ via -k*2π/30.

Everything consistent with formulas ✓.

Crown/stem/setting lever: y=0.9 — crown intersects plate? plate r 12, stem passes over plate edge at y=0.9 (plate occupies y<0... plate top y=0, so stem above plate ✓ passes over plate toward movement. Stem end at x=9 (inside plate area, y=0.9) ✓.

Setting lever at (10.2,0.9? lever inside at y 1.2, near stem, angle -35°. box 1.4 long.

Now write file. Also window resize handler. __ready set after first render: in animation loop after first render call → set flag. Use a counter.

Buttons: add button#explodeBtn + hint div. Style minimal.

Let me also add scene.fog? mild: scene.fog = new THREE.Fog(0x07080b, 40, 95). Background same color.

Ground disc y=-2.5 radius 70: MeshStandardMaterial({color:0x111318, roughness:0.5, metalness:0.35}) receives shadows.

Let me write the gear positioning plan (x, z) constants:

BARREL = (-3.95, 1.44); CENTER=(0,0); THIRD=(0.78,4.43); FOURTH=(4.63,6.22); ESCAPE=(8.23,3.70); PALLET=(7.73,4.62); BALANCE=(6.6,6.7).

Wait check distances:
barrel↔center: sqrt(3.95²+1.44²)=4.2 ✓
center↔third: sqrt(0.78²+4.43²)=4.498 ✓ (4.5)
third↔fourth: sqrt((4.63-0.78)² + (6.22-4.43)²) = sqrt(3.85²+1.79²)=sqrt(14.8+3.2)=4.246 ✓ (4.25)
fourth↔escape: sqrt((8.23-4.63)²+(3.7-6.22)²)=sqrt(3.6²+2.52²)=sqrt(12.96+6.35)=4.4 ✓

Balance vs fourth (4.63,6.22): balance (6.6,6.7) dist 2.06 — balance rim r 2.3 overlaps fourth wheel position BUT fourth at y 2.3, balance rim y 3.6+ — different heights; visually stacked ok. Escape bridge and fourth bridge... fine.

pallet at (7.73,4.62): between escape (8.23,3.7) and balance (6.6,6.7) ✓ dist to escape 1.04 ✓.

Plate radius 12: escape r 0.75 → edge 8.98 ✓; balance edge 8.9? balance dist from origin sqrt(6.6²+6.7²)=9.36+2.3=11.66 < 12 ✓ barely; plate 12 ✓. crown at (14.3,0.9,-3) outside ✓. crown distance from plate edge at z=-3: plate edge x extent sqrt(144-9)=11.6; stem from 10 to 14.2 ✓.

Geneva bridge for barrel: barrel dir normalize = (-0.938,0.343); bridge from barrel to barrel+dir*3.4: tip (-7.14,2.61), r=7.6 ✓. center at barrel+dir*1.7 = (-5.55,2.02), span 3.4, width 2.5, angle=-atan2(0.343,-0.938) → rotation.y = -atan2(dz,dx) with dir: θ=-atan2(0.343, -0.938) = -(π - atan2(0.343,0.938)) = -(π-0.35) = -2.79. Code computes.

Screws:
s1 tip tip of barrel bridge: (-7.14+ dir*0.55?) place at barrel+dir*3.0 = (-6.76,2.47) ✓ on bridge.
s2/s3 on bridge_center: offset perp: dir2=(0.174,0.985) normalized (0.172,0.985); perp=(-0.985,0.172); screw at center tip offset perp*1.35: (0,0)+perp*1.05? bridge half-width 1.05 → screw at edge; use 1.0: (-0.985,0.172)+… center tip=(0,0) → s2=(-0.99,0.17); third tip: s3 = THIRD - perp*1.0 = (0.78+0.985, 4.43-0.172)=(1.77,4.26). Hmm screws near jewel axes but ok offset 1.0 from axis — bridge half width 1.05 so screw at edge ✓.
s4/s5 on bridge_2: perp2=(0.573,0.819)? dir=(0.819,-0.573) normalize (len 4.4) = (0.819,-0.573); perp=(0.573,0.819). s4 = THIRD? no—bridge_2 tips: fourth and escape. s4 = FOURTH + perp*1.0 = (5.2,7.04); s5 = ESCAPE - perp*1.0 = (7.66,2.88).
s6 cock tip = tip2 = BALANCE + dirbal*2.0 = (8.01,8.13) → s6=(8.01,8.13).
s7: bridge_center far outer? I said 2 on barrel? Let me distribute: s1 barrel bridge, s2,s3 center bridge (2), s4,s5 bridge_2 (2), s6 cock (1), s7+s8... add one more on cock? cock has screw at tip only; add s7 on barrel bridge second? barrel bridge could have screw at barrel end? barrel end is arbor. Put s7 on bridge_barrel tip too? No — add s7 on bridge edge of plate? I'll place s7 on bridge_2? already 2. Place s7 and s8: one on center bridge (offset other side): s7 = center + perp*(-1.0) = (0.99,-0.17); s8 = third + perp*1.0? that's s3... s8 = THIRD + perp*1.0 = (-0.2,4.60)?? wait perp*(1.0) = (-0.985,0.172); THIRD+perp = (0.78-0.985, 4.43+0.172) = (-0.2,4.6) ✓ on bridge edge. So screws: s1 (barrel tip), s2 tip2? Let me finalize list:
screw_1 (-6.76,2.47) barrel bridge tip
screw_2 (-0.99,0.17) center bridge center end edge
screw_3 (0.99,-0.17) other edge — same bridge but other side, breaks symmetry nicely? same tip two screws… instead screw_3 = bridge center mid? bridges don't have mid screws. I'll do: screw_3 on cock (8.01,8.13) is s6; reorganize:
- screw_1 barrel tip (-6.76, 2.47)
- screw_2 center bridge tip A: (-0.99, 0.17)
- screw_3 center bridge tip B: (1.77, 4.26)
- screw_4 bridge_2 tip fourth: (5.20, 7.04)
- screw_5 bridge_2 tip escape: (7.66, 2.88)
- screw_6 cock tip: (8.01, 8.13)
- screw_7: plate screw near crown? plate screws exist on real movements but plate isn't required to have screws; put 2 screws on cock? cock has 1 screw typically. Add screw_7 and screw_8 as decorative on bridges: screw_7 on barrel bridge other edge at tip: barrel tip perp offset: perp=( -0.343, -0.938 )? dir=(-0.938,0.343); perp=(-0.343,-0.938)? perp of (dx,dz)=(-0.938,0.343): perp=(-dz,dx)=(-0.343,-0.938). s7 = tip + perp*1.0 = (-7.1,1.53)? tip(-6.76,2.47)+(-0.343,-0.938) = (-7.1,1.53) r=7.26 ✓. screw_8 = cock second side: cock perp: dirbal=(0.706,0.716), perp=(-0.716,0.706); tip+perp*0.9 = (8.01-0.64,8.13+0.64)=(7.37,8.77) r=11.4 ✓. 

All on bridges ✓ 8 screws.

Screw y: on bridges y=3.35 (top)+0.15=3.5? bridges at y=3.1 h=0.5+bevel→ top ~3.38; screw center y=3.45 (half-embedded). Cock at 5.0, top 5.25; screw_6 y=5.3. Barrel bridge same y=3.45.

Jewel y bridges: 3.44. cock jewel y=5.32. Plate jewels y=0.1 (cylinder h .3 center 0.12, ruby top 0.27 — plate top 0, sticks up 0.27 ✓ visible under wheels? visibility low but present.

Also add center screw on balance cock? cock has 1 screw (s6) ✓.

Crown position: (14.3,0.9,-3.0); stem from x=9.5→13.7 at (y=0.9,z=-3): cylinder rotated z π/2 length 4.2 centered (11.6,0.9,-3). Setting lever at (10.4,0.9,-2.2) angled.

I think geometry plan complete. Now code. Length ~600-700 lines. Ensure no TS errors: careful with types (THREE.ExtrudeGeometry etc.).

Parts registry:
```ts
const parts: { obj: THREE.Object3D; base: THREE.Vector3; vec: THREE.Vector3 }[] = [];
function register(obj: THREE.Object3D, lift: number, radial: number) {
  parts.push({ obj, base: obj.position.clone(), vec: ... });
}
```
compute vec: horizontal dir from origin: d=(x,0,z); len=hypot; if len<0.5 → vec=(0,lift,0) (plus maybe tiny). else vec = (d/len)*radial + (0,lift,0).

Explode application & list for __watch.parts: (window as any).__watch.parts = parts.map(p=>p.obj) — "window.__watch.parts: an array of THREE.Object3D" ✓ and watch.explode uses parts.

Button styling: position fixed; font monospace; background rgba dark; border 1px gold-ish.

Env note: RoomEnvironment import path 'three/addons/environments/RoomEnvironment.js'.

Now watch out: `scene.environment` intensity: MeshPhysicalMaterial envMapIntensity default 1. Dark scene + env → metals visible ✓.

Write the code.

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// ---------- renderer / scene ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x07080b);
scene.fog = new THREE.Fog(0x07080b, 42, 100);

const camera = new THREE.PerspectiveCamera(38, innerWidth/innerHeight, 0.1, 200);
camera.position.set(15, 15.5, 21);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0.4, 1.6, 0.9);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 8; controls.maxDistance = 60;
controls.maxPolarAngle = Math.PI * 0.52? allow below? maxPolar 0.49π keeps above-ish; allow 0.52π slight. fine.

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
```
Note: RoomEnvironment() no args (older versions accepted renderer arg? In r150+, `new RoomEnvironment()`). three version? unspecified; use `new RoomEnvironment()` — safe for r155+.

lights...

Then materials, textures, helpers, build, watch object, loop.

The hands: 

hour hand shape (draw in XY, tip +y):
```ts
function handShape(len, wBase, wTip): Shape {
  moveTo(-wBase/2, 0)?? better pivot at 0: shape from y=-0.9 (tail) to len tip.
  points: (-0.26,-0.9) → (0.26,-0.9) → (0.16, 0.35)?? make dauphine: taper.
```
Simple elegant: hour hand: long tapered lance with pointed tip:
```
moveTo(0, len); lineTo(0.34, len*0.25); lineTo(0.30, -0.75); lineTo(-0.30,-0.75); lineTo(-0.34, len*0.25); closePath
```
that's leaf-ish. minute: longer thinner. extrude 0.12, rotateX(-π/2) → lies flat with tip toward -z... After rotateX(-π/2), +y maps to... computed earlier +y→-z? For rotateX(-π/2): y'=z, z'=-y. Point (0, len, 0) → (0, 0, -len). tip toward -z ✓ matches earlier assumption (hand drawn +y points -z, clock-wise consistent with rotation.y=-angle). ✓

Add small boss cylinder at center for each hand + counterweight.

Second hand: thin box shape 0.14 wide, len 4.3, plus circle disc at tail (extruded circle) and tip taper. Compose in one group.

Hand colors: hour/minute: blued steel (matBlued-ish but shinier): use polished dark steel 0x30406e metal .9 rough .2 clearcoat .7. Second hand blued lighter? same.

Now text label creation:
```ts
function makeLabel(text: string): THREE.Sprite {
  const c = document.createElement('canvas'); c.width=360; c.height=88;
  const g=c.getContext('2d')!;
  // rounded rect
  g.fillStyle='rgba(10,12,16,0.62)'; roundRect... g.beginPath(); g.roundRect? roundRect supported in modern browsers; fallback manual arcs. Use manual: arcTo sequence or just fillRect with small radius via path arcs. I'll write simple rounded rect manually.
  g.fillStyle='#efe9d8'; g.font='600 30px Georgia, serif'; textAlign center; fillText(text, 180, 54);
  const t=new THREE.CanvasTexture(c); t.colorSpace=SRGB;
  const m=new THREE.SpriteMaterial({map:t, transparent:true, depthWrite:false});
  const s=new THREE.Sprite(m); s.scale.set(3.4,0.83,1); return s;
}
```
Add to part at local offset.

Engrave mesh: plane 6.4×0.72, on bridge_center: position M + y 3.42; rotation flat; group wrapper rotated.

Engave canvas width 1536×96? plane aspect 6.4/0.72 ≈ 8.9; canvas 2048×192, font 84px Georgia; text "UNITAS 6497 17 JEWELS SWISS MADE" (33 chars * ~52px ≈ 1700 ✓ fits).

Bridge lobe screw holes? skip.

Now the "lathe" parts (hub cylinders) use CylinderGeometry( r, r, h, 48 ). Add castShadow.

Write gear ring mesh:
```ts
const ringGeo = gearGeometry(teeth, module_, thickness, pointy, rimHoleRadius);
const ring = new THREE.Mesh(ringGeo, material);
```
gearGeometry holes: shape.holes.push(new THREE.Path(absarc circle)).

Spokes:
```ts
const spokeGeo = new THREE.BoxGeometry(len, thickness*0.62, width);
for i in n: mesh, position along x at mid radius, rotation.y = i*π/n... boxes along local x then rotate group? each spoke rotated around y by angle_i, positioned at (cos*mid, 0, -sin*mid)? 
```
Simplest: spoke mesh geometry translated so its center at radius mid: geo.translate(mid,0,0) then mesh.rotation.y = angle. ✓

Hub: cylinder.

Return group; then set name, position, castShadow traverse.

Escape wheel: ring with 15 pointy teeth + hole 0.3 + 4 spokes + hub small. Also add 4 decorative "crossings"? same spokes fine.

Ratchet: gear 46T pointy=false thickness 0.42, hole 0.34 (spins on arbor) + 4 spokes + no hub (uses arbor)? add hub ring? fine spokes+ring.

Pinion builder:
```ts
function makePinion(name, leaves, thickness): Group { gear teeth leaves module 0.1 thickness pointy=false hole 0.26; plus slight larger depth? h = thickness; add "lantern" look: second cylinder? keep simple gear; castShadow }
```

Arbor cylinder r 0.3? arbor radius: arbor passes through pinions hole 0.26 → arbor 0.24? Real arbors square at top for winding. cylinder r 0.32 h 4.3 at barrel center. Plus small square on top? add box 0.5³ at top (winding square) — nice detail: box at y=4.35 at barrel axis, blued steel. Part of arbor group.

Mainspring barrel bottom disc + ring + arbor; spring group.

Barrel ratchet: r 2.3 with hole, at barrel axis y 3.75; wind square on arbor top above ratchet? ratchet above bridge; square top at 4.5.

Ratchet teeth 46 pointy? use normal trapezoid; fine. Add click: group with pivot at barrel axis + offset toward edge: click position: barrel + direction toward plate interior... winding click sits on ratchet perimeter: click pivot at barrel + rotate 35° offset, distance 2.6: pos = barrel + (cos(a)*2.6, 0, sin(a)*2.6) with a = 100°: cos=-0.17,sin=0.985 → (-4.4, 4.0)?? that's near third wheel (0.78,4.43)? distance ok (5.2 away). click body from pivot toward ratchet, angled. fine visual.

Materials: click matSteelDark.

Balance staff: cylinder r 0.2 from 2.6 to 4.9 (world) i.e., local y relative balance group at y rim 3.6: local -1.3..1.3 plus extra. Group position (6.6, 3.6, 6.7). Children: rim torus (local 0), spokes 4? 2 boxes crossing, hub r0.5 h0.6, staff cylinder from -2.2 to +1.15 (h 3.35 center -0.5?), screws 8 gold small cylinders on rim top edge at r 2.3 every 45°, y local +0.28. Spring collet cylinder r 0.3 h 0.2 local y +0.8 (under hairspring). 

Hairspring separate part at y 4.42 (local? world 4.42): spiral r0 0.4 → 1.8, 5 turns, radius tube 0.05. rotation base so outer tip toward stud direction dir (toward cock tip): cockTip dir = normalize(BALANCE) = (0.703, 0.714). base rotation.y = -atan2(0.714, 0.703)?? For object local +x to map to dir: θ = -atan2(dz, dx) = -atan2(0.714, 0.703) = -0.795. Set base = -0.795. In render: rotation.y = base + s.balance.
Breathing: scale = 1 + 0.055*Math.sin(2*Math.PI*2.5*t) — derive from t; get t via watch.t inside loop (allowed) or use balance angle: breath = 1 + 0.055*Math.sin(2.5... just use s.balance? balance = 1.2π sin(2π*2.5 t); its sine phase — use s.balance/1.2π → sin(2π*2.5t). breath = 1 + 0.06 * (s.balance/(Math.PI*1.2)). ✓ ties motion to breathing. scale.set(breath, 1, breath).

Stud part at world (BALANCE + dir*1.8): (6.6+1.26, 4.4, 6.7+1.28) = (7.86, 4.4, 7.98): cylinder r 0.09 h 1.1 from cock underside 4.95 down to 4.35 + tiny knob sphere at 4.35. Blued steel. Stud on cock ✓ (cock spans balance→(8.0,8.14) direction ✓ stud lies along it ✓).

Pallet stones: small boxes 0.35×0.28×0.5 dark amethyst (0x5e2a5e? "plum") metal .3 rough .1 clearcoat 1 — purple pallet stones, fine.

Fork body material steel polished.

Fork shape via primitives:
- pivot: cylinder r 0.24 h 0.7 y local 0
- heel: box(0.5,0.3,0.4) at (-0.55,0,0)?? I'll orient local +x toward escape.
- arms: two boxes length 0.9 (0.85 long) angled ±24° around y, positioned x from 0.15 to 0.95: each arm box positioned at x=0.5 offset z=∓0.32 rotated ∓24°? Fork arms diverge toward escape (gap between them for escape wheel teeth). arms angle outward: arm top rotated +20°, arm bottom -20°.
- stones at arm tips: boxes 0.22×0.3×0.3 purple at (0.95, 0, ±0.42).
- counterweight: cylinder r 0.34 h 0.28 at (-0.72,0,0) + tail box to (-1.15).
Total length ~1.8 — escape wheel r 0.75; pallet stones must reach escape teeth: pallet at distance 1.04 from escape center — its tips at local x 0.95 → reach 0.09 short of escape edge? escape center at distance 1.04, teeth tip at 1.04-0.81=0.23 from pallet pivot... hmm pallet too far. Move pallet closer: distance from escape = 0.78+0.15? Standard: pallet pivot to escape axis ≈ escape radius + fork length. Place pallet at distance 0.75 from escape center? Then stones near pivot. Real: escape wheel teeth engage stones at some distance. Just place pallet at (7.95,4.15)? dist to escape = sqrt(0.28²+0.45²)=0.53 — overlapping escape (needs pivot clear of wheel: escape wheel r 0.81, clearance: dist > 0.81+0.24=1.05?) Set pallet at distance 1.2 from escape toward balance: dir escape→balance = (-1.63,3.0)/3.4 = (-0.479,0.882); pallet = escape + 1.2*dir = (8.23-0.575, 3.7+1.06) = (7.65,4.76). fork length 1.0 → stones tip at 0.95 → tips at distance 1.2-0.95=0.25 from escape axis?? no: tips point toward escape; tip at pallet pos + 0.95*(toward escape dir) = (7.65,4.76)+0.95*(0.479,-0.882) = (8.11,3.92); escape center (8.23,3.7): distance from escape axis = sqrt(0.12²+0.22²)=0.25 — overlapping wheel teeth region (escape r=0.81) → stones sit within teeth ✓ visually engaging. Good: PALLET=(7.65,4.76). Balace at (6.6,6.7) dist 2.06 from pallet ✓.

Balance wheel overlaps? balance rim at y 3.6 vs pallet y 1.15 — fine.

OK also need pallet_fork visible — yes at y=1.15 above escape wheel? escape wheel y=1.15 too — pallet same plane engages teeth ✓. Fork height 0.8 vs escape wheel 0.55 — ok.

Now hands posts: hour post cylinder r 0.14 from y 3.75 to 5.5 (h 1.75, center 4.62); minute post r 0.11 from 4.12 to 5.85; second post r 0.09 from 2.6 to 6.1 (center 4.35 h 3.5). Posts are part of hand groups? If part of hand group, they'd rotate (rotation.y) — posts are cylinders, rotation invisible ✓ fine include.

Hand shapes:
hour: len 2.5, base width 0.3 → extrude 0.13; color dark blue. position y=5.5, rotation.y=-s.hour. tail extends -y (toward back) with small counterweight circle hole? add small cylinder boss r 0.2 h 0.2.
minute: len 3.8; y=5.85.
second: thin bar len 4.0 w 0.1 + circle ring tail (torus small?) + boss; y=6.1; blued.

Hand shadows on movement ✓ cast.

Time to write final code. Also setting wheel? no.

Careful: `renderer.outputColorSpace` default is SRGB in r152+. Fine.

Texture colorSpace: set SRGBColorSpace for color maps (geneva, perlage, text, labels). ✓

Wheel userData: after creating each train wheel group set userData = { teeth, pinion, radius, pinionRadius }.

Barrel userData: { teeth: 72, pinion: 0, radius: 3.6, pinionRadius: 0 }.

Now sizes: gear geometry function with bevel — radial segments of toothed polygon: teeth*4 points; fine.

Circumference segments for arcs in bridge stadium absarc — fine.

Potential z-fighting: hour wheel at 3.62 vs bridge top 3.38 — ok. cannon on hour post... ok.

Jewel chatons as torus + cylinder — 3 meshes each ×17 = 51 meshes + wheels (~40) + screws 16 + others ≈ 130 meshes. Fine.

Total parts (registered for explode): I'll register meaningful parts (not every screw? spec says screws are parts). Register all: plate, perlage?? (plate includes top material — single mesh), ground disc not registered (static, not part of watch), bridges (4), cock, plate, barrel parts (barrel group, spring, arbor, ratchet, click), train (10: wheels+pinions), pallet, balance, hairspring, stud, motion (cannon, minute, hour, 3 posts inside hand groups), hands (3), crown, stem, lever, 17 jewels (as single part each = group), 8 screws. Count = 1+4+1+5+10+2+1+1+3+3+3+17+8+3(crown/stem/lever) = 63 parts ✓ plenty >40 meshes ✓.

Names unique ✓.

Explode vectors: computed from base pos; for plate: lift 0 radial 0 → static ✓. ground not in parts.

Set explode instant on load? explode(0) at init to position everything (base) ✓.

watch.explode(f): applyExplode(f) sets current=target=f.

E key & button toggle: target = target>0.5 ? 0 : 1 (start 0; E → 1 animated).

Loop: 
```ts
const dt = Math.min(clock.getDelta(), 1/30);
if (!watch.paused) watch.step(dt);
// explode anim
if (explodeCurrent !== explodeTarget) { const dir = Math.sign(explodeTarget-explodeCurrent); explodeCurrent = clamp(explodeCurrent + dir*dt*0.9, 0, 1) matching target; applyExplode(explodeCurrent); }
const s = watch.state(); apply rotations...
controls.update(); renderer.render(scene,camera);
if (!readyFlag) { readyFlag=true; (window as any).__ready = true; }
```

Note: when paused, still render + controls ✓.

applyExplode(f): for each part entry set position. Store positions computed: obj.position.copy(base).addScaledVector(vec, f).

Rotations each frame:
center_wheel.rotation.y = s.center; center_pinion.rotation.y = s.center; cannon_pinion.rotation.y = s.center; minute_wheel.rotation.y = s.center;
hour_wheel.rotation.y = s.hour; hour_hand rotation.y = -s.hour... wait hour hand on center axis rotation -s.hour ✓; minute_hand -s.minute; second_hand -s.second.
third_wheel/third_pinion = s.third. fourth_wheel/fourth_pinion = s.fourth. escape_wheel/escape_pinion = s.escape. barrelGroup (mainspring_barrel), mainspring, arbor, ratchet_wheel = s.barrel. click static.
pallet_fork.rotation.y = palletBase + s.pallet.
balance_wheel.rotation.y = s.balance. hairspring.rotation.y = hairspringBase + s.balance; scale breath.
minute_hand etc.

hour_wheel rotation direction: hour = minute/12 positive ✓.

mainspring breathing? no.

Now heights summary for registering base positions:
- main_plate position (0,-1.2,0)? plate cylinder center y=-1.2 (h2.4, top 0). 
- mainspring_barrel group at (BARREL.x, 1.15, BARREL.z)
- mainspring at (BARREL.x, 0.95, BARREL.z)? barrel group local disc at -0.69 (world 0.46); spring world y 0.95? barrel local: put spring inside barrel group? If separate part for explode independence → separate at world (BARREL, 1.0). mainspring independent part ✓.
- arbor at (BARREL, 2.3, BARREL) (h 4.3 centered: center 2.3 → spans 0.15..4.45) plus square at top local 2.15.
- ratchet at (BARREL, 3.75)
- click at (BARREL + perp offset...) click pivot at BARREL + dir*0.0? click pivot positioned away from barrel: at (BARREL + perp*2.1) where perp=(-0.343,-0.938)?? use dir perpendicular pointing toward... choose click between barrel and center? Ratchet click typically near barrel: place click pivot at barrel + (2.35, 0, 0.9) normalized (2.5,0.9): distance 2.66; pos = (-1.45,3.75,2.34)? compute: barrel(-3.95,1.44)+(2.5,0.9) = (-1.45,2.34) y=3.75. OK click at (-1.45,3.75,2.34), rotation facing ratchet.
- center_wheel (0,2.3,0); center_pinion (0,1.15,0)
- third_wheel (THIRD,1.15); third_pinion (THIRD,2.3)
- fourth_wheel (FOURTH,2.3); fourth_pinion (FOURTH,1.15)
- escape_wheel (ESCAPE,1.0? escape wheel y=1.15, pinion 2.3). escape y=1.15.
- pallet_fork (PALLET,1.15)
- balance_wheel (BALANCE, 3.6); hairspring (BALANCE, 4.4); stud (7.86,4.45,7.98); balance_cock (mid cock, y 5.0) center at midpoint of balance & tip: M=(7.31,7.42)? cock spans balance to tip (8.01,8.13): midpoint (7.3,7.4), len span 2.4+lobes.
- bridges: center bridge M(0.39,2.22) rot; barrel bridge M(BARREL+dir*1.55) y 3.1; bridge_2 M((6.43,4.96)) y 3.1.
- jewels/screws as computed.
- hour_wheel (0,3.62,0), minute_wheel (0,4.12,0), cannon_pinion (0,4.32,0)?? cannon should mesh with minute? cannon above minute wheel? Typical: cannon pinion carries cannon & minute; hour wheel driven by cannon's pinion... visual: cannon (r 0.75 pinion h 0.7) at y 4.3; minute wheel r 1.55 at y 4.0? minute wheel should be lower than cannon? visually fine any. Keep hour 3.6 (ring h 0.34), minute 4.05, cannon 4.45. Hands: hour 5.5, minute 5.85, second 6.15. minute post from 4.05→5.85 (through cannon? cannon rotates same speed as minute — same axis fine). hour post 3.6→5.5 (passes through minute wheel center hole — fine visually).
- second_hand (FOURTH, 6.15) with post down to 2.4.

Second hand at y 6.15 above everything — but balance cock at 5.0; ok.

minute_hand length 3.9 reaches over plate ✓; hour 2.6.

Crown parts at z=-3: crown (14.3, 0.9, -3.0)? radius 1.45; stem (11.9,0.9,-3) len 4.4 (spans 9.7..14.1) thickness r 0.3; crown r 1.35 h 1.5 axis x at x 14.4. Setting lever at (10.3,1.0,-2.6) rotated y 30°, steel.

Winding square on arbor top at barrel y 4.6: box 0.42.

Bridge jewels y=3.44: barrel jewel at barrel axis (on barrel bridge) ✓; center jewel (0,3.44,0); third (0.78,3.44,4.43); fourth (4.63,3.44,6.22); escape (8.23,3.44,3.70); cock jewel (6.6,5.32,6.7).

Plate jewels y=0.12 at axes: barrel/center/third/fourth/escape. pallet plate jewel at PALLET (7.65,0.12,4.76). balance plate (6.6,0.12,6.7). minute wheel jewel (0,4.28,0) on minute hub top (minute wheel y 4.05 h 0.3 → top 4.2; jewel 4.28 ✓). cannon jewel (0,4.85,0) cannon top (4.45+0.35=4.8); 4.85 ✓. hour wheel jewel (0,3.8,0)? hour wheel y 3.6, h 0.34 → top 3.77; jewel at 3.84 — minute wheel hole? minute wheel has hole/hub? minute wheel solid with center hole 0.3; jewel cylinder r 0.22 sits inside minute wheel center hole, at 3.84 below minute wheel (4.05 bottom 3.9) — inside hour ring center ✓ visible from top through minute hole? minute hole 0.3, jewel r 0.22 visible ✓ ok.

jewel_16 minute top, jewel_17 pallet cap? Assign: jewel_14=minute, jewel_15=cannon, jewel_16=hour, jewel_17=pallet cap. Wait planned: 1 barrel bridge, 2 center bridge, 3 third bridge, 4 fourth bridge, 5 escape bridge, 6 cock, 7 plate barrel, 8 plate center, 9 plate third, 10 plate fourth, 11 plate escape, 12 pallet plate, 13 balance plate, 14 minute top, 15 cannon top, 16 hour center, 17 pallet cap (at pallet + offset (0.35, 0, 0.32), y 0.12). Good.

Screws y: bridges 3.46; cock 5.3. barrel tip screw etc.

Engrave text on bridge_center: plane at y 3.395? bridge top 3.35+bevel≈3.4. Put text plane at 3.41 on center of bridge midpoint (0.39,3.41,2.22), rotated flat & yaw -1.394. Text dark on gold ✓.

Also small "SWISS MADE" engraving near pallet? one engrave enough (requirement: engraved text on the bridge ✓).

Ground: circle r 70 y -2.45, receiveShadow.

Lights shadow camera bounds: position (10,20,14) target (0,0,0); ortho ±17; near 4; far 50; bias -0.00025; normalBias 0.03; radius 4 (PCFSoft ignores radius? PCFSoftShadowMap uses radius? radius works with PCF... set anyway).

Fill: dir (0xbcd3ff, 0.5) from (-16, 12, -8); rim: (0xfff0d8, 1.3) from (-8, 16, -18)?? rim should be behind: camera at +z+x; behind is -z: rim at (-6, 14, -16). ✓

Hemi: (0x8fa8c8, 0x14100c, 0.5).

Shadow map size 2048.

Barrel drum disc bottom: cylinder r 3.45 h 0.14 at barrel local y -0.68 (world 0.47) inside ring bottom edge (ring local y: ring thickness 1.6 centered → spans -0.8..0.8 → bottom -0.8; disc at -0.72). mainspring above disc at world y = 0.95 (barrel group at 1.15, spring separate part at world 1.0?) set mainspring y=1.0. spring outer r 3.2 < ring inner r 3.5 ✓. Spring center overlaps arbor ✓.

Spring dark material 0x35373d.

Barrel gear ring mesh: castShadow both sides ✓.

Gear mesh material for barrel: matBrass.

Also add Geneva stripes to ratchet? no, steel.

Click color: steel dark blued? blued click ✓ matBlued.

Now, code for gear teeth count performance: fine.

Pinion leaves: use gear with module 0.1 leaves: tip height: addR = rp+0.09 (module*0.9). Use gearShape(leaves, 0.1, false) with add factor 0.9? gearShape uses pointy false → addR=rp+0.08? I'll parametrize rp etc. inside function with `const add = module_ * (pointy ? 1.05 : 0.82);` rd = rp - module_*0.85. For tiny pinions, ded 0.085 → rd 0.32 for 8 teeth (rp 0.4) ok.

Hole radius for pinions: 0.26; barrel/center etc hole per spec.

Spoke width: fourth wheel pitch 4.0 → ring hole r = pitchR*0.55=2.2; spokes from 1.05 to 2.35, length 1.3, width 0.5. third: hole 2.05. center hole 2.2, hub 1.05. barrel: ring hole 2.3, hub 1.15, spokes 6. escape: ring hole 0.28? pitch 0.75 — spokes inside ring: hole 0.3, spokes 4 from 0.32 to 0.42 — tiny; simpler escape: hub 0.4 + ring hole 0.3 with spokes boxes length 0.45 — ok.

Hub cylinders castShadow.

Ratchet: ring hole 0.32, spokes 4, no hub (flat) + maybe center boss cylinder r 0.55 h 0.1 blued? ratchet steel; add thin hub r 0.6 h=thickness.

Mainspring: TubeGeometry radius 0.15, radialSegments 6, tubular 260.

Hairspring: radius 0.048, segments 300.

Balance rim: TorusGeometry(2.3, 0.28, 18, 72) rotateX(π/2). Flat rim ring. Rim screws: 8 cylinders r 0.13 h 0.16 at r 2.3 on top y +0.2, gold. Spokes: 2 boxes (4.2 long? rim inner r 2.02: spokes length 4.0) (4.0 × 0.16 × 0.55) crossing at 90°. hub r 0.5 h 0.5. staff cylinder r 0.19 from -2.3 to 1.2 local (world 1.3..4.8). collet cylinder blued r 0.3 at local y 0.75 (hairspring seat).

Balance local y: group at world y=3.6 (rim plane). Rim at local 0. staff local from -1.3 to 1.2.

Balance cock: stadium span 2.6, width 2.3, thickness 0.5, at midpoint between balance and tip: M=((6.6+8.01)/2,(6.7+8.13)/2)=(7.3,7.42); span = dist=2.42+? use span=2.4 width 2.3. rotation.y=-atan2(dz,dx) dir=(0.703,0.716): θ=-atan2(0.716,0.703)=-0.795. cock y=5.0. jewel at balance axis y=5.3; screw at tip tip=(8.01,8.13) y=5.3.

Cock also needs clearance for balance staff (staff top 4.8, collet at 4.35..4.45) — cock bottom 4.75 — ok sits just above collet ✓ looks right. Hairspring at 4.4 under cock ✓.

Chain order heights final ✓.

Now numbers for explode lifts (f=1 translation):
mainspring_barrel: lift 1.6, radial 6.5
mainspring: lift 5.2, radial 6.5
arbor: lift 9.0, radial 3
ratchet_wheel: lift 6.6, radial 6.5
click: lift 6.2, radial 7.5
center_wheel: lift 5.0, radial 2 (at origin → dir undefined → pure vertical ✓ handle len<0.5 → dir zero)
center_pinion: lift 2.6, radial 2
third_wheel: lift 2.6, radial 6.5
third_pinion: lift 5.6, radial 6.5
fourth_wheel: lift 5.0, radial 5.5
fourth_pinion: lift 3.0, radial 5.5
escape_wheel: lift 3.4, radial 6.0
escape_pinion: lift 6.0, radial 6.0
pallet_fork: lift 4.2, radial 7.0
balance_wheel: lift 7.0, radial 6.0
hairspring: lift 9.3, radial 6.0
stud: lift 10.2, radial 6.5
balance_cock: lift 11.6, radial 6.5
bridge_center: lift 7.0, radial 4; bridge_fourth_escape: 7.4, radial 5; bridge_barrel: 7.8, radial 6
screws: lift 9.0, radial 7 (each own dir from its pos)
jewels: lift 8.4, radial 7
hour_wheel: 5.6/2; minute_wheel 6.8/2; cannon 7.6/2
hour_hand 9.0/2, minute_hand 10.2/2, second_hand 10.8/5 (at fourth pos)
main_plate: 0/0
crown 1.5/5.5, stem 1.2/5.0, setting_lever 2.2/6
main plate perlage — single plate.

Good. Write code now, being careful.

Also add subtle rotation to camera? no.

Additional detail: Geneva stripe bridges semi reflective — envMapIntensity 1.15.

Label sprite list with part refs.

Potential pitfalls:
- ExtrudeGeometry UVGenerator default fine.
- RingGeometry for ground circle or CircleGeometry with rotation -π/2.
- Shadow: renderer.shadowMap; meshes castShadow=true; plate receives; ground receives.
- Materials transparent jewels: castShadow true ok.

Ordering: create textures before materials.

Type annotations: many functions with params typed. Keep it clean.

Let me write out the file mentally then output.

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

/* ============ renderer / scene / camera ============ */
...

/* ============ canvas texture helpers ============ */
function makeCanvas(w:number,h:number,draw:(g:CanvasRenderingContext2D)=>void): HTMLCanvasElement {...}
function canvasTexture(c: HTMLCanvasElement, repeatX=1, repeatY=1): THREE.CanvasTexture {...}

const genevaTex = ..., perlageTex..., engraveTex..., label cache?

/* ============ materials ============ */

/* ============ geometry helpers ============ */
function gearGeometry(teeth:number, module_:number, thickness:number, opts:{pointy?:boolean; holeRadius?:number} = {}): THREE.ExtrudeGeometry {...}
function spokesGroup(...)
function makeWheel(...)
function makePinion(...)
function spiralTube(turns, r0, r1, tubeR, y?)...
function makeBridge(span, width, thickness): Mesh — geometry & mesh w/ material; orientation by caller.
function makeScrew(): Group
function makeJewel(): Group
function makeLabel(text): Sprite

/* state positions */
const BARREL = {x:-3.95, z:1.44}; etc.

/* parts registry */
const parts: Array<{obj:THREE.Object3D; base:THREE.Vector3; vec:THREE.Vector3}> = [];
function registerPart(obj, lift, radial) {...}

build everything...

/* watch simulation */
const watch = {...}
(window as any).__watch = watch; scene/camera/renderer assignments.

/* UI button + key */
/* resize */
/* loop */
```

Length note: it's fine to be long (~800 lines). Ensure valid TS: e.g., `const g = c.getContext('2d')!;`

For gearShape polar points: use plain arrays.

Bridge geometry: stadium shape then extrude depth th with bevel 0.06 → total height th+0.12; center y such that bottom at y=bridgeY: mesh position y = bridgeY; geometry centered → mesh.position.y = bridgeY + ... fine treat thickness param t=0.5, bevel .06.

Cock width 2.3 span 2.4 heights: cock thickness 0.5.

Jewel chaton: torus rotateX(π/2) radius 0.34 tube 0.09; cup cylinder r 0.34 h 0.16 gold; jewel cylinder r 0.22 h 0.3 red; jewel top slightly domed? cylinder fine + clearcoat.

Screw: cylinder r 0.4 h 0.3 blued; slot box 0.58×0.07×0.13 color 0x0d0d18; plus tiny bevel: cylinder top smaller? keep.

Engrave plane: MeshBasicMaterial({map:engraveTex, transparent:true, depthWrite:false})? Basic on PBR scene looks flat light — use MeshStandardMaterial with transparent + map + roughness 0.5? The engrave canvas has dark text with alpha; MeshBasicMaterial would show colors unlit (dark text on gold plane background transparent) — using basic makes text always readable ✓ but metallic look lost — fine for engraving illusion. Use MeshBasicMaterial with transparent true, opacity 0.9, polygonOffset true factor -1. Render order above bridge. Position y=3.415.

Text canvas: bg transparent; text color dark warm '#241505' with alpha .95 + slight highlight offset.

Perlage top disc: cylinder top material index 1 with perlageTop texture (repeat 5). Cylinder material array: [side, top, bottom]:
```ts
const plateSide = MeshPhysicalMaterial({color:0x9ba0a6, metalness:1, roughness:0.42});
const plateTop = MeshPhysicalMaterial({map: perlageTop, metalness:1, roughness:0.38, color:0xffffff});
const plate = new THREE.Mesh(new THREE.CylinderGeometry(12,12,2.4,96,1,false), [plateSide, plateTop, plateSide]);
plate.position.y=-1.2;
```
Cylinder UV top maps circle into unit square → texture repeat 4 with wrapping repeat → circles dense ✓.

But wait: perlageTex used for top only — define separate canvas used twice with different repeat (clone texture). 

Shadows: plate.receiveShadow = true.

Bridges castShadow + receive.

Now register names unique! Double-check duplicates: parts names: main_plate, ground? ground not registered. bridge_barrel, bridge_center, bridge_fourth_escape, balance_cock, screw_1..8, mainspring_barrel, mainspring, arbor, ratchet_wheel, click, center_wheel, center_pinion, third_wheel, third_pinion, fourth_wheel, fourth_pinion, escape_wheel, escape_pinion, pallet_fork, balance_wheel, hairspring, stud, cannon_pinion, minute_wheel, hour_wheel, hour_hand, minute_hand, second_hand, mainspring_barrel etc. jewel_1..17, crown, stem, setting_lever. ✓ unique.

Count register calls vs parts array ✓.

Labels: add sprites; sprite not registered as part (child of part, moves with it ✓).

Sprite renderOrder high, depthTest true.

One more requirement: "the movement starts ASSEMBLED and running" ✓ explode(0) initially, loop steps.

`__ready` after first frame.

Pause button? Add second small button "Pause" toggling watch.paused. Requirement mentions paused boolean — adding UI is bonus, keep both buttons minimal. I'll add both.

Write final code now. Also ensure no external assets — fonts only system fonts in canvas (Georgia) — allowed (not network).

Double-check `gearGeometry` pointy tip for escape: teeth 15, module 0.1, pointy → rt = rp+0.105 = 0.855, outer ~0.855, fine.

Extrude bevel with holes: fine.

Spokes inside escape wheel: hole 0.3, spokes from r 0.32→0.72 length .4, width .12 — very small; alternative: solid disc for escape with hub only (real escape wheels have crossings). Use 5 thin spokes; ok.

Wheel ring inner radius formula: holeR param passed.

makeWheel(name, teeth, thickness, mat, opts {spokes, holeR, hubR, pointy, hubH}):
```ts
const g = new THREE.Group();
const ring = new THREE.Mesh(gearGeometry(teeth, MOD, thickness, {pointy: pointy, holeRadius: holeR}), mat);
ring.castShadow = true; ring.receiveShadow = true;
g.add(ring);
const hub = new THREE.Mesh(new THREE.CylinderGeometry(hubR, hubR, thickness + (hubH??0.35), 40), mat);
hub.castShadow = true; g.add(hub);
spokes...
g.name = name; also each child name = name? set children names too? names only need uniqueness of parts; children can share names but I'll suffix: spoke meshes name = name + '_spoke'? not required. Skip.
```
MOD = 0.1 constant.

Position spokes: count n, each box geo: new BoxGeometry(len, thickness*0.62, width); geo.translate(holeR + len/2 - overlap, 0? overlap: start at hubR-0.2: inner = hubR-0.25; len = holeR + 0.15 - inner... compute len = holeR + 0.25 - (hubR - 0.25); center = (inner+outer)/2. rotation.y = i*π/n (staggered for even? for 4 spokes rotate 45°? escape with 5 spokes n=5). position y=0.

Mainspring: 
```ts
function spiralCurve(turns, r0, r1, y=0): CatmullRomCurve3 {
  const pts: THREE.Vector3[] = [];
  const total = turns * Math.PI * 2;
  const n = 240;
  for (let i=0;i<=n;i++){ const t=i/n; const a=t*total; const r=r0+(r1-r0)*t; pts.push(new THREE.Vector3(Math.cos(a)*r, y, Math.sin(a)*r)); }
  return new THREE.CatmullRomCurve3(pts);
}
```
Tube: new THREE.TubeGeometry(curve, 300, tubeR, 6, false).

Barrel ring: makeWheel-ish custom: gear ring + bottom disc + no top: create group manually.

Hairspring material blued tube radius 0.05.

Pallet construction:
```ts
const fork = new THREE.Group();
// pivot
const pivot = cyl(0.24, 0.24, 0.85, matSteel); pivot.position.y=0; // centered at fork local 0
// body box from -0.75 to 0.15
const body = box(1.15, 0.34, 0.3) at x=-0.32
// heel cylinder at x=-0.85 r 0.36 h 0.4
// arms
armL = box(0.95, 0.26, 0.24); armL.position.set(0.62, 0, -0.32); armL.rotation.y = 0.35;
armR = ... rotation.y = -0.35
stones: two boxes (0.2, 0.3, 0.34) purple at (1.06,0,-0.55)/(1.06,0,0.55)
```
Fork length ~1.15 — pallet at distance 1.2 from escape; tips reach 1.2-1.06... stones at tip x 1.06 → from pallet pos toward escape: direction from pallet to escape = (0.575,-0.882) normalized?? earlier escape→pallet dir = (-0.479,0.882) so pallet→escape = (0.479,-0.882). fork local +x must map to that: rotation.y = -atan2(dz,dx) = -atan2(-0.882, 0.479) = 1.071. Stone tips world = pallet + 1.06*(0.479,-0.882) = (8.16,3.83); dist to escape (8.23,3.7) = 0.14 — too inserted; real stones touch teeth tips (r 0.855): dist 0.14 means past teeth circle... acceptable visually (engaged). Maybe move pallet out: pallet at 1.35 from escape: pallet = escape + 1.35*(-0.479,0.882) = (7.58,4.89). stones at dist 1.35-1.06=0.29 from escape axis → still inside teeth circle 0.855?? tips at dist 1.06-... hmm stones should be AT teeth radius ~0.7-0.85 from escape axis: stones dist from escape = 1.35-1.06 = 0.29 — inside wheel — wrong. Let stones near tips: fork longer: stone local x = 1.0, pallet pivot distance from escape = 1.72 → stones at 0.72 ✓ meshing depth. So pallet pivot at dist 1.72 from escape toward balance: pallet = escape + 1.72*(-0.479,0.882) = (8.23-0.82, 3.7+1.52) = (7.41,5.22). distance to balance (6.6,6.7): sqrt(0.81²+1.48²)=1.69 — gap ok (fork fits between). Pallet fork swings to catch escape teeth ✓.

Set PALLET = (7.41, 5.22). Pallet stones tips at local x≈1.0-1.1. Arm boxes len 0.95 centered 0.55; stones at 1.02.

fork base angle: θ = -atan2(-0.882, 0.479) → pointing from pallet to escape: θ = -atan2(dz,dx) with (dx,dz)=(0.479,-0.882): θ = -atan2(-0.882,0.479) = 1.07. rotation.y = 1.07 + s.pallet.

Good.

Balance staff: local cylinder from y -1.35 to 1.25 (world 2.25..4.85).

I think ready to write. Also remember window.__watch types: `const watch: WatchAPI = {...}` with interface. Keep simple with `any` casts minimal; define interfaces.

One more: state() returns numbers with exact formulas:
```ts
const k = Math.floor(5 * t);
const tau = k / 5;
const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
```
k even → +0.2 — matches "0.2*(k even?1:-1)" ✓. negative k? t≥0.

escape = -k*2*PI/30; fourth = 2π*tau/60; third = -fourth*(fourthPinion/thirdTeeth) = -fourth*(10/75); center = 2π*tau/3600; barrel = -center*(12/72); second=fourth; minute=center; hour=minute/12. ✓ "where k = floor(5t)... tau = k/5" exact.

reset(): this.t = 0. step(dt): this.t += dt.

Buttons: explode toggles; also 'KeyE' listener on window.

Final check on material color for bridges w/ map: color 0xffffff, map geneva (gold tones), metalness 1.0 — with envmap will look golden ✓. Set roughness 0.38.

I think code ~750 lines. Write it.

Small details for screws slot: dark box on top: box(0.6,0.05,0.14) color 0x11131c, position y top. Rotate random y.

Labels text list: MAINSPRING BARREL on barrel (local y 1.9 → world 3.05+?? barrel top ~2; label at local y=2.0 → above ratchet? ratchet at 3.75 world. Put barrel label local y 1.5 → world 2.65, sprite big. Center label local 1.9 → world 4.2? center wheel y 2.3 + 1.9 = 4.2 — above bridge (3.35) ✓ overlapping cannon? cannon at 4.45 y... label at 4.2 near cannon — move center label local y 1.55 → 3.85. Third/fourth labels local 1.55 (world 3.7) ✓ above bridges but below hands ✓. Escape label 1.6. balance label local y 2.3 → world 5.9 near hands height but at balance x/z — fine (second hand at fourth). Pallet label local 1.15 → 2.3. Crown label local y 1.6.

Sprite scale (3.2, 0.72).

Also required: "Expose for testing: __scene, __camera, __renderer" ✓ and __watch with parts & methods ✓ and __ready ✓.

Edge: `renderer.setAnimationLoop` used ✓.

Write it.