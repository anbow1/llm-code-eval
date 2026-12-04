We need to build a full Three.js hand-wound mechanical wristwatch movement. This is a big task. Let me carefully plan.

Key details:

- Movement in x-z plane, plate horizontal, axes vertical (y).
- Simulated clock with exact formulas: k = floor(5*t) beats, tau = k/5.
  - balance(t) = 1.2*PI * sin(2*PI*2.5*t)
  - pallet(t) = 0.2*(k even ? 1 : -1)
  - escape(t) = -k*2*PI/30
  - fourth(t) = 2*PI*tau/60
  - third(t) = -fourth(t) * fourth.pinion / third.teeth
  - center(t) = 2*PI*tau/3600
  - barrel(t) = -center(t) * center.pinion / barrel.teeth
  - second(t) = fourth(t), minute(t) = center(t), hour(t) = minute(t)/12

- Windows: window.__watch with reset(), step(dt), state(), paused, explode(f). Also window.__scene, __camera, __renderer, __ready.

- At least 40 separate meshes with unique names including specific list.

- Gears: extruded THREE.Shape with teeth.

- Placement: distance between axes of wheel and next = wheel.radius + next.pinionRadius.

Ratios given: barrel 72, center 80 / pinion 12, third 75 / pinion 10, fourth 80 / pinion 10, escape 15 / pinion 8. Check: center/third: ratio (center.teeth/third.pinion)*(third.teeth/fourth.pinion) = (80/10)*(75/10) = 8*7.5 = 60. ✓. fourth/escape: 80/8 = 10 ✓. barrel/center: 72/12 = 6, between 4 and 10 ✓.

Module: choose radius = module * teeth / 2. For 0.1 mm module: barrel 72 -> 3.6mm, center 80 -> 4.0mm, third 75 -> 3.75, fourth 80 -> 4.0, escape 15 -> 0.75mm. Pinions: center 12 -> 0.6, third 10 -> 0.5, fourth 10 -> 0.5, escape 8 -> 0.4, barrel... barrel has no pinion? Barrel drives the center wheel: "each wheel drives the PINION of the next one". Barrel drives center's pinion. So barrel.teeth / center.pinion = 72/12 = 6 ✓.

Hmm, these are small radii: 4mm. Movement radius maybe ~15mm. 18,000 vph 6497 is about 30mm diameter. Sizes: plate ~ 34x34 or round diameter 34. Let's place parts out of 1 mm-ish scale; camera accordingly. Use camera distance ~30.

Layout positions (x-z plane): barrel at left/top, center, third, fourth near bottom, escape, balance near top-right maybe. Let's design:

- Barrel at (-8, 0, -6)? Let me think. Distances: barrel->center = 3.6 + 0.6 = 4.2. center->third = center.radius(4.0) + third.pinionRadius(0.5) = 4.5. third->fourth = 3.75 + 0.5 = 4.25. fourth->escape = 4.0 + 0.4 = 4.4.

Place barrel at (-6,-6) [x,z]. Center at direction toward... let's compute positions by choosing directions:

- center = barrel + 4.2 * dir(barrel->center). Choose dir = (0.7, -0.7) normalized ~ (0.707,-0.707): center = (-6+2.97, -6+2.97) = (-3.03, -3.03). Hmm.

Alternatively simple grid: barrel at (-8, -7), center at (-3, -3)? distance = sqrt(25+16)=6.4, not 4.2.

Let's just do exact spacing: pick directions and compute.

Let me set:
- barrel at (-7.5, -5.0)
- center at barrel + 4.2 * normalize(0.9, 0.45)? Let's pick a simple angle: direction from barrel to center at 30° below horizontal: dir = (cos(35°), sin(35°)) = (0.819, 0.574). center = (-7.5 + 3.44, -5.0 + 2.41) = (-4.06, -2.59).

Simpler approach: choose positions manually but compute exact spacing along a chosen axis direction to guarantee meshing. I'll compute in code: place barrel at fixed position, then place each next wheel along a chosen direction at the exact distance. That guarantees exact mesh distances.

Plan: 
- barrel at (-7, -6)
- dir barrel->center: angle 25°: center = barrel + 4.2*(cos25°, sin25°) in (x,z) plane. cos25=0.906, sin25=0.423 => center = (-7+3.80, -6+1.77) = (-3.20, -4.23).
- dir center->third: angle -35°: distance 4.5: third = center + 4.5*(cos(-35), sin(-35)) = (-3.20+3.68, -4.23-2.58) = (0.48, -6.81). Hmm plate radius ~17, so fine but let's continue.
- dir third->fourth: angle 65°: distance 4.25: fourth = (0.48+1.80, -6.81+3.85) = (2.28, -2.96).
- dir fourth->escape: angle -15°: distance 4.4: escape = (2.28+4.25, -2.96-1.14) = (6.53, -4.10).
- balance near top: (4.5, 5.5)? pallet between escape and balance.

Escape wheel at (6.53, -4.10). Pallet fork pivot near escape wheel tip; balance out beyond escape. Place pallet fork pivot at escape + direction toward balance... Actually the pallet fork engages the escape wheel teeth. Balance should be roughly 4-5mm away from escape wheel along direction of motion. Let's place balance at (7.5, 2.5)? distance from escape ~ 6.8. Pallet pivot at ~5.5mm from escape toward balance. Fine.

Actually simpler: define balance position at (6.0, 4.0). Pallet fork pivot at midpoint-ish: distance escape->balance = sqrt((6.53-6.0)^2 + (-4.1-4.0)^2) = sqrt(0.28+65.6) = 8.1. Hmm too far; pallet fork is small. Let's put balance at (5.5, 1.5): distance from escape (6.53,-4.10) = sqrt(1.1+31.4) ≈ 5.7. Pallet pivot between them ~ escape + 3.5 * toward balance. OK.

Also hour/minute wheels on center arbor: cannon pinion with minute wheel on top of center pinion; hour wheel around center wheel... In real 6497, the center wheel is driven by... Actually: barrel -> center wheel; center wheel carries minute hand via cannon pinion; hour wheel drives hour hand. The minute wheel meshes with the hour wheel (12:1). In our model: center pinion drives the cannon; cannon pinion (with minute hand) meshes with hour wheel which carries hour hand. Let's structure: center wheel at its axis; on top of the center arbor, a cannon pinion (small gear, teeth ~ 12) on the same axis as the minute hand; hour wheel (large, 144 teeth? hour wheel 12x center?) Actually to get 12:1, hour wheel must be 12x the cannon pinion teeth. If cannon pinion has 10 teeth, hour wheel has 120 teeth — radius = module*120/2 = 6mm with module 0.1; that's big but fits. Alternatively cannon pinion 12 teeth (0.6r) and hour wheel 144 teeth (7.2mm). Hmm.

Let's simplify: cannon pinion = small gear on center arbor with, say, 9 teeth (r=0.45). Hour wheel teeth 108 -> r=5.4. Hour gear meshes adjacent to the cannon pinion. Place hour wheel adjacent to center. Then hour hand on top of cannon pinion.

Actually in real 6497, ratio center to hour: center wheel 80 teeth drives cannon pinion (on center arbor); cannon pinion drives hour wheel (108 teeth?). Whatever — the task only requires minute/hour = 1/12. We can do: hour = minute/12 by having hour wheel with 12x teeth.

Simpler: hour_wheel meshes with cannon_pinion; hour hand attached to hour_wheel's arbor (hour wheel has own arbor). Let's do that.

Jewels: 17 jewels at pivots. Pivots: barrel (1), center (2: lower and upper?), third, fourth, escape, balance, pallet... We can just create 17 jewel meshes placed at various pivots around the movement. Each jewel at a pivot position on plate.

Parts list (≥40 meshes with unique names):
1. main_plate (with perlage texture)
2. mainspring_barrel (the barrel case: cylinder with ring)
3. mainspring (spiral on top of barrel, flat spiral - extruded or tube? use flat spiral shape extruded thin)
4. barrel_arbor? Not necessarily named; maybe arbor.
5. arbor (balance staff?) — "arbor" listed. Probably barrel arbor or center arbor. I'll include center_arbor maybe. The listed names: mainspring_barrel, mainspring, arbor, ... "arbor" — one arbor; I'll make "arbor" the center arbor (or barrel arbor). Let's make several arbors but keep the exact name "arbor" for one.
6. center_wheel (gear + spokes?) — Mesh name should be unique; maybe "center_wheel" as the gear mesh and "center_pinion".
7. center_pinion
8. third_wheel
9. third_pinion
10. fourth_wheel
11. fourth_pinion
12. escape_wheel
13. escape_pinion
14. pallet_fork
15. balance_wheel
16. hairspring
17. balance_cock
18. stud
19. crown
20. stem
21. setting_lever
22. click
23. ratchet_wheel
24. cannon_pinion
25. hour_wheel
26. minute_wheel — minute wheel (on center axis? The center wheel carries minute hand via cannon... but the name list says minute_wheel). We'll make "minute_wheel" the cannon pinion? No — separate: "cannon_pinion" and "minute_wheel". Perhaps minute_wheel is the big gear with the minute hand? Actually in the 6497, the minute hand is driven by a pinion on the center arbor via a cannon... The "minute wheel" is sometimes the gear linked to the minute hand. We'll create minute_wheel as a wheel on the center arbor with the minute hand attached: name "minute_wheel", and cannon_pinion the small gear from which the hour hand is driven. Hmm.

Alternative: minute hand + cannon pinion on center arbor (cannon_pinion = small gear on center arbor + minute hand on top). hour_wheel meshes cannon pinion and carries hour hand. And "minute_wheel" = the center_wheel? No...

The task says "the cannon pinion, minute wheel and hour wheel (the motion works, 12:1) drive the hour hand". Reading again: "The cannon pinion, minute wheel and hour wheel (the motion works, 12:1) drive the hour hand." Hmm — maybe minute wheel meshes with hour wheel. So: center arbor -> cannon pinion? Let me re-read: "The hairspring breathes (coils in and out) with the balance. The cannon pinion, minute wheel and hour wheel (the motion works, 12:1) drive the hour hand."

Ambiguous. I'll implement: center pinion -> (minute_wheel? ) Let's define:
- minute hand on center arbor via cannon pinion (small gear, also called cannon).
- minute_wheel: the big wheel driven by the cannon? No.

Simplest consistent: center_wheel -> cannon_pinion (small gear on center arbor, meshing the center_wheel's pinion? hmm).

Let me just do: cannon_pinion is a small gear mounted on the center arbor (same rotation as center wheel). Hour wheel meshes with cannon pinion and has the hour hand. "minute_wheel" = center wheel? To be safe, I'll name the center wheel "center_wheel" and ALSO create "minute_wheel" as... Actually maybe the intended design: center wheel is at bottom; on its top is the cannon; cannon pinion drives... The 6497: barrel drives center wheel (which has the hour hand?)... In real Unitas 6497: barrel, center wheel, third wheel, fourth wheel, escape wheel. Minute hand driven by center wheel (1 rev/hour). Small seconds by fourth wheel (1 rev/min). Hours: there's an hour wheel on the... Actually in 6497 the hour hand is carried by the center wheel through a cannon pinion and an hour wheel? Hmm, real Unitas 6497-1: the minute hand is connected to the center wheel via the cannon pinion; there is no separate hour wheel? Actually the 6497 does have a minute wheel and an hour wheel driving the minute and hour hands: "On the center wheel is the minute cannon pinion, which drives the hour wheel (12:1), which drives the hour hand." Something like that.

I'll implement:
- center_wheel (with spokes), center_pinion below it on arbor; center arbor top has cannon (minute_wheel? no).
- Let's do: minute_wheel = the wheel carrying the minute hand, i.e. a disc-ish gear? Hmm, the name list wants both minute_wheel and hour_wheel and cannon_pinion.

Final design:
- minute_wheel: large-ish ring with spokes on the center arbor, rotating at 1 rev/hour, carrying the minute hand. It meshes with hour_wheel? If minute_wheel has 12x teeth of hour_wheel... hour wheel smaller, on its own arbor with hour hand. Ratio 12:1: hour = minute/12, so hour_wheel turns 1/12 as fast: hour_wheel has 12x the teeth of the minute_wheel (pinion)? If minute wheel is a pinion of 10 teeth meshing hour wheel of 120 teeth: minute rotates 1 turn, hour rotates 10/120 = 1/12 turn. ✓

So: minute_wheel = pinion-like gear? Eh, "minute_wheel" as the cannon... I'll just do:
- cannon_pinion: small gear (teeth 10, r=0.5) on the center arbor.
- minute_wheel: wait.

OK final: 
- cannon_pinion: small gear on center arbor (like a pinion, 12 teeth), same axis as center wheel.
- hour_wheel: 144-tooth gear (r=7.2) meshing cannon_pinion (12 teeth -> opposite direction), on its own arbor carrying the hour hand.
- minute_wheel: a wheel (with spokes, 20 teeth) on the center arbor, carrying the minute hand — it doesn't need to mesh with anything; it rotates with the center wheel. Name "minute_wheel".

That's all 40+.

Also click and ratchet wheel: on the stem/crown side, used for setting. We can make click+ratchet as separate meshes; motion cosmetic (maybe rotate with crown?). Setting lever similar. I'll make them decorative meshes (with maybe slight rotation animation when crown pressed — no, keep static rotation but they exist).

Jewels: 17 jewels named jewel_1..jewel_17, placed at pivots: barrel arbor (1), center arbor upper/lower (2,3), third (4), fourth (5), escape (6), balance (7), pallet fork (8), hour arbor (9), pallet..., plus arbors on bridges. 17 jewels: place a function.

Screws: blued screws with slotted heads — at least a few bridge screws. Make function makeScrew() and place on bridges; names screw_1...screw_n.

Bridges: balance_cock, plus center bridge ("bridge_center" etc.), mainspring barrel bridge maybe. Names: balance_cock, main_plate, plus other bridges (bridge_train etc.).

Text engraving on bridge: canvas texture with text "UNITAS 6497 17 JEWELS SWISS MADE" on a bridge — canvas texture with transparent background drawn on bridge top? I'll create a bridge mesh (extruded shape) with a canvas texture on top. Simpler: draw text onto a slightly-transparent plate lying on the bridge? Better: create a plane with the canvas texture (text) placed just above the bridge surface. That's fine ("canvas texture or DOM is fine" for labels). For engraving, a plane with text texture slightly above bridge is visually good.

Labels: "A text label near each main part (canvas texture or DOM is fine)". Use DOM labels (absolutely positioned divs) that project from 3D? That's doable but requires per-frame projection; simpler: create CSS2D-like via projecting each frame with renderer. Or use sprites with canvas textures — easy and rotates with the scene? Sprites face camera. Use canvas-texture sprites attached to parts; those are 3D-anchored. That satisfies "near each main part". But might clutter; add small label sprites for main parts: barrel, center, third, fourth, escape, balance, hairspring, pallet, crown, jewel? Keep ~10-12 labels. Labels should probably hide in exploded view? They can stay; attach to parts so they move with explosion. Good.

Explode: each part has userData.explodeDir (direction in x-z from movement center + some up component?) Task: "every part moved away from the centre, along its own direction, clearly separated". Explode along its own direction: direction from center of movement to part; plus maybe also lift up. I'll do: newPos = base + dir * f * spread + up * f * lift. Specifically each part moves outward in x-z by f * (something like 6–14mm) and up slightly. Ensure the plate stays at bottom (plate moves down or stays). Let's set explode: parts move outward radially in x-z and up by f * (some 2..10mm). Plate moves down (y negative). Bridges move up. Barrel goes down? Actually barrel hub... Fine: define per-part explode params in userData: { ex, ez (x-z direction), ey (up) }.

Labels attached via sprite children of parts — when exploded they move along. Good.

Rendering:
- PMREMGenerator + RoomEnvironment scene for environment map. 
- ACESFilmicToneMapping, shadows (PCFSoft), dark background.
- Soft shadows: directional key light with shadow map; fill and rim lights.
- Depth of field: BokehPass could be heavy; requirement "welcome". BokehPass with EffectComposer — with imports from 'three/addons/postprocessing/...'. Risk: complexity. Let's include BokehPass? It can look weird with many small parts. Maybe skip DOF and use nice lighting instead — "welcome (e.g. BokehPass)" optional. I'll skip composer to keep robust. Or use it? The spec says "a shallow depth of field is welcome (e.g. BokehPass)". Optional. Skip — simpler, still realistic. Hmm, "Lighting like a studio macro shot ... shallow depth of field is welcome". Not required. Skip DOF.

Geared extrusion:

function makeGear({teeth, module, thickness, spokeCount, innerR, ...}) -> THREE.Group or mesh with Shape extrusion. Gear shape: outer toothed ring with holes? Let's draw a gear outline with teeth: for each tooth, outer arc segment, flank, ... Simple approach: polygon with alternating radii. teeth=T, module m: pitch r = m*T/2; addendum = 0.9*m? For a tooth: outer r = pitch + module (addendum = module); root r = pitch - 0.8*module. Tooth angular pitch = 2π/T; tooth occupies ~50% of pitch; tooth tip width ~ 0.3*pitchAngle, root width 0.3*pitchAngle? Let's design: for each tooth i, angles:
- a0 = i*pa
- root from a0 to a0+0.35*pa at rootR
- flank up to tip at a0+0.42*pa? Hmm need 4 segments per tooth: root arc, rise flank, tip arc, fall flank, root arc. Build points:
  for each tooth: 
    p1 = (rootR, a0 + 0.05*pa) ... Let me define: root segment from a0 to a0+0.4*pa at rootR; left flank from (rootR, a0+0.4pa) to (tipR, a0+0.5pa); tip arc from a0+0.5pa to a0+0.7pa at tipR; flank down to (rootR, a0+0.8pa); root arc continues to next tooth start a0+pa at rootR.
That yields tooth tip width 0.2*pa, root 0.4+0.2=0.6pa... fine.

Extrude with bevelEnabled true, small bevel for chamfered look. Bevel adds thickness.

Spokes: Wheels with spokes not solid discs: add holes in the shape? Easier: build gear ring (toothed rim) then add spokes as separate thin boxes/trapezoids and a hub cylinder. Simpler and looks good: extruded toothed rim as a flat ring shape (shape with hole: outer toothed outline, inner circle hole radius = innerR). Then add 5 spokes (boxes rotated around) + hub cylinder + axle pin. That's several meshes per wheel... but each mesh needs unique name only for the named parts; extra meshes need not be unique? "At least 40 separate meshes, with unique names, including: ..." — all parts should have unique names. I can group them and name... The requirement: "parts: an array of THREE.Object3D, each with a unique non-empty name". So the parts array contains Object3Ds (groups allowed? "meshes" — "At least 40 separate meshes". Say parts contain meshes; let each part be a Group? "an array of THREE.Object3D". To be safe, make each part a Mesh or Group with unique name. Wheels as Group (rim + spokes + hub) named "center_wheel". Unique names per group; internal meshes unnamed or suffixed. Hmm "each with a unique non-empty name" refers to parts array elements, fine.

Spokes: create via CylinderGeometry (thin, slightly tapered) rotated: a spoke as a box with width 1.2mm, length from hub to rim. Rotate around y. Use CylinderGeometry(radiusTop=0.5, radiusBottom=0.8, length) rotated to lie radially. Spokes in brass for train wheels? Steel wheels with spokes — wheels are steel (blue-ish steel), pinions brass? In real 6497, wheels are brass? Actually 6497 has gilt/steel wheels. Let's make wheels brass (gold-ish) with spoke cutouts? Real Unitas wheels are steel-ish/gold. I'll make train wheels polished steel with brass-ish pinions? Hmm "steel wheels and pinions with a polished look". OK: wheels steel, pinions brass-ish gold to contrast. Fine.

Balance wheel: rim = torus (thin), plus 3-4 arms to hub, screws (small cylinders) around rim. Hairspring: flat spiral — build a THREE.TubeGeometry along spiral curve? A flat spiral as a thin ribbon: use custom shape? Simplest: create spiral curve in x-z plane, then TubeGeometry with small radius (0.08mm) — looks like a hairspring. Or a ribbon via ExtrudeGeometry of a spiral shape. Tube is fine, steel blue color (blued). Hairspring "breathes": scale oscillation with balance (rotate? breathing = scale x/z alternating with balance angle). Implement scale = 1 ± 0.06 * sin(balance swing) or modulated by balance angle: s = 1 + 0.08 * (balanceAngle / maxAngle). Actually breathing: coils expand/contract as balance swings: attach hairspring scaleXZ to cos? Use scale = 1 + 0.1 * sin(phase - something)... just do scale on X and Z: 1 + 0.12 * sin(balanceAngle * 2?) — keep simple: scale = 1 + 0.1 * (balance / (1.2*PI))? balance oscillates sinusoidally; use s = 1 + 0.08 * Math.sin(2*PI*2.5*t*2)? Hmm. Breathing proportional to balance amplitude: coil expansion correlates with balance position (angle). Use s = 1 + 0.1 * (balance/ (1.2*PI)). Good enough and clearly "breathing".

Balance cock: a bridge over balance area: arched plate with screws. Build with extruded shape with an arch cutout, plus a small tail. Keep simplified: an elongated rounded plate with an arch (use extruded shape with a circular hole for the balance staff). 

Geneva stripes: procedural canvas texture with vertical stripes with slight gradients. Apply to bridges (MeshPhysicalMaterial with map + roughnessMap maybe). Perlage: canvas with overlapping circles arcs. Apply to main plate.

Screws: slotted — screw head cylinder with a slot (small dark box inset or a dark line via texture). Simplest: screw head cylinder (steel/blued) + a thin dark box on top as slot. Named screw_i.

Crown: at edge of movement? The movement with x-z plate: crown sticks out at +x edge (x positive). Crown at x beyond plate edge, with stem going into plate. Nice visual.

Setting lever: small tab with a tooth, near crown. Ratchet wheel: small gear with teeth around the stem at plate edge; click: tiny angled lever. These are decorative but should look right.

Jewels: red translucent cylinders (small, r=0.6, h=0.4) with gold chaton ring (torus). Make a jewel group: chaton (gold torus/cylinder ring) + red cylinder inside. But each part must be "jewel_1"... parts should be at least separate meshes. We can make jewel_i = Group (chaton + ruby). 17 jewels. Unique names. Positions: barrel pivot (1), center lower (2), center upper (3), third (4), fourth (5), escape (6), balance (7), pallet (8), hour arbor (9), minute wheel arbor (10), cannon?, arbor at barrel upper (11), balance cock top (12), seconds?, setting lever (13), click/ratchet (14), crown stem pivot (15), arbor extra (16), (17). Just place at various pivots on the movement with slight y offsets at different heights.

Now the geometry layout. Plate: round? 6497 is circular (~30mm diameter). Make plate a cylinder r=17, thickness 1.6, with perlage texture on top face. Add jewel holes? Skip holes; jewels sit on top.

Heights (y):
- y=0: plate top surface? Let's set plate top at y=0. Plate from y=-1.6 to 0.
- train wheels on top of plate: train wheels at y ~ 0.9 (thickness 0.5), arbors taller.
- Wheel thickness: 0.45 for train wheels.
- Escape wheel thinner: 0.35, at y~0.9.
- Hairspring at y~3.2 (above balance wheel).
- Balance wheel at y~2.2 (rim), rim torus tube 0.35.
- Pallet fork at y~1.0 (near escape wheel). Escape wheel thickness 0.3 at y 0.9. Pallet at y 1.1.
- Bridges at y~1.6-2.0 (with screws), balance cock higher at y~3.5.
- Hands: hour hand at y~3.6, minute at y~4.2? Actually center arbor towers up through bridge. Hands on top of everything: minute hand y=4.5, hour y=3.8. Hands as thin tapered extrusions (Shape) with brass material.

The center arbor goes from plate (y=0) up to ~4.6. Balance staff up to ~3.4 with hairspring.

Balance cock above hairspring with a stud anchoring hairspring.

Let's now define positions precisely (x,z) in mm, plate radius 17:

barrel: (-7.5, -5.0) — check radius from origin: sqrt(56.25+25)=9.0 ✓ inside 17.
center: barrel + 4.2 * dir. dir angle 30°: (0.866, 0.5): center = (-7.5+3.64, -5.0+2.1) = (-3.86, -2.90). Distance from origin sqrt(14.9+8.4)=4.8 ✓.
third: center + 4.5*dir(-40°): (0.766, -0.643): third = (-3.86+3.45, -2.90-2.89) = (-0.41, -5.79). 
fourth: third + 4.25*dir(65°): (0.423, 0.906): fourth = (-0.41+1.80, -5.79+3.85) = (1.39, -1.94).
escape: fourth + 4.4*dir(-20°): (0.940, -0.342): escape = (1.39+4.14, -1.94-1.51) = (5.53, -3.45).
hour wheel: adjacent to center, on same arbor-ish: hour wheel radius 7.2? That's big; with module 0.1 hour wheel 144 teeth -> r=7.2, meshing with cannon pinion 12 teeth r=0.6: distance 7.8. From center (-3.86,-2.90) direction toward bottom-left? There's room: plate radius 17, center is at radius 4.8; hour wheel center at 4.8+7.8=12.6 from origin — fits (<17-0? rim may exceed 17: 12.6+7.2 = 19.8 > 17 ✗). Hmm. Use smaller module? Hour wheel teeth 96 (r=4.8) meshing cannon pinion 8 teeth (r=0.4): distance 5.2; cannon 8 teeth, ratio 12: hour rotates 8/96 = 1/12 ✓. Center at radius 4.8, hour wheel direction toward lower-left: place direction angle 150° from center: hour center = (-3.86 + 5.2*cos150°, -2.90 + 5.2*sin150°) = (-3.86-4.50, -2.90+2.60) = (-8.36, -0.30). Distance from origin 8.38, + radius 4.8 = 13.2 < 17 ✓. Good. Hour arbor at (-8.36, -0.30), hour hand on top.

Minute hand on center arbor: minute_wheel = spoked wheel on center arbor (axis center), at y~1.6 maybe above train height. Actually center_wheel at y 0.9; center pinion below at y 0.25 (meshing barrel). Barrel wheel at y~0.9. Center pinion at y ~0.35 (below center wheel) meshing barrel? Barrel radius 3.6 at y 0.9; center pinion radius 0.6 at same height as barrel? For meshing, barrel (moving at same height) meshes with center pinion: both at y 0.9. Center wheel above at y 1.35? But then center wheel axis has center pinion and center wheel on the same arbor with different heights. Meshing: barrel at y=0.9 meshes with center pinion (y=0.9). Center wheel at y=1.5. Center arbor spans y 0.2 to 4.6. Barrel arbor spans 0 to 1.8 with barrel hub.

Also minute wheel (spoked, on center arbor) — meshing? It doesn't mesh; just rotates with center. Place it at y=1.15 thin? Or skip minute wheel as a wheel and have "minute_wheel" be the center wheel itself? No—keep separate: minute_wheel spoked thin wheel at y=1.3 on center arbor carrying... the minute hand is a separate mesh ("minute_hand" name? The task doesn't require hands named but "the hands" obviously. Add "minute_hand" and "hour_hand" meshes (they're parts too, unique names). Fine.

Actually wait — maybe minute_wheel should be what carries the minute hand. In the real 6497, the cannon pinion carries the minute hand. I'll do: minute_wheel... let me restructure to avoid overcomplication:

- center_wheel (spoked, r=4.0) at y=1.4, with center pinion at y=0.75 (r=0.6) meshing with barrel.
- minute_cannon: cannon_pinion (r=0.45, teeth 9, thick 0.5) on top of center wheel at y=2.1 (with center pinion arbor), meshing with hour_wheel at y=2.1. Hour wheel (r=4.8? or make it smaller via smaller pinion)...

Hmm wait, meshing requires the pinion and hour wheel at same height: hour_wheel at y=2.1, radius 4.8, on hour arbor. Hour hand on hour arbor up at y=4.2. Center hand minute at y=3.6 on center arbor. Hmm, but hour wheel radius 4.8 near balance/crown? It's placed at (-8.36,-0.30) to the left; fine.

Canvas texture for text on bridge: balance cock or a "train bridge". Bridges: "bridge_center" arching over center wheel on top (y=1.9..2.4)? Real 6497 has two bridges: one for barrel (train bridge) and balance cock. I'll make: main_plate, train_bridge (covers barrel/center/third/fourth area with screws), balance_cock. Text engraved on train_bridge. Train bridge shape: elongated rounded rectangle with cutouts — simplify: rounded rectangle extrude with a couple of circular finger holes? Extruded shape with holes: use Shape with holes array. RoundRect shape via path. Add Geneva stripes texture on top face. Extruded shape with bevel: the texture mapping on extruded top face — UVs of extrusion may be messy but okay; alternatively place a thin plane on top of bridge with the stripes texture. That's cleanest: bridge = extruded rounded rect (plain material), plus top decal plane with Geneva stripes + engraving text texture.

Labels: sprite-based with canvas text, placed above each main part, always facing camera, small scale. Attach to part objects (except plate? attach to plate). ~13 labels. Make sure labels don't occlude too much: scale ~4mm wide, y above part.

Text label content: e.g. "barrel", "center wheel", "third wheel", "fourth wheel", "escape wheel", "pallet fork", "balance", "hairspring", "jewel", "crown", "hour hand"? Keep ~12.

Labels should perhaps be hidden when far? Keep always.

Now the simulation/render update:

state(): returns angles computed from t (exact formulas). k=floor(5*t), tau=k/5.
balance = 1.2*PI*sin(2*PI*2.5*t)
pallet = 0.2*(k even? 1:-1)
escape = -k*2*PI/30
fourth = 2*PI*tau/60
third = -fourth * fourth.pinion / third.teeth → -fourth*10/75 = -fourth*2/15
center = 2*PI*tau/3600
barrel = -center * center.pinion / barrel.teeth = -center*12/72 = -center/6
second = fourth; minute = center; hour = minute/12

Angles not wrapped.

Rendering: 
- barrel group rotation.y = barrel
- center group rotation.y = center (center wheel + pinion + cannon pinion + minute hand + minute_wheel all rotate)
- third group rotation.y = third (third wheel + pinion)
- fourth group rotation.y = fourth (fourth wheel + pinion)
- escape group rotation.y = escape (escape wheel + pinion)
- pallet group rotation.y = pallet (about its pivot)
- balance group rotation.y = balance (around balance staff axis)
- hairspring: scale breathing; maybe also rotation? Hairspring free-end rotates with balance (it twists). Keep scale breathing + rotation.y = balance*0.15 for slight twirl.
- hour_wheel rotation.y = hour (hour = center/12)
- hour hand rotation.y = hour
- minute hand rotation.y = center (minute)
- minute wheel rotation.y = center.

Hands rotation direction: clocks rotate clockwise when viewed from above (y-axis up, looking from +y down). Rotation about y axis: positive rotation.y rotates from x toward z? In three.js, rotation.y positive rotates counterclockwise when viewed from above (+y looking down) — actually right-hand rule: positive rotation about +y axis rotates +z toward +x... Let's think: rotation about y by θ: x' = x cosθ + z sinθ, z' = -x sinθ + z cosθ. A point at +x (1,0,0) goes to (cosθ, 0, -sinθ): moves toward -z. Viewed from above (camera looking down -y, with +x right and +z... screen?), depends on camera orientation. Honestly, for hands we want them to rotate clockwise when viewed from above. Standard: hand pointing at 12 (north = -z on screen if camera looks with +x right and +z down-screen... ) Let me define: clock face on x-z plane with 12 o'clock at -z (north, away from camera if camera is south looking north with up = -z? hmm).

Camera: positioned above and in front: e.g. camera at (0, 55, 35) looking at origin — so screen up ≈ world -z (mostly) and +x right. So 12 o'clock should be -z direction (top of screen). A hand pointing to 12: points toward -z. Rotating clockwise (toward 3 o'clock at +x): direction angle: start (0,-1) in (x,z). After clockwise rotation by θ: (sin θ? ...). In (x,z): 12 = (0,-1); 3 = (1,0); rotation from (0,-1) to (1,0): that's rotation by -90° about y? Using rotation matrix about y: (x,z) -> (x cosθ + z sinθ, -x sinθ + z cosθ). Apply to (0,-1): ( -sinθ * -1? let me: x'=0*cosθ + (-1)*sinθ = -sinθ; z' = -0*sinθ + (-1)*cosθ = -cosθ. At θ=90°: x'=-1, z'=0 → points at -x (9 o'clock). That's counterclockwise on screen (12→9). So clockwise = rotation.y = -θ for the hand for θ positive. So minute hand rotation.y = -minute_angle, hour hand rotation.y = -hour_angle. Where minute_angle = center angle (per formulas, "minute(t) = center(t)"). Fine — hands use rotation.y = -angle. Wheels: physical rotation direction: formula gives fourth(t) as positive angle about y. Physically the train wheels rotate clockwise as seen from above (like the clock hands? Fourth wheel drives seconds hand that moves clockwise). So set rotation.y = -fourth for the fourth group and rotation.y = -minute for minute hand... but then does pinion meshing direction come out right? If center rotates one way and barrel the other, with rotation.y = -center, rotation.y = -barrel where barrel = -center/6: barrel rotation.y = +center/6; center rotation.y = -center. So barrel turns counterclockwise (opposite). Correct for meshing (opposite directions). ✓. Pallet rotation: -pallet? The fork pivots; sign doesn't matter much, use rotation.y = pallet or -pallet; choose rotation.y = -pallet to keep consistent "clockwise positive" semantics.

