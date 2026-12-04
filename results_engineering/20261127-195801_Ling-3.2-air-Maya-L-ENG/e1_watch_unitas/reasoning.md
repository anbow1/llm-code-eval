This is a big task: build a working model of a mechanical wristwatch movement (ETA/Unitas 6497-1) in Three.js, with realistic materials, procedural textures (Geneva stripes, perlage), gears with teeth, escapement simulation, timing functions, exploded view, labels, orbit controls, bokeh maybe.

Let me plan carefully.

Key requirements:

1. Import Three.js 0.160.0 via import map, ES modules.
2. One TypeScript file, compile with `tsc --strict` zero errors.
3. WebGLRenderer created, canvas appended to document.body.
4. Resize handling.
5. `renderer.setAnimationLoop` with delta time.
6. Expose `window.__scene`, `window.__camera`, `window.__renderer`.
7. After first frame, `window.__ready = true`.
8. No external assets.
9. `window.__watch` object with parts array (unique non-empty names), reset(), step(dt), state(), paused, explode(f).

Timing formulas:
- k = floor(5*t), tau = k/5
- balance(t) = 1.2*PI * sin(2*PI*2.5*t)
- pallet(t) = 0.2 * (k even ? 1 : -1)
- escape(t) = -k * 2*PI/30
- fourth(t) = 2*PI * tau / 60
- third(t) = -fourth(t) * fourth.pinion / third.teeth
- center(t) = 2*PI * tau / 3600
- barrel(t) = -center(t) * center.pinion / barrel.teeth
- second(t) = fourth(t), minute(t) = center(t), hour(t) = minute(t)/12

Gear train ratios:
- center.teeth/pinion etc. Let's use the example: barrel 72, center 80/pinion 12, third 75/pinion 10, fourth 80/pinion 10, escape 15/pinion 8.
- Check: (80/12)*(75/10) = 6.667*7.5 = 50. Hmm, that's not 60. The requirement says the product must equal 60. Let me compute: we need (center.teeth/third.pinion)*(third.teeth/fourth.pinion) = 60. With center 80, third 75: 80/third.pinion * 75/10 = 60 → 80*75/(10*third.pinion) = 60 → 6000/(10*third.pinion)=60 → third.pinion = 10. Wait: (80/10)*(75/10) = 8*7.5 = 60. Yes! So third.pinion = 10. Let me recompute: center.pinion is the pinion on the center wheel that meshes with third wheel. The formula given: (center.teeth / third.pinion) * (third.teeth / fourth.pinion) = 60. Hmm, that's odd physically: center wheel drives third pinion, so ratio should be center.teeth/third.pinion... wait no. Actually the center wheel's teeth mesh with the third wheel's pinion. Hmm, but the formula says center.teeth / third.pinion. Hmm, in a real watch, the center wheel (large) meshes with the third wheel pinion (small). Wait no — actually in real watches the center wheel pinion... Let me think.

In a real movement: barrel arbor → center wheel. Center wheel carries the minute hand and its arbor extends; the center wheel (large teeth) meshes with the third wheel pinion? Actually no: the center wheel's own pinion is on the barrel arbor... Hmm.

Real train: barrel → center pinion? No. Let me recall: The barrel has teeth. The barrel arbor... In many movements, the barrel meshes directly with the center wheel (the center wheel is driven by the barrel). The center wheel carries the minute hand at its arbor? Actually the center wheel carries the minute hand. The center wheel's teeth mesh with the third wheel's pinion. The third wheel meshes with the fourth wheel's pinion. The fourth wheel carries the seconds hand. The fourth wheel meshes with the escape wheel pinion? No — the escape wheel is driven by the fourth wheel via the escape pinion... Actually the escape wheel's teeth are engaged by the pallet fork; the escape wheel is coaxial with... hmm, the escape wheel meshes with the fourth wheel? In the 6497, the fourth wheel is at the center of the motion works, and the escape wheel pinion is driven by the fourth wheel? Let me not worry about exact real layout; the problem statement defines the math:

- Ratios: (center.teeth / third.pinion) * (third.teeth / fourth.pinion) = 60, fourth.teeth / escape.pinion = 10, escape wheel 15 teeth, barrel.teeth / center.pinion between 4 and 10.

So the model: center wheel teeth mesh with third pinion; third teeth mesh with fourth pinion; fourth teeth mesh with escape pinion. And barrel teeth mesh with center pinion. Wait but then "Each train wheel drives the PINION of the next one" — so center wheel drives third pinion, third drives fourth pinion, fourth drives escape pinion. And barrel drives center pinion. OK so center wheel is driven by barrel via center.pinion? Hmm: "barrel.teeth / center.pinion between 4 and 10" — so barrel teeth mesh with center pinion. But the center wheel is on the same arbor as its pinion. So the center arbor has a pinion at the barrel mesh and the wheel (with minute hand) out at radius. Hmm, but then the minute hand would be on the barrel-facing side... Actually in real watches, the center wheel (minute wheel) is a large wheel; its arbor goes through and the cannon pinion etc. Whatever — the problem gives explicit formulas, so I'll follow them exactly.

So geometry: module m = 0.1 mm. radius = m*teeth/2.

- barrel: 72 teeth → radius 3.6 mm. Hmm, that's small for a barrel. Real 6497 barrel is ~ 30+ teeth? Actually a barrel with 72 teeth at module 0.1 → 3.6mm radius = 7.2mm diameter. Real barrel ~ 11-12mm diameter. But whatever, follow the spec. Actually wait — maybe use a larger module for the barrel mesh? The spec says "Use one tooth size (module) per mesh, e.g. 0.1 mm". Hmm, "one tooth size per mesh" — each mesh pair should share module. With module 0.1 for everything, radii are small. The whole movement would be ~ 20mm across. That's actually realistic for a watch movement! The 6497 is about 30mm diameter... actually 6497 is 13 lignes ≈ 29.3mm. Hmm, our movement: barrel radius 3.6, center 4.0, third 3.75, fourth 4.0, escape 0.75. Total span maybe 25mm. OK plausible.

Let me define:
- module m = 0.1
- barrel: teeth 72, radius 3.6; pinion on barrel arbor? No — center.pinion meshes with barrel. center: teeth 80, radius 4.0, pinion 12 → pinion radius 0.6. third: teeth 75, radius 3.75, pinion 10 → 0.5. fourth: teeth 80, radius 4.0, pinion 10 → 0.5. escape: teeth 15, radius 0.75, pinion 8 → 0.4.

Check ratios: (80/10)*(75/10) = 60 ✓. fourth/escape.pinion = 80/8 = 10 ✓. barrel/center.pinion = 72/12 = 6 ∈ [4,10] ✓.

Placement: distance between wheel axis and next wheel axis = wheel.radius + next.pinionRadius.

Layout in x-z plane. Let's design positions:

Let me place:
- barrel at origin-ish: (0, 0).
- center wheel: distance from barrel = barrel.radius + center.pinionRadius = 3.6 + 0.6 = 4.2. Place center at angle, say, up: (0, -4.2)? Let's use x-z plane coordinates (x, z). Place barrel at (0,0). Center at (0, -4.2).
- third wheel: meshes with center pinion: distance = center.radius + third.pinionRadius = 4.0 + 0.5 = 4.5. Place third at (4.5, -4.5)? Let's compute: place third at 45°: (4.5*cos45, -4.5*sin45)? Simpler: third at (4.5, -4.2)?? Distance from center (0,-4.2) to (4.5,-4.2) is 4.5 ✓.
- fourth wheel: distance from third = third.radius + fourth.pinionRadius = 3.75+0.5 = 4.25. Place fourth at (4.5+? ...). Let's place fourth at (4.5, -4.2-4.25)? Hmm, we want a compact layout. Let me place fourth at (4.5+4.25, -4.2) = (8.75, -4.2)? Then distance from third (4.5,-4.2) is 4.25 ✓.
- escape wheel: distance from fourth = fourth.radius + escape.pinionRadius = 4.0+0.4 = 4.4. Place escape at (8.75, -4.2+4.4) = (8.75, 0.2). Hmm, then escapement is far right.

Actually, for a realistic layout, the escapement is usually between the barrel and the train or on the other side. But it doesn't matter much; we just need it to look like a movement. Let me think about a nicer layout:

Maybe: barrel left, center top-left, third top-right, fourth right, escape bottom-right near center. Let me do:

- barrel at (-6, 2)
- center at (-6, -2.2)? distance 4.2: (-6, 2-4.2) = (-6, -2.2).
- third at (-1.5, -2.2): distance from center = 4.5 ✓ (x difference 4.5).
- fourth at (-1.5, 2.05): distance from third = 4.25 ✓.
- escape at (2.9, 2.05): distance 4.4 ✓.

Hmm, then escapement at right side. Balance and pallet fork near escape wheel. Balance cock on the bridge.

Alternatively, keep it simple and compute positions procedurally with angles to look organic. I'll hand-pick.

Actually, let me reconsider: in the real 6497 layout: barrel at top (12 o'clock area), center wheel below it, third wheel, fourth wheel, escape wheel, then pallet fork and balance at the edge. The balance is often under the balance cock on the side. For our model, exact realism of layout isn't critical; visibility of meshing is.

Let me define positions:
- barrel: (0, 0)
- center: (0, -4.2) — directly below barrel (z decreasing = "up" on screen? whatever)
- third: (4.5, -4.2)
- fourth: (4.5, 0.05)? distance from third = 4.25 in z: -4.2+4.25 = 0.05. Hmm that puts fourth at same height as barrel. Then escape: (4.5+4.4, 0.05) = (8.9, 0.05). Escapement far right at x=8.9. Balance beyond at x≈11. Total width ~ 22mm. Fine.

Hmm, but maybe nicer: put escape wheel below fourth, and balance below-right. Let me do:
- fourth at (4.5, 0.05)
- escape at (8.9, 0.05)
- pallet fork pivots near escape; balance further right at (11.5, 0.05)? The balance axis is typically parallel to wheel axes (vertical y) — yes, all axes vertical. So balance at same height (z) as escape, to the right.

Actually in real movements the balance is coaxial-ish above the escape wheel area, on the bridge. Fine.

Now vertical stacking (y): plates at bottom (main plate), wheels above it, bridges on top. Typical movement: main plate (bottom), wheels on pinions, train bridge(s) on top holding arbors, balance cock highest.

For the exploded view: each part moves along its own direction away from center. "every part moved away from the centre, along its own direction". I'll compute for each part a direction (normalized vector from movement center to part's initial position, plus some vertical component for vertical separation) and move by f * distance. Parts at same position (e.g., wheel and its pinion are separate meshes but coaxial) need distinct directions — I can add per-part custom offset vectors. Simplest: each part gets `userData.explodeDir` and `userData.explodeDist`; in explode(f), set position = basePos + dir * dist * f. For coaxial parts (wheel + pinion), give the pinion a slight extra vertical offset direction.

I'll structure: a helper `registerPart(obj, name, dir, dist)`.

Now the gear geometry: "real toothed gears (an extruded THREE.Shape with teeth)". Create a Shape with teeth profile: for each tooth, add points. Simple approach: for N teeth, for each tooth, four points: root circle at angle a0, tip at a1, etc. Use a simple trapezoid tooth: angles at root: a - 0.5*pitch*0.5... Let me define: pitch = 2π/N. Tooth occupies half the pitch at tip, more at root. Points per tooth: 
- p1: angle a, radius r_root
- p2: angle a + 0.18*pitch... hmm let me just do: root arc from a to a+0.35*pitch at r_root, then line to tip at a+0.42*pitch at r_tip, tip arc to a+0.6*pitch at r_tip, line down to root at a+0.72*pitch, root arc to next tooth a+pitch.

Actually simpler: for each tooth i, angles: a0 = i*pitch. Points:
1. (a0 + 0.00*pitch, rRoot)
2. (a0 + 0.30*pitch, rRoot)
3. (a0 + 0.40*pitch, rTip)
4. (a0 + 0.60*pitch, rTip)
5. (a0 + 0.70*pitch, rRoot)
then next tooth starts at a0+pitch. Connect (5) to next (1) along root. This gives trapezoidal teeth. Add a hole in the center for the arbor, and spoke cutouts: for wheels with spokes, instead of a solid disc with hole, create shape with outer toothed outline and inner: a hub circle and 4-5 spokes. Approach: build shape with holes: main hole circle (hub), plus 4 crescent-shaped holes? Easier: build the wheel as a group: toothed ring (Shape with circular hole), plus spokes as thin boxes/planes, plus hub cylinder. But requirement says "Wheels with spokes (crossings), not solid discs" — can be separate meshes forming the wheel; the wheel part is a Group. But parts array is of THREE.Object3D — groups allowed. "At least 40 separate meshes, with unique names" — meshes specifically. I can have wheel group containing ring mesh + spoke meshes, each with unique names? The parts array needs unique names; I can put subgroups and meshes. Let me make each wheel a Group named e.g. "center_wheel" containing meshes: "center_wheel_ring", "center_wheel_spoke_1"..., "center_hub", "center Arbor"? The arbor is separate part ("arbor" in list). Pinions: "their pinions" as separate small toothed parts — named e.g. "center_pinion".

For the toothed ring with spokes: Shape = toothed outline; holes: circle at hub radius rHub, and 4 (or 5) teardrop/crescent holes between hub and rim. Making crescent holes via absarc paths is doable: hole path = arc from angle a1 to a2 at radius rMid, then back at radius rInner, forming a curved quadrilateral. That works with Path.absarc twice and lines connecting.

Alternatively simpler: ring + 4 spoke boxes + hub. Spokes as boxes rotated. That's easier and looks fine. But the ring would be a full annulus (toothed outer edge, inner circular hole) — that's not "solid disc" since it has holes? An annulus ring with 4 spokes connecting to hub = classic watch wheel look. I'll do: toothed ring mesh (Shape with toothed outline + circular hole), hub cylinder, and 4-5 spoke boxes connecting hub to ring inner edge. The ring inner hole radius = rTip - rimWidth where rimWidth ~ 0.8mm. Spokes length = from hub radius to ring inner radius.

Pinion: small toothed gear with no spokes, maybe just a cylinder with teeth and a tiny center hole; pinions in real watches are often solid with a jewel at top. Add a small cylinder "collar" maybe. Keep simple: toothed pinion + arbor.

