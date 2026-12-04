Thinking: it's about generating a complete TS file. Need to build a watch movement. Let me plan a compact but complete implementation.

Main requirements:
- Import THREE, addons (OrbitControls, RoomEnvironment). Bokeh is optional — skip for size/complexity reduction? "It would be nice to have" — skip or include. Keep it simple to avoid errors.
- Gear shape extrusion: create THREE.Shape with teeth.
- Parts array with names, 40+ meshes, jewels jewel_1..jewel_17.
- Timing simulation via __watch API: reset, step, state, paused, explode.
- Explode animation via E key and button.
- Labels: DOM labels or sprites. Use canvas texture sprites.
- Procedural textures: Geneva stripes, perlage, engraving via canvas.

Geometry plan (module m = 0.1... radius = 0.05*teeth. Center wheel 80 teeth -> r=4mm. Hmm, actual 6497 is much bigger (~20mm diameter wheel). Use module 0.2 -> radius = 0.1*teeth: barrel 72->7.2mm, center 80->8, third 75->7.5, fourth 80->8, escape 15->1.5. Pinions: center pinion 12 -> 1.2, third 10->1.0, fourth 10->1.0, escape 8->0.8. Barrel/center mesh distance: barrel.r + center.pinion.r = 7.2+1.2=8.4. Center/third: 8 + 1.0 = 9. Third/fourth: 7.5+1=8.5. Fourth/escape: 8+0.8=8.8. Escape wheel 15 teeth 1.5mm — small but visible. Fine.

Actually the spec says "e.g. module 0.1 mm: radius = module*teeth/2" — "use one tooth size (module) per mesh, e.g. 0.1". The module is flexible per mesh. Use 0.2 for realism at 1 unit=1mm? Actual 6497: center wheel diameter ~20mm → module 0.25. Using 0.2 keeps everything compact. OK.

Layout: place center wheel at origin (0,0). Fourth wheel along +x axis? Actual 6497 has a linear layout. Place axes along one line for simplicity: center at origin, third at x = -9? Let's place along x-axis: center (0,0), fourth at distance 8.5... wait, center drives third, third drives fourth, fourth drives escape. Actual 6497: center, then fourth directly below? Actually it's center wheel → third wheel → fourth wheel → escape wheel arranged in an arc. Just chain along x with small angles for visual interest. Simplest: all axes on x-axis: center (0,0), third at x = -(8+1.0) = -9, fourth at x = -9 - (7.5+1.0) = -17.5, escape at x = -17.5 - (8+0.8) = -26.3. Barrel at +x: x = 8.4 (mesh with center pinion). Then balance is elsewhere, maybe at (0, 12). Pallet fork between escape and balance.

Hmm, the camera needs to frame the whole thing. Total width ~35mm. OK.

Placement of pallet fork: escape at (-26.3, 0), balance at say (-26.3, -14)? Pallet fork pivot between them. Actually fork is between escape wheel and balance. Place escape at E, balance at B; pallet pivot at 0.6 of distance from escape... Simplify: escape (-26.3, 0), pallet pivot at (-26.3, -8), balance at (-26.3, -16). Fork is a lever shape pointing toward escape wheel.

Gear geometry function: build a toothed shape. Simple approach: for each tooth, add trapezoidal teeth to a root radius. Use a shape with line segments. Extrude with small bevel? Keep bevel off or thin. Add spokes: instead of shape holes, compose wheels from a gear-ring extrude + hub cylinder + spoke boxes. Simpler: gear shape with inner hole (circle path hole), then add 4 crossing boxes (spokes) and hub as separate meshes, but "at least 40 individual meshes" helps anyway. But rotation: make each wheel a Group containing gear-ring mesh, spokes, hub. userData on the group: {teeth, pinion, radius, pinionRadius}. Parts array contains meshes with names — each named mesh.

Tooth shape function:

function gearShape(teeth, rPitch, toothH): outer radius = rPitch + toothH*0.5? Standard: addendum ~ module. toothH = module = 0.2. rOut = r + m*0.5? For meshing with a pinion: center distance = r1 + r2 where r are pitch radii; teeth interleave. Make teeth from root radius (r - m*0.6) to tip (r + m*0.4). Angular tooth width: half a tooth pitch.

Implementation: shape.moveTo... loop i over teeth: angle a = i*2π/T; pitch p=2π/T. Points: root before tooth, tip start, tip end, root after. Use straight lines — good enough for simplified. Add slight taper for tooth appearance.

function makeGear(teeth, rPitch, module, thickness, holeR): build shape, ExtrudeGeometry with {depth: thickness, bevelEnabled:false}, rotate so it's flat (extrude is z; rotateX(-PI/2)) and center.

Pinion: fewer leaves, makeGear with leaves, pointy teeth.

Escape wheel: 15 teeth, special club-tooth shape — use simplified slanted teeth. Just makeGear with fewer teeth, maybe slanted teeth. Keep simple: use a custom escape shape with 15 sharp forward-leaning teeth. Could make a variant with asymmetric teeth. Write makeEscapeShape: each tooth: from root, sharp forward lean, flat tip, back to root. Good enough.

Hairspring: flat spiral — THREE.TubeGeometry? Use a curve: sample spiral points, CatmullRomCurve3, TubeGeometry with small radius, or Line. Use a thin ribbon: create spiral as a flat ribbon via Shape? Simpler: TubeGeometry along the spiral, radius 0.05, bluish metal material. "Breathing" — scale spiral group with balance? Hairspring breathing: coil tighter/looser. Attach the hairspring as a spiral geometry and slightly scale radially with balance angle to simulate breathing: hairspring.scale.set(1+0.05*sin..., 1, 1+...). Good enough.

Balance wheel: torus rim + 2 spoke bars + hub + timing screws (small cylinders on rim). Balance staff, roller with impulse pin.

Pallet fork: lever (box), two pallet jewels (small red boxes), fork horns, guard pin. Group rotates around pallet arbor.

Motion works: cannon pinion on the center arbor (above the center wheel), minute wheel, hour wheel, hour hand. Add hour/minute hands on top of center: minute hand on cannon pinion, hour hand on hour wheel tube. Second hand on fourth wheel arbor.

Barrel: drum cylinder with gear teeth around it? Barrel has internal... actually: barrel teeth are external, driving center pinion. Mainspring: spiral tube inside barrel, visible from top? Barrel is typically covered (no lid in display?) Keep barrel as open drum: cylinder wall (open-ended) + bottom, with mainspring spiral visible inside. Barrel teeth at the bottom edge of the drum.

Ratchet wheel above barrel (crown wheel), click, crown, stem, setting lever.

Main plate: large cylinder or rounded plate with holes — use CylinderGeometry (rhodium disc), r ~ 24, thickness 1.5, perlage texture on top face. Bridges: extruded shapes with Geneva stripe texture. Keep simple: a few extruded rounded shapes on top (train bridge, balance cock, barrel bridge) with bevel (extrude bevel for chamfer). Engraving text texture on top face of balance cock — apply canvas texture with text as map on bridge material.

Jewels: 17, red transmissive small cylinders, placed at pivots (top of each wheel/pinion: barrel? jewels: center, third, fourth, escape, pallet, balance x2, plus on bridges). Place jewel_1..17 at plausible pivot positions; each with gold chaton (torus or ring).

Screws: blue slotted heads: cylinder + slot box (or use a box across). ~8 screws.

Labels: sprites with canvas text. Positions near parts.

Timing: implement watch object with t, methods. Each frame, when not paused, step(min(delta,1/30)). Apply angles from state(): set rotations.

Rotation directions: given formulas: fourth is positive, third negative, escape -k*2π/30 monotonically decreasing. Just assign rotation.y = angle to each group.

Explode: explode(f) sets target? "Apply the view instantly (only E key and button animate)." So explode(f) sets current explode value instantly; E key animates a variable between 0 and 1 over time in the render loop. Store target and current in an `explodeAmt`; explode(f) sets both instantly. Each frame, position of each part = base + dir * amt * factor. Save per part: userData.basePos (Vector3) and userData.explodeDir. Rotating wheel groups are children of static-position groups, so apply explode to the group positions.

Structure: for each axis, a `stationGroup` positioned at (x, z); inside, wheel group (rotates y), pinion group, hand, jewel, etc. Explode: move stationGroup outward + some parts vertically? "Each part moves away from center along its own direction" — direction = normalized(x,z) horizontally + maybe a little y. Compute dir per part.

Simplest registry: list `explodables: {obj, base: Vector3, dir: Vector3}`. On update: obj.position = base + dir*amt*8 (units mm). Apply when amt changes (always OK to apply per frame, lightweight).

But wheel groups rotate around their own y — position change doesn't affect rotation. Good.

Materials:
- Env: RoomEnvironment via PMREMGenerator; scene.environment = envTex.
- Brass: color 0xd8b45a, metalness 1, roughness 0.35.
- Steel: 0xcfd4d8, metalness 1, roughness 0.25.
- Blued steel: 0x2244aa metalness 1 roughness 0.3.
- Jewel: MeshPhysicalMaterial color 0xcc1133, transmission 0.6, roughness 0.05, ior 1.76.
- Perlage canvas texture for plate top; Geneva stripes canvas for bridges.

Geneva stripes canvas: alternating diagonal bands with gradient. Perlage: overlapping circles with slight shading.

Engraved text: separate small plane on bridge with canvas texture text, or apply texture on bridge top — apply map on extrude material with UVs... ExtrudeGeometry UVs are in world-ish coordinates for caps; can map a canvas texture containing the text? Simpler: thin plane on top face with transparent canvas texture containing engraved text. Do that: label plane on top of bridge "UNITAS 6497 17 JEWELS SWISS MADE".

Lighting: directional key light with shadows, fill, rim, dark background 0x0a0a0c. ACESFilmicToneMapping, shadowMap PCFSoft.

Camera: above-forward, e.g. position (0, 30, 28) looking at center of movement (~(-12,0,-4)). OrbitControls target set accordingly. Movement extent x is +8.4 (barrel) to -26 (escape), z is -16 (balance). Center of interest ≈ (-9, 0, -5). Set controls target there, camera at (-9+? ...). Actually "frames the movement from above-forward". Camera position (-9, 34, 26)? distance ~ 40 for 40mm object. fov 45. OK.

Labels: sprites with canvas text: "mainspring barrel", "center wheel", "third wheel", "fourth wheel", "escape wheel", "pallet fork", "balance wheel", "hairspring", "crown", "ratchet wheel", "setting lever", "hour wheel", "minute wheel", "click", "balance cock". Make a helper makeLabel(text, pos).

Bokeh: skip (would be nice). Avoid postprocessing complexity. Maybe include? Risk of errors; skip.

Keys: P to toggle pause? Spec: paused boolean; expose via __watch. Also add key 'p' for pause. E for explode. Button in DOM.

__watch.parts: array of named meshes. Collect with helper registerPart(name, mesh) that pushes.

Count meshes: 40+. Let's count: plate 1, bridges ~4, barrel drum 1 + barrel bottom 1 + barrel gear 1 + mainspring 1 + arbor 1, ratchet 1, click 1, crown 1, stem 1, setting lever 1, center wheel ring + hub + spokes (2) + pinion 1 + cannon pinion 1 + minute hand + second hand? Second hand on fourth. Hands: hour, minute, second = 3. Third wheel ring + pinion, fourth wheel ring + pinion, escape wheel + pinion: ~3 each. Pallet fork ~5 (lever, 2 pallets, fork body). Balance: rim, spokes, hub, staff, roller, impulse pin, hairspring, balance cock, stud, 4 screws. Jewels 17 + chatons 17 (chatons also count as meshes, fine). Screws ~10. Sprites not counted. Total > 70. Good.

Tooth shape details:

function gearShapePoints(teeth, rPitch, m):
  const rOut = rPitch + m * 0.45; rRoot = rPitch - m * 0.55;
  shape: for each i:
    a0 = i*p; p=2π/T
    angular widths: tooth tip half-width = p*0.15, root gap half = p*0.22, flank...
  Points (angle, radius):
    (a0 - p*0.5, rRoot) -> (a0 - p*0.20, rRoot) -> (a0 - p*0.10, rOut) -> (a0 + p*0.10, rOut) -> (a0 + p*0.20, rRoot) -> next...
  Start: shape.moveTo at first root point then lineTo all.

Escape wheel shape: 15 teeth, asymmetric: root point, then sharp lean: (a0 - p*0.45, rRoot), (a0, rOut) tip forward, (a0 + p*0.05, rOut*0.98)? Simple: triangle-ish teeth: moveTo (a0-p*0.5, rRoot), lineTo(a0-p*0.1, rRoot), lineTo(a0+p*0.05, rOut), lineTo(a0+p*0.15, rRoot)... Let's do: for each tooth: lineTo(a, rRoot) [a = i*p - p*0.4], lineTo(a + p*0.35, rOut) (impulse face rising), lineTo(a + p*0.42, rOut)? Club tooth: tip face. Simple sharp: lineTo(root), lineTo(tip), small drop, lineTo(root of next). Implementation: pts per tooth: (a1=i*p, rRoot), (a1+0.15p, rOut), (a1+0.30p, rOut*0.92), (a1+0.35p, rRoot)? Whatever — visually pointed.

Center holes: shape.holes.push(circle path r=holeR). ExtrudeGeometry with steps 1, depth thickness. Rotate -π/2 on x to lay flat, then translate y by -thickness/2.

Wheel construction:

function makeWheel(name, teeth, rPitch, m, thickness, opts): group with ring mesh (gear extrude with big inner hole radius rRoot*0.85?), spokes as boxes, hub cylinder, arbor? Pinion separate.

Actually gear shape hole radius should be ~ (rRoot - rimWidth). Rim width ~ max(0.4, m*2). For small escape wheel (r=1.5), hole is tiny; spokes: use 4-5 crossing boxes. Spokes as boxes from hub to rim: width 0.5, length ~ rRoot-holeR, positioned at radius mid, rotated per angle.

Pinion: small gear extrude, teeth = leaves, maybe pointy; use gearShape with larger tooth fraction.

userData on wheel group: {teeth, pinion, radius, pinionRadius} — spec: "each wheel of the going train stores its data in userData". Set on group (Object3D) — OK, Object3D has userData.

state() formulas:

const k = Math.floor(5*t); tau = k/5;
balance = 1.2π sin(2π*2.5 t)
pallet = 0.2*(k%2===0?1:-1)
escape = -k*2π/30
fourth = 2π*tau/60
third = -fourth * (fourth.pinion=10)/third.teeth(75)
center = 2π*tau/3600
barrel = -center * center.pinion(12)/barrel.teeth(72)
second=fourth, minute=center, hour=minute/12.

Apply: fourthGroup.rotation.y = state.fourth; third = negative; etc. Escape -; balance = balance; pallet fork rotation.y = pallet.

Hands: second hand child of fourth arbor, minute hand child of center group (cannon pinion), hour hand child of hour wheel.

Motion works: minute wheel meshes with center wheel? Actual motion works: cannon pinion on center staff drives minute wheel, which drives hour wheel (12:1 with 2:1 reduction via minute wheel). Placement: cannon pinion radius small at center; minute wheel offset; hour wheel coaxial with center above. Place minute wheel at x = +? offset from center, radius... hour wheel teeth = 2x minute... hour wheel rotates at minute/12. Just place visually: hour wheel as ring around center arbor, slightly higher; minute wheel small gear meshing with cannon pinion. Rotation: hour hand rotation = hour angle; minute hand = center angle; minute wheel rotation = some ratio — compute minuteWheel = -center * (cannonTeeth/minuteTeeth), cannon 12? Actual ratio: minute wheel teeth / cannon pinion... hour wheel (teeth H) driven by minute pinion (teeth h), H/h = 12 with minute wheel = cannon speed? Standard: cannon pinion (on center, rotates at 1 rev/hour) meshes with minute wheel; minute wheel same arbor has small pinion meshing with hour wheel; hour wheel rotates at 1 rev/12h. If minute wheel meshes cannon(12) -> minute wheel(36): minute wheel rotates -1/3 rev/hour. Minute pinion(10) -> hour wheel(120): hour wheel = -(-1/3)*(10/120)= +1/36? Hmm, needs 1/12. Whatever — use teeth that give 1/12: cannon 12, minute wheel 36 (ratio 1/3), minute pinion 12, hour wheel 36 -> hour = 1/3*12/36 = 1/9. Not 1/12. Use cannon 12, minute wheel 48 (1/4), minute pinion 12, hour wheel 48 -> 1/4 * 1/4 = 1/16. Solve (c/mw)*(mp/hw)=1/12: cannon 10, mw 30 (1/3), mp 10, hw 40 (1/4) -> 1/12.

Geometry: module 0.1 for motion works: cannon pinion r=0.5, minute wheel r=1.5, distance 2.0. Minute pinion r=0.5, hour wheel r=2.0, distance 2.5. Hour wheel around center: hour wheel center = center axis; minute wheel is between them at 2.0 from center. Minute pinion on minute wheel arbor must mesh with hour wheel at distance 2.5 from center axis: |2.0 - 0| ... minute wheel at distance 2.0 from center; hour wheel r 2.0 centered on center axis; distance from minute wheel arbor to hour wheel pitch circle: need 2.5 - place minute wheel at 2.5? But cannon(0.5) meshing with minute wheel(1.5) needs 2.0. Contradiction unless gears overlap... In real movements the wheel planes differ so geometry can be flexible. Place minute wheel at 2.0, visually cheat. OK.

Positioning summary (x, z), y levels:
Plate top at y=0. Plate: cylinder r=26? extent: barrel at x=8.4 r 7.2 → extends to 15.6; escape at -26.3 r 1.5 → -27.8. Balance at z=-16, r~4.5 → -20.5. Plate r=28 centered at (-9,-6)? Plate center maybe (-9, -6). Plate cylinder radius 28 → covers x -37..19, z -34..22. OK. Plate thickness 1.2, top face at y=0 (so center y=-0.6).

Levels (y): wheels at y=0.6 (above plate), barrel bottom... Let's define:
- Plate top y=0.
- Barrel drum: center x=8.4, z=0, drum radius 6.5, from y=0.3 to 3.5, with gear ring at y=0.8? Barrel teeth mesh with center pinion (center pinion at y=0.8 level?). Let's place train wheels: center/third/fourth wheel at y=1.0 (mid-level), pinions straddle levels. For visual meshing, wheel gear plane needs to match next pinion plane. Standard simplification: all gears at same y? Then pinions and wheels overlap visually. Real movement stacks. Let's do: barrel gear at y=1.0 (r7.2), center pinion (12 leaves, r1.2) at y=1.0 mesh. Center wheel (r8) at y=2.0. Third pinion (r1.0) at y=2.0. Third wheel at y=1.0. Fourth pinion at y=1.0? Wait chain: center wheel(2.0) -> third pinion(2.0); third wheel(?) -> fourth pinion(same level); fourth wheel -> escape pinion (same level). Level alternation: center wheel L2 (y=2.0), third pinion L2, third wheel L1 (y=1.0), fourth pinion L1, fourth wheel L2? But fourth wheel drives escape pinion: fourth wheel L2, escape pinion L2, escape wheel L1. Hmm escape wheel is often lower. And balance is top.

Simplify: wheel rings: center y=1.2, third y=2.2, fourth y=1.2, escape y=2.2. Pinions: center pinion y=1.2 (mesh with barrel gear y=1.2), third pinion y=2.2 (mesh with center wheel y=2.2? but center wheel is 1.2). Redo: barrel gear y=1.2; center pinion y=1.2; center wheel y=2.2; third pinion y=2.2; third wheel y=1.2; fourth pinion y=1.2; fourth wheel y=2.2; escape pinion y=2.2; escape wheel y=1.2. Good, alternating stack.

Second hand on fourth arbor top y~3.2. Cannon pinion at center y=3.0, minute wheel y=3.0, hour wheel y=3.4; minute hand y=3.8, hour hand y=3.55? Hour hand above hour wheel: y=3.6; minute hand above at 3.9. OK.

Balance at (-26.3, -16)? Escape at (-26.3, 0). Pallet pivot at (-26.3, -6.5), balance staff at (-26.3, -14). Balance r=4.5 → reaches z=-18.5. Pallet fork length ~6, from pivot to escape wheel center 6.5: fork tip near escape teeth. Good.

Ratchet wheel on barrel top y=3.8, click next to it. Crown & stem: at barrel edge? Crown at +x beyond barrel: x=8.4+? Stem along x from barrel: crown at x=20, y=2. Setting lever near barrel.

Balance cock: shape above balance, y=5. Balance wheel at y=4.5, hairspring at y=3.6? Order: balance staff through cock; balance wheel top y=4.2, hairspring below at y=3.4, cock above at y=5.0 with stud.

Bridges: train bridge covering center/third/fourth, y=3.2; barrel bridge y=4.2 (above ratchet? ratchet usually on barrel bridge — put ratchet at y=4.4 above barrel bridge). Hmm, keep loose.

Explode direction: horizontal from plate center + per-part y offset. Compute dir = normalize(pos - plateCenter), and for parts near center give some y. Add per-explodable dir override.

Rotation groups: rotate `spin` group per station around y. Structure:

function station(x,z): a group at (x,0,z), added to movement group, registered as explodable with dir computed.
Inside station: `spin` group (rotates). Wheel meshes added to spin.

But third rotation = -fourth*10/75 etc., applied to each spin group: spinCenter.rotation.y = centerAngle, etc.

Barrel drum rotates with barrel angle. Ratchet wheel rotates with barrel too (or ratchet only when winding — for display, rotate with barrel).

Hands: minute hand child of centerSpin (cannon), second hand child of fourthSpin, hour hand child of hourSpin.

Balance oscillation: rotation.y = balanceAngle. Pallet: rotation.y = palletAngle.

Explodable registration: push {obj, base: obj.position.clone(), dir}. For each part mesh that should separate in explode? Spec: "each part moves away from center" — moving station groups is acceptable, plus some individual parts (bridges move up, crown moves out). Register stations, bridges, crown, etc. with dir vectors; some with strong y.

Now code structure:

Imports: THREE, OrbitControls, RoomEnvironment.

Types: minimal typing for strict. Use `any` where needed... strict allows any.

Textures:
- makePerlageTexture(): 512 canvas, fill rhodium base, draw grid of overlapping circles with radial gradients.
- makeGenevaTexture(): 512 canvas, diagonal stripes with brightness varying gradient + subtle lines.
- makeTextTexture(text): transparent canvas with dark engraved text.

Materials:
- brass, steel, bluedSteel, darkSteel, jewel, gold, plateRhodium (map perlage), bridgeRhodium or gilded with geneva map, glass? none.

Envmap: scene.environment = pmrem.fromScene(new RoomEnvironment()).texture. RoomEnvironment constructor doesn't take arg in new version (old took renderer? in r150+ RoomEnvironment()). Use `new RoomEnvironment()`. OK.

Renderer: antialias, setPixelRatio, shadowMap enabled PCFSoft, ACESFilmic, outputColorSpace default sRGB.

Lights: key DirectionalLight (2.5) pos (20,40,10) castShadow, shadow camera size ~40, mapSize 2048; fill (0.6) from opposite; rim (1.2) from behind; ambient/hemisphere low.

Camera: fov 40, position target + offset. target (-9, 2, -6). Camera position (-9+6, 32, -6+26)? Compute: dir normalize (0.25, 0.8, 0.55)*45 → camera ≈ (2.3, 38, 18.8)+target. Just set camera.position.set(-2, 34, 20) with target (-9,2,-6). Distance ~ sqrt(49+1024+676)≈41. Good for 45mm wide object at fov40? Visible height at 41 with fov40 ≈ 2*41*tan20 ≈ 30. Width larger with aspect. Movement ~45 wide in x. Hmm, maybe frame tighter on escapement+center? Spec: frame the movement from above-forward. Move camera farther: (0, 46, 26) target (-9,0,-6): distance sqrt(81+2116+1024)= ~57, visible ~41 vertically. OK, use that; user can zoom with OrbitControls.

Labels: sprite canvas text, scale ~ (6,1.5). Add at y ~6 above each part.

DOM: button "Explode (E)" top-left; hint text.

Explode animation: targetExplode; in loop: explodeAmt moves toward target at rate 1/1.5s. E toggles target. explode(f) sets explodeAmt = target = f and clamps.

Update positions each frame based on explodeAmt: for each explodable: obj.position.copy(base).addScaledVector(dir, explodeAmt * spread). spread per entry maybe 1.

Pause key 'p' too.

__watch object:
```
const watch = {
  t: 0, paused: false,
  reset(){ this.t=0; ... apply angles 0 },
  step(dt){ this.t += dt; },
  state(){ ... },
  explode(f){...},
  parts
};
(window as any).__watch = watch;
```

state returns object with t and angles. Use module-level constant refs to wheel data.

Compute angles:

function state(t){
 const k = Math.floor(5*t); const tau = k/5;
 const fourth = 2*Math.PI*tau/60;
 ...
 return {t, balance, pallet, escape, fourth, third, center, barrel, second:fourth, minute:center, hour:center/12};
}

Note: state() no arg uses this.t.

Apply in loop: const s = watch.state(); set rotations.

Also "reset(): set time t to 0 and all angles to 0" — angles computed from t anyway.

Now wheel data:

const M = 0.2; // module
barrel: teeth 72, r = 7.2
center: teeth 80 r8, pinion 12 r1.2
third: 75 r7.5, pinion 10 r1.0
fourth: 80 r8, pinion 10 r1.0
escape: teeth 15 r1.5, pinion 8 r0.8

Check ratios: (80/12)*(75/10) = 6.667*7.5=50. Not 60! Requirement: (center.teeth / third.pinion) * (third.teeth / fourth.pinion) = 60. But the example gives center 80/12, third 75/10, fourth 80/10: (80/10)*(75/10)=60. Note: third.pinion=10, fourth.pinion=10. Wait, center wheel drives third pinion: center.teeth/third.pinion = 80/10 = 8; third.teeth/fourth.pinion = 75/10=7.5; product 60. ✓. And fourth.teeth/escape.pinion = 80/8 = 10 ✓. But then the state() formula uses third = -fourth * fourth.pinion / third.teeth — consistent: fourth rotates 1/min, third = fourth * (fourth.pinion=10)/(third.teeth=75)... hmm that gives 4th→3rd ratio inverse. third speed = fourth_speed * fourth.pinion/third.teeth? Going train: fourth wheel (teeth 80) drives escape pinion (8): escape = fourth * 80/8 = 10/min. fourth = third * third.pinion(10)/fourth.teeth(80) → third = fourth * 80/10. Hmm but the spec formula says third = -fourth * fourth.pinion / third.teeth. fourth.pinion=10, third.teeth=75: third = -fourth*10/75. This treats fourth wheel driving... whatever — spec formula is law. So their train: third wheel meshes with fourth pinion: third_speed/fourth_speed = -fourth.pinion/third.teeth? Meshing: wheel A (teeth Ta) drives pinion B (leaves Lb): speedB = -speedA * Ta/Lb. So fourth = -third * third.teeth/fourth.pinion → third = -fourth * fourth.pinion/third.teeth. ✓ matches. So third wheel (75) drives fourth pinion (10): OK. center drives third pinion: third = -center * center.teeth/third.pinion → center = -third * third.pinion/center.teeth. But spec: center = +2π tau/3600 positive, third negative. Hmm the sign: center positive, third negative. If third = -fourth*..., then fourth positive → third negative ✓, and center is positive?? center = third-driven would be positive ✓ (since third negative, center = -third*... positive). But spec says center = 2π tau/3600 — positive, consistent with third negative and center = -third*(10/80)? 3rd speed magnitude: fourth*(10/75); center magnitude = third_mag*(10/80). Ratio total: (80/10)*(75/10)=60 ✓. center = 2π tau/3600 = fourth/60 ✓. Great.

barrel = -center * center.pinion(12)/barrel.teeth(72) → negative, barrel drives center pinion... barrel gear drives center pinion: center = -barrel * barrel.teeth/center.pinion → barrel = -center*12/72 ✓.

Signs for rotation assignment: spinFourth.rotation.y = s.fourth; spinThird = s.third; spinCenter = s.center; spinBarrel = s.barrel; spinEscape = s.escape.

Escape angle: -k*2π/30, escape wheel has 15 teeth → half a tooth = 12°=2π/30 ✓.

Now positions:
centerSt at (0,0) [x,z]. thirdSt at x = -(8+1.0) = -9. fourthSt: -(9+7.5+1.0) = -17.5. escapeSt: -(17.5+8+0.8) = -26.3. barrelSt: +(8+1.2)=9.2? Barrel r7.2 + center pinion 1.2 = 8.4 → barrelSt x=8.4. ✓ (Barrel gear pitch r7.2 meshes with center pinion r1.2.)

Balance: escapeSt + z? Place balance at (-26.3, -13), pallet at (-26.3, -6.2). Fork length: from pallet pivot to escape center = 6.2; fork arms reach toward escape wheel (r1.5), pallet jewels engage teeth at ~1.5-2 from escape center → pallet jewels ~4.5 from fork pivot. OK design: fork total length ~7.

Crown/stem: along +x at z=0: stem from barrel edge x=9.2+? Crown at x=19, y=2. Setting lever near barrel.

Motion works near center: minute wheel at (2.0, 0)?? Barrel is at (8.4,0) r7.2 extends to x=1.2 — collision at (2,0) at upper level? Minute wheel y=3.0 above barrel gear y=1.2 — different levels, visually OK. Actually place minute wheel at (0, 2.0) +z to avoid.

Jewel placement: pivot on top of each bridge: barrel? 17 jewels: place at: center pivot (top and bottom = 2?), simpler: jewel_i at pivot of each: center(2), third(2), fourth(2), escape(2), pallet(2), balance(2) = 12, plus barrel arbors(2)=14, plus crown wheel(1), minute wheel(2), hour wheel(1) = 17. Position at plausible spots with gold chaton rings.

Simplify: helper addJewel(i, x,y,z, parent) creates red cylinder r0.35 h0.25 + gold torus around.

Screws: helper makeScrew(): blued cylinder r0.5 h0.3 + slot (dark thin box). Place ~10 on bridges/plate.

Geneva stripes on bridge: ExtrudeGeometry bridge shape, material array? Extrude with 1 material OK; texture mapping on cap uses x,y coords (in shape space) — set texture repeat/wrap. Bridge shape in x-z? Build bridge shape in x-y plane, extrude in z, then rotateX(-π/2) → top face UVs = original x,y. Set geneva texture wrap repeat, maybe repeat (0.15,0.15) depending on size. Good.

Bridge shapes:
- trainBridge: rounded elongated shape covering center/third/fourth: capsule-like from (2,?) to (-20,?) with width 5. Use Shape with absarc on both ends.
- barrelBridge: circle r8 at (9.2? actually barrel center 8.4), maybe overlapping plate edge.
- balanceCock: finger shape over balance: from a base near (-26.3, -20) to center of balance, with hole. Simplified: rounded rectangle + circle boss.
- escapeBridge? Skip; small cock for pallet maybe.

Engraving text plane on train bridge top.

Mainspring: spiral TubeGeometry inside barrel: r from 1.5 to 5.5, 5 turns, tube radius 0.12, y ~ 1.8 inside drum (drum open top? drum walls: open-ended cylinder, plus bottom disc). Barrel gear ring at bottom y=1.0, teeth radius 7.2, drum r 6.6.

Ratchet wheel above barrel bridge? Place at y=4.6 with double-sided gear shape (use gearShape teeth 36, r 4.5) + click (small steel piece). Crown wheel too? Skip crown wheel, include setting lever.

OK. Time to write code. Be mindful of strict TS: type everything or use any liberally. `(window as any)` OK.

Sprite labels: canvas 256x64, text, texture, SpriteMaterial {map, transparent, depthTest false}. scale.set(8,2,1).

Bokeh: skip.

Resize handler.

Let me write the gear function:

```ts
function gearShapeGeometry(teeth:number, rPitch:number, m:number, thick:number, holeR:number, opts?:{pointy?:boolean; escape?:boolean}):THREE.ExtrudeGeometry {
  const shape = new THREE.Shape();
  const p = (Math.PI*2)/teeth;
  const rOut = rPitch + m*0.45, rRoot = rPitch - m*0.55;
  ...
}
```

For each tooth i, angle center a=i*p:
Standard tooth points:
  (a - 0.5p + 0.05p? ) let me define fractions of pitch: root arc from a-0.5p to a-0.22p; flank rising to tip a-0.10p..a+0.10p; flank falling to root a+0.22p. Build path: start at angle -0.5p with radius rRoot? Actually iterate: for each i: lineTo(a-0.22p, rRoot), lineTo(a-0.09p, rOut), lineTo(a+0.09p, rOut), lineTo(a+0.22p, rRoot). And start shape at first root point with moveTo. Between teeth, root arc approximated by straight lines — good enough for many teeth.

Pointy for pinion: tip width 0.03p, root 0.35p? Use fractions: flank start 0.30p, tip 0.05p.

Escape: per tooth: lineTo(a-0.45p, rRoot), lineTo(a+0.05p? ...). Club-tooth-ish: leading face steep: points: (a, rRoot) → (a+0.10p, rOut) → (a+0.28p, rOut)?? Direction: escape rotates negative. Visually OK: sharp forward-leaning tooth: (a-0.5p, rRoot), (a-0.05p, rOut), (a+0.1p, rOut*0.97), (a+0.2p, rRoot). Hmm let's do: moveTo start... loop with 4 lineTo per tooth.

Hole: `const hole = new THREE.Path(); hole.absarc(0,0,holeR,0,Math.PI*2,true); shape.holes.push(hole);`

Extrude settings: {depth: thick, bevelEnabled:false, steps:1, curveSegments: 6}. Then geometry.rotateX(-Math.PI/2)? Extrude in +z; after rotateX(-π/2), z→ -y? Let's do rotateX(Math.PI/2)... Let me think: rotateX(-π/2): point (x,y,z) → (x, z, -y). Extrude z∈[0,thick] becomes y∈[0,thick] ✓, shape y becomes -z. OK, then translate y by -thick/2 to center? Or leave base at y and position group at desired y.

Meshes castShadow/receiveShadow true.

Now makeWheel:

```ts
function makeWheel(opts:{name:string; teeth:number; rPitch:number; m:number; thick:number; hub?:boolean; spokes?:number; escape?:boolean; color?}):THREE.Group
```
Group with: ring mesh named name+'_ring'? but parts list needs unique names — required names include center_wheel etc. Let's name ring mesh as the required name (center_wheel) and other sub-parts get names too. Register all meshes into parts.

Actually simpler: register each mesh created via helper `reg(name, mesh)` and push to parts.

Wheel group contents: ring (gear extrude, hole r = rRoot*0.72, if rPitch>3 else solid small), spokes count = teeth>40?4:3, hub cylinder r= max(0.5, rPitch*0.12), arbor thin cylinder extending y ±2 (name name+'_arbor'? but 'arbor' is also the required name for barrel arbor — barrel's is 'arbor').

For escape wheel (r1.5): ring hole small; spokes 4 thin; OK.

Rotation groups per station: create `makeStation(name, x, z)` returning group; then `makeSpin(name)` inside.

Barrel: drum: CylinderGeometry(6.6,6.6,3.0, 48, 1, true) at y=2.0 (open), bottom disc cylinder r6.6 h0.2 at y=0.6; gear ring: gearShapeGeometry(72, 7.2, M, 0.5, 6.0) at y=1.0 — wait hole 6.0 with drum 6.6 ring — good, gear ring separate from drum? Actually integrated; combine: drum wall + bottom + gear ring at bottom. Mainspring spiral inside, arbor central cylinder r0.7 h4 named 'arbor'. Ratchet wheel on top of arbor y=3.6: gear 40 teeth r4.0 pointy? Ratchet is saw-tooth-ish; use pointy. Click: small box near ratchet.

Balance: rim torus radius 4.2 tube 0.35 at y=4.4; 2 crossing bars box(8.0? length 2*4.2) — box(8.4,0.3,0.6); hub cylinder; staff cylinder r0.25 y 3..6; roller: small cylinder below staff at y=3.6 with impulse pin (small cylinder r0.12) offset; timing screws: 4 small cylinders on rim outer, radial? just small cylinders vertical on rim top, 4.

Hairspring: spiral curve on x-z plane, inner r0.6 outer r2.8, 5 turns, y=3.4. TubeGeometry radius 0.06, blued material. Breathing: scale x/z slightly with balance: hs.scale.setScalar? breathing coil: scale = 1 + 0.04*sin(balance)/? Use balanceAngle: s = 1 + 0.05*(bal/(1.2π)); scale.set(s,1,s).

Balance cock: shape: from base near (-26.3,-21) rounded boss r2.5 at balance center, extruded 0.8 at y=5.0, stud: small cylinder near boss edge at y=4.6 attached to hairspring outer end. Text on balance cock? Spec says engraved text on bridge — put on train bridge.

Pallet fork group at pallet station (-26.3, -6.2), y=2.2 (escape wheel y=1.2? pallet should be at escape wheel level: escape wheel at y=1.2, pallet jewels also engage at y=1.2. But third wheel at y=1.2 same level and x=-9 — far from -26, OK. Set escape wheel y=1.2, pallet y=1.2.) Fork: lever box(0.5,0.3,5) along -z from pivot (toward balance at z=-13: pivot -6.2, balance -13, fork extends toward balance in -z direction length ~5, tail toward escape wheel with 2 arms at +z... actually pallet fork: pallets engage escape wheel (toward escape, +z here), fork horns toward balance (-z). Length pivot-to-escape 6.2; pallet arms spread ~2.2. Simplify: body: 2 arms: box from pivot to pallet positions (±1.4, z=+4.6?), escape center at z offset +6.2 from pivot. Pallet jewels at distance ~ sqrt? Pallets straddle escape wheel: entry pallet at angle... Simplified: boxes (0.4,0.25,4.4) rotated ±20° from pivot to (±1.5, z+5.2), red jewel box at tips, fork: 2 horns at -z end (small boxes ±0.35, z=-1.2) + lever arm box (0.5,0.25,2.4) z -1.2. Good enough.

Jewel positions: compute:
1: center pivot top on train bridge (0, 3.6, 0)
2: center lower under plate (0, -0.4, 0)? Visible? Skip lower; use:
1 center (0,3.55,0); 2 third (-9,3.55,0)... but train bridge top y≈3.4. Jewels slightly above bridge top: y=3.45.
Positions: 1 center (0,3.5,0), 2 third (-9,3.5,0), 3 fourth (-17.5,3.5,0), 4 escape (-26.3,3.5? escape bridge maybe lower... place on plate y=0.5? jewels on plate: OK (-26.3, 0.45, 0)? place on train bridge extension. Just place all train jewels on train bridge top.
5 pallet (−26.3, y 1.8?, z −6.2) on plate level with small bridge? Place at y=0.45.
6,7 balance upper/lower: (-26.3, 5.9, -13) on cock, (-26.3,-0.4,-13)? Lower skip: 6 balance top on cock (-26.3,5.45,-13), 7...
Let me list 17 loosely: center(1), third(2), fourth(3), escape(4), escape lower? use: barrel top arbor(5) (8.4,4.0,0), barrel lower skip... crown wheel jewel, minute wheel (0? at (0,3.4,2.0)... minute wheel at (0,0,2.0)? cannon pinion meshes: cannon r0.5 minute r1.5, center (0,?,2.0) distance 2.0 ✓. Hour wheel coaxial with center r2.0 y3.4 — but overlaps with minute wheel? minute wheel r1.5 at (0,2.0); hour wheel r2.0 at (0,0): gap 2.0 < 1.5+2.0 → overlap in plane, different y (minute y=3.0, hour y=3.4) — visually messy but OK, real hour wheel is annular. Make hour wheel a ring with hole r1.0 and minute pinion meshes its inner teeth? Too complex; keep simple.

Anyway place 17 jewels: 1-4 train, 5-6 pallet, 7-8 balance, 9-10 barrel, 11 ratchet? not real but OK (pivot positions), 12 minute wheel, 13 hour wheel, 14 cannon pinion, 15 crown/stem, 16 setting lever pivot, 17 click pivot. OK — "at pivots".

Screws ~10: on bridges and plate.

Now count mesh names to ensure 40+ unique: enumerate: plate, train_bridge, barrel_bridge, balance_cock, engraving_plane (not mesh? plane mesh, name 'bridge_engraving'), mainspring_barrel (drum), barrel_bottom, barrel_gear, mainspring, arbor, ratchet_wheel, click, crown, stem, setting_lever, center_wheel, center_pinion, third_wheel, third_pinion, fourth_wheel, fourth_pinion, escape_wheel, escape_pinion, cannon_pinion, minute_wheel, minute_pinion, hour_wheel, pallet_fork (lever mesh), pallet_stone_entry, pallet_stone_exit, fork_horn_l, fork_horn_r, balance_wheel (rim), balance_bar, balance_hub, balance_staff, roller, impulse_pin, balance_screw_1..4, hairspring, stud, jewel_1..17, chaton_1..17, screw_1..10, hands: hour_hand, minute_hand, second_hand. Total ≈ 3+1+5+12+3+5+4+1+1+17+17+10+3 ≈ 82.

Labels: barrel, center, third, fourth, escape, pallet, balance, hairspring?, crown, motion works. Keep ~8 labels.

Now let me write code. Careful about strict: type all or use any liberally. `(window as any)` OK.

Texture creation:

```ts
function canvasTexture(size:number, draw:(c:CanvasRenderingContext2D)=>void){
  const cv = document.createElement('canvas'); cv.width=cv.height=size;
  const c = cv.getContext('2d')!;
  draw(c);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}
```

Perlage: base '#b9bec4'; circles: for gx in grid step 26, offset row; radial gradient from brighter to darker stroke circle.

Geneva: diagonal bands: rotate context, draw vertical bands with horizontal gradient per band. Simpler: draw gradient stripes horizontally: for each i, band width 48, linear gradient within band from #d9c07a to #b89a52 to simulate gilded? Gilded with Geneva stripes. Draw as: fill base; then loop x, fill rectangle with gradient.

Text texture: 1024x256 transparent, font 'bold 60px Georgia, serif' — font from system is OK (no network). Draw text in dark color; use as map on plane with transparent:true.

Materials:

```
const brass = new THREE.MeshStandardMaterial({color:0xC9A24B, metalness:1, roughness:0.35});
const gilded = new THREE.MeshStandardMaterial({color:0xD4AF5A, metalness:1, roughness:0.4, map:genevaTex});
const steel = ... 0xD6DADf metalness 1 roughness 0.22
const blued = 0x2A4FA8 metalness 0.9 roughness 0.3
const rhodium plate = {color:0xC8CDD2, metalness:1, roughness:0.45, map:perlageTex}
const jewelMat = MeshPhysicalMaterial({color:0xD21C3C, metalness:0, roughness:0.08, transmission:0.5, thickness:0.5, ior:1.76, clearcoat:1})
```

Plate: CylinderGeometry(27,27,1.4,96). Perlage map only visible on top cap — CylinderGeometry has separate material groups: [side, top, bottom]. Pass material array [steel, plateTop, steel]. Top cap UVs are planar circle — good.

Plate position center (-9, -0.7, -5), r 27 covers x -36..18 (crown 19? crown extends past plate, OK), z -32..22, balance -13-4.2 OK.

Shadow: key light.

Camera framing: target (-11, 1, -5).

Controls: OrbitControls with damping.

Animation loop:

```
renderer.setAnimationLoop((time)=>{ ... })
```
Use clock delta.

Apply angles each frame from state.

Explode: explodables list; each frame after amt update:
```
for (const e of explodables){ e.obj.position.copy(e.base).addScaledVector(e.dir, amt); }
```
dir scaled to ~10-16 mm.

Parts near plate center have small dir; give each dir vector manually.

Bridge explode: move upward (0,1,0)*14? "Away from center along own direction" — bridges up. OK.

Now label sprite function.

Button:

```
const btn = document.createElement('button'); btn.textContent='Explode (E)'; ... document.body.appendChild(btn); btn.onclick=()=>{explodeTarget = explodeTarget>0.5?0:1;}
```

Also pause hint div.

__ready set after first render: flag inside loop.

state() typing: define interface WatchState.

Escape shape function separate:

```ts
function escapeGearGeometry(teeth=15, rPitch=1.5, m=0.2, thick=0.3, holeR=0.25){
  const shape=new THREE.Shape(); const p=2*Math.PI/teeth;
  const rOut=rPitch+m*0.5, rRoot=rPitch-m*0.9;
  for(let i=0;i<teeth;i++){
    const a=i*p;
    const pt=(ang:number,r:number)=>[Math.cos(ang)*r, Math.sin(ang)*r] as const;
    ...
  }
}
```

Note: shape in x-y; after rotateX(-π/2), shape's y maps to -z; rotation direction appears reversed but consistent for all wheels; teeth meshing approximately aligns if positions correct — perfect meshing phase not critical.

Actually to make teeth visually interleave at contact points, need angular phase alignment — skip, "simplified shapes" acceptable. But we can offset rotation slightly; ignore.

Let me write final code now. Aim for compact but complete. Let's write.

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
```

Scene setup... let me write it out.

Detail: `new RoomEnvironment()` — signature in r160: constructor(). ✓.

Extrude geometry: `new THREE.ExtrudeGeometry(shape, {depth, bevelEnabled:false, steps:1, curveSegments:4})`.

Bridge bevel: use bevelEnabled:true, bevelThickness:0.08, bevelSize:0.08, bevelSegments:2 for polished chamfer. OK.

Geneva texture on extrude: cap UV = shape coords; set repeat to 0.25 → texture repeat (0.25, 0.25) with wrap. Good.

Mainspring spiral:
```ts
const pts:THREE.Vector3[]=[];
for(let i=0;i<=240;i++){const a=i/240*Math.PI*2*5; const r=1.6+ (5.6-1.6)*(i/240); pts.push(new THREE.Vector3(Math.cos(a)*r,0,Math.sin(a)*r));}
const curve=new THREE.CatmullRomCurve3(pts);
new THREE.TubeGeometry(curve, 400, 0.14, 6, false)
```
Blued steel material. Position at barrel station y=1.6.

Hairspring similar: 5.5 turns, r 0.5..2.6, tube 0.05, y=3.35 relative to balance station.

Balance station is separate group at (-26.3, 0, -13).

Wait, earlier: balance at (-26.3, -13) (x,z). Pallet at (-26.3, -6.2). Escape at (-26.3, 0). Fork length: pivot to escape center = 6.2.

Spin groups: balanceSpin (rim etc), hairspring not spinning but scaling; actually hairspring outer end fixed to stud, inner to staff — breathing scale approx OK, maybe rotate slightly with balance: rotation.y = bal*0.15? Keep scale breathing only.

Crown: knurled cylinder: CylinderGeometry(2.2,2.2,1.6,24) rotated z→axis along x: rotation.z=π/2, at (19.5, 2, 0). Stem cylinder r0.5 length 8 along x from barrel to crown: (14.5,2,0) rotation.z=π/2. Setting lever: bent thin box near (8.4, 3.9, 4)?

Crown/stem y=2: barrel drum occupies r6.6 around (8.4,0): stem goes through drum? Stem should connect to winding mechanism — visually OK from barrel edge x=15 to 19. Stem center (17,2,0) length 6.

Ratchet: on top of barrel bridge y? Barrel bridge y=4.0 covers barrel (r8 disc at (8.4,0)), ratchet on top of it y=4.5, click y=4.5. Barrel bridge would cover mainspring view from top — but mainspring is inside drum, view through... top is covered by bridge. OK, realism.

But then jewels on barrel on top of bridge.

Train bridge shape: rounded blob covering x 2 to -20, z -3..3? Wheels at y≤2.4, bridge at y=3.2 thickness 0.8. Shape: capsule from (2.5,0) to (-19.5,0) radius 3.2, plus a lobe for escape (-26.3, 0) radius 2.2 connected? Escape is z 0, x -26.3; bridge capsule extension to x -24. Use rounded rectangle via Shape: absarc at both ends.

Capsule shape code:
```
function capsuleShape(x1,x2,r){ const s=new THREE.Shape();
 s.moveTo(x1, -r); s.lineTo(x2, -r); s.absarc(x2,0,r,-Math.PI/2,Math.PI/2,false); s.lineTo(x1, r); s.absarc(x1,0,r,Math.PI/2,Math.PI*1.5,false); return s;}
```
Shape coords in x (world x) and y (world z after rotateX(-π/2): shape y → -z? rotateX(-π/2) maps (x,y,z)→(x,z,-y): shape point (x,y,0) → (x,0,-y). So world z = -shapeY. Symmetric shapes fine. For asymmetric use z = -y sign. Make symmetric or account for sign.

Balance cock: shape around balance center, symmetric circle + tail: circle r2.6 at (0,0) + rectangle tail extending in shape y... balance station at z=-13; cock tail toward plate edge z=-20 → shape +y? world z=-13-tail → shapeY positive maps to negative z ✓ so tail at shape y 0..6, width 2.4. Plus boss circle. Build shape: absarc(0,0,2.8) full circle then union? Can't union in Shape; make cock as separate meshes: boss cylinder + tail box, both gilded. Simpler and robust. Cock "bridge" = cylinder(r2.8,h0.9) at y5.1 + box(2.4,0.9,5) at z offset +3 (world z -13+? tail toward -z: world z -16.5) y5.1. Good.

Train bridge extrude: build from capsuleShape(2.5? mind signs) — symmetric in y, fine: capsule x 2.5 to -20, r3.4; extrude depth 0.9, position y=3.1. Plus small arm to escape: separate box or second capsule from -20 to -25, r1.6, same y. Merge visually.

Barrel bridge: cylinder r8 at (8.4, 0) y=4.0 h0.9, gilded geneva.

Engagement plane on train bridge top y=3.1+0.9+0.02=4.02, rotation x -π/2, plane 10x2.

Screw helper:
```
function makeScrew(name:string, x:number,y:number,z:number,parent:THREE.Object3D){
 const g=new THREE.Group(); g.position.set(x,y,z);
 head cylinder r0.55 h0.3 blued; slot box(1.0,0.06,0.16) dark at top;
}
```
Two meshes each; only head registered.

Jewel helper:
```
function addJewel(n:number, x,y,z, parent){ chaton: torus? use cylinder ring: TorusGeometry(0.5,0.16) gold rotated flat; jewel cylinder r0.34 h0.22 red. }
```
Torus rotateX(π/2) to lay flat.

Positions in world; add to scene root movement group.

Movement root: `const movement = new THREE.Group(); scene.add(movement);` all in movement, coords as planned.

Explodables: stations: center(0,0,0), third(-9,0,0), fourth(-17.5,0,0), escape(-26.3,0,0), barrel(8.4,0,0), pallet(-26.3,0,-6.2), balance(-26.3,0,-13), plate(0? center (-9,-0.7,-5)) dir down, bridges dir up: train_bridge (dir (0,1,0)*?), barrel_bridge up, balance_cock up, crown/stem +x, ratchet up. Spread values: set magnitude of dir directly e.g. new THREE.Vector3(0,14,0).

But stations contain spin groups; moving station moves everything including jewels/hands — OK.

Crown/stem/setting lever/click/ratchet: ratchet is child of barrel station? Explode separately: keep ratchet as child of barrel station (moves with barrel), click too. Crown & stem separate top-level group dir (1,0,0)*10.

Balance screws children of balanceSpin.

Hands: minute hand child of center spin: box(0.5,0.1,11) offset z -4.5? hand shape: elongated box; blued. y=3.9. Hour hand shorter 7.5 y=3.6 on hourSpin. Second hand on fourthSpin: thin box length 13 y=3.0? Fourth arbor top; red? Steel blued.

But hour wheel ring r2.0 around center at y3.4; minute hand above y3.9 length 11 passes above OK.

Center wheel r8, third r7.5, fourth r8, at levels 1.2/2.2 — hands above.

Check train bridge (y3.1..4.0) vs cannon pinion top 3.0 and minute wheel y3.0 r1.5 at (0,2.0): bridge capsule r3.4 covers (0,±2) → minute wheel below bridge. Real movements: cannon pinion above bridge. Adjust: bridge at y=2.9..3.8? Then wheel jewels on top of bridge at y=3.85, screws too. Hands above bridge: minute wheel at y=3.95, hour wheel 4.25, cannon pinion 3.6..4.4. Center arbor extended. OK: train bridge y=2.9, h0.9 (top 3.8). Jewels y=3.85. Minute wheel y=4.0, minute pinion below it 3.7? Cannon pinion at center y=3.9 (r0.5 h0.8), meshes with minute wheel at (0,y4.0,2.0)? Level roughly equal: cannon y=4.0, minute wheel y=4.0, minute pinion (on minute arbor) y=4.35, hour wheel y=4.35 r2.0. Hour hand y=4.7, minute hand y=5.0. Balance cock y=5.1 — same region as hands but far x. OK.

Second hand: fourth wheel y=2.2? Fourth spin wheel level: fourth wheel y=2.2 (L2), arbor up to y=4.6, second hand y=4.6. OK, but barrel bridge y=4.0 at x 8.4 doesn't cover fourth.

Escape wheel y=1.2, pallet y=1.2, pallet jewels y=1.2. Balance: staff y 3..6, wheel y=4.4? Pallet fork at y1.2 but balance roller should be near pallet level... In real movement, balance is above, fork is angled; simplify: fork y=1.2, balance wheel y=4.4, hairspring y=3.3 — impulse interaction not literally touching; "simplified" acceptable? Spec emphasizes escapement working visibly: fork flips, wheel steps — geometry not need to physically touch. But better: put balance assembly lower: balance wheel y=2.6, hairspring 1.9? Balance cock then at y=3.4; but balance station x -26.3 z -13, no collision with hands (center at x0). Pallet fork y=1.2, roller at y=1.2? Roller on staff below balance wheel: staff y 0.8..4.0; roller y=1.6, impulse pin near fork fork. Balance wheel y=2.8, hairspring y=3.5, cock y=4.2. OK.

Balance screw count: 4 screws on rim.

OK. Also need "paused" toggled via key 'p' and maybe a button. Add.

Now let me write out the file. Note: `renderer.setAnimationLoop(cb)` cb(time) — use THREE.Clock.

Let me write the code fully.

Additional check — `(window as any).__watch.parts` array of Object3D with names ✓.

Label helper:

```ts
function makeLabel(text:string, x:number,y:number,z:number){
  const cv=document.createElement('canvas'); cv.width=512; cv.height=128;
  const c=cv.getContext('2d')!;
  c.font='bold 44px Arial'; c.textAlign='center'; c.textBaseline='middle';
  c.fillStyle='rgba(0,0,0,0.55)'; roundRect... simpler fillText with stroke.
  c.fillStyle='#fff'; c.fillText(text,256,64);
  const tex=new THREE.CanvasTexture(cv); tex.colorSpace=THREE.SRGBColorSpace;
  const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:tex, transparent:true, depthTest:false}));
  sp.scale.set(9,2.25,1); sp.position.set(x,y,z); movement.add(sp);
}
```
Sprite not in parts (only meshes registered).

OK, time to write final answer. Watch for TS strict pitfalls: getContext could be null → use `!`. Type OrbitControls OK.

Let me write:

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// ---------- renderer / scene ----------
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0b0b0d);

const camera = new THREE.PerspectiveCamera(40, innerWidth/innerHeight, 0.1, 500);
camera.position.set(-4, 40, 26);

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(-10, 1, -4);
controls.enableDamping = true;
...
```

Materials, textures, geometry helpers, then parts, then watch, then loop.

Geneva texture drawing:

```ts
const genevaTex = canvasTexture(1024, (c)=>{
  const g0 = c.createLinearGradient(0,0,1024,0);
  // draw diagonal bands
  c.save(); c.translate(512,512); c.rotate(-0.35); c.translate(-512,-512);
  const w=110;
  for(let x=-600;x<1700;x+=w){
    const g=c.createLinearGradient(x,0,x+w,0);
    g.addColorStop(0,'#e8cf8e'); g.addColorStop(0.5,'#c9a95e'); g.addColorStop(1,'#a8863f');
    c.fillStyle=g; c.fillRect(x,-600,w,2400);
    c.fillStyle='rgba(255,255,255,0.25)'; c.fillRect(x,-600,3,2400);
  }
  c.restore();
});
genevaTex.repeat.set(0.12,0.12);
```

Perlage:

```ts
const perlageTex = canvasTexture(1024,(c)=>{
  c.fillStyle='#b9bec6'; c.fillRect(0,0,1024,1024);
  for(let y=-20;y<1060;y+=34){ for(let x=-20;x<1060;x+=34){
    const ox = ((y/34)|0)%2? 17:0;
    const g=c.createRadialGradient(x+ox,y,4,x+ox,y,24);
    g.addColorStop(0,'rgba(255,255,255,0.5)'); g.addColorStop(0.7,'rgba(120,125,132,0.35)'); g.addColorStop(1,'rgba(150,155,160,0)');
    c.fillStyle=g; c.beginPath(); c.arc(x+ox,y,24,0,7); c.fill();
  }}
});
perlageTex.repeat.set(0.25,0.25);
```

Text texture:

```ts
const textTex = canvasTexture(2048, ...) // height 256? make canvasTexture use custom w/h
```
Write a separate makeTextTexture.

Now geometry helpers:

```ts
function gearGeometry(teeth:number, rPitch:number, m:number, thick:number, holeR:number, kind:'wheel'|'pinion'|'escape'='wheel'):THREE.BufferGeometry{
 const shape=new THREE.Shape();
 const p=Math.PI*2/teeth;
 let rOut=rPitch+m*0.45, rRoot=rPitch-m*0.55;
 const P=(a:number,r:number):[number,number]=>[Math.cos(a)*r,Math.sin(a)*r];
 if(kind==='pinion'){ rOut=rPitch+m*0.7; rRoot=rPitch-m*0.7; }
 if(kind==='escape'){ rOut=rPitch+m*0.6; rRoot=rPitch-m*1.0; }
 let started=false;
 const add=(a:number,r:number)=>{const [x,y]=P(a,r); if(!started){shape.moveTo(x,y);started=true;} else shape.lineTo(x,y);};
 for(let i=0;i<teeth;i++){
   const a=i*p;
   if(kind==='escape'){
     add(a-p*0.5,rRoot); add(a-p*0.42,rRoot); add(a-p*0.05,rOut); add(a+0.02*p,rOut*0.9); add(a+0.12*p,rRoot);
   } else if(kind==='pinion'){
     add(a-p*0.5,rRoot); add(a-p*0.18,rRoot); add(a-p*0.04,rOut); add(a+p*0.04,rOut); add(a+p*0.18,rRoot);
   } else {
     add(a-p*0.5,rRoot); add(a-p*0.24,rRoot); add(a-p*0.10,rOut); add(a+p*0.10,rOut); add(a+p*0.24,rRoot);
   }
 }
 if(holeR>0){ const h=new THREE.Path(); h.absarc(0,0,holeR,0,Math.PI*2,true); shape.holes.push(h);}
 const g=new THREE.ExtrudeGeometry(shape,{depth:thick,bevelEnabled:false,steps:1,curveSegments:6});
 g.rotateX(-Math.PI/2);
 g.translate(0,-thick/2,0);
 return g;
}
```

Wheel builder:

```ts
interface WheelData{teeth:number;pinion:number;radius:number;pinionRadius:number;}
function makeWheel(name:string, d:WheelData, opts:{y:number; thick?:number; spokes?:number; mat?:THREE.Material; kind?:...; solid?:boolean}):THREE.Group{
 const grp=new THREE.Group();
 const thick=opts.thick??0.35;
 const rRoot=d.radius-(d.radius*0.0)+0? ...
```
rRoot from module: store module in d? Pass module parameter: use M global = 0.2. rRoot = d.radius - M*0.55.

holeR = opts.solid?0: d.radius-M*1.6 (rim thickness ~1.05M? too thin; rim ~1.2: holeR = d.radius - M*0.55 - 1.1). For escape radius1.5: hole 1.5-0.11-1.1=0.29 OK.

Ring mesh name = name. Spokes: if not solid: count opts.spokes??4; box length from hubR to holeR+0.2: box(0.5, thick*0.9, len), place at middle radius, rotate i*π/count... box along x axis: geometry BoxGeometry(len, thick*0.85, 0.55), position (cosA*mid, 0, sinA*mid)? Rotation y = -A. Use: mesh.rotation.y = -angle? for box along x, place at (cos,0,sin)*mid, rotation.y = -angle maps +x to (cos, 0, sin)? rotation.y=θ rotates +x to (cosθ,0,-sinθ). So θ=-angle gives (cos, 0, sin) ✓.

Hub cylinder r = clamp(d.radius*0.18, 0.45, 1.2), h=thick+0.3, named name+'_hub'. Arbor cylinder r0.22 h=opts.arborLen??4 named name+'_arbor'? For barrel use 'arbor' separately. Give generic arbors names like name+'_staff'.

Return grp; set grp.userData = d (also include teeth etc).

Pinion: separate group? Or add pinion mesh directly to same spin group at different y — but explode/spin fine. Add pinion mesh to spin group at its y.

OK now assembling stations. Write code linearly, registering parts.

Registration helper:

```ts
const parts: THREE.Object3D[] = [];
function reg(name:string, o:THREE.Object3D):THREE.Object3D{ o.name=name; (o as THREE.Mesh).castShadow=true; (o as THREE.Mesh).receiveShadow=true; parts.push(o); return o; }
```

Shadows: sprites excluded (don't register).

Explodables:

```ts
const explodables:{obj:THREE.Object3D; base:THREE.Vector3; dir:THREE.Vector3}[]=[];
function explodable(obj:THREE.Object3D, dx:number,dy:number,dz:number){ explodables.push({obj, base:obj.position.clone(), dir:new THREE.Vector3(dx,dy,dz)}); }
```

Stations:

```ts
function station(name:string,x:number,z:number){ const g=new THREE.Group(); g.position.set(x,0,z); movement.add(g); g.name=name; return g;}
```
Note: stations are Groups not meshes; not pushed to parts (parts should be meshes ideally — "at least 40 separate meshes"; only register meshes).

Positions:
- stBarrel (8.4, 0)
- stCenter (0,0)
- stThird (-9,0)
- stFourth (-17.5,0)
- stEscape (-26.3,0)
- stPallet (-26.3,-6.2)
- stBalance (-26.3,-13)

Spin groups: spBarrel, spCenter, spThird, spFourth, spEscape, spPallet (fork), spBalance.

Barrel build (child of stBarrel):
- Barrel gear ring: gearGeometry(72,7.2,M,0.6,6.0,'wheel') brass? Barrel is usually steel; brass color steel-like: name 'barrel_gear', y=1.0? Earlier barrel gear at y1.2. Set barrel gear y=1.2, center pinion y=1.2.
- Drum wall: CylinderGeometry(6.6,6.6,2.8,64,1,true) steel double-sided, y=2.6 (0.6? bottom 1.2, top 4.0: center 2.6).
- Barrel bottom: CylinderGeometry(6.6,6.6,0.25,64) y=1.35, name 'barrel_bottom'... but 'mainspring_barrel' needs to exist: name the drum wall 'mainspring_barrel'.
- Mainspring spiral y=2.6 name 'mainspring'.
- Arbor: cylinder r0.8 h5 y=2.5 name 'arbor', child of spBarrel.
Ratchet and click children of stBarrel (not spinning, or rotating with barrel? Ratchet free-wheels; visually OK static): ratchet at y=4.3: gearGeometry(36,4.2,M,0.4,0.8,'pinion'? Ratchet is saw-tooth-ish; use 'pinion' pointy) name 'ratchet_wheel' brass. Click: box(2.2,0.35,0.8) at (4.8? relative) positioned to touch ratchet edge: relative position (4.9,4.35,-1.5)? Ratchet r 4.2+; click at (3.0? ) placed at angle... place click at (4.6, 4.35, -1.2) rotated; small pivot screw. Name 'click'.

Barrel bridge: cylinder r8.2 h0.9 at (8.4, 4.35?, 0)... but ratchet at 4.3 should be below bridge? Real: ratchet is on top of barrel bridge. Barrel bridge y=4.0 (3.55..4.45), ratchet y=4.75, click 4.75. Barrel drum top 4.0 — bridge covers. OK: barrelBridge at top-level (movement) at (8.4, 4.0, 0), cylinder, geneva gilded, name 'barrel_bridge', explodable dir up.

Ratchet at (8.4,4.8,0) with own spin? Static OK. Click next to it.

Jewel on barrel: (8.4, 4.5? ) top of bridge 4.45 → jewel y 4.5, chaton. 2 jewels for barrel: top (8.4,4.5,0)? but ratchet covers center. Place barrel jewels offset? Real barrel has no visible jewel (barrel arbor is in plate). Put barrel jewels at plate level: (8.4, 0.1, 3?)... simpler: jewel positions flexible. Place barrel jewels at (8.4,4.55,5.5)? Outside bridge r8.2... ratchet r4.2; put barrel jewels at (8.4+0? ,4.55, 6.2) at bridge edge? Looks weird. Alternative: barrel jewel at (5.0,4.55,0)? Inside bridge r8.2, away from ratchet r4.6: x offset 5.6? Ratchet tip ~4.2+0.14. Place at (5.9,4.55,0)? Distance 5.9>4.6 OK. Second barrel jewel at plate bottom (8.4,0.05,0)? Under drum — invisible; skip: use second one as "barrel arbor upper" at (8.4,4.55,-5.9)? Symmetric weird. Just distribute 17 jewels around and don't overthink:

1 center (0,3.85,0) [bridge top 3.8]
2 third (-9,3.85,0)
3 fourth (-17.5,3.85,0)
4 escape (-26.3,3.85,0)? Train bridge arm to escape: arm capsule x -20..-25.5 r1.6 — escape jewel at -26.3 outside arm; extend arm to -27 r1.8. OK, bridge top 3.8.
5 pallet (-26.3,0.5,-6.2) on plate with small bridge? Place small pallet bridge box at y? Plate top y=0: pallet pivot from plate... add small cock: cylinder r1.2 h0.6 at (-26.3,0.75,-6.2) steel name 'pallet_bridge'? not required but nice. Jewel on top y=1.1.
6 balance lower: (-26.3,0.5,-13) on plate.
7 balance upper: on cock y=4.75? Cock at 4.2: boss cylinder y=4.2 h0.8 top 4.6 → jewel y=4.7.
8 escape lower (plate) (-26.3,0.35,0)? Escape wheel y1.2 above; OK jewel on plate.
9 crown/stem pivot (15.5,2.0,0) on plate? Add small post. Place at (15.0,0.5,0).
10 setting lever pivot (8.4,0.5,5.0)? Plate.
11 minute wheel (0,4.15,2.0)? Minute wheel at y4.0; jewel on top of arbor y4.35.
12 hour wheel (0,4.6,0)? Hour wheel y4.35, jewel on center top y4.75? conflicts with minute hand. Place at (0,4.55,0).
13 cannon pinion (0,3.95,0)? Near center; OK.
14 ratchet (8.4,5.05,0)? Above ratchet — ratchet is on arbor; jewel not typical but OK.
15 click pivot (4.6? relative) world (8.4+4.6? ) set click at world (13.0? ) hmm, click relative to barrel center at (4.6,4.85,-1.6) → world (13.0,4.85,-1.6). Jewel there.
16 third lower (plate) (-9,0.35,0)
17 fourth lower (plate) (-17.5,0.35,0)

Good enough.

Screws: on plate at various places, on bridges: list of positions: (2.5,3.95,2.5)? Train bridge top y3.8: screw head y3.95. Positions: (2.0,3.95,0), (-4.5,3.95,2.6), (-14,3.95,2.8), (-21,3.95,0), barrel bridge (8.4±5, 4.5, ±...): (12.5,4.55,4.5),(4.3,4.55,-4.5), cock (-26.3,4.75,-16.5), plate screws: (0,0.2,10),(8.4,0.2,-9),(-24,0.2,8),(-32,0.2,-4)? Plate r27 center (-9,-5): points inside. Count 10.

Hands:
- Minute hand: child of spCenter: group with mesh box(0.55,0.08,10) offset z=-3.8 (toward 12 direction?), blued, y=5.0, name 'minute_hand'. Also tail.
- Hour hand: child of spHour: box(0.7,0.08,7) offset z=-2.6, y=4.7, 'hour_hand'.
- Second hand: child of spFourth: box(0.18,0.06,13) offset z=-5, y=4.6? Fourth arbor; name 'second_hand' reddish steel? Blue.

Wait center hands above bridge 3.8: minute wheel 4.0, cannon up to 4.4; minute hand 5.0 OK; hour hand on hourSpin (hour wheel y4.35): 4.7; but hour hand at 4.7 below minute hand 5.0 ✓. Minute hand length 10 from center reaches z -10..+2 — above third wheel (x-9)? Third at x=-9 z0; hand along z axis. OK.

Motion works group: minute wheel spin group at (0,?,2.0): mWheel group; minute pinion same axis; hour spin at center axis. Add spinHour to stCenter with rotation.y = hour angle... actually hour = center/12; but physically hour wheel driven via minute wheel; set spHour.rotation.y = s.hour directly (spec: hour(t)=minute/12).

But direction: hour hand should rotate same direction as minute (both positive) ✓.

Minute wheel rotation: mw.rotation.y = -s.center * (0.5/1.5) = -s.center/3. Visually good.

Motion parts: cannon_pinion (r0.5 gear pinion h1.0, y=4.1, child of spCenter), minute_wheel (gear 30 teeth r1.5 m0.1, y=4.0, at (0,4.0,2.0)), minute_pinion (r0.5, y=4.45 same axis), hour_wheel (ring gear 40 r2.0 m0.1 hole r1.0, y=4.45 child of spHour? spHour in stCenter). Module for motion works 0.1: radius=0.05*teeth: minute wheel 30→1.5 ✓ cannon 12 leaves? cannon pinion r0.5 with module 0.1 → 10 leaves. minute pinion 10 leaves r0.5, hour wheel 40 r2.0 ✓ ratio (10/30)*(10/40)=1/12 ✓.

Motion module separate Mm=0.1.

Balance build (stBalance):
- spBalance: rim TorusGeometry(4.2,0.4,12,64) rotateX(π/2) y=2.8 name 'balance_wheel'; bars: box(8.0,0.3,0.7) y2.8 name 'balance_bar'; hub cylinder r0.5 y2.8; staff cylinder r0.25 y0.6..4.4 center y2.5 h3.8 name 'balance_staff'; roller cylinder r0.7 h0.35 y1.35 name 'roller'; impulse pin cylinder r0.12 h0.5 at (0.5,1.35? z 0.5?) child of spBalance, positioned at (0.55,1.5,0) name 'impulse_pin'; 4 rim screws: cylinder r0.28 h0.35 at radius 4.2 on rim top? place at radius 4.2 vertical: (cos*4.2, 2.8+0.55? ) placed at rim outer top y3.15, angles 45,135,225,315, names balance_screw_i.
- Hairspring: spiral y=3.6, not in spin; scale breathing. Name 'hairspring'. Stud: small box at outer end (2.6,3.6,0)+? attached to cock: world child of stBalance at (2.6? ) place stud at hairspring outer end angle: end angle a=5.5*2π → position; just place at (2.6,3.75,0.3)? Compute endpoint from spiral generation and place stud there.
- Balance cock: boss cylinder r2.6 h0.8 at (-26.3, 4.3, -13) + tail box(2.2,0.8,4.5) at (-26.3,4.3,-16.8)? Tail from boss edge z -13-2.6 to -21: center z -16.9 length 4.6. Add small foot cylinder at end? OK. Name 'balance_cock' on boss. Explodable up.

Pallet fork (stPallet, spPallet y=1.2):
- Lever: box(0.5,0.3,3.2) center z=-1.9 (toward balance -z) name 'pallet_fork'
- Arms: two boxes (0.35,0.25,4.6) rotated ±0.28 rad around y, positioned so far ends reach (±1.55, 5.0)? Escape center at z +6.2 from pivot. Arm from pivot toward +z rotated: length 4.6, angle ±18°, tip at z 4.6cos18≈4.38, x ±1.42 — close to escape wheel rim (distance from escape center: sqrt(1.42² + (6.2-4.38)²)=~2.3 vs wheel r1.5+ ... close enough).
Arm position: place at angle: box along z; center at (sin(a)*2.3, 0, cos(a)*2.3), a=±0.32, rotation.y = a? rotation.y=θ rotates +z to (sinθ,0,cosθ)? rotate vector (0,0,1) by Ry(θ): (sinθ, 0, cosθ) ✓. So rotation.y=a, position (sin a *2.3,0,cos a*2.3).
- Pallet stones: red boxes (0.3,0.25,0.9) at arm tips: position (sin a*4.6, 0, cos a*4.6), rotation.y=a. Names pallet_stone_entry/exit, jewel material.
- Fork horns: two boxes (0.18,0.25,0.8) at (±0.35, 0, -3.4). Names fork_horn_left/right. Guard pin small cylinder.
- Fork slot near balance lever end.

Pallet pivot staff: cylinder r0.2 h1.2.

Rotation: spPallet.rotation.y = s.pallet.

Balance rotation: spBalance.rotation.y = s.balance. Hairspring scale: hs.scale.set(1+0.06*Math.sin(2π*2.5*t)? use s.balance/(1.2π)).

Escape/pallet interaction not touching exactly — accept.

Labels:
- 'mainspring barrel' (8.4, 7.5, 0)? Ratchet/bridge top 5; y=7 above.
- 'center wheel' (0,6.8,3)? near minute hand... place at (2,6.5,4).
- 'third wheel' (-9,6.5,3)
- 'fourth wheel' (-17.5,6.8,3)
- 'escape wheel' (-29,4,2)?
- 'pallet fork' (-29,3.5,-6.2)
- 'balance wheel' (-30,5.5,-13)
- 'hairspring' (-23,5.5,-13)?
- 'crown' (19.5,5,0)
- 'hour wheel' (-3,6, -3)?

OK.

Lights:
```
const key=new THREE.DirectionalLight(0xffffff,2.6); key.position.set(18,42,14); castShadow; shadow.mapSize 2048; camera range ±35; bias -0.0005; target (-9,0,-5).
const fill=new THREE.DirectionalLight(0xbfd0ff,0.7); position (-25,20,-20);
const rim=new THREE.DirectionalLight(0xffe0b0,1.4); position (-5,10,-40)?
const hemi = HemisphereLight(0x8899bb, 0x223, 0.35)? Keep small since env present.
```

Ground? None, dark background.

Plate receives shadows.

Loop:

```ts
const clock=new THREE.Clock();
let explodeTarget=0, explodeAmt=0, ready=false;
renderer.setAnimationLoop(()=>{
  const dt=Math.min(clock.getDelta(),0.1);
  if(!watch.paused) watch.step(Math.min(dt,1/30));
  // explode animation
  if(explodeAmt!==explodeTarget){ const d=dt/1.2; explodeAmt += Math.sign(explodeTarget-explodeAmt)*Math.min(d,Math.abs(explodeTarget-explodeAmt)); applyExplode(); }
  const s=watch.state();
  spBarrel.rotation.y=s.barrel; spCenter.rotation.y=s.center; spThird.rotation.y=s.third; spFourth.rotation.y=s.fourth; spEscape.rotation.y=s.escape; spPallet.rotation.y=s.pallet; spBalance.rotation.y=s.balance; spHour.rotation.y=s.hour;
  spinMW.rotation.y = -s.center/3;
  hairspring scale breathing;
  controls.update();
  renderer.render(scene,camera);
  if(!ready){ready=true;(window as any).__ready=true;}
});
```

applyExplode only on change and at init.

Explode(f):
```
explode(f:number){ f=Math.max(0,Math.min(1,f)); explodeTarget=f; explodeAmt=f; applyExplode(); }
```

watch.state:
```
state(){ const t=this.t; ... }
```
Watch type: define as object literal typed with any? Use:

```ts
const watch = {
  t: 0,
  paused: false,
  parts,
  reset(){ this.t=0; },
  step(dt:number){ this.t+=dt; },
  state(){ ... use this.t ... },
  explode(f:number){ ... }
};
(window as any).__watch = watch;
```
`this` typing inside object literal is OK in TS.

state():

```
const t=this.t; const k=Math.floor(5*t); const tau=k/5;
const fourth=2*Math.PI*tau/60;
const third=-fourth*(TRAIN.fourth.pinion/TRAIN.third.teeth);
const center=2*Math.PI*tau/3600;
const barrel=-center*(TRAIN.center.pinion/TRAIN.barrel.teeth);
return {t, balance:1.2*Math.PI*Math.sin(2*Math.PI*2.5*t), pallet:(k%2===0?1:-1)*0.2, escape:-k*2*Math.PI/30, fourth, third, center, barrel, second:fourth, minute:center, hour:center/12};
```

TRAIN data object.

Note: spec says formula uses third.pinion etc.: third = -fourth * fourth.pinion / third.teeth ✓.

Keys:
```
window.addEventListener('keydown',(e)=>{ if(e.key==='e'||e.key==='E'){explodeTarget = explodeTarget>0.5?0:1;} if(e.key==='p'||e.key==='P'){watch.paused=!watch.paused;} });
```

Button + hint div, style.

Resize:
```
window.addEventListener('resize',()=>{camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight);});
```

Now write the code, being careful all referenced variables exist.

Also add a ground plane? no.

Mesh count check — plenty.

Edge: TorusGeometry rotateX(π/2) to lay flat ✓.

Cylinder for jewels: CylinderGeometry(0.34,0.34,0.24,24). Chaton: TorusGeometry(0.5,0.15,10,24) rotateX(π/2) gold.

Screws: head CylinderGeometry(0.55,0.55,0.32,20) blued; slot BoxGeometry(1.05,0.08,0.18) nearly black steel at top y+0.14? Slot slightly above head top: head center y, slot y+0.13. Rotate slot randomly.

Geneva texture on cylinder (barrel bridge, cock boss): CylinderGeometry cap UVs are polar-ish; stripes OK.

Now let's write it all. Note: `movement` group; stations added to movement.

Escape station: spin spEscape: escape wheel gearGeometry(15,1.5,M,0.3,0.25,'escape') at y=1.2 steel; pinion gearGeometry(8,0.8,M,1.6?,0,'pinion')? Pinion length along y: extrude thick=1.6 at y=2.2 (meshing with fourth wheel y2.2? wait fourth wheel y2.2 drives escape pinion: escape pinion at y=2.2 ✓; escape wheel at y=1.2). Hmm earlier I set fourth wheel at L2 y=2.2 and escape wheel L1 y=1.2, escape pinion y=2.2 ✓. Third wheel y=1.2? Earlier: barrel gear y1.2, center pinion y1.2, center wheel y2.2, third pinion y2.2, third wheel y1.2, fourth pinion y1.2, fourth wheel y2.2, escape pinion y2.2, escape wheel y1.2. ✓

But pallet at y1.2 engages escape wheel y1.2 ✓.

Pinion geometry: gearGeometry(teeth, rPitch, M, len, 0, 'pinion') centered at y0; position y accordingly.

Center pinion: 12 leaves r1.2 len 2.0 at y1.2 (spans 0.2..2.2 touching center wheel 2.2 ✓). Third pinion 10 r1.0 at y2.2 len1.6. Fourth pinion 10 r1.0 y1.2. Escape pinion 8 r0.8 y2.2 len1.4.

Wheel rings: center 80 r8 thick0.3 y2.2 brass? Wheels usually gold/brass: center, third, fourth brass; escape steel; pinions steel; barrel gear steel.

Arbors: cylinders per wheel r0.22 y0.3 to 4.0: center arbor to 5.0 (hands). Add thin cylinder.

OK final writing. Also add `scene.fog`? no.

One more: "metal parts with metalness and envmap so they aren't black" ✓ via scene.environment.

MeshPhysicalMaterial for jewels with transmission needs transparent? transmission works without. OK.

Write file:

Also note: `canvasTexture` uses document.createElement — browser only, fine.

Sprite label y positions ~ 6-8 above parts.

Now let me produce the final code. Watch out for unused vars (strict noUnusedLocals? tsc --strict doesn't include noUnusedLocals). Safe.

Let me write ~450 lines.

Balance cock boss vs balance wheel: wheel r4.2 at y2.8; cock boss r2.6 y4.3 above — covers hub; hairspring at 3.6 below cock 4.3 ✓; cock tail box(2.2,0.8,4.6) at (-26.3? world coord: added to movement directly) position (-26.3,4.3,-16.9).

But wait, balance staff top should reach cock jewel: staff h to 4.6 OK.

Balance lower jewel at plate (-26.3,0.4,-13) — plate top y0 ✓ (plate center (-9,-0.7,-5) r27: covers (-26.3,-13)? distance sqrt(17.3²+8²)=19 ✓).

Pallet bridge small cylinder at (-26.3,0.6,-6.2) r1.3 h0.5? Pallet staff from plate. But escape wheel at (-26.3,0) r~1.7 — pallet bridge r1.3 at z-6.2 no overlap ✓.

Crown station: crown cylinder at (19.5,2,0): plate edge x = -9+27=18 → crown outside plate; add stem support? add small "crown wheel post" box at (16,1,0)? skip, floating OK? Add stem bearing: small cylinder block (15.5,1.5,0). OK skip.

Setting lever: thin flat box (3.5,0.25,0.8) at (8.4,4.9? ) hmm, near barrel bridge top: (10.5,4.6,4.0) rotated. Whatever, place at (11,4.6,4.5) rot y 0.6, steel, name 'setting_lever'.

Ratchet spin? Static.

Now — code:

Also note: name `mainspring_barrel` = drum wall. ✓

Hands geometry: minute hand: group at spCenter y5.0: mesh box(0.5,0.09,11) at z=-3.9 plus counterweight box(0.7,0.09,2) at z=+1.6? keep single. Hour hand box(0.65,0.09,7.5) z=-2.8 y4.72. Second hand box(0.16,0.07,13.5) z=-5.2 y4.62? Fourth arbor up to 4.8. Add counterweight small cylinder.

Arbor height: center arbor cylinder r0.24 from y0.2 to 5.1: h4.9 center y2.65, child of spCenter. Fourth arbor to 4.8.

OK, write it.

Explodables list:
- stCenter (0,10,0)? dir radial: center is near plate center (-9,-5)... use dir per station: stCenter (0,6,10)? Simple: each station dir = normalized (pos - plateCenter) * 10 + up vary. Just set manually:
 stBarrel (10,4,4); stCenter (0,5,9); stThird (-4,6,9); stFourth (-9,7,5); stEscape (-12,8,-2); stPallet (-12,9,-8); stBalance (-13,10,-13); plate (0,-12,0); trainBridge (0,16,6); barrelBridge (14,16,0); balanceCock (0,18,-10); crownStem (14,6,0); ratchet (14,14,6); click same; motion parts? children of stations.

Hands/jewels move with stations. Jewels added at world coords to movement, not stations — then don't explode. Better: add jewels as children of station groups with local coords to move with them. Jewels for plate (5.. etc) at world coords — add to movement and register as explodable individually with small dir? Add jewels to stations where possible: center jewels to stCenter at local (0,3.85,0). Train bridge jewels: jewels are physically on bridge; attach to bridge group? Bridge is mesh (train bridge extrude mesh) — attach children OK. Attach train jewels to trainBridge mesh with local position (mesh at (0? bridge extrude: shape x coords world x, positioned at y2.9). If bridge mesh position (0,2.9,0), local jewel = (x, 0.95+, z). ✓ Attach to bridge so it explodes with bridge. But bridge is registered mesh; children fine.

Plate jewels attached to plate mesh (local coord = world - platePos).

Simpler: jewels attached to stations for train; plate jewels attached to plate mesh.

Screws: attach to bridges (children) so they move.

OK let's code, carefully.

Balance cock boss & tail: single group `cockGrp` (named via boss mesh 'balance_cock'), added to movement, explodable.

Hairspring attached to stBalance (so it explodes with balance). Stud child of cock? Stud physically on cock; attach stud to cockGrp; but hairspring outer end at stBalance... whatever, put stud in stBalance.

Time to write it. Also include `applyExplode()` definition before watch.explode uses it (order: define explode vars/functions before watch).

Also note: `explode` key E animation: in loop.

Final code below. Count meshes roughly to ensure 40 — yes.

Another check: `gearGeometry` with hole for hour wheel ring: teeth 40 r2.0 Mm 0.1, holeR 1.0: rRoot = 2.0-0.055=1.945 > hole ✓.

Minute wheel teeth 30 r1.5 hole 0.6, with spokes? small solid: solid true (holeR 0). Good.

Escape pinion etc no hole.

Writing.

Also for sprite labels: depthTest false so visible always.

Potential pitfall: ExtrudeGeometry with bevel on capsule shape for bridge — capsule with absarc: bevel OK.

Train bridge: capsuleShape(2.5,-20,3.4) + arm capsule(-20,-27,1.7): two meshes or combined: two extrude meshes at same y (train_bridge_arm). Both children of a bridge group for explode + jewels/screws/engraving. Use group `trainBridgeGrp` named 'train_bridge' group at position (0,2.9,0)? But name should be on mesh? Parts array ideally meshes; can push group with unique name — spec says "an array of THREE.Object3D" — objects, so group OK. Register group with name train_bridge, meshes inside get names too.

Bridge group children: capsule mesh, arm mesh, jewels, screws, engraving plane. Group exploded with dir.

Barrel bridge: group with cylinder mesh (name barrel_bridge), screws, jewels attached.

Now write.

Text engraving plane: PlaneGeometry(11,2.2), texture with text, transparent, at (−8.5, 0.93, 0) local (bridge group y offset 0.9? Bridge extrude: shape in x-y extruded z→after rotateX(-π/2) y0..0.9. Group at y=2.9. Top face y=0.9 local. Plane rotateX(-π/2) at local (−9,0.92,0).

Text texture: canvas 2048x512, transparent background, dark text 'UNITAS 6497 · 17 JEWELS', 'SWISS MADE'. Font '600 120px "Times New Roman", serif'.

OK final code. Writing now, will compile in head.

Potential TS issues:
- `new THREE.Mesh(geo, mat)` OK.
- Material arrays for plate cylinder: `new THREE.Mesh(geo,[m1,m2,m3])` OK.
- Sprite material.

Write:

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

/* ---------- renderer, scene, camera ---------- */
...
```

Full code will go in answer. Also note `renderer.useLegacyLights`? not needed.

Also `THREE.SRGBColorSpace` exists in r152+. Assume recent.

Let me write it all out.