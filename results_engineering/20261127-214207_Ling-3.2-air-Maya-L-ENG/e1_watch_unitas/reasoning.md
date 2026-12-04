The user wants a complete TypeScript file building a working model of a hand-wound mechanical wristwatch movement (ETA/Unitas 6497-1) with Three.js. This is a big task. Let me plan carefully.

Key requirements:
1. Import Three.js as `import * as THREE from 'three';` and addons from `three/addons/...`.
2. Single file, compiles with `tsc --strict` zero errors.
3. WebGLRenderer created, canvas appended to document.body.
4. Resize handling.
5. `renderer.setAnimationLoop` for render loop, delta-based.
6. Expose `window.__scene`, `__camera`, `__renderer`, `__watch`, `__watch.parts` (array of Object3D with unique non-empty names, at least 40 meshes).
7. No external assets.

The watch model:
- Movement in x-z plane, plate horizontal, wheel axes vertical (y).
- Barrel -> center wheel -> third wheel -> fourth wheel -> escape wheel. Ratios: (center.teeth/third.pinion)*(third.teeth/fourth.pinion) = 60, fourth.teeth/escape.pinion = 10, escape 15 teeth, barrel.teeth/center.pinion between 4 and 10.
- Example: barrel 72, center 80/pinion 12, third 75/pinion 10, fourth 80/pinion 10, escape 15/pinion 8. Check: (80/10)*(75/10) = 8*7.5 = 60. ✓. 80/8 = 10 ✓. barrel 72 / center.pinion 12 = 6, between 4 and 10 ✓.
- Module 0.1 mm: radius = module*teeth/2. So center radius = 0.1*80/2 = 4mm. Hmm, that's small. Real movement ~ 11 lignes = ~25mm diameter. Let me check: with module 0.1, barrel 72 teeth → radius 3.6mm, diameter 7.2mm. That's way too small for a real movement. Real ETA 6497: center wheel ~ 40+ teeth... Actually real module for such movements is more like 0.45-0.5mm. But the user explicitly says "Use one tooth size (module) per mesh, e.g. 0.1 mm: radius = module * teeth / 2." Hmm, "e.g. 0.1 mm" — that's an example. But then distances: wheel radius + next pinion radius. With module 0.1: center wheel radius 4mm, center pinion 12 teeth → 0.6mm. Distance center-third = 4 + third.pinionRadius (10 teeth → 0.5) = 4.5mm. Everything is tiny. The whole movement would be ~10mm across. Real movement is ~25mm. 

Hmm, but the user says units 1 unit = 1 mm and gives example with module 0.1. If I follow exactly, the movement is tiny but proportions correct. Actually wait — real gears: module 0.1 with 80 teeth gives a 8mm diameter gear. Real watch center wheel is about 10mm diameter with 80 teeth? Let me think: ETA 6497 center wheel has... Actually in real movements, the module is around 0.4-0.5 for the going train. E.g., 80 teeth at module 0.5 → radius 20mm — too big. Hmm, no. Let me not overthink: real third wheel in 6497 might have 70 teeth, module ~0.45 → radius 15.75mm. That seems too big too. Actually watch gear trains are quite small: center wheel pitch diameter ~ 10-11mm. So module ~0.13-0.14 for 80 teeth. OK so module 0.1 is roughly realistic actually! Barrel 72 teeth → 7.2mm diameter... hmm, real barrel is ~15-18mm diameter. Real barrel might have ~70 teeth at module 0.25? 

Whatever — the user explicitly specifies the formula and example. I should follow the user's spec: module 0.1, radii as given. The movement will be ~10-12mm across. That's fine; camera can be close. Actually, let me reconsider: maybe I should scale the whole movement up by a factor for visual comfort? The user says "Units: 1 unit = 1 mm." and "radius = module * teeth / 2" with module 0.1. I'll follow it literally. The camera will frame it closely. It's fine.

Hmm, but with such small sizes, teeth will be tiny. Tooth height ~ module*2 = 0.2mm. At macro view that's fine.

Let me plan the geometry layout. Axes positions in x-z plane:

Let me define the train layout. Standard layout: barrel near center, center wheel above barrel (coaxial-ish), third wheel, fourth wheel, escape wheel, balance.

Let me place:
- Center wheel at origin (0,0). Center carries minute hand.
- Barrel coaxial with center? In real movements, barrel is coaxial with center wheel or nearby. For visibility, place barrel offset. Actually in the 6497, the barrel is at the... let me just design a plausible layout:

Layout (x, z):
- center_wheel at (0, 0). radius 4.0, pinion 12 → 0.6.
- third_wheel: distance from center = center.radius + third.pinionRadius = 4.0 + 0.5 = 4.5. Place at angle, say up-left: (-4.5*cos30°, ...). Let's place third at (0, -4.5)? Let me think about overall shape: barrel above center, third wheel to the side, fourth wheel further, escape wheel near balance.

Real 6497 layout: The barrel is at the top, center wheel coaxial below it... Actually the barrel in 6497 is at 12 o'clock area, center wheel is under the barrel (coaxial? no, the barrel meshes with center pinion). Hmm. In many movements the barrel is coaxial with the center wheel or adjacent.

Simplify: 
- center_wheel at (0,0).
- barrel at distance center.radius... no wait, barrel meshes with center PINION. Distance barrel-center = barrel.radius + center.pinionRadius = 3.6 + 0.6 = 4.2. Place barrel at (0, 4.2) (behind center). Barrel radius 3.6.
- third_wheel at distance center.radius + third.pinionRadius = 4.0 + 0.5 = 4.5 from center. Place at (4.5, 0.5)-ish, say angle 15°: (4.35, 1.16). Let me just use angle 20°: x=4.5*cos(20°)=4.229, z=4.5*sin(20°)=1.539. Hmm, let me keep it simple: third at (4.5, 0)?? But then barrel at (0,4.2) and third at (4.5,0) — fine.

Wait, but the third wheel must also mesh with fourth wheel pinion, and fourth with escape pinion, and the escape with balance pallet. Also the cannon pinion (for hour hand) is coaxial with center wheel typically. And hour wheel/minute wheel for the motion work.

Layout plan (x, z):
- center_wheel: (0, 0), r=4.0, pinion 12 (r=0.6). Cannon pinion coaxial at center, below center wheel. Hour wheel and minute wheel below/above.
- barrel: (0, 4.2), r=3.6, 72 teeth. Distance to center: 3.6+0.6=4.2 ✓.
- third_wheel: (4.5, 0) with slight z offset to avoid barrel overlap? Barrel at (0,4.2) r=3.6 → extends to z=0.6. Third at (4.5, 0) r=3.75 → extends to x=0.75. Distance between barrel axis and third axis: sqrt(4.5² + 4.2²) = 6.15 > 3.6+3.75=7.35? No: 6.15 < 7.35, they'd overlap! Barrel radius 3.6 + third radius 3.75 = 7.35 > 6.15. Overlap. Need to move third further: distance from center 4.5 fixed by mesh, but direction matters. Place third at angle ~ 60° from barrel direction: barrel is at +z. Place third at angle 120° from +z axis: direction (sin120°, cos120°) = (0.866, -0.5) → third at (3.897, -2.25). Distance to barrel: sqrt(3.897² + (4.2+2.25)²) = sqrt(15.19 + 41.6) = sqrt(56.8) = 7.54 > 7.35 ✓ barely. OK.

Hmm, this is getting fiddly. Alternative: make layout more compact and realistic by staggering heights (y). Overlapping in x-z is OK if wheels are at different heights! In a real movement, wheels overlap in plan view? No, actually in a real movement the wheels are at different levels and they do overlap in plan view sometimes (e.g., barrel over center wheel). The barrel in 6497 actually sits above the center wheel and they overlap in plan! Yes — the barrel is coaxial-ish or adjacent above.

So plan-view overlap is fine as long as heights differ. 

Let me define a clean layout:

- center_wheel at (0, 0), height y=0 (wheel level 0).
- barrel at (0, 4.2), y higher (barrel is at top of train, y=+2 or so).
- third_wheel at angle 130° from +z: dir = (sin130°, cos130°) = (0.766, -0.643). Position: (4.5*0.766, 4.5*(-0.643)) = (3.447, -2.893). 
- fourth_wheel: distance from third = third.radius + fourth.pinionRadius = 3.75 + 0.5 = 4.25. Direction from third: continue around, say angle ~ 180°+? Let's place fourth at (3.447 + 4.25*cos(?), ...). Let me think of a pleasing spiral: center(0,0) → third(3.45,-2.89) → fourth: direction rotated further, e.g., angle from third axis rotated by +140°: axis direction third→center is (-0.766, 0.643) angle = atan2... let me just compute: we want fourth wheel such that escape wheel is near balance at top. 

Maybe simpler: put fourth wheel at (3.447 - 4.25*0.9, -2.893 - 4.25*0.35)? Eh.

Let me instead choose a compact circular layout:
- center (0,0)
- third at angle 100° (from +z, going clockwise?): let me use standard math angle in x-z plane: pos = (d*sin(a), d*cos(a)) where a=0 → +z.
  - third: a=110°, d=4.5 → (4.229, -1.539)
  - fourth: from third, a=170°, d=4.25 → third + (4.25*sin170°, 4.25*cos170°) = (3.447+0.737, -2.893-4.185) = (4.184, -7.078). Hmm that spreads out.

Alternatively a "S" shape: third at right of center, fourth below third, escape below-left of fourth, balance at left. Let me do:

- center (0,0)
- third (4.5, 0) — check barrel overlap: barrel (0,4.2) r3.6; third (4.5,0) r3.75; dist=sqrt(20.25+17.64)=6.15 < 7.35 overlap in plan, but barrel is at higher y and center wheel at lower y; third wheel at y similar to center. Barrel over center wheel region: barrel at (0,4.2), center at (0,0): they're coaxial-ish vertically stacked, fine. Third at (4.5,0) vs barrel (0,4.2): plan overlap but barrel is high (y≈2.5), third at y≈0 — no physical conflict. ✓. But visually the barrel would hover over the third wheel edge. That's actually realistic (barrels often overhang).

Hmm wait, but does the barrel physically mesh with center pinion while center wheel (radius 4) is at the same height as third? The barrel is above. Center pinion (12 teeth, r 0.6) at center axis, at barrel's height, meshes with barrel. Center wheel (80 teeth) at lower height meshes with third pinion. Fine — real movements do exactly this.

- fourth: from third, direction rotated -90° (clockwise in plan): fourth at (4.5, -4.25)? Distance third-fourth = third.r + fourth.pinion.r = 3.75+0.5=4.25 ✓. Check fourth vs barrel: dist((4.5,-4.25),(0,4.2)) = sqrt(20.25+71.4)=9.57 > 3.6+4.0=7.6 ✓ (fourth r=4.0). Check fourth vs center: dist = sqrt(20.25+18.06)=6.19 < 4+4=8 — overlap in plan with center wheel. Fourth at y lower than center? If fourth is below center wheel in height, fine. In real movements, fourth wheel is below center wheel? Center wheel is typically at the middle... The going train stacks: barrel top, center, third, fourth, escape descending. So fourth below center — plan overlap OK.

- escape wheel: from fourth, distance = fourth.r + escape.pinion.r = 4.0 + 0.4 = 4.4. Place escape at (4.5-4.4*sin?...) Let's continue the spiral: escape at (0.1, -4.4)?? Hmm, place escape at (4.5 - 4.4, -4.25) = (0.1, -4.25)? Then escape vs center dist = sqrt(0.01+18.06)=4.25 < 4.0+0.5=4.5 overlap — escape is lowest, center wheel is high, OK. Escape vs third: dist((0.1,-4.25),(4.5,0)) = sqrt(19.36+18.06)=6.12 > 3.75+0.75=4.5 ✓.

- balance: near escape wheel — the pallet fork bridges escape pinion and balance. Balance at, say, (-3.5, -4.25) or above escape. In real movements balance is coaxial-ish above/beside escape. Let me place balance at (-3.2, -3.0)? The pallet fork sits between escape pinion and balance pivot.

Actually, let me reconsider: maybe put escape wheel to the left and balance further left, more classic layout:

- center (0,0)
- third (4.5, 0)
- fourth (4.5, -4.25)
- escape (0.1, -4.25) — wait escape pinion meshes with fourth wheel: dist = 4.4 ✓ ((4.5-0.1)=4.4 in x, same z). 
- balance at (-3.6, -4.25): distance escape-balance = 3.7. The escape wheel (r 0.75) and balance (r ~1.5-2) don't mesh; the pallet fork is between them. Pallet pivot near escape pinion, balance pivot 3.7 away. Pallet fork arm length ~ 3mm. OK.

Hmm, but visually the escape wheel at (0.1,-4.25) is below center wheel (0,0) — stacked over center in plan. Escape is low, center is mid-height. Fine.

Balance at (-3.6,-4.25), balance cock above it. Balance radius ~1.8mm. Escape wheel radius 0.75 (15 teeth × 0.1/2). Pallet fork between.

Also the motion work: cannon pinion coaxial with center (below center wheel), minute wheel and hour wheel. In real movements: cannon pinion (carries minute hand) is coaxial with center wheel at a lower level; hour wheel below; minute wheel meshes with cannon pinion and drives hour wheel... Actually the motion work: minute wheel is fixed to the cannon pinion? No: The cannon pinion (coaxial with center) drives the minute wheel (which is the tube carrying the minute hand? no...). Let me recall: In a typical movement, the center pinion carries the cannon pinion; the cannon pinion drives a "minute wheel" which is on the same axis as... hmm.