Escape wheel: 15 teeth, distinctive club teeth, but trapezoid fine. Maybe make escape wheel with 4 crossings and a distinctive rim.

Balance wheel: rim (torus or flattened cylinder ring), with 2-3 timing screws around the rim (small cylinders), plus a center staff and a safety roller. Hairspring: thin flat spiral — create via TubeGeometry along a spiral curve, or a custom geometry: a flat spiral ribbon. Use THREE.CatmullRomCurve3 or custom Curve class with points radius increasing from inner r0 to outer r1, in x-z plane at some y. TubeGeometry with small radius (0.02mm?) — hairspring is thin: tube radius ~0.015mm. Blued steel color (dark blue metallic). Breathing: scale the spiral radially with balance angle? "The hairspring breathes (coils in and out) with the balance." We can scale hairspring group x/z by (1 + 0.05*sin(...))? The balance angle from state(); hairspring scale = 1 + 0.04 * (balanceAngle/(1.2π))? That would make it breathe with balance. Good enough.

Pallet fork: a lever shape (THREE.Shape extruded thin) with two pallet jewels (small red boxes) and a fork tail. It flips between two positions: pallet angle = ±0.2 rad.

Escape wheel rotation: escape(t) = -k*2π/30 (12° per beat). The escape wheel is driven by fourth wheel via mesh: fourth angle and escape angle relation: escape = -fourth * fourth.pinion/escape.pinion? Wait: fourth.teeth/escape.pinion = 10, so escape turns 10x fourth, opposite direction. But the state() formula defines escape from beats, not from fourth — because the escapement releases it in steps. fourth moves in steps too (tau is quantized). Note third(t) = -fourth*pinion/teeth uses continuous tau (quantized to beats). So all train wheels move in 5Hz steps. Good — step() just advances t; state() computes. The render loop sets rotations from state().

But wait — the meshing: if escape wheel angle is set from beats and fourth from tau, they won't be exactly in mesh (10:1 with 12° steps: fourth advances 12°/10=1.2° per beat; over 10 beats fourth = 12°... escape full turn per 10 beats? escape turns 12° per beat → 30 beats per rev = 6s ✓. fourth: 12° per 10 beats → fourth rev = 300 beats = 60s ✓. Consistent: escape/fourth ratio = 10 exactly. And mesh phase: as long as initial phases align, they stay meshed because the ratio is exact. But the teeth phase: at t=0 all angles 0; mesh phase offset depends on geometry placement. For visual meshing, we may need to rotate one wheel's initial phase so teeth interleave. I'll add a phase adjustment: when placing each wheel, compute the required angular offset so that a tooth of wheel A points at the gap of pinion B at the mesh point. Since both rotate with exact ratios, maintaining initial phase offset keeps them meshed forever.

Computing phase: For wheel A at position a, wheel B at position b, mesh point along direction from A to B. The tooth angle of A pointing toward B is angleAB = atan2(b-a). For A's tooth to be centered at that angle: A rotation = angleAB - (toothIndexA * pitchA) where toothIndex chosen. For B's pinion, we want a gap centered at angle BA = angleAB + π: B rotation = angleBA + pitchB/2 - k*pitchB.

Since we control rotations each frame from state() plus a constant phase offset per wheel, I can compute phase offsets at build time by solving: pick A phase so tooth toward B; pick B phase so gap toward A. But A's phase is also constrained by its own train (center driven by barrel etc.). Actually all phases are free constants — state() gives angles; we add phase offsets per wheel. The constraints chain: barrel phase free; center phase determined by barrel mesh; third by center; fourth by third; escape by fourth (but escape is also constrained by pallet/beats — the escape phase is set by beats; the fourth must mesh with escape pinion... but escape is stepped in 12° increments and fourth in 1.2° increments — the mesh ratio is exact so if phased right at t=0, stays meshed).

Hmm, but actually the escape wheel in a real watch is NOT driven by the fourth wheel's pinion in the way described... wait, in this problem: "fourth wheel (1 turn per minute, carries the small seconds hand) -> escape wheel" and "fourth.teeth / escape.pinion = 10". So yes, fourth wheel drives escape pinion, escape wheel 15 teeth... but then escape wheel speed = fourth/10 → once per 10 minutes?? No wait: fourth turns once per minute; escape = 10x → once per 6 seconds ✓. Yes consistent.

So the chain: fourth.teeth=80 drives escape.pinion=8 → 10:1. Escape wheel 15 teeth driven by pallet. OK.

Phase alignment: I'll write a function that, given two gears (position, teeth/pinion, direction sign, current phase), computes phase offsets. Simplest: compute for each mesh pair the required relative phase: 

angle from A center to B center: φ = atan2(dz, dx) in x-z plane. Note: rotation about y axis; a tooth at angle θ in wheel local coords points to world direction θ + rotY? Depends on rotation sign. In Three.js, rotation.y = α rotates x→ -z? Let's define: for a point at local angle θ (x = r cosθ, z = r sinθ), after rotation.y = α, world angle = θ - α? Rotation about Y by α: x' = x cosα + z sinα, z' = -x sinα + z cosα. So local (cosθ, sinθ) → (cosθ cosα + sinθ sinα, -cosθ sinα + sinθ cosα) = (cos(θ-α), sin(θ-α)). So world angle = θ - α. So to point a tooth at world direction φ, need α = θ - φ.

For gear A (teeth TA) with tooth 0 at local angle 0, teeth at local angles i*pitchA. Tooth nearest pointing to B: want world angle = φ_AB. α_A = i*pitchA - φ_AB for some integer i. Choose i=0: α_A = -φ_AB (mod pitchA).

For gear B (pinion teeth TB) we want a gap centered at direction φ_BA = φ_AB + π. Gaps centered at (i+0.5)*pitchB. Need α_B = (i+0.5)*pitchB - φ_BA.

But α_A and α_B are determined by state angles plus phase offsets: α_A = stateA + phA, α_B = stateB + phB. The ratio between stateA and stateB is fixed by gear ratio; we need to verify the state ratio sign matches the mesh (opposite directions). state: third = -fourth * fourth.pinion/third.teeth — negative sign ✓ opposite. center positive, third negative, fourth positive? Wait: fourth(t) = 2π τ/60 positive; third = -fourth*(10/75) negative; center = +2πτ/3600; barrel = -center*12/72 negative. And escape = -k*2π/30 negative. Fourth positive, escape negative ✓ opposite. Good, signs alternate? center +, third -, fourth +, escape -, barrel -. Hmm barrel negative and center positive — mesh ✓. third negative, fourth positive ✓.

So for each mesh pair (A drives B), sign(α_A) = -sign(α_B) in terms of rates. Phase: define for each wheel a phase offset ph such that displayed rotation = stateAngle + ph. For mesh pair A→B: we need (stateA + phA) related to (stateB + phB). Since stateB = r * stateA (r negative rational), at t=0 both 0, so phB = -phA + Δ where Δ = (gap condition) - (tooth condition)... Let me just compute: choose phA arbitrarily (e.g., 0 for barrel), then for each mesh, compute required phB so that at t=0 the teeth interleave: 

α_A = phA (state 0). Tooth of A pointing at B should be at φ_AB: the tooth angle nearest: we can rotate A by choosing phA — but phA already set by upstream. Instead, adjust B: gap of B toward A: α_B = phB must satisfy: nearest gap center of B at direction φ_BA: phB ≡ (i+0.5)*pitchB - φ_BA (mod pitchB). But also A's actual tooth position at φ: A's teeth at world angles i*pitchA + phA - ... hmm wait, with α_A = phA, tooth k at world angle k*pitchA - phA? No: tooth local angle θ_k = k*pitchA; world = θ_k - α_A = k*pitchA - phA. For meshing, A's tooth at φ_AB should align with B's gap at φ_BA. The exact condition for involute gears: the contact is along the line of centers; the phase relationship: (φ_AB + phA... ) Let me derive properly.

Condition for proper meshing: when A's tooth center is at angle φ_AB (pointing at B), B's gap center must be at φ_BA. A tooth center at φ_AB ⟺ ∃k: k*pitchA - α_A = φ_AB (mod 2π). B gap center at φ_BA ⟺ ∃m: (m+0.5)*pitchB - α_B = φ_BA.

As gears rotate with dα_B/dα_A = -TA/TB (for pinion-wheel mesh, TB teeth on pinion, TA teeth on wheel: α_B = -TA/TB * α_A + const)... The standard result: the phase must satisfy: TA*α_A + TB*α_B ≡ const mod 2π. At the mesh: when tooth A at φ_AB: α_A = φ_AB - k*pitchA. Then α_B must equal φ_BA - (m+0.5)*pitchB... wait from gap equation: α_B = (m+0.5)*pitchB - φ_BA. Then TA*α_A + TB*α_B = TA φ_AB - TA k pitchA + TB (m+0.5) pitchB - TB φ_BA. With pitchA = 2π/TA, pitchB = 2π/TB: = TA φ_AB - 2πk + 2π(m+0.5) - TB(φ_AB + π) = TA φ_AB - TB φ_AB - TB π + π + 2π(m-k) = (TA-TB)φ_AB - π(TB-1) + 2π(...). Hmm, this depends on TB parity — that suggests my gap condition is off by half pitch or the tooth condition... Actually the standard meshing condition for external gears: (TA α_A + TB α_B) mod 2π = constant, and the constant is determined by initial installation (whether tooth-in-gap). Let me redo: if tooth center of A at φ_AB and gap center of B at φ_BA, that's a valid mesh. The relation TA α_A + TB α_B = const must hold along motion. Given α_B = -(TA/TB) α_A + C... For the gear pair, once at t=0 the teeth are intermeshed, and rotation ratios are exact, they stay meshed. So I just need to set phases at t=0 correctly, then never worry.

So: pick phA for wheel A (from its driver's mesh). Then choose phB such that gap condition holds given actual tooth position of A. Compute: tooth of A nearest to pointing at B: world angle of tooth k: k*pitchA - α_A. We want some tooth near φ_AB; the nearest tooth may be off by up to half pitch — but that's fine because the geometry (distance) is exact; the visual intermeshing requires tooth into gap exactly. If we can't rotate A (phase fixed by upstream), we rotate B: choose phB so that B's gap center aligns with A's actual tooth at φ_AB... but A's tooth only exactly at φ_AB if we choose phA to make it so. For the first mesh (barrel→center), we can set phA (barrel) to make a barrel tooth point at center. Then center's gap must be at φ_BA: ph_center = (m+0.5)*pitch_c - φ_BA for the m that makes it nearest. Then for center→third: center's phase is now fixed (state + ph). Third's phase: we need a third gap aligned with center's tooth. Center's teeth at world angles k*pitch_c - α_c(t). At the mesh time... but the mesh point rotates? No — the mesh point in world is fixed (line of centers), but which tooth is at the mesh point changes with rotation. The constraint is the relative phase: TA α_A + TB α_B ≡ Φ (mod 2π) for constant Φ determined at t=0. So compute Φ from t=0 configuration: Φ = TA*α_A(0) + TB*α_B(0) where we enforce tooth-gap alignment. Then for subsequent t, given α_A(t) (from state), α_B(t) = stateB(t) + phB must satisfy TA α_A + TB α_B ≡ Φ. So phB = (Φ - TA*stateA(0) - TB*stateB(0))/TB... since stateB(0)=0: phB = (Φ - TA*stateA(0))/TB - stateB(0). Hmm wait but α_B = stateB + phB, and stateB(t) = r stateA(t) with r = -TA/TB. Then TA stateA + TB stateB = TA stateA - TA stateA = 0. So TA α_A + TB α_B = TA phA + TB phB. So the condition is just TA phA + TB phB ≡ Φ (mod 2π). 

So algorithm: process wheels in chain order; for each mesh (A,B): compute desired Φ = TA*α_A(0) + TB*α_B(0) such that teeth interleave. How to compute Φ from geometry: Let φ = angle from A to B. We want: when a tooth of A points at B (world angle φ), a gap of B points away from A (world angle φ+π). Tooth of A at φ: α_A = k pitchA - φ. Gap of B at φ+π: α_B = (m+0.5) pitchB - φ - π. Then Φ = TA(k pitchA - φ) + TB((m+0.5)pitchB - φ - π) = 2πk - TA φ + 2π(m+0.5) - TB φ - TB π = -（TA+TB)φ - TBπ + π + 2π(k+m). So Φ ≡ -(TA+TB)φ - π(TB-1) (mod 2π). Hmm the half-integer: 2π(m+0.5) = 2πm + π. So Φ ≡ -(TA+TB)φ - TBπ + π (mod 2π). Since TB integer, -TBπ + π = π(1-TB) ≡ 0 if TB odd, π if TB even?? That can't be right — that would mean meshing depends on parity, which is wrong. Let me recheck: gap centers of B at (m+0.5)pitchB — that's if tooth 0 of B is a tooth centered at local angle 0, then gaps at half-integer pitches. World gap angle = (m+0.5)pitchB - α_B. Set = φ+π: α_B = (m+0.5)pitchB - φ - π. OK.

Hmm, but the issue: for the gear to be in mesh, it's not required that tooth A exactly at φ AND gap B exactly at φ+π simultaneously at t=0; we just need the phase relation. Any consistent pair gives a valid mesh. The parity thing: suppose TA=TB=1 (hypothetical). Then teeth must be exactly opposite. Φ = -2φ - 0? With TB=1: Φ ≡ -2φ - 0 (π(1-1)=0). Check: α_A = -φ (k=0), α_B = 0.5*pitchB - φ - π = π - φ - π = -φ. So α_A = α_B = -φ. Tooth of A at world: 0 - α_A = φ ✓. Gap of B: 0.5π - α_B = 0.5π + φ. Hmm that should equal φ+π: 0.5π + φ vs φ + π — not equal! Contradiction. So my equation solving is inconsistent — because with TA=TB=1, when tooth A points at B, B's gap must point at A: gap at φ+π: (0.5)*pitchB - α_B = φ+π → π - α_B = φ+π → α_B = -φ ✓. I made an arithmetic error: (m+0.5)*pitchB with pitchB = 2π/TB = 2π: (0.5)(2π) = π. π - α_B = φ + π → α_B = -φ. In my formula: α_B = (m+0.5)pitchB - φ - π = π - φ - π = -φ ✓. I previously wrote "π - φ - π = -φ" then incorrectly computed Φ. Let me recompute Φ: TA α_A + TB α_B = 1*(-φ) + 1*(-φ) = -2φ. Formula: -(TA+TB)φ - π(TB-1) = -2φ - 0 = -2φ ✓. OK consistent. Now check a real case: TA=2, TB=4. PitchA=π, pitchB=π/2. Tooth A at φ: α_A = kπ - φ, take k=0: α_A=-φ. Gap B at φ+π: (m+0.5)π/2 - α_B = φ+π → α_B = (m+0.5)π/2 - φ - π. Take m=1: α_B = 1.5π/2 - φ - π = 0.75π - φ - π = -0.25π - φ. Φ = 2(-φ) + 4(-0.25π - φ) = -2φ - π - 4φ = -6φ - π. Formula: -(2+4)φ - π(4-1) = -6φ - 3π ≡ -6φ - π (mod 2π) ✓.