Escape wheel: escape = -k*2π/30; rotation.y = -escape = k*2π/30. Fine.

Actually simpler and self-consistent: for every part, rotation.y = -angle (with angles as returned by state()). And hour = center/12 positive. Minute hand points with rotation.y = -center. ✓.

Now the explode view. Each part gets userData.explode = {dirX, dirZ, lift} computed at build time: direction from movement center (0,0) to part's position; lift = f * (some mm) based on part height or class. Simpler: userData.explodeDir = Vector3(dirX, up, dirZ) and magnitude. Update in applyExplode(f): for each part, pos = basePos + dir * f * dist where dist maybe 8-16mm for most parts; plate stays (or moves down 4); bridges move up.

Let's define per-part explode in construction:
- plate: y -= f*3 (move down).
- barrel: move down f*2? barrel parts: barrel body (move down f*1.5), mainspring (move up f*6), arbor (up f*8), jewel stay...
- train wheels: move down f*1.5? They sit on plate; explode up to separate from plate? Typically exploded view separates vertically: plate at bottom, wheels above plate, bridges on top. That's clearer: explode along Y mostly: plate y→-6*f, train wheels y→+2*f, etc. Hmm task: "every part moved away from the centre, along its own direction". "its own direction" suggests radial in x-z. Compromise: radial outward in x-z (dir = normalize(pos.x,pos.z)), distance f*10mm, plus slight y lift by f*2. Crown/stem/ratchet/click at edge: dir mostly +x. Balance: dir toward its position. Plate: keep at 0 (or move down 3). Plate is a part too; give it slight down move.

Also hands: minute hand, hour hand explode upward (ly=+8 f). Hairspring: up f*10. Balance: outward + up f*6. Pallet fork: outward + up f*4.

Store per part: basePos (Vector3) and explodeVec (Vector3). applyExplode(f): part.position.copy(base).addScaledVector(explodeVec, f).

E key + button toggle explode target; animate f toward target over ~1s with damping in render loop. Note: explode(f) sets immediately (only E and button animate). So the render loop lerps current explode to target; explode(f) sets current=target=f? "It applies the view at once (only the E key and the button animate)". So explode(f) sets instantly. The render loop animates only when toggled via E/button: in that case target toggles between 0 and 1, and explode(f) sets f directly. Implement internal `explodeCur`, `explodeTarget`; render loop: if explodeCur != explodeTarget, move toward target with dt; when it finishes setting? Hmm but "It applies the view at once (only the E key and the button animate)" means: when someone calls watch.explode(f) via JS, apply immediately. E/button animate by tweening f then calling... The animation presumably internally sets current explode and updates. Implementation: 
- target: 0 or 1; animate: explodeCur += (explodeTarget - explodeCur) * min(1, dt*4) (smooth), call applyExplode(explodeCur) each frame if animating. 
- watch.explode(f): sets explodeCur = explodeTarget = f; applyExplode(f) immediately.
E key toggles target between 0 and 1 (animation). Good.

Paused: boolean; render loop calls step only when !paused. Provide spacebar toggle pause? Not required; but clicking button could toggle pause? Keep button for explode. Add keyboard 'p' to pause maybe. Not required but harmless. I'll add pause button too? Keep minimal: one button "Toggle Explode" and maybe "Pause". I'll add two buttons: Explode and Pause. Fine.

DOM UI: a small overlay with title + buttons. Also a small "simulated time" readout? Nice: show t. Optional. I'll show time readout.

Jewels: 17 jewels. Note: "the 17 jewels named jewel_1 ... jewel_17 (at the pivots)". Place at pivots:
1. barrel pivot (bottom of barrel arbor)
2. center lower pivot
3. center upper pivot (on train bridge)
4. third wheel pivot
5. fourth wheel pivot
6. escape wheel pivot
7. balance pivot (top of balance staff / in cock)
8. pallet fork pivot
9. hour wheel pivot (lower)
10. hour wheel pivot (upper, on bridge)
11. third upper? Use distinct pivots:
11. barrel upper pivot
12. fourth upper
13. escape upper? escape staff top...
14. minute wheel pivot? minute wheel on center arbor.
15. hour arbor lower
16. pallet fork upper on cock? 
17. balance cock

Realistic enough: place a few on plate, some on bridges.

Screws: blue blued with slotted heads. screw_1..screw_8 on bridges.

Bridge shapes: train_bridge: elongated rounded-rect covering center/third/fourth area from x -6 to 3.5, z -7.5 to -0.5. Hmm covering the train; in assembled state the wheels are meant to be visible ("close enough to see the teeth mesh"). Maybe bridges partially covering. Real movement has two bridges covering most; for visibility, make bridge shapes with arched openings (holes) so wheels show through. Extruded shape with holes: outer rounded rect + holes (big circles at wheel pivot locations, cut in the shape via shape.holes). That gives visible wheels through holes. 

Let's design train_bridge: rounded rect from x=-6.5 to x=4.5 (width 11), z from -8 to -0.5 (depth 7.5), thickness 0.9, top at y=1.9 (sits above train wheels at y~1.4+0.225=1.63? hmm train wheels thickness 0.5, center wheel top at 1.4+0.25=1.65). Bridge at y 1.8-2.7? The cannon pinion at y 2.1 would poke through bridge — real movements have a raised center tube. Alternative simpler: two bridges: "train bridge" upper smaller covering barrel? and a "balance cock". And a "center bridge" small ring over center arbor? Let's keep:

- main_plate (round r=17, perlage)
- bridge_train: arc/rounded-rect covering barrel+center, leaving third/fourth/escape exposed; with holes over barrel and center hubs. Geneva stripes on top + engraved text.
- bridge_center? Skip.
- balance_cock: small curved bridge over balance with stud.

Bridge at y from 1.75 to 2.35 (0.6 thick), with holes at barrel arbor center and center arbor center (big circles r=2.5). But cannon pinion (r=0.45) + hour wheel r=4.8 passes through bridge area at y 2.1... hour wheel would collide with train bridge if bridge spans over hour wheel region. Hour wheel at (-8.36,-0.30), radius 4.8 → spans x -13.16 to -3.56, z -5.1 to 4.5. Train bridge covers x -6.5..4.5 — overlap with hour wheel in x -6.5..-3.56. The hour wheel at y=2.0-2.5 would hit bridge top... bridge underside at 1.75, hour wheel at y 2.05±0.25 → overlap. Move hour wheel lower: mesh with cannon pinion at same height... cannon pinion on center arbor at y where? Let's put cannon pinion + hour wheel at y = 3.0 (above bridge 2.35) — fine, they're above the train bridge. Hour hand at y=4.3, minute hand at y=3.9. Hairspring at y~2.9? Balance at y~2.5. Pallet at y~1.1. Balance cock at y~3.3.

Wait, the cannon pinion meshes with hour wheel: center pinion is BELOW? No — cannon pinion can be a separate small gear on the center arbor at height 3.0, meshing hour wheel at height 3.0. The center arbor passes through train bridge (through its hole) up to 4.0 with minute hand at 3.9 (minute hand on arbor). Minute wheel (spoked, 16 teeth? no teeth—cosmetic) at y=2.6? Let's structure center arbor cosmetics:
- center_pinion (r=0.6, teeth 12) at y=0.75, meshes barrel.
- center_wheel (r=4.0, thick 0.5) at y=1.35, spoked, on arbor.
- cannon_pinion (r=0.45, teeth 9) at y=2.95, hour wheel (r=4.8, teeth 96) at y=2.95, meshing.
- minute hand: disc/tube with tapered pointer on arbor at y=3.5.
- minute_wheel: spoked decorative wheel with moderate radius at y=2.3, between bridge and cannon — actually why have a minute_wheel? Task lists it; make it the wheel carrying the minute hand: "minute_wheel" = the spoked wheel at y=2.95? No, cannon_pinion is there. Alternative: minute_wheel = spoked wheel at y=2.55 with 15 teeth... it just "rotates" with center; cosmetics. It's a required part name; fine.

Hmm wait, should the minute hand mesh with hour wheel directly? Task: "The cannon pinion, minute wheel and hour wheel (the motion works, 12:1) drive the hour hand." Maybe intended: minute wheel drives hour wheel. If minute_wheel is the cannon pinion (which is what drives the hour wheel), then cannon_pinion IS the minute wheel... but both names exist. Whatever — my design: cannon_pinion drives hour_wheel (12:1), minute_wheel rotates with center carrying the minute hand. Good enough; motion works (hour = 1/12 of minute). 

Escapement details: escape wheel 15 teeth at y=0.95 (thick 0.4), steel, 5-6 spokes. Pallet fork: a flat extrusion with two pallet arms, pivot at ~4mm from escape wheel center, at y~1.15. Balance at (5.5,1.5): rim radius ~3.4? Balance wheel rim: radius 2.6 (torus tube 0.3), arms 3. Balance staff from y 0.5 to 3.2. Hairspring flat spiral radius from 1.9 down to 0.6, tube 0.07, blued, at y=2.9, attached to stud on balance cock.

Balance cock: curved plate over hairspring, supported at point near balance staff top... Actually balance cock is anchored at one end with screws on the plate side and holds the hairspring stud. Simplify: an extruded "wing" shape: starts at a screw post near (3.2, 5.5), extends over the balance (5.5,1.5)... distance ~4.6. Hmm balance cock usually is an arm. Make extruded elongated rounded shape from pivot at (2.5, 4.5) to (5.5, 1.5)-ish, top at y=3.3, with stud near the balance staff at one end.

Stud: small gold pin at the hairspring outer end anchored on the cock.

Crown & stem: at +x edge: stem from (16.5, 0, 0?) Actually stem extends +x: stem cylinder along x at y=0.6, from x=16 to x=19.5; crown at x=19.5..21 (torus ridges). Ratchet wheel: small gear at x=15.5 (just inside edge) on stem axis, r=2.0. Click: small angled piece near ratchet. Setting lever: tab near edge outside plate, cosmetic.

Ratios check and amplitude: 2.5 Hz = 5 beats/sec ✓ (5*t beats).

Signs: escape wheel rotates clockwise (negative rotation.y) at... formula escape = -k*2π/30 (negative angle), rotation.y = -escape = +k*2π/30 → counterclockwise... whatever, matches state().

Pallet fork flips +0.2 / -0.2 rad each beat ✓.

Now the jewels. 17 jewels each: group with gold chaton (small cylinder ring r=0.9, outer; inner hole) + red ruby cylinder r=0.55 h=0.5 translucent. Jewel positions (x,z,y):
1 barrel pivot lower: barrel pos, y=0.25 (on plate under barrel) — maybe y=1.9 on top of barrel? Jewels are at pivots; place at y=0.3 (on plate visible? barrel covers it). Place barrel upper jewel at top of barrel hub (y=1.95): barrel_hub r=1.4 — jewel at barrel center y=1.98.
2 center lower: center (-3.86,-2.90), y=0.3 visible? center wheel covers r=4.0 — jewel hidden under wheel. Place upper center jewel on train bridge at center pivot: y=2.45, r=0.9 small — but train bridge holes... place center jewel on the bridge next to hole. Hmm, simpler: jewels at y on top of plate where visible: third pivot is covered by third wheel (r=3.75)... jewel hidden. 

Alternative: jewels visible on the BRIDGES above pivots (realistic — jewels are jewelled in bridges). So:
- jewel_1, jewel_2, jewel_3 at train bridge top over center, third, fourth pivots? Third and fourth are NOT covered by train bridge (bridge covers barrel+center). Let me expand train bridge to cover third and fourth too with holes over barrel, center, third, fourth, and the jewel sits at the hole edge on the bridge. Design train bridge shape: covers barrel/center/third/fourth: a polygonal region covering those pivots with circular holes r=2.2 at barrel, center, third(r=1.2), fourth(r=1.2)? Third wheel r=3.75 — hole r=2.2 only shows center hub; rest of wheel hidden under bridge. Hmm.

Maybe better: rely on visible wheels for the "teeth mesh" requirement and make bridges small: bridge_train covers ONLY the barrel region (barrel hub + center pivot area), leaving third/fourth/escape exposed. Plus an "escape bridge"? Balance cock covers balance.

Jewel placement (top surfaces):
- jewel_1: on barrel hub top, y≈1.95 (barrel hub top) at barrel center — but barrel hub rotates... jewel shouldn't rotate with barrel. Realistically jewel sits in a jewel seat that doesn't rotate. Decorative; place jewel at barrel center but as separate static mesh at y=1.97. Visually fine (it sits on the hub).
- jewel_2: train bridge top at center pivot edge (x=center.x+1.3, center.z) y=2.42.
- jewel_3: train bridge top at barrel pivot edge (barrel.x+1.6, barrel.z) y=2.42.
- jewel_4: third pivot on bridge? third not covered; put jewel on a small third-wheel cock? Simpler: jewel on plate visible at third pivot — but third wheel covers it. Let me instead place third pivot jewel ON the third wheel?? No.

Alternative: place jewels on the plate in open areas near pivots, like a "jewel chaton" ring visible in the hole. Hmm.

Better approach: design train bridge as covering everything from barrel to fourth with big finger holes so the wheels are partially visible (through holes, you see the hub area and some rim through larger holes). Real watches: train bridges have finger holes. Let's make train bridge cover the train region with FOUR holes: barrel (r=1.6), center (r=1.5), third (r=1.5), fourth (r=1.5). Then the rest of each wheel pokes out from under the bridge — the wheels' rims extend beyond holes? Wheel radius 4.0 vs hole 1.5 → rim hidden. That defeats visibility.

Compromise: train bridge only over barrel area (real train usually has two half-bridges). Let's do TWO train bridges:
- bridge_barrel: covers barrel + center area, small, with holes for barrel arbor and center arbor. Geneva stripes, engraved text.
- bridge_train: covers third/fourth area? Then third wheel (r=3.75) hidden. No.

OK final decision for readability:
- bridge_barrel_center: covers barrel and center region (x from barrel.x-2.5 to center.x+2.5), width ~5.5, with holes over both arbors. Geneva stripes + engraving. Screws at two ends.
- Balance cock over balance.
- No other train bridge; train wheels exposed — teeth mesh visible. 

Jewels placed:
1 barrel top hub (static, y=1.98)
2 center on bridge (next to hole, x=center.x+1.45) y=2.42
3 barrel on bridge (next to hole) y=2.42
4 third pivot: make a small "third cock"? Alternatively jewel sits under the third wheel — invisible but listed. The requirement just needs them named; visibility not required. I'll place center/third/fourth/escape pivot jewels slightly to the side at the plate visible in open areas? Hmm — actually jewels at pivots: on plate under wheel arbor — arbor bottom sits in plate; the jewel is inside the arbor's arbor hole... Actually realistic: below arbor on plate is a jewel (jewel on the plate at the arbor pivot). Visually, the arbor shaft passes through wheel down to the plate; jewel ring visible on plate around the shaft — covered by wheel. 

Pragmatic: place jewels at visible spots: on bridges and on plate at the edge/open areas, arranged near pivots. Let me just do a "jewel cluster": 17 jewels placed around the movement on the plate in a row? Ugly.

New idea: keep train bridge but with big holes so wheels visible: bridge over barrel+center only as decided; jewels 4-6: jewels under each train wheel visible THROUGH the thin rim?? Ugh.

Let me simplify: place jewels at pivots slightly offset ABOVE? No. You know what, honest approach: jewels on the BRIDGE top surfaces (visible) — jewels on bridges are actually realistic (jewel bearings in bridges, "chatons"). Place:
1-2: barrel bridge jewels (barrel upper jewel + center upper jewel) on bridge top.
3: balance cock top jewel (at stud?) — jewel_17 at cock top near balance pivot... balance pivot jewel at bottom and top. Put on cock top: jewel near stud post.
4: escape area: escape pivot jewel — put small escape cock? Let me add a small "escape bridge" (little arc over the escape wheel pivot with 1 screw) — adds realism and gives a place for a jewel. Hmm, escape is covered by fork; fine, add small bridge at escape pivot: a narrow arc plate over escape wheel hub, jewel at its top center. Cute and realistic enough.

Total unique parts (keeping names distinct):
1 main_plate
2 bridge_barrel (train bridge)
3 balance_cock
4 escape_bridge
5 mainspring_barrel
6 mainspring
7 barrel_arbor (call "arbor")? The list has "arbor" — I'll name center_arbor? The named list: "arbor". I'll name the barrel arbor "arbor"? Hmm, "arbor" ambiguous; I'll have a single part named "arbor" for the barrel arbor (the main arbor). Others: barrel hub is part of mainspring_barrel group? The list counts "mainspring_barrel" as one part — that includes hub+ring. "mainspring" separate flat spiral. ✓.
8 center_wheel
9 center_pinion
10 third_wheel
11 third_pinion
12 fourth_wheel
13 fourth_pinion
14 escape_wheel
15 escape_pinion
16 pallet_fork
17 balance_wheel
18 hairspring
19 stud
20 crown
21 stem
22 setting_lever
23 click
24 ratchet_wheel
25 cannon_pinion
26 hour_wheel
27 minute_wheel
28 jewel_1..jewel_17
29 screw_1..screw_8
30 bridge decorations? "bridges" plural — bridge_barrel, balance_cock, escape_bridge = 3 bridges ✓.
31 minute_hand, hour_hand, cannon? cannon = minute_wheel? I already have minute_wheel "spoked wheel carrying minute hand"? Let me finalize: minute_wheel = the spoked wheel on the center arbor (deliberately cosmetic, rotating with center); minute_hand? Add "minute_hand" and "hour_hand" parts (not listed but fine, more meshes).
32 crown_stem? stem separate ✓.

Count: 1 plate + 3 bridges + barrel + mainspring + arbor + 4 train wheels + 4 train pinions (center,third,fourth,escape; barrel none) + pallet + balance + hairspring + stud + crown + stem + setting_lever + click + ratchet_wheel + cannon_pinion + hour_wheel + minute_wheel + minute_hand + hour_hand + 17 jewels + 8 screws = 1+3+1+1+1+4+4+1+1+1+1+1+1+1+1+1+1+1+1+1+2+17+8 = let's count: 1,2,3,4(barrel group),5(spring),6(arbor),7-10(wheels),11-14(pinions),15(pallet),16(balance),17(hairspring),18(stud),19(crown),20(stem),21(setting lever),22(click),23(ratchet),24(cannon),25(hour_wheel),26(minute_wheel),27(minute hand),28(hour hand),29-45(17 jewels),46-53(8 screws). Total 53 parts. ✓ Well above 40.

All parts world position: wheels/pinions groups positioned at their (x,z); basePos stored. Rotation set per-frame.