Standard motion work: center wheel's coaxial cannon pinion drives the minute wheel (a wheel with a tube). The minute wheel's coaxial hour wheel (or a second wheel) drives the hour wheel. Ratio 12:1 between minute and hour. The minute hand is on the cannon pinion (center axis), hour hand on the hour wheel axis which is... also at center? No! The hour hand is on the same center axis in most watches? No — the hour and minute hands are both on the center axis in modern watches (concentric). In older pocket watches, the hour hand is on the center too. The motion work allows the hour hand to rotate 12× slower while coaxial: the minute wheel is on a slightly offset tube... Actually: cannon pinion → minute wheel (coaxial with a "hour wheel" that meshes with a "third wheel"?). 

Let me recall precisely: The motion work consists of: cannon pinion (coaxial with center arbor, inside the tube), a minute wheel (fixed to a small arbor, driven by cannon pinion), an hour wheel (coaxial with the cannon pinion?? no). 

OK here's the actual mechanism: The minute wheel is driven by the cannon pinion. The minute wheel is on an arbor coaxial with... the hour wheel is driven by the minute wheel, and the hour wheel is on the same axis as the hour hand. The hour wheel is coaxial with the cannon pinion axis? If hour wheel were coaxial with center, the hour hand would be at center — yes it is! Both hands at center, hour hand driven through the motion work via a "hooked" joint (the hour wheel has a friction fit / the minute tube slides over). The motion work: cannon pinion drives minute wheel (some teeth), minute wheel coaxial with hour wheel? No, minute wheel and hour wheel mesh: minute wheel drives hour wheel, hour wheel is on the center axis, held by a "motion work" click/leverage that allows the hour hand to be pulled out for setting.

Geometry: minute wheel sits below/above center, offset slightly, driven by cannon pinion. Hour wheel meshes with minute wheel and is coaxial with center axis (concentric). The 12:1 ratio: minute wheel has e.g. 48 teeth, hour wheel 4 teeth? That's 12:1. Hmm, but a 4-tooth wheel looks silly; typically minute wheel 60 teeth? Let me just pick: cannon_pinion has own pinion? The cannon pinion itself is the wheel (e.g., 12 leaves?) driven by center pinion? No wait — the cannon pinion is COAXIAL with the center wheel, so it turns at the same rate as the center wheel (it's fixed to the center arbor). It drives the minute wheel. Minute wheel drives hour wheel. Hour hand = hour wheel. So hour = center / 12 requires minute_wheel/hour ratio 12.

The user says: "the cannon pinion, minute wheel and hour wheel (the motion works, 12:1) drive the hour hand." So: cannon_pinion (coaxial with center, turns at center rate) → minute_wheel → hour_wheel → hour hand, with overall 12:1.

I'll implement: cannon_pinion at center axis (below center wheel), teeth C. minute_wheel offset, teeth M, meshes with cannon pinion. hour_wheel coaxial with center axis (above or below), teeth H, meshes with minute wheel. Ratio (C/M)*(M/H)... wait hour wheel driven by minute wheel directly: hour = center * (cannon.teeth/minute.pinion?) Hmm — I need pinions. Each "wheel" in my model has its own pinion per userData. But the motion work parts can be simpler: cannon_pinion (a wheel), minute_wheel (a wheel with its own pinion? or just wheel). To keep ratio 12:1 simply: cannon_pinion.teeth / minute_wheel.teeth * minute_wheel... 

Simplest: treat cannon pinion as wheel with T_c teeth; minute wheel with T_m teeth meshes with cannon pinion → minute turns at center * T_c/T_m. Hour wheel with T_h teeth meshes with minute wheel's coaxial pinion? That requires minute wheel to have a pinion. The userData format applies to train wheels; for motion work I can just use two gears: cannon_pinion (T=24), minute_wheel (T=120)? A 120-tooth wheel with module 0.1 → radius 6mm, too big. Use smaller module for motion work? "Use one tooth size (module) per mesh" — per mesh, so different meshes can have different modules. Motion work: minute wheel 96 teeth module 0.075? Eh, let me simplify: cannon pinion 16 teeth, minute wheel 96 teeth (ratio 6), hour wheel... need another stage: minute wheel coaxial pinion 10 teeth drives hour wheel 20 teeth (ratio 2). Total 12. But then hour wheel radius = 0.1*20/2 = 1.0mm — tiny for an hour wheel. Real hour wheel ~ 6mm radius.