Now is the parity concern real? Consider TA=2, TB=2. Tooth A at φ: α_A = -φ. Gap B: α_B = (m+0.5)π - φ - π. m=0: α_B = 0.5π - φ - π = -0.5π - φ. Φ = 2(-φ)+2(-0.5π-φ) = -4φ - π. Formula: -4φ - π(1) = -4φ - π ✓. Now if instead we required tooth A at φ and gap B... there's no other choice; with TB=2, gaps at 0.5π, 1.5π. Fine. The mesh is valid regardless of parity — my earlier worry was unfounded because φ enters.

But hold on — is the condition "tooth A at φ and gap B at φ+π" the right mesh condition? For external gears, yes: at the pitch point, tooth of one gear fits into gap of the other, both centered on the line of centers.

However, real gears have backlash etc.; visually we just need tooth-in-gap at the line of centers. 

So: Φ_mesh = -(TA+TB)*φ - π*(TB-1), taken mod 2π. Then phB = (Φ - TA*phA - TB*stateB(0)... stateB(0) = 0, and stateA(0)=0: TA*α_A(0) = TA*phA. So phB = (Φ - TA*phA)/TB mod (2π/TB). Since phases are mod 2π/TB for B (only B's own phase matters mod its pitch for meshing... actually phB defined mod 2π for the state angle, but stateB has arbitrary scale; phB is a fixed number; the constraint TA phA + TB phB ≡ Φ mod 2π determines phB mod 2π/TB). Choose the representative nearest to 0.

Wait, but there's subtlety: stateB(t) = r * stateA(t) exactly? Check: third = -fourth * fourth.pinion/third.teeth. fourth = 2πτ/60. So third = -2πτ/60 * 10/75. And τ = k/5. The relation between state angles is exact rational. But is stateB = r stateA with r = -TA/TB where TA = teeth of A (the wheel) and TB = pinion teeth of B? Mesh A(wheel, TA teeth) → B(pinion, TB teeth): speed ratio α_B/α_A = -TA/TB. Check center→third: third = -fourth*fourth.pinion/third.teeth — hmm! Here third is driven by center wheel: center.teeth=80, third.pinion=10: third = -fourth*(10/75)... wait the formula uses fourth, not center. Let me recheck the given formulas:

third(t) = -fourth(t) * fourth.pinion / third.teeth

Hmm, that relates third to fourth. third wheel drives fourth pinion: third.teeth=75, fourth.pinion=10: fourth = -third * 75/10 → third = -fourth * 10/75 = -fourth*fourth.pinion/third.teeth ✓. So the formula is consistent with "each wheel drives next pinion": third(wheel 75) → fourth(pinion 10). And center → third: center.teeth=80 → third.pinion=10: third = -center * 80/10 = -8*center. Check with given: center = 2πτ/3600, third = -2πτ/60*(10/75) = -2πτ/450. -8*center = -16πτ/3600 = -2πτ/450 ✓. 

So the state formulas are fully consistent with the train. The ratios: center/third.pinion = 8, third/fourth.pinion = 7.5, product 60 ✓.

So meshing phase: for pair (wheel A, pinion B): α_B = -(TA/TB) α_A + const. stateB = -(TA/TB) stateA? Check center→third: stateThird = -(80/10) stateCenter ✓. third→fourth: stateFourth = -(75/10) stateThird ✓ (fourth = -1.5*third: third = -2πτ/450, fourth = 2πτ/60; -1.5 * (-2πτ/450) = 3πτ/450 = πτ/150 = 2πτ/60 ✓). fourth→escape: escape = -(80/8) fourth = -10 fourth ✓ (escape = -k*2π/30; fourth = 2πk/(300); -10*fourth = -2πk/30 ✓). barrel→center: center = -(72/12) barrel = -6 barrel ✓ (barrel = -center*12/72 = -center/6 ✓).

So each state angle is exactly r times another. 

Phase algorithm: order: barrel, center, third, fourth, escape. ph_barrel = 0. For each mesh (A,B): φ = atan2(zB-zA, xB-xA) (angle in x-z plane, atan2(z, x) since our angle convention x=r cosθ, z = r sinθ). Φ = -((TA+TB)*φ + π*(TB-1)) mod 2π... wait sign: Φ ≡ -(TA+TB)φ - π(TB-1). Then phB = ((Φ - TA*phA)/TB) mod (2π/TB), choose value in [-π/TB, π/TB). Then rotation_B = stateB + phB. Hmm but also rotation_A = stateA + phA must satisfy that A's tooth actually is where we computed Φ... Φ was derived from arbitrary tooth/gap indices, so any phB satisfying the congruence works. 

But wait — I need to double check the direction convention: world angle = θ - α (derived earlier). Tooth local θ_k = k*pitch. World = k*pitch - α. Gap: (m+0.5)pitch - α. Setting tooth at φ: k pitch - α_A = φ → α_A = k pitch - φ. Setting gap at φ+π: (m+0.5)pitchB - α_B = φ+π → α_B = (m+0.5)pitchB - φ - π. Then Φ = TA α_A + TB α_B. With k=0, m chosen arbitrarily (say m=0): Φ = -TA φ + TB(0.5 pitchB - φ - π) = -TAφ - TBφ + TB*0.5*2π/TB - TBπ = -(TA+TB)φ + π - TBπ = -(TA+TB)φ - π(TB-1). ✓ matches.

Great. Also the escape wheel meshes with... the pallet fork, not a gear. And the escape pinion meshes with fourth wheel — that's the fourth→escape mesh.

Also barrel→center mesh uses barrel teeth vs center pinion: TA = barrel.teeth = 72, TB = center.pinion = 12.

Now, visual intermeshing also requires the wheels to be at the right vertical offset: wheel and pinion on same plane? In real movements, wheel and pinion mesh in the same plane (the wheel's plane). The wheel sits at some height, its pinion... hmm, actually each arbor has wheel and pinion at different heights. The mesh: wheel A (at height yA) meshes with pinion B (at height yB) — they must be in the same plane: yA = yB. In real watches, the wheel of one arbor and the pinion of the next are arranged to mesh: e.g., center wheel's rim plane aligns with third pinion plane. The center wheel is on the center arbor which also has... in our model, center wheel has pinion 12 that meshes with third wheel. Wait no — re-read: "Each train wheel drives the PINION of the next one". So center wheel (80 teeth) meshes with third wheel's pinion (10 leaves). So center wheel and third pinion are in the same plane. Third wheel (75) meshes with fourth pinion (10). Fourth wheel (80) meshes with escape pinion (8). Barrel (72) meshes with center pinion (12).

So layout vertically: barrel wheel plane = center pinion plane; center wheel plane = third pinion plane; etc. Each arbor has wheel at one height and pinion at another. E.g., center arbor: pinion at barrel's height, wheel at third's pinion height. Heights: let's set plane heights: barrel wheel & center pinion at y=2.0; center wheel & third pinion at y=2.6; third wheel & fourth pinion at y=3.2; fourth wheel & escape pinion at y=3.8; escape wheel at y=4.4 (escape wheel meshes with pallets, above its pinion). Balance at y≈4.4 too (same plane as escape wheel, on the other side). Pallet fork between.

Hmm wait, but the escape wheel in real movements is at the same level as the pallet fork, and the fourth wheel is below. The escape pinion (8 leaves) meshes with fourth wheel — so escape pinion at fourth wheel's plane, escape wheel above at pallet plane. The escape arbor carries both. OK.

Main plate at y=0 (top surface). Wheels above plate. Bridges on top of wheel pivots, holding arbors. The train bridge (larger) covers center/third/fourth; a separate smaller bridge or the barrel bridge. Balance cock on top of everything on the balance.

For the model, vertical stacking:
- y=0: main plate top.
- Wheel planes as above: 2.0, 2.6, 3.2, 3.8, escape wheel 4.4? Hmm, that's a lot of stacking; real movements are ~3-4mm thick total. But our module is 0.1mm with wheels radius ~4mm — proportions: wheel thickness ~1.2mm. Let me compress: plate top y=0; barrel wheel y=1.6; center pinion 1.6, center wheel 2.2; third pinion 2.2, third wheel 2.8; fourth pinion 2.8, fourth wheel 3.4; escape pinion 3.4, escape wheel 4.0; pallet fork at 4.0 (same plane as escape wheel, its fork slots engage escape teeth); balance wheel at 4.6 (above pallet); balance cock above.

Hmm, actually the pallet fork pivots between the escape wheel and balance; its fork arms engage the escape wheel teeth at the escape wheel plane. The balance cock is on top. Fine.

Exploded view: parts move along their own directions. With this stacking, explode will separate vertically nicely if dirs include y component. I'll compute dir = normalize(part.position - movementCenter) + (0, sign*0.5, 0)? Better: give each part an explicit explode direction: for wheels, outward from center and up; for plate/bridges, down or up; etc. Simplest robust: dir = normalize(worldPos - center) where center = (2, 2, 0)-ish; for parts near center (plate), dir = (0,1,0) or (0,-1,0). I'll assign manually per part with a helper that defaults to radial+up.

Now the escapement mechanics visualization:
- balance rotates ±216° (1.2π) sinusoidally at 2.5Hz.
- pallet fork flips ±0.2 rad at each beat (k even → +0.2, odd → -0.2).
- escape wheel advances 12° per beat, staying still between beats.

The escape wheel rotation from state is stepped; visually the teeth will appear to lock with pallet jewels. We won't simulate true contact; just place pallet jewels near escape teeth.

Also the "click" (ratchet click) and ratchet wheel on the barrel — for hand-wound. Click spring. Include as parts.

Crown, stem, setting lever: at the edge, crown out from movement. Include for looks.

Hands: minute hand on center arbor (above center wheel), hour hand on... hour wheel (motion works) — the cannon pinion, minute wheel, hour wheel. In our simplified model: center wheel carries minute hand; the cannon pinion is coaxial with center? Real: cannon pinion arbor is fixed to... the motion works: minute wheel on center arbor drives hour wheel at 12:1 via cannon pinion. The hour hand is on the hour wheel. For our model: place hour wheel coaxial above/below center, minute hand on center arbor pointing... Let's simplify: minute hand at center arbor top (y≈5), hour hand on a coaxial hour wheel below the minute hand (y≈4.2?) driven via cannon pinion & minute wheel with 12:1. The spec: "the cannon pinion, minute wheel and hour wheel (the motion works, 12:1) drive the hour hand." And state: hour(t) = minute(t)/12. So hour wheel rotates at center/12. I'll add minute_wheel (on center arbor, coaxial, maybe below center wheel or as a separate wheel at different height) driving hour_wheel (coaxial with cannon pinion at center). Cannon pinion: pinion on the hour wheel arbor. To keep it simple visually: minute_wheel is a small wheel on the center arbor at a different height (e.g., below the center wheel, at y between plate and center wheel? no space). Alternative: put motion works under the center wheel: minute wheel at y=1.3 (above plate, below center wheel at 2.2)? The center arbor extends down; cannon pinion at y=1.3 meshing minute wheel? Hmm, minute wheel is ON the center arbor (coaxial), so it rotates at center speed. It meshes hour wheel coaxial at center (the hour wheel is on the cannon pinion arbor which is fixed to the plate... in reality the cannon pinion is friction-fit on the hour wheel arbor). Whatever — visually: hour wheel coaxial with center, below minute wheel, rotating at center/12. Cannon pinion on its arbor. Hour hand above everything on hour wheel arbor. That satisfies "works" visually.

Actually simpler and still faithful: minute_wheel = the center wheel itself carries minute hand; hour wheel separate coaxial part below; cannon_pinion small pinion on hour wheel arbor meshing a pinion on the center arbor (a "third wheel"-like). Eh — I'll do: center arbor has a small pinion (call it part of motion works: "cannon_pinion" is on hour arbor). Hmm, keep it simple: cannon_pinion (8 leaves) on hour wheel arbor at center, meshing with a pinion on the center arbor below the center wheel. I'll add "center_lower_pinion"? That adds parts; fine, more parts is good (need ≥40).

Let me now count parts to ensure ≥40 unique names:

1. main_plate
2. barrel_bridge (bridge over barrel)
3. train_bridge (large bridge over center/third/fourth)
4. balance_cock (bridge over balance)
5. ratchet_bridge? maybe merge.
6. mainspring_barrel (the barrel drum)
7. mainspring (spiral inside)
8. arbor (barrel arbor) — or barrel_arbor; spec lists "arbor". Name it "arbor".
9. ratchet_wheel
10. click
11. click_spring
12. center_wheel
13. center_pinion
14. third_wheel
15. third_pinion
16. fourth_wheel
17. fourth_pinion
18. escape_wheel
19. escape_pinion
20. pallet_fork
21. pallet_jewel_A? (part of pallet fork group; but jewels list is jewel_1..jewel_17 at pivots; pallet jewels can be separate "pallet_stone_1/2"? The spec says 17 jewels named jewel_1..jewel_17 at the pivots. I'll place exactly 17 jewels at pivot points: barrel arbor, center, third, fourth, escape, cannon pinion, pallet fork (2 pivots? pallet fork has 1 pivot + 2 pallet stones), balance (2 pivots: roller and staff?). Let me count pivots in a real 17-jewel movement: barrel, center, third, fourth, escape, cannon(?)... plus pallet fork (2 endstones + 2 pallet stones = could count 4), balance (2). 17 jewels: barrel(1), center(1), third(1), fourth(1), escape(1), cannon pinion(1), third? hmm. Real 6497: 17 jewels: 5 wheel pivots (center, third, fourth, escape, cannon?) + barrel + balance(2) + pallet(4) + ... Let me just place 17: barrel, center, third, fourth, escape, cannon, pallet_pivot, pallet_stone_left, pallet_stone_right, balance_roller, balance_staff? that's 11. Add: ratchet? click? Hmm. I can add jewels at: barrel(1), center(1), third(1), fourth(1), escape(1), cannon(1), pallet fork pivot(1), two pallet stones(2), balance staff top & bottom(2), and 4 more: maybe at the motion works (hour wheel, minute wheel pivots), click, stem... Total 17. I'll distribute: 
1 jewel_barrel, 2 jewel_center, 3 jewel_third, 4 jewel_fourth, 5 jewel_escape, 6 jewel_cannon, 7 jewel_pallet_pivot, 8 jewel_pallet_stone_1, 9 jewel_pallet_stone_2, 10 jewel_balance_top, 11 jewel_balance_bottom, 12 jewel_hour_wheel, 13 jewel_minute_wheel, 14 jewel_click, 15 jewel_ratchet? hmm ratchet wheel pivot is barrel arbor (same as jewel_barrel). Use 15 jewel_stem, 16 jewel_setting_lever, 17 jewel_fourth? I already have. Let me finalize list later in code; exactly 17 named jewel_1..jewel_17.

20. balance_wheel
21. hairspring
22. balance_cock
23. stud
24. crown
25. stem
26. setting_lever
27. hour_wheel
28. minute_wheel
29. seconds_hand (on fourth wheel) — "fourth wheel (1 turn per minute, carries the small seconds hand)"
30. minute_hand (on center)
31. hour_hand
32. screws: several: screw_1..screw_n (bridge screws, heat-blued)
33. chatons around jewels (golden) — could be part of jewel mesh group; but parts need unique names; I can have jewel groups each containing chaton + ruby; name the group jewel_N. The mesh inside can have its own name not in parts list? "window.__watch.parts: an array of THREE.Object3D, each with a unique non-empty name" — parts array entries just need unique names; other children can have names too but must be unique as well? It says each with unique non-empty name — I'll ensure ALL objects in scene have unique names to be safe. Actually to be safe, every named object unique; unnamed fine but I'll name all.

Also labels: "A text label near each main part (canvas texture or DOM is fine)." I'll use CSS2D? That requires CSS2DRenderer addon — allowed (three/addons). But CSS2DRenderer needs its own DOM overlay and resize; doable. Alternatively canvas sprite textures. Sprites with canvas textures: self-contained, no extra renderer. I'll use THREE.Sprite with CanvasTexture for labels of main parts. Sprites always face camera — good for labels. Scale small. Maybe only label main parts: barrel, center, third, fourth, escape, pallet fork, balance, hairspring, crown, plate, bridges... ~10-12 labels.

Materials: MeshPhysicalMaterial with envMap from RoomEnvironment via PMREMGenerator. ACESFilmicToneMapping, shadows (PCFSoft). Dark background. BokehPass — optional ("is welcome"). BokehPass in three 0.160 addons: 'three/addons/postprocessing/BokehPass.js' with EffectComposer, RenderPass. Using postprocessing adds complexity but is fine. However BokehPass with ACES tone mapping... The composer renders to render targets; tone mapping applied in final? With EffectComposer, tone mapping happens... In three r160, renderer.toneMapping applies to materials when rendering; when using EffectComposer, the render pass renders to float RT without tone mapping? Actually tone mapping is applied in the material shaders at render time; rendering to a render target still applies tone mapping (it's in the fragment shader). Hmm, historically tone mapping is applied when rendering to screen? No — toneMapping is part of the material program; it applies whenever rendering, including to render targets. Output color space conversion also. With composer, you typically add an OutputPass for tone mapping + sRGB. In r160, OutputPass exists ('three/addons/postprocessing/OutputPass.js'). Plan: composer = RenderPass + BokehPass + OutputPass. But BokehPass itself outputs... BokehPass is a pass that renders the scene with bokeh; combining BokehPass then OutputPass should work.

Risk: BokehPass needs focus/aperture settings; can be heavy. "a shallow depth of field is welcome" — optional. I could skip Bokeh to reduce risk, but it adds wow. Let me include it but guard: if it fails, fallback. Actually keep it simple and robust: include EffectComposer + RenderPass + BokehPass + OutputPass. Set bokeh focus to camera distance, aperture small (0.0002?), maxblur 0.01. Hmm, BokehPass uniforms: focus (distance), aperture, maxblur. With movement ~25mm wide and camera ~40mm away, focus 40, aperture 0.0005? The bokeh shader: factor = focus + viewZ... aperture scales blur. I'll tune modestly: maxblur 0.008, aperture 0.0002. Also add a GUI? No. Provide keyboard: E toggles explode; Space pauses? Spec: paused boolean; maybe add key P or Space to pause, and a button in DOM to toggle pause and explode. "It applies the view at once (only the E key and the button animate)" — meaning explode animation only triggered by E key and button (which animate the transition). I'll implement explode animation: target 0 or 1, animate current toward target with easing over ~1s using rAF delta. The button: HTML button appended to body. Also a pause button maybe. Keep minimal: one button toggles explode, and clicking also? Spec says "the key E (and a button) animate between assembled and exploded". I'll add two buttons: Explode/Assemble and Pause/Resume. That's fine.

Now the escapement visual detail: pallet fork with two arms; escape wheel teeth pass between pallet jewels. With escape stepping 12° per beat and pallet flipping, looks plausible.

Balance: rim with 4-8 screws (small gold/steel cylinders on rim), staff, roller with jewel, hairspring collet. Hairspring under balance cock; stud holder at cock.

Geneva stripes on bridges: procedural canvas texture: stripes via diagonal bands with gradient; applied to bridge material map + roughness maybe. Perlage on main plate: overlapping circles pattern via canvas. Use CanvasTexture, repeat wrapping. For bridges, stripes should follow... just apply with some rotation.

Engraved text on bridge: canvas texture with text "UNITAS 6497 17 JEWELS SWISS MADE" — draw text on the bridge texture canvas. Since bridge texture is procedural canvas anyway, include text on the train bridge canvas. But texture mapping on extruded bridge shape: UVs from ExtrudeGeometry are in world units of the shape — okay, we can scale via texture repeat/offset. ExtrudeGeometry UV generator uses vertex coordinates; so UV = (x, y) in shape units. If bridge is ~20mm wide, set texture repeat 1/20 to map once. I'll create bridge material with a canvas texture sized to the bridge bounding box. Simpler: create the canvas with the engraving, set texture.repeat = 1/size, offset accordingly. ExtrudeGeometry top face UVs equal shape coords (x,y). Our shapes are built in x-y plane then rotated to x-z? ExtrudeGeometry extrudes along z; I'll build shape in x-y (representing x and z), extrude depth = thickness along z, then rotate geometry -90° about X to lay flat (so z→y). After rotation, UVs remain as shape x,y. So map shape x→u, shape y→v. Fine.

Alternatively use triplanar... overkill. Canvas texture with stripes + text, scaled to bridge.

Perlaged plate: plate is a big extruded shape (rounded rectangle / circle-ish with cutouts). Canvas texture 1024², draw perlage: overlapping circles with subtle radial gradients, grayish. Roughness map maybe same canvas inverted. Keep simple: map + slight roughness variation via same texture as roughnessMap? Could just use map and moderate roughness 0.5, metalness 0.9. Rhodium-plated: silvery. Bridges: golden? Real 6497 is rhodium-plated (grayish) with Geneva stripes; some gold. I'll do: main plate rhodium (silver) with perlage; bridges rhodium with Geneva stripes and polished bevels; screws blued; wheels steel polished; jewels red; chatons gold; hairspring blued; barrel drum with circular graining? fine.

Polished bevels on bridges: use bevelEnabled on extrude with bevel size, and assign a second material (polished) to bevel? ExtrudeGeometry supports material array: [faceMaterial, bevelMaterial]? ExtrudeGeometry groups: material 0 = front/back faces, 1 = side walls + bevel? Actually ExtrudeGeometry takes (shape, options) and produces two groups: 0 = caps, 1 = walls. Bevel is part of walls group I think. So can't separate bevel easily. Alternative: separate thin "bevel" ring mesh with polished material around bridge edges? Simpler: make bridges with bevelEnabled and use a single material; the bevel will catch light. Or create a slightly larger polished underlay. I'll do bevel + one material; acceptable. Actually I can assign material array [capMat, sideMat] where sideMat is polished — bevel included in side. That gives polished chamfer look! Let's do that: bridge = Mesh(geo, [bridgeMat, polishedMat]).

Wheels: steel polished: metalness 1, roughness 0.15, envMap. Slightly darker steel. Pinions same. Brass for... spec says "Metal parts in brass or steel". I'll use steel for wheels/pinions/plate/bridges (rhodium), brass accents (e.g., brass for some wheels? Real 6497: steel wheels, rhodium bridges). Keep steel + brass for e.g. click, some parts. Fine.

Now the code structure per the required block order:

1. State object + helpers
2. Renderer/Scene/Camera/Controls
3. Lighting + all materials/geometries
4. Generation + scene.add
5. Animation (update functions)
6. Interaction (click/resize/keys/buttons)
7. requestAnimationFrame / setAnimationLoop

Single state object: const S = { ... } with everything. Helper functions declared as function declarations.

Since it's a module, top-level is fine; but they want: "keep only empty-shell placeholders at the top, and defer real initialization and the very first call to the very bottom". So structure:

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

// ===== STATE =====
const S = {
  scene: null as THREE.Scene | null,
  camera: null as THREE.PerspectiveCamera | null,
  renderer: null as THREE.WebGLRenderer | null,
  composer: null as EffectComposer | null,
  controls: null as OrbitControls | null,
  watch: null as any,
  parts: [] as THREE.Object3D[],
  exploded: 0, explodeTarget: 0,
  paused: false,
  clock: ...
};
```

Hmm wait — "a single state object and helper functions" then "Renderer/Scene/Camera/Controls" as block. They want procedural yet structured, top-down. I'll follow their fixed block order with comment dividers:

// ============ 1. STATE & HELPERS ============
// ============ 2. RENDERER / SCENE / CAMERA / CONTROLS ============
// ============ 3. LIGHTS / MATERIALS / GEOMETRIES ============
// ============ 4. BUILD: GENERATION & ASSEMBLY ============
// ============ 5. ANIMATION / SIMULATION ============
// ============ 6. INTERACTION ============
// ============ 7. MAIN LOOP ============

And at the very bottom call init(). But blocks 2-4 involve top-level statements... The instruction: "keep only empty-shell placeholders at the top, and defer real initialization and the first call to the very bottom of the file". So wrap init steps in functions: initRenderer(), initLights(), buildMovement(), etc., called from main() at bottom. Function declarations hoist; TDZ avoided. State object at top with null placeholders. Materials created in a function stored into S.mats. That satisfies both "fixed block order" (as comment sections containing function definitions in that order) and "defer real initialization to bottom".

Let me now write the actual code.

Key constants:

```ts
const MODULE = 0.1;
function radiusOf(teeth: number) { return MODULE * teeth / 2; }
```

Gear spec:

```ts
const TRAIN = {
  barrel: { teeth: 72 },
  center: { teeth: 80, pinion: 12 },
  third: { teeth: 75, pinion: 10 },
  fourth: { teeth: 80, pinion: 10 },
  escape: { teeth: 15, pinion: 8 },
};
```

Positions (x, z):
- barrel: (0, 0)
- center: (0, -4.2) → dist barrel-center = 3.6+0.6=4.2 ✓
- third: (4.5, -4.2) → dist center-third = 4.0+0.5=4.5 ✓
- fourth: (4.5, 0.05) → dist third-fourth = 3.75+0.5=4.25 ✓ (z: -4.2+4.25=0.05)
- escape: (8.9, 0.05) → dist fourth-escape = 4.0+0.4=4.4 ✓

Balance at (12.3, 0.05)? Pallet fork pivot between escape and balance. Balance radius ~2.5. Let me place balance at (12.2, 0.05). Escape at x 8.9 radius 0.75; pallet fork pivot around (10.6, 0.05)? The pallet fork's arms reach the escape wheel. Balance staff at (12.2, 0.05) with hairspring. Hmm, total extent x from -3.6 to 14.7 → center x ≈ 5.5. Camera frames it.

Actually, let me reconsider layout for aesthetics: maybe make an L or circular arrangement. It's fine.

Wait — one issue: the escape wheel is at (8.9, 0.05) and its pinion (8 leaves, r 0.4) meshes with fourth wheel (r 4.0) at same plane y=3.4. Distance 4.4 = 4.0+0.4 ✓.

Vertical layout (y up):
- main plate: top at y=0, thickness 1.2 → box from -1.2 to 0. Actually make plate a big extruded shape with thickness 1.0, top y=0.
- Wheel planes: barrel wheel y=1.5 (thickness 1.1, so center 1.5? define wheel center y). Let me define plane y values: P0=1.5 (barrel wheel & center pinion), P1=2.1 (center wheel & third pinion), P2=2.7 (third wheel & fourth pinion), P3=3.3 (fourth wheel & escape pinion), P4=3.9 (escape wheel & pallet fork), P5=4.5 (balance wheel), balance cock at 5.2.

Hmm wait: escape wheel at P4 and pallet fork at P4; balance at P5 above pallet? In reality balance is roughly in line with escape wheel, roller below balance, pallet fork between escape and balance at escape wheel level. Fine: balance wheel at 4.5, pallet at 3.9.

Arbors: cylinders from plate (y=0) to above wheel. Barrel arbor from 0 to 1.5+; with ratchet wheel on top of barrel at y≈2.3 and click. Center arbor: from 0 through center pinion (1.5) and center wheel (2.1) up to minute hand ~4.8. Third arbor: 0 to 2.7+. Fourth: to 3.3+. Escape arbor: 0 to 3.9. Cannon pinion/hour arbor at center: from 0 to hour wheel at 1.8? Hmm hour wheel below center wheel: center wheel at 2.1, hour wheel at 1.75, cannon pinion on hour arbor at 1.75 meshing... what? A pinion on center arbor at 1.75? But center wheel at 2.1, its arbor extends down; add "center_under_pinion" (4 leaves?) at y=1.75 meshing cannon pinion (also 4 leaves?) at same plane. Ratio 1:1? That breaks 12:1... The motion works: minute wheel (on center arbor, large) meshes a pinion on the hour wheel arbor; hour wheel coaxial... ratio 12:1 typically via 2 stages. For our simplified model, we just need hour = minute/12 visually; the gearing visual is decorative. I'll do: minute_wheel = a wheel on center arbor at y=1.75 with 60 teeth? and cannon_pinion 5 leaves meshing it → ratio 12:1! 60/5 = 12. 

So: minute_wheel (teeth 60, r 3.0) coaxial on center arbor at y=1.75, meshes cannon_pinion (5 leaves, r 0.25) on hour wheel arbor at same plane; hour_wheel (r 2.2, decorative) on hour arbor coaxial with center, at y=1.75 too? The hour wheel and cannon pinion on same arbor; hour wheel beside cannon pinion. Hour hand on top of hour arbor at y≈4.3 (below minute hand at 4.8). But the hour arbor is at center position (0,-4.2) — same axis as center wheel. Real movements: yes, hour hand coaxial with center (motion works). 

But wait: minute wheel r=3.0 at center (0,-4.2) spans x -3..3, z -7.2..-1.2 — overlaps barrel (barrel at (0,0) r 3.6 spans z -3.6..3.6, y 1.5). Minute wheel at y=1.75, barrel at y=1.5 with thickness ~1.1 (0.95..2.05) — overlap in y! Barrel wheel occupies y 1.5±0.55 → 0.95..2.05. Minute wheel at 1.75 would collide. Move minute wheel below: y=1.2? barrel bottom at 0.95 — still collision. Hmm. Move barrel wheel up: barrel plane P0=1.9? Then minute wheel at 1.3, plate top 0, hour wheel 1.55, cannon pinion 1.55. Barrel wheel 1.9±0.55 = 1.35..2.45. Minute wheel 1.3±0.3=1.0..1.6 — overlap 1.35..1.6 in y, but do they overlap in x-z? Minute wheel centered (0,-4.2) r 3.0; barrel centered (0,0) r 3.6: distance 4.2 < 3.6+3.0=6.6 → they overlap in plan. Collision. 

Alternative: put the motion works OUTSIDE, coaxial is required though (hour hand coaxial with center). Real 6497: the motion works is under the center wheel? Actually in real movements, the cannon pinion and hour wheel are BELOW the center wheel, and the minute wheel... hmm, in the 6497, the center wheel carries the minute hand; the motion works (cannon pinion + hour wheel) is beneath the center wheel, and the minute wheel is... Actually in many movements the "minute wheel" is on the fourth arbor or center... Let me recall 6497 specifically: It has the classic layout: barrel, center, third, fourth, escape; motion works under the center: the center arbor extends down; cannon pinion fixed to hour wheel; the minute wheel is driven by the center wheel via... hmm, honestly in the 6497 the hour wheel is driven by a pinion on the center arbor lower down, with the minute wheel being on the cannon pinion arbor? No...

Simplify: make minute_wheel smaller: 24 teeth r=1.2 at y=1.3, and cannon_pinion 2 leaves r=0.1 → 12:1. Tiny. Or 36/3. Visually tiny gears under center wheel — could clip center wheel (center wheel at 2.1, thickness 1.0 → 1.6..2.6; minute wheel 1.3±0.3 → 1.0..1.6 — just touching; make minute wheel y=1.2, thickness 0.5 → 0.95..1.45, center wheel bottom 1.6 ✓ no overlap). Cannon pinion at 1.2 on hour arbor; hour wheel at 1.2 r 2.0 thickness 0.5. Hour arbor from plate 0 to 4.3 (hour hand). Center arbor from 0 to 4.8 (minute hand). Both coaxial at (0,-4.2) — visually two concentric staffs; hour staff thinner. OK.

But hour wheel r 2.0 at y=1.2: does it collide with barrel (r3.6 at (0,0), bottom y 1.35)? Distance between axes 4.2; hour wheel edge at 2.0 from center → reaches z=-2.2; barrel edge at 3.6 → z=-3.6; gap 1.4 in plan — no overlap ✓.

Also the seconds hand on fourth arbor (fourth wheel carries small seconds): a thin hand above fourth wheel at y≈3.6? Fourth wheel at 3.3±0.5 → 2.8..3.8. Hand at 3.9? escape pinion at 3.3... escape wheel at 3.9. The seconds hand would be under escape wheel plane; escape at (8.9,0.05) far from fourth center (4.5,0.05): distance 4.4; seconds hand length ~3.5 from fourth center → reaches x 8.0 — close to escape wheel edge (8.9-0.75=8.15). OK visually fine, hand tip nearly touches escape wheel — realistic actually (seconds hand near escape). Make hand length 3.2.

Hmm wait, actually there might be collision: seconds hand at y=3.95 (just above fourth wheel top 3.8), escape wheel at 3.9±0.35 → 3.55..4.25 — escape wheel is at x 8.9, seconds hand tip at x≈7.7+? fourth center x=4.5, hand length 3.2 → tip x=7.7 < 8.15 ✓.

Hands: minute hand on center arbor at y=4.8, length ~4.5 (reaching toward barrel? center at (0,-4.2), hand extends toward -z? It should reach the dial edge: length 5 toward -z and counterweight +1.5). Hour hand at 4.3, length 3.

Balance at (12.2, 0.05), radius 2.3, at y=4.5. Balance cock above at y 5.3 spanning over balance and hairspring. Stud at the hairspring outer end attached to cock.

Pallet fork: pivot at (10.55, 0.05)? Between escape (8.9) and balance (12.2): midpoint 10.55. Pallet fork arms extend to embrace escape wheel (radius from pivot to escape center = 1.65; escape wheel r 0.75 — the fork horns should be near escape teeth at radius ~0.8-1.0 from escape center). Hmm, in reality the pallet fork pivot is offset so that the fork arms' slots engage the escape wheel teeth. The distance from pallet pivot to escape axis ≈ escape wheel pitch radius + fork geometry. With escape pitch r 0.75, pallet pivot should be at ~1.0-1.3 from escape center, not 1.65. And the fork's tail (with fork slot) engages balance roller at ~ distance from balance center ≈ roller radius ~0.8-1.2. So pallet pivot between them: distance to escape ~1.1, to balance ~1.4? Balance roller r ~1.0. Let me place pallet pivot at (10.3, 0.05): dist to escape center = 1.4, dist to balance = 1.9. Fork arms: two arms forming a V toward escape, with pallet jewels at radius ~1.0 from escape center... The jewels sit at the pallet fork ends, positioned to overlap escape teeth circle (r 0.75 + tooth height 0.1 → 0.85). So arm length from pivot ≈ 1.4 - 0.85 ≈ 0.55?? That means fork arms short; the fork body extends opposite toward balance with a fork tail of length ~1.9-1.0=0.9. Hmm, that gives a small fork. Real pallet forks: the pivot is roughly above/between; arms reach escape wheel; the tail with fork and guard pin reaches the balance roller below. It's fine — I'll model: pallet body (elongated shape) with two arms angled ±25° toward the escape wheel, pallet jewels (small red boxes) at arm tips, and a tail with a slot toward the balance. Rotation ±0.2 rad about y at pivot. The escape teeth (12° steps) will roughly align with jewels — not physically accurate contact but visually plausible.

Actually, let me reconsider distances: escape wheel radius 0.75 is small; pallet jewels should be at radius ~0.8 from escape axis. Pallet pivot at 1.4 from escape axis → arm length 0.6. And balance roller radius ~0.9 at balance axis; pallet tail at 1.9-0.9 = 1.0 from pivot. OK.

Balance roller: part of balance staff below wheel: a small cylinder r 0.5 with impulse jewel? Keep simple.

Now the click & ratchet: ratchet wheel on barrel arbor top (r ~2.5, 24 teeth?) at y=2.5; click (a lever) engaging ratchet, pivoting near barrel bridge; click spring. The barrel bridge covers barrel arbor top. Ratchet wheel above barrel wheel (barrel wheel top at 2.45) → ratchet at 2.7, bridge at 3.0? But center wheel plane is 2.1... barrel bridge over barrel only. OK.

Hmm, vertical stack getting tall: balance cock at 5.3+0.4. Camera frames ~15mm tall stack, 20mm wide. Fine for macro look.

Bridges:
- barrel_bridge: covers barrel arbor: a curved bridge from plate edge over barrel to a pillar. Shape: rounded shape spanning x -4.5..4.5, z -3.5..3.5 with cutout? Simplify: a crescent/rounded rectangle plate with hole for barrel arbor, at y 3.0 (above ratchet 2.7). With Geneva stripes + engraving? Engraving on train bridge.
- train_bridge: large "cock" covering center, third, fourth arbors: from above center wheel up to fourth: shape spanning (x -4.5..8, z -7..3) with three holes (center, third, fourth). At y ≈ 3.6? It must be above center wheel top (2.6) and below... escape wheel at 3.9 is outside its footprint (escape at x 8.9 — bridge could extend to x 7.5). Fourth wheel top at 3.8 — bridge at 3.9? But escape wheel at 3.9 plane at x 8.9 — bridge edge near x 8 could collide with escape wheel if bridge extends there; keep bridge to x≤7.8. Bridge at y 3.95 (above fourth wheel top 3.8, above third... center wheel top 2.6 ✓). Arbors held by bridge; add pillars down to plate.
- balance_cock: over balance at y 5.3, with hole for balance staff and stud; held by a pillar.

Also a small bridge/ cock for cannon pinion? The cannon pinion is usually under a small cock or the train bridge. Our train bridge footprint covers center (0,-4.2)? Yes if it spans z -7..3. OK, cannon pinion jewel under train bridge at y 1.2 — bridge at 3.95, arbor from 0 to 4.3. Fine.

Screws: bridge screws: blued steel, slotted heads (cylinder + slot box cut? just a small dark box inset on head). Place 4-6 screws on bridges. Names screw_1..screw_6.

Jewels: golden chaton (torus or flattened cylinder ring, gold) + red ruby (small cylinder, transmission). At each pivot top (under bridge) — visible in assembled view? They'd be under bridges... Place jewels at the top of arbors just below bridge surface; when assembled they're hidden under bridges. Hmm — for visibility, maybe place jewels slightly visible: bridges have holes; jewel sits in the hole. In assembled view you'd see them through holes. That's realistic. Also balance jewels visible (balance cock has hole; balance staff top jewel visible). OK.

17 jewels: jewel_1 barrel, 2 center, 3 third, 4 fourth, 5 escape, 6 cannon, 7 pallet_pivot, 8 pallet_stone_1, 9 pallet_stone_2, 10 balance_top, 11 balance_bottom(lower, visible from below? place at roller), 12 hour_wheel, 13 minute_wheel(cannon?)... wait I need exactly 17; extra pivots: hour wheel arbor = cannon (already 6). Let me list final:
1. jewel_1: barrel arbor top
2. jewel_2: center wheel arbor
3. jewel_3: third wheel arbor
4. jewel_4: fourth wheel arbor
5. jewel_5: escape wheel arbor
6. jewel_6: cannon pinion / hour wheel arbor
7. jewel_7: pallet fork pivot
8. jewel_8: pallet stone (upper)
9. jewel_9: pallet stone (lower)
10. jewel_10: balance staff top (under cock)
11. jewel_11: balance roller (lower)
12. jewel_12: hour wheel arbor lower? same as cannon... Instead: jewel_12: minute wheel (on center arbor — coaxial, decorative separate? no). Hmm.

Alternative: add jewels at: ratchet wheel arbor (=barrel, same). Click arbor (12), stem (13), setting lever (14), seconds hand? no. Let me instead add three more pivot-ish jewels: jewel_12 on the cannon pinion lower? I'll just place: 12 jewel on click spring pivot? Eh. Real 17-jewel: 5 to  the train (center, third, fourth, escape, cannon?) + barrel + balance×2 + pallet×4 = 13... plus hour wheel, minute wheel, and 2 more? Whatever — the requirement is just 17 red jewels named jewel_1..17 at pivots. I'll place them at: barrel, center, third, fourth, escape, cannon, pallet pivot, 2 pallet stones, balance top, balance roller, click pivot, stem lower, setting lever pivot, hour wheel? (coaxial w cannon — skip), minute... 

Count so far: 1 barrel, 2 center, 3 third, 4 fourth, 5 escape, 6 cannon, 7 pallet pivot, 8 stone1, 9 stone2, 10 balance top, 11 balance roller, 12 click pivot, 13 stem, 14 setting lever, 15 crown? (crown has its own jewel? no). 15 ratchet? = barrel. Hmm need 2 more: 15 jewel at fourth... no. Add: 15 jewel_motion (on hour wheel lower pivot — decorative separate lower pivot), 16 jewel at center lower (motion works lower pivot), 17 jewel at barrel lower? Fine — pivots exist for all arbors (they're held in the plate). I'll add lower pivots for center and third? Just place jewel_15 center_lower, jewel_16 third_lower? Eh, simpler: jewel_15: minute wheel lower pivot (on center arbor, under plate? no). 

OK pragmatic: 17 = 5 train (center, third, fourth, escape, cannon) + barrel + balance×2 + pallet×4 (pivot + 2 stones + ... that's 3) hmm 5+1+2+3=11. Add: click(12), stem(13), setting_lever(14), crown? no... ratchet is on barrel arbor. Add hour wheel is cannon. Add: jewel_15: seconds hand arbor lower? = fourth. 

You know what — I'll add jewels also at: 15: cannon lower (hour wheel arbor lower pivot under plate? plate has holes; fine, at y=0.1), 16: center lower (y=0.1), 17: balance cock stud? no, stud isn't a jewel... 17: pallet guard pin? OK: 17 = pallet fork second stone? Real pallet forks have 2 pallet stones + sometimes 1 guard. Let me do: 8: stone upper, 9: stone lower, 17: guard pin jewel? There's no guard pin in lever... fine, I'll make 17 = "jewel at escape pinion lower"? I'm overthinking. Final: jewel_16 center_lower, jewel_17 third_lower. All are "at pivots" (lower pivots in the plate). 

Now — labels. Sprites with canvas text: barrel, center wheel, third wheel, fourth wheel, escape wheel, pallet fork, balance, hairspring, crown, main plate, train bridge, balance cock, ratchet. ~13 labels. Position above parts with slight offset; scale ~ (3, 0.75). Use depthTest true? Sprites may be occluded; set depthTest false and renderOrder high so always visible? For a macro photo look, labels always visible is fine (like annotations). I'll set depthTest false, opacity 0.9, small.

Now materials:

```ts
mats = {
  steel: MeshPhysicalMaterial({color 0xdfe3e6, metalness 1, roughness 0.25}),
  polishedSteel: ({color 0xf2f4f6, metalness 1, roughness 0.08}),
  brass: ({color 0xc9a227... metalness 1, roughness 0.3}),
  gold: chaton ({color 0xd4af37, metalness 1, roughness 0.15}),
  ruby: MeshPhysicalMaterial({color 0xc00020, metalness 0, roughness 0.05, transmission 0.6? , thickness 0.5, clearcoat 1, ior 1.76, color 0xd00028}) — transmission needs transparent? MeshPhysicalMaterial transmission works without transparent flag. But transmission is expensive; with many jewels ok. Alternatively use transparent opacity 0.85 + clearcoat. I'll use transmission 0.5, thickness 0.3, attenuationColor red.
  blued: heat-blued screws ({color 0x1a3a8f, metalness 1, roughness 0.2}),
  hairspring: blued thin ({color 0x2244aa, metalness 0.9, roughness 0.3}),
  plateMat: with perlage canvas map, metalness 0.9, roughness 0.45,
  bridgeMat: Geneva stripes canvas, metalness 0.9, roughness 0.35,
  bridgeSideMat: polished,
  dark: background plate sides?
}
```

Environment: RoomEnvironment with PMREMGenerator; scene.environment = pmrem.fromScene(new RoomEnvironment(renderer? in r160 RoomEnvironment() takes no renderer arg? `new RoomEnvironment()` — in r160, RoomEnvironment constructor optionally takes renderer? Let me recall: examples use `const environment = new RoomEnvironment( renderer ); pmremGenerator.fromScene( environment )`. In r160 RoomEnvironment accepts renderer param (used for... it creates meshes; I think param optional). Actually in r160: `class RoomEnvironment extends Scene { constructor( renderer = null ) {...} }` — it uses renderer for... I believe it was added to create... hmm. In some versions it's `new RoomEnvironment()`. Passing renderer is safe either way? If constructor ignores args, fine. I'll call `new RoomEnvironment()`.

Background: dark — scene.background = new Color(0x0a0a0c) or a very dark gradient via large sphere? Keep solid dark + fog? No fog with bokeh. Solid #050507.

Lighting: key DirectionalLight (castShadow, intensity 3, position (10, 15, 8)), fill (soft, 0.6, from other side, no shadow), rim light from behind (intensity 2, color slightly warm/cool). Plus environment provides ambient reflections. Soft shadows: renderer.shadowMap.enabled = true, type PCFSoftShadowMap; key light shadow mapSize 2048, camera bounds tight.

Tone mapping: ACESFilmic, exposure 1.1. Output color space default sRGB in r160.

Ground? A macro photo of a movement — maybe a dark surface below (the movement sits on a dark plane receiving shadow). Add a large dark plane at y=-1.3 (below plate) receiving shadows, very dark gray. Nice.

Now geometry helpers:

```ts
function gearShape(teeth: number, module: number, rimInner?: number): THREE.Shape
```

Actually two kinds: full toothed disc shape with hub hole (for pinions), and toothed ring with spoke holes (for wheels). I'll write:

```ts
function toothedOutline(teeth: number, rTip: number, rRoot: number): THREE.Shape {
  const shape = new THREE.Shape();
  const pitch = Math.PI * 2 / teeth;
  // start at angle 0 root
  for (let i = 0; i < teeth; i++) {
    const a = i * pitch;
    const a1 = a + pitch * 0.18; // root to flank
    const a2 = a + pitch * 0.32; // flank to tip
    const a3 = a + pitch * 0.52; // tip
    const a4 = a + pitch * 0.66; // tip to flank
    const a5 = a + pitch * 0.82; // flank to root
    // root arc from previous end to a: use lineTo (approx) — better add arc points
  }
}
```

To make smooth, sample root arcs with a few points. Simpler: for each tooth, push points: (a, rRoot), (a+0.15p, rRoot), (a+0.28p, rRoot), (a+0.34p, rTip), (a+0.5p, rTip), (a+0.66p, rTip), (a+0.72p, rRoot), (a+0.85p, rRoot), then next tooth. Using lineTo between gives polygonal root — with 15-80 teeth it's fine visually at macro? Root arcs approximated by 2 segments per pitch — acceptable. I'll add a couple arc sample points.

Tooth proportions: tip width ~0.4p at rTip, root width 0.55p. With addendum = module (rTip = rPitch + m), dedendum = 1.25m (rRoot = rPitch - 1.25m). For small pinions (e.g., 2-leaf cannon pinion r 0.1) teeth would be weird; for tiny pinions just use cylinder with fewer... For pinions with leaves < 8, use simplified: still gear shape; rTip = r + m, rRoot = r - 1.25m could go negative for r<1.25m: pinion 2 leaves r=0.1 → rRoot negative! Handle: for pinions use rRoot = max(r - 1.0*m, r*0.6)? Or make pinions as "lantern"? Simplest: for pinions, use rTip = r + 0.8m, rRoot = r - 0.6m (stub teeth). For 2 leaves r=0.1: rRoot = 0.04 ok positive. Fine — stub teeth for pinions, full teeth for wheels.

Escape wheel 15 teeth: rPitch 0.75, rTip 0.85, rRoot 0.62. OK.

Extrude settings: depth = thickness, bevelEnabled false for wheels (polished look via material), curveSegments default. Then rotate geometry: geo.rotateX(-Math.PI/2) maps shape (x,y) → (x, 0, ... ) let's verify: rotateX(-90°): (x,y,z) → (x, z·? ) Rotation about X by -90°: y' = y cos(-90) - z sin(-90) = z; z' = y sin(-90) + z cos(-90) = -y. So point (x, y, z) → (x, z, -y). Shape in xy-plane, extrude along +z with depth d: after rotate, shape y becomes -z, extrusion z becomes y (0..d → y 0..d). So geometry lies in x-z plane with thickness along +y from 0 to d. Then translate y by plane - d/2 to center. And shape y maps to world -z: so when I compute tooth phase, local angle θ in shape (x=cosθ·r, y=sinθ·r) becomes world (x=cosθ r, z=-sinθ r) → world angle = -θ. Hmm! That flips the handedness. My phase formula assumed world angle = θ - α with θ measured (cosθ, sinθ) in (x,z). After rotateX(-π/2), local shape point at angle θ is at world angle -θ. So effective local angle θ_world_local = -θ_shape. Tooth at shape angle k·pitch → local angle -k·pitch.

To avoid confusion, I'll build the gear shape in the x-z convention directly: define points as (x = r cos a, y = r sin a) then rotateX(-π/2) gives z = -r sin a. Alternatively rotateX(+π/2): (x,y,z)→(x, -z, y): shape y → world z (z' = y), extrusion z→ y' = -z (depth goes negative y). Then local angle: world (x, z) = (r cos a, r sin a) ✓ matches convention! And thickness extends from y=0 to y=-d; translate accordingly. Let me verify rotateX(π/2): y' = y cos90 - z sin90 = -z; z' = y sin90 + z cos90 = y. Point (x,y,z) → (x, -z, y). Shape point (x,y,0) → (x, 0, y) ✓. Extruded point (x,y,d) → (x, -d, y). So thickness 0..-d. Then mesh.position.y = planeY + d/2 with geometry translated +d/2: geo.translate(0, d/2, 0) after rotate → thickness from -d/2..+d/2? After rotate, y from -d..0; translate(0, d/2, 0) → -d/2..d/2 ✓.

So: build shape in XY, extrude depth d along +z, rotateX(π/2), translate(0, d/2, 0). Local angle convention: world angle = shape angle - rotY? With this rotation, local point (cos a, sin a) in shape → local (x,z) = (cos a, sin a) (before mesh rotation). Mesh rotation.y = α: world angle = a - α (as derived). Good, consistent with phase math: tooth k at world angle k·pitch - α.

Spokes: for wheels, shape with holes: outer toothed outline; holes: hub circle (r_hub), and N spoke-aperture holes. Instead of computing crescent holes, I'll do: ring with circular inner hole at r_inner = rRoot - rim; then add spokes as separate extruded boxes? A box from hub to ring: length = r_inner - r_hub, width 0.7, thickness same as wheel. Position at angle i*2π/N, rotate. The box overlaps ring inner edge slightly (embed) — fine visually.

Alternatively compute crescent holes in shape — nicer (no seam). Let me do crescent holes: for spoke i, angles a0 = i*2π/N + gap/2, a1 = a0 + (2π/N - gap). Hole path: absarc(0,0, r_inner, a0, a1, false) then line to (r_hub, a1), absarc(0,0, r_hub, a1, a0, true), close. This creates annular-sector holes → wheel looks like classic 4/5-spoke. r_inner must be < rRoot. rim width = rRoot - r_inner ≈ 0.9. Hub radius 0.5 (for big wheels) — but hub hole also needs arbor hole: arbor radius ~0.25; hub r 0.5 solid with center hole 0.22.

Wait, but the crescent hole between r_hub and r_inner: for escape wheel (r 0.75): hub 0.25, inner 0.45, rim 0.62-0.45=0.17 thin. Escape wheel: 4 crossings, rim narrow — ok.

Pinion: toothed shape with center hole (r 0.12) — no spokes. Plus a small "collar" cylinder on top? Real pinions are simple. Add tiny cylinder below for arbor fit. Keep pinion = toothed mesh + maybe a thin collar. I'll add collar for realism (named uniquely).

Balance wheel: rim = torus? Use a flattened cylinder ring: LatheGeometry or just a torus (radius 2.3, tube 0.28) scaled y 0.6? Balance rim is a ring with screws. Use TorusGeometry(2.2, 0.3, 12, 48) rotateX(π/2) to lie flat. Plus 4-8 screws: small cylinders (r 0.18, h 0.35) sticking radially? Timing screws are threaded into rim, head outside. Place 4 screws at rim: small gold/steel cylinders radial at rim outer. Plus central staff (cylinder r 0.15 from y 4.0 to 5.0), roller (cylinder r 0.55 h 0.3 at y 4.15), collet for hairspring at top (y 4.75), hairspring spiral at y 4.7 from r 0.3 to r 1.9.

Hairspring geometry: custom curve: points: t in [0,1], angle = t * turns * 2π, radius = r0 + (r1-r0)*t. Build with THREE.CatmullRomCurve3 of points in x-z plane at y=0, then TubeGeometry(curve, 200, 0.03, 6). Blued material. Breathing: scale.x = scale.z = 1 + 0.05 * breathe where breathe = balanceAngle/ (1.2π) (so springs in/out). Also terminal curve to stud: skip, just end near stud.

Mainspring inside barrel: spiral tube in barrel, dark steel; visible when? Barrel is a drum: mainspring_barrel = outer drum (cylinder with teeth on... wait barrel has teeth (72) — the barrel wheel is the drum edge with teeth; mainspring inside is hidden unless barrel open. Real barrel is closed drum. But spec lists mainspring as a part and wants it visible-ish. I'll make the barrel a drum with a slightly open top? Realistic: barrel drum closed, mainspring inside not visible. But they want mainspring as separate part — I'll model the mainspring as a spiral sitting inside a partially-cut barrel? Compromise: barrel drum with top ring open (like a real barrel seen from side: the drum is a cylinder; the mainspring coiled inside attached to arbor). To make it visible, make the barrel wall semi... no. I'll make the barrel a drum with an open top showing the mainspring spiral (some movements have open barrels? no...). Alternative: make the barrel drum wall shorter and the mainspring visible from above through an open top covered by ratchet wheel? The ratchet wheel sits on top center. Hmm.

Decision: barrel = toothed drum (cylinder r 3.6, teeth at rim, height 1.1) + top lid with arbor; mainspring = flat spiral INSIDE, visible because I'll make the barrel wall only go up to 60% and the top is covered by... no, then mainspring visible from top which is unrealistic.

Better: keep barrel closed but make mainspring part of the exploded view star: when exploded, mainspring lifts out of the barrel and hovers above it. In assembled view it's inside (hidden, but present). Also I can make the barrel slightly transparent? No. I'll do: mainspring visible in exploded view; in assembled it's inside the drum (dark). Additionally, make the drum's top face have a circular opening around the arbor (like real barrels have a hole for the arbor with the ratchet wheel above) — minor. And to let viewers see the spring, I could make the barrel wall from a cylinder with openEnded and a spiral inside visible from the side through... no.

Actually, many watch models show the mainspring by making the barrel with a glass/transparent top? Not realistic. I'll accept: mainspring visible when exploded (it rises out). Also add a subtle: barrel drum made of two parts: drum wall + top cover with ratchet; mainspring between. In exploded view, mainspring moves up out of the drum. Good enough. Hmm, but the spec lists mainspring among parts that exist; fine.

Wait — actually, I could make the barrel semi-open like the real 6497? The 6497 barrel is a normal closed drum. OK go with exploded-view visibility.

Ratchet wheel: toothed wheel (24 leaves? r 2.2) on top of barrel at y 2.7, with click engaging. Click: small lever with spring, pivoting at barrel bridge. In exploded view they separate.

Crown & stem & setting lever: at 3 o'clock of the movement? The stem extends from the... in 6497, the stem is at the edge (3 o'clock) going right, crown outside, setting lever below crown. Place: stem along +x from movement edge at (16.5, 0.05)?? Our balance is at 12.2... movement edge near x=15? Hmm, the movement plate is ~ 24mm wide (x from -5 to 15?). Let me reconsider plate size: plate must cover all arbors: x from -4.5 (barrel edge -3.6, bridge) to balance 12.2+2.3=14.5. That's 19mm + margin → plate 26 x 16? Real 6497 is 29mm diameter. OK plate: rounded shape ~ 27 x 17, centered at (4.5, 0). Hmm, let me shift everything to center the layout: subtract 5 from x: barrel (-5,0), center (-5,-4.2), third (-0.5,-4.2), fourth (-0.5,0.05), escape (3.9,0.05), balance (7.2,0.05). Plate center (1,0), size 24x15. Crown at right edge: x ≈ 13.5, stem along x. Setting lever below.

Hmm wait, with balance at 7.2 and plate half-width 12, crown at 12.5. OK.

Let me finalize coordinates (x, z):
- barrel: (-5, 0)
- center: (-5, -4.2)
- third: (-0.5, -4.2)
- fourth: (-0.5, 0.05)
- escape: (3.9, 0.05)
- pallet pivot: (5.6, 0.05) → dist to escape = 1.7. Hmm earlier wanted ~1.4. escape r 0.75; pallet pivot at 1.7 gives arm length 0.95. OK fine.
- balance: (7.9, 0.05) → dist pallet-balance = 2.3. Balance roller r 0.9 → tail length 1.4. OK.

Plate: center (1.2, -0.5), size x 25, z 15 → x from -11.3 to 13.7, z from -8 to 7. Covers balance (7.9+2.3=10.2 ✓), crown area x 13.7 — crown outside plate at 14.5.

Camera target ≈ (1, 2, -0.5), position (1+14, 16, 10)? For a 3/4 top view: camera at (12, 14, 12) looking at (1,1.5,-0.5). OrbitControls target (1,1.5,-0.5).

Now the train bridge shape: must cover center (-5,-4.2), third (-0.5,-4.2), fourth (-0.5,0.05) arbors with holes, plus a decorative curve. I'll build via Shape: a blob: moveTo etc. Simplest: union of circles is hard in Shape; just draw a rounded polygon covering those points with margins, plus holes (absarc) at arbor positions. E.g., shape points: (-8.5, 2.5), (-8.5, -6.5), (-2, -7), (2.5, -6.5), (3.5, -2), (2.5, 2.5), (-2, 3.2) closed with curves. Use absarc holes at (-5,-4.2) r 0.35, (-0.5,-4.2) r 0.3, (-0.5,0.05) r 0.3. Add engraving text on top.

Barrel bridge: covers barrel (-5,0): rounded shape from (-9,3.5) to (-1,-3.5) with hole at (-5,0) r 0.4, plus a second hole/pillar at (-8.5, -3)? Bridges need support pillars to plate. I'll add simple cylinder pillars under bridge edges.

Balance cock: shape covering balance (7.9,0.05) with hole r 0.35, extending to a pillar at (10.5, 2.5)? with foot on plate. Plus stud holder: small part at hairspring outer end: stud at angle... hairspring outer end at angle ~ turns*2π mod 2π. I'll place stud at the end point of spiral: compute end angle, position stud there at y 4.9, attached to cock via small arm. Simplify: stud = small cylinder at (7.9 + 1.95·cos(a), 4.85, 0.05 + 1.95·sin(a)) where a = end angle. And the cock has an arm to it. Fine.

Now, the "explode" directions: for each registered part, compute dir at build time: dir = (pos - centerOfMass).normalize() with center = (1, 2, -0.5); if length small, dir=(0,1,0). Add extra y: dir.y += 0.35*dir.y? Just normalize(pos-center + (0, 0.6, 0))? For parts on top (cock, bridge) they'd move up-outward; plate moves down. Distance per part: base 6 + index*0.05? To avoid overlaps when exploded, scale by part radius? Use dist = 5 + (pos.length()-min)*0.3. I'll tune: explode distance = 4 + 0.5*|pos-center| roughly. With animation easing.

Coaxial parts (wheel+pinion on same arbor but different y): their positions differ in y, so radial dirs differ slightly — but I want pinion to move more vertically. I'll assign explicit dirs where needed: e.g., pinion dir = (outward*0.4 + up*0.9). Simplest: give each part a manual dir via helper with defaults. I'll implement registerPart(obj, name, opts?) where opts.dir optional; else computed radial+up.

Implementation of explode: store for each part: basePos (Vector3) and dir (Vector3 normalized), dist. On setExplode(f): pos = base + dir*dist*f. Called every frame during animation; also applied instantly when f set directly (spec: "It applies the view at once (only the E key and the button animate)" — meaning the parameter applies immediately; the animation is via key/button). I'll implement explode(f) sets S.explodedTarget? No — spec: explode(f) applies view at once. The E key/button animate: they call explode with animated values. So window.__watch.explode(f) directly sets positions. The button/E handler animates f from current to target over time calling explode each frame. Good.

Now state() and applying rotations:

```ts
function applyAngles(a) {
  barrel.rotation.y = a.barrel + phases.barrel;
  center.rotation.y = a.center + phases.center;
  ...
  palletFork.rotation.y = a.pallet + phases.pallet (at pivot: fork group positioned at pivot, rotation.y = pallet);
  balance.rotation.y = a.balance;
  hour/minute/second hands.
  hairspring breathing scale.
}
```

Wheels as groups at axis position; child meshes offset in y. I'll create for each wheel a Group at (x, 0, z), add wheel mesh at y=plane, pinion at its plane, arbor cylinder, etc. Rotation.y on group rotates everything coaxially ✓.

But note: pallet fork rotation must be about its pivot — group at pivot point ✓. Balance group at balance axis ✓.

Hands: separate meshes parented to the wheel groups? Minute hand on center arbor: parent to center group, mesh at y 4.8. Hour hand parent to hour group (coaxial at center) — two groups at same position; or one group "motion" containing hour wheel, cannon pinion, hour hand, minute hand? Minute hand rotates at center speed; hour hand at center/12 — different rotations → separate groups. I'll make: centerGroup (center wheel, pinion, minute hand, minute_wheel) rotation = center; hourGroup (hour_wheel, cannon_pinion, hour hand) rotation = hour. Both at (x,z) of center.

Seconds hand on fourthGroup at y 3.95.

Now the timing: step(dt): t += dt. state() computes from t. Render loop: if !paused: step(min(delta, 1/30)); then applyAngles(state()).

reset(): t=0; also reset camera? No — just time and angles (angles derived from t anyway). Maybe also explode=0? Spec: "sets the time t to 0 and every angle to 0" — angles derived from t=0 are 0 except pallet (k=0 even → +0.2). Fine.

Now UI: 
- button#explodeBtn "Explode / Assemble (E)"
- button#pauseBtn "Pause (Space)"
- instructions div.
Style: minimal dark, monospace, top-left.

Keys: E → toggle explode animation; Space → toggle pause (preventDefault to avoid scroll).

BokehPass: `new BokehPass(scene, camera, { focus: 40, aperture: 0.0002, maxblur: 0.008 })`. Hmm BokehPass aperture units: in the shader, `factor = focus + viewZ; ... dofblur = clamp(factor * aperture, -maxblur, maxblur)`. viewZ is negative (in front), so factor = focus - dist. With dist ≈ 40, factor ≈ 0 at focus. aperture 0.0002 * factor(up to ~10) = 0.002 — subtle. maxblur 0.01. I'll set focus dynamically to camera.distanceTo(target) each frame? BokehPass has uniforms: bokeh_uniforms['focus'].value etc. I'll update in loop: focus = camera.position.distanceTo(controls.target). aperture 0.00015, maxblur 0.006. Also add a toggle? Keep always on; if perf issues, user can't toggle... add key B to toggle bokeh? Nice: "B" toggles DOF. I'll add.

Actually, wait: BokehPass renders scene itself (it's a full-screen pass with its own material using scene depth). It takes (scene, camera, params). Combined with RenderPass before it? The standard example: composer.addPass(renderPass); composer.addPass(bokehPass); — bokeh uses readBuffer? BokehPass ignores input and renders scene with custom material using tColor = readBuffer? Let me recall BokehPass implementation: it renders scene into renderTargetColor and depth into renderTargetDepth, then composites. Actually in three r160 BokehPass: `this.renderTargetDepth`, and in render() it renders scene to renderTargetColor... Hmm, I think BokehPass needs the scene rendered: it does `renderer.setRenderTarget(this.renderTargetColor); renderer.render(scene, camera)`? No wait. Let me recall the source:

```js
class BokehPass extends Pass {
  constructor(scene, camera, params) {
    ...
    this.scene = scene; this.camera = camera;
    const focus = params.focus ?? 1.0; ...
    this.materialBokeh = new ShaderMaterial({...});
    ...
    this.renderTargetColor = new WebGLRenderTarget(...);
    this.renderTargetDepth = ...
  }
  render(renderer, writeBuffer, readBuffer) {
    // Render scene into renderTargetColor
    ...
    // Render depth into renderTargetDepth using MeshDepthMaterial override
    ...
    // bokeh composite from renderTargetColor using depth
  }
}
```

Hmm, actually I believe BokehPass renders color+depth itself (it needs scene & camera in constructor). Yes — BokehPass constructor takes scene and camera and it renders the scene internally. So no RenderPass needed before it; but typical usage includes renderPass anyway (harmless? it would render twice). The example webgl_postprocessing_dof? uses... I don't remember exactly. To be safe: composer with RenderPass + BokehPass + OutputPass. BokehPass.render uses readBuffer? If it renders scene itself, the RenderPass output is ignored. Either way it works. I'll include RenderPass for safety (in case BokehPass uses readBuffer as tColor — actually if it uses readBuffer, then RenderPass needed!). Hmm. Let me think about r160 BokehPass source more carefully.

From three.js r160 examples/jsm/postprocessing/BokehPass.js:

```js
import { Pass, FullScreenQuad } from './Pass.js';
...
class BokehPass extends Pass {
  constructor( scene, camera, params ) {
    super();
    this.scene = scene;
    this.camera = camera;
    const focus = ( params.focus !== undefined ) ? params.focus : 1.0;
    const aperture = ( params.aperture !== undefined ) ? params.aperture : 0.025;
    const maxblur = ( params.maxblur !== undefined ) ? params.maxblur : 1.0;
    this.renderTargetDepth = new WebGLRenderTarget( 1, 1, { type: HalfFloatType } ); // maybe
    ...
    this.materialDepth = new MeshDepthMaterial();
    this.materialBokeh = new ShaderMaterial( { defines..., uniforms: bokeh uniforms, vertexShader, fragmentShader } );
    ...
  }
  render( renderer, writeBuffer, readBuffer ) {
    const scene = this.scene, camera = this.camera;
    // Render depth into texture
    scene.overrideMaterial = this.materialDepth;
    renderer.setRenderTarget( this.renderTargetDepth ); ... renderer.render(scene, camera); scene.overrideMaterial = null;
    // bokeh
    this.uniforms[ 'tColor' ].value = readBuffer.texture;  // ← I believe it uses readBuffer!
    ...
    renderer.setRenderTarget( this.renderToScreen ? null : readBuffer/writeBuffer );
    this.fsQuad.render( renderer );
  }
}
```

I'm fairly confident r160 BokehPass uses `readBuffer.texture` as tColor (it does NOT render color itself; the example uses RenderPass before it). Yes — in the official example webgl_postprocessing_... hmm. There's example "webgl_postprocessing_dof"? Not sure it exists. There is `webgl_postprocessing` examples using BokehPass? I recall BokehPass used with RenderPass. I'll include RenderPass. If BokehPass instead rendered color itself, double render is harmless anyway. 

Note: BokehPass renders depth with overrideMaterial MeshDepthMaterial — RGBADepthPacking? MeshDepthMaterial default depthPacking BasicDepthPacking; Bokeh shader unpacks? The BokehShader expects... whatever, it's the standard pass, trust it.

Also with composer, shadows & tone mapping: RenderPass renders with renderer.toneMapping? When rendering to render target, tone mapping IS applied in r152+? Actually tone mapping is applied only when rendering to screen (null target)? No... In three, `renderer.toneMapping` applies in the shader chunk `tonemapping_fragment` which is included when `renderer.toneMapping !== NoToneMapping` AND material.toneMapped — regardless of render target. Hmm, but there's logic: `_this.toneMapping` used when compiling; for render targets, the output color space conversion is skipped but tone mapping still applied. In practice with EffectComposer you add OutputPass which performs tone mapping + sRGB, and you should set renderer.toneMapping = NoToneMapping? No — OutputPass reads renderer.toneMapping settings and applies them in the pass. And RenderPass output should be linear (no tone mapping). But if materials apply tone mapping when rendering into RenderPass's target, you'd get double tonemap. The standard r160 example (webgl_postprocessing_unreal_bloom) sets renderer.toneMapping = ReinhardToneMapping and uses RenderPass+EffectComposer+bloom+OutputPass? Hmm, in that example they don't use OutputPass... 

Let me recall precisely: In three r152+, the recommended chain is: RenderPass → ...effects... → OutputPass. Tone mapping: when rendering to a render target, three does NOT apply tone mapping? Checking memory of WebGLPrograms: `toneMapping: material.toneMapped ? renderer.toneMapping : NoToneMapping` — hmm and there's `currentRenderTarget === null` condition? I recall: `const toneMapping = ( _currentRenderTarget === null ) ? _this.toneMapping : ( _currentRenderTarget.isXRRenderTarget === true ? _currentRenderTarget.texture.toneMapping : NoToneMapping )`? Something like that — yes! In WebGLRenderer, tone mapping is only applied when rendering to the canvas (null target) or XR render targets with texture tonemapping. When rendering to a regular render target, NoToneMapping is forced. That's why OutputPass exists. Great: so with EffectComposer, RenderPass renders linear into RT (no tonemap), OutputPass applies tone mapping + sRGB using renderer.toneMapping. So set renderer.toneMapping = ACESFilmicToneMapping and add OutputPass at end. 

BokehPass with HalfFloat RTs: fine.

One more consideration: BokehPass depth with overrideMaterial MeshDepthMaterial — jewels with transmission might be weird but ok.

Performance: geometry counts moderate; shadows 2048; fine.

Now textures via canvas:

Perlage: 512 canvas, fill mid-gray (#8a8d90), draw overlapping circles grid offset rows: each circle radial gradient from light center to darker edge, plus fine arc lines? Simple: for rows/cols, circle radius 30, gradient rgba(255,255,255,0.08) center to rgba(0,0,0,0.12) edge, with slight random rotation arcs. Also add concentric thin circles stroke for grain. Good enough.

Geneva stripes: 512 canvas: diagonal stripes: rotate context 30°, draw alternating vertical bands with linear gradient (light→dark→light) per band width ~64px, add subtle second set perpendicular? Classic cotes de Geneve: parallel striped bands with smooth gradients, alternating direction per sector. I'll do bands with gradient and slight noise.

Engraving: on bridge texture, draw text "UNITAS 6497" and "17 JEWELS" and "SWISS MADE" in dark gray, serif, centered. But bridge texture UV = shape coords; I need to know bounding box to map text position. I'll compute shape bbox and set texture.repeat = 1/(bbox size), offset accordingly, and draw text at canvas position corresponding to target local coords. Doable: canvas 1024x1024 maps to bbox; text at local (cx, cz) → u = (cx-minx)/(w). Draw accordingly.

Since bridge geometry is extruded with bevel, UVs of caps = shape coords; walls get different UVs (still x,y based? ExtrudeGeometry UV generator: generateSideWallUV uses... it uses vertex positions too). With material array [cap, side], only cap uses stripe texture; side uses polished — no texture issue.

Plate perlage: plate shape big rounded rect; UV = shape coords; set repeat 1/12, offset so pattern centered; perlage scale ~ circle radius 0.9mm → on 1024 canvas covering 12mm → circle ~ 77px. OK.

Now, screws: heat-blued with slotted heads: cylinder (r 0.45, h 0.3) + slot: small dark box (0.7 x 0.1 x 0.08) on top embedded. Or draw slot via texture — geometry easier: add thin box slightly above head top, color dark. Screw head slightly domed: use cylinder + torus? Keep cylinder + slot box. Names screw_1..screw_5.

Also add "ruby" pallets: pallet jewels are the red jewels 8,9 — small boxes r 0.18.

Now let me also handle "hands" aesthetics: minute hand: tapered shape (Shape: long triangle-ish with counterweight), extruded thin (0.15), polished steel/gilt? Real: blued or gilt hands. I'll make hands blued steel? On 6497, hands are... the 6497 has polished steel/gilt hands? Use blued for elegance. Actually keep hands steel polished with blued screws... I'll make hands blued steel (matches screws) — pretty. Hour hand shorter. Seconds hand: thin needle, blued.

Now labels via sprites: function makeLabel(text): canvas 256x64, font bold 28px monospace, white text with dark outline; texture; SpriteMaterial depthTest false; sprite.scale.set(4, 1, 1); position above part. Add to scene (not to parts). renderOrder 999.

Now the code. Let me be careful with TypeScript strict: no unused vars? tsc strict doesn't flag unused by default (noUnusedLocals off unless specified). "compile with tsc --strict with zero errors" — strict only. Still write clean.

Let me write out the whole thing mentally, then produce final.

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
```

State:

```ts
const S = {
  renderer: null as THREE.WebGLRenderer | null,
  scene: null as THREE.Scene | null,
  camera: null as THREE.PerspectiveCamera | null,
  controls: null as OrbitControls | null,
  composer: null as EffectComposer | null,
  bokeh: null as BokehPass | null,
  mats: null as Record<string, THREE.Material> | null,
  watch: null as any,
  parts: [] as THREE.Object3D[],
  labels: [] as THREE.Sprite[],
  exploded: 0,
  explodeTarget: 0,
  exploding: false,
  paused: false,
  dof: true,
  clock: new THREE.Clock(),
  center: new THREE.Vector3(1, 2, -0.5),
};
```

Gear spec & positions:

```ts
const MOD = 0.1;
const TEETH = { barrel: 72, center: 80, third: 75, fourth: 80, escape: 15 };
const PINION = { center: 12, third: 10, fourth: 10, escape: 8 };
const R = (t: number) => MOD * t / 2;
const POS: Record<string, {x:number,z:number}> = {
  barrel: { x: -5, z: 0 },
  center: { x: -5, z: -4.2 },
  third: { x: -0.5, z: -4.2 },
  fourth: { x: -0.5, z: 0.05 },
  escape: { x: 3.9, z: 0.05 },
};
const PALLET = { x: 5.6, z: 0.05 };
const BALANCE = { x: 7.9, z: 0.05 };
```

Heights:

```ts
const Y = { barrelWheel: 1.9, centerPinion: 1.9, centerWheel: 2.5, thirdPinion: 2.5, thirdWheel: 3.1, fourthPinion: 3.1, fourthWheel: 3.7, escapePinion: 3.7, escapeWheel: 4.3, pallet: 4.3, balance: 5.0, ... }
```

Wait, need to recheck collisions with minute wheel & hour wheel under center wheel: center wheel at 2.5 (thickness 1.0 → 2.0..3.0); center pinion at 1.9 (r 0.6, thickness 0.8 → 1.5..2.3)?? Pinion and wheel on same arbor at different heights: pinion 1.9, wheel 2.5 — but barrel wheel plane is 1.9 and center pinion meshes with barrel → center pinion must be at 1.9 ✓. Center wheel at 2.5 meshes third pinion → third pinion at 2.5 ✓. Third wheel 3.1, fourth pinion 3.1 ✓. Fourth wheel 3.7, escape pinion 3.7 ✓. Escape wheel 4.3 = pallet plane ✓. Balance 5.0.

Minute wheel & hour wheel under center: minute wheel at y=1.3 (thickness 0.5: 1.05..1.55); center pinion bottom at 1.5 — overlap 1.5..1.55 in y; plan overlap? minute wheel r 3.0 at (-5,-4.2); center pinion r 0.6 at same center — the pinion is INSIDE minute wheel radius → they'd collide in plan and y! The center arbor has pinion at 1.9 (1.5..2.3) and minute wheel at 1.3 (1.05..1.55): no y overlap (1.55 < 1.5? 1.55 > 1.5 — overlap 1.5..1.55). Tighten: minute wheel y=1.25, thickness 0.4 → 1.05..1.45; pinion bottom 1.5 ✓ gap 0.05. OK. But also barrel wheel at 1.9 (1.35..2.45) plan-overlaps minute wheel (r 3.0 + barrel r 3.6, dist 4.2 < 6.6) and y-overlap (1.35..1.45)! Barrel bottom 1.35 vs minute wheel top 1.45 → 0.1 collision. Fix: raise barrel: barrel wheel y=2.1 (1.55..2.65)? Then center pinion must be at 2.1 too (mesh) → center wheel 2.7, third pinion 2.7, third wheel 3.3, fourth pinion 3.3, fourth wheel 3.9, escape pinion 3.9, escape wheel 4.5, pallet 4.5, balance 5.2, cock ~5.9. And minute wheel at 1.25 (1.05..1.45) vs barrel bottom 1.55 ✓ gap. Hour wheel at 1.3? hour wheel r 2.0 vs barrel plan: dist 4.2, 2.0+3.6=5.6 > 4.2 → plan overlap! y: hour wheel 1.3±0.25=1.05..1.55 vs barrel 1.55..2.65 → touching at 1.55 exactly. Move hour wheel to y=1.2 (0.95..1.45) ✓ gap 0.1. Cannon pinion at 1.2 on hour arbor meshing minute wheel? Wait — I decided minute wheel meshes cannon pinion. Minute wheel (on center arbor) at 1.25 meshes cannon pinion (on hour arbor) at 1.25?? Then hour wheel at 1.2 too — cannon pinion and hour wheel coaxial on hour arbor: put cannon pinion at 1.25 (meshing minute wheel) and hour wheel at 1.2? They'd overlap in y (0.95..1.45 vs 1.05..1.45) — they're coaxial, so they must be stacked: hour wheel below cannon pinion: hour wheel y=1.0 (0.75..1.25), cannon pinion y=1.45 (1.2..1.7)?? cannon pinion must be at minute wheel plane 1.25 to mesh. Ugh.

Simplify: minute wheel at y=1.5 (1.3..1.7)?? barrel bottom 1.55 — plan overlap minute wheel/barrel: 1.3..1.7 vs 1.55..2.65 overlap. Hmm.

Rethink: make barrel smaller vertically: barrel wheel thickness 0.9: at y=2.1 → 1.65..2.55. Minute wheel at 1.25 (1.0..1.5) ✓ gap 0.15. Cannon pinion on hour arbor at 1.25 (same plane as minute wheel) ✓ mesh. Hour wheel on hour arbor below cannon pinion: y=0.85 (0.6..1.1) — but plate top at 0, ok. Hour wheel r 2.0 at (-5,-4.2): plan vs barrel: overlap but y: 0.6..1.1 vs barrel 1.65.. ✓ no overlap. Hour wheel vs minute wheel: coaxial? NO — hour wheel is on the HOUR arbor which is coaxial with center arbor (same axis). Minute wheel on center arbor at 1.25 r 3.0; hour wheel on hour arbor at 0.85 r 2.0 — same axis, different heights ✓ fine. Hour hand on hour arbor at top y≈4.6; minute hand on center arbor at 4.9.

But wait: cannon pinion at 1.25 on hour arbor — the hour arbor passes through center arbor (coaxial, center arbor r ~0.3, hour arbor r ~0.18) — visually fine (concentric).

Also hour wheel r 2.0 at y 0.85: plan vs center pinion (r 0.6 at 1.5..2.3)? y no overlap ✓. vs plate jewels fine.

Now cannon pinion 3 leaves r 0.15; minute wheel 36 teeth r 1.8? 36/3 = 12 ✓. Minute wheel r = 0.1*36/2 = 1.8. Cannon pinion r 0.15, mesh distance = 1.8+0.15 = 1.95 from center axis. Hour wheel r 2.2 on same arbor — cannon pinion at radius 0 from axis... wait cannon pinion is ON the hour arbor (coaxial with center), and minute wheel is ON the center arbor (coaxial). Two coaxial-at-same-axis gears meshing?? If both are on the SAME axis, they can't mesh (distance 0 ≠ 1.95). 

I confused myself. The motion works: minute wheel is coaxial with the CENTER arbor; it drives a PINION on the HOUR arbor — but the hour arbor is coaxial with the center arbor in the motion works?? No! In real watches, the hour wheel is NOT coaxial with the center wheel. The motion works: the center arbor extends; a pinion on the center arbor (or the center wheel itself) drives the minute wheel... hmm. Actually: the cannon pinion is coaxial with the center pinion?? Let me think again: In a watch, the hour hand is coaxial with the minute hand (both on the center axis, hour hand under minute hand). The motion works converts: the minute wheel is on the CENTER arbor (coaxial), and it meshes a pinion on the CANNON pinion arbor; the cannon pinion is fixed to the HOUR wheel; the hour wheel arbor passes through the center arbor (the cannon pinion has a friction fit on the hour arbor, which is fixed to the plate... no, the hour arbor is fixed to the plate? The cannon pinion rotates on the hour arbor which is fixed... hmm, actually the hour wheel arbor is fixed to the movement (the cannon pinion slides/flexes on it). The hour wheel is fixed to... no wait, the hour wheel IS on the hour arbor which is fixed to the plate via the cannon pinion bearing; the cannon pinion (on the center arbor? no...).

OK here's the actual mechanism: The center arbor carries: center wheel (driving train) + minute wheel (coaxial, at the bottom). The minute wheel meshes with a pinion that is fixed to the HOUR WHEEL. The hour wheel is attached to... the hour wheel's arbor is the CANNON PINION which is fixed to the plate at one end (bearing in the plate) and carries the hour wheel; the cannon pinion has a loose/friction fit... no — the cannon pinion is permanently attached to the hour wheel and BOTH are fixed to the plate?? Then hour hand wouldn't rotate.

Real: The hour hand arbor = cannon pinion. The cannon pinion is fixed to the hour wheel. The cannon pinion rotates freely on a fixed arbor? No — the cannon pinion IS the hour arbor; it's held by a jewel in the plate (lower pivot) and it's a friction fit with the hour wheel? The hour wheel is fixed to the cannon pinion? No — the hour wheel rotates at 1/12; the cannon pinion is on the center arbor... 

Let me just recall a picture: The motion works consists of: cannon pinion (small pinion with a flattened/round arbor), hour wheel (large wheel with teeth on its edge? no, the hour wheel has a slot), minute wheel (coaxial with center arbor, large). The minute wheel meshes with a pinion on the hour wheel's arbor... The cannon pinion is attached to the minute... 

Actual: cannon pinion is fixed to the HOUR WHEEL. This assembly (cannon pinion + hour wheel) is placed on a fixed arbor? No... The cannon pinion fits onto a FIXED arbor (the "hour arbor" that is part of the plate, held by the plate jewel). The cannon pinion is a friction fit on this fixed arbor? No — the cannon pinion is what the hour hand sits on; the hour hand is fixed to the cannon pinion. The cannon pinion meshes... 

Ugh. Let me look at it functionally: minute hand turns once/hour; hour hand 1 turn/12h; coaxial. Gear reduction 12:1 between them. The minute wheel (on center arbor, i.e., turns at 1/hour) meshes a pinion → that pinion is on an arbor that turns at 12/hour... no wait, we need 1/12. Minute wheel (1 rev/hr) → meshes pinion with ratio 12:1 → wheel turning 1 rev/12hr = hour wheel. The hour wheel carries the hour hand; it's coaxial with the center arbor. The cannon pinion is the part that transmits from the motion works to the hour hand: the cannon pinion is fixed to the hour hand arbor (which is fixed to... the hour wheel?). 

The standard description: "The cannon pinion is attached to the hour wheel and turns on a fixed arbor (the cannon pinion arbor is fixed to the plate). The minute wheel, mounted on the center arbor, meshes with a pinion fixed to the hour wheel." Hmm, that doesn't sound right either because then the hour wheel would be fixed...

Actual mechanism (I'm now fairly sure): The hour wheel is fixed to the plate via a lower bearing (its arbor is the "hour wheel arbor", fixed). The cannon pinion is a loose fit on this fixed arbor?? No — the cannon pinion is fixed to the hour hand and sits on the fixed hour arbor; the minute wheel on the center arbor meshes with a pinion on the... 

You know what, it doesn't matter for the visual model. The spec says: "the cannon pinion, minute wheel and hour wheel (the motion works, 12:1) drive the hour hand" and hour(t) = minute(t)/12. I'll implement visually: minute_wheel (coaxial on center arbor, below center wheel) meshes cannon_pinion; cannon_pinion is on the hour_wheel arbor; hour_wheel is coaxial with... to be physically consistent, the hour wheel must be on the SAME arbor as the cannon pinion, and that arbor must be parallel-but-offset?