Now explode directions per part: dir = normalize(pos.xz) except:
- main_plate: down (0,-1,0)*f*4; also keep.
- bridge_barrel: up f*7 + dir slight.
- balance_cock: up f*8.
- escape_bridge: up f*6.
- mainspring: up f*5 along its pos dir slight.
- barrel: down f*1.5? Let's explode barrel outward along its dir + slight up 2.
- mainspring: outward dir + up 6.
- arbor: up f*10? Arbor vertical — explode along its axis: up f*12.
- train wheels: outward radially in x-z (dir*f*6) + up f*2? Hmm wheels at same y; exploding radially separates them from mesh. Good.
- train pinions: radial outward + up f*3.5 (slightly different so they don't collide: pinions move f*4.5 up?) Simpler: pinions lift up by up 3.2f, wheels by 2f; outward both 5f.
- hands: up 10-12f (minute 12, hour 11).
- pallet_fork: outward + up 5.
- balance_wheel: outward + up 6.
- hairspring: outward (small) + up 9.
- stud: up 11.
- crown/stem/click/ratchet/setting_lever: outward mostly +x; crown up 1; ratchet up? move outward +x by 12f; click up 3; setting lever outward 10; crown outward 16.
- hour_wheel: outward + up 3.5.
- cannon_pinion: up 3.2 (it's on center arbor above bridge; explode up 3.0).
- minute_wheel: up 3.6.
- minute_hand: up 10.
- hour_hand: up 9.
- jewels: hmm jewels sit on bridges/hubs; explode up by 8f (they float up) or outward; choose up 9f for bridge jewels, and up 6f for others. Fine.
- screws: up 10f.

Balance cock: dir from center to cock pos; up 6f.

Explode amplitude scale: radial distance maybe 9mm*f for train parts, so parts clear each other. Also plate: down 4.

Labels: create sprite per label attached to its part; sprite position local (0, labelHeight, 0).

Sprite creation: canvas 256x64, text with background pill, texture, SpriteMaterial (depthTest true? set depthTest false so labels always visible? Labels through bridges might be clutter; set depthTest true but scale small). Sprite with depthTest false looks clean and is a common approach; but might be confusing. Use depthTest true, transparent. Fine.

Buttons: bottom-left overlay bar: [Explode: toggle/Assemble], [Pause/Resume]. Show simulated time. Styled nicely, dark UI.

Environment: RoomEnvironment via PMREMGenerator: 
```
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
```
Note RoomEnvironment constructor: new RoomEnvironment() (no renderer arg in newer three versions). Use try: `new RoomEnvironment()` works in latest (r160+). 

Lights: key directional with shadow, fill directional (no shadow), rim/spot. Soft shadows: renderer.shadowMap.enabled = true, type PCFSoftShadowMap.

Materials:
- brass: color 0xc9a227? metalness 1.0, roughness 0.28, envMapIntensity 1.2
- steel: color 0xd9d9dd? metalness 1, roughness 0.12
- blued screws: color 0x2a4d8f metalness 0.9 roughness 0.25
- plate brass gilt: color 0xd4af37-ish? Geneva stripes on a gold-ish base with perlage. main_plate: color 0xc8a24a? Actually 6497 plate is rhodium/silver with perlage. Use silvered: 0xc9ccd2 metalness 0.9 roughness 0.35 with perlage map.
- gold chaton: 0xd4af37.
- ruby: MeshPhysicalMaterial color 0xb00020, transmission 0.6, thickness 1.2, roughness 0.15, ior 1.76, clearcoat 1. Transparent true.
- hairspring blued: color 0x1a3a8f? Actually blued steel hairspring: color 0x2244aa metalness 0.9 roughness 0.25. With clearcoat.
- bridges: brass-colored with Geneva stripes texture: color 0xd8b36a metalness 0.85 roughness 0.3, map=stripes, with darker stripe lines.
- background: dark radial gradient via scene.background = color? Use a subtle gradient via large sphere or just solid #0d0f14 with fog? Solid + vignette via CSS radial-gradient on body behind canvas? Canvas is opaque; set scene.background = new THREE.Color(0x101318). Add subtle fog? Not needed.

Ground: maybe a large dark disc under plate to catch shadow: a big cylinder/plane with dark material receiving shadows at y=-2.2. Yes — shadow catcher with ShadowMaterial or dark standard material. Nice: ShadowMaterial with opacity 0.35 — lets plate cast shadow onto infinite background. Plate floats though; in assembled state plate at y0. Put shadow catcher at y=-2.5, and plate at y=0 — shadow offset downward looks like floating. That's actually a fine macro aesthetic. Alternatively put plate at y=-2 and shadow below... Keep plate center at y=0, shadow catcher at y=-3.5? The movement would visually float; fine and elegant, dark background.

Actually let's set the plate to cast shadows on a backdrop behind/below? A floor at y=-4 catching the movement's shadow = nice studio look. Do it.

Extrusion geometry for gears:

```
function gearGeometry(teeth, module, thickness, opts?:{tipAdd?:number, bevel?:boolean}): BufferGeometry
```
Build Shape:
```
const pitch = module*teeth/2;
const root = pitch - module*0.9; // root radius
const tip = pitch + module*0.85; // tip radius
const pa = 2*Math.PI/teeth;
shape points:
for i in 0..teeth-1:
  const a = i*pa;
  // root arc from a to a+0.32*pa at rootR
  // flank to tipR at a+0.42*pa
  // tip arc to a+0.62*pa
  // flank down to rootR at a+0.78*pa
  // root to next a+pa (next iteration start at root)
```
Let's just generate points along: for each tooth i:
- points: (rootR, a+0.00pa), (rootR, a+0.25pa), (tipR, a+0.38pa), (tipR, a+0.62pa), (rootR, a+0.75pa). Then arc to next.
Use shape.lineTo for all points; many points, fine (teeth*5). For teeth 15: 75 points — fine.

Leave hole: inner circle radius = innerR (e.g. 1.0 for train wheels, 0.5 for pinions... pinions solid? pinions solid discs with hubs, teeth only; pinion extrusion with no hole (hole small 0.35 for shaft with bevel? make pinion shape with tiny hole 0.3).

Spokes: for train wheels (center, third, fourth): 5-6 spokes. Spoke geometry: box with width 1.4, depth = length from innerR to rim root, height thickness*0.8. Use CylinderGeometry flattened? Use Box with slight taper via custom? Box is fine: width 1.3mm, length (rootR - innerR), positioned radially with rotation. Add hub cylinder (r=1.3, height thickness+0.3) at center.

Spokes need shadows; castShadow true.

Escape wheel: 15 teeth, radius 0.75. Tiny — spokes 4 with width 0.5? Or solid with ring? Escape wheels look like thin wheels with 2-3 spokes + hub. Make 3 thin spokes width 0.4. Actually with radius 0.75 and thickness 0.35, scale down nicely. Add small hub.

Balance wheel: rim torus (radius 2.5, tube 0.32, radialSegments 64/24) + 3 arms (boxes width 0.55 depth?) + hub cylinder + small screws: 4 tiny cylinders around rim outer. Screws on rim: small gold cylinders at radius 2.5, angle positions.

Pallet fork: shape in plan view: two arms. Build with ExtrudeGeometry of shape: from pivot, two tapered arms crossing near escape wheel with pallet teeth (small angled tips). Simplify: shape outline: a fork "Y": center pivot disc r=0.8 at pivot, two arms extending toward escape wheel with angled pallet surfaces. I'll craft a 2D polygon (extruded 0.28 thick) lying in x-z plane, pivot at local origin, extends along -z or +x toward escape wheel.

Shape coordinates (local, before rotation): fork pointing toward +x: pivot disc at (0,0), arms from x=0.8 to x=2.9, width 0.7 each, spaced ±0.55 in z; pallet tips at end angled. Build with simple polygon lines: outer boundary and inner notch. Honestly a simple approach: build fork from 3 meshes (pivot disc + two arm boxes + two tip boxes), merged into a Group "pallet_fork". Each mesh steel. That's simpler and looks fine. Arms: length 2.6, width 0.55, thickness 0.26. Tips: small boxes angled 30°.

Fork pivot at a point such that arms reach the escape wheel teeth. Escape center at (5.53,-3.45). Let fork pivot at (5.53+1.9*cos(-55°)? hmm. Let me define direction from escape to balance: balance at (5.5, 1.5)? distance = sqrt(0.03+24.4) ≈ 4.94. Put fork pivot at escape + 2.6 * dir toward balance: dir = (5.5-5.53, 1.5+3.45)/4.94 = (-0.007, 4.95)/4.94 ≈ (0, 1). So fork pivot at (5.53, -3.45+2.6) = (5.53, -0.85). Arms extend from fork pivot toward escape (y direction = -z, i.e. looking from above, toward -z). Arms point toward escape wheel center: length ~2.6, reaching from pivot (5.53,-0.85) down to (5.53,-3.45) region — arms tip near escape center, reaching teeth at radius 0.78... tips should reach just past escape wheel pitch radius: escape center at (5.53,-3.45), fork pivot at (5.53,-0.85), arms length 2.5 reaching to (5.53, -3.35). Good.

Pallet rotates about fork pivot (5.53,-0.85) with rotation.y = -pallet(t) (±0.2 rad). Good.

Balance staff (balance pivot) at (5.5,1.5) with axis from y=0.8 to y=3.1.

Hairspring: spiral centered at (5.5,1.5)? Hairspring centered on balance staff at its center. Build spiral: points θ from 0 to 5.5 turns, r from 1.9 → 0.55: use TubeGeometry along CatmullRomCurve3 with points in x-z plane at y=0 (group centered at balance pos). Tube radius 0.07, tubular segments 300, radialSegments 6. Color blued steel. Leg: straight segment from outer end to anchor (stud) — the hairspring outer end connects to a hairspring stud on the cock tip. Tube includes tail: add point extending from spiral outer end to outside (e.g. up-left to (-1.2, +1.2)?) The tail goes from the spiral outer end to the stud. Spiral outer end angle: θ_end; outer end point = (r_outer*cos(θ_end), y, r_outer*sin(θ_end)) in group local. Pick θ_end = -2.2 rad so the tail extends toward the cock (cock at direction...). Stud at cock tip position. This is fiddly; simpler: hairspring = spiral only (no tail), plus stud is a small gold cylinder next to the spiral end, and hairspring sits under/near stud. Visually fine.

Balance cock: elongated plate over balance: from anchor (3.9, 3.4) to stud (5.5+0.0,1.5+?) Let me set cock anchor at (3.2, 4.6) on plate, stud at (5.35, 1.75) just outside hairspring outer radius... Hairspring outer radius 1.9 centered (5.5,1.5): stud should be near spiral outer end: spiral outer end at angle θ_end; pick θ_end ≈ -65° (toward anchor direction). Stud at (5.5 + 1.95*cos(-65°), 1.5 + 1.95*sin(-65°)) ≈ (5.5+0.82, 1.5-1.77) = (6.32, -0.27)? That extends past... balance center +1.95 in direction (0.423,-0.906): stud at (6.32,-0.27). Cock runs from anchor (3.4,4.7) to stud (6.32,-0.27)? That's a long arm; fine — cocks are long arms. Extruded elongated rounded-rect shape along that direction, with a slot/arc cut for the balance staff at the balance center. Cut: circle r=0.55 at balance center. Extruded shape with hole; top y=3.35, thickness 0.5. Screws at anchor. Stud: tiny gold cylinder at stud position, from y=2.95 to 3.35 over spiral tail.

Hmm wait — the hairspring needs to be connected to balance staff: hairspring group centered at balance staff; spiral starts at inner radius 0.55 near staff... spiral inner end at center. Good, and underneath/attached to staff top (gray post r=0.3 at y=2.85).

Hands: minute hand on center arbor: shape = tapered pointer: length 11, width 1.6 at base tapering to tip, with tail, extruded 0.18. Hour hand: length 8, wider. Both brass, with slight bevel. Hands rotate about center arbor / hour arbor which are at (-3.86,-2.90) and (-8.36,-0.30).

Crown/stem at +x edge: stem axis along x at (z=0?) Let me place crown axis at (x,0,z=? ) — put stem along +x direction from plate edge at z = 0, y=0.75. Stem: cylinder r=0.45 from x=16.5 to 19. Crown: at x=19.8, radius 2.2, height (along x) 1.8 — cylinder oriented along x with a fine ridged texture: use CylinderGeometry with many radial segments, slightly wavy? Just cylinder + torus ridges (3 tori) — or a capsule. Make crown: lathe-like: CylinderGeometry(r=2.1, r=2.1, h=1.6, 24) oriented x-axis + 2 torus ridges. OK.

Ratchet wheel: gear with 20 teeth, r=1.9, at (17.5? no—inside edge: x=14.5, z=0, y=0.8) on stem axis. Wait stem axis runs along x through the plate; ratchet wheel should be on that same axis, meaning its plane is y-z? Ratchet wheel teeth face the click — ratchet wheel rotates about the x-axis. Meshing with click? Teeth mesh with a tiny pawl. Whatever: ratchet wheel = gear plane perpendicular to x-axis (rotate geometry so extrusion along x). Position (15.8, y=0.8, z=0). Click: small lever with pawl adjacent, at plate edge. Setting lever: tab outside plate at (18.5, y=0.8, z=2.2)? Cosmetic small. These sit outside/at edge.

Hmm, crown/stem/ratchet/click/setting_lever — explode along +x (crown) or plate-edge direction.

Jewels: place actual jewels:
- jewel_1: barrel upper: at barrel pos, y=2.02 (on barrel hub top cap? barrel hub: cylinder r=1.35, top at y≈1.95; jewel ring on top) — but barrel hub rotates (it's part of mainspring_barrel group?). Make barrel body include rim+hub but NOT the arbor; jewel separate static at top center of barrel — visually floating on hub top. Slightly off; alternative: barrel's upper jewel on the bridge over barrel. I decided bridge over barrel+center with holes. Jewel_1 on that bridge top next to barrel hole at (barrel.x+2.1, barrel.z+1.0), y=2.42. jewel_3 at center hole edge (center.x+1.6, center.z+0.4) y=2.42.
- jewel_4: third wheel pivot on small jewel-set? third wheel hidden? No, third exposed: jewel on plate? place jewel at third pivot as small ring on plate INSIDE the wheel hub? Third wheel hub covers pivot... The jewel sits inside the arbor bushing on the plate; invisible. Fine: place jewel_4 at third pivot at y=0.15 (plate level), mostly hidden under hub — listed as jewel. Acceptable? The task says "at the pivots" — okay place at pivot at plate level y=0.2. Same for fourth, escape, barrel, balance lower. They exist in data even if partly hidden. But "17 jewels named jewel_1...jewel_17 (at the pivots)" — put all at pivots. Visible ones: bridge jewels + cock jewel + escape bridge jewel. Fine, some hidden under hubs but still present and rotatable-free.

Final jewel list:
1 bridge/barrel (visible at bridge top): (barrel.x+2.2, barrel.z-0.2), y=2.42
2 bridge/center: (center.x+1.55, center.z+0.5), y=2.42
3 barrel arbor bushing on barrel hub top — place at barrel center y=1.99 (static, looks like jewel in top of hub cap). Hmm hub top cap is part of mainspring_barrel; jewel on top = jewel.
4 center lower: center pivot plate: y=0.2 at center (hidden under wheel hub)
5 third pivot: (third.x, third.z) y=0.2 (hidden)
6 fourth pivot: y=0.2 hidden
7 escape pivot: small escape bridge top: y=2.0, at escape pos + offset: (escape.x+0.9, escape.z+0.5)? escape bridge at y=1.85, jewel on it.
8 pallet fork pivot: on pallet fork pivot? Fork pivot is a jewel at fork pivot on... place small jewel at fork pivot y=1.5 on a tiny jewel post on the plate? Add tiny "pallet cock"? No: place jewel at fork pivot position y=0.85 on a thin post at fork pivot (part of plate region, static). Pallet fork pivots atop it. Good: pallet pivot post (static) at (5.53,-0.85), jewel at its top y=1.35, fork rotates above at y=1.15? Fork thickness 0.26 at y 1.15..1.41; jewel at y=1.5?? Jewel should support fork at y~1.45. Let's make pallet fork pivot post: cylinder r=0.5 from plate to y=1.1, jewel ring at y=1.15 with white jewel? Hmm the jewel is the bearing — visually a small red ring; place at y=1.22, fork arms at y=1.0?? Overlaps... Simplify visually: fork arms at y=1.05 (thickness 0.26, so 0.92..1.18); jewel at pivot y=1.2 (ring r=0.85), post below to plate. Fork rotates ahead of jewel (above it). Fine.
9 balance pivot upper: on escape? balance pivot at (5.5,1.5): jewel at lower plate pivot y=0.2 hidden? and balance cock has top jewel: jewel_9 at balance staff top / cock: (5.5,1.5) y=3.42? that's where hairspring holder? place jewel at cock top near staff: offset (0.55, 0.2) on cock, y=3.38.
10 hour wheel pivot: lower at (-8.36,-0.30) y=0.2 hidden under hour wheel; hour wheel hub covers.
11 hour wheel upper: on hour arbor near top: jewel at (-8.36,-0.30) y=4.15? hour hub... put jewel at hour arbor top under hour hand? hidden. Place at y=1.1 visible next to hole? Hour wheel has spokes with big holes; place jewel on hour wheel hub? Hub rotates. OK place at plate (hidden) — fine.
12 minute wheel pivot (center arbor mid): at center y=1.62 visible above center wheel? The arbor passes through a hole... center wheel hub r=1.3 covers. Jewel on top of center wheel hub? Rotates with wheel; separate static jewel at center pivot y=1.75 (just above wheel top face at 1.35+0.25=1.6, arbor passes through). Place jewel at y=1.68.
13 balance cock pivot screw? Use: jewel at balance staff top on cock: like jewel_9. Let me instead do 17 = distinct:
13: barrel lower bushing: barrel pos y=0.15 (hidden under wheel)
14: escape wheel pivot lower: escape pos y=0.2 (hidden)
15: ratchet wheel pivot: at ratchet pos (15.8,0,0) y=1.95 on tiny bridge? Ratchet at x=15.8 near edge — just place jewel at (15.8,0,y=1.6) above ratchet — requires a small jewel post; skip post, jewel at (15.8, 1.0, 0) visible above ratchet wheel (r=1.9, top at y=1.05): y=1.15. Ratchet rotates at 80°? Whole ratchet rotates slowly? Ratchet/click don't rotate in sim; keep static orientation. Jewel on ratchet static — fine visually.
16: crown stem pivot: at stem axis near ratchet: skip? place at stem bracket y=1.0 in mid-stem: (16.8, 0.9?) The stem is at y=0.75; jewel floating looks odd. Place jewel_16 at setting lever pivot (18.3, 2.6, y=0.95).
17: minute arbor? used. Use setting lever pivot instead of crown. And crown: stem side? OK:
16: setting lever pivot jewel at (17.6, 2.3, y=0.98) static.
17: hour arbor (second one, on hour wheel upper hub static): (-8.36,-0.30) y=3.4? hour wheel top at 2.95+0.25=3.2; jewel at y=3.3 on hub — but hub rotates with hour wheel; separate static jewel at center — hub r=1.1 covers jewel r=0.9?? Put jewel ring r=0.85 at hub top center — hub top face at y=3.2, jewel at 3.25 sitting in hub center; hub rotates around it — slight visual overlap acceptable? The jewel won't rotate; the hub rotating around it could look odd. Make hour hub HOLLOW (hub = ring): hub cylinder with hole? Use ring via TorusGeometry? For hour wheel hub use a ring (cylinder with hole = ring geometry...). Simplify: hour wheel hub = thin disc r=1.05; jewel placed ABOVE hub at y=3.28 on arbor post (post r=0.35 static). Arbor post static cylinder supported by... hour arbor passes through hub — hour arbor static shaft below hub, rotating part above? Real arbors: arbor is the rotating shaft. Ugh.

I'm overcomplicating. Simplest consistent approach: jewels static, sit slightly proud of whatever; small visual overlap is fine. In an exploded view jewels explode upward anyway.

Now the train bridge design covering barrel+center: barrel at (-7.5,-5.0), center at (-3.86,-2.90). Midpoint (-5.68,-3.95). Direction barrel->center: angle = atan2(2.1, 3.64) = 30°. Bridge length: from barrel.x-2.4 to center.x+2.4 along direction: length ~ sqrt(3.64²+2.1²)+4.8 = 4.2+4.8 = 9.0; width 4.6. Hmm bridge width 4.6 vs wheel radius 4.0 center wheel r=4.0: bridge would hide more of rims. That's fine — train visible via holes (barrel r=1.7, center r=1.2? barrel wheel r=3.6, exposed rim ring 2.5-3.6 shows teeth 1-2 visible). Teeth partially visible at rim edge around bridge edges — decent.

Alternatively move bridge so only center area covered and barrel exposed. Hmm. "close enough to see the teeth mesh and the escapement work" — key meshes: barrel->center mesh (visible? partially), center->third (fully visible), third->fourth (visible), fourth->escape (visible). So cover ONLY barrel? Then barrel→center mesh visible. Bridge over barrel only: small elongated plate covering barrel hub region with 2 screws, from x=barrel.x-1.9 to barrel.x+1.9 (width 3.8), z barrel.z±2.0. Holes r=1.5 at barrel arbor. Engraving on it. Center wheel exposed below? The center wheel is under... center wheel at y=1.35; barrel at y=0.9. Center wheel rim would stick out from under small barrel bridge — fine, partially above bridge.

Real 6497 has three bridges: full train bridge + balance cock + ... but fine.

Balance cock + 3 screws, escape bridge with 1 screw + jewel_7, barrel bridge with 2 screws + jewel_1/3, center jewel_2 on barrel bridge (center hole nearby). OK:

Screws: screw_1, screw_2 on barrel bridge; screw_3, screw_4 on balance cock; screw_5 on escape bridge; plus 3 more screws on plate edge? 8 screws: 2 barrel bridge, 2 cock, 1 escape bridge, 1 center? Add 2 screws on... maybe crown side plate screw? Add 2 small "eyebrow" screws decoratively on plate edge near crown (they'd be on plate...). Realistically 8 screws total on plate/bridges. Place remaining 3 on the plate going around: e.g. at (12, 9), (-12, 8), (-12,-9) — decorative screws on plate. Fine.

Screws blued: head = cylinder r=1.5? screws on bridges: r=1.05 head, slot: dark box 0.3 x 1.4 x 1.05 on top. Screws on plate edge: r=1.3.

Main plate: radius 17, thickness 1.6, top at y=0, with chamfer edge? Cylinder with bevel not available; use CylinderGeometry(17,17,1.6) + torus around edge? Simple cylinder + a slightly larger thin rim ring (torus) for bevel look. OK.

Perlage texture: canvas 1024x1024, fill with brass-ish color, draw overlapping arcs (circles) grid with semi-transparent strokes. Use as map on plate top. Actually MeshPhysicalMaterial top face only — plate is cylinder: material array [side, top, bottom]. CylinderGeometry supports groups: side(0), top(1), bottom(2). Assign [sideMat, topMat, bottomMat]. ✓.

Geneva stripes: canvas 512x512: vertical gradient bands alternating light/dark with subtle noise. Map on bridge top decal plane (or extrude top). Bridge top decal: plane geometry slightly above bridge top, with the stripe texture (transparent? no, opaque with stripes). If bridge has same size as the top region, decal = plane sized to bridge rect (with rounded corners? plane square vs bridge rounded rect — corners show). Simplest: make bridge from plain extruded rounded rect; then texture the bridge material directly with stripes — extrusion UV mapping: top face UVs come from shape coords (three.js ExtrudeGeometry generates UVs from vertex coordinates for the top face, in shape-space units). If bridge shape spans x -9.5..(-2) (width ~7.5) and z -6.5..-3 (3.5): UV coords in mm units — map with texture repeat such that stripes every ~1.5mm: texture.repeat = 1/1.5? With RepeatWrapping, UV=coord in shape units; texture.repeat multiplies... UV u = x*? ExtrudeGeometry top-face UV: it uses the shape's x,y for u,v directly (before rotation). To get stripes spaced 1.5mm: texture.repeat.x = 1/1.5 with RepeatWrapping → stripe every 1.5mm. ✓ (v can be whatever). But extrusion is along z of shape... When we rotate extruded geometry so depth becomes +y, UVs still shape-space (x,y → x, -z?). Fine, stripes will align somehow. Use texture rotation 0; if stripes end up along wrong axis, rotate texture via texture.rotation (needs center 0.5). Minor.

Alternatively skip stripes texture on bridge; use matcap-like... No, keep texture approach, it will look good.

Engraving plane on bridge: plane with transparent canvas texture showing text "UNITAS 6497" / "17 JEWELS" / "SWISS MADE" (3 lines, thin serif font) — rotated -90° about x to lie flat, on bridge top. 

Note: bridge extrudes in +y up? ExtrudeGeometry extrudes along +z of the shape space; rotate x by -PI/2 → depth along... rotateX(-PI/2) maps z→y? (x,y,z)→(x, z, -y)? rotateX(-90°): y' = y cos(-90) - z sin(-90) = z; z' = y sin(-90)+z cos(-90) = -y. So shape y-axis → -z, shape z (depth) → +y. Good: bridge thickness along +y, shape x→x, shape y→-z. So bridge shape y ∈ [-0.5? ...] careful: shape coords: I'll draw bridge shape with x in [-4.5,4.5] and y in [-2.3, 2.3], then mesh.rotation.x = -PI/2, mesh.position at (midX, bridgeY, midZ). Note y' = z so thickness 0..0.6 maps to y. ✓

Since shape y → -z: bridge's "up" in plan view appears as flipped z — for the stripes decal plane I place separately: plane rotated -PI/2 (x→x, y→z with z→-y? plane.rotateX(-PI/2): plane normal +z → +y? rotateX(-90°): z→y, plane's y-axis → -z... whatever; text decal: I'll create plane, set rotation.x=-PI/2, then rotation.z or flip as needed to read correctly when viewed from above camera at +x+z. Text should read from the bottom (camera south, looking north): text baseline toward +z (camera side), top of text toward -z. After rotateX(-PI/2), plane's +y (up in texture) maps to -z? plane local +y (texture up) → world -z? With rotation.x=-PI/2: local y-axis (0,1,0) → (0, cos(-90°), sin(-90°)) = (0,0,-1). So texture up → world -z ✓ (text top away from camera). Plane local +x → world +x ✓. So text reads correctly when camera is south looking north. 

Hand shape: Shape with points (plan view, x along hand direction, y across width): e.g. minute hand: moveTo(0,-1.0); lineTo(10.5,-0.25); lineTo(11.5,0); lineTo(10.5,0.25); lineTo(0,1.0); plus tail circle? Add tail: from 0 back to -2.0 with width 0.8: moveTo(0,-0.9) lineTo(-2.2,-0.5) ... fine. Extrude depth 0.18, rotate -PI/2 (shape y → -z? For the hand pointing along world -z (12 o'clock) at zero: at t=0, minute hand should point to 12 = -z. shape x → world x, shape y → world -z. So define hand in plan view as pointing along +x (shape +x), then set rotation.y = -angle? Hand rotation.y = -angle (clockwise). At angle 0 hand points... +x = 3 o'clock. But at t=0 the hands should point at 12 (angle 0). So hand shape rotation.y base = 90°? Better: define hour/minute hands pointing along -z? Let's define hand shape with tip along +x, and handGroup.rotation.y = (PI/2) - angle... At t=0: want pointing -z: need rotation.y such that local +x maps to world -z: rotation.y by θ: (1,0,0)→(cosθ,0,-sinθ). Want (0,0,-1) → cosθ=0, -sinθ=-1 → sinθ=1 → θ=90°. So hand rotation.y = PI/2 - angle? Check small angle θ: hand should rotate clockwise (tip moving from -z toward +x, i.e. toward 3 o'clock). At angle a, tip direction = rotate(+x, PI/2 - a) = (cos(90-a),0,-sin(90-a)) = (sin a, 0, -cos a). At a=90°: (1,0,0) → +x = 3 o'clock. ✓ clockwise on screen (tip from -z toward +x as a increases). 

And rotation.y = PI/2 - minute_angle for minute hand (minute_angle=center angle). Hour hand: PI/2 - hour_angle. Good. Wait check the earlier sign convention: I said rotation.y = -angle for wheels. For wheels with symmetric shapes, direction barely matters. For hands the above works.

At reset, hands point at 12 (t=0) ✓.

Balance hand... no hand.

Now explode animation and rendering with `explodeCur`; `applyExplode(f)` repositions all parts from stored base positions.

Parts list: need basePos and explodeVec per part; store on part.userData. Also part rotation for animated parts: set each frame.

Labels: create function makeLabel(text, color?) → sprite. Attach to part: 
```
const label = makeLabel('Barrel');
label.position.set(0, 3.4, 0); // local
part.add(label)
```
Sprite local position relative to part; sprite sizeAttenuation true, scale (3.6, 0.9, 1). depthTest false? I'll set depthTest: false and renderOrder high so labels never hidden — but could clutter exploded view; that's fine.

Hmm, but labels attached to rotating parts rotate around... sprite always faces camera but position rotates with part — position is at part origin, fine.

Text sprite: canvas 512x128; pill background rgba(20,24,32,0.75); text white 56px; small colored dot. 

Number of labels: barrel, center, third, fourth, escape, wheels? Let's label: mainspring_barrel ("Barrel"), mainspring? skip, center_wheel, third_wheel, fourth_wheel, escape_wheel, pallet_fork, balance_wheel, hairspring, cannon_pinion, hour_wheel, minute_wheel, crown, balance_cock? label balance_cock as "Balance cock". ~12 labels.

Explode with labels: attached children move along ✓.

Label font: bold 58px system-ui.

Now, shadows: enable castShadow on meshes, receiveShadow on plate/floor. Env map on all materials. Tone mapping ACESFilmic, exposure 1.15.

Key light: DirectionalLight (2.2, 0xffffff) position (18, 30, 12), castShadow, shadow.mapSize 2048, camera bounds ±25. Fill: DirectionalLight 0.55 from (-20, 14, -8) no shadow. Rim: SpotLight or directional from (0, 10, -25)? behind-top: position (0, 18, -25), intensity 1.0 warm color 0xffe0b0? Nice rim. Also small ambient/hemisphere soft: HemisphereLight(0x8899aa, 0x11131a, 0.4).

Camera: fov 40, position (22, 34, 26)? Let's compute framing: movement radius 17, crown at x up to 22. fov 40, distance ~45 → visible height = 2*45*tan(20°) ≈ 32.7. Good with margin: distance 48. position (18, 38, 30), lookAt (0,0,0). OrbitControls: target (0,0,0), enableDamping, minDistance 15, maxDistance 90, maxPolarAngle ~75°? Don't allow going under floor: maxPolarAngle = Math.PI*0.49. enablePan maybe true? Keep pan but limit distance.

OK now initial explode state: assembled, running. Buttons: "Explode view" toggle; "Pause" toggle. Keyboard: E toggle explode, Space pause? Might conflict with button focus; fine.

window.__watch: { reset(), step(dt), state(), paused, explode(f) }. paused as property; render loop reads watch.paused each frame. Buttons update .paused.

State computed from t: clamp t >= 0? reset sets t=0 and all angles 0 — just set t=0; angles derive from t (so reset = set t=0; that also "resets every angle to 0" since state derives). Barrell: barrel = -center*12/72. ✓ Fourth: 2π*tau/60; with t up to... fine.

step(dt): t += dt; (dt can be large — fine).

One nuance: floor(5*t) with floating errors — fine.

Now hand rotation: minute hand points along +x shape, rotation.y = PI/2 - minuteAngle. Check 1 hour: minute = 2π, hand rotation.y = PI/2 - 2π = PI/2 — back to 12 ✓.

Hour hand: hour = minute/12; at 12:00, hour=0, hand points 12 ✓. 

Now gears placement in 3D (y heights):
- Plate top y=0.
- barrel hub: mainspring_barrel group at barrel pos: rim: cylinder r=3.5, r top? barrel shape: ring with thick walls: use CylinderGeometry(3.6,3.6,1.15,64,1,true) side + top ring? Make barrel: outer ring (extruded or lathe), bottom disc hidden under? Barrel bottom sits on plate: add bottom disc (cylinder r=3.5,h=0.25) — but then mainspring (flat spiral above bottom) is hidden... visually barrel open at top with mainspring spiral inside:
  - barrel walls: cylinder open-ended r=3.5, h=1.15, top y=1.45, base y=0.3. + bottom disc r=3.5 at y=0.3..0.45. + hub r=1.35, h up to y=1.9 (central arbor support? hub is part of barrel group).
  - mainspring: flat spiral at y=0.75 (recessed), outer radius 3.1, inner 1.3, tube 0.10 or flat extruded ribbon. Use TubeGeometry radius 0.09 — flat-ish fine.
  Also barrel group includes: barrel walls+bottom+hub as one group; mainspring separate group (they rotate together? In real life barrel and mainspring rotate together! The mainspring is inside the barrel and rotates with it. But then exploded? mainspring keeps part name; explode up separately. Per-frame rotation: mainspring same as barrel (rotation.y = -barrelAngle). Fine.
  
  Should mainspring share rotation with barrel? Yes, realistic. Keep separate parts but same rotation.

- wheel heights: train wheels at y=1.15 thickness 0.5 (center 1.15±0.25 = 0.9..1.4). third/fourth/escape similar. escape wheel at y=1.15 too? Pallet fork at y=1.15 (meshing). Escape wheel thin: 0.4 thick, y 1.15..1.55? Let's set escape wheel y center 1.35 (y 1.15..1.55)? Actually simpler: train wheels thickness 0.5 at y=1.1 (0.85..1.35); pinions thickness 0.42 at y=1.1; escape wheel thickness 0.36 at y=1.25 (1.07..1.43); escape pinion (drives pallets? no, escape pinion just below on arbor) at y=0.62 (0.41..0.83); wait — escape wheel meshes with fourth pinion: fourth pinion radius 0.5 at same height as escape wheel: escape wheel y=1.1, fourth pinion at y=1.1? Fourth wheel at y=1.1, its pinion at y=0.55 (below wheel), meshing with escape wheel at y=0.55 → escape wheel at y=0.55? But escape wheel must mesh pallet fork at y=1.15 and heights must line up: escape wheel at y=0.55, fork at y=0.55? That's low, close to plate 0. Fine: train wheels at y=1.5 (1.25..1.75), their pinions at y=0.85 (0.64..1.06) — meshing with the PREVIOUS wheel... wait direction: barrel (y=0.85) meshes center pinion (y=0.85). Center wheel (y=1.5) meshes third pinion? Center wheel meshes with third's pinion at same height: center wheel at y=1.5 → third pinion at y=1.5. But pinions below wheels pattern differs (barrel at y=0.85 meshes center pinion at y=0.85). Real movements alternate heights... Let's set all gear meshes at y=0.9 (barrel, center pinion, center wheel, third pinion?) hmm but then train wheels at same height as their meshes — real 6497: all train wheels roughly same level with pinions below? No.

Realistic-ish arrangement:
- barrel: y=1.0 (rim band), bottom disc at y=0.35..0.5? Hmm barrel is big diameter, thin band.
- center pinion at y=0.62 (meshes barrel at y=0.62).
- center wheel at y=1.45 (above center pinion).
- third pinion at y=1.45 (meshes center wheel)? center wheel radius 4.0; third pinion radius 0.5 at same height 1.45.
- third wheel at y=2.1 (above third pinion).
- fourth pinion at y=2.1?? Then fourth wheel above at y=2.75, with escape wheel at y=2.75?? That towers. Hmm.

Real 6497: barrel at bottom; center wheel next; third wheel next; fourth wheel above third; escape wheel at top. Alternating like cascade — actually they're same level in Unitas (all wheels coplanar, pinions below). Let's just make ALL train wheels coplanar at y=1.05 (thickness 0.45), and their pinions coplanar at y=0.55 (below), and meshes:
- barrel meshes center pinion: barrel at y=0.55? But barrel is huge — it doesn't need to be at same height as center wheels; barrel band can be at y=0.55 (below center wheel). Barrel bottom disc at 0.35. Mainspring inside at 0.65.
- center pinion at y=0.55 (below center wheel).
- center wheel at y=1.05 meshes third pinion: third pinion at y=1.05 (below third wheel at 1.55?) no wait: each wheel drives next wheel's PINION. So center wheel meshes third pinion: same height. Third wheel (the big disk) above third pinion. So third pinion at y=1.05, third wheel at y=1.62 (above). third wheel meshes fourth pinion: fourth pinion at y=1.62. fourth wheel at y=2.2. escape pinion? Fourth wheel meshes escape pinion: escape pinion at y=2.2. escape wheel at y=2.55?? That puts escape wheel 2.55 high, pallet fork there too. That's fine!

Heights cascade:
- barrel: band at y=0.55 (thickness 0.75: y 0.2..0.95) — bottom disc at y=0.28..0.45. Mainspring at y=0.7 (inside walls, center z? within).
- center pinion: y=0.55 (th 0.42)
- center wheel: y=1.05
- third pinion: y=1.05 (th 0.42)
- third wheel: y=1.6
- fourth pinion: y=1.6 (th 0.42)
- fourth wheel: y=2.15
- escape pinion: y=2.15 (th 0.36)
- escape wheel: y=2.6 (th 0.36: 2.42..2.78)
- pallet fork: y=2.6 (th 0.24: 2.48..2.72) meshing escape wheel ✓
- balance: rim at y=2.75 (torus tube 0.32: 2.43..3.07)? Balance rim must be aligned with pallet/escape roughly (that's the "escapement work" region): balance rim centered y=2.6. Balance staff from plate y=0 to 3.1. Hairspring at y=3.35. Balance cock at y=3.75. OK.

Pallet fork pivot post from plate to y=2.35 with jewel at y=2.4; fork at 2.48..2.72. ✓ Fork pivot at (5.53,-0.85); but escape wheel center at (5.53,-3.45) — fork arms reach from pivot toward escape: arms length 2.6 from pivot (5.53,-0.85) to (5.53,-3.45) — length 2.6 ✓.

Escape wheel teeth at (5.53,-3.45), fork tips within escape radius 0.78 ✓.

Train bridge over barrel+center: needs to span above center wheel (top 1.05+0.25=1.3): bridge at y=1.55..2.15 (top 2.15). But third pinion at y=1.05 (1.14 top?): pinion at y=1.05±0.21 = (0.84..1.26). Center wheel at 1.05±0.25=(0.8..1.3). Bridge from y=1.55 up: leaves gap 1.3→1.55 — arbor columns visible. OK.

Center wheel hub: arbor at center: center arbor cylinder r=0.55 from y=0.2 up to 4.4 (minute hand). Center wheel hub ring around it.

Minute hand on center arbor at y=3.9; hour hand on hour arbor at y=3.7. Cannon pinion at y=3.05, hour wheel at y=3.05 (th 0.45). Hour wheel thickness 0.45 → 2.82..3.27. Hour arbor up to 3.8, hour hand at y=3.5.

Crown & stem: stem axis along x at y=0.75, z=0. Stem r=0.45 from x=15.0 to x=19.2. Ratchet wheel on stem at x=15.6 (gear plane perpendicular to x: extruded gear rotated so axis along x: geometry built in XY extrude +z; rotate geometry so extrusion axis = x: rotateY(PI/2)? If shape built in x-y plane with extrusion along z, then rotate -PI/2 about Y: (x,y,z)→(z, y, -x)? Let me just: gear geometry extrudes along z; to orient axis along x: geometry.rotateY(Math.PI/2)? Then original +z (extrusion) → +x? rotateY(90°): (x,y,z)→(x cos90 + z sin90, y, -x sin90 + z cos90) = (z, y, -x). So extrusion along +z becomes +x ✓. Gear plane x-y → world -z-y. Teeth orientation around x-axis. Good. Ratchet at (15.6, 0.75, 0): teeth radius 1.95. Click at (15.6, 0.75?, z offset? ) — click is a tiny pawl next to ratchet teeth: at (15.0? ...). Put click at (15.75, 0.72, 2.3) oriented? The click sits beside ratchet and rotates; cosmetics. Put setting lever outside: (19.6, 0.72, -2.0).

Also maybe add crown jewel etc. Keep as is.

Shadow catcher: big plane y=-3.2, receiveShadow, ShadowMaterial opacity 0.4. Plate casts shadow onto it.

Explode directions: compute dir = normalize(x, z) of part base position; if length < 1e-3 (center-ish) use (0,0,1). Apply explodeVec = (dir.x*radial, lift, dir.z*radial) where radial = 7? For crown use (1, 1.5, 0) etc. lift: per part config. For parts on plate: lift small (2-4). Keep escape_bridge lift 6, screws 9, jewels 7, labels attached move along.

Actually to avoid label clutter in exploded view — fine.

Now write the code. Also must handle resize. renderer.setPixelRatio(Math.min(devicePixelRatio, 2)).

UI overlay: 
```
<div id="ui">
  <div id="title">UNITAS 6497-1 — 17 Jewels</div>
  <div id="readout">t = 0.00 s · k = 0 beats</div>
  <button id="btn-explode">Explode</button>
  <button id="btn-pause">Pause</button>
</div>
```
Styling via inline styles or a <style> (the spec: "The page has no other HTML" — meaning I shouldn't modify body HTML beyond what I create; creating my own overlay div is fine).

Buttons wire: btn-explode.onclick → toggles target 0/1; btn-pause toggles watch.paused.

Keyboard: 'e' toggles explode; ' ' toggles pause — check e.key === 'e' etc. Avoid when typing? No inputs. Fine.

Button text updates in render loop (or on click): keep simple: update text on click.

Let me now write carefully. Big file (~700-900 lines). Let me draft.

Materials (create once):
```
const MAT = {
  brass: new THREE.MeshPhysicalMaterial({color: 0xd8b45c, metalness: 1, roughness: 0.26, clearcoat: 0.4, clearcoatRoughness: 0.25}),
  steel: new THREE.MeshPhysicalMaterial({color: 0xe8eaee, metalness: 1, roughness: 0.16, clearcoat: 0.5, clearcoatRoughness: 0.2}),
  steelDark: ... color 0x9aa0ac, roughness 0.35
  blued: color 0x3555b0? metalness 0.85 roughness 0.22, clearcoat 0.8
  gold: 0xd9a83f metalness 1 roughness 0.2
  ruby: MeshPhysicalMaterial({color: 0xd4003c, ...}) with transmission
  plateSide: darker, plateTop: perlage
  bridge: stripes
}
```

Ruby: use MeshPhysicalMaterial with transmission: 0.75, thickness 0.9, roughness 0.12, ior 1.76, color 0xc8002e, attenuationColor 0xff2244? attenuationDistance 1.5, clearcoat 1. transparent false? With transmission, set transparent false (transmission handles it). Add small emissive 0x300008? Keep subtle.

Perlage canvas texture:
```
function perlageTexture(): THREE.CanvasTexture
  size 1024; fill #c7cad2? (plate slightly bluish steel) ; draw grid of arcs: circles with random small offsets in rows, strokeStyle rgba(255,255,255,0.25) and shadow arcs rgba(0,0,0,0.22)
  Actually perlage: overlapping concentric scalloped circles. Draw: for rows y step 60, cols x step 60 offset alternate: draw arc circle r=46 stroke gradient. Use radial gradient fills.
```
Simpler: fill base #b9bdc6, then loop grid: draw circle stroke with darker fill slightly left... Look at each: arcs of identical radius overlapping. I'll do:

```
for (let row=-1; row<22; row++){
  for (let col=-1; col<22; col++){
    const cx = col*46 + (row%2? 23:0);
    const cy = row*46;
    const g = ctx.createRadialGradient(cx, cy, 5, cx, cy, 42);
    g.addColorStop(0, 'rgba(255,255,255,0.34)');
    g.addColorStop(0.8, 'rgba(120,124,132,0.25)');
    g.addColorStop(1, 'rgba(60,62,70,0.32)');
    ctx.beginPath(); ctx.arc(cx, cy, 42, 0, 6.283); ctx.fillStyle = g; ctx.fill();
  }
}
```
Wrap-around edges will be cut at 0/1024 border — texture.repeat with wrapping: CylinderGeometry top face UV: top cap UVs are in [0,1] mapping x-z to [0,1]² (three.js CylinderGeometry top cap UVs: mapped from -r..r to 0..1). Non-tiling → edge artifacts at rim, hidden anyway. Set wrapS/T Clamp and no repeat. ✓

Geneva stripes canvas:
```
size 512; for x stripes: base gradient horizontal; vertical bands width ~ 42px alternating lighter/darker with soft edges + subtle noise.
```
Draw with linear gradient across whole canvas? Bands: for i stripes across width: fillRect with color from 0.0..1 alternating by sinusoid: color = lerp(dark, light, (sin(x * freq)+1)/2)... smooth stripes = nice Geneva. Implement: create vertical gradient? Per-column fill:
```
for (let x=0; x<512; x++){ const s=(Math.sin(x*0.055)+1)/2; const c=Math.round(150+90*s); ctx.fillStyle=`rgb(${c+18},${c-6},${c-38})`? ...
```
Geneva stripes on gold-ish bridge: stripes around color (212,175,94): c from 150..230. fillStyle `rgb(c,c*0.86,c*0.6)` roughly gold. Add slight random blur? Skip.

Texture mapping on extruded bridge: UV coords = shape coords; with RepeatWrapping and repeat 0.18? stripes along x? If bridge spans 9mm in shape-x, 0.55mm stripes: repeat.x = 1/0.55 ≈ 1.8/mm — with texture 512 representing one pattern period? Let texture repeat 1 over 2.6mm: repeat = 1/2.6? UV u = shapeX (mm). texture.repeat.x = 0.38 (1/2.6). Stripes in texture run vertically? I drew stripes along x (per-column). texture.rotation? Leave; stripes vertical along bridge's local x. Maybe want stripes along bridge length — whatever looks fine.

Also plate top decal: no decal; plate top uses perlage texture mapped over [0,1] — cylinder top UV spans [0,1] across full diameter: perlage scale ~ r=17mm across 1024px... arc detail r=42px ≈ 0.76mm — realistic perlage size ✓.

Blue screw slots: dark box on head top: width 0.25, depth 1.05? For head r=1.05: slot width 0.3, length 1.5? Hmm head radius 1.05 → diameter 2.1; slot length 1.4, width 0.32, placed on top face (z? y?), oriented random per screw. Screws: head cylinder r=1.05 h=0.35 + slot box on top (y+0.18). All screws at bridge height.

Ratchet wheel shape: teeth 24, module 0.13? Just teeth 22 r=1.9? module 0.17? keep module 0.17*? Let's: module 0.14, teeth 22: r=1.54. teeth dimension: tip 0.85*0.14=0.12, ok.

Balance screws: 5 small cylinders r=0.22 around rim at radius 2.5, gold-ish.

Also barrel needs mainspring inside visible: mainspring tube at y=0.62, r 1.4..3.1. Also barrel "hub": cylinder r=1.35 from y=0.4 to y=1.85. barrel band ring at y 0.55, h=0.75, width r=3.5, thick 0.35? Use open cylinder (thetaLength full) + bottom disc r=3.5 at y=0.4..0.52 + inner rim? Band: CylinderGeometry(3.5, 3.5, 0.75, 72, 1, true) material side, DoubleSide, + bottom torus? Add bottom ring disc: cylinder r=3.5 h=0.12. Inside visible via top opening. Also cap disc at top? Real barrel has top disc with slots; make partial? Keep open — mainspring visible ✓ (that's the fun part).

Mainspring spiral: 5.5 turns from r=1.55 to 3.0, at y=0.66, tube r=0.09, blued/steel color.

Hmm barrel interior width: hub r=1.35; spiral from 1.5 ✓.

Now build gear geometry function with spokes as separate parts in a Group `parts`.

Wheel builder function:

```
function makeTrainWheel({teeth, module, thickness, hubR, innerR, spokes, name}): Group
```
- rim: extruded toothed ring: shape = gear outline (outer with teeth) with hole circle radius innerR*? For center wheel: teeth tip 4.0+... module 0.1: pitch 4.0, tip 4.08, root 3.91. Spokes region: ring from innerR (1.15) to root 3.91. Extrude 0.45.
- hub: cylinder r=1.15? hub radius 1.1 (bore 0.35). CylinderGeometry(1.1,1.1,thickness+0.35) at y=0 (group local). 
- spokes: n boxes: box width 1.15, length innerR..root; BoxGeometry(width= 1.15? orientation: box along radial direction: create geometry BoxGeometry(len, thickness*0.62, width) then position at midpoint along radial, rotate about y.
- arbor collar? small ring at y top.

All children castShadow.

Pinion builder:
```
function makePinion({teeth, module, thickness, name}): Group
```
- gear extrusion (teeth, no hole; small hole 0.3 to allow visual bore? Solid with hole 0.32, depth 0.36). Hole makes shape with hole: hole path circle radius 0.32 — ok.
- collar: cylinder r=0.75, h=0.2 at top? Small collar ring under pinion: cylinder r=1.0? Keep simple: pinion + small collar disc r=0.8 h=0.18.

Escape wheel: 15 teeth, module 0.1, thickness 0.36, spokes 4 width 0.5, hub r=0.7. root radius 0.6? pitch 0.75, tip 0.75+0.085≈0.835, root 0.75-0.09=0.66. Hole radius 0.34 for bore; spokes from 0.35 to 0.6?? Rim is thin (root 0.66, tip 0.835); ring outer 0.835, inner 0.5: spokes width 0.42. Hub r=0.55.

Escape pinion: 8 teeth, pitch 0.4, tip 0.485? radius = 8*0.1/2 = 0.4 ✓ matches userData pinionRadius. ✓

Wheels userData: {teeth, pinion, radius, pinionRadius} — pinion refers to... hmm: "Each train wheel stores its data in userData: { teeth, pinion, radius, pinionRadius } (teeth of the wheel, leaves of its own pinion, pitch radii in mm)". "leaves of its own pinion" — i.e. pinion teeth. So for center wheel: {teeth:80, pinion:12, radius:4.0, pinionRadius:0.6}. ✓ (center's pinion is center_pinion, r=0.6). third: {teeth:75, pinion:10, radius:3.75, pinionRadius:0.5}. fourth: {teeth:80, pinion:10, radius:4.0, pinionRadius:0.5}. escape: {teeth:15, pinion:8, radius:0.75, pinionRadius:0.4}. barrel: {teeth:72, pinion:? barrel drives center pinion — barrel's "own pinion"?? Hmm: "pinion" per wheel — barrel has no pinion (it drives center wheel's pinion). Give barrel userData {teeth:72, pinion:12, radius:3.6, pinionRadius:0.6}? The radius meshing distances: barrel.radius + center.pinionRadius = 3.6+0.6=4.2 ✓. center wheel meshes third pinion: center.radius (4.0) + third.pinionRadius (0.5) = 4.5 ✓. third meshes fourth pinion: 3.75+0.5=4.25 ✓. fourth meshes escape pinion: 4.0+0.4=4.4 ✓. Escape wheel — driven by... escape wheel meshed by fourth (done). Escape also has pinion (drives pallet? no, escape pinion/arbor). Keep escape {teeth:15, pinion:8, radius:0.75, pinionRadius:0.4}.

Placement: barrel center (-7.5,-5.0); center at barrel + 4.2*dir(30°) etc with dirs as planned. Verify distance check code asserts if mismatch >0.01 (console.warn only).

Let me nail positions in code dynamically:
```
const P = {
 barrel: [-7.5, -5.0],
};
center = barrel + dir(30°)*4.2 → compute.
```
Use helper:
```
function placeAlong(from, dist, angleDeg) { return [from[0]+dist*cos(rad), from[1]+dist*sin(rad)]; }
```
center = placeAlong(barrel, 4.2, 30)
third = placeAlong(center, 4.5, -40)
fourth = placeAlong(third, 4.25, 62)
escape = placeAlong(fourth, 4.4, -22)
```
Computed: center = (-7.5+3.64, -5.0+2.10) = (-3.86, -2.90). third = (-3.86+3.45, -2.90-2.89) = (-0.41, -5.79). fourth = (-0.41+4.25*cos62°, -5.79+4.25*sin62°) = (-0.41+2.00, -5.79+3.75) = (1.59, -2.04). escape = (1.59+4.4*cos(-22°), -2.04+4.4*sin(-22°)) = (1.59+4.08, -2.04-1.65) = (5.67, -3.69).

Balance: distance escape->balance should be ~4.9: balance = escape + 4.9*dir toward up-right, e.g. angle 70°: (5.67+4.9*cos70°, -3.69+4.9*sin70°) = (5.67+1.68, -3.69+4.61) = (7.35, 0.92). In-plate radius: sqrt(7.35²+0.92²)=7.4 ✓. Hmm but balance rim radius 2.5 + screws: outer 2.85 — inside plate radius 17 ✓.

Fork pivot: escape + 2.6*dir(70°) = (5.67+0.89, -3.69+2.44) = (6.56, -1.25)?? Wait fork arm should be BETWEEN escape wheel and balance; the fork pivot sits between, arms reach the escape wheel: fork pivot at distance 2.6 from escape toward balance: (6.56,-1.25). Arm extends from pivot toward escape: length 2.6 → tip reaches escape center. Arms width small; balance rim radius 2.5 at balance pos — fork arms pass to escape; fine. ✓

Balance staff at balance pos (7.35, 0.92). Hairspring center same. Balance cock: anchor near plate edge? Anchor at (4.3, 4.9)? Distance anchor→balance ~ 4.3? spread 2.9..3. Fine.

Hour wheel direction: center at (-3.86,-2.90), place hour wheel at direction 155°: hour = (-3.86+5.2*cos155°, -2.90+5.2*sin155°) = (-3.86-4.71, -2.90+2.20) = (-8.57, -0.70). Check in-plate: radius 8.6, + hour radius 4.8 → 13.4 < 17 ✓.

Crown axis along +x at z=0 y=0.75: ratchet at (15.9, 0.75, 0); crown stem from x=14.5 to 19.5. Plate radius 17: stem passes through plate edge region? Stem at y=0.75 (above plate 0..1.6? plate top y=0, so y=0.75 is inside plate vertical span). The stem would intersect the plate near edge — plausibly there's a stem hole. Visually the stem entering the plate at edge = plausible. Ratchet at x=15.5 is inside plate (r=17): ratchet sits on arbor... real watches ratchet inside the plate? Should be inside. Ratchet at (15.2, 0.85, 0), stem from x=15.9? Hmm plate edge at x=17. Stem goes through edge: from x=15.9 to 19.5. Ratchet inside at x=15.5 y=0.85 on same axis — but then stem axis should pass through ratchet center: stem axis at y=0.75? ratchet center y=0.75. OK ratchet at (15.5,0.75,0), radius 1.9 (teeth plane perpendicular x-axis). It occupies z±1.9, y 0.75±1.9 — the plate (extends to x=17) would intersect ratchet bottom at y=0.75-1.9 = -1.15 → ratchet intersects plate edge region. Meh — make ratchet smaller radius 1.6 and plate edge... intersect still.

Alternative: stem axis horizontal at z=0, x from 15.9→19.5, y=0.75. Plateau: ratchet wheel mounted OUTSIDE the movement? No...

Let's just set stem axis slightly above the plate top: y = 1.9? Real stem goes through plate hole. You know, visually intersecting is FINE — the stem passes through the plate edge; ratchet outside the plate: real 6497 actually has stem passing through the case tube... The ratchet and click live inside the movement near the edge; they don't spin here. Put ratchet at (13.5, 1.2, 0) — inside plate, radius 1.5, sitting ON the plate (unrealistic but visible)? Or angle: put crown axis along the movement edge... 

Cleanest visually: crown axis horizontal along +x at y=1.9, z=0; the stem enters the plate from the top edge region (plate top y=0? plate spans y=-1.6..0; stem at 1.9 doesn't enter plate). Hmm.

You know what — real Unitas 6497 crown/stem: stem goes through the plate (plate has stem hole), crown outside. For the model: plate edge at x=17; stem from x=16.5 (starting inside) to x=19.8, at y=0.55; ratchet wheel at x=15.6 with teeth radius 1.55 (y from -1.0..2.1)... intersecting plate edge... 

Simplify differently: plate has a notch? No. Let me just make stem from x=16.8→19.6 and ratchet OUTSIDE at x=17.9... no, ratchet is an internal movement part.

OK alternative accepted: ratchet wheel at (15.4, 1.5, 0) — sitting above plate top (y=1.5) on its stem; plate edge at x=17 is beyond its center; ratchet radius 1.5 → x from 13.9..16.9, y from 0..3.0, z±1.5: overlaps plate region x<17 at y<1.6 → intersection with plate side near edge. Looks like ratchet sits against plate edge — plausible-ish (the plate has a recess). Eh.

Better: make stem axis along +x at y=1.55 (= above plate top 0) entering the movement? Visually plate edge bevel leaves notch. Honestly, I'll do the simple thing: stem axis at y=0.9 passing via a plate cutout — can't cut easily (could extrude plate with hole: plate Shape with hole at stem location!! easy: plate as extruded rounded/circle shape with a rectangular hole near x edge). That's the clean solution: plate = ExtrudeGeometry (circle r=17 with hole rect x=16..17.8, z=-0.55..0.55) rotated to lie in x-z, thickness 1.6. Then stem passes through the hole cleanly. 

Plate top needs perlage texture: ExtrudeGeometry top UVs from shape coords (like bridges) — perlage canvas with repeat ~ 1/4? UV in mm: set texture repeat 0.25 with RepeatWrapping, pattern size ~4mm period? The canvas perlage pattern is 1024px with circles Ø~84px (~0.84mm at repeat 0.25?): repeat 0.25 means 1 texture period = 4mm; circles (84px/1024 of period) ≈ 0.33mm — bit small; use repeat 0.1: period 10mm; circles ≈ 0.8mm ✓ matches earlier estimate.

Circle with hole extrusion: Shape absarc(0,0,17,0,2π) + hole Path absarc? No — stem hole: rectangle at edge: path: rect x from 15.5..17.2 (within edge), z from -0.5..0.5. Hole path: use ShapePath. Hole as closed Path: moveTo(15.5,-0.6) lineTo(17.4,-0.6) lineTo(17.4,0.6) lineTo(15.5,0.6) close — but hole must be inside the circle: circle extends to x=17: x max of hole = 17.4 > 17! Hole would poke out the edge. Real: stem hole is a notch at edge. Use notch instead: make the plate shape scalloped: create outline with arc but skip section... complicated. Simpler: skip cutout; let stem cross plate edge with the stem ALSO having a short collar at plate edge (a "stem tube" collar cylinder r=1.5 h=2.2 at x=16.9, y=0.55). Looks like the stem boss coming through — acceptable visual.

Enough. Let me also double check the third/fourth/fourth wheels on top in y vs hairspring/balance: balance rim y=2.6, hairspring 3.3, cock at 3.65+... wait balance cock must be ABOVE hairspring: cock top y=3.7? Hairspring at y=3.35 (tube 0.07). Cock plate thickness 0.5 at y 3.55..4.05. Stud at y 3.35..3.6 (small gold post at stud position on cock? Stud is on cock tip holding hairspring). Stud cylinder r=0.22 gold from y=3.25 to 3.55 at stud pos (6.32? recompute stud position with balance at (7.35,0.92)): direction of spiral tail — let's set hairspring spiral outer end angle θ0 such that the tail points toward anchor of cock. Choose spiral θ_start=0, θ_end = -5.5 turns = -34.6 rad... outer end orientation is angle at "end"? If spiral drawn for i in 0..N with θ from 0 to 6.3*turns, the outer end at θ_end. To place tail toward anchor direction (anchor at (4.3,4.9), balance at (7.35,0.92): tail direction = anchor - balance = (4.3-7.35, 4.9-0.92) = (-3.05, 3.98), angle = atan2(3.98, -3.05) ≈ 127°). θ_end = 127° ≈ 2.21 rad. Spiral: θ from 2.21 - 2π*5.5 to 2.21 (increasing). r from 0.55→1.9 over turns. Fine — or easier: ignore tail; stud floats near spiral outer end; hairspring includes a small straight tail segment toward the stud: build spiral points + extend with 3 points continuing outward toward anchor. Manageable: points along spiral, then final points: outer end + heading toward anchor direction, 3 points beyond up to stud. But the spiral's outer end angle (θ_end) must be positioned so tail reaches the stud: stud placed along that direction at radius 2.05. OK:

```
const endAng = Math.atan2(anchor.z - balance.z, anchor.x - balance.x);
points: for i 0..N: θ = endAng - (i/N)*(2π*5); r = 1.9 - (i/N)*(1.9-0.62)?? 
```
Let me parametrize: θ goes from endAng down to endAng - 2π*5 (5 turns) as radius shrinks from 1.9 → 0.6. Points: outer end at (r=1.9, θ=endAng). Then tail: continue from outer end outward... the tail extends from the outer end outward toward the anchor: add points from r=1.9 → r=2.5 at θ=endAng (3 points). Total N = 5*72 = 360 segments. ✓ 

Cock direction: from anchor (4.3,4.9) through balance (7.35,0.92)? Cock is a plate extending from anchor to stud: from (4.3,4.9) to (7.35+2.0*cos(endAng)?). Hmm wait anchor should be BEYOND balance relative to stud? Balance cock anchored near plate edge (4.3,4.9) — direction anchor-balance: (4.3-7.35, 4.9-0.92) = (-3.05, 3.98) points NW — fine.

Cock extrusion: length = distance(anchor, studPos) + 1.2 margin; width 1.9; with a finger hole at balance? Real cocks have an arch over the hairspring; simplified: narrow plate from anchor to stud region, with the balance staff ARROW? Keep plate covering anchor→(balance+1.0 toward anchor). Shape: rounded rectangle oriented from anchor to mid-gap. Simplify: cock shape = rounded rect (length L, width 1.75) drawn in local XY (x along cock axis) with circle hole at position of balance staff (local). Compute local transform: cockGroup.position = anchor mid... Let me construct cock in local space: cockGroup at (anchor) rotated such that local +x points from anchor toward balance. Local: anchor at origin, balance at local (d, 0, 0) where d = distance(anchor→balance). Shape: rounded rect from x=-1.2 to x=d+2.0, y=-0.9..0.9, with hole at (d,0) r=0.62. Extrude 0.5. Then cockGroup.position.set(ax, cockY, az); rotation.y = atan2? In three.js rotation.y = atan2(dirX? let's: local +x → world dir (dx, dz). rotation.y = atan2(-dz? ... For a vector (1,0,0) rotated by rotation.y θ: (cosθ, 0, -sinθ). Want (dx, 0, dz) normalized. So cosθ=dx, sinθ=-dz → θ = atan2(-dz, dx). ✓

Stud: gold cylinder r=0.24 at stud pos, from y=3.25 to 3.6. Hairspring tail points toward stud; stud near tail tip (r=2.1). Stud pos = balance + 2.1*dir(endAng). ✓

Hairspring pivot at balance staff: hairspringGroup.position = (bx, 3.28, bz); rotation none (breathe via scale). Connected: a small "stud post"? fine.

Balance group: at (bx, 0, bz): rim torus center at y=2.6; arms; hub; screws; plus staff? staff is part of other? Balance staff: include in balance_wheel group (cylinder r=0.34 from y=0.6 to 3.2). Top of staff has small post for hairspring? Add post r=0.3 y=3.05..3.3 static (part of hairspring group? make "stud" the hairspring anchor... no). Keep: balance staff (part of balance group) extends to y=3.15, hairspring centered 3.28, spring-support post? fine.

Pallet fork group at pivot (px, 0, pz) with children at local coords; basePos = (px, pz); rotation.y around pivot: fork rotation about pivot (5.67-2.6... compute). Pallet arms extend from pivot toward escape wheel: local direction toward escape wheel center. Group rotation.y = angle of fork geometry + palletAngle. Let's define fork geometry NOT rotated (arms along +x local), then set group's rotation.y = baseRot + palletAngle where baseRot orients +x toward escape wheel from pivot. Rotation.y for local +x → world dir (dx,dz): θ = atan2(-dz, dx).

dir(fork→escape): escape - pivot = (5.67-6.56, -3.69+1.25) = (-0.89, -2.44)?? wait recompute: balance at angle 70° from escape: balance = escape + 4.9*(cos70, sin70) = (5.67+1.68, -3.69+4.61) = (7.35, 0.92) ✓. Fork pivot = escape + 2.6*dir(70°) = (5.67+0.89, -3.69+2.44) = (6.56, -1.25). dir(fork→escape) = (5.67-6.56, -3.69+1.25) = (-0.89, -2.44), angle = atan2(-2.44, -0.89) ≈ -110° (pointing down-left). Length = 2.6 ✓ good (=2.6 matches distance).

Balance at (7.35,0.92) with rim radius 2.5+0.32 = 2.82: extends to (7.35+2.82, 0.92+2.82) = (10.17, 3.74) ✓ inside 17.

Cock anchor at (4.3,4.9) — check distance to plate edge: (4.3²+4.9²)^0.5 = 6.5 ✓ inside 17. Stud at balance + 2.1*(cos(127°), sin(127°)) = (7.35+2.1*(-0.602), 0.92+2.1*0.799) = (7.35-1.26, 0.92+1.68) = (6.09, 2.60). Distance to center 6.8 ✓. Cock: from anchor (4.3,4.9) to stud (6.09,2.60) — length 3.7 ✓.

Esc bridge at escape: small bridge spanning escape pivot: rounded rect length 2.6 width 2.2 centered escape+(0,-?) place centered at escape, slight offset toward fork? Place escape_bridge centered over (5.67,-3.69) at y=3.15? Escape wheel top at 2.78; bridge at 2.85..3.1; jewel_7 on it. Screw on it. Shadow issues fine.

Hmm wait — the escape bridge might intersect pallet fork area (fork pivot at (6.56,-1.25), arms at y=2.48..2.72 running toward escape center (5.67,-3.69). Escape bridge at y=2.85 h=0.25 would cross fork arms region? Fork arms at local y 2.48..2.72; bridge bottom 2.85 — OK clears.

Also pallet fork, balance staff region near escape bridge: balance staff at (7.35,0.92) tall r=0.34 — fine.

Now bridge covers barrel + center region... barrel at (-7.5,-5.0), center at (-3.86,-2.90), direction 30°, length from barrel to center 4.2. Bridge along same direction: local x from barrel position -? Let's place cock bridge group at barrel pos; rotation.y = atan2(-sin30, cos30) = -30°; bridge shape local: from x=-1.9 to x=6.1 (encompassing barrel at local 0 and center at local 4.2 plus margins), width 5.4 (y -2.7..2.7), with holes at barrel (local 0,0) r=1.45 and at center (local 4.2, 0) r=1.55. Height: y 1.55..2.15. Holes in extrusion via shape holes — with ExtrudeGeometry holes: circles at (0,0) and (4.2,0). Note shape y → world -z: shape y=0 line → world z=bridgeCenter... shape y positive → -z. Hole positions (4.2,0) → world pos: rotateY(-30°): local (dx,0,dz_local) → world (dx cos(-30)+? ... Let's trust three.js.

Bridge top decal: plane sized 8x5 rotated -PI/2 about x... but bridge is rotated -30° about y — decal plane must rotate same. Instead of decal plane, apply stripes texture directly to bridge material; engraving: small plane placed as child of bridge at local (x=2.1, y=top+0.01, z=0) rotated -PI/2 about x (with same y rotation inherited). Engraving plane 5.5 x 1.9 at bridge center-height 2.16 top. 

Engraving canvas: 1024x360, transparent bg? transparent bg with dark gold text — text color dark bronze #4a3a20 engraved look (light text on dark? engraved = shadowed). Use text in dark + highlight offset for engraved effect. Draw:
```
ctx.font = 'bold 84px Georgia, serif'; fillStyle 'rgba(60,45,20,0.9)'; fillText centered lines: 'UNITAS 6497-1' / '17 JEWELS' / 'SWISS MADE'
```
transparent canvas → texture with alphaTest? Use transparent:true.

Width of bridge 5.4 across; holes 1.45+2*? barrel hole r=1.45 → covers 2.9 of width 5.4; center hole 1.55. Bridge shape from -1.9..6.1 local x.

Bridge holes also need the arbor to pass through — barrel arbor top spikes? barrel arbor static? Arbor = barrel arbor ("arbor" part): cylinder r=0.5 from barrel bottom y=0.15 to y=2.0, with top gold cap? Static position at barrel center; barrel group (barrel body) rotates around it ✓.

Center wheel hub: center wheel rotates around center arbor — center arbor part (not in required names... "arbor" naming: use "arbor" for the barrel arbor; center arbor = separate part? The list: arbor is one entry; adding extra named parts fine ("including" — at least). I'll name "arbor" = barrel arbor (static), "center_arbor"? Honestly simpler: "arbor" = the center arbor? Hmm — "barrel... 'arbor' ... " listed order suggests: mainspring_barrel, mainspring, arbor — sequence for barrel! So arbor = barrel arbor (static). ✓

Screws on bridges: screw_1 at local (-0.8? , 1.6?) ... place screw_1 at bridge local (-1.0, 0, 1.9): world offset along bridge frame. Simplest: add screws as children of bridge group at local coords; their world pos moves with explode. Their userData basePos/dir: For explode, compute explodeVec at build time from world position: dir = normalize(worldPos - origin). Screws on bridge move with bridge up — but as separate parts they should explode separately; fine — they float up 9f from basePos (local position within group...). 

Hmm — complexity: parts inside exploding groups. Better: FLAT parts list, no parent-child for explode-animated parts: every part is a top-level child? That's cleaner for explode. But then labels/screws as separate parts positioned in world — fine. Let me flatten: every part is a top-level object in `scene`, local pos = basePos. Bridges and cock/decals/screws/jewels as top-level. Hubs? Train wheel groups separate (they don't rotate together with arbor? train wheels rotate around center arbor: rotation.y animates around the wheel's own origin (position at wheel center) ✓ all wheel parts rotate about their own axes (y is centered: group at (x,0,z), children centered local (y heights absolute). Rotation about group's local y at its position ✓.

Mainspring: rotation about barrel center; mainspring_barrel: rotation too.

Minute hand group at center arbor basePos=(center.x,?,center.z), children geometry built pointing +x with base rotation... wait hands: build hand geometry pointing along +x local, then handGroup.rotation.y = PI/2 - angle each frame ✓. Hand group at (cx, handY, cz). Hand geometry extruded along z then rotated? Build hand geometry in x-z plane: ExtrudeGeometry in shape XY, rotate x -PI/2 (shape y → world -z? rotateX(-90°): shape (x,y) → (x, z_height? ...). Points: shape (x,y) extruded along +z by depth d. After rotateX(-PI/2): (x,y,z)_local → (x, z, -y)?? rotation about x by -90°: y' = y cos(-90) - z sin(-90) = z; z' = y sin(-90) + z cos(-90) = -y. So shape x→x, shape y→world z... wait shape y becomes world -z? z' = -y: shape y → world -z ✓ (like bridges). Extrusion z → world y ✓ (up). So hand shape (x along hand direction, y across) + extrude 0.2 → rotate to lie flat, extrusion up 0.2. ✓

Hands' geometry: minute hand: tip length 11, base width 1.15, tail 2.2 back. Hour: tip 8, width 1.6, tail 1.8.

Minute hand base rotation replaced each frame (PI/2 - angle). At angle=0 hand points +x?? Wait check: with rotation.y=PI/2 and local +x → world (cos90,0,-sin90)=(0,0,-1) = -z = 12 o'clock ✓.

Hour hand at hour arbor (-8.57,-0.70).

Now the escapement "work": animated: escape rotation.z? rotation.y = -escapeAngle; pallet rotates; balance rotates. Hairspring breathing. ✓

Now check escape wheel meshing with fourth pinion distance: fourth center (1.59,-2.04), escape center (5.67,-3.69): delta (4.08, -1.65); distance sqrt(16.6+2.7)=4.4 ✓ = fourth.radius(4.0) + escape.pinionRadius(0.4). ✓ Wait — mesh relation: "fourth wheel drives escape PINION": fourth.radius (4.0) + escape.pinionRadius (0.4) = 4.4 ✓. And fourth pinion radius 0.5 meshing third wheel radius 3.75: distance 4.25 ✓ (third to fourth direction 62° ✓).

But the fourth pinion at y=1.6 spins with fourth wheel; escape pinion at y=2.15? Wait I had cascade: fourth pinion at y=1.6 (meshes third wheel at y=1.6). Fourth wheel at y=2.15 (above). Escape pinion at y=2.15 (meshes fourth wheel at y=2.15) ✓. Escape wheel at y=2.6. Escape wheel pinion... the escape wheel carries the escape pinion? The escape wheel has pinion? Typically escape wheel and escape pinion are separate (balance staff carries escape pinion? In 6497-1: the escape wheel is driven by the fourth wheel via pinion, and the escape wheel carries the pallets? Hmm. In 6497, escape wheel drives... whatever: follow task's formula: escape(t) relates to fourth via fourth.teeth/escape.pinion = 10. So escape pinion meshes fourth wheel ✓ and the escape pinion is on the escape wheel's arbor (rotates with it).

Escape wheel y=2.6; balance fork at y=2.6; balance at y=2.6 rim. Nice coherent.

Static parts heights: jewels lower at y=0.2, etc.

Rails? Ratchet/click/setting lever static — but "setting_lever" during setting? Just static decor.

Crown/stem/ratchet/click/setting_lever are "parts"; explode along +x with their parts.

Now jewels precisely (17):
1: barrel bridge top at local (localX 0, z=2.0?) place at hole edge: world barrel + rotated offset (0, +1.75) in bridge local... simpler: jewel placed in world coords: at barrel pos + dir30 rotated... let me just place jewels in world positions manually: 
1 barrel bridge jewel: world barrel + (1.9 in bridge-local-x? no...). I'll position jewels via bridge group local coordinates as children... but flat explode list. Alternative pragmatic: jewels placed as scene-level objects positioned next to pivots on plate where visible:
1 barrel: at barrel center + offset (0, 0, 1.7) world? On the barrel bottom? visible spot: side at (barrel.x+0, barrel.z+1.9) plate level y=0.18 — but bridge covers barrel area (bridge width 5.4 covers z barrel.z±2.7) — jewel on plate hidden under bridge. Put jewel ON the bridge next to barrel hole: world pos barrel + (1.9*cos30-1.9*sin30? ...) — fine, compute: jewel world = barrel + R*rotate(offsetLocal, -30°). Local offset (xLocal=0, yLocal=2.0) → world: x = barrel.x + (0*cos(-30°) + 2.0*sin? ... rotate (x,y) by θ=-30° in plan (x,z): (x cosθ - y sinθ?, ...). In world: local (dx, dz) → world (dx*cosθ + dz*sinθ? ...) Let me not hand-compute; in code: 
```
const jx = barrelX + Math.cos(BR_ANG)*dxL - Math.sin(BR_ANG)*dzL? 
```
Rotation about y by θ: world (x', z') = (x cosθ + z sinθ, -x sinθ + z cosθ)?? Rotation matrix about y: x' = x cosθ + z sinθ; z' = -x sinθ + z cosθ. With θ = -30°? Bridge rotation.y = θb such that local +x → world (cosθb, 0, -sinθb) (matches three.js rotation about y). We want local +x → dir 30° in world (x,z) = (cos30, sin30). So cosθb = cos30, -sinθb = sin30 → sinθb = -sin30 → θb = -30°. ✓ world pos of local (dx,dz): x = bx + dx cosθb + dz sinθb; z = bz - dx sinθb + dz cosθb. ✓ code this.

Jewel positions on barrel bridge (bridge-local coords): jewel_1 at (-0.7, 2.05) (near barrel hole edge; bridge extends x -1.9..6.1, width ±2.7: 2.05 < 2.7 ✓), jewel_3 at (4.2? covered center hole r=1.55 → local center=4.2, too; place (4.2+2.1, 2.05) = (6.3, 2.05) beyond bridge end 6.1 → jewel_3 at (3.1, 2.0)? That's between holes: barrel hole r=1.45 (x -1.45..1.45), center hole r=1.55 (x 2.65..5.75) — gap x 1.45..2.65 width 1.2 < jewel 0.9. Place jewel at (1.9, 2.1) (edge) — overlaps hole? hole edge x=1.45 — jewel r=0.85 at x 1.9 spans 1.05..2.75 → overlaps center hole (starts 2.65) slightly. Fine/nice (real jewels sit half on hole edge). OK jewel_3 at (2.0, 2.1).

Jewels 4-17:
4 center lower bushing plate (hidden under wheel at center): (center.x, center.z) y=0.18
5 third lower: (third.x, third.z) y=0.18
6 fourth lower: (fourth.x, fourth.z) y=0.18
7 escape bridge top jewel: escape world + (0.7? , 1.35)? escape bridge width 2.2 centered escape... jewel at escape + (1.25, 0.6) y=3.0? bridge at y 2.85..3.1: jewel at y=3.12 world (escape.x+1.25? bridge extends ±1.3... (escape.x+1.0, escape.z+0.9) outside bridge edge → compute bridge-local? escape bridge aligned to x-axis (no rotation): place center at escape, width 2.6 (x ±1.3) height along z ±1.1 → jewel at local (0.75, 0.75) y=3.32 (center-height 3.2+? set bridge y-range 2.85..3.1, jewel at y=3.15). ✓
8 pallet fork pivot jewel: at pivot (px,py,pz) y=2.5? fork arms at 2.48..2.72 (thick 0.24). Jewel under fork at y=2.4 (ring r=0.8). ✓ fork rotates above it? Fork must rest ON jewel — jewel at y=2.44, fork arms y 2.5..2.74, fork pivot disc y 2.35..2.75 around jewel. Fine.
9 balance lower bushing plate: balance pos y=0.18 (hidden under balance staff? balance staff r=0.34 passes through plate... balance staff extends from y=0.55 up; jewel below it on plate — hidden partially). OK y=0.2.
10 hour wheel lower: hour pos y=0.18 (hidden under hour wheel hub? hour wheel at y=3.05 floats above plate — NOT covered... lower jewel under floating hour wheel — between plate and hour wheel-bottom (2.82): visible region! Nice — hour wheel at y=3.05 floats with arbor shaft going down to plate: arbor cylinder r=0.4 static? No — arbor rotates with wheel (arbor must rotate). Arbor is a part of the hour wheel group (cylinder r=0.45 from y=0.2 to 3.6). Lower jewel at y=0.18 static ring — arbor passes through it ✓ looks great.
   Wait but the arbor rotates and jewel static — that's correct physics ✓ nice detail.
11 hour wheel upper jewel: at hour pos y=3.35 (above hour wheel top 3.27? thin ring at y=3.3 sitting around arbor — rotates? static — nice detail).
12 center wheel upper jewel: center pos y=1.42 (center wheel top 1.30, ring visible around center arbor over wheel? center arbor passes through hub r=0.55; jewel ring r=0.95 at y=1.55? place y=1.5).
13 balance cock jewel: on balance cock top near staff: cock local coords center (d,0); place jewel at local (d-1.1? maybe near staff edge) world: cock.localToWorld(d-1.3, 0)?? Just place jewel in cock-local at (d - 1.15, 0.55) y=top+0.1. Computed at build.
14 barrel upper jewel: top of barrel hub: at barrel pos y=1.9? hub top at 1.85; static jewel ring at y=1.92 on barrel hub — barrel hub rotates around arbor... jewel static floating above hub top: slight offset look acceptable. Hmm — actually make barrel hub separate? barrel hub rotation is invisible (round cylinder). Put the jewel on the barrel hub center as if jewelled into hub cap: y=1.88, r=0.95 ring — barrel hub radius 1.35 → jewel sits on hub cap, static over rotating hub: visually the jewel "cap" sits on hub. Slight motion artifact at 2.5 ticks... hub is round, no visible rotation, fine.
15 barrel/center bridge jewel: jewel_2 at center bridge hole (center pos) y=2.2? Bridge holes r=1.55: jewel at bridge top ON the hole ring? jewel at local (4.2, 0.9) y=2.18? bridge y-range 1.55..2.15: jewel y=2.22. On bridge top ✓. But jewel over center hole → jewel would block arbor view... real bridges have jewel bearing in hole edge. jewel at hole edge (local (4.2-1.55+0.3?, ...)) whatever: jewel_2 at cock-local (3.15, -0.4)? Ugh. jewel_2: bridge top at local (4.2, -1.95) (near center hole edge, away from center? hole r=1.55, so local (4.2,-1.95): distance from hole center = 1.95 > 1.55 ✓ sits on bridge surface below hole edge). y=2.22.
Hmm wait bridge hole at center with jewel at 1.95 from center — bridge half-width is 2.7 → jewel spans 1.1..2.8 → slightly over edge. Move to (4.2,-1.7): spans 0.85..2.55 ✓.
16: escape upper jewel: escape pos y=2.85? escape wheel top 2.78 — static ring at y=2.86 around escape arbor? escape arbor rotates with wheel... jewel static over it like barrel — acceptable. Actually put jewel_16 as pallet fork jewel? No, that was jewel_8. Let me restructure to keep jewels visible distinctly:
1 barrel bridge (near barrel hole)
2 bridge (near center hole)
3 bridge (gap, between holes)
4 center lower plate (hidden)
5 third lower plate (hidden)
6 fourth lower plate (hidden)
7 escape bridge top
8 pallet fork pivot (on post) ✓ visible
9 balance lower plate (hidden)
10 hour lower plate (visible)
11 hour upper (visible)
12 center upper (visible over wheel)
13 balance cock top (visible)
14 barrel hub top (visible)
15 crown stem pivot?? Use ratchet wheel pivot: ratchet pos (15.4,0.75,0): static jewel ring at x≈15.35? Ratchet rotates... jewel at (15.4,1.9?) hmm ratchet top at y=0.75+1.5? no ratchet plane is perpendicular to x; axis at y=0.75; ratchet surface y? The ratchet is a wheel in y-z plane; jewel at ratchet center would block stem. place jewel at (15.55, 2.0, 1.4)? attached to nothing... skip. Alternative: jewel_15 at barrel bridge third hole?
Let me do jewel_15 at barrel hub top inner edge? no.
15: ratchet wheel side jewel: place a jewel on plate edge under ratchet? Ratchet bottom at y... ratchet plane is perpendicular x-axis at x=15.4, spinning about that x-axis; it doesn't occupy y much (it's a thin wheel). Ratchet plane spans y=0.75±1.5=(-0.75..2.25)?? Wait ratchet plane: axis along x at (15.4, 0.75, 0): plane spans y 0.75±1.5 and z ±1.5 — it intersects plate (plate spans x -17..17 at y -1.6..0: ratchet bottom y=-0.75 < 0 exists in plate region x 15.4... but ratchet plate region x=15.4 < 17 → intersection with plate edge ✓ visual intersection— acceptable as "ratchet in a recess"? Eh, acceptable.

Simplify jewel_15: on escape bridge near screw: escape.local (-1.0, -0.6) y=3.15 ✓.
16 setting lever pivot jewel: at setting lever base (19.3, 0.55, -1.8)? wait shape... setting lever is a small cosmetic piece outside plate edge? Place at (17.9, 0.85, -2.3) with jewel? decorative. OK: jewel_16 at setting lever pivot world pos y=1.02.
17 hour arbor side? final: hour jewel_17 at (hour pos + (3.5, 0)) on plate top — a decorative plate jewel? That looks odd (random jewel in open plate). Hmm. Real 6497 has 17 jewels at: barrel 2, center 2, third 1? second? Let's do known pivots instead of worrying: 17 above fits realistically.

Wait I have:
1 bridge/barrel hole edge
2 bridge/center hole edge
3 bridge gap
4 center lower
5 third lower
6 fourth lower
7 escape bridge top
8 pallet pivot post top
9 balance lower
10 hour lower
11 hour upper
12 center upper (over center wheel top hub)
13 balance cock top
14 barrel hub top
15 escape bridge lower
16 setting lever pivot
17 ??? — 17: escape? "17 jewels (at the pivots)" — jewel at balance staff top: balance staff passes through cock? balance staff top y=3.15; cock at 3.55..4.05 — gap. jewel_17 at (balance.x, balance.z) y=3.18?? Floating? balance staff sticks to 3.15 — jewel at 3.3 around it (over balance staff top just above hairspring 3.28)... overlap with hairspring (outer r=1.9; jewel ring r=0.95 at center — hairspring inner radius 0.62 overlaps jewel ring?? hairspring inner at 0.62, jewel ring inner radius ~0.55 → collision). Move jewel_17 to pallet-ish? Let's: jewel_17 = balance upper jewel ON cock at balance pivot pos: at (bx, bz) y=4.08 (top of cock, above staff) — staff top 3.15; gap 3.15..3.55 empty — jewel at 4.08 floats at cock top over staff... Hmm cock has hole at balance (r=0.62) for staff — jewel at y=4.05 would be INSIDE the hole covering it — fine (real: balance staff passes through jewelled hole in cock, jewel at hole). Put jewel_17 at balance pos y=4.06, INSIDE hole — sits at cock top over staff? The staff top is at 3.15, cock hole spans from y 3.55..4.05, jewel at y 3.95 ring r=0.95 — staff ends below; jewel floats in hole — visually like a red jewel in the cock over the balance pivot ✓ acceptable. Real: yes, balance pivot has top jewel in cock ✓.

Good enough. Note some jewels (4-6,9) hidden — acceptable ("at the pivots" ✓).

Now jewel visual: group: chaton ring: torus? gold ring: TorusGeometry(0.78, 0.18) at y=0? Jewel cylinder r=0.62 h=0.34 at center. Top face red translucent. Also tiny collar? fine. Jewels get flat explodeVec = (dir.x*6, 7, dir.z*6).

Screws (8): screw_1, screw_2 on barrel bridge: local (-1.35, ±1.6)? barrel bridge width ±2.7; barrel hole r=1.45 at local (0,0); place at (-1.3, -1.55) and (-1.3, +1.55)? bridge starts x=-1.9: -1.3 within ✓. screw_3, screw_4: cock tips: anchor end: cock local (-0.6, 1.35?) width ±0.9 → (-0.55, +0.55)?? bridge width 1.8 half 0.9; holes at local (d,0) r=0.62. Place 2 screws at local (-0.55, 0) and (d+1.55, 0) (tail end). Compute world from cock group.
screw_5: escape bridge: local (-0.85? , 0.75).
screw_6: plate decorative at (12.5, 10?) inside plate radius... plate r=17: (12, 6)? dist 13.4 ✓. screw_6 at (12.0, 6.0).
screw_7: (-13, -8)? dist 15.2 ✓ r=17 edge ok... plate radius 17: dist 15.2, screw r 1.2 → 16.4 < 17 ✓.
screw_8: (-13.5, 6.5)? dist 15.0 ✓.

Screw group: head cylinder r=1.15 h=0.4 + slot box? blued. Slot dark box 1.5 x 0.5? Slot: box (1.5, 0.06, 0.34)? Wait slot should cut into head: visually a dark box on top face: box (1.45, 0.1, 0.3) dark #111 at y+0.22. castShadow.

Plate screws orientation random.

Now explode explodeVec for screws: up 10f + radial 4f. Screws ON bridges: should explode together with bridge? Task says every part moved away along its own direction — screws just go up 10f, fine.

Ratchet/click/setting lever: cast shadow.

Time to write code. Also note: "The render loop calls step(min(delta, 1/30)) when not paused."

Also window.__watch must exist early; ensure __ready after first frame.

Test edge: step(large) e.g. step(1000) → balance etc. from t; fine.

Now the code. Let me write it carefully with types.

```
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
```

Renderer:
```
const renderer = new THREE.WebGLRenderer({antialias: true, powerPreference: 'high-performance'});
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.outputColorSpace = THREE.SRGBColorSpace; // default
document.body.appendChild(renderer.domElement);
```
(There's r152+ outputColorSpace default SRGB.)

Scene, camera, controls.

Env: pmrem from RoomEnvironment:
```
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
```
RoomEnvironment constructor in latest three: `new RoomEnvironment()` (renderer param deprecated/unused). Check: examples use `new RoomEnvironment( renderer )` in older; newer: no args. `new RoomEnvironment()` should work across versions? In r150+ signature RoomEnvironment(). Fine.

Background: scene.background = new THREE.Color(0x0e1116);

Lights as planned.

Now big helper functions. Gear shape:

```
function gearShape(teeth: number, module: number, innerR: number): THREE.Shape {
  const pitch = module * teeth / 2;
  const root = pitch - module * 0.82;
  const tip = pitch + module * 0.78;
  const pa = Math.PI * 2 / teeth;
  const shape = new THREE.Shape();
  for (let i = 0; i < teeth; i++) {
    const a = i * pa;
    const a1 = a + pa * 0.14, a2 = a + pa * 0.38, a3 = a + pa * 0.62, a4 = a + pa * 0.86;
    // root arc start
    const sx = Math.cos(a - pa*0.14), sy = Math.sin(a - pa*0.14); // previous root...
```
Hmm let me do cleaner loop:

```
for i in teeth:
  a = i*pa
  // points at:
  root arc from a+0.06pa to a+0.34pa
  flank to tip at a+0.44pa
  tip arc a+0.44pa..a+0.60pa
  flank down to root at a+0.70pa
  root arc until next a+pa... next tooth's first point.
```
Points sequence per tooth (start at tip? ):
```
moveTo first point
for i:
  a = i*pa
  P1 = polar(root, a+0.06*pa)
  P2 = polar(root, a+0.34*pa)
  P3 = polar(tip, a+0.42*pa)
  P4 = polar(tip, a+0.58*pa)
  P5 = polar(root, a+0.70*pa)
  lineTo each
```
Then closing: after last tooth, lineTo first point → shape.closePath. The root arcs between P5 (a+0.70pa) and next P1 (a+pa+0.06pa) are straight lines but nearly circular since arc spans 0.36*pa ≈ 6-20° — chord vs arc error negligible at these radii? chord across 20° at root radius 0.66 (escape wheel): sagitta = r(1-cos(10°)) ≈ 0.66*0.015=0.01 — negligible ✓. For big wheels root 3.9, 20° chord sagitta 3.9*0.015 = 0.06 — fine.

Hole: shape.holes.push(new THREE.Path().absarc(0,0,innerR,0,Math.PI*2,true)) — wait innerR hole: for train wheels the spokes area is a hole in the rim; but then spokes are separate boxes. Good.

```
function gearGeo(teeth, module, thickness, innerR, pocketR=0) 
  const shape = gearShape(...); shape.holes.push(hole);
  const geo = new THREE.ExtrudeGeometry(shape, {depth: thickness, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.05, bevelSegments: 2, curveSegments: 36});
  geo.rotateX(-Math.PI/2); // now extrusion along +y? rotateX(-90): z→y. Extrusion 0..depth along +z→ world y. shape y (outline) → world -z. Teeth orientation mirrored vs +x... whatever.
  // center vertically: geo.translate(0, ?, 0)
```
Wait rotateX(-PI/2): (x,y,z)→(x,z,-y). Extrusion z from 0..d → y 0..d above base ✓. Shape y → world -z: teeth angle pattern mirrored — orientation fine.

Center geometry: geo.translate(0, -thickness/2, 0)? Then y from -thickness/2..thickness/2 (but bevel adds beyond 0 and d? bevelThickness adds above and below: total height thickness+2*bevelThickness). Fine: translate(0, -thickness/2, 0).

For pinions: innerR = 0.28 (small hole). For train wheels: innerR = 1.15, spokes added.

Spoke helper:
```
function spokes({n, innerR, rootR, width, height, mat}): Group
  for i in 0..n-1:
    const spoke = new THREE.Mesh(new THREE.BoxGeometry(rootR - innerR + 0.4, height, width), mat)
    // along +x, rotated
    spoke.position.set((innerR + rootR)/2, 0, 0)
    group rotation: create pivot group rotated about y by angle, add spoke child at (mid,0,0)
```
Simpler: each spoke is box rotated: pos = center at (mid*cos(a), 0, -mid*sin(a)); rotation.y = a?? Let's: box along x; to place along direction angle a (world): mesh.position.set(cos(a)*mid, 0, sin(a)*mid); mesh.rotation.y = -a. (rotation.y = -a maps local +x to (cos a, 0, sin a) ✓ since rotating +x by -a about y: (cos(-a),0,-sin(-a)) = (cos a, 0, sin a) ✓).

Hub: cylinder r=hubR (1.1) at local y=0, height thickness+0.4.

Spokes box width: BoxGeometry(len, h, w) — w along z (after rotation, y? box dims: x=len (radial), y=height, z=width). ✓

Train wheel group children at appropriate local y relative to group origin (group at wheel center y=0 → children offset 0).

Accent collar: cylinder r=hubR*0.55 h=thickness*1.6 on top? Add "center_arbor"? Not needed.

The train wheels' pinion separate part; wheel group contains rim+spokes+hub. Pinion group separate — but both must rotate same angle & same position axis. Nice for explode: wheel up 1.4, pinion up 3.0, so they separate vertically in explode!

Hand geometry:
```
function handGeometry(len, tail, baseW, tipW, thick, taper) : extrusion
  shape: moveTo(-tail, -baseW/2)
    lineTo(len-1.2, -tipW/2)
    lineTo(len, 0)
    lineTo(len-1.2, tipW/2)
    lineTo(-tail, baseW/2)?? width across: use x=len along, y=width
  extrude depth=thick
```
rotateX(-PI/2) → lies flat, tip along +x, extrusion up. Base rotation each frame. Add center boss cylinder (gold) on hand group at base.

Hands: minute hand brass 0xdbb868? maybe gold-polished. hour hand steel? Both gold brass. minute: len 10.5; hour: len 7.5.

Now ratchet: gearShape with teeth 24, module 0.115 → pitch 1.38, thickness 0.16, innerR 0.6. rotateY(PI/2) to face x. Place at (15.5, 0.75, 0) — plane in y-z? After rotateY(90°), original shape (x,y) in world (y? ...) — original shape coords (x,y) extrude z∈0..d; rotateY(90°): (x,y,z)→(z, y, -x). Shape x → world -z? Wait world = rotate applied: new pos = M*old. M=rotateY(90°): old (x,y,z) → (x cos90 + z sin90, y, -x sin90 + z cos90) = (z, y, -x). So shape x (plan) → world -z, shape y → world y, extrusion z → world +x ✓. Gear in y-z plane ✓ axis along x ✓.

Ratchet rotates? static.

Click: small angled lever next to ratchet: group at (15.5, 0.55, 2.0)? Actually click touches ratchet teeth on its edge: place click at (15.5, 0.75, 2.2) rotated around, small box tapered with tooth. Plane perpendicular x? Click is in plate plane... simpler: click = small extruded shape in x-z plane at y=0.55 near ratchet teeth: object has a tooth reaching toward ratchet. Rotated. Place at (15.5? ...) hmm. Set click at (16.2, 0.75, 1.9): small extrusion: pivot disc + tooth. Keep simple: a small box + tooth box. Fine.

Setting lever: at (17.8, 0.75, -1.6): small arm with a pawl; cosmetic.

Crown: lathe? crown at (19.7, 0.75, 0): cylinder axis along x: CylinderGeometry(2.1, 2.1, 1.7, 32) rotateZ(PI/2) → axis along x ✓ + ridges: 3 tori? torus axis along x: torus default axis along z (ring in x-y). Torus ring in x-y plane; rotate Y(90°) → ring in z-y plane ✓ rotate. Torus(2.05, 0.14, 12, 40) rotateY(PI/2)? Torus default: ring in x-y plane, axis z; rotateY(90°): ring in z-y plane, axis x ✓. 3 tori at x offsets -0.55,0,0.55 on crown. Also crown stem.

Stem: cylinder axis along x from x=15.6 to 19.0: use CylinderGeometry(0.42,0.42,3.4,20) rotateZ(90°)?? rotation axis: cylinder axis default +y; rotateZ(90°) → axis +x ✓. position (17.3, 0.75, 0).

Plate: ExtrudeGeometry of circle with bevel:
```
const plateShape = new THREE.Shape(); plateShape.absarc(0,0,17,0,Math.PI*2,false);
depth 1.6, bevel enabled 0.35 thickness, bevelSize 0.35, curveSegments 96.
```
Extrude → rotateX(-90°) → top at y? extrusion 0..1.6 → after rotate: y 0..1.6 (+bevel below/above?). bevel adds beyond: y from -0.35 to 1.95. We want plate top at y=0: translate y by -1.6? translate(0,-1.6,0) → top ≈ -0.35? messy with bevel. Skip bevel on plate; simple cylinder is fine with a rim torus.

Plate: CylinderGeometry(17, 17.2, 1.6, 96) + rim torus (radius 17, tube 0.28, in x-z plane: rotateX(PI/2)) at y=-0.05. Materials array: side (mat plateSide), top (perlage), bottom (darker). Cylinder: groups: side 0, top 1, bottom 2 ✓ (radius 17 vs 17.2 taper — top slightly smaller then: top radius 17, bottom 17.25? Actually tapered sides inverted... use both 17: top 17, bottom 17.2 gives subtle bevel).

Floor: circle radius 60, y=-3.4, ShadowMaterial opacity 0.45. Also scene background dark.

Labels: function makeLabel(text): canvas 512x128, rounded pill, dot color? text white. Sprite scale (4.4, 1.1, 1) maybe 4.6. Sprite material: depthTest false, transparent, opacity 0.95. renderOrder 99. Attach: part.add(label); label.position.set(0, offsetY, 0).

For parts whose children already add at heights (train wheels), label at local y = 1.6 above center.

Labels may clutter — 12-14 fine.

Wait, also need center arbor (part "arbor_center"?) — "arbor" is the barrel arbor per earlier assumption. But bare center arbor needed visually: add "center_arbor" as separate part — allowed (extra names fine). ✓

Balance staff is part of balance group (invisible orientation rotation)? staff rotates with balance ✓ realistic.

Balance wheel group:
```
rim: TorusGeometry(2.35, 0.34, 18, 64) rotateX(90°)? torus default ring in x-y plane; rotateX(PI/2)? rotate so ring in x-z: rotation.x = PI/2 → ring in x-z ✓. position y=2.6.
arms: 3 boxes width 0.62, length 2.35 (from hub r=0.4 to rim inner 2.0)? Box length 2.2 centered at 1.3? box x=2.0, y=0.42, z=0.62, position (1.15, 2.6, 0) rotated about y by angle i*120°.
screws: 5 small cylinders r=0.24 h=0.3 around rim at 2.55 radius, at y=2.6, rotated lying radial? Use cylinders vertical with axis y — like gold cylinders sticking up around rim; or radial? Use vertical r=0.22 h=0.5 at radius 2.52 (on rim) — they'd look like screw caps on rim. Real balance screws stick OUT radially horizontally. Radial: cylinder axis along radial dir: CylinderGeometry(0.22,0.22,0.55) rotateX(PI/2)? axis y → rotate to z? axis radial: make cylinder default y-axis, rotate to radial: rotation.z? Put screw mesh: cylinder rotated so axis along +x: geometry.rotateZ(PI/2) → axis along x; then mesh.rotation.y = -angle; pos at (cos(a)*2.55, 2.6, sin(a)*2.55). ✓
hub: cylinder r=0.5 y 2.6±0.55
staff: cylinder r=0.30 from y=0.15 to y=3.2 (length 3.05, center y=1.67)
```
balance group origin at (bx, 0, bz) — children positions absolute in y, x/z zero. Rotation.y about y axis (vertical) ✓.

Balance cock done. Hairspring group at (bx,3.3,bz): spiral tube + tail + optional small collet at center. Hairspring rotates? static; breathing scale: s = 1 + 0.09*sin(balancePhase)? breathing proportional to balance angle: s = 1 + 0.07*(balance / maxAngle) where balance/max = sin(2π*2.5t): s = 1 + 0.07*sin(2π*2.5t) ✓ simple. Plus slight rotation: hairspring.rotation.y = balance*0.08 (subtle). ✓ (physical twist).

Pallet fork group children (local coords, +x toward escape): 
- pivot disc: cylinder r=0.72 h=0.3 at (0,0), y default group origin y=2.6? group at (px, 2.6, pz)? Better: group at (px, 2.6, pz), children with y≈0.
- two arms: boxes from x=0.3 to x=2.5, width 0.5, height 0.24, at z=±0.5? Fork arms separated in z by 0.9-1.1? Escape wheel radius ~0.84. Arms z offset ±0.42, width 0.34 → arm gap: centers 0.84 apart, width 0.34 each → gap between facing edges = 0.84-0.34=0.5 ✓ tooth passes.
- tips: small boxes rotated ±30°? pallet teeth: small boxes angled at tips: at (2.5, z=±0.42) rotated about y ∓0.5 rad. (tip points inward.)
- a tail arm opposite pivot: box from x=-1.3..0 width 0.4.
All steel. Group rotation.y = baseRot + palletAngle (pallet = ±0.2, rotate about pivot at group origin ✓). Wait: pallet rotation should be about the pivot = group origin ✓.

Escape wheel: group at (escape.x, 2.6, escape.z). Contains: rim gear (15 teeth), spokes 3 (width 0.42), hub r=0.62, escape pinion? separate part: escape_pinion at same center, y=2.15. Wait earlier: escape pinion at y=2.15? No — escape pinion meshing fourth wheel at y=2.15; escape pinion is at the escape wheel's arbor (rotates with escape wheel). So escape_pinion group at (escape.x, 2.15, escape.z) rotating with escape wheel; escape_wheel group at y=2.6 rotating same. ✓ Fourth wheel at y=2.15 with hub... 4th the same. Let me re-fix heights cleanly:

- barrel band at y=0.55 (h 0.75), mainspring at y=0.78, bottom disc y=0.3, hub y=0.4..1.95 (r=1.3)
- center pinion y=0.55 (h 0.42)
- center wheel y=1.15 (h 0.45: 0.925..1.375) — meshes third pinion at y=1.15 ✓ third pinion 1.15 (0.94..1.36). Third wheel y=1.75 (1.525..1.975). Fourth pinion y=1.75 (1.54..1.96). Fourth wheel y=2.35 (2.125..2.575). Escape pinion y=2.35 (2.14..2.56). Escape wheel y=2.95 (2.77..3.13). pallet fork at y=2.95 (2.83..3.07). balance rim y=2.95 (torus tube 0.34: 2.61..3.29). hairspring at y=3.5. balance staff y up to 3.35. balance cock at y=3.75 (3.5..4.0). stud y 3.45..3.85.
- barrel bridge at y=1.7..2.25 (top 2.25). Screw heads at 2.3. jewels on bridge at 2.35.
- hour wheel at y=3.25 (3.025..3.475); cannon pinion at y=3.25 (3.03..3.47) — mesh ✓. hour arbor from y=0.2 to 3.75. hour hand at y=3.9? hour wheel top 3.475; hand at y=3.75? Hmm hour hand above hour wheel: y=3.72. minute hand at y=4.2 (above everything)? center arbor up to 4.35, minute hand at y=3.95.
  - minute_wheel (spoked decorative) at y=2.85? Overlaps escape wheel (2.95 @ x different) — fine. Put minute_wheel at y=2.85 on center arbor (rotate with center).
  - cannon_pinion at y=3.25.
- bridge_barrel top 2.25; jewel_2/1/3 at y=2.35; screws 2.35 (heads 0.4 → top 2.55).
- center upper jewel at (center.x, center.z) y=1.5 (above center wheel top 1.375) ✓ (arbor passes).
- balance pivot lower jewel at plate y=0.2 hidden under? balance staff y 0.15..3.35 passes plate area: plate top y=0; static jewel ring at y=0.22 static around staff → visible ✓.
- center lower jewel y=0.16 (hidden under wheel? center wheel radius 4 at y 0.925 — jewel at y 0.16 under it — hidden; keep anyway).
- crown at x: plate edge 17: stem from x=16.6→19.5; ratchet at x=15.55? ratchet teeth plane x=15.55, radius 1.55: spans y 0.75±1.55 = (-0.8..2.3): intersects plate at x 15.55 (<17)!! Push ratchet x to 16.6: spans y (-0.8..2.3) still intersects plate interior region (plate extends x -17..17 at y -1.6..0). Ratchet bottom below plate top. Either raise ratchet axis: stem axis at y=1.55 → ratchet bottom y=0.0 → just clears plate top ✓. Stem axis y=1.55. Crown at y=1.55. Stem tube collar at x=16.6 y=1.55. Escape/balance nearby (escape at (5.67,-3.69), not near +x axis) ✓ no conflict.
  - jewel_16 at setting lever pivot: setting lever at x=18.6, y=1.55, z=-2.2: small lever with pawl. jewel at (18.6,1.55+?) hmm place jewel at y=1.85 above lever pivot? Meh—place jewel at (18.3, 1.9, -2.1). Fine.
  - jewel_15 at escape bridge left side.
- plate center: plate center (0,0) — everything within radius 17: barrel (-7.5,-5.0): radius 9.0, barrel rim 3.5 + mainspring 3.1 — barrel max extent from origin: 9.0+3.5=12.5 < 17 ✓. fourth (1.59,-2.04) radius 4.0: dist 2.58+4.0=6.6 ✓. escape (5.67,-3.69): rim r... escape wheel 0.835; escape wheel region fine. balance (7.35,0.92): rim 2.69+0.34=3.03: extent 7.4+3.03=10.4 ✓. hour (-8.57,-0.70): 8.6+4.8=13.4 ✓. crown extent x 21 — outside plate (plate 17) ✓ crown hangs off edge ✓.

Bridge width: 5.4 vs wheels center r=4.0: center wheel extends ±4 around center — bridge covers center±2.7 — exposed rim ring visible ✓. Third wheel (r=3.75) at third pos (-0.41,-5.79): fully outside bridge? bridge spans along direction from barrel (-7.5,-5.0) to center (-3.86,-2.90), width ±2.7: third at (-0.41,-5.79): local coords of third relative to barrel: d = (7.09, -0.79); along local x: dot(d, dir30) = 7.09*cos30 + (-0.79)*sin30 = 6.14 - 0.40 = 5.74; across: -7.09*sin30 + (-0.79)*cos30? local perpendicular: local z axis = rotate dir0? local z world = ? local frame rotated by θb=-30 in plan: local z (shape y transformed) ... computing... third at local x ≈ 5.74 (between center hole 2.65..5.75 edge!, z ≈ 5.74*? ...). Third wheel r=3.75 extends over the bridge region near center — probably fine/overlapping bridge edge visually (third wheel over/under bridge). Bridge y 1.7..2.25 vs third wheel top 1.975 → overlap region y 1.7..1.975 where third wheel rim passes under/beside bridge: third wheel is at ( -0.41,-5.79 ) — plane of third wheel (y 1.525..1.975) vs bridge (y 1.7..2.25): vertical overlap 1.7..1.975! Geometric interpenetration where bridge shape overlaps third wheel footprint. Third wheel footprint extends from center (-0.41,-5.79) radius 3.75: reaches x up to 3.34, z up to -2.04. Bridge occupies region (barrel frame) x? Let me compute third wheel center in bridge-local coords to see overlap: bridge frame: origin barrel (-7.5,-5.0), dir30°. d = third-barrel = (7.09, -0.79). local x = dot with (cos30, sin30) = 7.09*0.866 + (-0.79)*0.5 = 6.14 - 0.395 = 5.75. local z = dot with perp (sin? ) perpendicular to dir30 = (-sin30, cos30) = (-0.5, 0.866): dz_local = 7.09*(-0.5) + (-0.79)*0.866 = -3.545 - 0.684 = -4.23. Bridge local y (shape y) ranges -2.7..2.7 → third wheel at local y = -4.23 (outside width 2.7) with radius 3.75: reaches 4.23+3.75 = into bridge region (4.23-3.75 = 0.48 > 0.48 from center line, i.e. wheel edge crosses bridge inner edge at local y=-2.7: distance from third center to bridge edge = |-4.23 - (-2.7)| = 1.53 < 3.75 → wheel rim overlaps bridge by some amount. Wheel top 1.975 vs bridge bottom 1.7 → 0.275 interpenetration. Visually: third wheel rim slightly tucked under bridge — plausible mechanism layout! Actually real watches: wheels sit BELOW bridges, rims tucked under — totally plausible ✓. But rotational meshing third wheel vs third pinion: third pinion at y=1.15 — bridge above pinion ✓ fine.

Wait, but third wheel top at 1.975 vs cannon... fine.

Also check barrel bridge vs center wheel: center wheel top 1.375 < bridge bottom 1.7 ✓ gap 0.325 ✓ arbor column visible through hole ✓.

Third/fourth meshing: center wheel (r 4.0) vs third pinion (0.5): distance 4.5 ✓.

Bridge holes: barrel r=1.45 (hub 1.3: top 1.95 above bridge?? hub top 1.95 > bridge bottom 1.7 — hub pokes through barrel hole ✓ real; hole 1.45 > hub 1.3 → gap 0.15 ✓).

Center hole 1.55 vs... center hub 1.1 (wheel hub): center wheel top 1.375 below bridge — hub r=1.1 through hole ✓.

Bridge shape holes must be ExtrudeGeometry holes: path: new THREE.Path(); path.absarc(localX, localY, r, 0, Math.PI*2, true); shape.holes.push(path). ✓

Screw heads on bridge top at y=2.25+... screw height 0.4 → screw center y=2.45.

Now exploded direction per part: radial = normalize(x, z) (plan). For barrel/center etc: outward 7f radial; radius lift: wheels +2.4f? Let's set:
- main_plate: (0,-4,0)
- bridge_barrel: radial*2.5, +8.5f
- balance_cock: radial*3, +9
- escape_bridge: radial*2, +7
- mainspring_barrel: radial*3, +1.8
- mainspring: radial*3, +6.5
- arbor (barrel arbor): radial*3, +7.5? Arbor is static over barrel: explode with... fine up 8.
- center_wheel: radial*4.5, +2.6
- center_pinion: radial*5.5, +4.6 (pinion moves faster upward to clear wheel)
- third_wheel: r*4.5 +2.6
- third_pinion: r*5.5 +4.6
- fourth_wheel: r*4.5 +2.6
- fourth_pinion: r*5.5 +4.6
- escape_wheel: r*4.5 +2.6
- escape_pinion: r*5.5 +4.6
- minute_wheel: r*4.5 +4.2
- cannon_pinion: r*5.0 +4.4
- hour_wheel: radial(hour)*4.5 +3.4
- hands: radial small + straddle: minute hand up 11, hour hand up 10.5
- crown: (1, +0.5, 0)*: explodeVec (10, 2, 0)
- stem: (7, 2, 0)
- ratchet_wheel: (5, 1.6, 0)
- click: (6, 2.2, 0)
- setting_lever: (8, 2.6, 0)
- pallet_fork: radial*4.5 +5
- balance_wheel: radial*4.5 +6.2
- hairspring: radial*4.5 +9.2 (above balance)
- stud: radial*4.5 +10.2
- jewels: radial*3 + 7.5
- screws: radial*2.5 +10.5
- center_arbor: r*4.5+5.5
- mainspring: done
- labels: attached → follow.

Explode amplitude: f in [0,1]; radial distance ~5-7mm (fine for 17r plate); plate down 4.

Now, the RASTER of direction for parts like crown: dir = normalize(pos) might rotate offset... crown at x=21, z=0 → radial dir (1,0,0) ✓ whatever..

Now also jewel_16 setting lever at (18.3,-2.1): radial dir ≈ (0.99,-0.11).

Now the render loop:

```
let explodeCur = 0, explodeTarget = 0;
let sweep = 0; let prevTime = 0;

function animate(now) {
  const delta = Math.min((now - prevTime)/1000, 1/10); prevTime = now;
  if (!watch.paused) watch.step(Math.min(delta, 1/30));  // per spec
  // explode anim
  if (Math.abs(explodeCur - explodeTarget) > 1e-3) {
    explodeCur += (explodeTarget - explodeCur) * Math.min(1, delta*5.5);
    applyExplode(explodeCur);
  }
  updateScene(watch.state());
  updateReadout();
  controls.update();
  renderer.render(scene, camera);
}
renderer.setAnimationLoop(animate)
```
start prevTime on first frame: prevTime = null → now center. Init prevTime = performance.now() before loop? Use clock.

updateScene(state): set rotations, hairspring scale, hand rotation, etc.

Also pallet: fork rotation = basePalletRot + state.pallet? The fork rotates clockwise positive? Base geometry +x toward escape; rotation.y = θbase + (state.pallet * -1)? pallet = ±0.2; fork pivots tiny — either sign fine. Use rotation.y = θbase + state.pallet.

Balance rotation.y = -state.balance? Balance shouldn't be clockwise-positive; any sign. Use rotation.y = -state.balance.

Escape rotation.y = -state.escape. fourth rotation.y = -state.fourth. third.y = -state.third. center.y = -state.center. barrel.y = -state.barrel. hour.y = -state.hour. minute/minute_wheel.y = -state.minute? Minute hand rotation.y = PI/2 - state.minute. (minutes angle positive clockwise ✓). hour hand rotation.y = PI/2 - state.hour.

Hairspring breathing scale s = 1 + 0.07*sin(2π*2.5*t) — but we can compute sin from state.balance: balance = 1.2π sin(...) → 1.2π — sin = balance/(1.2π). s = 1 + 0.07*(balance/(1.2π)). And rotation.y = -state.balance*0.12? Hairspring shouldn't rotate more than visually... keep subtle rotation.

Buttons & keyboard:
```
const btnExplode = ...; btnExplode.textContent = 'Explode view';
btnExplode.onclick = () => toggleExplode();
window.addEventListener('keydown', e => {
  if (e.code === 'KeyE') toggleExplode();
  if (e.code === 'Space') { watch.paused = !watch.paused; updateButtons(); e.preventDefault(); }
});
```
toggleExplode: explodeTarget = explodeTarget < 0.5 ? 1 : 0; updateButtons();

Buttons text: "Explode" / "Assemble"; "Pause" / "Resume".

Update legend? Not needed.

Also "reset()" button? add small "Reset" button calling watch.reset(). ✓

Now state() math check:
k = floor(5*t); tau = k/5.
- balance = 1.2π sin(2π*2.5*t)
- pallet = 0.2 * (k even? 1 : -1)
- escape = -k * 2π/30
- fourth = 2π * tau / 60
- third = -fourth * (fourth.pinion/third.teeth) = -fourth * 10/75
- center = 2π * tau / 3600
- barrel = -center * (center.pinion / barrel.teeth) = -center * 12/72 = -center/6
- second = fourth; minute = center; hour = minute / 12 ✓ where center.pinion=12.

Note center.pinion=12; barrel.teeth=72 → ratio 1/6 ✓ between 4 and 10 ✓.

Everything is derived per t at call time (not accumulated) ✓ exact.

Reset: t=0 → all angles 0 ✓ (balance = 0, pallet = +0.2*(even? 1:-1) → k=0 even → pallet = +0.2, not 0! "reset(): sets the time t to 0 and every angle to 0." — Hmm "every angle to 0" — but state(0) gives pallet 0.2 by formula. Conflict? "every angle" loosely = the angles are 0? Or it means reset should drive everything to 0 state... To comply, in reset() just set t=0; state(0): balance 0, pallet 0.2, escape 0, fourth 0, third 0, center 0, barrel 0 ✓ — only pallet isn't 0. Hmm. Interpretation: reset() sets t=0, and every angle (wheel angles) goes to 0 — pallet is ±0.2 at t=0. Maybe interpret "angles" as wheel/hand angles. I'll keep formula-pure behavior; state(0).pallet = 0.2*1 = 0.2. That's what state() is required to return. reset doesn't need to special-case (if pallet must be 0, state formula would be violated). Keep formula.

Now write makeScrew with unique names; store parts in arrays. Part registry for explode: parts array of {obj, base, explode}. Also static "decor" meshes (arbor etc.) each part.

Also part names must be unique AND non-empty. Verify all names unique.

Let me also double-check: "main_plate" name — list says "the main plate and the bridges, and the screws". Names: main_plate ✓, bridge_barrel, balance_cock, escape_bridge ✓✓✓.

Wait — is escape_bridge needed? good.

Let me write the final code now. Also include subtle floor grid? no.

One more: "A text label near each main part" — done.

Also keep "third_wheel" etc: names for train wheel rim parts: center_wheel, third_wheel, fourth_wheel, escape_wheel ✓, barrel: mainspring_barrel ✓, pinions: center_pinion, third_pinion, fourth_pinion, escape_pinion ✓, cannon_pinion ✓, minute_wheel ✓, hour_wheel ✓, ratchet_wheel ✓, pallet_fork ✓, balance_wheel ✓, hairspring ✓, stud ✓, balance_cock ✓, crown ✓, stem ✓, setting_lever ✓, click ✓, mainspring ✓, arbor ✓, jewel_1..17 ✓, screw_1..8 ✓, bridge_barrel ✓, escape_bridge ✓, minute_hand ✓, hour_hand ✓, center_arbor ✓ = 1+1+3+5+... let me count: 1 plate, 3 bridges, 1 barrel, 1 spring, 1 arbor, 1 center_arbor, 4 wheels+4 pinions+cannon+hour+minute wheel = 11, hands 2, fork 1, balance 1, spring 1, stud 1, crown 1, stem 1, click 1, ratchet 1, setting 1, jewels 17, screws 8 = 1+3+1+1+1+1+11+2+1+1+1+1+1+1+1+1+17+8 = 55? Let me recount: plate 1, bridges 3 → 4; barrel+spring+arbor 3 → 7; center_arbor 1 → 8; train: 4 wheels + 4 pinions = 8 → 16; hour wheel + minute wheel + cannon pinion = 3 → 19; hands 2 → 21; pallet 1 → 22; balance 1 → 23; hairspring 1 → 24; stud 1 → 25; crown 1 → 26; stem 1 → 27; setting 1 → 28; click 1 → 29; ratchet 1 → 30; jewels 17 → 47; screws 8 → 55. ✓

Now the code — let me write it fully and carefully. Watch out for strict TypeScript. Use `THREE.Object3D` types.

For jewel positions computation on bridges: I'll compute world positions at build time (knowing bridge transform), and create jewels in world coordinates.

Simpler: compute bridge world position & rotation at build; bridge shape local coords; for jewels on bridge, compute world = bridgePos + R*(localX, localY) with rotation θb about y: 
worldX = pos.x + localX*cosθb + localZ*sinθb? Need direction convention: local frame rotated by θb about y. Rotation matrix: world = R(θb) * local. R_y(θb): (x,z) → (x cosθb + z sinθb, -x sinθb + z cosθb). ✓

For bridge being rotated about y with rotation.y=θb — matches three.js ✓.

The bridge group itself: children in local coords (extruded shape in local frame xy→(x, -z?) careful with extrusion rotation. I'll do extrusion geometry directly: build bridge geometry rotated so that shape-y becomes world local -z — as we rotate the GROUP with rotation.y. Rotation of group vs geometry: simplest — bake rotation into geometry (rotateX(-PI/2)) and use group rotation.y for plan orientation; then local +x → rotated. Child positions then use group local coords with same frame ✓.

Extruded bridge geometry from shape in x-y (shape coords: x along bridge axis, y across width): after geometry.rotateX(-PI/2): shape (x,y,z)→(x, z, -y). So local (x, y_shape) → (x, -y_shape) in plan (x,z). Holes circles at (4.2, 0) remain circle in circle ✓ (any symmetric shape unaffected). Screw positions/jewel positions in local (x, z_plan): given local z_plan, shape-y = -z_plan, but for circles not matter if I place jewels at (x, z_plan) directly in group local coords (not shape coords) — children of group with direct coordinates, no re-derivation needed ✓. Bridge group origin at barrel center; children jewels placed at bridge-local (lx, z) with y computed; group.rotation.y=θb; world = computed via group.localToWorld? At build time, I can compute manually or use group.updateMatrixWorld + localToWorld after adding to scene. But explode stores LOCAL position... Explode: store basePos = part.position.clone() (world), explodeVec world. Parts are top-level in scene; bridges top-level with position = barrel world pos. So jewel positions: world = bridge.localToWorld(new Vector3(lx, y, lz))? Hmm — bridge group: position (bx, bridgeYBase, bz), rotation.y=θb. localToWorld after scene built & updateMatrixWorld. Then set part.position to world jewel pos. ✓ do that AFTER scene.updateMatrixWorld(true).

Simpler: manually compute with trig in code. Either fine — use trig.

θb = -30° (in radians: -Math.PI/6).

Bridge world (given local (lx, lz)):
worldX = bx + lx*cos(θb) + lz*sin(θb)
worldZ = bz - lx*sin(θb) + lz*cos(θb)
where θb = rotation.y of bridge... wait need also: worldZ  = bz + ? rotation matrix y': world z = -lx*sin(θ) + lz*cos(θ) ... given local frame: rotated point (x,z) → world (x cosθ + z sinθ, -x sinθ + z cosθ) ✓ (from earlier). So:
worldX = bx + lx*cosθb + lz*sinθb
worldZ = bz + (-lx*sinθb + lz*cosθb)
with θb = -π/6: cosθb=0.866, sinθb=-0.5.
x = bx + 0.866*lx + lz*(-0.5) = bx + 0.866 lx - 0.5 lz
z = bz + (0.5 lx + 0.866 lz) ✓ matches earlier: barrel + R(-30°)*(4.2,0): (bx + 0.866*4.2, bz + 0.5*4.2) = (-7.5+3.64, -5.0+2.1) = (-3.86, -2.90) ✓✓ 

Holes on the extrusion: shape holes: circle at (4.2, 0) — in shape coords (x,y) where y_shape = -z_plan; hole at (4.2, 0) → plan (4.2, 0) ✓.

Barrel hole at (0,0), r=1.45; center hole at (4.2, 0), r=1.55. Bridge width 5.4 (y_shape -2.7..2.7). Shape outline: rounded rect from (-1.9,-2.7) to (6.1, 2.7) r=1.1? Use shape.moveTo + lines + absarc corners, or use Shape with rounded rect via Path... Write helper roundedRectPath(x0,y0,x1,y1,r). 

Engraving plane: local coords (2.1, 1.0)?? plane width 5.5? plane size 5.0x2.6 at local (2.1, 2.27, 0), rotated -PI/2 x. Place as child of bridge group with rotation.x=-PI/2 plus? Group rotation.y=θb inherited ✓, and plane local rotation.x=-PI/2 gives flat plane with texture up facing +y? plane default: normal +z; rotateX(-90): normal → +y ✓ up. Texture runs along x? PlaneGeometry(5.0, 2.6): local x across width, local y across height-ish; after rotateX(-90): local y → world -z (as before) ✓; group rotation θb arranges ✓. Text orientation: canvas canvas text top toward local +y (before rotate) → world -z → rotate by θb: reading direction along world (cosθb, 0, ... ) tangent — text reads along bridge axis (local x = bridge length)?? Hmm — text on the bridge ideally reads along bridge length (like engravings on train bridges, text along the bridge). PlaneGeometry(5.2, 2.8): x=5.2 along bridge axis ✓, y=2.8 across. Text upright: canvas text drawn normally, top at canvas top; plane texture mapping: plane's +y maps to canvas... plane uv: (0,0) at bottom-left; canvas texture: canvas top = uv y=1. rotateX(-90): plane local +y (uv top) → world -z = across bridge (width). Text baseline along x = along bridge length ✓ top of text toward -z_world... hmm text top toward local -z? plane +y → world z -y? rotateX(-π/2): local (0,1,0) → (0, 0, -1) ✓ plane local +y → world -z_plan?? wait plane local within bridge group: world dir after group rotation: local z -1 → rotated by θb. Whatever — looks correct as long as text upright vs camera: camera at south (+z). Bridge runs from barrel (upper-left of plate) to center (lower right of plate at... 30° direction). Rotated -30° about y — text on bridge slightly rotated diagonal on screen — realistic engraving along bridge. Readability fine-ish. 

Alternatively skip worry: Geneva stripes + text — good.

Now "third_wheel" userData: { teeth: 75, pinion: 10, radius: 3.75, pinionRadius: 0.5 }. "Each train wheel" — barrel included? Add barrel userData {teeth: 72, pinion: 12, radius: 3.6, pinionRadius: 0.6}. ✓ (pinion = center's pinion driven by barrel).

Now write everything. Also "window.__watch.parts" array: parts include bridges etc — "at least 40 separate meshes, each with a unique non-empty name". My parts are Groups containing meshes... "separate meshes" — earlier phrasing: "window.__watch.parts: an array of THREE.Object3D, each with a unique non-empty name". OK, Object3D ✓ groups allowed.

Also each part with unique name: set obj.name = ... ✓

Time to write the actual file. Keep it tight but complete. Let me carefully write it now — going section by section.

Also `state()` returns angles not wrapped ✓.

Let me make a helper for unique names: keep a Set, warn on dupes? Just rely on construction.

Label heights: barrel label at local (0, 2.6, 0)? barrel group origin at (bx,0,bz); label child at (0, 2.9, 0) — 2.9 above base → above hub top (1.95) ✓.
Center: (0, 2.0, 0) above center hub (1.375) — bridge at 1.7..2.25 would occlude? Label sprite floats above bridge at ~2.6: (0, 2.75, 0) ✓.
Third: (0, 2.6, 0).
Fourth: (0, 3.1, 0)? wheel top 2.575 → label at 3.2.
Escape: (0, 3.8, 0)? balance stuff near escape at (5.67,-3.69) — label at (0? maybe (0,3.6,0)).
Pallet fork: label at (0,1.6,0) (pivot at y=2.6 → label world 4.2?) — fork group at (px,2.6,pz); label child at (0, 1.5, 0) → world y=4.1 — high. Use (0, 0.9, 0).
Balance: group at (bx,0,bz); label at (0, 4.3, 0)? above cock ~4.05 → (0,4.5,0). Cock covers... label above ok.
Hairspring: label local (0, 1.1, 0)? hairspring group at (bx,3.5,bz); label at (0,1.2,0) → 4.7 — near balance label... separate.
Crown: child (0, 2.4, 0).
Escape wheel label vs escape bridge? bridge covers escape... escape label at (0,3.9,0) above bridge ✓.

Keep labels subtle: opacity 0.92.

Also mobile perf — shadows 2048 fine.

Now write code. I need to be careful with `updateScene` each frame — avoid allocations.

Also "the movement starts ASSEMBLED and running" ✓ (explodeCur=0, paused=false).

Buttons minimal style: position absolute top-right? Put bottom center. Add title top-left.

Let me also handle "state()" — keep timeStr.

One risk: ExtrudeGeometry with holes and high curveSegments — fine.

Another risk: RoomEnvironment import — exists in 'three/addons/environments/RoomEnvironment.js' ✓.

Write the code:

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// ---------- renderer / scene ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
...
```

Full code below. Careful detail: gear extrude bevel expands outer radius by bevelSize 0.05 (tip 4.08+0.05) — negligible with distances based on pitch radius (mesh ok since teeth count matters not exact).

bevel on extrusion with hole — should work.

For the train wheel rim — extrude shape w/ hole; plus spokes+hub: spokes height: thickness*0.55 — thin; hub cylinder.

Train wheels:
```
const WHEEL = {
  center: { teeth: 80, module: 0.1, radius: 4.0, pinion: 12, pinionRadius: 0.6, spokes: 5, thickness: 0.45 },
  third: { teeth: 75, ... }, fourth...
};
```

Pinions: thickness 0.42.

Axis heights as decided:
- wheelY: center 1.15, third 1.75, fourth 2.35, escape 2.95.
- pinionY: center pinion 0.55, third pinion 1.15, fourth pinion 1.75, escape pinion 2.35.

Barrel at y=0.55 (band), hub... barrel bottom disc at y=0.38, band center y=0.72? Band height 0.75 center y=0.72 (0.345..1.095), hub r=1.3 from 0.4 to 1.9.

Mainspring spiral: center (bx,0.78,bz) — inside band interior (band from 0.345..1.095; spiral y=0.78 ✓ radius 1.45..3.05 ✓).

Bridge bottom y=1.7 (barrel hub top 1.9 pokes through hole ✓ hole r=1.45 vs hub 1.3 ✓).

Balance staff lower end at y=0.2, jewel at 0.22; staff passes through... plate top 0 ✓.

Escape bridge at y=2.95?? escape wheel top 3.13 → escape bridge at 3.28..3.55 (above wheel) — jewel_7 at y=3.62. Hmm balance wheel top 3.29 (torus 2.95+0.34) at balance pos (7.35,0.92) — different x,z, fine. Screw_5 at escape bridge top y=3.68. OK.

Wait — pallet fork arms at y=2.83..3.07 must be BELOW escape bridge? escape bridge at 3.28+ ✓ clear. But escape wheel at 2.77..3.13, fork at same region 2.83..3.07 ✓.

Hairspring at y=3.55?? cock at 3.78..4.05, hairspring above balance 3.29? set hairspring y=3.45. Stud from 3.42 to 3.78 (post at stud pos). jewel_17 at y=3.72? cock hole region y 3.78..4.05 — jewel_17 at (bx,bz) y=3.85 (in hole) ✓ static. Jewel ring at y=3.85: jewel above staff top 3.35 — visible floating in cock hole ✓ realistic (top bearing jewel in cock).

Balance cock holes at local (d,0) r=0.62 where d = distance(anchor→balance).

Anchor (4.3, 4.9), balance (7.35, 0.92): d = sqrt(3.05² + 3.98²) = sqrt(9.30+15.84)=sqrt(25.14)=5.014. Cock shape local: from x=-1.6 to x=d+2.2 (=7.2), width -0.85..0.85 (width 1.7). Holes: circle at (d,0) r=0.6. Screws at local (-0.7, 0)?? width half 0.85 — screw r=1.1 wouldn't fit! Widen cock: width 2.1 (half 1.05). Screw head r=1.05 → fits 1.05 diameter?? screw r=0.95 to be safe. Screws at local (-0.6, 0) and (d+1.45? ,0). Screw heads r=0.95 at local x=-0.6 — anchor edge. ✓ Screw_4 at local (d+1.55, 0)? cock extends to d+2.2 → screw at d+1.5 ✓ (tail end past staff where stud is... wait stud is at (2.1 toward anchor direction from balance along tail?) hmm stud pos: balance + 2.1*dir(endAng) where endAng = direction from balance to anchor: endAng = atan2(anchorZ - balanceZ, anchorX - balanceX) = atan2(4.9-0.92, 4.3-7.35) = atan2(3.98, -3.05) = 2.224 rad = 127.4° ✓ rad ~2.22. Anchor at distance 5.01 along that direction; stud at 2.1 along same direction → stud pos = balance + 2.1*(cos(2.222), sin(2.222)) = (7.35 + 2.1*(-0.602), 0.92 + 2.1*(0.799)) = (7.35-1.264, 0.92+1.677) = (6.087, 2.597). ✓ within cock extent: distance from anchor (4.3,4.9) to stud (6.09,2.60): sqrt(1.79² + 2.30²) = sqrt(3.20+5.29)=2.91 < 5.01 ✓ (stud on the inner half of cock, like real cock? Real hairspring tail attaches at stud on cock — yes near balance end? tail from spiral (r=1.9) to stud at 2.1 along same direction — plausible).

Hairspring local points: spiral θ from endAng (2.222 rad) hmm spiral construction in hairsrping-local: group at balance pos. Points in local plan coords: 
```
const N = 5.25*64; // spiral segments
for i 0..N: t = i/N; r = 1.9 - t*(1.9-0.62)? — wait which end is outer? Spiral: outer end at θ=endAng (tail side), inner end at θ=endAng - 2π*5.3 (5.3 turns back), r decreases toward inner end: r(t) = 1.9 - t*(1.28) where t=i/N: at i=0 (outer) r=1.9, at i=N (inner) r=0.62.
θ(t) = endAng - t*2π*5.3
points: (r cosθ, 0, r sinθ)
tail: from outer end continue along outward direction at endAng from r=1.9 to r=2.25: add points at r=2.0, 2.15, 2.25, same θ=endAng (3 points) then CatmullRom through all points.
```
CatmullRomCurve3 + TubeGeometry(curve, N*4, 0.075, 6, false). ✓

Stud: gold cylinder r=0.22, h=0.35, center at (6.09, 3.55, 2.60). Stud axis vertical ✓. Hairspring tail endpoint at (balance.x + 2.25*cos(2.222), 3.45, balance.z + 2.25*sin(2.222)) = (7.35-1.35, 2.49..., 0.92+1.80) = (6.00, ~3.45, 2.72). Stud at (6.09,3.55,2.60) — close to tail end ✓.

Cock y-range: 3.62..4.05 (thickness 0.43)? Set cock extrusion depth 0.42, position y=3.62. Screw heads at 4.05+0.2 = center y=4.28 hmm screws sit on cock top: screw center y = 4.07+0.2=4.27.

Balance staff top 3.35; hairspring 3.45 (above staff; hairspring attached to staff via a collet — staff top cap cylinder r=0.28 at y 3.3..3.5 part of balance group ✓).

jewel_17 at balance pos y=3.92? cock hole over staff: hairspring is UNDER the cock (r=1.9 < cock hole position local? cock hole r=0.6 at local (d,0) → jewel at y=3.9 at balance world pos — jewel ring r=0.95 would block the hole area! Hole r=0.6 smaller than jewel r=0.95 — jewel ring sits over hole ✓ (jewel caps hole). Staff top 3.35 (below hairspring?? staff top 3.35, hairspring at 3.45 — gap 0.1 ✓ fine; collet at staff top y 3.35..3.45; jewel 3.92 above cock?? jewel ABOVE cock top 4.05?? Let me set jewel_17 at y=4.02 (plumb with cock top) — it sits ON TOP of the cock's hole — hold on, real balance cock: staff passes THROUGH cock; the top jewel beneath the arbor... ok enough — place jewel_17 at (bx, 3.72, bz) partially inside hole (hole spans y 3.62..4.05) — jewel center y=3.78, ring r=0.7, height 0.3 → 3.63..3.93 within hole ✓ caps it. 

Fine. Stud over hairspring: stud y center 3.62 (3.42..3.82) just below cock bottom (3.62) ✓ overlapping... make stud center y=3.55 (3.37..3.73): pokes into hairspring region ✓ fine.

Screws on plate (6-8) at y=0.35 (heads above plate top at y=0.35? Head cylinder r=1.0 h=0.3 center y=0.22; slot box at y=0.28? Set screw group local: head cylinder (r=1.0, h=0.32, center y=0.24) + slot box (1.35, 0.07, 0.3) at y=0.41). Plate screws y=0.15? Screw group position y=0: fine.

Screw_1/2 on barrel bridge: group at bridge local; heads at y 2.25+0.32/2. I'll place jewel/screw groups in world coordinates with explicit y.

Screws geometry — make screw geometry shared; each screw a Group with meshes (shares geometry). Parts ~3 meshes each.

Jewels: shared geometries; each jewel group unique name with chaton+ruby meshes (shared geometries, unique Name per jewel object). ✓

Labels attached as children to parts — jewels? no labels there.

Jewels labels: none.

Also don't forget the "hour wheel" userData: hour_wheel maybe not needed but give {teeth:96,pinion:8,radius:4.8,pinionRadius:0.4}.

Minute_wheel: spoked wheel cosmetic with userData {teeth:0?...} — hmm "Each train wheel stores its data" — train wheels only (barrel center third fourth escape). minute_wheel is not a train wheel — give sensible values: {teeth:15, pinion:0? ...} — avoid weird; give {teeth:16, pinion:12, radius:3.2, pinionRadius:0.6}.

Hour wheel radius 4.8, 96 teeth? module 0.1*96 = 9.6 → r=4.8 ✓ consistent.

Cannon pinion teeth 8 → pitch 0.4 ✓ matches pinionRadius 0.4.

Hour wheel 96 teeth + spokes 6.

Now compute barrel seat: barrel hub r=1.3; barrel shape: walls cylinder open r=3.5 h=0.75 (y 0.345..1.095)? Rotate cylinder: openEnded true. Plus bottom disc r=3.5 (cylinder h=0.14 at y 0.35? center 0.42). Plus hub cylinder r=1.3 from y=0.45 to 1.9 (h=1.45, center 1.175). Hub has a small cap? Cap disc at y=1.9 (r=1.3 h=0.12) — barrel hub top cap... Real barrel: top disc with spiral cutouts — leave open hub top (hole into barrel? hub is solid cylinder; inside barely visible). Fine: solid hub.

Mainspring between hub (1.3) and walls (3.5): spiral 1.45..3.05 ✓.

Barrel wall: steel-ish? Barrels typically brass — use brass body. Barrel bottom brass too.

Arbor (barrel arbor): static: cylinder r=0.45 h=2.1 center y=1.0 (0.1..2.15?) top above hub? top cap gold disc r=0.6 h=0.1 at y=2.18? arbor top above hub cap: hub top 1.9; arbor top 2.15. Mainspring & arbor don't rotate? barrel body rotates (visual rim texture? barrel band is plain — rotation invisible) but rotate it anyway (and mainspring inside rotates ✓ visible ✓).

"arbor" part = barrel arbor (static, not rotating) ✓.

center_arbor: static? The center arbor rotates with center wheel — real: center arbor rotates. center_arbor rotate with center — put arbor INTO center_wheel group? Then it's part of center_wheel, name "center_wheel" contains arbor. Hmm but then separate "arbor" naming conflict. Keep center_arbor as separate part rotating with center angle: group at center pos, cylinder r=0.55 from y=0.2 to 4.3, cap disc. Part of rotation. Minute wheel + cannon pinion + minute hand also rotate with center — separate parts rotating same angle. ✓

Hour arbor part of hour_wheel group ✓.

Escape arbor part of escape_wheel group ✓.

Third arbor part of third wheel? Third wheel hub... arbor cylinders inside hub: put tiny arbor cylinders into wheel groups (center/third/fourth): r=0.42 from y=0.2 to y=wheelY+0.6. ✓

OK, also screw_4? on cock tail? cock tail end is toward balance/stud (d+2.2). Screws at local (-0.6,0) anchor and?? cock also anchor at 2 screws? 1 screw at anchor end + stud at other end. Make screws: screw_3 at local (-0.7, 0), screw_4 at local (d+1.55, 0) (tail). ✓

time to write the code, final answer. I'll include careful comments but not too verbose. Let me also decide on lighting values:

- hemisphere: HemisphereLight(0x9fb0c8, 0x14161c, 0.5)
- key: DirectionalLight 0xffffff 2.6 at (22, 34, 18), shadow camera ±24, mapSize 2048, bias -0.0005, normalBias 0.02? set normalBias 0.05.
- fill: DirectionalLight 0xcfd8ff 0.5 at (-24, 16, -10)
- rim: DirectionalLight 0xffd9a8 1.6 at (-6, 22, -30)

Tone exposure 1.15.

Env intensity on materials: default 1 for all mats? MeshPhysicalMaterial envMapIntensity default 1 ✓ pleasant with RoomEnvironment.

Shadows: castShadow on wheels/hubs/forks/balance/hands/bridges etc; receive on floor + plate.

Fog: skip.

Now — write out the whole file. Also `__watch.parts` must exist before first frame? expose parts.

One more check — "second(t) = fourth(t)" — seconds hand? The small seconds hand not in parts list? "third + fourth wheels (1 rev/min carries the small seconds hand)". Add "small_seconds_hand"?? Task lists "the hands"? Not required but realistic: add small seconds hand part? The parts list mentions "minute_wheel and hour wheel drive the hour hand" — seconds? Not listed. Add small_seconds_hand as extra part (rotating with fourth) — nice extra. ✓ mention in parts.

Small seconds hand: thin pointer length 5.5, at hour arbor? Real 6497 small seconds on... third? Actually small seconds on fourth wheel → place at fourth wheel arbor (4th at (1.59,-2.04)): small hand at y=2.85 (above fourth wheel top 2.575). ✓ Rotation.y = PI/2 - state.fourth ✓.

Now finalize code. Approximate line count ~650. Writing now.

Note: `state()` used for UI readout each frame.

Explode anim: explodeCur eased; call applyExplode only when changing. applyExplode reads parts: store (obj, basePos: Vector3, explodeVec: Vector3). Loop.

I need to also update button label on toggles.

Also for crisp text on canvas textures: font = 'bold 60px "Segoe UI", system-ui, sans-serif'.

Also set sprite material: `depthTest: false, transparent: true` and renderOrder 999.

Time: let's write.

Also handle 'resize': camera aspect + renderer.setSize.

And `<style>` for overlay: dark glassmorphism buttons.

Order of drawing... fine.

Edge: `window.__watch` set after everything built. `__ready` set in animation loop first run.

Let me write the jewel color: ruby MeshPhysicalMaterial:
```
{ color: 0xc01728? hmm ruby 0xb0122e? Use 0xcc102a, metalness: 0, roughness: 0.12, transmission: 0.65, thickness: 0.9, ior: 1.77, attenuationColor: 0xff1a30? attenuationDistance: 2.0, clearcoat: 1, clearcoatRoughness: 0.08, emissive: 0x2a0008? (slight) }
```
Let's use emissive: 0x31000a, emissiveIntensity 0.55? Keep subtle.

Chaton gold: color 0xd9a13f metalness 1 roughness 0.24.

Blue screws: 0x27468f metalness 0.92 roughness 0.2, clearcoat 0.6.

Plate side material: 0x5a5f6a metalness 0.9 roughness 0.5? plus bevel torus steel.

Bridge material: brass base + stripes map: color 0xd6b672 (with map multiplier). Actually texture multiplies color — set color 0xffffff?? texture contains gold color already: set color 0xffffff, metalness 0.85, roughness 0.3, envMapIntensity 1.0.

Perlage plate top: roughness 0.38 metalness 0.9, color 0xffffff (texture colored), envMapIntensity 0.9.

Hands brass polished: 0xf0d78e? brass polished color 0xe8c26a metalness 1.0 roughness 0.18 clearcoat .5.

OK writing now — final code. Also remember jewel_1..jewel_17 exact naming.

For bridge decal text plane: canvas 768x360, transparent bg, gold-dark text lines: 'UNITAS', '6497-1', '17 JEWELS · SWISS MADE'? Task wants exact text: "UNITAS 6497 17 JEWELS SWISS MADE" — draw one line or 3 lines: I'll draw: line1 'UNITAS 6497' (48px), line2 '17 JEWELS' (40px), line3 'SWISS MADE' (34px). All containing required words ✓.

Font display: Georgia serif.

For label sprite: colored dot + text.

Compute bridge local holes... already done.

Balance cock shape local: rounded rect x from -1.6 to d+2.2, y ±1.05, r=0.9, hole circle at (d,0) r=0.6.

Rounded rect helper:
```
function roundedRectPath(x0,y0,x1,y1,r): THREE.Path | Shape
```
Use THREE.Shape with absarc corners:
```
const s = new THREE.Shape();
s.moveTo(x0+r, y0);
s.lineTo(x1-r, y0);
s.absarc(x1-r, y0+r, r, -Math.PI/2, 0, false);
s.lineTo(x1, y1-r);
s.absarc(x1-r, y1-r, r, 0, Math.PI/2, false);
s.lineTo(x0+r, y1);
s.absarc(x0+r, y1-r, r, Math.PI/2, Math.PI, false);
s.lineTo(x0, y0+r);
s.absarc(x0+r, y0+r, r, Math.PI, Math.PI*1.5, false);
```

Bridge geometry: extrude with bevel: bevelEnabled true, bevelThickness 0.12, bevelSize 0.12, bevelSegments 2, curveSegments 24, depth 0.42. After rotate(-PI/2), extrusion up 0..0.42, bevel extends below 0 and above 0.42. Set bridge origin y = 1.72: total 1.60..2.26.

Wait barrel hub top at 1.9 - but bridge top 2.26?? barrel hub top 1.9 vs bridge underside 1.60 — hub passes through barrel hole (r=1.45 vs hub r=1.3 ✓). Bridge hole bottom could clip hub — fine.

Screw_2 jewel positions conflict with screws: screw_1 local (-1.15, -1.55) & screw_2 (-1.15, +1.55)? bridge x starts at -1.9 → screw radius 0.95 near edge ✓. Jewel_1 local (0.8, 2.0)? hole barrel at (0,0) r=1.45; jewel at (0.8, 2.05): distance from hole center sqrt(0.64+4.20)=2.20 > 1.45 ✓ on bridge. Jewel_3 local (2.0, 2.05)? distance from barrel hole center: sqrt(4+4.20)=2.86 > 1.45 ✓; from center hole center (4.2,0): sqrt(4.84+4.20)=2.84 > 1.55 ✓ on bridge ✓. Jewel_2 local (4.2, -1.75)? distance from center hole: 1.75 > 1.55 ✓ (edge 0.2 margin) ✓.

Hmm two jewels same side... fine.

Escape bridge: centered at escape pos (5.67,-3.69), width 2.4, length 2.9 along direction... let me angle it? Keep axis-aligned (x-z): from (escapeX-1.45, escapeZ-1.2) to (+1.45, +1.2). Hole center at escape pos? Hole at local (0,0)? Bridge covers escape pivot; hole r=0.75 over arbor. Jewel_7 at local (0.72, 0.55) y=3.5? bridge y 3.28..3.55: jewel y=3.62. screw_5 at local (-0.72, 0) y=3.72.

Escape bridge screw: screw_5 small r=0.85.

Fine. Balance cock: jewel_13 local (d-1.0, 0.55)?? width half 1.05: place at (d-1.05, 0.6)... distance from hole center (d,0): sqrt(1.1² + 0.6²)=1.25 > 0.6 ✓. y=4.1.

Screw_3 at local (-0.9, 0)? anchor end left edge: x=-0.9 is within shape x from -1.6 ✓ r=0.95 at (-0.9,0): edge distance 0.7 ✓.
Screw_4 at local (d+1.5, 0): within tail (d+2.2) ✓.

Plate jewels 10-14 stay in world; 16 setting lever; 17 balance cock hole top (center over staff at y=4.06? cock spans 3.62..4.05, jewel at y=4.09 sits atop hole? jewel center at y=3.72 with height 0.3 inside hole ✓ as decided.

Hmm wait — jewel_17 sits INSIDE hole region: hole r=0.6; jewel ring outer radius 0.78+0.18 = 0.96 > hole 0.6 — jewel ring sits ON TOP surface around hole ✓ nice.

Jewel size: chaton torus radius 0.78 tube 0.17; ruby cylinder r=0.55 h=0.3. In bridge holes r=1.45/1.55... jewels at edges ✓.

Plate-screw jewels: 4 center lower, 5 third lower, 6 fourth lower, 9 balance lower — hidden under hubs partially (r 1.1 wheel hub / 0.42 arbor)... center jewel y=0.16, plate top 0 — visible around arbor shaft (hub r=1.1 above at y 0.925 though!). Jewel at y=0.16 below wheel — visible in exploded view ✓ (part of fun).

Escape/hour lowers visible ✓.

Right — now the whole scene-building code. Let me be careful with TypeScript strict types. Use helper functions with explicit return types.

Time/effort: write once, correctly.

Let me write the code:

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const tmpV = new THREE.Vector3();

// --- renderer
const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0b0d12);

const camera = new THREE.PerspectiveCamera(38, window.innerWidth/window.innerHeight, 0.5, 300);
camera.position.set(16, 40, 34);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 1.0, -0.5);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 14;
controls.maxDistance = 110;
controls.maxPolarAngle = Math.PI * 0.47;

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
```

Lights, then textures, materials, geometries, then parts, etc.

Note about PMREMGenerator: call before materials used? environment assigned to scene; all materials will use it automatically ✓.

```ts
// --- lights
const key = new THREE.DirectionalLight(0xffffff, 3.0);
key.position.set(24, 38, 18);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.near = 10; key.shadow.camera.far = 100;
key.shadow.camera.left=-28; right=28; top=28; bottom=-28;
key.shadow.bias = -0.0004; key.shadow.normalBias = 0.03;
scene.add(key);
const fill = new THREE.DirectionalLight(0xcdd7ff, 0.55); fill.position.set(-26, 14, -6); scene.add(fill);
const rim = new THREE.DirectionalLight(0xffe0b3, 1.5); rim.position.set(-4, 26, -30); scene.add(rim);
const hemi = new THREE.HemisphereLight(0xa7b4c8, 0x10131a, 0.5); scene.add(hemi);
```

Textures:

```ts
function makePerlage(): THREE.CanvasTexture {
  const s = 1024; const c = document.createElement('canvas'); c.width=c.height=s;
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = '#b9bdc9'; ctx.fillRect(0,0,s,s);
  const r = 44;
  for (let row=-1; row<s/r+1; row++){
    for (let col=-1; col<s/r+1; col++){
      const cx = col*r + (row%2 ? r*0.5 : 0);
      const cy = row*r;
      const g = ctx.createRadialGradient(cx-r*0.22, cy-r*0.22, 4, cx, cy, r*0.98);
      g.addColorStop(0, 'rgba(255,255,255,0.55)');
      g.addColorStop(0.55, 'rgba(205,208,216,0.35)');
      g.addColorStop(0.95, 'rgba(84,88,100,0.55)');
      ctx.beginPath(); ctx.arc(cx, cy, r*0.98, 0, Math.PI*2); ctx.fillStyle = g; ctx.fill();
    }
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}
```
Plate top UV spans 0..1 over the whole plate: texture.repeat.set(1,1) with ClampToEdge; circles ~ 1.75mm across diameter 34mm (17mm radius → 34mm across, circles Ø44px*? hmm circle diameter 88px/1024 * 34mm = 2.9mm — bit big; increase scale by repeat 2? RepeatWrapping with repeat 2: pattern repeats twice across diameter → circles Ø 1.46mm ✓ nice. Set repeat 2,2 (needs wrapping on). Edge artifacts at rim — mostly fine.

Geneva stripes:
```ts
function makeGeneva(): THREE.CanvasTexture {
  const w=512,h=256; canvas; 
  for(let x=0;x<w;x++){
    const s = (Math.sin(x*0.078)+1)/2; // stripes horizontal across? vertical bands
    const v = 140 + 95*s;
    ctx.fillStyle = `rgb(${v+10},${v*0.82|0},${v*0.5|0})`;// gold-ish
    ctx.fillRect(x,0,1,h);
  }
  subtle noise overlay
  const tex...
  tex.wrapS = tex.wrapT = RepeatWrapping;
}
```
Gold-ish: r=v+10, g=v*0.82, b=v*0.5: v=235 → (245,193,117) golden ✓; v=140 → (150,115,70) darker ✓.

Bridge material: map = geneva; color 0xffffff; metalness .8 roughness .3.

Bridge UV in shape coords (x: -1.9..6.1 → 8mm wide; width 5.4): texture repeat: set tex.repeat? Since texture used on both bridges... hmm barrel bridge & escape bridge & cock share? Each mesh material own texture instance or shared fine with different repeats — need separate texture instances per material if repeat differs... Use one texture instance, repeat 1, rotation 0 on all bridges: bridge spans 8 units → 8/512px per px... stripes every ~ (2π/0.078 px=80px = 1.25/(2π)?) — scrolls by... whatever looks like stripes ~1.3mm wide across bridge: stripe period = 2π/0.078 ≈ 80px → texture period 512px covers 512/80 = 6.4 periods; repeat: 1 texture across 8mm shape-units → period 1.25mm ✓ nice.

But stripes should be oriented along bridge length (local x)? My stripes run vertically?? I drew per-column bands varying along x: bands run vertically (along h) → stripes along bridge width (y? texture v). UV: u=x (shape x), v=y (shape y): bands vary along u (x) → stripes run along bridge's y-direction (across width). Geneva stripes typically run along bridge length... rotate the canvas 90°? Just draw columns variations along y? Simply draw bands with x varying (along bridge length) → stripes along bridge width — hmm which looks better? Geneva stripes run ALONG the bridge length in real watches (parallel ridges along the bridge). So stripes along length (x): bands vary along v (y). Draw per-row bands: for y rows fill 1px-height rows: color depends on y. Let me do that. Then on extrusion, v=shape y (across width) → stripes run along bridge length ✓.

Engraving canvas:
```ts
function makeEngraving(): THREE.CanvasTexture {
  w=1024,h=320; ctx transparent;
  ctx.fillStyle='rgba(74,52,18,0.92)'; ctx.textAlign='center';
  ctx.font='600 78px Georgia, "Times New Roman", serif';
  ctx.fillText('UNITAS 6497', w/2, 96);
  ctx.font='600 62px Georgia';
  ctx.fillText('17 JEWELS', w/2, 178);
  ctx.font='italic 600 46px Georgia';
  ctx.fillText('SWISS MADE', w/2, 250);
  // subtle white highlight offset
}
```
Engraved look: draw white-ish offset below: fillStyle rgba(255,240,200,0.35) same text at +2px. Then gold-dark text on top. ✓

Engraving plane sized 5.6 x 1.75 at bridge top: covers (local x -0.4..5.2)? Bridge local x range -1.9..6.1. Plane centered local (2.1, 0, 2.28)?? Plane centered on bridge middle: width (local x) 5.4, height (local z) 1.7. Position local (2.1, y=2.28, 0). rotateX(-PI/2) → plane local y → world -z? Within group-rotated frame fine. Plane aspect: 5.4 x 1.7 → canvas aspect 1024/320 = 3.2; plane aspect 5.4/1.7 = 3.18 ✓.

Bridge decal plane: ensure no depth-fight: y 2.26 + 0.015.

Now materials:

```ts
const M = {
  brass: phys({ color: 0xd8b45c? ... }),
  ...
};
function phys(params) { return new THREE.MeshPhysicalMaterial(params); }
```

Colors:
- brass: 0xC9A24B? richer: 0xCBA355 metalness 1 roughness 0.24 clearcoat 0.35
- brassDark (barrel body? barrel usually brass): use brass
- steel: 0xE6E8EE metalness 1 roughness 0.15 clearcoat 0.55
- steelPolished (hands?): hands brass. steel wheels ✓
- blued: 0x1E3A8A? hmm blued steel screws: 0x23508C metalness 0.85 roughness 0.18 clearcoat 0.7
- gold (chatons, stud): 0xE0AC3F metalness 1 roughness 0.22 clearcoat 0.5
- ruby
- plateTop: tex perlage, metalness 0.55? perlage is brushing — metalness 0.7 roughness 0.42
- plateSide: 0x777d8d metalness 0.9 roughness 0.45
- bridge: geneva
- cock: geneva same
- blackDark: 0x14161c (background floor), floorShadow color
- escapeWheel steel darker? steel ✓

Also handShadow brass.

Now build functions... let me now WRITE the code file fully. I'll narrate briefly in the reply? The reply must be only the code block. OK.

Let me carefully write the JS logic:

```ts
interface PartEntry { obj: THREE.Object3D; base: THREE.Vector3; explodeVec: THREE.Vector3; }
const parts: THREE.Object3D[] = [];
const registry: PartEntry[] = [];
function registerPart(obj: THREE.Object3D, explodeVec: THREE.Vector3) {
  obj.position.copy(obj.userData.basePos ?? new THREE.Vector3()); // set by caller
  obj.userData.basePos = obj.position.clone();
  obj.userData.explodeVec = explodeVec.clone();
  scene.add(obj);
  parts.push(obj); registry.push({obj, base: obj.position.clone(), explodeVec: explodeVec.clone()});
}
```
Caller sets position before register. Simple.

Explode:
```ts
let explodeCur = 0, explodeTarget = 0;
function applyExplode(f: number) {
  for (const e of registry) e.obj.position.copy(e.base).addScaledVector(e.explodeVec, f);
}
```
✓ (No rotation changes.)

Per-frame update:
```ts
function update(s: ReturnType<typeof watch.state>) {
  escape_wheel.rotation.y = -s.escape; escape_pinion.rotation.y = -s.escape;
  fourth_wheel.rotation.y = -s.fourth; fourth_pinion... also small seconds hand: rotation.y = PI/2 - s.second;
  third rotation -s.third; center + cannon + minute wheel + hands rotations -s.center etc.
```

Hands rotation.y = PI/2 - angle.
minute_hand.rotation.y = Math.PI/2 - s.minute; minute_wheel.rotation.y = -s.minute; hour_hand.rotation.y = PI/2 - s.hour; hour_wheel.rotation.y = -s.hour; cannon.rotation.y = -s.center.
fork.rotation.y = palletBaseRot + s.pallet; (pallet base rotation computed: θ_fork).
balance.rotation.y = -s.balance; hairspring breathing scale & slight rotation; jewel? static.
second (small) rotation.y = PI/2 - s.second.

Where balance rotation — balance is the balance_wheel part? balance_wheel group contains staff. Rotation about staff ✓.

Hairspring.rotation.y = -s.balance * 0.10.

Also barrel + mainspring + (hub) rotating: rotation.y = -s.barrel.

Now which parts are in registry — all listed with explodeVec. Balance: radial dir normalized of (bx,bz): magnitude... balance at (7.35,0.92), len 7.39 → dir (0.995, 0.125). explodeVec = dir*5 + (0, 6.2, 0).

Labels attached as children of parts — explode follows ✓.

Now think about balance cock rotation animation? Static.

Ratchet/click/lever static.

Now write geometry builders:

```ts
function gearShape(teeth: number, module: number): THREE.Shape {
  const pitch = module * teeth / 2;
  const root = pitch - module * 0.82;
  const tip = pitch + module * 0.62;
  const pa = Math.PI * 2 / teeth;
  const shape = new THREE.Shape();
  for (let i = 0; i < teeth; i++) {
    const a = i * pa;
    const p = (r: number, frac: number) => [Math.cos(a + pa * frac) * r, Math.sin(a + pa * frac) * r];
    const [x1,y1] = p(root, 0.06); const [x2,y2] = p(root, 0.36);
    const [x3,y3] = p(tip, 0.44); const [x4,y4] = p(tip, 0.58); const [x5,y5] = p(root, 0.70);
    if (i === 0) shape.moveTo(x1,y1); else shape.lineTo(x1,y1);
    shape.lineTo(x2,y2); shape.lineTo(x3,y3); shape.lineTo(x4,y4); shape.lineTo(x5,y5);
  }
  shape.closePath();
  return shape;
}

function gearGeo(teeth, module, thickness, innerR) {
  const shape = gearShape(teeth, module);
  const hole = new THREE.Path(); hole.absarc(0,0,innerR,0,Math.PI*2,true);
  shape.holes.push(hole);
  const geo = new THREE.ExtrudeGeometry(shape, { depth: thickness, bevelEnabled: true, bevelThickness: 0.045, bevelSize: 0.045, bevelSegments: 2, curveSegments: 24 });
  geo.rotateX(-Math.PI/2);
  geo.translate(0, -thickness/2, 0); // center vertically? extrusion y from 0..depth, translate center
  return { geo, rootR: module*teeth/2 - module*0.82, tipR: module*teeth/2 + module*0.62, pitch: module*teeth/2 };
}
```
Wait after rotateX(-PI/2), shape (x,y,z) → (x,z,-y): extrusion z ∈ [0, depth] → y ∈ [0, depth] ✓; shape y → world -z. translate(0, -thickness/2, 0) centers at -thickness/2..thickness/2 (plus bevel ±0.045). ✓

Spokes builder:

```ts
function addSpokes(group, n, rootR, innerR, width, height, material, hubR) {
  for (let i=0;i<n;i++){
    const a = i/n*Math.PI*2 + Math.PI/(2*n);
    const len = rootR - innerR + 1.0; // reach into root
    const box = new THREE.Mesh(spokeGeo? create per wheel — vary length) — create new BoxGeometry per wheel (fine).
    box.position.set(Math.cos(a)*(innerR+len/2-0.5), 0, Math.sin(a)*(innerR+len/2-0.5));
    box.rotation.y = -a;
    box.castShadow = true;
    group.add(box);
  }
}
```
Simplify: spoke length = rootR - innerR + 0.6 (slightly embedded), center at (innerR + rootR)/2 + 0? center = (innerR + rootR + 0.6/2?) whatever: mid = (innerR + rootR)/2. len = rootR - innerR + 0.5.

Box geometry shared? Vary by wheel — just create new BoxGeometry per spoke — fine (few spokes).

Hub: CylinderGeometry(hubR, hubR, thickness*1.5, 32).

Train wheels group origin at (x, wheelY, z) with rim/spokes/hub at y=0 local (geometry pre-centered).

Hub cylinder adds a little: hub at local y=+0.15.

Pinion group: extruded gear no hole? hole innerR=0.34; hub cylinder r=0.62? Pinion collar: cylinder r=0.85, h=0.18 at local y=+0.2? Actually pinion needs to spin in place: fine.

Pallet fork arms:
```ts
function makePalletFork(baseRot): Group
  group at (px, 2.95, pz), rotation.y = baseRot
  children:
  - pivot: cylinder r=0.68 h=0.3 at (0,0,0) — geometry's local y=0? fork arms plane at y=2.95: group origin y=2.95; children y≈0.
  - tail: box 1.3x0.22x0.4 at x=-1.0? arm backward: BoxGeometry(1.5, 0.22, 0.4) at (-0.85, 0, 0) 
  - two arms: BoxGeometry(2.5, 0.24, 0.36) at (1.25+? , 0, ±0.44)? arms from x=0.2 to x=2.7: center at 1.45, len 2.5: at (1.45, 0, ±0.42).
  - tips: boxes (0.9, 0.24, 0.42) at (2.62, 0, ±0.30), rotated ∓0.55 about y (inner angled teeth) — rotate.y = ±? For left arm (z=-0.42) tip rotated +0.6? Just make tip boxes rotated about y by -0.45*sign(z)? Visual fine either way.
```
Arms pointing toward escape wheel: local +x → escape direction (baseRot computed). ✓

Escape wheel center at (escapePos) = (5.67, -3.69): fork pivot at (6.56, -1.25): distance = sqrt(0.89²+2.44²) = sqrt(0.79+5.95)=2.60 ✓ = arm reach 2.7 ✓ tips reach slightly beyond escape center? tips at 2.62 from pivot → near escape center (2.6) ✓ — tips reach just past escape center toward beyond?? tips centered at 2.62 width 0.9 along x: extends to 3.07 → reach escape center +0.47 beyond? Escape wheel radius 0.835 — tips at escape center + 0.47 → inside escape wheel! Teeth overlap!! Arm tips shouldn't go past escape wheel center-ish (teeth are at radius 0.75-0.84: fork tips should reach ~0.9 → from pivot 2.6-0.9=1.7?? Wait geometry: escape wheel center is 2.60 from pivot. Fork tips at 2.62 from pivot would place tips 2.62/2.60 beyond escape center → wrong. Fork tips should reach just PAST the escape wheel teeth on the OTHER side: fork tips at ~2.6+0.7?? No no. Geometry: The fork's pallets engage escape wheel teeth: tips should be AT the teeth radius region relative to escape wheel: pallet face near escape center distance from escape center ≈ 0.75-1.0 radially toward the fork. Escape center is at distance 2.60 from pivot along the fork axis. Pallet arms come from pivot toward escape center; tips reach distance 2.60-0.8 = 1.8?? Hmm: fork arm from pivot: tip at distance d_tip from pivot; tip should be near escape center at distance ~ (2.60 - 0.9) = 1.7?? If the arm reaches only 1.7 from pivot, tip at 1.7-2.6 → tip reaches escape center? no: tip at 1.7 from pivot → distance from escape center = 2.6-1.7 = 0.9 ✓ at teeth ✓. Good: arms length 1.9, tip reaching 1.85. Pallet arms from 0.25 to 1.85 — hmm but earlier I wrote arms length 2.5-2.62. Fix: arms len 1.65 (0.3..1.95), center (1.1, 0, ±0.42) len 1.6; tips at 1.85 (rotated boxes 0.7 long: at 1.78). Tips reaching 2.13 → distance from escape center 0.47 → inside wheel? tip at 2.13 from pivot; escape center 2.6 from pivot; distance tip→center = 0.47; wheel radius 0.835 → tips overlap wheel radius at 0.47 — tips ON the wheel teeth/root — hmm.

Real pallet fork: pallets engage teeth — tips at radius ~0.9 from escape center: tips at 2.6-0.9=1.7 from pivot?? wait direction: pivot between balance and escape? Fork pivot is BETWEEN escape and balance? Geometry: fork pivot at (6.56,-1.25), balance at (7.35,0.92), escape at (5.67,-3.69). Pivot→escape direction = (5.67-6.56, -3.69+1.25)/2.60 = (-0.89, -2.44)/2.60 = angle pointing down-left. So fork arms extend from pivot toward escape center, length 2.6 would end AT escape center. Tips ~2.35-2.45 from pivot → distance to escape center = 0.15-0.25?? That can't be right — physically fork tips at teeth, not center.

Let me reconsider: real Swiss lever escapement: pallet fork pivot is positioned near the escape wheel, arms reach the tooth tips/hollows; fork pivot typically ~1.5-3× wheel radius away. Fork pivot at ~2.0 from escape center; arms reach teeth at ~0.9-1.0 from escape center → arm tip at ~2.0-1.0 = 1.0?? distance from pivot: |pivot - tip| = |2.0 - 0.9| ≈ 1.1?? Hmm: tip should be at ~0.85-1.05 from escape center (engage teeth). tip position = escape center + 0.9*dir(escape→pivot). tip distance from pivot = |2.6 - 0.9| = 1.7? Wait pivot is 2.6 from escape; tip is 0.9 from escape toward pivot → tip distance from pivot = 2.6 - 0.9 = 1.7 ✓. So arm tip at 1.7; arms from 0.2 to 1.7 (length 1.5). Tip placed at 1.62-1.75. OK adjust: arms len 1.5 centered at 0.95 (from 0.2..1.7), tips small boxes at 1.62.

Pallet arms z-offset ±0.42, width 0.34.

fork rotates ±0.2 rad — tips swing ±0.2*1.7 = ±0.34 in z — tooth engagement range ✓.

Escape wheel 15 teeth, tooth pitch 0.1 module; teeth pitch angle 24°; fork z-separation 0.84; teeth gap... fine visually.

Now balance wheel torus etc. Fine.

Floor: CircleGeometry(70) rotated -PI/2, y=-3.4, ShadowMaterial(0.45) + slight color? ShadowMaterial ignores color; use MeshStandardMaterial dark + receiveShadow? Dark standard material with slight roughness and envmap would reflect env — shadow subtle. Use both: MeshStandardMaterial({color:0x11141a, roughness:1, metalness:0}) + receiveShadow + maybe opacity... keep standard material dark. Shadows will show. ✓

Also a huge backdrop? background color handles.

Now assemble/update. Let me write the final file. Also remember `watch.parts`. Also jewels 1..17 named exactly.

Small seconds hand: name small_seconds_hand. Extra parts: center_arbor, small_seconds_hand. ✓

Font for label: use 'Segoe UI'/'sans-serif'.

The heart — let me now actually write it out, being careful with syntax. I'll write the complete file mentally checking each function.

Also: The movement center for explode radial: use (0,0) ✓.

For parts' explode vectors:
```
function vec(x,y,z){ return new THREE.Vector3(x,y,z); }
```
Compute radial:
```
function radialVec(px, pz, radial, lift){ const len = Math.hypot(px,pz) || 1; const dx = px/len, dz = pz/len; return new THREE.Vector3(dx*radial, lift, dz*radial); }
```

For plate: vec(0,-4.5,0). For crown: vec(9, 2.5, 0). stem: vec(7,1.5,0). etc.

Now the code (long). Ensure no TS errors:
- `new THREE.Shape()` etc fine.
- `ctx!` non-null.

Explode call in reset? not needed.

Buttons: explode for toggling; also the keydown space toggles pause (needs watch.paused = !watch.paused; updateButtonText();).

I'll compute `palletBaseRot = Math.atan2(-(escapeZ - pz), (escapeX - px))`? For local +x → world dir (dx,dz): rotation.y = atan2(-dz, dx) [since for rotation.y=θ, local +x maps to (cosθ, 0, -sinθ): want (dx, 0, dz) → cosθ=dx, -sinθ=dz → sinθ=-dz → θ=atan2(-dz, dx) ✓].

dx = escapeX - px, dz = escapeZ - pz.

Balance/etc groups store base rotation? Balance rotates each frame = -s.balance (absolute) ✓ no base rotation needed.

Hands rotation.y = PI/2 - s.minute etc.

Hairspring breathing: hairspring.scale.set(s, 1, s)? Breathing along coils: scale xz & y? just xz: (s, 1, s) — hairspring rotates around balance center keeping center ✓. Slight rotation.y = -s.balance * 0.10.

Now, finally write the code. I'll be careful with syntax errors. Also ensure `registerPart` adds to `parts` array and sets name.

One more: hands' castShadow ✓; jewels castShadow false (tiny).

Let me also think about the escapement tooth count: 15 teeth, half-tooth = 360/15/2 = 12° ✓ = 2π/30 ✓.

Also balance amplitude 1.2π = 216° ✓.

Write it.

For the code below, I'll also add window.__watch, __scene, __camera, __renderer, __ready.

Time readout updates in animation loop.

Also handle case: 'paused' — time not advancing but controls still work ✓.

Also "explode(f)" — set explodeCur/Target and applyExplode + also need it available even when paused ✓.

Edge case — first frame prevTime null handling.

Let me now write the final code file.

Additional polish: slight plate edge: add chamfer torus steel.

Engraving plane material: transparent true, depthWrite false, polygonOffset? Slight y offset 0.02 → ok.

For the bridge decal textures: make geneva texture for bridges (shared instance per material). Bridge material used on bridge extrusions; cock uses separate instance? They can share one — but cock top face also wants stripes ✓ fine share.

Also cap the extruded bridge: DoubleSide? Extrude has front/back caps; side normals fine.

The plate: CylinderGeometry material array [side, top, bottom]: top material with perlage (CylinderGeometry has three material groups ✓ order: side(0), top(1), bottom(2) ✓).

Let me write:

Also remember: gearGeo returns rootR/tipR to position spokes: spokes outer reach rootR-0.15.

Hub for train wheels radius: 1.15 (center/third/fourth). Escape wheel hub 0.7, spokes width 0.5? width vs spacing — thin escape wheels texture... width 0.5, height 0.2.

Also escape wheel needs hub cap? add hub cylinder r=0.7 h=0.5.

Also wheels' teeth 5-6 spokes shadows ✓.

Check distance barrel→center again: barrel hub at (-7.5,-5.0); barrel rim radius 3.5. center pinion at (-3.86,-2.90) radius 0.6: distance 4.2 ✓ they mesh ✓.

Third pinion (0.94..1.36) vs center wheel (0.925..1.375) ✓ same height ✓.

Now jewels on barrel bridge local coords as children computed in world coords with trigonometry — write helper bridgeLocalToWorld(x, z) = (bx + cosθb*lx + sinθb*lz, bz + (-sinθb*lx + cosθb*lz)) with θb = bridge.rotation.y.

Actually simpler: after building bridge mesh and adding to scene with correct rotation, call scene.updateMatrixWorld(true) then use bridge.localToWorld(new THREE.Vector3(lx, 0, lz)) — jewel positions. Do it once at build end before registering jewels. ✓ Let me just do manual trig to avoid surprises.

sin(θb) where θb = -π/6: = -0.5. cos = 0.866.

bridge world for local (lx, lz): wx = -7.5 + 0.866*lx + (-0.5)*lz*? wait worldX = bx + lx*cosθb + lz*sinθb = -7.5 + 0.866*lx + lz*(-0.5). worldZ = bz + (-lx*sinθb + lz*cosθb) = -5.0 + (0.5*lx + 0.866*lz). ✓

Screw_1 local (-1.15, -1.55): wx = -7.5 - 0.996 + 0.775 = -7.72; wz = -5.0 - 0.575 - 1.34 = -6.92. On bridge? bridge spans local x -1.9..6.1 ✓ z ±1.55 < 2.7 ✓.

Screw_2 local (-1.15, +1.55): wz = -5.0 -0.575 +1.34 = -4.235. ✓

Jewel_1 local (0.8, 2.05): wx = -7.5+0.69-1.025 = -7.84; wz = -5.0+0.40+1.77 = -2.83. ✓
Jewel_2 local (4.2, -1.75): wx = -7.5+3.64+0.875 = -2.98; wz = -5.0+2.10-1.515 = -4.41. Hmm distance from center wheel? center at (-3.86,-2.90) distance 1.64 — jewel sits on bridge between holes over the center hub region. Bridge local z -1.75 vs center hole r=1.55 — jewel edge at z -1.75±0.78: spans -1.75+0.78=-0.97..-2.53; hole edge at 1.55 → jewel spans across hole edge (hole region z -1.55..1.55 within |z|<1.55? hole circle centered at (4.2,0) r=1.55; jewel at (4.2,-1.75) center distance from hole center 1.75 > 1.55 ✓ ring inner radius 0.54 → closest edge 1.75-0.54?? jewel torus outer 0.96: closest point of jewel ring to hole center: 1.75-0.96=0.79 > 1.55?? No: 1.75-0.96 = 0.79 < 1.55 → jewel ring overlaps hole edge region (ring outer edge 1.75-0.54?). Wait hole is at center r=1.55; jewel ring spans distances 0.79..2.71 from hole center (center 1.75, ring radius 0.62..0.96, ring thickness 0.18) → ring inner 1.75-0.96=0.79 < 1.55 → part of the ring is over the hole — visually jewel rim slightly over hole — fine actually (looks like jewel seated on hole edge) — hmm but floating over hole edge: ring inner 0.79 < hole 1.55 → ring hangs over hole edge at 1.55?? The ring occupies radii 0.79..2.71; hole spans 0..1.55; overlap 0.79..1.55 — the ring portion over hole void floats — looks OK (jewel seated on bridge around hole edge).

Whatever — acceptable. Move jewel_2 z to -2.1 (further out): ring spans 1.14..3.06 vs hole 1.55 → still overlap 1.14..1.55. z=-2.4: spans 1.44..3.36: overlap 1.44..1.55 tiny ✓. Wire: jewel_2 local (4.2, -2.3)? half-width 2.7: jewel outer 2.3+0.96=3.26 > 2.7 — over bridge edge! Bridge half-width 2.7; jewel at 2.3 with outer 0.96 → 3.26 extends beyond edge 2.7 → floating off bridge. z=-2.0: outer 2.96 > 2.7. z=-1.85: outer 2.81 > 2.7. Hmm half width 2.7 with screws at z=±1.55... too crowded. Let me reshape: make bridge width 6.0 (half 3.0)? Wider bridge looks chunky... alternative: put jewel_2 at local (3.0, -2.2)? distance from center hole center (4.2,0): sqrt(1.44+4.84)=2.50 > 1.55+? outer 0.96 → inner 1.54 ≤ 1.55 — juust touching ✓. Distance from barrel hole center (0,0): sqrt(9+4.84)=3.72 > 1.45 ✓. Jewel at (3.0,-2.2): outer edge 3.0... |z| outer = 2.2+0.96=3.16 > 2.7 ✗ still over.

Alternative: widen bridge to 6.4 (half 3.2): screws at (±1.8), jewels at 2.0: outer 2.96 ≤ 3.2 ✓✓. Bridge width 6.4 vs center wheel r=4.0 — wheel rim sticks out past bridge edges by (4.0 - ~2.5) = 1.5mm each side ✓ good visibility.

Recompute bridge local coords: width 6.4 → y_shape -3.2..3.2. Screws at local (-1.15, ±2.55) (screws r 0.95: edge 2.55+0.95=3.5 > 3.2 ✗). Screw at (-1.15, ±2.1): outer 3.05 ≤ 3.2 ✓. Jewels: jewel_1 local (0.8, 2.1) (outer 3.06 ✓), jewel_3 local (2.0, 2.05) (dist from barrel hole: sqrt(4+4.2)=2.86 > 1.45 ✓; from center hole: sqrt(4.84+4.2)=2.84 > 1.55 ✓; outer 2.05+0.96=3.01 ≤ 3.2 ✓), jewel_2 local (4.2, -2.15): outer 3.11 ✓; dist from hole 2.15 > 1.55+? inner 2.15-0.96=1.19 < 1.55 — hmm inner ring edge over hole by 0.36 — small overlap, looks seated ✓.

OK. Balance cock similar: width 2.0 (half 1.0), hole r=0.6, screws r 0.8 at local (-0.8, 0)? width half 1.0, screw radius 0.8: at z=0 ✓ centered. At tail (d+1.5, 0) ✓.

Jewel_13 cock local (d-1.1, 0.62): |z| 0.62+0.78 = 1.4 > 1.0 ✗. jewel_13 at local (d-1.05, 0.0)?? centered over hole — can't. Place jewel_13 on cock anchor plate tip (the left end): local (-1.0, 0.0) is where screw_3 is... put jewel at local (-0.25, 0)? Over lap with screw... Let me place cock screws at local (-0.6, 0.55) and (-0.6, -0.55)?? Width 2.0: screws r 0.8 at ±0.55: outer 1.35 > 1.0 ✗. Make cock width 2.4 (half 1.2): screws r 0.8 at (d+1.5, 0) & (-0.6, 0)? two screws centered ✓. jewel_13 at local (d-1.05, 0.55)? outer 1.51 > 1.2 ✗. Place jewel_13 at local (d+0.9, 0.75)? outer 1.53 ✗... place jewel_13 at local (d-1.15, 0)?? centered between hole and tail: hole r=0.6 at (d,0); jewel at (d-1.15, 0): distance from hole center 1.15 > 0.6+0.96=1.56?? 1.15 < 1.56 — jewel ring inner edge at 1.15-0.96=0.19 < 0.6 ✗ overlap hole. jewel at (d-1.55, 0): distance 1.55; inner edge 1.55-0.96=0.59 < 0.6 — juust at hole edge ✓ good (like real cock jewel adjacent to hole). |z| outer 0.96 ≤ 1.2 ✓✓. Distance to cock tail: d+2.2 vs d-1.55 fine.

Balance cock: x from -1.6 to d+2.2; screw_3 at (-1.0, 0) r=0.7 (outer edge 1.7 ✓), screw_4 at (d+1.55, 0) r=0.7 ✓. jewel_13 at (d-1.55, 0.0) ✓... wait shaft at (d,0) hole r=0.6; jewel outer edge at distance 1.55+0.96 = 2.51; hole inner 0.59 — jewel surrounds?? no: jewel at (d-1.55, 0) — positioned 1.55 to the LEFT of hole center; ring spans distances 0.59..2.51 from hole center — inner edge 0.59 ≈ hole radius 0.6 → ring embraces hole edge ✓✓✓. Looks like a jewel seated on cock around the hole — perfect.

jewel_17 at balance pos: local? jewel_17 world = balance center. On cock top? cock hole spans y 3.62..4.05 (after extrusion y 3.62 + 0.42 + bevel 0.12 → 3.5..4.14). jewel_17 at y=4.2 — sits atop hole?? rings over hole ✓ jewel at y=4.06 (hole mid)... jewel height 0.3: 3.91..4.21 pokes above cock top 4.05 → slightly proud ✓ fine.

screw_3/4 heads at local (-1.0, 0) & (d+1.55, 0) world y=4.14+0.2 → center y = 4.24; head h 0.32: 4.08..4.4 ✓ on cock top (4.14 with bevel 4.26?) set extrude depth 0.42 with bevel 0.12: total thickness 0.42+2*0.12=0.66; position group y=3.62 → top 4.28. Screws at y=4.28+0.16=4.44? set head center 4.38 (head h 0.32 → 4.22..4.54) overlapping cock top (4.28) slightly below top — screw heads should sit ABOVE top surface: center 4.44 (4.28..4.60). Set screw_3/4 y=4.44. Hmm heads r=0.7 with head cylinder h=0.32 — fine.

jewel_17 at y=4.32 (on cock top, over hole): ring at 4.32: over hole — looks like jewel in hole top ✓.

OK this level of precision is enough.

Barrel bridge: y 1.72..2.34 (depth 0.42 + bevel 0.12 top ≈ 2.26+0.12=2.38?) Let: geometry extrude depth 0.42 + bevel adds ~0.12 above 0.42 → top at 1.72+0.42+0.12=2.26. Set bridge group position y=1.72. Screws on bridge at y=2.26+0.18 → center 2.44, head h 0.32: 2.28..2.60 ✓. Jewels on bridge at y=2.32. Screw_1/2 at local (-1.15, ±2.1) jewel_1 (0.8, 2.1) jewel_3 (2.0, 2.1) jewel_2 (4.2, -2.15). ✓ All ≤ 3.2 ✓.

center upper jewel_12 at (center.x, 1.5, center.z): center wheel top at 1.375 → jewel 1.5 ✓ (ring r outer 0.96; hub r=1.15 → jewel sits INSIDE hub?? hub r=1.15 covers jewel r 0.96! — jewel hidden. Put jewel_12 ON the bridge near center hole at center-local: local (4.2, 2.1)? dist from hole center 2.1 ✓ outer 3.06 ✓. jewel_12 = bridge/center hole jewel (edge). Reorganize jewels:
1 local (0.8, 2.1)
2 local (4.2, -2.15)
12 → local (4.2, 2.1) (other side edge) ✓ dist 2.1 > 1.55 ✓
3 bridge gap (2.0, 2.05)? too many — fine different spots.
...

Jewels final placement (world):
1 bridge/barrel hole edge: local (0.8, 2.1)
2 bridge/center hole edge: local (4.2, -2.15)
3 bridge/gap: local (2.0, 2.0) — dist barrel hole: sqrt(4+4)=2.83>1.45 ✓ dist center hole: sqrt(4.84+4.0)=2.97>1.55 ✓ ✓
4 center lower plate (center) y=0.16 (hidden, explode view)
5 third lower y=0.16
6 fourth lower y=0.16
7 escape bridge top edge: local (0.75, 0.62) y=3.62 (bridge top 3.5? escape bridge: depth 0.42 + bevel at position y=3.1 → top 3.64+0.12=3.76? Let: escape bridge group y=3.05, depth 0.36, bevel 0.1 → top 3.51. jewel_7 at y=3.56. screw_5 at y=3.67.
8 pallet pivot post top: (px, 2.42? ) fork pivot post: cylinder y from 0 to 2.45 at pivot; jewel at y=2.50; fork arms at 2.83..3.07?? Wait fork y-level: escape wheel at 2.95 center (2.77..3.13). Fork arms y 2.83..3.07 around escape ✓. Fork pivot post top must meet fork pivot: post up to 2.83; jewel at 2.72? jewel at pivot y=2.62..2.82 ring below fork ✓ post from 0 to 2.6? Post: cylinder r=0.4 from 0 to 2.62; jewel at y=2.68 (ring), fork pivot disc at y=2.78..3.06 (h 0.28 center 2.92) — jewel ring under fork disc ✓. ✓
   Wait — but the escape wheel passes below fork pivot? Escape wheel at 2.77..3.13 at (5.67,-3.69); fork at pivot (6.56,-1.25) — distance 2.60; fork arms reach to within 2.60-1.7=0.9 of escape center — around teeth ✓.
9 balance lower plate (bx,bz) y=0.16 (hidden below? no — visible: balance staff passes; jewel ring around shaft visible ✓ nice).
10 hour lower plate: (hourX,hourZ) y=0.16 — visible ✓ (hour wheel floats at 3.25).
11 hour upper: same xz y=3.45? hour wheel top 3.475; jewel at y=3.6 — above hour wheel hub, around arbor shaft (r=0.45); jewel ring r inner 0.6 — shaft inside ✓ looks like jewel in hole above wheel ✓. Hmm hour arbor rotates; jewel static — fine.
12 bridge/center hole edge (4.2, 2.1)
13 cock local (d-1.55, 0)
14 barrel hub top cap: (barrel.x, barrel.z) y=1.97 (hub top 1.9 + 0.07) ✓
15 escape bridge near hole: escape-local ( -0.75, -0.55 ) y=3.56 ✓
16 setting lever jewel: at (18.4, 1.0? , -2.1) — setting lever outside plate? Plate at x ≤ 17; jewel at 18.4 floats in air! Setting lever at plate edge inside: place setting lever at (15.2, 1.5?)... Hmm crown/ratchet at stem axis y=1.55 near +x edge (x up to 17). Setting lever at (15.5? , z=-2.8)? Let me place setting lever INSIDE plate near stem: base at (15.2, 0.9, -2.6), small arm toward ratchet. jewel_16 at (15.2, 1.05, -2.6) (above lever pivot). OK.
17 cock top center: balance center y=4.32 → as decided.

Also note jewels inside plate circles near pivots: all static, no rotation ✓.

Now the small seconds hand at fourth arbor: hand built pointing +x, center at (fourthX, 2.72, fourthZ)? fourth wheel top at 2.575; hand at y=2.75. length 5.0 small. castShadow. Name small_seconds_hand ✓.

Minute wheel: spoked decorative at y=2.9? — center wheel top 1.375; cannon pinion at 3.25; minute_wheel between: y=2.5? Third pinion top 1.36 (different x)... minute_wheel at center: y=2.6? meshes nothing: radius 2.6, thickness 0.35, teeth 0? Just spokes r=2.6 with hub — "minute_wheel" name... give gear teeth 24 r=2.4? cosmetic. Make minute_wheel: 24-teeth gear radius 2.4 (module 0.2? pitch = module*teeth/2 = 0.2*24/2 = 2.4 ✓) with 5 spokes. At y=2.55 (below cannon 3.03). ✓

Hour wheel radius 4.8 teeth 96 at y=3.25, spokes 6, thickness 0.4.

cannon pinion: teeth 8, module 0.1, radius 0.4 at y=3.25 thickness 0.35.

Hour wheel meshes cannon pinion: distance = 4.8+0.4 = 5.2 ✓ (placed at 5.2 ✓).

Hands y: minute hand y=3.75, hour hand y=3.68? Hour wheel top 3.475, hour arbor through jewel_11 — hour hand at y=3.72 on arbor (arbor top 3.75) ✓; minute hand on center arbor y=4.15 (center arbor top 4.35) ✓. Hairspring 3.45 — minute hand at 4.15 clears cock top 4.28? cock at (4.3..) not near center ✓.

Center arbor cap at y=4.35 static? part of center_arbor group rotating.

Small seconds etc done.

Explode vectors:
- main_plate: (0,-4.5,0)
- bridge_barrel: radial small + 8.5 up: radial dir of bridge center (-5.4,-4.4): len 7: dir (-0.77,-0.63): vec(-0.77*2.5, 8.5, -0.63*2.5) = (-1.9, 8.5, -1.6) → I'll just use vec(dirX*2.5, 8.5, dirZ*2.5) via radialVec(centerX, centerZ, 2.5, 8.5).
- balance_cock: radialVec(anchorX?, ...) use balance pos: radialVec(bx,bz, 3.0, 9.0).
- escape_bridge: radialVec(escapeX, escapeZ, 2.5, 7.0).
- mainspring_barrel: radialVec(barrel, 4.5, 2.2).
- mainspring: radialVec(barrel, 4.5, 6.5).
- arbor: radialVec(barrel, 4.5, 7.5).
- center_arbor: radialVec(center, 5.0, 5.5).
- center_wheel: radialVec(center, 4.5, 2.6).
- center_pinion: radialVec(center, 5.0, 4.6).
- third_wheel: radialVec(third, 4.5, 2.6); third_pinion: radialVec(third, 5.0, 4.6).
- fourth_wheel: radialVec(fourth, 4.5, 2.6); fourth_pinion: radialVec(fourth, 5.0, 4.6).
- escape_wheel: radialVec(escape, 4.5, 2.6); escape_pinion: radialVec(escape, 5.0, 4.6).
- pallet_fork: radialVec(px,pz? balance-ish, 5.0, 5.5).
- balance_wheel: radialVec(bx,bz, 4.5, 6.2).
- hairspring: radialVec(bx,bz, 4.5, 9.2).
- stud: radialVec(bx,bz, 4.5, 10.2).
- small_seconds_hand: radialVec(fourth, 4.5, 4.0).
- jewels: radialVec(x,z, 3.2, 7.6).
- screws: radialVec(x,z, 2.5, 10.5).
- hour_wheel: radialVec(hour, 4.5, 3.4).
- cannon_pinion: radialVec(center, 5.0, 4.4).
- minute_wheel: radialVec(center, 4.5, 4.2).
- minute_hand: radialVec(center, 3.0, 11.0) → careful: hands explode radially small + up big ✓.
- hour_hand: radialVec(hour, 3.0, 10.5).
- crown: vec(9.0, 2.0, 0).
- stem: vec(7.0, 1.5, 0).
- ratchet_wheel: vec(5.0, 1.8, 0).
- click: vec(6.0, 2.5, 0).
- setting_lever: vec(7.0, 3.0, 0).

Jewels - some jewels on barrel/center bridge cluster — explode radial small + up, fine.

Now labels: labels are children of parts (added before registerPart? add after; registerPart doesn't touch children ✓).

Sprite label assignment:
barrel Mainspring barrel? Use names + text:
- mainspring_barrel: "Barrel" (local (0, 3.6, 0): world y 3.6)
- center_wheel: "Center wheel" (0, 2.4, 0)
- third_wheel: "Third wheel" (0, 2.9, 0)
- fourth_wheel: "Fourth wheel" (0, 3.2, 0)
- escape_wheel: "Escape wheel" (0, 1.8, 0)?? world y = 2.95+1.8=4.75 — high. (0, 1.2, 0)
- pallet_fork: "Pallet fork" (0, 1.1, 0)
- balance_wheel: "Balance" (0, 4.7, 0)
- hairspring: "Hairspring" (0, 1.0, 0) → world y = 3.45+1.0=4.45 near balance label 4.7 — collision? Balance label at (0, 4.7) vs hairspring at (0,1.0→4.45): slight overlap... set balance label (0, 5.0, 0) & hairspring label (0, 0.8, 0)→ 4.25. Hmm hairspring label 4.25 near cock top 4.28... sprite at 4.25 overlaps cock? The label sits slightly above... honestly fine; keep hairspring label offset: (0, 0.55, 0) → 4.0?? overlaps cock/hole area... Let me place hairspring label to the side: local (-2.2, 0.55, 0)?? sprites float above part; fine side offset: label.position.set(2.6, 0.9, 0) → sprite at x offset. OK.
- crown: "Crown" (0, 2.2, 0)
- hour_wheel: "Hour wheel" (0, 1.8, 0) → 5.05? balance similar x... hour at (-8.57,-0.7): separate region ✓
- minute_wheel: "Minute wheel" (0, 1.7, 0)? tiny label maybe skip — label at (0, 1.9, 0) = world 4.45?? minute wheel at y=2.55... label 1.9 → 4.45 colliding with minute hand area — ok-ish. Skip minute_wheel label; have 12 labels.
- cannon_pinion: skip label
- small_seconds_hand: label? skip.
- minute_hand? skip (clutter)
- bridge_barrel: "Train bridge" (0, 1.15, 0)?? bridge group at barrel pos, local y=1.15?? wait bridge basePos at (barrel.x, 1.72, barrel.z)... label local (0, 1.0, 0) → world y 2.72 just above bridge ✓
- balance_cock: "Balance cock" (0, 0.9, 0)→ world y 4.02+? cock group at (anchorX, 3.62, anchorZ): label (0, 1.1, 0) → world 4.72 ✓
- mainspring? skip
- stud? skip

Total 12 labels ✓.

Label sprite scale: (4.2, 1.05, 1). Depth test false → always on top. renderOrder 50.

Now write the code for real. One more consideration: shadows on a circle floor with ShadowMaterial + castShadow from bridges... Bridges at y=1.7+ cast shadows on plate ✓ (key light from above).

Shadow camera bounds must cover ±(26) — set ±30.

Also plate receiveShadow ✓.

Ratchet/click/setting lever — static, no animation.

Money? no.

Loop:
```
let prevT: number | null = null;
renderer.setAnimationLoop((now) => {
  if (prevT === null) prevT = now;
  const delta = Math.min((now - prevT) / 1000, 0.1);
  prevT = now;
  if (!watch.paused) watch.step(Math.min(delta, 1/30));
  if (Math.abs(explodeCur - explodeTarget) > 1e-4) {
    explodeCur += (explodeTarget - explodeCur) * Math.min(1, delta * 6);
    if (Math.abs(explodeTarget - explodeCur) < 1e-3) explodeCur = explodeTarget;
    applyExplode(explodeCur);
  }
  update(watch.state());
  readout.textContent = `t = ${watch.t.toFixed(2)} s · beats = ${Math.floor(5*watch.t)}`;
  controls.update();
  renderer.render(scene, camera);
  (window as any).__ready = true;
});
```

watch.state() each frame returns fresh object — fine.

Update button label helper.

Also make sure `update()` sets rotation values each frame for all animated parts (always, not only when running) ✓ so paused shows static state.

Write now. Also: reset() should also restore state's angles — t=0 derived ✓; also call update once.

Also: when unpausing, delta clamped to 1/30 ✓ handled (min(delta, 1/30) and min(delta, 0.1)).

Alright, final code:

Let me also double check gear teeth counts vs meshing distances vs the ratio requirement: center→third: center.teeth/third.pinion = 80/10 = 8 ✓; third→fourth: 75/10 = 7.5; total 60 ✓. fourth→escape: 80/8 = 10 ✓. barrel→center: 72/12 = 6 ✓ between 4 and 10 ✓.

Also the mainspring_barrel userData teeth 72 radius 3.6 ✓.

Direction signs in update for fourth wheel: fourth angle positive; small seconds hand rotates clockwise → rotation.y = -s.fourth? But hands use PI/2 subtraction. Small seconds hand: use PI/2 - s.second ✓.

For the ratchet? static.

Also escape_pinion: small gear radius 0.4 at escape center y=2.35 ✓ same rotation as escape_wheel ✓.

Note that wheels and pinions at same center: escape wheel (2.95) and escape pinion (2.35) — both rotate together ✓.

center wheel y=1.15 + center pinion y=0.55 same axis ✓ rotate together ✓.

Third wheel y=1.75 + third pinion y=1.15 ✓.

Fourth wheel y=2.35 + fourth pinion y=1.75 ✓.

Center wheel vs third pinion: 1.15 vs 1.15 ✓ same. Third wheel 1.75 vs fourth pinion 1.75 ✓. Escape pinion 2.35 vs fourth wheel 2.35 ✓. Barrel 0.55 vs center pinion 0.55 ✓. 

Barrel band y 0.345..1.095; its teeth? barrel is NOT spoked; meshing teeth? Real barrel is solid mostly... task says barrel is a gear — give barrel a toothed rim band! barrel band cylinder r=3.5: replace with gear-extruded ring: teeth 72, module 0.1, root 3.5-0.09*? blueprint: barrel rim as extruded gear (teeth 72) radius pitch 3.6 — outer tip 3.66, root 3.52, inner r=2.8 (hollow tube). Band height 0.75 at y 0.345..1.095 ✓ — that's literally a toothed band. Then hub + bottom disc. mainspring inside band ✓ visible from above ✓ real barrel ✓✓.

Barrel group children:
- toothed ring (extrude, innerR 2.8): y center 0.72 (rotate? geometry extrude then set mesh position y=0.345+h/2 = 0.72)
- bottom disc: cylinder r=3.55? hmm bottom disc should be inside walls: radius 3.3, h=0.12 at y=0.36. Actually visual: barrel interior visible from top — bottom disc at 0.42 ✓ mainspring at 0.66.
- hub: cylinder r=1.3, y 0.45..1.9.

Wait band teeth at pitch 3.6: barrel rotate animation rotation.y ✓ teeth visible.

Bottom disc r=3.3 at y 0.40 (0.34..0.46).

Everything casts shadow.

Now let me write out the entire file — final.

Careful: jewels/screws rotation.y for random slot angle (screws) ✓.

Label sprite creation:

```ts
function makeLabel(text: string): THREE.Sprite {
  const c = document.createElement('canvas'); c.width = 512; c.height = 128;
  const ctx = c.getContext('2d')!;
  // pill
  const w=512,h=128; const r=54;
  ctx.fillStyle = 'rgba(16,19,26,0.82)';
  roundedRect(ctx, 4, 14, w-8, h-28, r); ctx.fill();
  ctx.strokeStyle = 'rgba(230,210,150,0.55)'; ctx.lineWidth=3; ctx.stroke();
  ctx.fillStyle = '#f2ead6'; ctx.font = '600 44px "Segoe UI", system-ui, sans-serif';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText(text, w/2, h/2 + 2);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const mat = new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: false, depthWrite: false });
  const sprite = new THREE.Sprite(mat);
  sprite.scale.set(4.4, 1.1, 1);
  sprite.renderOrder = 100;
  return sprite;
}
function roundedRect(ctx, x, y, w, h, r) { ... }
```

Label text vertical centering ✓.

OK, and labels: attach so they don't get letters clipped: canvas 512px wide, fillText 44px — "Center wheel" fits (~340px) ✓.

Now writing everything. I'll write the code as compactly as possible while remaining clear. Let me also double check jewel torus: TorusGeometry(0.78, 0.16, 10, 28) rotateX(-PI/2)? torus default ring in x-y plane → rotateX(PI/2): ring in x-z? Torus axis default +z; rotateX(PI/2): +z→ -y? rotation about x by +90°: (0,0,1)→(0,-1,0)? y'= y cos - z sin = -1... so axis → -y — same as +y ring plane ✓ ring in x-z ✓. Use rotation.x = Math.PI/2.

Ruby cylinder r=0.54 h=0.32.

Screws: head CylinderGeometry(r, r, 0.34, 28); slot box gilded? slot dark box (1.4? r=0.95: 1.35, 0.1, 0.3).

Now code:

```ts
function makeScrew(name: string, r: number, mat: THREE.Material, slotAngle: number): THREE.Object3D {
  const g = new THREE.Group();
  const head = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 1.12, 0.34, 28), mat);
  head.castShadow = true;
  const slot = new THREE.Mesh(new THREE.BoxGeometry(r * 1.45, 0.12, 0.26), M.slot ?? dark);
  slot.position.y = 0.19;
  slot.rotation.y = slotAngle;
  g.add(head, slot);
  g.name = name;
  return g;
}
```
Head cylinder axis y default ✓.

Jewel:
```ts
function makeJewel(name): Group with torus + ruby; torus r=0.78 tube 0.17; ruby r=0.54 h=0.30 y=+0.04
```

Hands builder:
```ts
function makeHand(len: number, tail: number, wBase: number, wTip: number, thick: number, mat): Mesh {
  const shape = new THREE.Shape();
  shape.moveTo(-tail, -wBase/2);
  shape.lineTo(len - 1.4, -wTip/2);
  shape.lineTo(len, 0);
  shape.lineTo(len - 1.4, wTip/2);
  shape.lineTo(-tail, wBase/2);
  shape.closePath();
  const geo = new THREE.ExtrudeGeometry(shape, { depth: thick, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.05, bevelSegments: 2 });
  geo.rotateX(-Math.PI/2);
  return new THREE.Mesh(geo, mat);
}
```
Extrude depth → y 0..thick after rotate ✓. Add center boss cylinder to hand group.

Also pointer cap: small circle center boss.

Balance screws: 5 small cylinders: r=0.24 h=0.5 rotated to radial: CylinderGeometry(0.24,0.24,0.55) rotateZ(PI/2)? Cylinder axis y; rotateZ(PI/2) → axis +x ✓ then mesh rotation.y = -a; position (cos(a)*2.52, 2.95?, sin(a)*2.52)? Balance group at (bx,0,bz); rim center y=2.95. So screws at (cos(a)*2.5, 2.95, sin(a)*2.5), axis radial (rotateY(-a)?) local mesh rotation.y = a?? For local +x to point radial dir: rotation.y = -a?? earlier: rotation.y = -a maps local +x to (cos a, 0, sin a) ✓ (rotation θ about y maps local x to (cosθ,0,-sinθ); want (cos a,0,sin a) → cosθ=cos a, -sinθ = sin a → sinθ = -sin a → θ = -a ✓).

Spokes: box rotated same: mesh.rotation.y = -a ✓.

Now code for train wheel:
```ts
function makeTrainWheel(spec, mats): Group {
  const { teeth, module, thickness, innerR, hubR, spokes } = spec;
  const g = new THREE.Group();
  const { rootR, pitch } = ...
  const geo = gear extrusion...
  const rim = new THREE.Mesh(geo, M.wheel); rim.castShadow = true; rim.receiveShadow = true; g.add(rim);
  spokes...
  hub = cylinder at y=0.1 (h = thickness*1.6)
  arbor collar? small cylinder r=0.5 h=thickness*2.2 at y=0? add: real arbor is bare axle — skip (center_arbor part handles).
  return g;
}
```
Hub arbor: third/fourth wheels need hubs — add hub cylinder + small collar? ✓

pinions:
```ts
function makePinion(teeth, module, thickness, name): Group {
  geo = gear extrusion innerR 0.34
  hub: cylinder r=0.55 h=thickness*1.5
  collar: cylinder r=0.8, h=0.16 at y = -thickness/2 - 0.0? offset y=-thickness/2+0.08? Simple: single cylinder r=0.85 h=0.18 at y=+0.15 (hanging collar).
}
```

Mainspring spiral:
```ts
function take spiralCurve(outerR, innerR, turns, tailFrom, tailTo): CatmullRomCurve3
```
points: N = turns*80: for i 0..N: t=i/N; ang = endAng - t*turns*2π; r = outerR - t*(outerR-innerR); pts.push(new Vector3(cos(ang)*r, 0, sin(ang)*r)); then tail points: for j 1..3: r = outerR + j*0.16? tail extends from spiral outer end toward anchor: hmm the spiral outer end is at θ=endAng at r=outerR — tail continues: points (cos(endAng)*(outerR + j*0.14), 0, sin(endAng)*(outerR + j*0.14)) for j=1..3. Total N points + 3. Tube radius 0.075. ✓ Tube geometry 5.3 turns * 80 = 424 + tail; tubularSegments 600, radialSegments 6 ✓ ok.

Spring center at (bx, 0.66, bz)? spiral y=0.66 above bottom disc 0.46 ✓ under hub ✓.

Mainspring group also contains small gold "collet" spiral? Keep one tube.

Barrel band material: brass? classic barrels are brass-ish or steel; use dark bronze brass 0xb08d4a? Use M.brass ✓ visual.

Also add barrel mainspring group rotation -s.barrel.

Now — decide explosion: also plate+balance cock down? covered.

Time also: `readout` element shows t.

Reset button: watch.reset() + update.

Now code! Also double-check: when watch.step(dt) sets t — state() returns angles; in render loop I call update(state()).

Potential pitfall: `watch.t` property name must be `t` for UI. Expose `t` via getter on watch.

Let me now write out the full file text carefully. I'll aim for correctness over brevity.