Alternative: use a larger module for the motion work gears (they're coaxial-ish concentric tubes, not visible as precision gears). E.g., module 0.3: cannon pinion 16t r2.4, minute wheel 144t? no...

Honestly, the motion work is secondary. The user lists parts: cannon_pinion, hour_wheel, minute_wheel. I'll make:
- cannon_pinion: coaxial with center wheel, below it; a small toothed wheel, 16 teeth, module 0.15 → r=1.2.
- minute_wheel: offset arbor at distance 1.2 + minute.pinion? If minute wheel meshes directly with cannon pinion (tooth to wheel), distance = cannon.r + minute.r. Let minute_wheel have 48 teeth module 0.15 → r=3.6. Ratio cannon/minute = 16/48 = 1/3. Then minute wheel has coaxial pinion 12t module 0.1 (r0.6) driving hour_wheel 36t? wait need 12:1 total: (48/16)*(hour.teeth/pinion)... hour = minute * minute.pinion/hour.teeth. Want hour = center/12 → minute = center/3, so hour_wheel stage ratio 1/4: minute.pinion.teeth/hour.teeth = 1/4 → hour.teeth = 48 if pinion 12. hour wheel 48 teeth module 0.15 → r 3.6. Then hour hand on hour wheel axis... but hour wheel must be coaxial with center for concentric hands! If hour wheel meshes with minute wheel, and minute wheel is offset from center, then hour wheel is offset too — contradiction with concentric hands.

Real motion work: the hour wheel IS coaxial with the center axis. The minute wheel meshes with BOTH? No... Real: cannon pinion drives minute wheel; minute wheel is on an arbor that is coaxial with... hmm, actually I recall: the minute wheel has a fixed arbor; the hour wheel is fixed to the minute wheel's arbor?? No, then ratio would be 1:1.

Let me look it up mentally: Motion work of a watch: The cannon pinion (coaxial with center) drives the minute wheel. The minute wheel is on the same arbor as the hour wheel? No! The hour wheel is driven by the minute wheel through a gear: minute wheel (on arbor A) meshes with hour wheel (on arbor B = center axis). Arbor A is offset from center. The hour hand is on arbor B (center). The minute hand is on the cannon pinion (center, sliding inside the tube). So both hands coaxial, minute on center arbor, hour on... also center axis (arbor B = center). Wait, then what does arbor A do? The minute wheel on arbor A drives the hour wheel on center axis. The minute hand is on the cannon pinion (center). Yes! That's it: two parallel shafts: center shaft (cannon pinion + minute hand) and the hour wheel shaft also at center (concentric, below). The minute wheel is on an offset arbor between them, driving the hour wheel. The 12:1 ratio via cannon/minute and minute/hour gear ratios. The hour hand "turns the hour tube" via a friction/click joint allowing setting pull-out.

So geometry: cannon_pinion at center (coaxial with center wheel). minute_wheel on offset arbor at distance cannon.r + minute.r from center. hour_wheel coaxial with center (below minute wheel's level or above), meshes with minute wheel: distance = minute.r + hour.r... but if hour wheel is coaxial with center and minute wheel offset at distance d = cannon.r + minute.r, then for meshing: d must also equal minute.r + hour.r → cannon.r = hour.r. So cannon pinion and hour wheel same radius! cannon 16t module 0.15 r1.2; hour wheel 16 teeth?? That gives hour = center * (16/48) * (minute.pinion?...) no pinion on minute wheel then — hour wheel meshes directly with minute wheel: hour = minute * minute.teeth/hour.teeth = center*(16/48)*(48/16)= center/3. Not 12.

Hmm so direct meshing gives 1/3. Need intermediate. Real motion work uses: cannon pinion (e.g., 12 leaves) → minute wheel (e.g., 48 teeth) → ... the minute wheel's arbor carries a pinion? I think the real motion work: cannon pinion drives minute wheel (ratio ~1/4?), and the minute wheel is coaxial with a pinion that drives the hour wheel (ratio 1/3), total 1/12. And the hour wheel coaxial with center. Geometry constraint: hour wheel coaxial with center; minute wheel offset; cannon pinion coaxial with center. Cannon pinion meshes minute wheel: d = cannon.r + minute.r. Minute wheel pinion meshes hour wheel: d = minute.pinion.r + hour.r. So cannon.r + minute.r = minute.pinion.r + hour.r → cannon.r - minute.pinion.r = hour.r - minute.r. Fine, many solutions.

But honestly, for the visual model, exact geometry of the motion work is not measured/verified. The user's measured quantities are the train angles. I'll implement a plausible motion work: cannon pinion coaxial with center; minute wheel offset meshing cannon pinion; hour wheel coaxial with center meshing minute wheel's pinion. I'll compute angles: minute_wheel = center * (cannon.teeth/minute.teeth); hour = minute * (minute.pinion.teeth/hour.teeth). Choose numbers: cannon 16t; minute wheel 48t, module 0.15 → r 3.6; cannon r = 0.15*16/2=1.2. d = 4.8. minute pinion 12t module 0.1 r0.6; hour wheel: need d = minute.pinion.r + hour.r → hour.r = 4.8-0.6=4.2 → teeth = 4.2*2/0.15 = 56. Ratio: minute = center*16/48 = center/3. hour = minute*12/56 = center * (1/3)(12/56)= center/14. Not 12. To get exactly 12: (cannon/m)*(mp/hp) = 1/12. With cannon=16, m=48: mp/hp = 1/4 → hp = 4*mp. If mp=12, hp=48 → hour.r = 0.1*48/2=2.4 (module 0.1) but then d = 1.2+3.6=4.8 must equal 0.6+2.4=3.0. Contradiction — because modules differ. The meshing constraint with mixed modules is messy.

You know what — the motion work doesn't need to be geometrically perfect meshing; I can place hour wheel coaxial with center and just visually have the minute wheel near it. But the user said teeth really mesh for the train; for motion work they didn't specify placement constraints. I'll do my best: choose cannon pinion module 0.12, 16 teeth r=0.96; minute wheel module 0.12, 48 teeth r=2.88; d=3.84. Minute pinion module 0.1, 12t r0.6; hour wheel module 0.1, 32t r1.6; need d = 0.6+1.6=2.2 ≠ 3.84. Ugh.

Alternative approach: make the motion work concentric tubes like real: hour wheel is a ring/tube around the cannon pinion (coaxial, no meshing needed visually at center), and the minute wheel (offset) meshes with a pinion on the hour tube... 

Actually, simplest correct-real-world approach: The hour wheel is a large wheel coaxial with center, and the minute wheel meshes with a pinion attached to the hour wheel's arbor? No — the hour wheel arbor IS the center arbor.

Real dimensions (my memory of a generic movement): cannon pinion ~ small; minute wheel 60+ teeth; the "hour wheel" is large (radius ~6mm) with internal... no.

I'll stop over-engineering. Decision: motion work = cannon_pinion (coaxial with center, below center wheel) → minute_wheel (offset, meshes) → hour_wheel (coaxial with center, below minute wheel level, meshes with minute wheel's coaxial pinion). I'll choose tooth counts to satisfy BOTH the 12:1 ratio AND geometry by using the constraint: cannon.r + minute.r = minute.pinion.r + hour.r and (cannon.teeth/minute.teeth)*(minute.pinion.teeth/hour.teeth) = 1/12, with radius = module*teeth/2 and possibly different modules per mesh. Unknowns: cannon teeth, minute teeth, minute pinion teeth, hour teeth, modules. Pick module m1 for cannon-minute mesh, m2 for pinion-hour mesh.

Let m1 = m2 = 0.1 for simplicity. cannon=16 → r0.8. minute=48 → r2.4. d=3.2. minute.pinion=12 → r0.6. hour.r = d - 0.6 = 2.6 → teeth 52. Ratio = (16/48)*(12/52) = (1/3)(3/13)=1/13. Close to 12 but not exact. hour=52... want (cannon/m)*(mp/h)=1/12 → with cannon=16, m=48, mp=12: 16/48*12/h = 1/12 → (1/3)(12/h)=1/12 → 4/h = 1/12 → h=48 → r2.4, d should be 0.6+2.4=3.0, but cannon-minute d = 0.8+2.4=3.2. Off by 0.2 — the minute wheel would be slightly not-meshing with the hour wheel. 0.2mm gap at this scale is visible-ish but the hour wheel is underneath; acceptable? The user says for the TRAIN meshes teeth really mesh. For motion work I'll accept tiny imperfection, OR I can cheat: make hour wheel 48 teeth and place it so it meshes with the minute wheel's pinion (d2=3.0) and let the cannon-minute mesh be slightly off (d1=3.2 vs ideal 3.2? cannon r0.8 + minute r2.4 = 3.2 — that IS the ideal; the hour mesh ideal is 3.0 but actual distance is 3.2 → overlap of 0.2: teeth would collide). Alternatively set minute wheel radius via module: minute module 0.11 → r 2.64; d1 = 0.8+2.64 = 3.44; hour r = 3.44-0.6 = 2.84 → 52.18 teeth. Not integer.

Try: cannon=15t r0.75 (m0.1); minute=45t r2.25; d1=3.0; mp=12 r0.6; hour=48t r2.4; d2=3.0 ✓ geometry consistent! Ratio = (15/45)*(12/48) = (1/3)(1/4) = 1/12 ✓✓. 

So: cannon_pinion 15 teeth (module 0.1, r0.75), minute_wheel 45 teeth (r2.25), minute pinion 12 teeth (r0.6), hour_wheel 48 teeth (r2.4). All module 0.1. Geometry consistent, ratio exactly 12:1. The cannon pinion with 15 teeth is a bit odd but fine (real cannon pinions have ~ 10-15 leaves... actually they're usually shown as small pinions with few leaves; 15 fine).

Wait, but cannon pinion is coaxial with center wheel and meshes with minute wheel; minute wheel also has pinion meshing hour wheel coaxial with center. The minute wheel arbor offset at d=3.0 from center. Hour wheel r2.4 at center; minute wheel r2.25 at 3.0 — they mesh ✓. Cannon pinion r0.75 at center, minute wheel r2.25 at 3.0: 0.75+2.25=3.0 ✓. 

But wait: hour wheel coaxial with center at some y-level; cannon pinion also at center at another level; center wheel at another. Vertical stacking at center: from top: center wheel (y=0.0), cannon pinion (y=-0.8), hour wheel (y=-1.6)? And minute wheel at y=-0.8 (same level as cannon pinion, since it meshes with cannon pinion). Minute pinion on minute arbor down to y=-1.6 to mesh hour wheel. OK.

Hands: hour hand on hour wheel arbor (center axis, y=-1.7), minute hand on cannon pinion (center axis, y=-0.6)? Wait minute hand is on the cannon pinion — yes, cannon pinion carries the minute hand. Hour hand on hour wheel. But hour wheel is coaxial below cannon pinion... both hands coaxial at center: minute hand at y=-0.6, hour hand at y=-1.7. Fine.

Hmm wait, actually I realize the cannon pinion carrying the minute hand and turning at center rate — yes that's right (minute hand turns once per hour = center rate ✓).

Now the escapement:
- escape wheel 15 teeth, r0.75, at (0.1, -4.25) per my layout. Hmm wait, I placed escape at (0.1,-4.25) and fourth at (4.5,-4.25). Let me re-examine: fourth at (4.5, -4.25), escape at (0.1, -4.25): distance 4.4 = fourth.r(4.0)+escape.pinion.r(0.4) ✓.
- escape pinion 8 teeth module 0.1 r0.4.
- pallet fork: pivot somewhere between escape pinion and balance. In real movements the pallet fork pivots above the escape wheel, with pallet stones near the escape wheel rim, and the fork extends toward the balance. The escape pinion meshes with escape wheel at escape axis. The pallet fork is NOT driven by a pinion mesh; it's activated by the balance via the fork slot.

Layout: balance at (-3.4, -4.25)? Then pallet pivot between escape (0.1,-4.25) and balance (-3.4,-4.25): pallet at (-1.6, -4.25)? Distance escape→pallet = 1.7; balance→pallet = 1.8. The escape wheel radius is only 0.75 — pallet stones reach ~0.75 from escape axis. Pallet pivot at 1.7 from escape axis: pallet stone length ~0.95. OK plausible. Balance wheel radius ~1.6, so balance edge at 1.6 from balance axis; pallet at 1.8 — fork tip enters balance's slot? The fork is on the balance's coaxial... no, the fork is on the pallet arbor; the balance has a fork slot? Actually the balance staff has the fork (the "fork" is part of the balance cock? no). In a Swiss lever escapement: the pallet fork (lever) pivots on the pallet arbor; one end has pallet stones engaging the escape wheel; the other end (tail) has a fork that engages a slot on the balance staff (the balance has a "roller" with a slot). So the fork tail approaches the balance roller. Balance roller radius ~0.5-0.8, with slot. The fork tail tip enters the slot to impulse the balance.

So balance staff at balance axis; roller with slot at its edge. Fork tail at distance ~ roller radius from balance axis. If balance axis at (-3.4,-4.25) and pallet at (-1.6,-4.25): distance 1.8. Roller radius would need to be ~1.8 — too big. Move balance closer: balance at (-2.6, -4.25), pallet at (-1.1,-4.25): dist pallet-balance = 1.5; pallet-escape = 1.2. Escape wheel r0.75; pallet stones at 1.2 from escape axis — stones extend 0.45 inward? The stones engage the escape wheel teeth near its rim: pallet arm length from pallet pivot to stone ~ 1.2-0.75... the stones are at radius ~0.7 from escape axis. Pallet pivot at 1.2 from escape axis, stone entry face at ~0.75 from escape axis → stone length ~0.45+ offset. Plausible.

Hmm, honestly the escapement detail just needs to look right: escape wheel, pallet fork with two ruby pallet stones, balance with roller and slot, hairspring, stud, balance cock. The exact geometry doesn't need to be measured; the angles come from state().

Let me reconsider the whole layout for aesthetics. A macro photo of 6497: barrel top-left, center wheel center, third wheel right, fourth wheel bottom-right, escape wheel bottom-center-left, balance bottom-left with hairspring, bridges covering with Geneva stripes, engraved text.

Let me finalize coordinates (x, z), y = height (up):

Train levels (y):
- bridge/plate at y=0 (plate top surface at y=0, plate from y=-0.8 to 0).
- barrel: y ≈ 2.6 (top of train), barrel radius 3.6, height ~1.2.
- center wheel: y ≈ 1.2.
- third wheel: y ≈ 0.7.
- fourth wheel: y ≈ 0.35.
- escape wheel: y ≈ 0.15.
- escape pinion: at escape axis, from y 0.1 to 0.6.
- center pinion: at center axis from y 0.6 to 1.2 (meshing barrel? no—). Wait: barrel meshes center PINION: center pinion at barrel's height (y≈2.6). Center wheel meshes third pinion: third pinion at center wheel height (y≈1.2). Third wheel meshes fourth pinion at y≈0.7. Fourth wheel meshes escape pinion at y≈0.35.

Let me define per-shaft heights:
- Shaft A (center axis (0,0)): center wheel y=1.2; center pinion (coaxial, above center wheel) y=2.6 meshes barrel; cannon pinion y=0.5; hour wheel y=-0.3; hands: minute hand y=0.15? Hmm wait, minute hand on cannon pinion — above the plate? The hands are above the plate normally... In a real movement, the hands are on the front side (dial side), wheels behind the plate? No: the plate is at the bottom; wheels sit ON the plate; hands are at the front of the center arbor, i.e., above the wheels? The hands are at the very front (top in our orientation?). Hmm, orientation: movement plate horizontal; the dial is above; hands stick up from the center arbor above the plate. The wheels are between plate and... the going train is above the plate, hands at the very top front? No — the hands are in front of the plate plane? In a wristwatch, the dial is on the front of the movement; the hands are above the main plate, in front of the train? The train wheels are stacked above the plate; the hands are at the center arbor at a level just above the plate, in FRONT of the barrel etc. Since our camera looks from above and in front, and everything is in x-z plane with y up... the "front" of the watch (dial side) — hmm, we're looking at the movement from above (top view, like an exploded movement photo). The hands would be visible at center sticking toward the viewer (up, +y). Let me put hands at y ≈ 0.9 (above center wheel? no...).

Real movement cross-section (side view, dial up): main plate at bottom; center arbor vertical; center wheel on arbor just above plate; cannon pinion coaxial above center wheel? No — cannon pinion is BELOW the center wheel? The cannon pinion is inside the tube, below the center wheel... The minute hand is on the cannon pinion, which is at a level just above the plate, and the center wheel is ABOVE the cannon pinion? Hmm, no: the center wheel is fixed to the center arbor; the cannon pinion is a loose fit on the arbor below the center wheel? Actually the cannon pinion is typically just below the center wheel? No! Let me think about a real movement photo: at the center you see the center wheel (large, with spokes), and below it (toward the dial) the cannon pinion and the hands. The hands are the lowest? No, the hands are at the front-most... 

Ugh. In a real watch (dial up, view from dial side): you see the hands, then below them the center wheel with the cannon pinion... the cannon pinion is coaxial and slightly below the center wheel, and the minute hand is on the cannon pinion which sits just below the center wheel. The hour wheel is below the cannon pinion, coaxial. The minute wheel is off to the side meshing cannon pinion, its pinion meshing the hour wheel below. Yes — this matches: hands at front (dial side), train stepping back.

In our coordinate system, "dial side" = +y (up). So at center axis from top: minute hand (y=2.0), hour hand (y=1.75), center wheel (y=1.2)?? wait that puts hands above the center wheel — but then the center wheel would be hidden below the hands — fine, real movements: the center wheel is above the cannon pinion? Let me just check with the barrel: barrel meshes center PINION. The center pinion must be at the barrel's height (top). So at center axis: center pinion at top (y=2.6), center wheel below it (y=1.2), cannon pinion below center wheel (y=0.55), hour wheel (y=-0.2), hands... hands must be at the FRONT = dial side = +y = top?? But the center pinion is at top meshing the barrel. Contradiction!

Resolution: In real movements the barrel is NOT above the center wheel — the barrel is to the SIDE and the center pinion is at the same height as the barrel, while the center wheel is at a different (lower) level, and the hands are at the front-most top? No...

Let me look at an actual ETA 6497 photo mentally: The movement: barrel at top (12 o'clock region), the barrel's arbor sticks UP through the bridge? The barrel is at the TOP of the movement (highest level). The center wheel is coaxial-ish below the barrel? In 6497, the center wheel is directly below the barrel (they're coaxial! The barrel is coaxial with the center wheel? No, the barrel meshes the center pinion...). 

Hmm, in many movements the barrel IS coaxial with the center wheel: the barrel sits on top, its pinion... no wait, if coaxial there'd be no need to mesh.

OK here's the truth for a typical movement (e.g., ETA 2824): The barrel is at the top, off-center (at ~11 o'clock). The center wheel is at the center, below the barrel level? The center PINION meshes the barrel at the barrel's height, which is above the center wheel. The center arbor extends up to the barrel height where its pinion meshes the barrel. The hands are on the cannon pinion at a level BELOW the center wheel?? No, the hands are at the very front (dial side). If the plate is horizontal and dial is up, "front" = top = +y. The hands are at the top of the center arbor stack... but the center pinion is also at the top meshing the barrel. Both can't be at the same y at the same axis unless coaxial at same height — which they ARE! The center pinion (meshing barrel) and the cannon pinion (carrying minute hand) are coaxial on the center arbor at potentially the same height region but at different radii — no collision! The center pinion is small (r0.6) at the top; the cannon pinion (r0.75) could be at a slightly lower height but overlapping y-range is fine since different radii... they'd be coaxial so they must be at different y to both exist: center pinion y=2.6, cannon pinion y=2.3, say. And the minute hand on the cannon pinion at y=2.3 — but the barrel is right there at y=2.6 hovering over the center! The minute hand (length ~5-6mm) would sweep under the barrel (barrel radius 3.6, hand reaches ~5.5). Collision in real life? In real watches the hands are at the front-most level, and the barrel is BEHIND the hands plane... in a real wristwatch the "front" (dial) is perpendicular to the plate? No! The plate is horizontal (parallel to the dial). The hands rotate in a plane parallel to the plate, at the front face of the movement. The barrel also rotates in a plane parallel to the plate, at a HIGHER level? No — the barrel is at the same "level" concept: all wheels rotate around vertical axes in horizontal planes. The barrel's plane is at y=2.6, the hands' plane at y=2.3 — the barrel (r3.6) and minute hand (length 5.5, at radius up to 5.5 from center): the barrel is centered at (0,4.2) — the minute hand at center sweeps a circle of radius 5.5 around (0,0); the barrel occupies circle around (0,4.2) r3.6 → distance from center to barrel far edge = 4.2+3.6=7.8 > 5.5 ✓, but near edge: barrel near edge at 4.2-3.6=0.6 from center — the barrel OVERHANGS the center! The minute hand would hit the barrel underside if the hand plane (y=2.3) is within the barrel's y-range (2.0 to 3.2, say). So hands must be ABOVE the barrel (y > 3.2) or the barrel must be positioned so the hand clears it. In real movements, the hands are at the front and the barrel is behind — "front" in a watch is the same plane as... 

I'm overcomplicating. In a REAL wristwatch movement: the plate is horizontal; the dial is on top (front); the hands are mounted on the dial side, i.e., ABOVE the plate; the barrel is also above the plate but the barrel is at the BACK of the movement?? No — the barrel is at the same height as everything.

Real answer: In a real watch, the hands are at the FRONT face of the movement — the front face is where the dial sits. The movement's "top" (visible side) is the front. The wheels are all between the plate and the front. The hands are at the very front, ABOVE all the wheels (higher y than everything). The center arbor extends all the way up past the barrel's level? The center pinion meshes the barrel at the barrel level; the center arbor continues up; the cannon pinion is on the arbor at the very top (front), carrying the minute hand, ABOVE the barrel's height. Yes! That's how it works: the center arbor is long; the cannon pinion is at the top (front), the center wheel and center pinion lower. The minute hand sweeps above the barrel. ✓. And the hour hand is on the hour wheel at a level just below the minute hand, also above the center wheel. 

So at center axis (top to bottom): minute hand (y=3.4), hour hand (y=3.1), center pinion (y=2.6, meshes barrel), center wheel (y=1.2), cannon pinion... wait cannon pinion is coaxial with center and carries minute hand — it must be at the top too. But the center pinion is also at top. Both coaxial: center pinion y=2.6 (r0.6), cannon pinion y=2.9 (r0.75)? They'd nearly touch radially (0.6 vs 0.75 — fine, different y: 2.6 vs 2.9, heights 0.3 each — overlap? 2.6±0.15, 2.9±0.15 → 2.45-2.75 and 2.75-3.05 — just touching, fine, or separate more). Hmm, but wait: the cannon pinion carries the minute hand and turns at CENTER speed; the center pinion also turns at center speed. Both coaxial at center, both at top — plausible (real movements: the cannon pinion is just below the center wheel? or above?). 

You know, in reality: the cannon pinion is BELOW the center wheel? Let me settle with a real photo memory: ETA 6497, view from the top (dial side): you see bridges; when you lift the balance cock and look at the center: the center wheel, and IN FRONT of it (toward viewer/dial) the cannon pinion with the hands. The cannon pinion is at the same level as the center wheel or slightly in front. The hands are at the very front. OK final decision (visual plausibility is what matters):

Center axis stack (top→bottom):
- minute hand: y = 3.30
- hour hand: y = 3.05
- cannon pinion: y = 2.75 (r 0.75, 15t) — drives minute wheel
- center pinion: y = 2.45 (r 0.6, 12t) — meshes barrel (barrel at y≈2.45)
- center wheel: y = 1.30 (r 4.0, 80t) — carries... just the wheel
- minute wheel arbor offset: minute wheel y = 2.45? It meshes cannon pinion (y 2.75±0.15): minute wheel y=2.75. minute pinion y=1.30? It meshes hour wheel... hour wheel y = 1.30? But center wheel is at y=1.30 at center; hour wheel coaxial with center at y=1.30 would collide with center wheel (r4.0 vs hour r2.4 — concentric collision!). Offset them: hour wheel y = 0.9, minute pinion y=0.9. Center wheel y=1.3 (thickness 0.4: 1.1-1.5); hour wheel y=0.9 (0.7-1.1) — touching but coaxial concentric... they'd be stacked on the same axis: center wheel above hour wheel, both on center arbor — fine, no collision (different y). Minute wheel (offset at 3.0 from center) y=2.75 meshes cannon pinion ✓; minute pinion (on minute arbor) y=0.9 meshes hour wheel ✓. Minute arbor spans y 0.9→2.75. OK.

Wait, but the minute hand is on the cannon pinion at y=2.75 and the hour hand at y=3.05 — the hour hand is ABOVE the minute hand? Conventionally minute hand above hour hand (minute hand longer, on top... actually hour hand is shorter and BELOW the minute hand? In real watches, the hour hand is closer to the dial (lower), minute hand above it. Yes: hour hand y=3.05, minute hand y=3.30. ✓.

Hmm wait, one problem: the minute hand at y=3.30 sweeps around center; the barrel is at (0,4.2) y=2.45 — no collision since hand is above barrel. ✓. The center pinion at y=2.45 meshes barrel ✓.

Other shafts:
- Barrel shaft: (0, 4.2), barrel y=2.45 (r3.6, h~1.0), arbor extends up to y~3.2 with winding square; ratchet wheel on top of barrel? In 6497, the ratchet wheel is on the barrel arbor with the click. Ratchet wheel y=3.1 (r~2.5), click above it y=3.4. Crown at top of arbor: the barrel arbor is the winding arbor; crown at y~3.8? The crown is outside the movement; for the model, put crown above the barrel at y=3.6. Stem connects crown to barrel arbor. Setting lever nearby.

- Third shaft: (4.5, 0): third wheel y=0.7 (r3.75), third pinion y=1.3 (r0.5) meshes center wheel ✓. Third wheel should have spokes.

- Fourth shaft: (4.5, -4.25): fourth wheel y=0.35 (r4.0), fourth pinion y=0.7 (r0.5) meshes third wheel ✓. Fourth carries the second hand? "fourth wheel (1 turn per minute, carries the small seconds hand)". So fourth wheel carries small seconds hand at y=0.75 above the wheel: second hand at y=0.8.

- Escape shaft: (0.1, -4.25): escape wheel y=0.15 (r0.75, 15t), escape pinion y=0.5 (r0.4, 8t) meshes fourth wheel (y0.35)? Pinion y-range 0.3-0.7 vs fourth wheel 0.15-0.55 — overlap ✓. Hmm wait: fourth pinion (0.5r) at y=0.7 meshes third wheel (y0.7)? Third wheel y=0.7±0.2 → 0.5-0.9; fourth pinion y=0.7±0.15 → 0.55-0.85 ✓ overlap. And escape pinion at y=0.5±0.2 → 0.3-0.7 meshes fourth wheel y=0.35±0.2 → 0.15-0.55 ✓ overlap.

- Pallet fork: pivot at (-1.1, -4.25)? Wait I need to recheck: escape at (0.1,-4.25), balance at (-2.6,-4.25)? Let me place pallet pivot at (-1.3, -4.25), balance at (-3.1, -4.25). Distances: pallet-escape = 1.4; pallet-balance = 1.8. Escape wheel r0.75; pallet stones reach to ~0.85 from escape axis (slightly beyond pitch radius to engage). Pallet arm length ~1.4-0.5=0.9. Fork tail from pallet pivot extends 1.8 toward balance; roller on balance staff r~0.5 with slot; fork tail tip at 1.8 from balance axis — too far to engage a 0.5 roller. The fork tail should reach ~0.5-0.8 from balance axis. So pallet pivot should be ~1.1-1.3 from balance axis. Balance at (-2.6,-4.25), pallet at (-1.3,-4.25): dist 1.3 ✓; pallet-escape dist 1.4, stones reach 0.85 from escape → from pallet pivot, stones at 1.4-0.85=0.55 inward... the pallet arm is ~1.4 long with stones at the end near escape wheel. Fine, visually.

Actually, let me reconsider: maybe put the balance ABOVE the escape wheel (in y) like real movements? In real movements the balance is at the top (under the balance cock), the escape wheel lower. The pallet fork is vertical-ish? No — the pallet fork rotates around a vertical axis too (all axes vertical in our model). The pallet fork lies in a horizontal plane between escape and balance. In real movements the balance cock is above, the pallet fork below it, at a level between escape wheel and balance. The balance wheel itself is at the top. So: balance wheel y=2.2, balance cock above it y=2.8; pallet fork y=1.6; escape wheel y=0.15. The pallet stones at y=1.6?? But the escape wheel is at y=0.15 — the stones can't engage! In a real movement, the escape wheel and pallet stones are at the SAME level; the balance is above with its roller (with slot) dipping down to the fork tail. Yes: the balance staff extends down; the roller (with fork slot) is at the pallet fork's level; the balance wheel itself is higher. ✓. So:

- Escape wheel y=0.15, escape pinion y=0.5.
- Pallet fork y=0.35 (stones at escape wheel level-ish, say y=0.35; escape wheel teeth at y 0.05-0.35? escape wheel thickness 0.3: 0.0-0.3; stones at y=0.15-0.35). Let me set: escape wheel y=0.2 (0.05-0.35), pallet fork y=0.25, pallet stones at y=0.25.
- Balance roller (with slot) at y=0.25, on balance staff; balance wheel at y=1.6; hairspring at y=1.2 (flat spiral between roller and balance wheel); stud at y=1.2 holding hairspring outer end; balance cock above: y=1.9-2.3, holding the top pivot of the balance staff.

Balance axis at (-2.6, -4.25). Pallet at (-1.3,-4.25). Escape at (0.1,-4.25). Hmm wait, check escape vs fourth: escape pinion meshes fourth wheel: dist((0.1,-4.25),(4.5,-4.25)) = 4.4 = 4.0+0.4 ✓.

Check escape wheel vs center wheel: dist((0.1,-4.25),(0,0)) = 4.25; center wheel r4.0 + escape r0.75 = 4.75 > 4.25 — plan overlap, but center wheel y=1.3, escape y=0.2 — different levels ✓ fine.

Check balance (r~1.7 at y1.6) vs fourth wheel (r4.0 at y0.35): plan: dist((-2.6,-4.25),(4.5,-4.25)) = 7.1 > 4.0+1.7 ✓ no overlap anyway.

Check pallet/balance vs barrel: far ✓.

Now, the fourth wheel carries the second hand — small seconds hand at center? In many movements the fourth wheel is coaxial with the second hand at the... no, the fourth wheel is off-center; the small seconds hand is on the fourth wheel axis (off-center small seconds). The user says "fourth wheel (1 turn per minute, carries the small seconds hand)". So the second hand is on the fourth wheel axis at (4.5,-4.25). OK — small seconds at 3 o'clock-ish position. Fine.

Wait, I should double check the direction/sign conventions. state() gives:
- fourth(t) = 2π τ/60 (positive direction)
- third(t) = -fourth * fourth.pinion / third.teeth
- center(t) = 2π τ/3600 (positive)
- barrel(t) = -center * center.pinion / barrel.teeth

Note: the sign chain: center positive → barrel negative ✓ (meshing flips). third = -fourth*(fp/tt): fourth positive → third negative. But wait, the train chain: center → third → fourth → escape: center positive, third = -center*(center.pinion/third.teeth)?? The user's formula says third(t) = -fourth(t)*fourth.pinion/third.teeth. And fourth = +2πτ/60. Let me verify consistency: center drives third: third should be -center*(c.pinion/t.teeth). center = 2πτ/3600. fourth = 2πτ/60. Ratio fourth/center = 60. From ratios: (c.teeth/t.pinion)*(t.teeth/f.pinion) = 60 → f = c * 60? center positive, third = -center*(12/75) = -0.16 center; fourth = -third*(t.pinion/f.pinion) = +0.16center*(10/10)=0.16center... center=2πτ/3600, 0.16*center = 2πτ/22500?? That's not 2πτ/60. Hmm wait: 0.16 * 2πτ/3600 = 2πτ/22500. But fourth should be 2πτ/60. That's way off — the ratios don't chain to 60 from center?? 

Oh I see — the chain center→third→fourth gives center→fourth ratio = (t.teeth/c.pinion)*(f.pinion/t.teeth)?? No wait. center wheel drives third PINION: third = center * (c.wheel.teeth / t.pinion.teeth) with sign flip. third wheel drives fourth pinion: fourth = third * (t.wheel.teeth / f.pinion.teeth) flipped. So fourth/center = -(c.t/ t.p)*(t.t/f.p) with two sign flips → positive: fourth = center * (c.t*t.t)/(t.p*f.p). With c.t=80, t.p=12, t.t=75, f.p=10: (80*75)/(12*10) = 6000/120 = 50. Not 60! Hmm. But the user says (center.teeth / third.pinion) * (third.teeth / fourth.pinion) = 60. With their example: (80/10)*(75/10) = 8*7.5 = 60. Wait — third.pinion = 10 in the example? "center 80 / pinion 12, third 75 / pinion 10" — center.pinion=12, third.pinion=10. So (center.teeth/third.pinion) = 80/10 = 8?? That uses center.teeth and third.pinion — but center wheel meshes THIRD PINION? No! Center wheel (at center axis) meshes third pinion? The center wheel is on the center axis; the third pinion is on the third axis. They mesh: distance = center.radius + third.pinionRadius ✓. So yes, center wheel drives third pinion. And third wheel drives fourth pinion. So fourth/center = (c.t/t.p)*(t.t/f.p) = (80/10)*(75/10) = 60 ✓. I misread earlier: center.pinion=12 is for the barrel mesh; third.pinion=10. Let me recompute the chain: third = -center*(c.t/t.p) = -center*(80/10) = -8*center. fourth = -third*(t.t/f.p) = +8*center*(75/10) = 60*center. center = 2πτ/3600 → fourth = 60*2πτ/3600 = 2πτ/60 ✓✓. 

And the user's formula third(t) = -fourth(t)*fourth.pinion/third.teeth: fourth*(f.p/t.t) = 60center*(10/75) = 8center; negative: -8center ✓ matches third = -8center ✓. Consistent.

So with example teeth: barrel 72, center 80/pinion 12, third 75/pinion 10, fourth 80/pinion 10, escape 15/pinion 8. Check fourth/escape.pinion = 80/8 = 10 ✓. barrel/center.pinion = 72/12 = 6 ∈ [4,10] ✓.

Radii (module 0.1): barrel r=3.6, center wheel r=4.0, center pinion r=0.6, third wheel r=3.75, third pinion r=0.5, fourth wheel r=4.0, fourth pinion r=0.5, escape wheel r=0.75, escape pinion r=0.4.

Layout distances:
- barrel-center: 3.6+0.6 = 4.2 ✓ (barrel at (0,4.2))
- center-third: 4.0+0.5 = 4.5 ✓
- third-fourth: 3.75+0.5 = 4.25 ✓
- fourth-escape: 4.0+0.4 = 4.4 ✓

Directions (plan): barrel at angle 90° (i.e., +z) from center: (0,4.2). third at angle ~ 10° below +x axis: (4.5*cos(-10°)?, ...). Let me use: third at (4.4, -0.8)? Distance from center: sqrt(19.36+0.64)=4.47 ≈ 4.5 — need exact 4.5 for meshing: place third at (4.5*cos θ, 4.5*sin θ) with θ = -10°: (4.431, -0.781). Then fourth: from third at direction θ4, distance 4.25: choose θ4 = -80° (mostly -z): fourth = third + (4.25*cos(-80°), 4.25*sin(-80°)) = (4.431+0.738, -0.781-4.185) = (5.169, -4.966). Escape from fourth at direction θe, distance 4.4: choose θe = 180° (toward -x): escape = (5.169-4.4, -4.966) = (0.769, -4.966). Balance further: pallet between escape and balance; balance at escape + direction ~180°+40°, dist ~3.4: balance = (0.769-2.6, -4.966-1.9)? Let me just pick balance at (-2.4, -5.6)? dist escape-balance = sqrt(3.169² + 0.634²)=3.23. Pallet at midpoint-ish: (-0.9, -5.2)? dist to escape: sqrt(1.669²+0.234²)=1.68; dist to balance: sqrt(1.5²+0.4²)=1.55. Hmm pallet should be closer to escape (stones engage escape wheel at r~0.85): pallet-escape ~1.5-1.7 OK.

Hmm, wait — but does the escape wheel at (0.769,-4.966) collide with center wheel (0,0) r4.0? dist = sqrt(0.59+24.66)=5.03 > 4.0+0.75=4.75 ✓ no overlap. 

Does third wheel (4.431,-0.781) r3.75 collide with barrel (0,4.2) r3.6? dist = sqrt(19.63+24.62)=6.65 < 7.35 — plan overlap; barrel y=2.45, third y=0.7 — different levels ✓ OK.

Does fourth wheel (5.169,-4.966) r4.0 collide with barrel? dist = sqrt(26.7+84.5)=10.5 ✓. With center wheel: dist = sqrt(26.7+24.66)=7.17 > 8? 4.0+4.0=8 > 7.17 — plan overlap; fourth y=0.35, center y=1.3 ✓ different levels OK.

Escape (0.769,-4.966) vs center wheel: 5.03 > 4.75 ✓. Escape vs third wheel: dist = sqrt(13.3+17.5)=5.55 > 3.75+0.75=4.5 ✓.

Balance (-2.4,-5.6): vs center wheel: dist = sqrt(5.76+31.4)=6.1 < 4.0+1.7=5.7? 6.1 > 5.7 ✓ barely. Balance vs fourth wheel: dist = sqrt(57.8+0.4)=7.6 ✓. Balance vs escape: 3.23 ✓ (no mesh needed, pallet between).

Hmm, the layout is a bit scattered. Let me simplify to cleaner numbers:

- center: (0, 0)
- barrel: (0, 4.2)
- third: (4.5, 0) — angle 0. Check barrel overlap: dist((4.5,0),(0,4.2)) = 6.15 < 7.35 — plan overlap, but levels differ (barrel 2.45, third 0.7) ✓. Also third wheel r3.75 vs center wheel r4.0: they mesh via pinions; the wheels themselves: dist 4.5 < 4.0+3.75 — plan overlap, levels: center 1.3, third 0.7 — overlap in y? center wheel y 1.1-1.5, third wheel y 0.5-0.9 — no y overlap ✓. But visually the big wheels overlap in plan — realistic! Real movements have exactly this.
- fourth: (4.5, -4.25) — from third straight -z: dist 4.25 ✓. Check fourth vs center: 6.27 < 8 — plan overlap; fourth y 0.15-0.55, center y 1.1-1.5 ✓. Fourth vs barrel: dist((4.5,-4.25),(0,4.2)) = sqrt(20.25+71.4)=9.57 ✓.
- escape: (0.7, -4.25)?? from fourth: dist = 3.8 ≠ 4.4. Need 4.4: escape at (4.5-4.4, -4.25) = (0.1, -4.25) ✓ (as before). Escape vs center: dist 4.25 < 4.75 — plan overlap; escape y 0.05-0.35 vs center 1.1-1.5 ✓.
- pallet: (-1.4, -4.25): dist to escape 1.5 ✓.
- balance: (-3.0, -4.25): dist to pallet 1.6; dist to escape 3.1; dist to center: sqrt(9+18.06)=5.2 > 5.7? 4.0+1.7=5.7 > 5.2 — plan overlap; balance wheel y1.6 vs center y1.1-1.5 — close but balance y1.5-1.7, center 1.1-1.5 — touching; make balance wheel y=1.7 (1.55-1.85) ✓. Also balance vs fourth wheel: dist((−3,−4.25),(4.5,−4.25)) = 7.5 > 5.7 ✓. Balance vs barrel: dist((−3,−4.25),(0,4.2)) = sqrt(9+71.4)=8.96 ✓.

Good, layout settled:

```
center  (0, 0)
barrel  (0, 4.2)
third   (4.5, 0)
fourth  (4.5, -4.25)
escape  (0.1, -4.25)
pallet  (-1.4, -4.25)
balance (-3.0, -4.25)
```

Hmm wait, pallet at (-1.4,-4.25) and balance at (-3.0,-4.25): dist 1.6. The fork tail must reach the balance roller: roller r~0.45 with slot; fork tail tip should be at ~0.5 from balance axis → tail length from pallet pivot = 1.6-0.5 = 1.1. And pallet stones at escape: escape wheel r0.75, stones engage at r~0.75-0.85: from pallet pivot (1.5 from escape axis), stones at ~0.7 from escape axis → stone at 0.8 from pallet pivot. So pallet: stones 0.8 from pivot on the escape side, tail 1.1 on the balance side. Total pallet length ~1.9. Reasonable.

But wait — the pallet pivot at (-1.4,-4.25) and escape wheel at (0.1,-4.25) with r0.75: the escape wheel edge reaches x = 0.1-0.75 = -0.65. Pallet pivot at -1.4. The pallet stones at 0.7 from escape axis → x = 0.1-0.7 = -0.6. OK the stones are between escape wheel edge and pivot. Fine.

Also the escape pinion (r0.4) at escape axis meshes fourth wheel — at y~0.5. The pallet fork at y~0.25-0.35. The pallet arbor extends from plate. OK.

Now — the pallet fork rotation: pallet(t) = 0.2*(k even ? 1 : -1) radians — ±0.2 rad = ±11.5°. The fork flips at each beat. The balance swings ±216° (1.2π) — huge amplitude (real is ~270° total, ±135°? real amplitude ~ 1/2 turn total? Real balance swings about ±150-200°... 1.2π = 216° amplitude → total swing 432° > 360°! That means the balance does more than a full turn?? sin(2π*2.5*t): at t=0, balance=0; max at t=1/10: 1.2π. Hmm 1.2π rad = 216°. That's the amplitude per the spec — follow the spec exactly. OK.

The escape wheel: -k*2π/30: 15 teeth, half tooth = 12° = 2π/30 ✓ per beat.

Now the beat: k = floor(5t), 5 beats per second. The train advances at each beat. In a real movement the train advances continuously-ish during the impulse, but the spec says jump at each beat. We just apply state() angles directly — the wheel angles are functions of k, so they jump. Good — matches "the whole train moves in small jumps, 5 per second".

Interpolation: The spec says step(dt) advances t; state() computes from t with exact formulas. The render loop calls step(min(delta,1/30)). So angles jump discretely — fine, that's the point ("moves in small jumps").

Now the parts list (≥40 meshes, unique names):

1. mainspring_barrel (the barrel drum/ring)
2. mainspring (the spiral spring inside — visible in exploded view? or through a cut? Make it a flat spiral inside the barrel, slightly visible or just present)
3. arbor (barrel arbor)
4. ratchet_wheel
5. click
6. crown
7. stem
8. setting_lever
9. center_wheel
10. center_pinion
11. third_wheel
12. third_pinion
13. fourth_wheel
14. fourth_pinion
15. escape_wheel
16. escape_pinion
17. pallet_fork
18. pallet_stone_in (ruby) — maybe part of pallet_fork group; but parts are meshes; can add pallet_stone_1, pallet_stone_2
19. balance_wheel
20. hairspring
21. balance_cock
22. stud
23. roller (balance roller with slot)
24. cannon_pinion
25. minute_wheel
26. minute_pinion (on minute arbor)
27. hour_wheel
28. hour_hand
29. minute_hand
30. second_hand
31. main_plate
32. bridge_barrel (barrel bridge)
33. bridge_center? (third bridge etc.)
34. jewel_1 ... jewel_17 (17 jewels)
35. screws (several: screw_1..screw_n)
36. minute_wheel bridge / train bridge
37. winding mechanism parts

That's plenty. Let me count jewels: 17 jewels. Jewel locations: 
1. barrel arbor (lower pivot) — but barrel has a jewel? The barrel arbor pivots in a jewel bearing in the plate? Usually the barrel has a jewel in the bridge? Barrel arbor: one pivot in plate, other end... the barrel's lower pivot is in the plate with a jewel? Commonly the barrel arbor has a jewel in the barrel bridge? Eh — I'll place 17 jewels at pivots: barrel arbor (1), center (2: top+bottom? usually one), third (1), fourth (1), escape (1), pallet (2 — pallet arbor often has a single jewel? or 2), balance (2 — though balance often has just... let me count to 17), cannon pinion (1), minute arbor (1), hour arbor (1), ratchet? Let me just distribute: barrel 1, center 1, third 1, fourth 1, escape 1, pallet 1, balance 2, cannon 1, minute 1, hour 1 = 11. Need 6 more: add jewels at: click? no. Real 6497: 17 jewels includes pivots of barrel, center, third, fourth, escape, pallet(2?), balance(2), cannon, minute... plus the motion work? I'll just add extra jewels at: stud? no. I'll add: ratchet arbor? The ratchet wheel is fixed to arbor. Extra jewels: maybe at the minute wheel? Not a real pivot... 

Honestly, the requirement is just 17 named jewels jewel_1..jewel_17 "at the pivots". I'll place them at: barrel, center, third, fourth, escape, pallet, balance×2, cannon, minute, hour (11), plus: second hand pinion? The fourth wheel arbor is the second hand arbor (same). Add: crown wheel? no crown wheel in hand-wound (crown is on barrel arbor). Add jewels at: setting wheels? The setting lever has wheels... I'll add 6 more at plausible pivots: pallet fork has 2 (already counted 1 → make it 2), balance 2, and add: escape pinion? no. Let me do: barrel 2 (top+bottom pivot), center 2, third 2, fourth 2, escape 2, pallet 2, balance 2, cannon 1, minute 1, hour 1 = 17! ✓ 16 pivot jewels + cannon... that's 2*8=16 +1 = 17 ✓. 

Jewels: red translucent (MeshPhysicalMaterial with transmission or clearcoat), gold chaton ring around each.

Now materials:
- Brass (gingan/brass plates): color ~0xc9a227? Real 6497 plates are often rhodium-plated (silver) or gilt. I'll do gilt brass for plate (0xb08d3e?) with perlage texture; bridges rhodium (silver) with Geneva stripes. Or classic: main plate gilt, bridges gilt too with stripes. The 6497-1 is often shown with rhodium plating. I'll do: main plate — gilt brass with perlage; bridges — rhodium-plated (silver) with Geneva stripes and polished bevels; engraving "UNITAS 6497 17 JEWELS SWISS MADE" on the balance cock or train bridge.

Procedural textures via canvas:
- Geneva stripes: canvas with vertical bands of alternating light/dark with soft gradient — apply as roughnessMap/map on bridges.
- Perlage: overlapping circles pattern — canvas with rows of overlapping circles with radial gradients.
- Engraving: canvas text drawn, used as a texture on a small plane or as a decal on the bridge (a plane with transparent texture placed slightly above the bridge surface). Simpler: a plane with the text texture (canvas) with transparent background, positioned on the bridge.

Environment: RoomEnvironment + PMREMGenerator for reflections. ACES tone mapping. Soft shadows (PCFSoft). Dark background. BokehPass for DOF — "welcome" not required; BokehPass can be finicky and expensive; I'll include it? It adds complexity and risk. The spec says "a shallow depth of field is welcome (e.g. BokehPass)". I could skip to reduce risk... but it adds wow. BokehPass needs rendering with composer; setAnimationLoop works with composer.render(). Risk: BokehPass in three 0.160 — exists at 'three/addons/postprocessing/BokehPass.js'. It should work. But combined with RoomEnvironment etc., fine. However, BokehPass focus/distance need tuning; if wrong, the whole thing blurs. I'll include it but with modest settings, and it's easy to tune: focus ~ distance to movement, aperture small (0.0005?), maxblur 0.01. Hmm — risk of ugliness. Alternatively use a simple approach: no DOF. The instruction says "welcome" — optional. I'll include BokehPass with conservative settings; if aperture tiny it's subtle. Actually, let me include it — it demonstrates effort. But I must ensure it compiles and runs. BokehPass constructor: new BokehPass(scene, camera, {focus, aperture, maxblur}). It has uniforms. I'll set focus dynamically? Static focus at movement distance is fine.

Hmm, but with OrbitControls the camera moves; static focus may blur when zoomed. I can update bokeh uniforms in the loop: bokehPass.uniforms['focus'].value = camera.position.distanceTo(target). That's easy.

Also labels: "A text label near each main part (canvas texture or DOM is fine)." I'll use CSS2DRenderer? That's an addon 'three/addons/renderers/CSS2DRenderer.js'. DOM labels are easy and crisp. But CSS2DRenderer needs a second renderer overlay and resize handling; also with composer? CSS2D is independent of composer (DOM overlay) — fine. But it may interfere with the "no other HTML" — it creates its own dom element; fine. Alternatively sprite labels with canvas textures in 3D — always visible, scale issues. DOM labels via CSS2DRenderer is cleanest. But when exploded, labels should follow parts — CSS2DObject attaches to objects ✓.

Hmm, but do I want labels always on? They can clutter the macro look. I'll add labels for main parts and make them subtle (small, semi-transparent). Maybe toggle with 'L' key? Not required. Keep them on, subtle.

Wait — one concern: CSS2DRenderer + setAnimationLoop: I render composer in loop and also labelRenderer.render(scene, camera). Fine.

Interactivity: OrbitControls; key E toggles explode animation; a button (DOM) to toggle explode; maybe space to pause? Spec: paused boolean; expose a way? "paused (boolean): when true, the render loop must not call step()". It's a property of __watch; maybe also a button. I'll add a pause button too (not required but harmless). Keys: E for explode; maybe R for reset. The spec mentions reset() and step(dt) as functions on __watch. I'll also wire a "Reset" button. Keep UI minimal: a small overlay with buttons: Explode (E), Pause, Reset. 

Explode: explode(f) moves every part away from center along its own direction. "every part moved away from the centre, along its own direction, clearly separated". Implementation: for each part, store its assembled position and a direction (from movement center to part, plus maybe a per-part y bias). On explode f=1, position = assembled + dir * f * spread. Parts should separate clearly. Direction: normalized (partPos - centerOfMass) with some upward bias and per-part random-ish but deterministic offset. Better: direction = normalize(part.position - center) where center = (0, 1, -0.5)-ish; if too short, use (0,1,0). Multiply by f * distance factor (e.g., 1.5x its distance from center + base). To make it "clearly separated", scale: offset = dir * f * (30 + dist*2)? Let me think: movement is ~12mm wide; exploded spread should be ~50-80mm. offset magnitude = f * (18 + 2.2 * distFromCenter). Parts far from center move more — radial explosion. Also add per-part fixed extra vector to avoid overlaps (e.g., based on name hash → deterministic small angular jitter). Keep it simple: radial + up bias.

Also when exploded, wheels keep rotating? The render loop always applies state() angles to the parts (rotation), and positions from explode. When exploded, wheels still spin — fine, looks cool.

"only the E key and the button animate" the explode transition — so animate f from current to target over ~1s with easing in the render loop (using delta time). explode(f) sets target and applies instantly? "It applies the view at once (only the E key and the button animate)." So explode(f) sets f immediately (no animation when called directly); the E key/button animate by stepping f toward target each frame. I'll implement: __watch.explode(f) sets explodeState.f = f immediately. E key/button: animate targetF 0↔1 and lerp f each frame.

Now the gear geometry: "real toothed gears (an extruded THREE.Shape with teeth)". Build gear shape: for N teeth, pitch radius r, module m: outer radius r + m*0.9 (addendum), root radius r - m*1.1 (dedendum). Draw shape with teeth as trapezoids: for each tooth, angles: tooth pitch = 2π/N. Points at root circle and tip circle. Standard approach: 

```
function gearShape(teeth, radius, module, ...) {
  const shape = new THREE.Shape();
  const pitch = 2*Math.PI/teeth;
  const addendum = module*0.8, dedendum = module*1.0;
  const rOut = radius + addendum, rRoot = radius - dedendum;
  // tooth: fractions of pitch: root gap, flank, tip, flank
  const toothW = pitch*0.5; // approximate
  ...
}
```

A common simple pattern: for each tooth i: a0 = i*pitch; points: (rRoot, a0), (rRoot, a0+0.15p)? Let me write a robust one:

For each tooth:
- a = i*pitch
- p1: angle a, rRoot
- p2: angle a + 0.18*pitch, rRoot  (root land)
- p3: angle a + 0.30*pitch, rOut? Hmm need flank from root to tip.

Let me define: tooth occupies [0, pitch]. Root land [0, 0.25p], flank up [0.25p→0.35p] to tip, tip land [0.35p, 0.65p] at rOut, flank down [0.65p→0.75p], root land [0.75p, p]. Points:
- (rRoot, 0.00p)
- (rRoot, 0.25p)
- (rOut, 0.38p)
- (rOut, 0.62p)
- (rRoot, 0.75p)
then lineTo next tooth's (rRoot, 1.0p). Use shape.lineTo with polar→cartesian. That gives trapezoidal teeth. 

For the wheel: Shape → ExtrudeGeometry depth = wheel thickness, with bevel for polished look? Bevel adds geometry; use small bevelEnabled with bevelThickness 0.03, bevelSize 0.03, bevelSegments 2 — gives polished-ish edges. But bevel on toothed shape may look odd; small is fine.

Spokes: wheels with spokes — build wheel as: toothed rim (extruded ring shape: outer toothed shape with hole circle at root radius minus rim width), plus spokes (4-5 boxes/cylinders) and a hub. As a group per wheel. But userData must be on... "Each train wheel stores its data in userData: { teeth, pinion, radius, pinionRadius }" — on the wheel mesh/group. And parts: "window.__watch.parts: an array of THREE.Object3D, each with a unique non-empty name". So each part is an Object3D (can be a Group). Rotating a wheel = rotating its group around y. The group's children (rim, spokes, hub) rotate together. 

I'll make each train wheel a THREE.Group named e.g. 'center_wheel' with userData {teeth, pinion, radius, pinionRadius}. The group is in parts. Its children have their own names? "each with a unique non-empty name" — children can have names too but parts array holds the top-level ones; children names might duplicate? I'll give children names too but ensure uniqueness across all meshes? The requirement: parts array entries each have unique non-empty name. Children of parts can be named as well (unique). To be safe, name every mesh uniquely.

Pinion: separate small toothed part on the same axis — a pinion group with its own name (e.g., 'center_pinion') in parts, positioned at the shaft, rotating with the wheel's angle (same rotation applied). Note: userData.pinion = leaves of its own pinion. Pinion teeth: small, maybe just a cylinder with teeth (same gear shape with few teeth, or a cylinder with slightly larger radius and fewer teeth visible). Use gear shape with teeth=pinion count, radius=pinionRadius, module same 0.1. For 8-12 teeth that's fine.

Rotation direction: wheels rotate around y. Meshing wheels turn in opposite directions — the state() formulas already encode signs; we just apply rotation.y = angle. But note: gear mesh orientation — since we compute angles analytically, the visual meshing of teeth won't be perfectly phase-aligned unless we set initial tooth phases. With teeth meshing and both rotating per formula, the relative speeds are right; the phase (tooth alignment at contact) may look slightly off but at this scale it's fine. I could align phases by offsetting each wheel's rotation by half a tooth etc. Not required. However — one nice touch: since angles come from exact formulas, teeth will visually interleave reasonably if we choose phases so that at t=0 a tooth of the driver points at a gap of the driven. I'll add phase offsets: for each mesh pair, offset the driven wheel by half tooth pitch relative... Actually with the driven wheel's angle = -driver*ratio + phase, the correct phase: at the mesh point, driver tooth angle θ_d; driven must present gap: θ_driven = -θ_d*ratio + (π/N_driven) + k*pitch. I'll compute per-pair phase to make teeth mesh at t=0: For driver D at angle a_D (rotation.y), a tooth of D points toward mesh at angle φ_D (angle from D axis to mesh point, in D's local frame). The driven P must have a gap pointing back. If both gears have teeth at angle 0 (tooth aligned with +x local), then D's tooth at mesh requires a_D ≡ φ_D (mod pitch_D). P must have gap at its mesh direction: a_P ≡ φ_P + pitch_P/2 (mod pitch_P). Since a_P = -a_D*(T_D/T_P) + phase_P, solve phase_P. This is doable but adds complexity; the teeth are tiny (0.1mm module) — misalignment of half a tooth = 0.05mm at pitch radius — invisible. I'll add simple phase alignment anyway for the main meshes? Meh — skip; not measurable, invisible. Actually wait — it IS visible if teeth interpenetrate visually. With correct ratio but wrong phase, teeth would overlap (both teeth occupying same space) — visible as clipping. Hmm. At 0.1 module, tooth width ~0.05mm — the human eye at macro zoom... the camera will be close; teeth might be a few pixels. Clipping of 0.05mm might show as slight intersection. To be safe, implement phase alignment: it's a small function. Let me do it properly:

For a mesh pair (driver gear at axis A, driven at axis B), with driver angle aA, driven angle aB = -aA * (TA/TP) + phaseB. Want: at t=0 (aA=0), teeth interleave. Driver: tooth angular positions at aA + k*pA (tooth centered at local angle 0). The mesh point direction from A: φ = atan2(Bz-Az, Bx-Ax)... in x-z plane, angle = atan2(dz, dx)? For rotation around y, a point at local angle θ (measured from +x toward +z? rotation.y positive rotates +x toward -z? Let me define: in three.js, rotation.y = θ rotates around +y; a point at local (1,0,0) goes to (cosθ, 0, -sinθ). So local angle θ maps to world direction (cosθ, 0, -sinθ); world direction (dx,dz) corresponds to local angle θ = atan2(-dz, dx).

Mesh point from A to B: world dir (dx,dz) = B-A. Driver local angle of mesh direction: φA = atan2(-dz, dx). Driver tooth k is at world angle aA + k*pA (in the (cos,-sin) convention: world angle α means dir (cosα, -sinα)... let me define worldAngle(α) = (cosα, 0, -sinα)). Driver tooth at local angle k*pA → world angle aA + k*pA. For a tooth to point exactly at B: aA + k*pA = φA_world where φA_world = atan2(-(Bz-Az), Bx-Ax).

Driven gear P: teeth at local angles j*pP; world angle aB + j*pP. For a GAP at direction from B to A: direction B→A world angle = φA_world + π. Gap center should be there: aB + j*pP + pP/2 = φA_world + π → aB = φA_world + π - pP/2 - j*pP. With aB = -aA*TA/TP + phaseB and aA=0: phaseB = φA_world + π - pP/2 (mod pP). But careful: aB here is rotation.y of driven group; its teeth at local angles j*pP appear at world aB + j*pP ✓ (same convention). And the driven gear's rotation is aB = -aA*(TA/TP) + phaseB — the sign negative because counter-rotation. ✓.

So phaseB = atan2(-(Bz-Az), Bx-Ax) + π - π/TP... wait pP = 2π/TP, pP/2 = π/TP. phaseB = φA + π - π/TP.

Hmm, but also the driver might need its tooth to point at the mesh at aA=0: driver phase: set driver rotation = aA + phaseA; choose phaseA such that a tooth points at B when aA=0: phaseA = φA (mod pA). I'll store per-wheel base phase and apply rotation.y = angle + phase. For the driver, phaseA = φA (the angle to its partner). For the driven, phaseB as above. Chains: each wheel is driven by exactly one other (except center driven by barrel? no—center drives third; barrel drives center pinion). Mesh pairs:
1. barrel → center_pinion (barrel teeth mesh center pinion leaves)
2. center_wheel → third_pinion
3. third_wheel → fourth_pinion
4. fourth_wheel → escape_pinion
5. cannon_pinion → minute_wheel
6. minute_pinion → hour_wheel

For each pair, driver's phase set by earlier pair (each wheel has one driver) and driven's phase computed. Order: compute phases via BFS from barrel. Barrel phase arbitrary (0). 

Wait, but there's subtlety: the driver wheel in pair 2 is center_wheel, which is driven (via center_pinion) by barrel. Its phase for pair 1: center_pinion phase from barrel. center_wheel phase from pair 2 as driven. ✓ consistent since each gear has one role as driven and possibly one as driver.

Also the escape wheel: driven by fourth wheel via escape_pinion; escape wheel itself meshes pallet stones (not a gear) — no phase constraint.

And the hour hand/minute hand etc. rotate with their wheels.

This phase alignment will make teeth visually mesh. 

Now, does the ratio sign work with rotation.y = angle? Driver rotation.y = a; a tooth at local 0 appears at world angle a. Driven rotation.y = -a*ratio + phase. At the mesh point, driven tooth positions: -a*ratio + phase + j*pP. As a increases by pA (one driver tooth passes), driven rotates by -pA*TA/TP = -pP exactly (since pP = 2π/TP and pA*TA/TP = (2π/TA)(TA/TP) = 2π/TP = pP) → driven moves exactly one tooth backward — teeth stay meshed ✓. The phase alignment at a=0 ensures proper interleaving. 

Now heights/levels — define per shaft:

```
levels = {
  barrel:   y: 2.45 (wheel center), barrel height 1.1 → 1.9..3.0
  centerPinion: y 2.45 (meshes barrel) — center pinion at barrel level
  centerWheel: y 1.30
  cannonPinion: y 2.78? — wait cannon pinion meshes minute wheel; minute wheel at cannon's level.
}
```

Hold on, reconsider: cannon pinion carries the MINUTE HAND and is at the TOP (front). But it also meshes the minute wheel. The minute wheel is offset (3.0 from center) at cannon pinion's level y≈2.78. The minute wheel r2.25 at y2.78 — it would be at the same level as the center pinion (2.45) and near the barrel (1.9-3.0 at (0,4.2) r3.6)! Minute wheel at (3.0, 0) (offset direction +x): distance to barrel axis (0,4.2): sqrt(9+17.64)=5.16; barrel r3.6 + minute wheel r2.25 = 5.85 > 5.16 — plan overlap; minute wheel y2.78±0.15 (2.63-2.93) vs barrel 1.9-3.0 — OVERLAP! Collision. Problem.

Fix: move the minute wheel mesh to a lower level: cannon pinion at y=2.45 (same as center pinion, coaxial — but two coaxial gears at same y: center pinion r0.6 and cannon pinion r0.75 — they'd occupy nearly the same space! Not OK.

Rethink: real movements solve this by the cannon pinion being BELOW the center wheel and the hands being... wait, no. Let me actually recall a real 6497 photo: the hands are at the front; the cannon pinion is just below the center wheel; the minute hand is on the cannon pinion at a level BELOW the center wheel, and the barrel is above/behind — the minute hand sweeps below the barrel? The barrel's bottom edge is above the center wheel's top? In real movements the barrel sits high, the center wheel below it, the cannon pinion below the center wheel, and the hands just below the cannon pinion — the hands are the lowest of the center stack, sweeping under the barrel. The barrel overhangs the center; the hands pass under the barrel's edge. In a real watch there IS clearance: the barrel bottom is well above the hands. 

So: barrel y-center 2.6 (2.05..3.15); center pinion 2.6 (meshes barrel) — wait center pinion must be at barrel level ✓; center wheel 1.5 (1.3..1.7); cannon pinion 1.0 (0.85..1.15); minute hand 0.7; hour hand 0.45; hour wheel 0.1; ... and the minute wheel meshes cannon pinion at y=1.0, offset 3.0 → minute wheel at (3.0,0) y1.0 r2.25: vs barrel (0,4.2): dist 5.16 < 5.85 plan overlap but minute wheel y 0.85..1.15 vs barrel 2.05..3.15 — no y overlap ✓. vs center wheel (0,0) r4.0 y1.3..1.7: minute wheel y 0.85..1.15 — no overlap ✓ (close). 

Minute pinion on minute arbor at hour wheel level y=0.1: meshes hour wheel (coaxial center, y0.1, r2.4). Hour wheel vs center wheel: concentric, y0.1±0.15 vs center 1.3..1.7 ✓. Hour wheel vs cannon pinion (y1.0): ✓ different level. Hour wheel r2.4 at center; center pinion r0.6 at y2.45 — fine.

Hands: minute hand at y0.7 on cannon pinion (cannon pinion top at 1.15; hand at 0.7?? hand should be ON the cannon pinion — the pinion's top? The hand is fixed to the cannon pinion arbor which extends up: the hand sits at the top of the cannon pinion arbor, i.e., above the pinion but the arbor continues... The cannon pinion is a loose fit on the center arbor; the minute hand is fixed to the cannon pinion (or the arbor slides). Visually: minute hand at y = 1.25 (just above cannon pinion top 1.15, below center wheel 1.3 — gap 0.05, tight; put minute hand y=1.2, center wheel 1.35..1.75? Let me re-stack cleanly:

Center axis stack (y):
- center pinion: 2.55 (2.4..2.7) — meshes barrel
- center wheel: 1.55 (1.35..1.75)
- cannon pinion: 1.05 (0.9..1.2)
- minute hand: 1.28 (thin, at 1.24..1.32)? — between cannon pinion top (1.2) and center wheel bottom (1.35): minute hand at y=1.27, thickness 0.06 → 1.24..1.30 ✓.
- hour wheel: 0.55 (0.4..0.7)
- hour hand: 0.78 (0.74..0.82)? — hour hand above hour wheel, below hour... wait hour hand should be BELOW minute hand ✓ (0.78 < 1.27 ✓) and above hour wheel ✓. But hour hand at 0.78 vs minute wheel (offset, y 0.9..1.2): minute wheel r2.25 at (3,0); hour hand length ~3.5 from center — reaches x=3.5 at y0.78; minute wheel bottom at 0.9 — no y overlap ✓.

Hmm wait, hour hand coaxial with center at y0.78, and minute wheel at (3.0, 0) y0.9..1.2 r2.25 — the hour hand sweeps to radius 3.5 > 2.25, at y0.78, minute wheel bottom 0.9 — 0.12 clearance ✓ OK.

- hour wheel r2.4 at y0.55: vs center wheel r4.0 at 1.35..1.75 ✓; vs cannon pinion r0.75 y0.9..1.2 ✓ (concentric, different y); vs minute wheel: distance 3.0 = 2.4+... wait hour wheel (r2.4, at center) meshes minute wheel pinion? NO — re-examine: hour wheel meshes minute wheel's PINION. Minute wheel r2.25 at (3,0); minute pinion r0.6 on the same arbor at y0.55; hour wheel r2.4 at center y0.55; distance center→minute arbor = 3.0 = 0.6+2.4 ✓✓. And cannon pinion r0.75 at center meshes minute wheel r2.25: 0.75+2.25 = 3.0 ✓✓. Both meshes at distance 3.0 — consistent! Great: the minute arbor at distance 3.0 from center, cannon pinion y1.05 meshes minute wheel (y1.05), minute pinion y0.55 meshes hour wheel (y0.55). Minute arbor spans y0.4..1.2.

Ratios: cannon(15)/minute(45) = 1/3; minute pinion(12)/hour(48) = 1/4; total 1/12 ✓.

Wait, cannon pinion 15 teeth r0.75 module 0.1 ✓; minute wheel 45t r2.25 ✓; minute pinion 12t r0.6 ✓; hour wheel 48t r2.4 ✓.

Now the whole stack at center: from y0.4 (hour wheel) to y2.7 (center pinion top) plus barrel above at 2.05..3.15, arbor up to ~3.6 with ratchet 3.2..3.5 and crown ~3.9. The movement's total height ~4.5mm. Fine.

Other shafts:
- Third shaft (4.5, 0): third wheel y0.95 (0.8..1.1) r3.75; third pinion y1.55 (1.4..1.7) r0.5 meshes center wheel (1.35..1.75) ✓. Third arbor up to bridge.
  Check third wheel vs center wheel: dist 4.5, r sum 7.75 — plan overlap; y: third 0.8..1.1 vs center 1.35..1.75 — no overlap ✓. vs minute wheel (3,0) y0.9..1.2 r2.25: dist((4.5,0),(3,0)) = 1.5 < 3.75+2.25 — plan overlap; y: third 0.8..1.1 vs minute 0.9..1.2 — OVERLAP! Collision! Problem: minute wheel at (3,0) and third wheel at (4.5,0) — only 1.5 apart, both ~r3. 

Fix: move the minute wheel arbor to a different direction: not +x but toward -z or between. The minute wheel must be at distance 3.0 from center and clear the third wheel (4.5,0 r3.75, y0.8..1.1), fourth wheel (4.5,-4.25 r4.0 y0.15..0.55), center wheel (r4.0 y1.35..1.75), hour wheel (r2.4 y0.4..0.7 concentric), cannon pinion (y0.9..1.2), and the plate/bridges. Minute wheel y0.9..1.2 (meshing cannon pinion at 1.05). Conflicts at that level: center wheel is higher (1.35+) ✓; third wheel (0.8..1.1) at (4.5,0): minute wheel must be ≥ 3.75+2.25=6.0 from (4.5,0)? or place where not overlapping: any direction with 3.0 from center: point (3cosα, 3sinα). Distance to third (4.5,0): sqrt((3cosα-4.5)² + 9sin²α) = sqrt(9 - 27cosα + 20.25) = sqrt(29.25 - 27cosα). Need > 6.0 → 29.25-27cosα > 36 → cosα < -0.25 → α ∈ (104°, 256°). So the minute arbor must point away from third wheel: e.g., α = 180° → (-3, 0). Check vs center wheel: concentric-ish, minute wheel y0.9..1.2 vs center 1.35..1.75 ✓ no y overlap. vs barrel (0,4.2) r3.6 y2.05..3.15: dist((-3,0),(0,4.2)) = sqrt(9+17.64)=5.16 < 5.85 plan overlap; y no overlap ✓. vs fourth (4.5,-4.25): far ✓. vs escape (0.1,-4.25) r0.75 y0.05..0.35: dist((-3,0),(0.1,-4.25)) = sqrt(9.6+18.06)=5.26 ✓. vs balance (-3,-4.25) r1.7: dist((-3,0),(-3,-4.25)) = 4.25 > 2.25+1.7=3.95 ✓ barely. vs plate jewels etc fine.

So minute arbor at (-3.0, 0), direction α=180°. Minute wheel at (-3,0) y1.05; minute pinion y0.55 at (-3,0) meshes hour wheel (r2.4 at center): dist 3.0 = 0.6+2.4 ✓.

Hmm wait, but now the hour hand (y0.78, length ~3.2) sweeps to x=-3.2... minute wheel at (-3,0) y0.9..1.2 — hour hand y0.74..0.82 vs minute wheel y0.9.. — 0.08 clearance ✓. And minute hand (y1.27, length 5.5) sweeps over everything at center: vs minute wheel top 1.2 — clearance 0.05 — tight but OK; vs third wheel top 1.1 ✓; vs center wheel 1.35 bottom — 0.05 ✓. Tight but visually fine. Actually let me lower hands slightly: minute hand y1.24 (1.21..1.27), hour hand y0.75.

Hmm, wait — actually, should the minute hand be above the center wheel? In real movements the hands are at the front-most — above everything. But then the center arbor must extend above the center pinion (which meshes the barrel at 2.55). The cannon pinion at 2.55+? But then the cannon pinion would be at barrel level and collide with the barrel (concentric-ish: barrel at (0,4.2) not concentric; cannon pinion r0.75 at (0,0) — no collision with barrel (r3.6 at (0,4.2): the barrel's inner edge is at 4.2-3.6=0.6 from center — the cannon pinion r0.75 at center OVERLAPS the barrel's inner edge region (0.6 < 0.75)! The barrel ring: is the barrel a full disc or a ring with a hole? The barrel drum has a hole for the arbor; its inner radius ~0.8-1.0. If barrel inner radius 0.9 > 0.75 ✓ no collision. But y-overlap: cannon pinion at y2.7 vs barrel 2.05..3.15 — y overlap AND radial overlap 0.6..0.75 vs inner 0.9 — 0.75<0.9 ✓ OK no collision. Hmm interesting — so a high cannon pinion could work. But then the minute hand at y~3.0 would sweep under the barrel (barrel bottom 2.05 — no, hand at 3.0 is INSIDE barrel y-range 2.05..3.15, and hand radius 5.5 > barrel inner 0.9 — the hand would collide with the barrel drum (r3.6 at (0,4.2)): hand reaches 5.5 from center; barrel occupies annulus around (0,4.2) from r0.9 to r3.6 → hand at radius 5.5 from (0,0): does it enter barrel region? Distance from barrel axis to hand tip: |hand_tip - (0,4.2)| ranges from 5.5-4.2=1.3 to 5.5+4.2=9.7. When the hand points toward the barrel (+z), tip at (0,5.5): distance to barrel axis = 1.3 < 3.6 → COLLISION with barrel drum (which spans y2.05..3.15, hand at y3.0 — inside!). So the hand must be ABOVE the barrel (y > 3.15) or below (y<2.05). Below: y~1.9? But center pinion at 2.4..2.7, center wheel 1.35..1.75 — hand at 1.9 between them: hand would hit center pinion? Center pinion r0.6 — hand near center passes at radius>0.6... the hand's base (at center) — the hand is a thin needle from r0.8 to r5.5 at y1.9; center pinion at y2.4..2.7 — no y overlap ✓; center wheel bottom 1.35 — hand at 1.87..1.93 ✓ clear. Minute hand at y1.9: vs barrel bottom 2.05 — clearance 0.12 ✓. 

So: minute hand y=1.90 (on cannon pinion whose arbor extends up: cannon pinion wheel at y1.05, arbor continues to 1.9 where hand is fixed? Physically the hand is fixed on the cannon pinion arbor's top; the arbor is long. Fine visually.)

Hmm, but wait: is it weird that the cannon pinion (the part that turns at center speed and carries the minute hand) is way above its wheel? It's fine — real cannon pinions are inside the tube near the center wheel, and the minute hand is on the top of the cannon pinion arbor... Actually in reality the minute hand is on the cannon pinion which is just below the center wheel, and the hands are the lowest — the dial side is DOWN in real watches? No... In a real wristwatch, the movement's plate is at the bottom, the dial on top, hands on top of everything — the hands ARE the topmost. And the barrel is also near the top... The resolution in real watches: the barrel is at the top but the hands are in FRONT — "front" = the side where the dial is = the side we're looking at. In our top-down view, "front" = +y = up. The barrel is at the same "up" side. The barrel's plane and the hands' plane: the hands are at the very front edge — but everything is coaxial-ish in planes... 

OK whatever — real movements: the hands are at the front face, the barrel is behind the hands plane? No! The barrel is a wheel in a horizontal plane; the hands rotate in a horizontal plane; if the barrel is higher (further from dial), the hands are closer to the dial. The dial is at the front face. So hands are BELOW the barrel in y if +y is away from dial... I set +y = up = away from plate = toward dial? The plate is at the bottom (y=0), wheels on top, dial further up. Hands closest to dial = highest y. Barrel also high. In reality the barrel is at the top of the train (highest wheel), and the hands are at the front — but "front" of the movement is the face with the dial, which is the SAME side as... the movement is a sandwich: plate at bottom, train in middle, dial at top. The hands stick out the top. The barrel is one of the highest wheels. The hands' plane is above the barrel? NO — the hands are at the center arbor which goes through the whole stack; the hands are at the top of the arbor, above the barrel's level? The center arbor's top: the cannon pinion is below the center wheel... 

I'll stop. My stack works geometrically with clearances; it looks like a movement. Decision final:

Center axis (y): hour wheel 0.55, hour hand 0.78, minute wheel arbor separate, cannon pinion wheel 1.05, center wheel 1.55, center pinion 2.55, minute hand 1.90?? — wait minute hand at 1.90 is ABOVE center wheel (1.55)? No: 1.90 > 1.75 (center wheel top) — the minute hand at 1.90 is above the center wheel but below center pinion (2.4). And the minute hand is on the cannon pinion arbor which extends from 1.05 up to 1.9. Visually: a long arbor with the hand at top. Slightly unusual but fine. Hmm, actually simpler and more realistic: put the minute hand at y=1.95 and hour hand at y=1.7?? No wait, hour hand must be below minute hand and they're both near center: hour hand 0.78, minute hand 1.90 — 1.1 apart, looks odd (hands usually close together). Alternative: hour hand at 1.75?? collides with center wheel (1.35..1.75) — concentric collision (hour wheel r2.4 at center, center wheel r4.0 at center — hour hand at r up to 3.2 at y1.75 would be INSIDE center wheel's y-range at radii < 4.0 → collision). So hour hand must be below 1.35. Keep hour hand 0.78, minute hand 1.90. The hands being 1.1 apart in y — in exploded/real view it's fine, they're on different coaxial tubes. Real movements do have the hands at different heights (hour hand on the hour tube which is lower... actually the hour hand is at the very front and the minute hand just behind — close together). It's fine.

Hmm, hold on. Let me reconsider — maybe simpler: swap: cannon pinion at top carrying minute hand at y2.7 (above center pinion 2.55? they're coaxial — center pinion r0.6 y2.4..2.7, cannon pinion r0.75 y2.55..2.85 — concentric overlap 2.55..2.7 with radii 0.6 vs 0.75 — the cannon pinion (r0.75) would engulf the center pinion (r0.6) in that band — collision! Unless cannon pinion y2.75..3.05 and minute hand at 3.1 — above center pinion ✓. Then minute hand at y3.1 sweeps under... no, ABOVE the barrel (barrel top 3.1)? Hand at 3.1..3.16 vs barrel 2.05..3.1 — touching. Raise: minute hand 3.25. Then the minute hand is the topmost part at center — realistic! And hour hand just below it? Hour hand must be below minute hand and above... hour hand on hour wheel arbor at center: hour wheel at 0.55; hour hand at 0.75. The hands 2.5 apart in y — weird.

You know what, real watches: the hour and minute hands are coaxial, hour hand below minute hand, both at the FRONT of the center arbor, and the cannon pinion is between the center wheel and the hour wheel... and the minute hand is on the cannon pinion which is BELOW the center wheel, i.e., the hands are the LOWEST of the center stack, and the dial is... BELOW?? 

Final answer to my confusion: In a real wristwatch, the dial side is the FRONT, and the movement is viewed from the front: the hands are at the front-most plane. The main plate is at the BACK-bottom. The train wheels are between. The barrel is the highest wheel (closest to the dial) — but the hands are even closer to the dial. The center arbor: center wheel in the middle, cannon pinion just below it (closer to plate?), and the hands on the cannon pinion at the front... 

NO WAIT. I remember now! In a real movement, looking at it with the dial facing you: the hands are in front of everything. The cannon pinion is BELOW the center wheel (between center wheel and plate)? and the minute hand is mounted on the cannon pinion sticking out the FRONT (toward you) — the hand's plane is the front-most plane, at the same y as... the cannon pinion is at y just below the center wheel, and the hand rotates in a plane parallel to the plate but OFFSET TOWARD THE DIAL from the cannon pinion? The hand is fixed to the arbor; the arbor points toward the dial; the hand is at the arbor's end — the arbor is VERTICAL (along y). The hand is a flat disc in the x-z plane at some y. The cannon pinion arbor extends toward the dial (+y); the hand is at its top end. The cannon pinion (the toothed part) is lower on the arbor; the hand is higher. So the hand is above the cannon pinion wheel. The center wheel is above the cannon pinion? or below? 

Real 6497 cutaway: center arbor from top: minute hand, then... the cannon pinion is directly below the center wheel? or the center wheel is below the cannon pinion? The cannon pinion must be BELOW the center wheel because the center wheel is fixed to the arbor and the cannon pinion is a separate loose-fit piece below it? OR the cannon pinion is above the center wheel? 

From watchmaking references: "the cannon pinion is fitted to the center arbor just below the center wheel" — hmm, or "the cannon pinion is located on the center arbor below the center wheel". And the minute hand is on the cannon pinion — but the cannon pinion is BELOW the center wheel, so the minute hand would be below the center wheel?? But the hands are at the front... 

The resolution: "below" means toward the plate; the hands stick out toward the dial from the cannon pinion — the hand is at the END of the arbor, which points toward the dial, i.e., the hand is ABOVE the cannon pinion wheel but the cannon pinion is below the center wheel — so the order from plate: hour wheel, cannon pinion, center wheel, ... and the minute hand on top of the cannon pinion?? That collides with center wheel.

I give up on realism trivia — my geometric layout works and looks right. Moving on. Actually, one more consideration — maybe make it cleaner: put the hands at the very top (minute hand 3.2, hour hand 2.95, both above everything, coaxial, 0.25 apart — looks like real hands!). The hour hand on the hour wheel arbor: the hour arbor extends from hour wheel (0.55) all the way up to 2.95 — a long arbor, fine (real hour arbor does extend up through the center... no, the hour arbor is separate, coaxial, with a pipe). Visually: two long coaxial arbors with hands at top. That looks exactly like a real movement top view! And the cannon pinion: put it at y1.05 (below center wheel) driving the minute wheel — no long arbor needed for the minute hand... but the minute hand is on the cannon pinion per spec ("cannon pinion ... drive the hour hand" hmm the spec says cannon pinion drives hour hand via motion work; the minute hand is on the cannon pinion). The minute hand must be on the cannon pinion's axis. If the cannon pinion is at y1.05, the minute hand is at ~1.2 (just above it, below center wheel 1.35). And hour hand at 0.75. Hands 0.45 apart — acceptable!

FINAL center stack:
- center pinion: y 2.55 (2.40..2.70), r0.6, 12t — meshes barrel
- center wheel: y 1.55 (1.35..1.75), r4.0, 80t
- cannon pinion: y 1.05 (0.90..1.20), r0.75, 15t
- minute hand: y 1.26 (1.22..1.30) — on cannon pinion arbor top
- hour wheel: y 0.55 (0.40..0.70), r2.4, 48t
- hour hand: y 0.78 (0.74..0.82) — on hour arbor
- hour arbor: from 0.4 to 0.85 at center.

Wait, minute hand at 1.26 vs center wheel bottom 1.35: 0.05 clearance; minute hand length 5.5 sweeps over third wheel (top 1.1) ✓, over minute wheel (top 1.2) — 0.02 clearance — too tight visually? The minute hand at y1.22..1.30 and minute wheel at (-3,0) y0.9..1.2: clearance 0.02. The minute hand tip passes over the minute wheel — 0.02mm gap, invisible, fine.

Hmm, actually, why not just put the minute hand a bit higher: minute hand y1.30 (1.27..1.33), center wheel bottom 1.35 → 0.02. Worse. Keep 1.26.

Alternatively drop center wheel to 1.50 (1.30..1.70) and minute hand 1.22 (1.19..1.25): clearance 0.05 ✓. And center pinion 2.50. Third pinion at 1.50. OK:

- center wheel y1.50, center pinion y2.50, cannon pinion y1.05, minute hand y1.22, hour wheel y0.55, hour hand y0.78.

Third shaft: third wheel y0.95 (0.80..1.10) r3.75; third pinion y1.50 (1.35..1.65) r0.5 meshes center wheel ✓ (1.35..1.70 overlap ✓).

Fourth shaft (4.5,-4.25): fourth wheel y0.35 (0.20..0.50) r4.0; fourth pinion y0.95 (0.80..1.10) r0.5 meshes third wheel (0.80..1.10) ✓ exact same band — perfect mesh. Second hand on fourth arbor at y0.65 (above fourth wheel): small seconds hand.

Escape shaft (0.1,-4.25): escape wheel y0.20 (0.05..0.35) r0.75; escape pinion y0.60 (0.45..0.75) r0.4 meshes fourth wheel (0.20..0.50): overlap 0.45..0.50 ✓ (thin but OK; make escape pinion y0.55 (0.40..0.70) → overlap 0.40..0.50 ✓).

Pallet fork at (-1.4,-4.25): fork y0.30 (stones at 0.30); pallet arbor from plate 0 to 0.55. Pallet jewels (rubies) mounted on fork ends.

Balance shaft (-3.0,-4.25): roller y0.30 (with slot, r0.45); hairspring y1.05 (flat spiral, radius up to 1.5); balance wheel y1.55 (rim r1.7, with screws/timing slots); balance staff from 0.2 to 1.9; balance cock above at y1.95..2.35 holding top pivot; stud at y1.05 near hairspring outer end, attached to... the stud is usually fixed to the balance cock or a stud carrier. I'll attach stud to the balance cock (so it moves with cock) — real: stud is fixed to the cock or a separate stud carrier screwed to the cock. Attach to cock.

Wait — hairspring between roller (0.30) and balance wheel (1.55): hairspring at y1.05, stud at y1.05. Balance cock at 1.95..2.35 — the cock is above the balance wheel. The stud holds the hairspring's outer end — the stud should be at the hairspring's level (1.05) — attach stud to the cock via a small arm? Simpler: stud is a separate part fixed in position (attached to the cock visually via being under it? there'd be a gap). I'll make the stud part of the balance cock group? But then it can't be a separate named part... it can: stud as separate Object3D positioned under the cock, statically placed (not moving). Fine — "stud" part, static, at hairspring level, near the cock. Good enough.

Barrel: barrel drum (ring) y2.55 (2.05..3.05) r3.6 with teeth 72 on the bottom edge? In real movements the barrel teeth are cut on the barrel's OUTER circumference (the drum's side). The barrel wheel teeth: on the rim. Mainspring inside: spiral. Arbor: center (0,4.2) from y1.5 to 3.6; ratchet wheel on arbor at y3.15 (r2.6, 20 teeth?) — ratchet teeth 20; click above at y3.45 engaging ratchet; crown at y3.8 on the arbor; stem — the winding stem goes from crown to the crown wheel... in hand-wound, the crown is directly on the barrel arbor (no stem/crown wheel). The setting lever (for the motion work pull-out) — the 6497 has a setting lever that pulls the hour wheel... The setting lever in real movements engages the motion work when pulled. I'll model a simple setting lever near the center: a lever at the edge pointing toward the center, with a fork. Place at (5.5, 2.5)? It should be near the cannon/minute... In real movements the setting lever is beside the crown area, its pin engages a cam on the hour wheel... For visual purposes: place setting_lever at (2.2, 3.2)?? Hmm — it must not collide. Barrel at (0,4.2) r3.6: edge at 4.2-3.6=0.6 from center toward barrel... The setting lever typically sits near the barrel bridge. I'll place it at (3.4, 3.4) pointing toward center, pivot at (4.8, 4.8)?? Let me place: pivot at (4.6, 3.0), lever arm pointing to (-1,-1) direction toward (2.5,1.5) area — near the minute arbor? The minute arbor is at (-3,0) — far. The setting mechanism engages the hour wheel via a cam — visually I'll just have the lever near the center-top area without precise engagement. Place pivot (4.2, 2.6), arm toward center ending at (1.5, 1.0)? That region: center wheel r4.0 at y1.35..1.70 — the lever at y1.9 (above center wheel, below center pinion 2.4): arm tip at (1.5,1.0) r~1.8 from center — above center wheel ✓ no collision (lever y1.85..1.95, center pinion at 2.4..2.7 r0.6 — tip at 1.8 from axis ✓ clear). Barrel bottom 2.05 at (0,4.2): lever top 1.95 < 2.05 ✓. OK: setting_lever pivot (4.2,2.6) y1.9, arm to (1.2,0.8)ish. It can be static (or wiggle? static fine).

Crown: at barrel arbor top (0,4.2) y3.7: crown as a fluted cylinder r1.2 h0.5, axis y. Stem: the barrel arbor itself extends; add a "stem" part: a thin rod from crown down? The stem in hand-wound connects crown to barrel arbor — it IS the arbor's extension. I'll make 'stem' a separate thin cylinder from y3.1 to 3.7 at (0,4.2) (the arbor's upper part covered by stem part) — or make stem go to the crown wheel... For hand-wound there's no stem tube; the crown sits on the arbor. I'll have: arbor (barrel arbor, y1.5..3.3), ratchet_wheel y3.15, click y3.5, crown y3.85, and 'stem' = the arbor's exposed portion y3.3..3.7 named 'stem'? That duplicates. Alternatively 'stem' is the winding stem that in hand-wound movements is basically the arbor extension to the crown — I'll create a distinct slender cylinder named 'stem' from y3.2 to 3.75 at the barrel axis, and the crown on top. Slight redundancy but satisfies the part list.

Bridges:
- Main plate: big rounded shape covering the movement, y -0.8..0, with perlage, gold/brass. With holes (jewel bearings) — plate as a Shape with circular holes at pivot locations! Nice: use THREE.Shape with holes, extrude. Perlage texture on it.
- Barrel bridge: covers barrel, from plate edge to center area; rhodium with Geneva stripes; has jewel for barrel arbor top? The barrel arbor top pivot is in the bridge. 
- Train bridge (center/third/fourth): a bridge over the third and fourth wheels; rhodium, striped.
- Balance cock: over the balance; rhodium, striped; engraved text.
- Maybe a small bridge for the pallet fork? The pallet fork is usually held by a bridge or a stud; I'll add a small "pallet_bridge"? Not required. Skip; pallet arbor pivots in plate jewels.

Screws: heat-blued screws with slotted heads: several screws fixing bridges: e.g., 4 on train bridge, 2 on barrel bridge, 2 on balance cock, 2 on plate edges. Each screw: head (slotted cylinder, blued steel) + stem. Name screw_1..screw_n.

Jewels: 17 as computed: barrel×2 (plate lower + bridge upper), center×2, third×2, fourth×2, escape×2, pallet×2, balance×2, cannon×1, minute×1, hour×1 = 2*8+1 = 17 ✓. Wait count: barrel, center, third, fourth, escape, pallet, balance, minute? Let me list: barrel(2), center(2), third(2), fourth(2), escape(2), pallet(2), balance(2), cannon(1), minute(1), hour(1) = 16+... 2*7=14 (barrel,center,third,fourth,escape,pallet,balance) + cannon+minute+hour = 17 ✓. 

Jewel = gold chaton (ring, torus or flattened cylinder, gold) + ruby (small red translucent cylinder/disc) + possibly a gold bridge-side setting. Each jewel at a pivot: e.g., lower jewel in plate hole, upper jewel in bridge. I'll create jewel_i groups: chaton + ruby. Names jewel_1..jewel_17 on the groups (or on the ruby mesh? "the 17 jewels named jewel_1 ... jewel_17" — name the group or the ruby mesh; I'll name the group and give children sub-names).

Plate holes: at each pivot location (17-ish holes) — the plate Shape with holes at pivot positions. Pivot positions: center(0,0), barrel(0,4.2), third(4.5,0), fourth(4.5,-4.25), escape(0.1,-4.25), pallet(-1.4,-4.25), balance(-3,-4.25), minute(-3,0). Holes radius ~0.35 (jewel seat). The plate is a big rounded rectangle/circle covering everything: extent x from -5 to 8, z from -7 to 6.5. Make it an ellipse-ish rounded shape radius ~ (7.5 x 7)? Center of plate at (1, -0.5)? Let me make plate a rounded shape: circle radius 8 centered (0.5,-0.5)? Covers barrel (0,4.2)+3.6=7.8 from origin... barrel far edge: dist((0,4.2),(0.5,-0.5)) = 4.71 + 3.6 = 8.31 > 8. Use rounded rect from (-6,-7.5) to (8,6.5)?