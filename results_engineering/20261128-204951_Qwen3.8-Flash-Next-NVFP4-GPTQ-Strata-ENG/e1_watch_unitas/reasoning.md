We need build a single TypeScript file for browser, import three as 'three', addons from 'three/addons/...'. Must compile with tsc --strict zero errors. Need implement detailed mechanical watch simulation. Need think through geometry, materials, textures procedural, timing, parts naming, explode, UI labels, orbit controls, depth of field maybe BokehPass. Need avoid external assets. Need ensure strict TS compiles: import types from three/addons/controls/OrbitControls.d.ts maybe. Need code only ts block.

Need design implementation in TS. We need produce one file.

Key requirements:
- renderer appended to document.body.
- size resize.
- animation loop delta/elapsed, step(min(delta,1/30)) when not paused. After first frame __ready true.
- expose scene, camera, renderer.
- window.__watch.parts array of Object3D with unique non-empty names, at least 40 separate meshes, named specific parts. Could be Mesh objects. userData for train wheels: teeth, pinion, radius, pinionRadius.
- materials with env map, RoomEnvironment + PMREM. ACES, shadows.
- procedural finishes via canvas textures: Geneva stripes, perlage, bevels? engraved text canvas.
- metal parts, red jewels, chatons.
- camera close from above front, orbit. labels canvas or DOM. Maybe create sprite labels with canvas textures.
- timing exact: k=floor(5t), tau=k/5, formulas. balance sin continuous; train steps at k. pallet flips at beat. Escape wheel negative half tooth.
- explode: parts moved away along own direction, separated. explode(0) assembled distances wheel.radius + next.pinionRadius. explode(f) applies at once. E key and button animate. Need maybe keep parts positions in userData.basePosition and explodeDirection.

Need ensure geometry and meshing distances with module 0.1? Use module 0.1mm? Wait 1 unit=1mm; radius=module*teeth/2; module 0.1 => center 80 radius 4 mm, third pinion 10 radius 0.5 mm, distance 4.5 mm. This movement would be tiny ~ 10 mm diameter, but OK. But teeth count and pitch radius module. Module 0.1 gives small teeth maybe hard to see? Use module maybe 0.2? But requirement says e.g. 0.1 mm. Could choose module 0.12? "Use one tooth size (module) per mesh, e.g. 0.1 mm" likely can use 0.1. To frame close, camera scale small units. Need avoid too small causing shadow/clip near? Use scene scale? We can build in mm with module 0.2 to have visible geometry and use camera units mm; movement ~20 mm. But distances must be radius+pinion radius. If choose module=0.25: center 80 radius=10 mm, third pinion=2.5 mm etc. total movement maybe 45 mm, still OK. But module must be one per mesh maybe global module=0.2 or 0.25. For realistic 6497 36mm? Module 0.2 center radius 8, total ~36. Good. But wheel teeth pitch radius 0.2*80/2=8 mm, okay. Escape 15 radius 1.5, pinion 8 radius 0.8, fourth 80 radius 8, escape pinion distance 8.8. That's small but OK. Could use module 0.3? Real watch module maybe 0.15. We'll choose 0.22? Requirement example module 0.1. But says e.g.; likely okay. Need ensure tooth geometry visible: teeth height module maybe. We can set tooth size based on module; module 0.25 gives center radius 10mm, total maybe 45mm. Good. Need distances: center-third = center.radius + third.pinionRadius? Wait each wheel drives next pinion: center wheel meshes with third pinion => distance centerWheel.radius + thirdWheel.pinionRadius. Third wheel meshes with fourth pinion. Fourth wheel meshes with escape pinion. Barrel meshes with center pinion => barrel radius + center.pinionRadius. So placement accordingly.

Gear ratios: center 80/pinion12, third 75/10, fourth 80/10, escape 15/8, barrel 72. (center.third ratio 80/10=8; third/fourth 75/10=7.5; product 60. fourth/escape 80/8=10). center.pinion 12, barrel 72 => 6, barrel turns 6 hours? requirement 4-10.

Need gear geometry: extruded THREE.Shape with teeth. Need create involute? simplified involute teeth. Use pitch radius. Tooth count. Shape: outer radius = pitch + addendum (maybe module*0.9), root = pitch - dedendum. Use polar coordinates. For a gear with teeth, can approximate with polygon alternating root/outer with trapezoidal teeth. Ensure teeth count, pitch radius. Use ShapeGeometry? Need extruded mesh for thickness. Build Shape path around gear. Simpler: for i in teeth, define angles with tooth width. We can generate points along root circle, then tooth sides and tip. Maybe robust. Need extrude with bevel? Use ExtrudeGeometry with depth thickness, bevelEnabled maybe false or small.

Pinions: gear with small teeth count leaves. Use same gear shape but maybe pointed teeth. Could use gearGeometry with pinion leaves.

Gear meshing phase: if wheels mesh, teeth need not perfectly interleave for simulation? It will visually mesh. Need rotations signs. Placement and initial angular phase can make teeth appear mesh at t=0. Since rotations use state formulas. Need account for tooth pitch and positions. At t=0 angles all 0. Mesh line from gear1 to gear2. Gear1 rotates clockwise? sign: meshing opposite. Our formulas: fourth positive, third negative, center positive? Let's define y rotations: center positive (CCW from +y?), third negative, fourth positive, escape negative. Good.

Initial phase to mesh: For gear1 driving gear2, pitch circles tangent. At contact point along vector from gear1 to gear2. Need tooth centers/valleys alternate. Gear tooth angular pitch = 2π/N. To avoid overlap, set phase offsets. A simple formula: tooth profile symmetric around angles θ_i = phase + i*2π/N (tooth center). Mesh point direction φ from gear1 to gear2. If gear1 has tooth center at contact at t=0: phase1 = φ12 (mod tooth pitch). Gear2 should have gap center (tooth space) at contact direction φ21=φ12+π. If gear2 tooth centers phase2, gap centers phase2 + half pitch. Set phase2 + halfPitch2 ≡ φ21 mod tooth pitch2 => phase2 = φ21 - π/N2. Also rotations relative: after small rotation δ1, gear2 rotates -δ1*(r1/r2) = -δ1*(N1/N2). To maintain meshing, need relation between phase and angular displacement: gear2 angle = -(N1/N2)*(gear1 angle + maybe offset?) + phase offset? We can set object rotations = baseAngle + state. Need add phase offset to geometry (not rotation) so meshing at state angles. Use mesh.geometry rotation? Could rotate mesh itself by phase? Better: build gear geometry with tooth centers at angle 0. Then object.rotation.y = stateAngle + phaseOffset? But then relation? If object rotation y includes phase, meshing condition at all times can be satisfied by choosing phase offsets based on geometry and angular relation. Need derive.

Let gear A angle α_A = phaseA + s_A*state (s sign? rotation.y). Gear B angle α_B = phaseB + s_B*state. Need when contact direction: A tooth/gap and B gap/tooth interlock. The state angle increments satisfy α_B = - (N_A/N_B) α_A plus maybe constant? From formulas. Suppose α_A = state * N? Not. Actually gears physically have relation α_B = - (N_A/N_B) α_A + constant if same origin reference. Our state formulas produce that relation (up to phase). Let's check: α_third = -α_fourth * fourth.pinion/third.teeth? Wait fourth drives third? Going train: center -> third -> fourth. fourth wheel 1/min, third rotates negative relative fourth by fourth.pinion/third.teeth: α_third = -α_fourth * fourth.pinion / third.teeth. Thus α_fourth = -α_third * third.teeth / fourth.pinion. So relation for third-driving-fourth: α_fourth = - (third.teeth/fourth.pinion)*α_third. Good. For mesh gear A wheel, gear B pinion: α_B = - (N_A/N_B)*α_A + constant. At t=0 all state=0; constant = phaseB + (N_A/N_B)*phaseA? For tooth mesh constant.

Can set phaseA=0, phaseB to match gap at contact. For gear A tooth center at contact at state=0: phaseA = φ_AB. Gear B phase = φ_BA - π/N_B (gap center). Then α_B_state0 = phaseB. Need relation with phaseA? Physical relation: α_B = -(N_A/N_B)*α_A + phaseB + (N_A/N_B)*phaseA if using state zero at zero. At t small, α_A=state*s_A; α_B=state*s_B + phaseB? Since formulas use phases not included. Need include gear object rotations with phase. If we set mesh.rotation.y = phase + state. Then actual relation actualB = phaseB + stateB, actualA = phaseA+stateA. Need stateB = -(N_A/N_B)*stateA + C where C chosen for phases and meshing. We can choose phases from contact and also adjust state formulas? State formulas fixed. We can add a constant phase offset in object rotations so actual relation satisfies meshing: objectA = stateA + phaseA, objectB = stateB + phaseB. Need condition: objectB = -(N_A/N_B)*objectA + const? At all t if stateB=-(N_A/N_B)*stateA (with no constant) then objectB + const? = stateB+phaseB = -(N_A/N_B)(stateA+phaseA) + [phaseB - (N_A/N_B)*phaseA]? Hmm physical relation should be objectB = -k objectA + constant. With state formulas stateB = -k stateA + C? In our formulas, third = - fourth*pinion/third; fourth=2π tau/60. So stateThird = -k*stateFourth exactly C=0 if stateFourth = 0 at t=0. So no constant in state formulas. But object phases add constants: objectThird = stateThird + phaseThird, objectFourth=stateFourth+phaseFourth. Then physical relation becomes objectThird + k*objectFourth = phaseThird + k*phaseFourth. Constant determined by mesh geometry. That's okay; teeth can mesh if this constant appropriate. We need choose phases so tooth engagement works. Could derive constant needed. Let gear A (third wheel) drives B (fourth pinion). Pitch line angle φ from A to B. Contact at direction φ from A. If gear A tooth center angle θ_A relative to x-axis? At contact direction φ, if A has tooth center at φ then θ_A ≡ φ mod pitch_A. A object angle α_A. Gear A tooth centers at α_A + i*pitch_A? If geometry tooth center at 0 rotated by α_A. Need α_A ≡ φ (mod pitch_A) for tooth at contact. For B, contact direction from B is φ+π. Need B gap center at φ+π: α_B + (j+0.5)*pitch_B ≡ φ+π. Equivalent α_B ≡ φ+π - 0.5*pitch_B mod pitch_B.

At any time, for correct meshing, α_A and α_B satisfy α_A ≡ φ - (N_B/N_A?)? Actually if gear A tooth center at φ at t0, as A rotates δ_A, the tooth moves away; meshing requires B rotate -δ_A*N_A/N_B (pitch distance equal: r_A δ_A = - r_B δ_B). If at t0 contact tooth/gap, then at later α_A = φ+δ_A, α_B = (φ+π-0.5pB) - (N_A/N_B) δ_A. Thus physical relation: α_B = -k α_A + C where k=N_A/N_B, C = φ+π-0.5pB + k φ = π -0.5pB + φ(1+k). So constant not zero. Our state object constant phase sum must equal C. Since stateThird+ k*stateFourth = 0. Need phaseThird + k*phaseFourth = C. Choose phaseThird and phaseFourth satisfying and also maybe aesthetics. We can set phaseFourth=φ+π-0.5pB, phaseThird=φ. Then phaseThird + k phaseFourth = φ + k(φ+π-0.5pB) = C. Good! So set each gear phase to put a tooth center on driving gear at contact, and gap on driven pinion at opposite. That works for state relation.

For mesh center wheel -> third pinion: A=center wheel (teeth=80), B=third pinion (leaves=10), k=N_A/N_B=8. stateFourth? center drives third: α_third = -α_center * center.teeth / third.pinion? But given third(t) = -fourth* fourth.pinion/third.teeth; center(t) =? Actually center=60*fourth? center 1/hour, fourth 1/min => center = fourth/60? Wait fourth one turn per minute, center one turn per hour => center = fourth/60. Given formula center(t)=2π tau/3600, fourth=2π tau/60, center=fourth/60. For center->third: third = - fourth* fourth.pinion/third.teeth = - (60 center)*10/75 = -8 center. Since center.teeth/third.pinion=80/10? No 80/10=8. Good. stateThird = -8 stateCenter. Good.

For third -> fourth: A=third wheel (75), B=fourth pinion (10), k=7.5, stateFourth = 7.5? Actually stateThird = - fourth*10/75 => stateFourth = -7.5 stateThird. k=75/10=7.5; stateFourth = -k stateThird. Good.
Fourth->escape: A=fourth wheel (80), B=escape pinion (8), k=10, stateEscape? formula escape=-k*2π/30. fourth=2π tau/60; stateEscape? Need relation stateEscape = -10 * stateFourth? stateFourth=2π tau/60. But tau discrete. stateEscape=-kBeats*2π/30. Since tau=kBeats/5, -10*stateFourth = -10*2π*(k/5)/60=-10*2πk/300=-2πk/30 yes. Good.
Barrel -> center: A=barrel (72), B=center pinion (12), k=6, stateCenter? stateBarrel=-center*center.pinion/barrel.teeth = -center*12/72=-center/6. stateCenter = -6 stateBarrel. Good.

So for each mesh, set mesh rotations = stateAngle + phase. But the state formula angles are rotations. For gear mesh constant, need phase as described.

But note the pinion is a separate mesh on same axis as wheel, so object axis rotation must be wheel angle plus maybe phase. Pinion geometry may have teeth center at 0. For mesh A wheel to B pinion, driven pinion B needs phase gap as above. The wheel B (not pinion) can have its own phase maybe zero or based on aesthetics; its axis rotation = same axis angle (state of B wheel). For mesh B wheel to C pinion, B wheel phase must be tooth center at contact direction. Thus each wheel object has two roles: as driven pinion in previous mesh and as driving wheel in next mesh. It may not be possible for wheel geometry to simultaneously satisfy both? We can set wheel geometry tooth phase independent from pinion geometry, because wheel and pinion are separate meshes on same axis but can have relative angular offset fixed. In object hierarchy, if axis group rotates by state, wheel mesh geometry can have internal rotation offset, pinion mesh another internal offset. We can implement each axis as THREE.Group rotation.y=stateAngle + axisPhase? Or set mesh geometry rotation? Easier: For each wheel group, rotation.y = stateAngle. Wheel mesh added with rotation.y = wheelPhaseOffset (relative to group). Pinion mesh with pinionPhaseOffset. For driven pinion at previous mesh: need pinion phase = drivenGap based on state relation. For driving wheel at next mesh: need wheel phase = drivingTooth based on state relation. But if group rotation = stateAngle exactly, mesh internal offsets can satisfy both. Need ensure state relation has zero constant (yes). For gear A driving B: actual angle = groupState + meshOffset. Need actualA = stateA + offA = φ mod pitch; actualB = stateB + offB = φ+π-0.5pB at t=0. Since stateA=0 stateB=0. Good. At later relation stateB=-k stateA. Need actualB = -k actualA + C? C derived with off. It will hold if offB = φ+π-0.5pB + k? Wait derived earlier with phases actual at zero. General if actualA = stateA+offA, actualB = stateB+offB. With stateB=-k stateA. Then actualB = -k stateA + offB. To equal -k actualA + C = -k(stateA+offA)+C = -k stateA -k offA + C, set C=offB+k offA. At zero, offA=φ, offB=φ+π-0.5pB. Then relation works for tooth meshing for all state. Good.

So for each mesh pair: choose contact direction φ from A to B. Set driving wheel (A) internal offset φ mod tooth pitch? Any tooth center at φ: φ modulo pitchA. If φ = π/2 etc. Use offA = φ (no need modulo? rotation okay). Set driven pinion internal offset φ+π - 0.5*pitchB. For pinion with tooth count N_B, pitchB=2π/N_B. This makes gap center at contact. But what if pinion tooth count and driven gear? Good.

For wheel B's own wheel part as driving wheel next: its wheel mesh offset should be contact direction to next pinion. Its pinion offset may be from previous driven; independent.

Need also meshing with barrel? Barrel wheel drives center pinion. Barrel object (mainspring_barrel) maybe wheel; center pinion driven. Barrel wheel phase = φ barrel->center. center pinion offset = driven gap. The center wheel driving third pinion offset = φ center->third. The third wheel driving fourth pinion offset = φ third->fourth. fourth wheel driving escape pinion offset = φ fourth->escape. But what about center wheel as driven pinion from barrel and as driving wheel: center pinion offset and center wheel offset can differ; they rotate together (same group) with fixed relative offset. Good.

Need define axis groups with rotations from state. For center axis includes center wheel mesh offset and center pinion mesh offset. But state formulas give center wheel rotation? For center axis, the group rotates by center(t). Its center pinion rotates center(t) too. Good.
Third axis group rotates by third(t). Third pinion offset (driven from center) and third wheel offset (drives fourth) independent.
Fourth axis group rotates by fourth(t). Fourth pinion driven, fourth wheel drives escape.
Escape axis group rotates by escape(t). Escape wheel maybe mesh itself? Escape pinion? Requirement says escape_wheel and their pinions. Escape wheel maybe has pinion? In real escapement escape wheel is one piece with teeth and maybe pinion? But requirement includes escape wheel 15/pinion 8. There should be escape pinion meshed by fourth wheel, and escape wheel teeth? Actually escape wheel itself has teeth engaging pallet, not pinion? But requirement: "fourth.teeth / escape.pinion = 10, escape wheel 15 teeth" and "their pinions". Could make escape axis with escape_pinion (8 leaves) meshed by fourth wheel and escape_wheel (15 club teeth) same axis. Both rotate escape(t). The pallet interacts with escape_wheel. Need userData for escape_wheel teeth 15 pinion 8 radius/pinionRadius.

Placement axes: Need compute coordinates.
Let's set module = 0.22? Maybe 0.25. For movement size ~40 mm. Need choose layout physically plausible. Need avoid overlaps except meshes. Use coordinates for axes: barrel somewhere left/back, center near center? Real 6497 layout? We can arrange in a chain. Since each distance determined by radii, but direction can vary to avoid overlaps. Need all meshes placed in x-z. y layers different for plates, wheels, bridges. Movement lies x-z, axes y. Top view looking down -y? Camera above. We'll use x right, z front? Movement plane y=0. Wheel axis vertical y.

Need coordinates:
- Barrel (mainspring barrel) at maybe (-8, 0). radius barrel=0.25*72/2=9 mm. center radius=10 mm, center pinion radius=0.25*12/2=1.5. Barrel->center distance = barrel.radius + center.pinionRadius = 10.5. Choose barrel left of center: center at (0,0,0)? barrel at (-10.5,0,0). Good.
- center axis (0,0). center wheel radius 10. third pinion radius=0.25*10/2=1.25. center->third distance = 10+1.25=11.25. choose third at angle? Maybe at (0,11.25) or (11.25,0). But third wheel radius 9.375, could overlap barrel if placed left? Choose third at angle -? Let's map real: fourth near center, escape, balance. Let's design:
center at (0,0).
third at (11.25,0) (right).
third radius 9.375; fourth pinion radius=0.25*10/2=1.25. distance=10.625. choose fourth at angle? If third at right, fourth could be further right or down. Need fourth radius=10. distance from center 11.25. fourth radius 10 would overlap center if fourth too close. If fourth at (21.875,0), center distance 21.875 >20 okay. But train chain all right, large. Then escape pinion radius=0.25*8/2=1.0, fourth radius 10 => distance 11.0. choose escape near down? If fourth at (21.875,0), escape could be at angle down from fourth. Need balance near escape. Could be okay. But total large 40mm.
Maybe choose directions to compact: center->third up, third->fourth right/down, fourth->escape down. Need avoid overlaps between large wheels and barrel. Let's compute with module 0.25.
center 10, barrel 9, third 9.375, fourth 10, escape 1.875, balance radius maybe 6.
If center at (0,0), barrel at (-10.5,0). Third at angle 60? distance 11.25: (5.625,9.74). Third radius 9.375; distance to barrel center = sqrt((-16.125)^2+9.74^2)=18.8; sum radii 18.375 slight overlap. Choose third angle 30: (9.74,5.625) distance to barrel 21.0 >18.4. fourth from third distance 10.625 choose angle maybe -30? (18.9,5.625) or (12.7,2.1). Need avoid center: fourth distance from center >20? If fourth at angle -30 from third (third + (9.2, -5.3) = (18.9,0.3)) center distance 18.9 <20 -> overlap center radius 10 + fourth radius10 =>20. Need >20. Choose fourth angle from third -10: x+10.47 y-1.84 -> (20.2,3.8), dist 20.6 good. But maybe overlap? Good.
escape from fourth distance 11.0 choose angle -90 => (20.2, -7.2), escape radius 1.875 no issue.
balance near escape. Need pallet fork between fourth? Actually pallet pivot distance from escape determined by pallet geometry. Place pallet pivot maybe angle from escape; balance pivot near pallet. We can position manually.
Maybe choose simpler layout along curve:
center at (0,0)
barrel at (-10.5,0)
third at (11.25*cos(20°), 11.25*sin(20°)) = (10.57,3.84). Distance to barrel = sqrt(21.07^2+3.84^2)=21.4 >18.4.
fourth from third: distance 10.625 direction  -20? (10.57+10.0, 3.84-3.63)=(20.57,0.21). Dist center=20.57>20 ok (barely). Maybe choose direction -30: (19.75,-1.47), dist=19.8 <20 (overlap by 0.2). Direction 0: (21.20,3.84), dist=21.55. Then fourth x far. escape from fourth direction -120? distance 11: (21.2-5.5,3.84-9.53)=(15.7,-5.69). Good. Balance around escape.
Could place fourth at (20.0,3.0) approx? Need exact distance from third =10.625. Let's compute manually? In code compute using vectors. We can define axis positions with exact distances by specifying angle constants.

Need movement coordinates exact for explode direction and meshing. We can create axes array with positions.
Let's use module=0.25, thickness maybe 0.5? Plates y? Need scale.
Positions:
const center = new THREE.Vector3(0,0,0);
const barrel = new THREE.Vector3(-barrel.radius - center.pinionRadius, 0, 0); // (-10.5,0)
For center->third: angle 0.35 rad (20°). third = center + dir(angle)*dist1 (dist1=center.radius+third.pinionRadius=11.25)
For third->fourth: angle maybe -0.15 rad? Need center distance > center.radius+fourth.radius (20). Let's choose fourth = third + dir(angle -0.1)*dist2 where dist2=third.radius+fourth.pinionRadius=10.625. With third angle 0.35, fourth angle 0.25: x=11.25cos20=10.57, y? z 3.84. plus 10.625cos0.25=10.29, z 2.63 => (20.86,6.47). dist center=21.84. Good. Use z instead of y; positions (x,z). Let's denote x,z.
fourth->escape: choose angle -1.6 rad? dist3=fourth.radius+escape.pinionRadius=11.0. escape = fourth + dir(angle -? ). Need escape not too far. Choose angle = -1.8 from +x: x=20.86+11cos(-1.8)=20.86-2.57=18.29, z=6.47+11sin(-1.8)=6.47-10.69=-4.22. Good.
Maybe balance and pallet near escape. Need define pallet pivot and balance pivot manually. The pallet fork pivots between escape wheel and balance. Escape wheel at (18.29,-4.22). Pallet pivot maybe at angle? In escapement, pallet pivot located near escape, fork arms to pallet stones, impulse pin at balance. We can make pallet fork as shape with pivot center; place pivot at distance from escape maybe 5.5 mm? Need not exact but plausible. Balance wheel near pallet tail. Let's choose balance axis at escape + vector? Need balance radius maybe 6.5. We want balance not collide with fourth. Escape near (18.3,-4.2). Choose balance at (23.8, 4.5)? distance to fourth (20.9,6.5)=sqrt(2.9^2+-2^2)=3.5 -> balance radius too large. Need far. Maybe choose balance below/away: balance = (24.5,-10.5) distance to escape ~6.9. pallet pivot between: (21.5,-7.5). But then large movement extends z negative. Okay. But balance cock above.
Maybe real 6497 balance at 6 o'clock. We can orient movement such that balance opposite barrel? Let's design a more compact and realistic layout:
- Barrel at bottom left, center top, third/fourth/escape/balance forming arc.
Maybe coordinate layout easier: center at (0,0); third at angle 90 (0,11.25); fourth at angle 0 from third (10.625,11.25); escape from fourth at angle -60 (15.53,1.73); balance from escape at angle -90 maybe (15.53,-4.7). Pallet between. This chain extends right/up. Barrel at (-10.5,0). Third at (0,11.25) distance to barrel 15.8 <18.4 overlap. Need third farther from barrel: angle 45: (7.95,7.95) dist to barrel=19.8 >18.4. fourth direction 0? distance 10.625 => (18.58,7.95); center dist 20.2 >20 ok. escape from fourth angle -80: (20.47,-2.97). balance maybe (21.3,-9.8). This is plausible. Let's choose angles:
center->third angle = Math.PI*0.25 (45°): third = (7.954, 7.954)
third->fourth angle = 0.0: fourth = (18.579, 7.954) center distance 20.21 (ok)
fourth->escape angle = -Math.PI*0.45? -81°: dist11 => x=18.579+11*cos(-1.4137)=18.579+2.09=20.67; z=7.954+11*sin(-1.4137)=7.954-10.80=-2.85. Good.
Maybe balance at escape + (1.2,-8.0) = (21.87,-10.85). Pallet pivot between at (20.9,-6.5). The fork arms from pivot to escape and balance.
Could center->third angle=0.7 (40°): third=(8.62,7.23); fourth dir -0.1? (19.24,6.16), dist center 20.2. okay. Use exact computed with angle constants.

Need movement dimensions: from barrel x -10.5 to balance x 21.9, z -10.8 to fourth 7.9 => width ~32, depth ~19. Good.

Need plates: main plate under all y maybe -0.8, bridges above. We can create large circular/rounded plate geometry covering movement. Movement diameter maybe 40 mm. We can create THREE.Shape rounded rectangle or circle. Use cylinder? For perlage, plane with texture. Main plate a cylinder radius 20? But movement not circular centered? Could use cylinder radius 19 and center (5,-1) maybe; but barrel and balance extents require bigger. Let's set movement plate as extruded rounded rectangle width 40, depth 30, centered at (5, -1)? Actually center at (0,0), balance at (22,-11), barrel at (-11,0). So rectangle x -14 to 25 (39), z -15 to 12 (27), center (5.5,-1.5). But a real movement round 36 mm would not fit that irregular chain; but okay. Maybe rotate layout to fit circle. We can adjust. Real watch circular; but requirement movement lies x-z, not necessarily circular. To look like macro, circular plate better. Need layout inside circle radius maybe 18 centered at (4,-1) includes barrel and balance? If circle radius 20 center (4,-1), includes -16 to24, -21 to19. Good. Use radius 20. But wheels at center radius 10, fourth radius 10, balance radius 6.5. Plate radius 20 maybe edges cut by fourth/balance? fine. Could use circular plate. Center of plate (4,-2) radius 20. Good.

Need y stack:
- Main plate y = -0.9 thickness 0.4? top at -0.7? Need wheels above plate.
- Train wheels y maybe 0.0? Let's define layers:
mainPlate: top y=-0.6, thickness 0.5 (from -0.85 to -0.35?)
jewels: pivot jewels in plate/bridges at y -0.45 and 0.55 etc.
train wheels: center, third, fourth, barrel at y=0.2 thickness 0.3? Pinions above/below? Maybe wheels at y=0.0, pinions at y=0.2? But meshing in same horizontal plane. All wheel teeth should be at same y. Put gears thickness 0.35 centered y=0.0 (top y=0.175, bottom -0.175). Plate top y=-0.35 so gap.
- Pallet, escape maybe y=0.0 too? Escape wheel teeth at y=0.0.
- Balance y=0.5 maybe above? Real balance above train; hairspring. Could set balance wheel y=0.65, hairspring y=0.75, cock y=1.2.
- Hands on cannon pinion above center: cannon pinion maybe y=0.35? minute wheel/hour wheel? Motion works on dial side, but for visible maybe above center? Requirement hands? They mention second, minute, hour. Need hands? Probably need minute hand, seconds hand, hour hand? Parts list not explicit hands but timing has hands. Need create hands meshes and rotate. Minute hand on cannon pinion, hour hand on hour wheel, seconds on fourth wheel. Place hands above plates maybe y=0.4? But above train? Cannon pinion usually below center wheel? We can place hands on top of balance? Hmm to see mechanics maybe hands on opposite side? But requirement includes cannon_pinion, hour_wheel, minute_wheel. They are motion works. Could be on top? We can place center cannon pinion around center axis, above center wheel, minute wheel mesh with cannon pinion, hour wheel. Need meshing: cannon pinion drives minute wheel, minute wheel drives hour wheel? In real: cannon pinion (on center arbor) drives minute wheel; minute wheel drives hour wheel (or hour pinion?) Ratio 12:1: minute wheel 1/min? Actually minute hand attached to cannon pinion rotates once/hour? Wait center wheel rotates once/hour drives cannon pinion (minute hand) once/hour. Minute wheel rotates once per 12? Let's recall: center arbor/cannon pinion rotates once/hour and carries minute hand. Minute wheel meshes with cannon pinion, rotates once per 12 hours? Hour wheel mounted on minute wheel, rotates once per 12? The hour wheel drives minute wheel? Ratio minute wheel/hour wheel =12? Typically hour wheel 72 teeth, minute wheel 24? Cannon pinion 10 drives minute wheel 30? Then minute wheel drives hour wheel? Need only requirement motion works 12:1 drive hour hand: hour=minute/12. We can simplify: cannon_pinion rotates center(t), minute_wheel = -center* cannonPinion.teeth/minuteWheel.teeth. hour_wheel = minute_wheel /? Need produce hour=minute/12. We can just set hour wheel rotation = hour(t), minute hand = minute(t) (center), hour hand = hour(t). For parts, minute_wheel, hour_wheel can rotate accordingly. Could set minute_wheel = -center * cannon.pinion? But requirement not strict ratios? We can make minute wheel rotates hour(t)*? Let's design: cannon_pinion (drives minute_wheel) tooth count 12, minute_wheel 30; minute_wheel rotates -center*12/30 = -center/2.5. But hour hand is attached to hour wheel, not minute wheel. If hour_wheel = minute_wheel * (minuteWheel.pinion/hourWheel.teeth) maybe 12 ratio. But timing formula hour=minute/12. Need object rotations can be independent: minuteWheel rotates with state minuteWheel = -center * (minuteWheel.pinion/hourWheel.teeth?)? Let's derive if hourWheel rotates hour(t)=center/12. MinuteWheel meshes with hourWheel: minuteWheel = -hourWheel * hourWheel.teeth/minuteWheel.pinion. If choose hourWheel teeth 60, minuteWheel pinion 5 => minuteWheel = -hourWheel*12 = -center. But minute wheel should rotate? In real minute wheel rotates once per hour? Hmm. But we can make hour wheel and minute wheel as gears with hourWheel.rotation=hour, minuteWheel.rotation=-hour*hourWheel.teeth/minutePinion = -center if ratio 12. But minute wheel also meshed with cannon pinion: cannon=center. For mesh cannon->minute wheel with minute wheel rotation -center would ratio teeth cannon/minute =1? That would teeth equal? Let's not need exact physical ratio; can just create motion works visual: cannon pinion and minute wheel meshing, minute wheel coaxial with hour wheel? If minute wheel and hour wheel coaxial? But then hour=minute? Not.
Requirement: "The cannon pinion, minute wheel and hour wheel (the motion works, 12:1) drive the hour hand." It probably expects separate parts, not exact formulas except hour=minute/12. We can place cannon pinion on center axis, minute wheel mesh with cannon pinion, hour wheel mesh with minute wheel. We need rotation angles consistent with meshing and hour hand. Could set state formulas for extra parts:
minuteWheel = -center * cannon.teeth / minuteWheel.teeth? But then hourWheel = minuteWheel * minuteWheel.pinion / hourWheel.teeth? Need choose teeth such that hourWheel = center/12. Let minuteWheel = -c * (cannon.pin? maybe cannon teeth as pinion). If minuteWheel.teeth=24, cannon teeth=12 -> minute=-c/2. Need hour=minute *? ratio? If hourWheel = -minute * minutePinion / hourWheel.teeth. Want hour = c/12. minute=-c/2 => ratio (minutePinion/hourTeeth) should -1/6. Choose minutePinion=6, hourTeeth=36 gives hour = -(-c/2)*6/36 = c/12. Good. So cannon pinion teeth? Cannon pinion itself on center axis? In real cannon pinion is a pinion on center arbor with teeth? We can use cannonPinion.leaves=12. minuteWheel.teeth=24, pinion=6. hourWheel.teeth=36. Then meshing: cannon drives minute, minute drives hour. Ratios product 12. But the minute wheel rotates negative once every 2 hours (not real). But OK? The minute hand should rotate center, not minute wheel. Minute wheel not directly hand? Hmm. Could set minuteWheel as above, hourWheel as formula. It meshes.
But state() returns only required angles; we can compute additional in render loop from t: cannonAngle=minute=center; minuteWheelAngle = -center*cannonTeeth/minuteWheelTeeth; hourWheelAngle=hour. Need mesh phases for motion works.
Could alternatively real: cannon pinion (center) drives minute wheel; minute wheel drives hour wheel. Minute wheel's teeth and pinion? Usually minute wheel is on a separate arbor with wheel and pinion; hour wheel meshes with minute wheel's pinion? Let's not overcomplicate.
Need ensure parts named cannon_pinion, minute_wheel, hour_wheel. They can rotate from t with simple ratios.

Need hands: minute hand (minuteHand) attached to cannon pinion, rotates minute angle; hourHand rotates hour; secondHand attached fourth axis rotates second=fourth. Could create hand meshes named second_hand, minute_hand, hour_hand. Parts list includes at least 40 meshes. Hands maybe named.

Parts list specific: mainspring_barrel, mainspring, arbor, center_wheel, third_wheel, fourth_wheel, escape_wheel, their pinions, pallet_fork, balance_wheel, hairspring, balance_cock, stud, crown, stem, setting_lever, click, ratchet_wheel, cannon_pinion, hour_wheel, minute_wheel, jewel_1..17, main plate and bridges, screws.
Need unique names. Need ensure parts array includes all Object3D meshes with non-empty names. Use helper createNamedMesh(name, geometry, material, userData?) set name and push parts.
At least 40 separate meshes. Count:
- main_plate 1
- train_bridge? 2? bridges: train_bridge, balance_cock maybe 1, maybe escape_bridge. named train_bridge, balance_cock.
- mainspring_barrel 1, mainspring 1, arbor 1 (barrel arbor? maybe center_arbor? Requirement arbor one; maybe barrel_arbor? Use name 'arbor').
- ratchet_wheel, click maybe on barrel.
- center_wheel, center_pinion, third_wheel, third_pinion, fourth_wheel, fourth_pinion, escape_wheel, escape_pinion. 8.
- pallet_fork 1, balance_wheel 1, hairspring 1, stud 1.
- cannon_pinion, minute_wheel, hour_wheel.
- hands: second_hand, minute_hand, hour_hand maybe 3.
- crown, stem, setting_lever 3.
- jewels 17.
- chatons? Maybe included not required but nice. Each can be named. Need parts array includes them maybe not necessary but can add. Chatons around jewels 17? Could be too many; but at least 40 already. Could add screws named screw_... 10+.
- screws: 8 or 12.
- labels? Sprites with names? They are Object3D; if push to parts? Requirement parts are array of THREE.Object3D each unique name, likely meshes; labels might not need in parts. We can not push labels to parts or set name but parts should be parts not labels. If label name empty? Set empty? But parts unique non-empty; don't push labels.
Count without labels: 1+2+2+1+2+8+4+3+3+17+8 =51. Good.
Need "their pinions": center_pinion, third_pinion, fourth_pinion, escape_pinion.
Need jewels named jewel_1...17. Some may be non-pivot (endstone?). Use small cylinders red. Place at pivot locations.
Need metal with env map. Use MeshPhysicalMaterial with metalness etc. For brass and steel. Use canvas textures. Need environment map: RoomEnvironment and PMREMGenerator. Code:
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
Need strict import types. Might need `import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';` exists. For OrbitControls: `import { OrbitControls } from 'three/addons/controls/OrbitControls.js';`
For depth of field: EffectComposer, RenderPass, BokehPass maybe. Need use addons: `import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js'; import { RenderPass } from 'three/addons/postprocessing/RenderPass.js'; import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';` BokehPass parameters? In recent three, BokehPass constructor `new BokehPass(scene, camera, {focus, aperture, maxblur, width, height})`. Need use composer.render instead of renderer.render? But requirement expose renderer and __ready after first frame. We can use composer; renderer still. Need after first frame set ready. If using composer, renderer.info? Use flag.
Potential issues: BokehPass may require `focus` and `aperture` and `maxblur`. Set small. Ensure resize composer.setSize. For strict TS, BokehPass types? `new BokehPass(scene, camera, { focus: 22, aperture: 0.00002, maxblur: 0.005 })` maybe. In three examples aperture 0.025? Use modest 0.0002? Scene units mm, camera distance ~60. Depth of field aperture dimensionless? We can use 0.0003. Need not overdo.
Could avoid Bokeh to reduce complexity? "welcome" not required. But macro look nice. BokehPass may add dependencies but fine. If types not exact? We can use `(BokehPass as any)`? But strict compile? Can still use any. Better avoid if risk. But requirement no external assets; addons OK. BokehPass from postprocessing may not have types? three/addons types likely available. However `tsc --strict` with `three/addons` module declarations? Usually in TS environment with @types? Hard to know. We can cast to any for composer? But imports still need module declarations. Maybe safe? Could use `// @ts-ignore`? But should compile strict? Comments okay. Need code only. We can use dynamic any? Better use imports with `import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';` In strict, if types not found, error. But likely available. To be safest, avoid optional postprocessing? But macro shallow DOF is welcome, not required. Use only core + OrbitControls + RoomEnvironment. Less risk.
Need procedural textures:
- Geneva stripes canvas: width/height e.g. 1024x256; vertical stripes with gradients, subtle. Use THREE.CanvasTexture, wrap Repeat. Need draw on bridge material map? MeshPhysicalMaterial map? For metal, map affects color; need stripes. Could use bump/roughness map. Create canvas with grayscale stripes for roughness/bump. But if map color, base color brass and map stripes. Simpler: create `makeStripeTexture()` returns texture with grayscale stripes. For bridge: material.map=stripeTex, color=brass, roughness=0.25, metalness=1, bumpMap=stripeTex, bumpScale=0.01. Need texture wrap S/T. Bridge shape orientation.
- perlage texture: overlapping circles. Canvas large. For main plate color maybe dark rhodium with perlage bump.
- engraved text on bridge: create canvas texture with text and maybe stripes. Could create combined bridge texture: base stripes + text? But text on 3D shape UV? Extrude shape geometry UV maybe default. Use material map with text? Could create `makeBridgeTexture()` canvas with stripes and text. Draw Geneva stripes and then rotated text "UNITAS 6497 17 JEWELS SWISS MADE". Then texture map. Need text crisp. Use canvas 2048x1024, draw stripes then text centered. Since bridge geometry may have UVs from extrude? ShapeGeometry/extrude UVs? For ExtrudeGeometry, UV is generated from geometry coordinates maybe world? Default UV generator uses x,y. So texture maps across shape's XY (but our geometry in x-z? Extrude along z if shape XY; we rotate). Need set texture repeat/offset to fit bridge. We can create custom UV? Or use a plane overlay for engraved text as mesh with alpha? Simpler: add a separate thin plane on bridge with transparent canvas text, named? Not in parts list? Could add as decoration, not part. But requirement engraved text on the bridge. Could make bridge texture. Let's implement custom UV? Might be too much.
We can make bridge mesh, then overlay plane `bridgeText` (not in parts or name?) transparent MeshBasicMaterial with alphaMap? Use material transparent true, depthWrite false, polygonOffset. It sits on bridge. Could be acceptable as "engraved" (text decal). It's procedural canvas. We can name empty? Not push parts? It's a mesh with name maybe '' but parts only require parts array. Requirement "each with unique non-empty name" for parts, not all meshes. But if all meshes have names maybe okay. Unique? We can name `bridge_text`, not in parts. Could be not separate? It's okay.
Alternatively draw text onto bridge geometry using vertex colors? Not as crisp.
We'll create bridge texture with stripes and maybe no text, plus decal plane text.
- beveled edges on bridges: use ExtrudeGeometry with bevelEnabled true small. Bridges have holes? Could create shape with outer outline and holes for jewels/pivots. Extrude bevel. But holes with bevel? Shape holes supported. Good. Need create bridge shapes covering train wheels. Use Shape with holes. But for bevel on outer and hole edges yes. Need UV for bevel okay.

Geometry helpers:
- gearShape(teeth, pitchRadius, module, options): toothHeight = module; addendum = module*0.8; dedendum=module*1.0; tipRadius = pitch+add; root=pitch-ded. Use tooth width fraction maybe 0.5. Build points. For small teeth, avoid degenerate. Algorithm:
```
function createGearShape(teeth:number, pitchRadius:number, toothHeight:number, toothWidth=0.45): Shape {
 const shape = new THREE.Shape();
 const tipR = pitchRadius + toothHeight*0.55;
 const rootR = pitchRadius - toothHeight*0.65;
 const pitch = Math.PI*2/teeth;
 const halfTooth = pitch*toothWidth/2;
 const halfGap = pitch*0.5 - halfTooth? Hmm.
 for i=0..teeth-1:
   const center = i*pitch;
   // start at root before tooth
   const a0 = center - pitch/2; // start gap center?
```
Better define path around gear with four points per tooth:
At angle center - pitch/2 (root gap start), rootR
center - toothHalf, rootR? Then tooth base. center - toothHalf, rootR -> center - toothTipHalf, tipR. Center at center? tipR. center+tipHalf tipR -> center+toothHalf root. Then root segment to next center-pitch/2. Need maintain closed. Simpler:
```
for i in 0..teeth-1:
 const a = i*pitch;
 const rootHalf = pitch*0.32;
 const tipHalf = pitch*0.18;
 points:
 if first moveTo at a - rootHalf, rootR else lineTo
 lineTo(a - tipHalf, tipR)
 lineTo(a + tipHalf, tipR)
 lineTo(a + rootHalf, rootR)
 // after tooth root to next tooth start: lineTo(a + pitch/2? no, loop next a-rootHalf)
```
Loop from i=0 to teeth; use modulo. Use `shape.moveTo` for first. But path may have gaps between rootHalf and next rootHalf; shape auto lineTo along straight chord at rootR. Good. Tooth trapezoid. For pinions leaves maybe tip width narrow, root wider. Use parameters.
Need ensure shape not self intersect for teeth small. module small relative root? rootR positive. For escape teeth maybe pointed: tipHalf small.
- Extrude gear: `new THREE.ExtrudeGeometry(shape, { depth: thickness, bevelEnabled: false, curveSegments: Math.max(3, Math.round(teeth/2)) })`. Center at origin? Shape points around origin, extrude along +z. Rotate -Math.PI/2 about x to lay flat (teeth in x-z plane, extrude along y). Need center depth: geometry.translate(0,0,-thickness/2) before rotation? If rotate after. Could do extrude depth thickness; geometry.translate(0,0,-thickness/2); geometry.rotateX(-Math.PI/2). Then teeth in x-z, height y centered. Good.
- For wheel crossings (spokes): Need not solid disc. We can create gear rim shape with holes? Use Shape with outer gear outline and holes for spokes. A gear shape with circular holes? For gear teeth, holes can be circular or arcs. Simpler: create ring: outer gear outline shape, add holes: central hub circle and 4-8 spoke gaps (circular arcs/ellipses). For train wheels large, make 4 or 6 circular holes around. Need teeth still at outer radius. Shape holes must not intersect boundary. For radius ~10, root radius ~9.6, hub radius 1.5, holes radius maybe (root-hub)*0.35. Use 4 holes at radius (root+hub)/2. This gives crossings. For center wheel maybe 4 holes. For third/fourth similar. Escape wheel: maybe 4 simple teeth no holes due small? Could make solid with spokes holes small. Need avoid too complex. For balance wheel: rim ring with arms/spokes; could create gear? It doesn't have teeth, has rim, screws. Use ring torus or extruded annulus with spokes. But requirement wheels with spokes not solid; balance wheel with screws or smooth rim.
- Pinions: no spokes, just solid small gear with cylindrical hub. Could add tiny hub.

Need materials:
- envMap scene.environment.
- brass material: MeshPhysicalMaterial({color:0xd4b24e? gold brass, metalness:1, roughness:0.28, clearcoat maybe}). For wheels maybe brass? Requirement steel wheels and pinions polished look, golden chatons. Real 6497: brass train wheels? Maybe gold brass. Use brass for train wheels, steel for pinions? "steel wheels and pinions with polished look" but can be brass? Let's choose `brass` for train wheels? Use `polishedSteel` for pinions, escape, pallet, balance. Barrel maybe brass. Bridge rhodium/gold? "gilded or rhodium-plated plates" We can make main plate rhodium silver; bridges gold? Need contrast.
- jewels: MeshPhysicalMaterial({color:0x990022, metalness:0, roughness:0.1, transmission:0.5, thickness:0.5, clearcoat:1, ior:1.5}). Need no texture maybe.
- chaton: brass material.
- screw: blued steel: color 0x1133aa? metalness .8 roughness .25, clearcoat. Slotted head: cylinder head plus slot box subtract? Can't subtract easily. Can make head cylinder, slot as thin box with black material rotated? If add slot mesh maybe more parts. Could make a Torus? Simpler: screw = cylinder with groove via canvas bump? Or two boxes: screw head, slot mesh? Separate meshes. To have slotted head, use shape: circle with rectangular hole? Extrude? We can create a ring with slit? Use Shape circle with rectangular hole (slot). Extrude. Good: create screwShape(teeth?) circle radius headR with slot rectangle hole width slotW length slotL. Extrude small. Material blued. But hole through entire screw; okay. Name screw_N.
- crown: cylinder with radial knurl using gear teeth? Use gear shape 20 teeth radius 2.5, thickness 1, rotate along x? Crown on stem horizontal along x maybe. Need stem along x from barrel? Real crown at 3 o'clock on barrel side? Our layout movement x-z, axes vertical; crown/stem are horizontal. The movement plane horizontal; crown/stem lie in plane. Crown can be at barrel axis x negative, stem along x into barrel. We can place crown at (-barrel.radius-2,0) oriented cylinder axis x. Need parts named crown, stem, setting_lever, click. Setting lever inside. Click on barrel/ratchet. We'll create crown knurled gear with axis x by rotating z? Gear default axis y. Cylinder default axis y. To orient axis x, rotate z by Math.PI/2? Cylinder along y rotated around z -> x. Good.
- setting_lever maybe thin lever shape, steel, pivots. Place near barrel? Simplified.
- click: small lever with pawl near barrel.
- ratchet_wheel: gear on barrel arbor with teeth 45? Maybe brass, named. Click meshes with it? Not need exact.

Need balance/hairspring:
- balance_wheel: ring torus or extruded annulus with spokes. Could use TorusGeometry radius balanceR, tube 0.6. Add 4 spokes (cylinders/boxes) across center, hub. For strict, use `new THREE.TorusGeometry(balanceR, tubeR, 16, 64)`. Material polished steel. Rotate to horizontal (rotate x -π/2). Add arms. But parts array should have balance_wheel one Object3D. Can make group with multiple meshes? Requirement parts array of Object3D each unique name, "meshes" maybe at least 40 separate meshes. If balance_wheel is group with child meshes not named? But separate parts maybe. Could create balance wheel as a single merged geometry? Need separate meshes? At least 40 meshes, not necessarily every part mesh. A group with one name but child unnamed meshes not count? It says at least 40 separate meshes with unique names. So if balance_wheel is group, child meshes should be named? Could just make each part a single mesh by merging geometries (BufferGeometryUtils.mergeGeometries) from addons? Could import `mergeGeometries` from BufferGeometryUtils. Then each part a Mesh with one name. That's cleaner. But merging many geometries adds import and complexity. Alternatively use groups but parts array contains Meshes; groups not count. For parts with composite shape like pallet_fork, balance_wheel, setting_lever, can create group but add only one mesh? Could approximate with single extruded shape. For balance wheel, can create extruded ring with spokes as a single Shape with holes (spoke gaps), plus screws as separate? Screws not required? But balance wheel with screws or smooth rim. Smooth rim acceptable. Use extruded annulus with 4 spoke holes as one mesh. Good. Pallet fork can be extruded shape (forked). Setting lever extruded shape. Hands extruded thin shapes. All single meshes.

Need hairspring: flat spiral tube. Create custom BufferGeometry: Archimedean spiral in x-z at y, flat rectangular cross-section? Requirement "thin flat spiral". Could use TubeGeometry along CatmullRom curve from center to stud. TubeGeometry generates round thin, acceptable "thin flat"? Maybe flat better: create ribbon geometry manually or use TubeGeometry radius 0.05. It says blued hairspring as a thin flat spiral; could use tube but not flat. Could create ribbon: sample spiral points, create two sides offset radially? Use ExtrudeGeometry along shape? Simpler: create THREE.TubeGeometry with curve, radius 0.06, radialSegments 4, then scale y? Actually tube cross-section round. Could scale geometry along y? The curve in x-z, tube extends around curve. If we scale y small (0.02) after creation, it becomes flattened in vertical? For spiral in x-z, flat should be horizontal (x-z) but tube circular. Scaling all y gives flat vertical thin? If curve in x-z, tube cross-section includes y and radial normal; scale y to flatten, maybe okay. But hair spring attached to stud at outer end. Could make spiral using Shape: Archimedean spiral line with thickness, using points and `ShapeGeometry`? To have ribbon, create polygon offset outward along normal in plane: inner radius r-0.03, outer radius r+0.03 for each angle. Build Shape from inner and outer loops? Need avoid self. Use a closed polygon: traverse outer spiral points then inner points reverse. That yields flat ribbon in x-z. Use ShapeGeometry (flat) and extrude tiny thickness? ShapeGeometry is planar in XY; rotate to XZ. We can create flat mesh with DoubleSide, not extruded. It will be thin. Need material double side, transparent? It is opaque. But geometry has no thickness. Accept. Create spiral from balance staff (center) outward to stud; attach to stud at outer end. The hairspring should be on balance axis? It rotates with balance? The hairspring rotates with balance staff (inner end fixed to balance arbor, outer to stud fixed to cock). In simulation, balance angle changes; hairspring breathing? The formula only balance angle; no hairspring angle. But visible breathing should occur? "The hairspring breathes (coils in and out) with the balance." We can animate hairspring geometry? Need maybe scale/rotate? Since geometry fixed? Need update spiral based on balance angle. The hairspring inner end rotates with balance; outer fixed. This causes coils to change. We can generate geometry per frame? Expensive but 2.5Hz maybe okay? We can update scale of spiral based on sin? Simpler: create hairspring mesh geometry static spiral; set rotation.y = balance(t) * 0.3 (winding). But breathing? Could scale radial slightly: scaleXZ = 1 + 0.03*sin(2π*2.5t) (balance amplitude). Since inner rotates, maybe also rotate. To show breathing, modulate outer end? A static spiral with `mesh.rotation.y = balanceAngle * 0.2` and `scale.set(1+0.02*sin,1,1+0.02*sin)` may appear breath. But if outer end should remain at stud; scaling moves it. Could instead use morph target? Too much. Since requirement likely not measured, just visually breathing. We can update hairspring rotation by `balance*0.35` and small radial scale about center. It's fine.
Better: create hairspring geometry each frame? Could create parametric spiral with phase and turns. But updating geometry every frame may be okay with 400 points. Use BufferGeometry positions, setAttribute once, update. But strict and code. Let's do dynamic hairspring: a ribbon flat mesh with N points; geometry positions allocated. update(t) uses angle from balance to twist spiral and scale. It is part. But hairspring mesh name in parts; geometry dynamic. It rotates? Outer end fixed. We'll generate inner at balance center, outer near stud fixed? If geometry built in local coordinates, we set hair mesh position at balance center and rotation? Need not physically exact. Simpler static: hair mesh group under balance cock? Hmm.
Maybe use static hairspring with breathing scale and rotate around balance center. Since outer end moves slightly, acceptable macro. We'll set hairspring mesh as flat spiral, centered at balance center (local), scale radial = 1 + 0.04*Math.sin(2π*2.5t), rotation.y = balance*0.1. Blue material.

Need labels: canvas sprite. Function makeLabel(text): canvas 512x128, transparent, text. SpriteMaterial map, depthTest false maybe. Create sprite at part position + offset. Add to scene. Not in parts. Set renderOrder. Update positions? Since explode moves parts, labels should move with explode? Could make labels children of part groups? But part meshes are single, can add sprite as child? If part mesh rotates, label may rotate undesirable. Instead update label positions each frame based on world positions of target parts. But explode changes positions; can store target meshes and label offset in world. Simpler: create labels as children of a `labelHolder` and update each frame to world position + offset. Use `mesh.getWorldPosition`. Or add labels to scene and set position = part.position + offset? Explode positions stored in userData.basePosition and current. We can update labels every frame using part.getWorldPosition. Use `sprite.position.copy(pos).add(offset)`. Fine.
Need many labels near main parts. Use helper `addLabel(text, target, offset)`. If target object moves due explode. Keep labels visible.

Need explode implementation:
- For each part (mesh) in parts: store `userData.basePosition = position.clone()`, `userData.explodeDir` vector away from movement center. Direction from plateCenter (e.g. (4,-1,0)) to base xz, normalized. Also y explode direction based on layer maybe: top parts up, bottom down. For wheels, move outward horizontally; bridges up; plate down. For labels follow.
- explode(f) applies at once: for each part: pos = base + explodeDir * (f * explodeDist). Also rotations unchanged. It can be called by user. E key animates over time: maybe `explodeTarget` 0/1, `explodeCurrent` lerped. In render loop, if animating, explodeCurrent += (target-current)*delta*3; call explode(explodeCurrent) every frame. But step also called. Need ensure not conflict with wheel rotations: explode changes positions only, not rotations. If user calls explode directly, set current? We can expose `window.__watch.explode = explode` and set `explodeCurrent=f; explodeTarget=f`? Requirement "It applies the view at once (only E key and button animate)." So if explode called programmatically, set positions instantly. If E/button, set target and animate. We can maintain `let explodeValue=0`. `setExplode(f)` directly sets explodeValue and updates; `animateExplodeTo(target)` sets target.
- In render loop, if `Math.abs(explodeTarget-explodeValue)>0.001`, lerp and update. But if user directly called explode, maybe target should equal value to stop animation. Good.
- Explode direction: For plateCenter = (5,-2,0). For each mesh, horizontal = base.xz - center; if length <0.1, direction (0,0,-1) etc. `dir = new THREE.Vector3(horizontal.x, verticalOffset, horizontal.y).normalize()`. But vertical offset can be layer sign: if baseY > 0.3 -> +1, if baseY < -0.4 -> -1, else 0. Dist maybe base distance + 35. Use `explodeOffset = dir.multiplyScalar(30 + f*??)`. We can define per part `explodeAmount = 18 + baseY*? + horizontal.length*0.5`. To clearly separate. Need avoid all parts same? For parts along chain, outward. For same axis stacked parts, move vertical differently? e.g center wheel and pinion same axis; explode dir horizontal similar; need separate by y. Use direction.y = baseY*1.5 + layer. Then when multiply by distance, vertical separation. Set y factor for parts: plate -2, train 0, bridge 1, balance 1.5, hands 0.8? We'll set direction components manually per part via helper `registerPart(mesh, {explode: new THREE.Vector3(x,y,z)})`. Could compute default and override for stacked parts.
Simpler: in helper, store base position. After creation, call `finalizeExplode()` for all parts: for each, compute xz direction from center; y = (mesh.position.y - 0)*? + userData.explodeY? If userData.explodeY undefined use (position.y > 0.4 ? 1 : position.y < -0.2 ? -1 : 0). Need if all y zero direction horizontal; parts at same axis same direction -> overlap. For center wheel/pinion/cannon at same xz, direction same; need y separation. Set y = mesh.position.y normalized + index? Better assign userData.explodeDir manually or by function `explodeDir(x,y,z)`.
Could assign each part with an explicit explode direction when created. That is verbose but manageable. Or after creation, for parts with same base xz, spread by unique index: use Map from rounded xz to list, assign y offsets. For same axis, all have similar base xz; assign y offset `(i-count/2)*1.2`. That separates vertically.
Let's implement: after all parts created and positioned, call `computeExplodeVectors()`: group by rounded xz (rounded to 0.01). For each group, get index; direction = base - plateCenter normalized in xz, plus y = (base.y) *0.5 + (idx - (count-1)/2)*2.5 + baseLayer. But if group has many (jewels, screws) maybe separate. For individual unique axes, y small. For same axis stacked, vertical offsets. Then multiply magnitude = 25 + base.xz.length*0.2. Need if all parts move away, separated.
Maybe use userData.explodeOffset vector computed once. explode(f): mesh.position = base + offset*f.
- Need main plate direction maybe downward and slightly out; bridges upward. We'll set userData.explodeYOverride maybe. Simpler: after compute, for bridges set offset y +30, plate y -20, balance cock +35.
Could just set explodeDir manually for big parts:
mainPlate: (0,-1,0) *20
train_bridge: (0,1,0)*20 + outward
balance_cock: outward/up.
Other wheels: outward + y based on baseY.
We'll implement generic, then override for named parts in a map `explodeOverrides`:
```
const explodeOverrides = new Map<string, THREE.Vector3>();
setOverride('main_plate', new THREE.Vector3(0,-18,0));
setOverride('train_bridge', new THREE.Vector3(4,28,-1));
setOverride('balance_cock', new THREE.Vector3(8,32,-6));
setOverride('balance_wheel', new THREE.Vector3(6,18,-8));
...
```
But direction magnitude arbitrary. `explodeOffset = dir.clone().multiplyScalar(1)`, explode multiplies f*explodeScale maybe. Could define offset directly as movement distance at f=1. For generic: compute offset vector length 35. For overrides, set offset directly.
Need ensure when explode(0), base positions; at f=1 separated. Good.

Need window.__watch object type? In TS, define interface or `const watch: any`. Use `(window as any).__watch = {...}`.

State function:
```
function state(): any {
 const t = time;
 const k = Math.floor(5*t);
 const tau = k/5;
 const balance = 1.2*Math.PI*Math.sin(2*Math.PI*2.5*t);
 const pallet = 0.2 * (k%2===0 ? 1 : -1);
 const escape = -k * 2*Math.PI/30;
 const fourth = 2*Math.PI*tau/60;
 const third = -fourth * fourthTeeth? no: -fourth * fourth.pinion / third.teeth;
 const center = 2*Math.PI*tau/3600;
 const barrel = -center * center.pinion / barrel.teeth;
 const second = fourth;
 const minute = center;
 const hour = minute/12;
 return {t,balance,pallet,escape,fourth,third,center,barrel,second,minute,hour};
}
```
Need variable names not shadow. For modulo with negative? t nonnegative, k floor(5t). If t=0 k=0. If large, floor ok. If reset sets t=0. step(dt): time += dt.
Pallet: 0.2 radians flip. Balance passes zero at k increments? At t=k/5, sin(2π*2.5*k/5)=sin(πk)=0, yes.
Escape: -k*π/15? 2π/30. 12 deg = π/15.

Reset: time=0; explode maybe? Requirement sets every angle to 0. state(0)=0. It may also reset hands? yes from time. Should not reset pause/explode.
Pause: watch.paused.

Render loop:
```
let last = performance.now(); let first=true;
renderer.setAnimationLoop((now)=>{
 const dt=(now-last)/1000; last=now;
 if(!watch.paused) step(Math.min(dt,1/30));
 updateMechanism();
 // animate explode
 if (!paused? maybe always) update explode animation
 updateLabels();
 if composer render else renderer.render;
 if(first){ __ready=true; first=false;}
});
```
Need renderer.setAnimationLoop uses clock? It provides time ms. Use `performance.now()` or param. We can use `const delta = Math.min((time - last)/1000, 1/30)`.

Update mechanism: set rotations:
- centerAxis.rotation.y = st.center + axisPhase? Wait group rotation should be stateAngle? We'll place meshes inside axis group. But for meshing phases using internal mesh rotations. For simplicity: create axis groups for center, third, fourth, escape, barrel, balance, pallet, hands. The group rotation.y = state angle (no offset). Wheel/pinion meshes have internal `rotation.y = phaseOffset`. Then meshing phases work. Need also hands rotate with group or separate? Hands children of axis group: minute hand attached to cannon pinion group (center axis) should rotate center angle; it may have internal offset to orientation. It is part and rotates. Good.
- For center axis group: rotation.y = st.center. Contains center_wheel mesh with offset wheelPhaseCenterToThird, center_pinion offset driven from barrel, cannon_pinion, minute_hand. But if center wheel meshing with third pinion uses stateCenter exactly; yes. Pinion offset for driven from barrel uses stateCenter and barrel offset. Good.
- Third axis rotation.y = st.third; contains third_pinion offset driven from center, third_wheel offset driving fourth.
- Fourth axis rotation.y = st.fourth; contains fourth_pinion offset driven from third, fourth_wheel offset driving escape, seconds hand.
- Escape axis rotation.y = st.escape; contains escape_pinion offset driven from fourth, escape_wheel maybe no mesh phase (not required but can have offset aesthetic).
- Barrel axis rotation.y = st.barrel; contains mainspring_barrel wheel offset driving center pinion, ratchet, click? Click shouldn't rotate with barrel? Click is fixed pawl? It may rock? Could make click fixed to plate, not rotate. Ratchet wheel attached to barrel? In real ratchet wheel under click on barrel? Could rotate with barrel? Maybe yes, but click fixed. Put ratchet wheel on barrel axis as child group rotating. Click fixed separate, maybe slight rotation? We can leave click not rotating. Setting lever fixed.
- Pallet fork axis rotation.y = st.pallet + palletPhase. It doesn't drive; set offset zero maybe. Need fork arms interact with escape. We can orient fork shape so at pallet=0 symmetric. At ±0.2 flips. It sits between escape and balance.
- Balance axis rotation.y = st.balance. Contains balance_wheel, hairspring? hairspring dynamic maybe attached to balance? We can make hairspring separate object not rotating? Real hairspring inner rotates. Set hairspring.rotation.y = st.balance * 0.6 (not full?); scale breathe.
- Motion works: cannon_pinion child of center group. minuteWheel axis group maybe rotate angle? Need mesh with cannon. Let's set minuteWheel axis group at its position. rotation.y = minuteWheelAngle = -st.center * (cannonTeeth / minuteWheelTeeth) (negative because external). But for meshing phase, if cannon pinion is driven? Cannon pinion is driving (attached center), minute wheel driven. Contact direction φc from cannon to minute. Need cannon pinion offset as driving wheel: at contact tooth center. But cannon pinion's phase for meshing with center? Actually cannon pinion on center axis; it is a driving pinion? In mesh cannon->minute wheel, cannon is wheel? Cannon is a pinion with teeth, drives minute wheel. Its phase should be tooth center at contact. It is child of center group with internal offset. MinuteWheel group rotation = state minuteWheel. MinuteWheel mesh internal offset gap. Good.
Then hourWheel axis group at its position, rotation.y = st.hour. It meshes with minuteWheel pinion? If minuteWheel is a gear with teeth; we can make minute wheel mesh drive hour wheel (external). Need choose direction and phases. State relation: minuteWheelAngle = -c * cannonTeeth/minTeeth. hourAngle = c/12. Need relation for minute wheel driving hour wheel: stateHour = - (minuteWheel.teeth/hourWheel.pinion) * stateMinute? Not with our definitions. Let's choose minuteWheel mesh as driven wheel (not pinion) and hourWheel mesh as driven pinion? We can make hourWheel rotate hour angle; minuteWheel rotate computed. Need satisfy meshing phases with physical relation. We can simply not enforce exact relation beyond state? But object rotations with state relation may not equal external ratio if hour=hour not derived from minuteWheel. For visual meshing, we need relation between actual angles of minute wheel and hour wheel: if A=minuteWheel, B=hourWheel. State relation should be B = - (Ateeth/Bteeth) A? We can choose minuteWheelAngle so that hour=hour satisfies ratio. Choose teeth such that hour = -ratio * minuteWheelAngle. Let minuteWheelAngle = -hour * minuteWheel.teeth/hour.pinion? Then ratio. Want hour=c/12. Choose minuteWheelAngle = -c * (hourTeeth / minutePinion? no). Let's design motion works as a simple gear train: cannon pinion -> minute wheel -> hour wheel. We know cannon=c. Want hour=c/12. Choose minuteWheelAngle = -c * K1. Then hourAngle = -minuteWheelAngle * K2 = c/12. So K1*K2=12. Choose K1 = 1/2 (minute wheel teeth/cannon teeth? external ratio) and K2=6. For meshing, K1 = cannon.pin? cannonTeeth/minuteTeeth? If cannon drives minute, stateMinute = -stateCannon * cannonTeeth / minuteTeeth. Choose cannonTeeth=12, minuteTeeth=24 => K1=0.5. minuteWheelAngle=-c/2. Then minuteWheel as wheel drives hour pinion: stateHour = -stateMinute * minuteWheel.pinion / hourWheel.teeth. Need -(-c/2)*(pin/hourTeeth)=c/12 => pin/hourTeeth=1/6. Choose minutePinion=6, hourTeeth=36. Good. Thus hourAngle=c/12. We can set minuteWheel group rotation=-st.center/2. hourWheel group rotation=st.hour. Need meshes: minute_wheel is a wheel with teeth=24, pinion=6? It is both driven pinion? Wait minute_wheel driven by cannon pinion; as driven gear, it should have teeth=24. It then drives hour wheel via its pinion=6. So minute wheel geometry has wheel teeth 24 and pinion leaves 6 on same axis. Good. minuteWheel state=-center*12/24=-center/2. It meshes with cannon pinion (teeth 12) and hour wheel (pinion 6). State relation for minute->hour: hour = -minute*minute.pinion/hour.teeth = -(-c/2)*6/36=c/12. Good. Perfect.
Need cannon_pinion teeth? It is a pinion attached center; state = center. Use teeth=12, radius=module*12/2.
Need phase offsets for motion meshes. Use same phase helper. For cannon (A) -> minute (B): cannon internal offset = φ; minute wheel driven offset = φ+π-0.5pitch_minute. For minute (A wheel) -> hour (B wheel/pinion): contact direction from minute to hour, minute wheel offset for driving? But minute wheel internal offset already set as driven gap from cannon. It cannot simultaneously be driving tooth center at next contact unless geometry tooth phases can be different? Since minute wheel mesh as a whole rotates with state; internal offset is one angle. For gear A (minute wheel) driving hour, its tooth phase should equal contact direction. But its tooth phase is already gap phase from cannon. Not possible with one gear mesh? In real gears, a gear's tooth phase is fixed; it can mesh at two points if state relation constants match? Need choose phases for all meshes simultaneously. If gear A drives B and C? Actually minute wheel is driven by cannon at one contact and drives hour at another. Its tooth phase must satisfy both meshing conditions at both contacts. It might be possible if constants align; we can adjust gear geometry initial phase? We only have one offset. We need set minuteWheel offset so at t=0 it has appropriate tooth/gap at both contacts. Conditions:
At contact cannon->minute (contact direction from minute to cannon = φ_c_m + π? Let's use formula). It is driven gear: need gap center at contact. For contact cannon to minute, direction from cannon to minute φ1. Need minute gear actual angle θ_m0 = φ1 + π - 0.5*p_m (gap at contact). At contact minute->hour, direction from minute to hour φ2. Minute wheel driving: need tooth center at φ2: θ_m0 = φ2 mod p_m. Thus require φ1+π-0.5p_m ≡ φ2 (mod p_m). We can choose placement angle φ2 accordingly relative to φ1. If not, can choose tooth count? We can set positions of minute and hour axes to satisfy or adjust offset and allow slight imperfect mesh? Better design layout with contacts separated by a tooth center/gap.
Simpler: Don't need physical perfect mesh for motion works? It says distance for train; motion works 12:1 but not exact mesh distances? Still nice. We can accept slight overlap or use small gaps. But should be visible.
For train, each wheel also is driven pinion and driving wheel. For center wheel: as driven pinion from barrel, need pinion gap phase; as driving wheel to third, need wheel tooth phase. Since pinion and wheel are separate meshes with independent offsets, OK. For third/fourth: separate pinion/wheel meshes. For minute wheel: if we make wheel and pinion separate meshes with independent offsets, OK! Use minute_wheel mesh (teeth 24) as driven gear from cannon: offset gap. Separate minute_pinion? Requirement parts? It says minute_wheel; could include pinion? We can create minute_wheel as mesh (driven) and minute_wheel's pinion? But "minute_wheel" singular. If we need separate pinion part, name? Maybe not necessary? We can create `minute_wheel` as a composite? To have independent offsets, create two meshes named `minute_wheel`? Unique names required, so cannot duplicate. We can name pinion `minute_wheel_pinion` (not required) and add to parts. That's fine. Similarly hour_wheel. Parts list includes at least those; extra parts okay. Count increases.
So motion works: cannon_pinion (child center), minute_wheel (driven gear mesh), minute_wheel_pinion (driving pinion mesh on minute axis), hour_wheel (driven gear mesh maybe). minuteWheel state=-c/2. minuteWheelPinion rotates same group. hourWheel state=c/12. Phases:
- cannon(A) to minuteWheel(B driven): set cannon mesh offset tooth at contact; minute_wheel mesh offset gap.
- minuteWheelPinion(A driven? Actually pinion drives hour wheel) Need state relation hour = -? For pinion->hour gear: A=minute_pinion teeth=6, B=hour_wheel teeth=36; stateHour = -? A drives B -> stateB = -stateA * A.teeth/B.teeth = -(-c/2)*6/36=c/12. Yes. For mesh pinion driving gear: driving pinion offset tooth at contact; hour wheel driven offset gap at contact. Since minute_wheel and pinion independent.
Need state group for minute axis includes minute_wheel mesh offset (driven gap) and minute_pinion mesh offset (driving tooth). Good.
Hour wheel maybe no further mesh.

Similarly barrel: mainspring_barrel as wheel drives center pinion. center wheel and pinion separate. Good.

Need phase helper for meshes with internal offsets:
```
function meshPhaseDriving(contactDirAngle:number){ return contactDirAngle; } // geometry tooth center at 0, mesh rotation offset
function meshPhaseDriven(contactDirAngle:number, teeth:number){ return contactDirAngle + Math.PI - Math.PI/teeth; } // gap center = contact opposite.
```
Where contactDirAngle is angle from driver to driven in x-z (atan2(z,x)). For external gear. If driver and driven axes known.
But gear tooth geometry centers at angle 0. The mesh local rotation offset rotates tooth centers. If group rotation is state. Yes.
If using extrude geometry rotated to XZ with teeth centered at angle 0? Need ensure. Our gearShape first tooth center at angle 0. Good.
If shape has first root at? We'll design tooth center at 0: points around center angle. In createGearShape loop center angle i*pitch, first tooth center at 0. The path starts at angle -rootHalf, but tooth center at 0. Good.

Need contact direction for each mesh: use positions:
`angleBetween(a,b)=Math.atan2(b.z - a.z, b.x - a.x)`
Use for driving A->B. For driven B gap, angle from A to B; B contact direction is opposite, formula as above.
Let's test for two gears at A=(0,0), B=(d,0) angle 0. Driver tooth center at x+? offset 0 => tooth at +x. Driven offset = 0+π - π/N => tooth centers at that; gap center at offset + pitch/2 = π, contact direction from B to A = π. Good. Mesh.
For driven pinion as child group, mesh.rotation.y = drivenOffset. For driving wheel, mesh.rotation.y = contactAngle.
Now group rotations state: For barrel to center pinion: stateCenter = -6 stateBarrel? Actually barrel driving center: stateBarrel=-center/6 => stateCenter=-6stateBarrel. k=barrelTeeth/centerPinion=72/12=6. Good. Contact angle φ_bc. Barrel offset=φ; centerPinion offset=φ+π - π/centerPinion. At any t, actual center pinion angle = stateCenter + offset. actual barrel = stateBarrel+φ. relation actualCenter = -6 actualBarrel + C? C=φ+π-π/N +6φ = ... works. Good.

Need make sure signs for y rotation correspond to meshing. In Three.js right-hand around y: positive rotation from +x toward +z? Looking from +y down? We just use formulas. If all signs opposite, visual still consistent? Formulas signs fixed. Placement and phase formula assumes positive relation stateB=-k stateA. We have that. Good.

Need tooth shape and pitch relation: gear rotations with state formulas ensure pitch distances? Yes.

Need geometry tooth addendum may cause overlap if no clearance. Could reduce addendum. With module 0.25, tooth height maybe 0.5. Addendum 0.3? To avoid collision due approximate teeth, set root radius = pitch - module*0.65; tip = pitch + module*0.4? Mesh clearance? At mesh pitch distance = radius+pinionRadius. Tip of A might enter root of B; add + ded = module. If addendum 0.35, dedendum 0.35 maybe clearance. Use `toothHeight = module`; add=module*0.42, ded=module*0.58. Tip/pitch=1.105 for module0.25, root=0.85. At mesh pitch distance, tip of one to root of other distance = pitchA+pitchB; tip distance from center A = pitchA+0.42m; root B along line = pitchB-0.58m => separation = (pitchA+pitchB) - (pitchA+0.42m) +? Wait root B coordinate from B toward A: d - (pitchB-0.58m) = pitchA+0.58m. Tip A from A: pitchA+0.42m. Gap = 0.16m. Good no overlap. But tooth sides approximate may still. Use clearances.
For pinion small 8 leaves with module 0.25: pitch radius 1.0, tooth height 0.25, root 0.855, tip 1.105; okay.

Need gear hole/spoke shapes. Use Shape outer from gear outline, add holes. But if we add circular holes, ShapeGeometry triangulates; ExtrudeGeometry with holes and teeth might be heavy but okay. Need ensure holes don't cross root. Use rootR = pitch - ded. For large radius. Hole centers at (rootR + hubR)/2; hole radius = (rootR - hubR)*0.33? If rootR-hubR= maybe 7.5, hole radius 2.5, edges safe. Need maybe use 4 holes. For third/fourth rootR~9.375, hubR 1.5, mid 5.4, radius 2.6. Holes may make spokes thin.
For wheels with teeth, adding holes reduces mass. But if tooth count small and radius small (escape 1.875 root 1.43, hub .35, holes maybe tiny 0.2). Use holes if rootR > 3. Else solid.
Need `createWheelGeometry(teeth,pitch,module,thickness,hubR,holes)`: build outer Shape with gear outline, add holes, then holes for hub? Hub as separate cylinder? Could make central hole (hub). Use Shape hole at center radius hubR. Then spokes. But for meshing pinion/hub separate? We can add hub as separate cylinder mesh for strength? Part one mesh only; central hole would show background. Better solid hub? In watch wheel has hub with arbor. Could create geometry with teeth ring and hub, but if central hole, add a hub cylinder as child? That makes part group/multiple meshes. But parts count maybe. Alternatively do not cut center hole; solid disc with circular holes leaving hub solid. Outer shape has no central hole. Use holes for spoke gaps but hub solid (no center hole). Good.
For ring balance wheel: outer radius, inner radius ring with 4 spoke holes? Actually to have spokes, create outer circle shape, add 4 circular holes leaving ring and spokes and hub solid. But balance rim tube maybe smoother. Use TorusGeometry simpler, but single mesh torus no spokes. Requirement balance wheel with smooth rim okay. Could be torus plus maybe not. It says wheels with spokes not solid discs; for balance smooth rim acceptable. Use torus. But if balance part only torus, no hub/arbor. We can add balance staff cylinder separate named `balance_staff`? Not required but can. Need balance_wheel named. Maybe create balance wheel as extruded ring with spokes for single mesh: outer circle radius R, inner circle radius R-0.8 (rim thickness 0.8), and 4 holes for spokes? Actually ring with 4 holes around leaves 4 arms connecting hub to rim. Let's use gearShape with teeth=0? No. We can create custom ring wheel: Shape outer circle, holes: central hub? To have spokes, use 4 large circular holes inside annulus? Hmm if central hub solid and annulus rim with 4 gaps (rectangular holes) between hub and rim. Use outer circle radius R, add 4 holes that extend from hub to rim? Holes shape can't touch boundaries? Need leave spokes. Could approximate by creating Shape with outer circle, holes as rectangles connecting inner? Shape holes cannot intersect outer. Better use `Shape` with outer circle and 4 smaller circular holes leaving rim and arms, no center hole; it's a solid disc with 4 round holes -> not spokes? It has hub and rim connected by arcs. Good enough for balance? Could be smooth rim ring? If inner radius large, holes maybe. Simpler: balance_wheel = TorusGeometry radius R, tube 0.6, then add spokes as separate named `balance_spoke_1` etc? But balance wheel as group? Not. Could add torus only, acceptable "smooth rim". It won't have spokes but requirement says wheels with spokes except balance maybe. It says "Wheels with spokes (crossings), not solid discs; the balance wheel with screws or a smooth rim". Smooth rim is okay. Balance torus. Need attach hairspring/stud. Could also add 4 spoke cylinders as separate parts not required; unique names can be added. If they are parts, count. But then balance axis group contains torus `balance_wheel` and spokes; OK. They are separate meshes. The balance wheel overall group rotates, parts names okay. At least 40 meshes includes spokes maybe. But requirement "each part" maybe one mesh per part? Not strict.

For train wheels use gear geometry with holes. For barrel, mainspring_barrel: large gear with maybe holes? Mainspring barrel is drum with teeth. Use gear geometry with solid? Barrel should hold mainspring; could be cylinder with gear teeth? Use gear shape solid or with holes. Use `gearGeometry(72, 9, m, 1.0, false)` maybe solid (drum). Could add mainspring inside: Archimedean spiral tube inside barrel. Named mainspring. Barrel radius 9; spring outer radius maybe 7.5, thickness 0.25. Spiral flat in barrel. Place at y 0.0. As barrel rotates, spring rotates? Yes. Could also animate coil? Static fine.
Arbor: cylinder along y through barrel/center? Requirement one arbor. Which? Real arbor for barrel? Put vertical cylinder inside barrel named arbor. It rotates? The mainspring barrel arbor rotates inside barrel maybe not same. But static. Could make arbor fixed? In hand wound, barrel rotates. Let's make arbor child of barrel group rotates. But name arbor. Good.
Ratchet wheel and click: place on top of barrel axis. Ratchet wheel gear radius maybe 4, teeth 30, y=0.7? Click small lever fixed above, rotates? Could set click not in parts? named click.
Crown/stem/setting lever: place at barrel side. Crown at x = barrel.x - barrel.radius - 2.5, stem cylinder from crown to barrel. Setting lever near center between barrel and center? Use simple shapes.
Bridges: train bridge covering third/fourth/escape/pallet? Balance cock covering balance. Need shapes with holes for jewels. Create from rounded rectangle/polygon. Use ExtrudeGeometry with holes. For train bridge, shape maybe covers x 5..25, z -8..10. But need not exact; use `createBridgeShape(points)` and holes at axes. Add bevel. Material stripe. Name train_bridge. Add screws on bridge as separate parts.
Balance_cock: shape covering balance, maybe arc. Use circular/rounded shape with hole for balance jewel and stud. Extrude.
Main plate: large rounded shape or cylinder. Use circle with holes for pivot jewels? Need perlage. Could use circle radius 21, center (4,-1), thickness 0.6, top y=-0.7. But wheels at y=0 above. Use holes for jewels? Holes through plate for pivots? For bridge jewels? Not necessary. But perlage texture. Use `CircleGeometry` with texture? Need plate with thickness and edge. Use CylinderGeometry radius 21, height 0.5, radialSegments 96. Material with perlage map. Name main_plate. Add a second plate? Requirement main plate and bridges plural? We'll have main_plate, train_bridge, balance_cock, maybe escape_bridge. Count bridges includes train_bridge, balance_cock, escape_bridge? "the main plate and the bridges" plural. Add `train_bridge`, `balance_cock`, `escape_bridge` maybe. That adds. Good.
Escape bridge near escape, balance cock near balance. Need shapes? Use simple boxes/cylinders with stripe. But can extrude rounded rectangles with holes. Simpler create `roundedRectShape` and extrude. But bridges should have holes for jewels. We'll use holes at axes.

Need jewel positions. 17 jewels: 2 train wheel pivots? Usually 7 train jewels, pallet jewels 4? In balance, impulse pin etc. We'll place at all pivot axes (barrel, center, third, fourth, escape, pallet, balance) two each: 14, plus pallet stones 3? plus balance impulse? Need 17. Simpler: Place two jewels for main axes (barrel top/bottom, center top/bottom, third, fourth, escape, pallet, balance) = 14. Plus 3 extra at setting lever/pallet/balance? Name jewel_8? Need unique 17. We'll define an array `jewelPositions` with 17: each axis lower and upper, plus 3 extra. Need place in plate/bridges. Lower y = -0.4, upper y = 0.55 or 1.1 for cock. Jewel small cylinder radius 0.35, height 0.18. Chatons around each? We can add chaton cylinder radius 0.55 height 0.08 brass named `chaton_i`. Not required but nice. If chatons push parts count. Use same loop. Ensure jewel names exactly jewel_1..17. If chaton names `chaton_1` etc unique.

Need screws named screw_1... screw_n. Use screw geometry with slot. Place on bridges and balance cock. Maybe 10.

Need labels target parts: center_wheel, third_wheel, fourth_wheel, escape_wheel, pallet_fork, balance_wheel, mainspring_barrel, hairspring, cannon_pinion, hour_wheel, minute_wheel, main_plate, train_bridge, balance_cock, crown. Could add ~15 labels. Text size maybe. Need not in parts.

Need camera framing. Movement extends maybe x -14 to 25, z -12 to12. Center approximate (5,-1). Use camera position (14, 28, -26)? Looking at (5,0,-1). Distance ~38. FOV 35. OrbitControls target (5,0,-1). Enable damping. Camera above front (positive y and maybe -z). In three, +y up, movement x-z. Front maybe negative z? We'll choose camera (18,28,-28). Controls target (5,0.5,-1). min/max distance.
Need shadows: renderer.shadowMap.enabled=true, type PCFSoft. Key light directional cast shadow. Fill, rim. Ground? No ground, dark background. Shadows need receiver; main plate receiver. Bridges cast/receive. Could add black background scene.background = 0x050507. Maybe no ground.
Light setup: ambient low, key DirectionalLight white intensity 3 from (10,30,5), castShadow shadow mapsize 2048, camera bounds maybe -40..40. Fill DirectionalLight intensity 0.4 from (-20,15,-10). Rim light from behind (-10,12,30) intensity 2. Spot? Use RectArea? No addons? Could use SpotLight. Directional shadows okay.
Material metalness with env. Need not black.

Need canvas textures functions. Ensure createTexture returns CanvasTexture with colorSpace? In three r150+: `texture.colorSpace = THREE.SRGBColorSpace` for color maps; roughness/bump maybe NoColorSpace? We can set map colorSpace. For strict types, `THREE.SRGBColorSpace`. Use if available. For bump/roughness, set `texture.colorSpace = THREE.NoColorSpace` maybe exists? In r160 `THREE.NoColorSpace`. To be safe, use `THREE.SRGBColorSpace` only for color maps. `CanvasTexture` constructor. Wrap.
Stripe texture: create canvas 1024x1024. Draw base gray #aaa, vertical stripes with linear gradient alternating, horizontal bands? Geneva stripes are curvy. Draw vertical arcs: for x bands, gradient. Use stripes across diagonal? Bridge texture orientation. For `map`, color light. Use bumpMap separate same texture with lower contrast.
Perlage: canvas 1024; base #888; overlapping circles: loop grid, arc radius 40, stroke darker, fill subtle. Use random? Could create deterministic. Draw many arcs with alpha. Use for bump and roughness. For color map maybe dark.
Engraved text: create canvas 2048x1024 transparent, draw text. Use `ctx.font = 'bold 120px sans-serif'`; no network font OK. Text alpha. Sprite? Use MeshBasicMaterial with `map: texture, transparent:true, opacity:0.85, depthWrite:false`. It may need `blending: THREE.NormalBlending`. For engraved darker maybe color black. Place plane on bridge at y slightly above.
Bridge geometry UV: For decal plane easier. Plane size maybe bridge width.

Need `tsc --strict` compile. Need ensure no unused? Not error unless noUnusedLocals? strict does not include noUnusedLocals. Good.
Need avoid implicit any in callbacks. Use typed function args.

Need handle imports: In TS, import from 'three/addons/...' may require `moduleResolution: node` and types. Usually OK. Could use `.js`.
Need use `document.body` and `window` with `(window as any)`.
Need no external assets. Canvas allowed.

Potential issue: `RoomEnvironment` constructor no args; PMREMGenerator.fromScene. If using composer? Maybe not.
If no composer, simpler. But macro DOF not mandatory. Use renderer.render. We can mention? Need only code.
Need shadows and materials with env. Good.

Let's design code structure:
```
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// helpers canvas textures
function makeCanvas(w,h) {...}
function stripeTexture(): THREE.CanvasTexture {...}
function perlageTexture(): ...
function textTexture(text): ...
function screwShape? etc
function createGearShape(...): THREE.Shape
function createGearGeometry(...): THREE.ExtrudeGeometry
function createWheelGeometry(...): THREE.ExtrudeGeometry
function createRingWheelGeometry(...)?
function createPalletForkGeometry(...): ExtrudeGeometry
function createHairspringGeometry(): BufferGeometry maybe static
function createLabelSprite(text): THREE.Sprite
function addLabel(text, target, offset)

// scene setup
const scene = new THREE.Scene();
...
const renderer = new THREE.WebGLRenderer({antialias:true});
...
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
renderer.shadowMap.enabled=true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
scene.background = new THREE.Color(0x050507);
// env
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
pmrem.dispose();

// materials
const brass = new THREE.MeshPhysicalMaterial({...});
const brassBridge = ... with stripe map, map color
const rhodiumPlate = ... perlage
const steel = ...
const bluedSteel = ...
const gold = ...
const jewelMat = ...
const blackMat = ...

// parts array, helpers
const parts: THREE.Object3D[] = [];
function addPart(mesh: THREE.Mesh, position?, layer?) {mesh.castShadow=...; mesh.receiveShadow=...; mesh.position.copy(position); scene.add? Maybe add to groups. parts.push(mesh); return mesh;}
function createMesh(name, geo, mat) {...}
```
Need parts positions maybe local in group. If we add part to group, position local. For explode, use base world position? `explode` needs update part.position local. If part is child of group, moving local offset may be affected by group rotation. That's bad: wheel groups rotate, explode offset would rotate with group. Need parts as direct children of scene (or non-rotating parent) to apply explode world. But wheels need rotation around axis. We can have axis group (not named in parts) rotate, with mesh part child. Explode mesh local offset will rotate with axis if part is child. We need explode parts in world positions. Options:
- Parts are direct children of scene, and we set their position to axis world + explode offset; rotation.y = state+phase. For composite wheels single mesh no child, easy. For hands, children of rotating group would rotate. If parts direct, set hand rotation separately. For hairspring dynamic. Labels use world.
- If part child of rotating group, explode offset not world. Could set part.matrixAutoUpdate? No. Better: Keep all parts as direct scene children. Axis groups only for parts? But requirement parts array with meshes; they can be scene children and rotate by setting rotation.y. For train wheel meshing, position world at axis. Good. We don't need groups except maybe label? Hands direct. Pallet direct. Cannon/hands direct. For hairspring direct. We can manually update rotation of each part from state. This is simpler for explode. But for parts that should move with an axis group (e.g mainspring inside barrel, ratchet, stem/crown maybe) we can update their rotations manually too.
- Need wheel and pinion separate parts at same position, different phase offset: set rotation.y=state+phase. Good.
- For center hand minute: minute_hand part direct at center, rotation.y=st.minute+phase orientation. It will rotate around its local origin; geometry origin at hand pivot. Good.
- For seconds hand on fourth: geometry origin at pivot. Good.
- For hour hand on hour wheel axis. Good.
- For hairspring attached to balance, set position base + explode offset, rotation? Dynamic maybe.
- For mainspring inside barrel, set position at barrel base+offset, rotation.y=barrelAngle+phase. Good.
- For click/setting lever fixed no rotation.
- For balance staff? Maybe part rotates with balance.

This means axis positions stored. Parts base positions world. Explode uses world offset. Good.

Need create parts with helper that adds to scene and parts array. For each mesh geometry origin at local pivot/center. For gears, origin at gear center (extrude geometry centered). Hands geometry origin at pivot; need create hand shape with pivot at origin and arm extending. Use ExtrudeGeometry shape drawn with pivot at 0. For seconds hand extends from origin to length along x; shape maybe.

Explode: after all parts created, store userData.basePosition = mesh.position.clone(); userData.explodeOffset. Then `applyExplode(f)` sets mesh.position = base + explodeOffset*f. It does not consider parent because direct scene.
For labels, update target world position: `target.getWorldPosition` (mesh). Since part direct, world position = base+offset.

Need state updates set rotations but not positions (except explode). For hands, if part direct, set rotation.y. For gears, set rotation.y = stateAngle + phase. But if part base position moved by explode, rotating around y local still vertical at exploded position. Fine.
For gears whose mesh geometry rotated to xz; rotation.y works. Need phase offset stored in userData.phase. Could set `mesh.userData.phase = ...` and `mesh.userData.angle = (s)=>...`? Simpler maintain object `animated: {part, type, formulaKey, phase, sign}`. But can just in updateMechanism set rotations explicitly for each variable.
Need many parts: use maps or named references.
Create variables: `centerWheel`, `centerPinion`, etc. But many. Use `const refs: Record<string, THREE.Mesh>` maybe.
```
const refs: Record<string, THREE.Mesh> = {};
function makePart(name, geo, mat, pos, cast=true){... refs[name]=mesh; ...}
```
Then in update: `const c = refs['center_wheel']; if(c) c.rotation.y = st.center + phase['center_wheel'];`
Need phase map for meshing: store `mesh.userData.phase = ...` at creation. Then generic for train parts:
```
const angleMap: Record<string, (st: any)=>number> = {
 mainspring_barrel: st=>st.barrel,
 center_wheel: st=>st.center, center_pinion: st=>st.center, third_wheel: st=>st.third, third_pinion: st=>st.third, ...
 cannon_pinion: st=>st.center, hour_wheel: st=>st.hour, minute_wheel: st=>-st.center/2, minute_pinion: st=>-st.center/2,
 second_hand: st=>st.second, minute_hand: st=>st.minute, hour_hand: st=>st.hour,
 balance_wheel: st=>st.balance, hairspring: st=>st.balance, pallet_fork: st=>st.pallet,
 mainspring: st=>st.barrel, ratchet_wheel: st=>st.barrel, arbor: st=>st.barrel
};
for name, angle: part.rotation.y = angle(st) + (part.userData.phase||0)
```
Some parts should not rotate: click, setting_lever, stem/crown? Crown/stem rotates maybe not. Could leave fixed.
Need for hairspring also scale. Add special.
Need for balance wheel maybe rotate full balance; for hairspring maybe `balance*0.65`.

But if a part like minute_wheel and minute_pinion share name? We can name `minute_wheel` and `minute_pinion`. Use angleMap for both.

Need meshing phases: compute after positions. Create helper `phaseForDriver(axisA, axisB, teethA=...)`? The phase only depends contact direction. Use `Math.atan2(b.z-a.z,b.x-a.x)`. For driver offset = φ. For driven offset = φ+π - Math.PI/teeth.
For pinion driven, teeth = pinion teeth. For wheel driven, teeth = wheel teeth.
Need set mesh.userData.phase. For pinion that is driven and separate wheel driving, use different phases for each mesh.
For gear geometry, teeth center at local angle 0. But if we add holes/shape, first tooth center still at 0? Yes.
Need for gear shape with `start`? no.

Need placement positions exact:
Define module = 0.24? Let's choose 0.25. Thickness: gears 0.35, pinions 0.45? They share same y, pinion maybe wider. y = 0.0. Barrel drum thickness maybe 1.2, center y=0.0? If barrel bigger, keep centered y=0.0. Train bridge above y=0.75. Balance cock y=1.35.
Coordinates:
```
const m=0.25;
const wheelData = {
 barrel: {teeth:72, radius:m*72/2}, //9
 center: {teeth:80, pinion:12, radius:10, pinionRadius:1.5},
 third: {teeth:75, pinion:10, radius:9.375, pinionRadius:1.25},
 fourth: {teeth:80, pinion:10, radius:10, pinionRadius:1.25},
 escape:{teeth:15, pinion:8, radius:1.875, pinionRadius:1}
};
const barrelPos = new THREE.Vector3(-wheelData.barrel.radius - wheelData.center.pinionRadius, 0, 0);
const centerPos = new THREE.Vector3(0,0,0);
const angleC2T = Math.PI*0.25;
const thirdPos = center + dir(angleC2T)*(center.radius+third.pinionRadius);
const angleT2F = 0;
const fourthPos = third + dir(angleT2F)*(third.radius+fourth.pinionRadius);
const angleF2E = -Math.PI*0.45;
const escapePos = fourth + dir(angleF2E)*(fourth.radius+escape.pinionRadius);
```
Let's compute roughly above. Need maybe fourth overlaps center? angleC2T=π/4 -> center distance third=11.25. fourth at third+(10.625,0) => x=18.579 z=7.954 dist=20.21. With wheel radii center 10 fourth 10, gap 0.21, no overlap. Barrel radius9 to third 9.375 distance? barrel (-10.5,0) to third(7.954,7.954) dist sqrt18.45^2+7.954^2=20.07 >18.375 gap1.7. Good. Escape pos: angle -0.45π=-81°, x=18.579+11*cos(-1.4137)=20.67, z=7.954+11*sin(-1.4137)=-2.85. Good. Escape radius 1.875, fourth radius10 tangent. No balance? Set balancePos = escape + vector (1.2,-8.0)? balance radius maybe 6. Distance from fourth to balance: (19.47? actually escape 20.67,-2.85; balance 21.87,-10.85; diff from fourth 3.29,-18.8 dist19.1; radii 10+6=16 no overlap. Distance escape to balance 8.09; escape radius + balance radius 7.875, gap small. Could set balancePos = escape + (1.0, -8.6) = (21.67,-11.45); distance 8.66, gap0.79. Good. Pallet pivot between escape and balance: choose `palletPos = new Vector3(escape.x + 0.4, 0, escape.z - 5.2)` maybe distance from escape 5.2. But fork geometry arms to escape and balance. Need not exact. Place pallet at midway maybe (20.9,-7.2). Balance staff at (21.67,-11.45). Distance pallet to balance =4.4. Good.

Need balance cock above balance. Balance y maybe 0.75? Train y=0.0. Pallet maybe y=0.0? Real pallet stones interact with escape teeth horizontal at same y. Balance rim maybe y=0.6? Pallet fork maybe horizontal? Simplify all escapement at y=0.0? But balance wheel would interfere with fourth if same plane? Balance radius 6.2, distance to fourth 19, okay. Put balance y=0.7 to be above, hairspring y=0.85, cock y=1.3. Pallet y=0.0, balance roller/impulse pin not modeled. OK.

Need hands? If train at y=0, hands maybe on top y=0.9? Minute and hour over center; but balance at top may block? Since movement visible, hands on top of everything might obscure mechanics. Requirement hands? It says hands moves in small jumps. We can place hands on opposite side? The model plate horizontal; no dial side visible? Could put hands under plate? But visible? Better put hands on top of movement, small and translucent? Hmm. It says center carries minute hand, fourth carries seconds hand. Could add thin hands at top y=1.5 (above balance) but they'd rotate over movement, maybe block. But watch with hands visible. We can make hands slender and at y=1.6 above cock? But motion works under? Could be weird. Maybe place hands on underside? Not visible. But requirement not list hands but timing includes hands. We can create hands on a separate upper plane at y=2.2, thin, semi-transparent steel? They can be seen macro. They won't interfere with mechanics if thin. Minute hand over center extends over movement, hour hand extends less, seconds over fourth. At explode, separate.
But if hands over top, balance cock may be beneath. Fine. Could make them at y=1.6 with small opacity to not block too much. Or hide by default? They should move; include parts? Not mandatory but good. Add names minute_hand, hour_hand, second_hand to parts and angleMap. They might add to parts count.
Need hand geometry: create simple pointer shape: pivot hole and tapered arm. Use Shape with moveTo small circle? Simpler: use ExtrudeGeometry of a polygon. For minute hand length 18, hour length 11, seconds length 10. Draw shape in x-y plane, then rotate flat x-z. Use `shape.moveTo(-2,0); ...`? Need pivot at origin. Let's write createHandGeometry(length, width, tail): Shape points: [tail negative?]. Example: start tail at (-2, -0.8), line to (-2,0.8), (0,-0.7), (length,-0.4), (length,0.4), (0,0.7) etc. But shape should be symmetric around x. Let's design:
```
shape.moveTo(-tail, -width*0.35);
shape.lineTo(-tail, width*0.35);
shape.lineTo(0, width*0.8);
shape.lineTo(length, width*0.15);
shape.lineTo(length, -width*0.15);
shape.lineTo(0, -width*0.8);
```
Then maybe add hole? no. Extrude depth 0.1. Center at pivot at (0,0). Rotate x -π/2. Good.
Need second hand maybe with counterweight? same.
Material steel/blued. For seconds maybe steel, minute/hour blued or gold.

Need setting lever, click geometry: simple levers extruded.
- click: small shape triangle/lever, near ratchet at y=1.2? Fixed. Could rotate slightly with? Leave fixed.
- setting_lever: long thin box/shape near crown. Fixed.
- crown/stem: stem cylinder along x from crown into barrel. Crown gear axis x: make crown geometry maybe gear with teeth 30 radius 2.5, thickness 1.5, extrude along y then rotate z to axis x. Crown position at barrel.x - radius - 1.5, y=0? Stem cylinder from crown to barrel, radius0.4. Stem part fixed? Crown might rotate? Hand-wound crown rotates with stem but not needed. Could set crown/stem no angle. But watch is hand-wound; could rotate crown? Not measured. Could set crown rotation.x? We can update crown rotation.y? Axis x, if gear local axis y, rotated z, rotation? To rotate around x, need local? Simpler leave fixed.

Need pallet fork geometry: fork shape with pallet stones and impulse pin. Use ExtrudeShape:
Shape in x-z before rotation. At pivot origin, two arms to left/right? Actually fork from pivot extends toward escape (arms with pallet stones) and tail toward balance. Our coordinates: escape at (20.67,-2.85), balance at (21.67,-11.45), pallet pivot maybe (20.9,-7.0). Direction from pallet to escape = (-0.23, 4.15) roughly +z; to balance = (0.77,-4.45) -z. Fork arms to escape should extend +z, tail -z. Create fork shape centered at pivot, with tail in -y? Since local geometry before rotate: x horizontal, y vertical (will become z after rotate? Need consistent). If create shape in XY then rotate x -π/2, shape's y becomes z? Let's check: point (x,y,0) rotate -π/2 about x => (x,0,-y)? Actually rotation matrix: y' = y cos(-π/2)-z sin = 0? z'= y sin(-π/2)+z cos = -y. So positive shape y goes to -z. Could create with escape direction positive shape y? We can instead build gear geometry in x-z directly? For gear we used rotate. For custom shapes, easier to create shape in x-z by constructing ExtrudeGeometry then rotate? Could create Shape in x-y and use a helper `layFlat(mesh)` which rotates x -π/2. Then positive shape y maps to -z. So if we want fork arms to +z, draw arms at negative y. Or just use global rotation offset. Pallet fork local orientation can be set by userData.phase = Math.atan2(escape-pallet?) to align. But shape asymmetry (tail/arms) not rotationally symmetric. We can draw generic fork with arms in +y and tail -y, and set phase accordingly: if shape positive y maps -z, then to point to escape at +z, phase π? We can calculate.
Simpler: Build all custom shapes in x-z plane directly by creating geometry from Shape with x=local x, y=local z? ExtrudeGeometry always XY shape extruded along Z; we can rotate geometry by -π/2. Positive shape y becomes -z. If we define `layFlatGeometry(geo)` and then if need direction φ, set mesh.rotation.y = φ? For a symmetric-ish fork, maybe ok.
Better implement a function `makeFlatShape(shape)` that returns geometry with shape's x -> x, shape's y -> z directly by rotating X +π/2? Let's verify: rotate +π/2 about x: y'= -z, z'= y. point (x,y,0) -> (x,0,y). So positive shape y maps +z. Use geometry.rotateX(Math.PI/2) instead of -π/2. But extruded depth along z becomes y? If geometry after rotate, thickness along? For gear we used -π/2 to have thickness centered maybe along +y? If rotate +π/2, extrude depth (z positive) becomes y positive. Translate center before. OK. Let's use +π/2? Need gear teeth orientation not important. If positive shape y maps +z. We'll use `geo.rotateX(Math.PI/2)`. For flat plane, DoubleSide. For extrude centered, translate z=-depth/2 before rotate; thickness centered y. Good. Let's use +π/2 for shapes. Then gear first tooth center at shape angle 0 -> maps to +x? Shape coordinates x,y -> x,z. Tooth at angle 0 (x positive,y0) -> x positive, z0. Good. Positive tooth angle (counterclockwise in shape x-y) -> positive x,z? shape y positive maps z positive. Mesh rotation y positive rotates from +x toward +z? In three y rotation: point (x,z) after rotation angle θ: x'=x cosθ + z sinθ? Let's check rotation about y: [cos 0 sin;0 1 0;-sin0 cos]? Actually right-hand: positive y rotates z toward x? But in x-z plane with z positive, positive rotation maybe +x -> +z? For point (1,0,0), rotate.y π/2 gives (0,0,-1)? Let's recall matrix: x'=x cos + z sin, z'= -x sin + z cos. At θ=π/2, (1,0,0)->(0,0,-1). So +x goes to -z. Our shape y positive maps +z. Tooth center angle positive (shape y) is +z, but mesh rotation positive moves +x to -z; phase formula using atan2(z,x) assumes positive angle direction from +x toward +z. But Three.js rotation about y positive is opposite if looking from +y? Need define coordinate convention. In Three.js, looking down +y (from above, y positive toward viewer? camera at +y looking down, screen x right, z? If camera above looking down -y, x right, z maybe up? Hard). We can define phase formula based on actual rotation direction: A tooth centered at shape angle α in geometry x,z. Mesh.rotation.y = θ transforms geometry direction α? The world angle of initial vector at geometry angle α (x=cosα,z=sinα) after rotation θ: x'=cosα cosθ + sinα sinθ, z'=-cosα sinθ + sinα cosθ. This equals angle α - θ? Since cos(α-θ)=cosα cosθ + sinα sinθ; -sin(α-θ) = -sinα cosθ? Wait z' = -sin(α-θ)? If vector angle measured atan2(z,x): new angle = α - θ. So positive mesh.rotation.y decreases geometric angle. Thus if we set mesh rotation θ=phase, tooth center appears at world angle α_phase - phase. We want tooth center at contact direction φ (world angle). If geometry tooth centers at α = k*pitch + 0. Need θ = -φ (mod pitch) to put tooth at φ? Because world angle α - θ = α - θ. At α=0, world=-θ. Set -θ=φ -> θ=-φ. If using mesh.rotation.y=phase as before, contact φ should phase = -φ.
But maybe easier: use our own world angle formula consistent: define contact angle as atan2(z,x). Then for driver tooth center, set mesh rotation.y = -contactAngle. For driven gap, set rotation.y = -(contactAngle + π) + 0.5*pitch? Since world angle of gap center = θ? Geometry gap centers at α=pitch/2. World α-θ. Want gap world = contactAngle+π. θ = α - world = pitch/2 - (contactAngle+π) = -(contactAngle+π)+pitch/2. Equivalent `-(contactAngle+Math.PI)+Math.PI/teeth`. Good. For previous formula, signs flip.
Need ensure meshing relation still works if rotations are negative. State formulas signs maybe assume rotations as object.rotation.y? If we adjust phases with negative signs, but state angles in formulas are object rotation.y values. The physical relation in terms of actual mesh angle = α_geom - θ. If group θ = state+phase. Relation stateB = -k stateA. Does meshing phase constant with world angle signs work? We derived earlier using actual angle as object rotation. But if object rotation relation opposite to world tooth angle, the phase constants with negative contact may still work if consistent? Let's derive in world tooth angle w = -θ (if geometry tooth center at 0). For driver A: θ_A = stateA+phaseA. Need w_A = contactAngle at t0 -> phaseA = -contactAngle. For driven B gap: θ_B=stateB+phaseB. gap world = pitch/2 - θ_B = contactAngle+π -> phaseB = pitch/2 - (contactAngle+π). State relation θ_B = -k θ_A? Actually state formulas apply θ (object.rotation.y) maybe we set stateThird = -k stateFourth. If object θ relation is opposite of world tooth angles: w_B - w_A? Physical teeth mesh if w_B = -k w_A + const. Since w = -θ, if θ_B = -k θ_A, then w_B = -θ_B = k θ_A = -k w_A + const? It flips sign. Need ensure state formulas are in terms of object.rotation.y, but gear physical relation in object angles should be θ_B = - (N_A/N_B) θ_A? Let's see if object.rotation.y positive rotates gear tooth angle clockwise; external gear with θ_A positive rotates its teeth; for meshing, θ_B should positive? Example gears tangent x-axis. Gear A θ_A positive: tooth at +x moves to -z (clockwise from +y). Gear B tooth/gap must move? If B rotates θ_B positive, its gap at -x moves to +z? Contact moves maybe opposite? Physical relation in object angles likely θ_B = -(N_A/N_B) θ_A (same as world? because world angles w_A=-θ_A, w_B=-θ_B; physical w_B = -k w_A + C -> -θ_B = -k (-θ_A)+C => θ_B = -k θ_A + C' same sign). So θ relation remains negative. Good. Phases with negative contact constants should be consistent.
Let's define helper:
```
function driverPhase(contactAngle:number){ return -contactAngle; }
function drivenPhase(contactAngle:number, teeth:number){ return Math.PI/teeth - (contactAngle + Math.PI); }
```
Need test with A=(0,0),B=(d,0), contactAngle=0. Driver tooth world at +x: θ=0. Driven gap world at -x: geometry gap at α=π/N, world α-θ = -x angle π. θ = π/N - π. For N=10 θ=-0.9π. Good. At t=0. If A rotates +δ (θ_A=δ), world tooth moves to angle -δ. B θ_B=-kδ + phase. World gap angle = π/N - θ_B = π/N + kδ - phase = (π/N+π)+kδ = contact(π)+kδ. As A contact tooth moves clockwise (-δ), B gap should move? pitch distances: B rotation world =? Seems okay.
But state formulas: fourth positive? Object θ positive. In formulas, fourth positive. For fourth->escape, escape negative. Good.

Need choose contact direction: atan2(zB-zA,xB-xA). For meshing with gear rotations. Need if using gear geometry teeth at angle 0 in local x-z before mesh rotation. Our gearShape first tooth center at angle 0 in XY, after rotate +π/2 tooth at +x. Good. If using -π/2, tooth at +x? shape y -> -z but x same; tooth center still +x. But positive shape y maps -z, world angle convention changes. We'll use +π/2. Need ensure extrude geometry center and flat: `geo.translate(0,0,-depth/2); geo.rotateX(Math.PI/2);` After rotate, original extrude along +z becomes +y? For a point (x,y,z=-d/2), after rotate: x, y' = -z = d/2, z'=y. If y shape maps z. Top at shape y? Not important. Thickness centered y.

Need for gearShape with holes: Use Shape holes as THREE.Path circles. Need ensure winding? Shape holes can be clockwise? Three handles. We'll use `.absarc`? Simpler Path with `absarc(cx, cy, r, 0, Math.PI*2, true)` clockwise maybe.

Need createGearShape function returns shape. Need for teeth=0? Balance wheel? Not use.
Gear holes function:
```
function addGearHoles(shape, rootR, hubR, holeCount) {
 if(rootR <= hubR*1.8) return;
 const midR=(rootR*0.75 + hubR*0.25?)
 const r=(rootR - hubR)*0.32;
 const centerR=(rootR + hubR*1.2)/2?
 for i in holeCount: hole center at angle i*2π/count + π/count, radius centerR, circle radius r.
}
```
Need not too close to teeth: centerR + r <= rootR - 0.1; centerR - r >= hubR +0.1.
Choose centerR = (rootR + hubR)/2; r = (rootR - hubR)*0.32; safe.
For large rootR 9.37, hubR 1.5, centerR 5.44, r 2.52, outer 7.96 < root 9.37; inner 2.92>1.5. Good.

Need createWheelGeometry(teeth, pitchR, module, thickness, hubR, holeCount): shape from gearShape, add holes. If holeCount=0 no holes.
Need for barrel: holeCount 0 maybe, solid drum. Add central hub? Solid.
Pinion geometry: createGearGeometry without holes, small hub maybe. Use toothWidth pinion: tip narrow. For gearShape parameters: `add=module*0.35`, `ded=module*0.6`, `toothTipFrac`, `toothRootFrac`. For train wheel toothRootFrac maybe 0.35, tip 0.2. For pinion leaves maybe root 0.45, tip 0.12. Need robust.
Gear shape algorithm details:
```
function createGearShape(teeth:number, pitchR:number, toothH:number, tipFrac:number, rootFrac:number, pointed:boolean): Shape {
 const tipR=pitchR+toothH*0.5; const rootR=pitchR-toothH*0.6;
 const pitch=2π/teeth;
 const rootHalf=pitch*rootFrac;
 const tipHalf=pitch*tipFrac;
 const shape=new THREE.Shape();
 for i 0..teeth-1:
 const a=i*pitch;
 const p0x=Math.cos(a-rootHalf)*rootR, p0y=...
 if i==0 shape.moveTo(p0x,p0y); else shape.lineTo(p0x,p0y);
 shape.lineTo(Math.cos(a-tipHalf)*tipR, Math.sin(a-tipHalf)*tipR);
 shape.lineTo(Math.cos(a+tipHalf)*tipR,...);
 shape.lineTo(Math.cos(a+rootHalf)*rootR,...);
 // then to next p0 by loop lineTo
 shape.closePath?
 return shape;
}
```
But after last tooth, loop ends at a+rootHalf; Shape automatically closes to first p0 (root). Good. Ensure rootHalf < pitch/2, tipHalf < rootHalf. For teeth=8, pitch45°, rootFrac .4 ->18°, tip .15 ->6.75°, ok.
For escape wheel teeth? Real club tooth shape, but use gear teeth with tip narrow pointed. teeth=15.

Need createBalanceWheelGeometry: torus? Use TorusGeometry and maybe merge? We can create one Mesh torus. But if no spokes, okay. Maybe add inner hub/spokes separately as parts? Not necessary. But for parts count, maybe enough. Torus material steel. Need balance wheel with screws? Could add small screws on rim as parts? Not required. But smooth rim okay. If want screws, add 4 tiny cylinders named balance_screw_1..4? They would rotate with balance if separate direct parts; angleMap for balance? They are extra parts. Count more. Maybe not.

Need hairspring geometry: Flat spiral in local x-z around origin. Since shape geometry in XY maps to XZ with +π/2. Build spiral points in XY. Inner radius r0=0.5, outer radius r1=3.8 (balance radius? hairspring extends to stud). Turns maybe 5.5. Points N=600. For ribbon width w=0.06. Create Shape? We can use `ShapeGeometry` with shape as outer spiral then inner spiral reverse. Need construct:
```
const shape = new THREE.Shape();
for i=0..N: t=i/N; angle=t*turns*2π; r=lerp; x=cos* (r+w/2), y=sin*(r+w/2); if first moveTo else lineTo
for i=N..0: angle; r; x=cos*(r-w/2), ... lineTo
closePath
const geo = new THREE.ShapeGeometry(shape, 1);
```
But self-intersections if w large? w=0.07, radial spacing per turn maybe (r1-r0)/turns ~0.6, >w. Good. Geometry flat with normals? ShapeGeometry normal +z. After rotate +π/2, normal -y? It may be downward. Use DoubleSide.
Material blued steel: color 0x1f3a93, metalness0.4, roughness0.35, clearcoat, side DoubleSide, transparent? opaque. It will be thin plane; shadows maybe not cast. Set castShadow false.
Need attach outer end to stud. We can orient hairspring so outer end at some local angle. Static geometry outer point at angle turns*2π maybe. We can set its position at balance, rotation phase so outer end near stud. But breathing dynamic. For simplicity, use geometry with outer end at local +x? If turns*2π mod? Choose turns = 5, end angle 0? If turns integer, outer end at same angle as inner. Good. Outer at +x. Place hairspring mesh at balance center, rotation.y = -φ_to_stud? Contact? Stud position maybe (balance.x + outerR, balance.z). We'll place stud at (balance.x + 3.8, balance.z) (relative +x). If hairspring geometry outer end at +x, phase 0. Good. If balance rotation phase not? The hairspring rotates partially, outer may move. Fine.
Balance cock/stud above.
Dynamic breathing: update `hair.scale.set(s,1,s)` where s=1+0.035*Math.sin(2π*2.5*t) and rotation.y = -st.balance*0.5? But scaling moves outer; okay.
Need hairspring position maybe y=0.72, balance y=0.68.

Need stud part: small cylinder near hairspring outer end. Name stud. Fixed at (balance.x+3.8, 0.78, balance.z). It should be attached to balance cock, not rotate.

Need pallet fork geometry: Use shape. We'll create a fork shape symmetric-ish:
```
const s = new THREE.Shape();
const armLen=3.0, tailLen=3.5, armW=1.3, tailW=0.8, hubR=0.8.
// draw polygon around: start tail end, up tail side, arm1 outer, pallet1 tip, arm1 inner, center, arm2 inner, pallet2 tip, arm2 outer, back tail.
```
But simpler: create three boxes merged? Could use `THREE.Shape` union? Need one mesh. Let's design as extruded rectangle with V shape. Coordinates in XY (x horizontal, y depth; after flat maps x,z). Fork pivot at origin. Tail extends negative y? If balance is negative z, tail should negative y? Since positive shape y -> +z. We'll set phase later to point arms to escape.
Generic fork shape in local: arms extend +y? If we set phase to rotate local arms to contact. But shape has tail opposite; if arms to +y, tail to -y. We can set phase = driverPhase(angle from pallet to escape?) maybe +π/2. It may align.
Simpler make fork shape as two rectangular arms from pivot at angle ±60 deg to radius 4, tail rectangle opposite. Build outline manually? Let's do approximate:
```
function createForkGeometry(): ExtrudeGeometry {
 const s = new THREE.Shape();
 const R=3.8, armW=0.9, tailLen=3.8, tailW=0.8, hub=0.8;
 // points clockwise
 // tail end bottom: (0? -tailLen)
 // right arm outer: at angle 55deg + R
 // right arm inner: etc.
```
Could be messy. Alternative: use `THREE.Shape` circle hub and two boxes? Need single mesh; can merge geometries from addons. Maybe import `mergeGeometries` easier for complex parts. But more import. We can create group for fork? If group named `pallet_fork` and contains child meshes with empty names? It is an Object3D; parts array requirement "at least 40 separate meshes with unique names"; group not mesh? If add group to parts, not mesh. But could still be part, but it says meshes. Better merge. Let's import BufferGeometryUtils? `import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';` Could compile. But we can avoid by using simpler single-shape fork.

Let's design fork shape with outline. Let's draw in XY with local arms pointing up (+y). Fork has two arms from center to tips at (±armSpread, armLen), tail down (0,-tailLen). Use polygon around. Coordinates:
- Start at left tail side: (-tailW/2, -tailLen)
- lineTo (-tailW/2, 0)
- lineTo (-armSpread, armLen - armW/2)? Need arm shape.
Better arms are thin rectangles at angles. We can build using shape points around hub and arms. Simpler: use three cylinders merged manually? Maybe import mergeGeometries. Let's evaluate import risk: `three/addons/utils/BufferGeometryUtils.js` is standard. Use it for complex parts? It increases dependency but likely okay. Could also manually merge geometries by converting to non-indexed and concatenating attributes? More code. Use BufferGeometryUtils.
If import mergeGeometries, need strict types. Should be fine. Then create parts:
- pallet_fork: merge hub cylinder, tail box, two arm boxes, pallet stones? Use boxes/cylinders oriented flat.
- balance_wheel: could merge torus + spokes? But torus already.
- screw: can make shape with slot, no merge.
- bridge with holes: extrude shape.
- crown: gear geometry.
- stem: cylinder.
- hands: shape.
Could use merge for balance staff, hairspring? no.

But mergeGeometries requires geometries have same attributes. Box, cylinder, torus all have position/normal/uv. Torus has uv; fine. Need apply matrices before merge. Use `const geos: THREE.BufferGeometry[] = []; ... geos.push(boxGeometry.clone().applyMatrix4(matrix)); const merged = mergeGeometries(geos, false);` But mergeGeometries returns BufferGeometry|null. Strict: check null else fallback box. Good.
Need import. If not wanted, can avoid. Let's use merge because useful.

Parts with merged geometry names unique and single mesh. Good.
For pallet fork, local orientation before flat? We can build geometries in XY plane (flat) then merge, then rotate geometry x π/2. Use helper `flatGeometry(geo)`: after creation at z=0? Box geometries default centered 3D; we want thin in y? For flat XY, use BoxGeometry(width, length, thickness) where thickness in z; after rotate x π/2 thickness along y, width x, length maps z. For cylinders vertical? For hub pivot cylinder should be along y (axis vertical). If created after flat? Let's build in 3D coordinates directly in x-y (x,z after flat?) Hmm.
Maybe for custom flat parts, build in x-z directly by using geometries oriented: box with size (width, thickness, length) at y=0. Then no rotate needed for flat? But shape extrude helper uses XY->XZ. For merged parts, easier build directly in x-z plane with vertical y thickness. Use BoxGeometry(width, thickness, length) for arms. Cylinders default axis y for hubs. Then apply translation. This directly makes flat movement plane. Great. For gear shape geometry uses helper rotate; no issue.
So `mergeGeometries` parts built directly in XZ with y thin.
Pallet fork: hub cylinder radius0.45 height0.6 at y=0 (or pallet y). Tail box width0.7, length arm length toward -z maybe. But orientation can be local; then mesh phase sets world orientation. Let's make arms +z, tail -z. Use BoxGeometry(x,y,z). Arms at angle? Use simple fork: tail box from z=-4 to -0.4; two arms boxes at z=0.4 to +3.5, x=±0.9. Merge with small connectors. Good. Set mesh position at pallet axis; phase maybe 0 to align +z to +z. If pallet pivot chosen such that escape direction is roughly +z, good. Escape vector from pallet (20.9,-7.2) to escape (20.67,-2.85) is (-0.23,+4.35) angle ~93°. Balance vector from pallet to balance (21.67,-11.45) is (0.77,-4.25) angle ~281° (-79°), opposite-ish. Fork arms +z local; phase = -contactAngle? driver? Not driving. Use pallet angle = st.pallet + palletPhase where palletPhase = -Math.atan2(escape-pallet angle). For pallet flip, arms rotate ±0.2 around that. Tail local -z points to balance if phase aligns arms to escape. Good.

Crown/stem direct: crown knurled disk as gear geometry? Gear geometry rotated flat? Crown axis horizontal along x, not vertical. If we create cylinder default axis y and rotate z π/2 to x. For knurl use torus? Simpler crown: CylinderGeometry radius2.2, height1.6 radialSegments30; material steel; add small boxes around? Could merge 16 boxes around perimeter to make knurl. Direct orientation: crown axis x: create CylinderGeometry(radius, height, radialSegments) axis y, rotate z π/2. Knurl boxes: around x axis, positions along circumference, dimensions thickness in radial etc. Merge with cylinder after matrices. Good. Stem cylinder axis x: CylinderGeometry radius0.35, height length, rotate z π/2, translate. Setting lever: box thin maybe with bend; merge.

Screw geometry with slot using Shape extrude? Create directly: CylinderGeometry head radius0.45 height0.25; slot cut? Use shape with hole extrude along y: Circle Shape radius0.45, rectangular hole length0.9 width0.12. Extrude depth0.25 along z then rotate? Simpler: Use merge: head cylinder + two boxes? But to show slot, can place a thin dark box as separate? Need single mesh with material blued; can't make slot color. Use extrude shape with rectangular hole (through) and material blued. That yields hole. Then add a cylinder stem below? Merge cylinder stem with slotted head? Geometries same attributes; yes.
Function createScrewGeometry(radius, height, slotW, slotL): shape circle with rectangle hole; extrude along y; merge with cylinder stem radius*0.35 height*2 below? But if hole goes through stem? okay. Screw part direct. For screw orientation: if placed on bridge top, axis y. If on balance cock maybe vertical. Good.

Jewel geometry: cylinder radius0.3 height0.12. Could have chamfer? Use CylinderGeometry with radiusTop slightly larger? Use CylinderGeometry(r,r,h,20). For chaton: CylinderGeometry(r*1.7,r*1.7,0.07).

Bridges shapes: Need holes for jewels. But if holes align with jewels and axes. Use rounded rectangle shape with `holes` paths. Need compute world coordinates for holes in shape local. Since shape built before rotate +π/2: shape coordinates x=world x, y=world z. We'll define bridge shapes in world x-z coordinates. Then extrude and rotate +π/2. But if bridge is large and not axis-centered, geometry origin? If we translate geometry to world, we can create mesh at origin? Simpler: Build geometry in world coordinates (shape coordinates = x,z), rotate to xz, then do not translate; mesh position 0? But explode offset uses position. If mesh geometry vertices already at world positions, mesh.position=base? We want position at center? For explode, we need part position. We can set mesh.position = world center of bridge and geometry centered local. Better build shape centered local, rotate, set mesh position to bridge center. But holes must be local positions relative to bridge center. Use helper `makeBridgeShapeFromWorld(outerPoints, holesWorld, center)` subtract center.
Or build bridge geometry in world coordinates and set mesh.position = (0,0,0) for assembled; explode would need offset from world? If mesh.position=0 for all, explode directions cannot use base xz. Could set userData.basePosition=world center, but geometry not at mesh origin; explode position change shifts whole geometry from 0 by offset, okay. But basePosition not actual geometry location; still okay. But labels using world position would not get actual center. Better center geometry at local origin.
Create shape by taking points world, subtract center.x, center.z. Holes subtract center. Extrude rotate. Set mesh.position = new Vector3(center.x, y, center.z).
`roundedRectShape(w,h,r)` centered at origin. But for irregular bridge, use rounded rect around bounding box and holes. For train bridge, center maybe average of third/fourth/escape axes; width/height enough to cover.
Train bridge: cover axes: third (7.95,7.95), fourth(18.58,7.95), escape(20.67,-2.85), pallet(20.9,-7.2), maybe center? Not center. Center of bbox ~ (16,-1). w ~ 18, h~16. Need holes for third, fourth, escape, pallet. Also maybe center? not. Use rounded rect w=19,h=17.
Balance cock: center around balance (21.67,-11.45), w=16,h=14, holes for balance jewel and stud. Need cover escape bridge? Separate.
Escape bridge: center around escape/pallet, maybe smaller, holes escape/pallet. Could overlap train bridge. Use train_bridge plus balance_cock only? Requirement bridges plural, can use train_bridge, escape_bridge, balance_cock. Place escape_bridge near escape and pallet, but overlaps train? Fine.
Main plate: cylinder radius? center (5,-1.5) radius 20. Need holes for jewels? Use CylinderGeometry no holes.

Need labels offsets maybe above parts. Use world position + (0,2,0) plus small.

Need __ready after first frame: in loop after render if !ready set.

Potential issue: `renderer.setAnimationLoop` callback param time is DOMHighResTimeStamp. Use `const delta = (time - last)/1000; if (delta<0) ...`.

Need `window.__watch` reset and state. Need expose parts. The parts array includes objects with name. Ensure all names non-empty. Helper sets. For chatons, screws, labels not in parts maybe but names? If not in parts okay.
Need at least 40 separate meshes with unique names. Let's count planned parts in parts array:
1 main_plate
2 train_bridge
3 escape_bridge
4 balance_cock
5 mainspring_barrel
6 mainspring
7 arbor
8 ratchet_wheel
9 click
10 setting_lever
11 crown
12 stem
13 center_wheel
14 center_pinion
15 third_wheel
16 third_pinion
17 fourth_wheel
18 fourth_pinion
19 escape_wheel
20 escape_pinion
21 pallet_fork
22 balance_wheel
23 hairspring
24 stud
25 cannon_pinion
26 minute_wheel
27 minute_pinion
28 hour_wheel
29 second_hand
30 minute_hand
31 hour_hand
32-48 jewels_1-17 (17) total 48
49-60 screws? We'll add at least 6 screws named.
50+ chatons maybe if push, could be many; not necessary but nice. If add chatons in parts then count huge. Need unique names; OK. But if chatons push, explode? Could include or not. If not push, labels not. Parts array only specific parts? Requirement includes screws and main plate etc; chatons not required. Let's push jewels and chatons? Chatons around jewels are parts, but 34 extra. At least 40 satisfied. But pushing many small parts with explode generic; fine. However names unique `chaton_1..`. They are separate meshes. It increases update loops but okay. The parts array then 17 chatons + 17 jewels = 34. Plus others 60+. That's okay. But maybe performance? fine.
Could not push chatons to keep simple. But "golden chatons around ruby jewels" suggests visible parts, not necessarily parts list? Requirement parts includes "the main plate and the bridges, and the screws" not chatons. We can still push chatons or not. If not push, they are meshes but not in parts; requirement parts list is minimum, not necessarily exhaustive? It says Parts (window.__watch.parts: an array ... includes...) maybe all parts? To be safe, push chatons too. But then all parts need unique names and explode. We'll push chatons named `jewel_chaton_i` or `chaton_i`. Unique. Good.
Screws: create 10 named screw_1..10 and push.
Extra: labels are not parts.

Need all parts named unique non-empty. For merged geometry meshes, use `makePart`.
Ensure no duplicates: center wheel, pinion etc. Good.

Need positions of jewels. Let's define axes positions list:
- barrel lower/upper? barrel y 0, but jewels at y ±? Barrel arbor pivot lower in main plate y=-0.45, upper in bridge? There may be barrel bridge? We don't have barrel bridge, but can place upper jewel at y=1.0 maybe floating? Or in ratchet? Real has barrel bridge. We can add `barrel_bridge`? Could but more. Upper jewels for barrel maybe attached to ratchet/bridges? Could just place at y=0.9 as a jewel. Fine.
Axes for 7 jewels: barrel, center, third, fourth, escape, pallet, balance -> 14. Need lower and upper:
lower jewels in main plate y=-0.45, upper jewels in bridges y=0.75 (or balance cock 1.3 for balance). Pallet lower? pallet axis lower maybe y=-0.45, upper in pallet bridge maybe y=0.75. Balance upper in balance cock y=1.25, lower y=-0.45? Actually balance staff lower pivot in plate? yes.
Need 3 extra: pallet stones? We can name jewel_15,16,17 at pallet fork arms and impulse pin? Place on pallet_fork? Since part fixed but rotates with pallet? If jewels rotate with fork, should set angleMap to pallet? Jewel parts not in angleMap? We can include `jewel_15` etc angle pallet+phase? But they are separate; simpler fixed near fork. Not important.
List jewelPositions array of {name,index,pos,y,chaton=true, layer}. We'll loop i=0..16.
Coordinates from axes variables. Let's define after axes:
```
type JewelDef = {axis: THREE.Vector3, y:number, chaton:boolean};
const jewelsDefs = [
 {axis:barrelPos,y:-0.45}, {axis:barrelPos,y:0.8},
 {axis:centerPos,y:-0.45}, {axis:centerPos,y:0.8},
 {axis:thirdPos,y:-0.45}, {axis:thirdPos,y:0.75},
 {axis:fourthPos,y:-0.45}, {axis:fourthPos,y:0.75},
 {axis:escapePos,y:-0.45}, {axis:escapePos,y:0.75},
 {axis:palletPos,y:-0.45}, {axis:palletPos,y:0.75},
 {axis:balancePos,y:-0.45}, {axis:balancePos,y:1.25},
 {axis:new Vector3(palletPos.x-1.4,y? maybe pallet stone), y:0.0},
 {axis:palletPos + stone offset, y:0},
 {axis:escapePos + (0.8,0,0.8), y:0}
]
```
But lower jewels for train are inside plate below y? Train wheel bottom at -0.175, plate top -0.45? Actually lower jewel y=-0.35 maybe inside plate. Set lower y=-0.32. Upper y=0.55 for bridges? But wheels top 0.175. Jewels small at 0.25. Let's set plate top -0.35; lower jewel y=-0.30; upper y=0.45. Balance lower y=-0.30, upper y=1.10. Pallet y=0? Use y=0.
Need chatons around jewels: for lower jewels maybe not visible; include.

Need main plate y: plate cylinder height 0.8, center y=-0.7, top -0.3. Main plate receive shadow.
Wheels y=0.0 (centered). Pinions y=0.0.
Train bridge center y=0.75 thickness 0.4? bottom 0.55; above wheels. Escape bridge y=0.75 too. Balance cock y=1.35 thickness 0.4 bottom 1.15, above balance. Hands y=2.0? Could be above cock. But hour wheel/motion works near center y? We can put cannon pinion y=0.35 above center wheel; minute/hour axes maybe y=0.35? But motion works in dial side would be below. For visual, place them around center at y=0.5 above bridge? Might obstruct. Could put cannon pinion and minute/hour on top of center wheel at y=0.4, bridge holes? Fine. Hour wheel radius 4.5. Place minuteWheelPos from cannon: cannonPos=center (0,0,0), minute axis distance = cannon.radius + minuteWheel.radius (cannon radius 1.5, minute wheel radius m*24/2=3.0) => 4.5. Direction maybe -120°? Need avoid main bridge? Put minute at center + dir(135°) ( -3.18,3.18 ). Hour wheel meshes with minute pinion: minutePinionRadius=0.75; hour radius=4.5 => distance 5.25. Direction from minute maybe 60°? Place hour = minute + dir(60°)*5.25 => (-3.18+2.625, 3.18+4.547)=(-0.55,7.73). Could overlap third? Third at 7.95,7.95 radius 9.375; hour radius 4.5 distance ~8.53, sum13.875 -> overlap! Choose hour direction -150? from minute: (-4.547,-2.625) => (-7.73,0.55), distance center? okay; overlaps center wheel radius10? center wheel is part of center axis, but hour wheel on top? y=0.6 maybe overlap plane? It would overlap center wheel. Could put motion works below plate y=-1.2 hidden? But requirement visible? Not necessarily. Could simplify place minute and hour hands on cannon/hour but gears maybe on opposite side under plate, not visible. But parts explode show. If under plate, still parts. But for meshing visible? Maybe not required? "motion works 12:1 drive hour hand" visible? Might want visible. Could put them on top with smaller teeth module? Module 0.15? Hmm.
Real 6497 motion works on dial side below main plate; movement top view shows mechanics but dial side hidden. Since model movement lies plate horizontal, hands attached to cannon pinion under center? But hands visible from above? A watch movement with dial side up has plate, train below; no hands? Actually movement can be either side. Requirement likely wants motion parts visible. We can arrange motion works compactly with small module? Use same module? cannon radius 1.5, minute wheel 3, hour 4.5. They can be near center but may overlap center wheel because all at same y. But if put y above bridge (0.8) and center wheel y=0, no physical collision if different y; visually may overlap in top view but okay. Meshing requires horizontal distance exactly radius sum regardless y. If hour wheel overlaps center wheel in plan but at different y, it's okay. Use y=0.85 for motion works? But minuteWheel and cannon pinion meshing with cannon on center axis y=0.35? Need same y for teeth. Place cannon pinion y=0.0? If motion gears y=0.8, not mesh. Could put cannon pinion y=0.0 on center axis, minute wheel y=0.0? Then overlap. Could put cannon pinion and motion gears y=1.7 above everything; they mesh in plane, but center wheel below. Hands attached above. That is acceptable visually? It adds a top gear train. But cannon pinion must be driven by center wheel? In real cannon pinion on center arbor; if at y=1.7, connected by arbor visually? We can include center arbor? Not. But can set cannon pinion on center axis at y=1.7 and rotate with center. It's conceptually part of motion works.
Maybe put hands at y=1.7 as well. It might clutter but okay.
Could use smaller module for motion works to reduce size: moduleMotion=0.12. cannon 10 teeth radius0.6; minuteWheel 20 radius1.2; minutePinion5 radius0.3; hourWheel30 radius1.8. Distance small, less overlap. Requirement doesn't specify motion module. Use module 0.12. Then cannonPos center, minute axis distance0.6+1.2=1.8; hour distance0.3+1.8=2.1. Compact. Use positions:
minute = center + dir(150°)*1.8 = (-1.56,0.9)
hour = minute + dir(30°)*2.1 = (-0.64,2.05). Center wheel radius10 but y different? If all at y=1.7, center wheel at y=0, no collision. But minute/hour gears near center at y=1.7 will be above center wheel. Good. Hands y=1.7.
Cannon_pinion part at centerPos y=1.7, rotates center. MinuteWheel axis group direct? Parts direct: minute_wheel at minutePos y=1.7, minute_pinion same. Hour_wheel at hourPos y=1.7. Meshing phases with motionModule. State: minuteWheelAngle = -st.center * cannonTeeth/minuteWheelTeeth = -center*10/20=-center/2. hour = center/12. Relation minutePinion->hour: hour= -minute*minutePinion/hourTeeth = -(-center/2)*5/30=center/12. Good.
Phases:
- cannon(A)->minuteWheel(B): contact φ c->m, cannon phase driver, minute_wheel phase driven gap with minuteWheelTeeth20.
- minutePinion(A)->hourWheel(B): contact φ mp->h, minute_pinion phase driver (teeth5), hour phase driven gap teeth30.
Since minute_wheel and minute_pinion separate, independent phases.
Cannon pinion part rotates center; if also meshes with center? no.
Good. Use moduleMotion=0.12.

Need hour hand pivot at hourPos, not center! In real hour hand attached to hour wheel over center, concentric. Our hour wheel offset from center; if hour hand at hourPos, it rotates around offset axis, not watch center. That's wrong. Real hour wheel is concentric with center (hour hand shares axis). The gear train minute/hour offset is under dial; hour wheel mounted over center. If we place hour wheel offset, hour hand wrong. Need hour hand rotate around center. But hour wheel part could be at center axis (coaxial) with hands, but meshing with minute pinion? In real hour wheel is concentric but meshes with minute wheel pinion (internal? minute wheel on a separate arbor meshes with hour wheel's teeth; hour wheel is centered). It can be concentric with center while minute wheel offset. So place hour_wheel at centerPos (but different y to avoid center wheel) and minute axis offset. Need distance between minute pinion and hour wheel = minutePinion.radius + hourWheel.radius. If hour wheel concentric at center, minute axis must be at distance sum from center. We set minutePos accordingly using hour radius. Good! hourPos = centerPos. Let's design:
- hourWheel concentric at center, radius m*30/2=1.8, y=1.9 maybe.
- minuteWheel axis at distance hourWheel.radius + minutePinion.radius = 2.1 from center. Direction maybe 150°: minute=(-1.82,1.05).
- cannon_pinion at center, radius m*10/2=0.6, y=1.7; minute_wheel mesh driven by cannon at same minute axis? But minute axis distance for cannon->minute = cannon.radius + minuteWheel.radius=0.6+1.2=1.8, conflicts with hour distance 2.1. Minute wheel cannot both mesh with cannon at 1.8 from center and hour wheel at 2.1 from center unless minute wheel has two radii? Real cannon pinion meshes with minute wheel's teeth; minute wheel's pinion meshes with hour wheel. The minute wheel axis distance from center is determined by cannon+minute wheel pitch radii. Hour wheel concentric at center distance from minute axis determined by hour wheel radius + minute pinion radius. These must be equal. Need choose teeth/radii such that cannon.r + minuteWheel.r = minutePinion.r + hourWheel.r. With module same, radii proportional teeth: (cannon + minuteWheel) = (minutePinion + hourWheel). Our cannon=10, minuteWheel=20, minutePinion=5, hourWheel=30: sum 30 vs 35 not equal. Need satisfy. Let choose module same? Use motion module 0.12, choose teeth: cannon=8, minuteWheel=18, minutePinion=4, hourWheel=26? Sum 26 vs30 no. Need cannon + minuteWheel = minutePinion + hourWheel, and ratios: minuteWheelAngle=-center*cannon/minuteWheel; hour= -minute*minutePinion/hourWheel = center*cannon*minutePinion/(minuteWheel*hourWheel)=center/12 => cannon*minutePinion/(minuteWheel*hourWheel)=1/12. Need integers and sum condition. Let's solve. Let C=cannon, W=minuteWheel, P=minutePinion, H=hourWheel. Conditions: C + W = P + H. Ratio: 12 C P = W H. Need integers small. Try P=3, C=10: 360 = W H, and W = 3+H-10=H-7. H(H-7)=360 -> H~22, 22*15=330; H=24,17=408. P=4,C=12: 576=W H, W=H+4-12=H-8, H^2-8H-576=0 H~27.6. C=6,P=6:432, W=H? W=6+H-6=H -> H^2=432 not square. P=2,C=12:288, W=H+2-12=H-10, H=18? 18*8=144; no. Maybe use different module for meshes? We can choose pitch radii not strictly module? But requirement module for train not motion. Can pick radii manually: cannonR=1, minuteWheelR=2, distance=3. minutePinionR=0.8, hourWheelR=2.2, distance=3. Ratios: minute=-center*1/2=-center/2; hour= -minute*0.8/2.2= center*0.1818, need 1/12=0.0833. Not.
Real motion works: cannon pinion drives minute wheel; minute wheel pinion drives hour wheel. Center distance from minute arbor = cannon radius + minute wheel radius. Also = minute pinion radius + hour wheel radius. Choose real: cannon 12, minute wheel 30? minute pinion 12, hour wheel 84? sums 42 vs 96 no. Maybe hour wheel radius not concentric? Wait hour wheel is concentric with center, but minute wheel pinion meshes with hour wheel's teeth internally? If hour wheel is internal? In many watches, hour wheel is concentric and its teeth mesh with minute wheel pinion. The distance from center to minute arbor = hour wheel pitch radius + minute pinion pitch radius. Also cannon pinion meshes with minute wheel's teeth: distance = cannon pinion pitch radius + minute wheel pitch radius. These are equal because same arbor distance. In real tooth numbers may differ modules for the two gears? The minute wheel has two wheels of different module? It can have different diameters for its two meshes: one gear meshes with cannon pinion, another gear (minute pinion? actually minute wheel has teeth and pinion? Usually minute wheel has a wheel (teeth) and a pinion? It can have different radii for the two gears on same arbor, but same rotation. The two meshes distances from center are fixed equal, but radii sum equal. Need choose. Let cannon radius rC, minuteWheel outer radius rW, minute pinion radius rP, hour radius rH. Same rotation but rW and rP independent. Conditions: rC+rW = rP+rH = D. Rotation ratios: minute=-center*rC/rW, hour=-minute*rP/rH = center*rC*rP/(rW*rH)=center/12. Also D. Choose real numbers: C teeth maybe 10 radius moduleC; W teeth moduleW; P moduleP; H moduleH. Radii free. Choose rC=0.8, rW=1.8 => D=2.6. Need rP + rH=2.6, rC*rP/(rW*rH)=1/12 => rP/rH = (rW/(rC))*1/12 = 1.8/(0.8*12)=0.1875. Then rP=0.1875 rH; 1.1875rH=2.6 => rH=2.19, rP=0.411. Good. Use radii manual. Teeth with module maybe: rC=0.6? If module=0.12, C teeth10 r0.6. Need W r = D-C. Let choose C r=0.6, W r=1.5 => D=2.1. Need rP/rH = 1.5/(0.6*12)=0.20833. rP+rH=2.1 -> rH=1.7375, rP=0.3625. Use module for teeth: cannon 10 leaves r0.6, minute wheel teeth 25? r1.5 => module0.12. hour wheel radius 1.7375 -> if module0.15? teeth 23.17 not integer. We can choose hour teeth=23 radius=moduleH*23/2. But requirement toothed gear with teeth and pitch radius; can set pitch radius not module*teeth/2? It says use module per mesh e.g. Could set moduleH = 2*r/teeth; choose integer teeth=23, moduleH=0.151. OK. minutePinion radius 0.3625 leaves 6 => moduleP=0.1208. Fine.
Need ratios with radii: minuteAngle=-center*rC/rW=-0.4 center? Since 0.6/1.5=0.4 not -0.5. hour=-minute*rP/rH=0.4*0.3625/1.7375=0.08333 yes. Need state formulas use radii not teeth. We can store actual ratio.
But requirement "cannon pinion, minute wheel and hour wheel (motion works, 12:1)" no exact teeth. We can just compute angles with radii and set tooth counts approximate. Need meshing tooth pitch relation with rotations based on teeth counts. If pitch radii not exactly teeth*module/2? For correct gear relation, ratio of angular speeds = -pitch radii ratio = -teeth ratio if same module. If different modules, pitch radii/teeth not same but teeth angular relation? Gear teeth mesh requires tooth count ratio equals pitch radius ratio only if tooth sizes (module) equal. But if different modules per mesh, within a mesh, driver and driven modules same. For cannon->minute mesh: both moduleC/W? Use same module 0.12 for cannon C=10 r=0.6 and minute wheel W=25 r=1.5. Good. For minute pinion->hour mesh: minute pinion P=3? rP=0.3625 => moduleP=0.2417? hour teeth? Need same module for mesh. Choose hour teeth H=15? module=2*rH/H=0.2317. Need teeth integers with rP/rH = P/H (same module). And rP+rH=D, rC*rP/(rW*rH)=1/12. Let rC/rW = 0.4; need P/H = 0.20833. Also (P+H) moduleM2/2 = D. Choose P=5, H=24? ratio .2083. D=2.1 => moduleM2 = 2D/(29)=4.2/29=0.144827. Then rP=0.3621, rH=1.7379. Good. Use minutePinion teeth=5, hourWheel teeth=24, moduleMotion2=4.2/29≈0.144827. Good.
For cannon->minute: choose C=10, W=25? ratio .4, D=2.1 => module1 = 2D/(35)=4.2/35=0.12. Good.
Ratios: minute=-center*10/25=-0.4. hour=-minute*5/24=0.08333. Good. State formulas: minuteWheelAngle = -st.center * 10/25; hour=st.hour. For meshing phases with teeth counts 25 and 24. Great.
Positions:
hourPos=centerPos.
minutePos = centerPos + dir(φc2m) * (rC + rW)=2.1. Choose angle 150°.
For phase cannon->minute: driver cannon tooth, driven minute_wheel gap. minute_wheel part at minutePos. minute_pinion part same axis. phase minute_pinion driver for minute->hour: contact direction from minute to hour = atan2(center-minute). hour wheel driven gap.
But minute axis distance to center =2.1. Good. Hour wheel concentric at center radius1.738. It rotates hour angle. It will be above center wheel maybe y=1.8. Minute wheel y=1.8. Cannon y=1.6? For mesh cannon->minute, they need same y. Put cannon y=1.6, minute_wheel y=1.6, minute_pinion y=1.6? minute_pinion meshes with hour y=1.6, hour y=1.6. Hands y=1.75. Good.
Minute wheel radius 1.5, minute_pinion radius0.362, both on same axis. Good.

Need angleMap: `minute_wheel: st => -st.center*10/25; minute_pinion: same; hour_wheel: st=>st.hour; cannon_pinion: st=>st.center;`
For meshing phases: Need contact directions:
- cannon->minute: posC center, posM minutePos. driver phase for cannonPinion = driverPhase(φ), driven phase for minuteWheel = drivenPhase(φ, 25). But cannonPinion is a pinion with teeth=10; geometry tooth center at 0. Good.
- minutePinion->hourWheel: A=minutePinion teeth=5, B=hourWheel teeth=24; contact angle from minute to hour. driver phase for minutePinion = driverPhase(φ2); driven phase for hourWheel = drivenPhase(φ2,24).
Note hourWheel state relation with minute_pinion? stateHour = hour. stateMinutePinion=-0.4 center. Relation stateHour = -stateMinutePinion * 5/24. Since hour formula uses exact, yes.

Need meshing of hands? Hands attached to axes. Minute hand at center axis (not minute wheel axis) rotates center (minute angle). It might intersect motion gears; y higher. Hour hand at center axis rotates hour. Seconds hand at fourth axis rotates second.

Need balance cock holes and stud. Balance wheel position. Pallet fork position. Hairspring outer radius maybe 3.0 to stud. Balance radius maybe 6.0. Stud at balance + (4.2,0?) maybe outside. Balance cock covers.

Need explode compute with parts direct and groups? All parts direct scene. Great. But labels update using part.getWorldPosition; if part position = base+offset. For merged gears geometry origin at center (for gears) yes. For bridge geometry local centered at bridge center, mesh position bridge center. For hands origin pivot at axis. For screw geometry origin at screw head center? If mesh position at screw location. Good.

Need compute explode after all parts added. We need plateCenter for horizontal direction. `const centerOfMovement = new THREE.Vector3(5,0,-1.5);`
Generic explode offset:
```
function computeExplode() {
 for (const part of parts) {
   const base = part.position.clone();
   part.userData.basePosition=base;
   if (part.userData.explodeOffset) continue; // if manually set? maybe.
   const horiz = new THREE.Vector2(base.x-centerOfMovement.x, base.z-centerOfMovement.z);
   let dir = new THREE.Vector3(horiz.x, 0, horiz.y);
   if (dir.length()<1e-3) dir.set(0,0,-1);
   dir.normalize();
   let y = 0;
   if (base.y > 1.0) y = 1;
   else if (base.y > 0.4) y = 0.45;
   else if (base.y < -0.1) y = -0.8;
   // same-axis stacking: group by rounded xz
 }
 // Need separate same-axis parts: group after initial?
```
Better group by rounded xz. For each part, compute horizontal dir from center. Then group list. For each group count, assign y offsets by index. Also multiply by distance. But if a part has base.y=1.7 and group count 4, y offsets may spread. We want parts at same xz separated primarily y. Let's do:
```
const groups = new Map<string, THREE.Object3D[]>();
for part: key = round(base.x*10)/10 + ',' + round(base.z*10)/10; push.
for each list:
 const horizDir = normalize(base.xz - center) or fallback.
 for idx in list:
  const spread = (idx - (list.length-1)/2) * 2.5;
  const layerY = base.y*0.3; // maybe
  const dir = new Vector3(horizDir.x, layerY + spread, horizDir.y).normalize? If normalize, spread magnitude reduced. Better offset = horizDir.clone().multiplyScalar(magnitude) + new Vector3(0, spread + layerY*10, 0). But horizontal distance should maybe depend on base radius and y.
  const hDist = Math.max(18, Math.hypot(base.x-cx, base.z-cz)*0.35 + 18);
  const yOffset = spread + base.y*8? If base.y small, spread. For stacked parts, list includes jewels lower/upper and gears/hands at same axis, spread separates by 3. For many at center (center wheel, pinion, hour wheel, cannon, minute? minute not center) count maybe 7, spread ±7.5 good.
  offset = horizDir * (hDist) + new Vector3(0, yOffset, 0);
  part.userData.explodeOffset = offset;
```
If parts at center all explode horizontally same direction and vertical spread. For main_plate base center (5,-1.5) horiz dir fallback (0,-1)? y offset huge negative? Need override for plate/bridges.
Override map after generic:
```
const explodeOver = new Map<string, THREE.Vector3>();
explodeOver.set('main_plate', new THREE.Vector3(0,-22,0));
explodeOver.set('train_bridge', new THREE.Vector3(8,26,4));
explodeOver.set('escape_bridge', new THREE.Vector3(10,20,-8));
explodeOver.set('balance_cock', new THREE.Vector3(6,30,-8));
... etc
for [name, vec] apply override offset directly (distance at f=1).
```
Maybe generic offset for screws/jewels fine. For parts with same axis jewels, spread. For balance cock and jewels near balance, override? balance cock should move up/out, jewels near balance generic may move out/spread.
`explode(f)`: for part of parts: if base stored, `part.position.copy(base).addScaledVector(offset, f)`. If offset missing compute zero.
Need apply immediately when explode function called from window. Also if E animates, call setExplode? We'll define:
```
let explodeCurrent = 0; let explodeTarget=0;
function applyExplode(f) {...}
function setExplode(f) { f=clamp; explodeCurrent=f; explodeTarget=f; applyExplode(f); }
watch.explode=setExplode;
function toggleExplode(){ explodeTarget = explodeTarget>0.5?0:1; }
```
In loop animate: if (Math.abs(explodeTarget-explodeCurrent)>0.001) { explodeCurrent += (target-current)*Math.min(1, dt*3); applyExplode; } else if (target!=current) ...
If paused, should explode animate? It says E/button animate; likely yes even paused. So do independent.

Need keyboard E: `window.addEventListener('keydown', e=>{ if(e.key==='e'||e.key==='E') toggle; if 'p' toggle pause? });` Maybe add P pause.
Need UI button: create HTML button? Page no other HTML but we can append button. Requirement E key and button animate. Create button positioned absolute bottom-left, text "Explode (E)" and maybe pause. Add to document.body. No external styles? Use inline. Button click toggle. Pause button maybe.
Need no external fonts; button default.

Need strict TS for DOM: `document.body.appendChild(renderer.domElement);` OK. Button: `const btn = document.createElement('button'); btn.addEventListener('click', ...)`.

Need labels: Sprite depthTest false. Need label update each frame. Store array `{sprite, target, offset}`. Function:
```
const labelHolder = new THREE.Group(); scene.add(labelHolder);
function addLabel(text, target, offset){ const sprite=makeLabelSprite(text); sprite.position.copy(target.position).add(offset); labelHolder.add(sprite); labels.push({sprite,target,offset});}
function updateLabels(){ for label: target.getWorldPosition(v); label.sprite.position.copy(v).add(label.offset); }
```
But if target part rotates, getWorldPosition of mesh origin (center/pivot) good. For bridge target center. Sprite always camera-facing. Text texture size. `makeLabelSprite`: canvas 512x128, clear, fillStyle white, stroke? Draw rounded rect background semi-transparent black, text. Scale sprite: width 8 mm, height 2 mm maybe. `sprite.scale.set(12,3,1)`. Use depthTest false, transparent. Set renderOrder high. For many labels may clutter. Use small.

Need labels near main parts: center_wheel, third_wheel, fourth_wheel, escape_wheel, pallet_fork, balance_wheel, hairspring, mainspring_barrel, cannon_pinion, minute_wheel, hour_wheel, main_plate, train_bridge, balance_cock, crown, stem? Good.

Need materials and textures. Let's design functions:
```
function makeCanvas(w:number,h:number){ const c=document.createElement('canvas'); c.width=w; c.height=h; return c; }
function canvasTexture(canvas, color=false){ const tex=new THREE.CanvasTexture(canvas); tex.wrapS=THREE.RepeatWrapping; tex.wrapT=THREE.RepeatWrapping; tex.anisotropy=4; if(color) tex.colorSpace=THREE.SRGBColorSpace; return tex; }
```
For bump/roughness maybe NoColorSpace but setting SRGB maybe okay? Roughness expects linear; but no big.
Geneva stripes texture:
```
const c=makeCanvas(1024,1024); ctx.fillStyle='#8a8a8a'; fillRect; for i in 0..16: const x=i*64; gradient linear x to x+64: stops #666,#ddd,#777; fill rect. Also subtle horizontal? Add lines.
```
For bridge map color: maybe use stripe texture as map with color? If map is gray stripes and material color gold, map multiplies color. Good. Use same texture as bumpMap with bumpScale 0.005. But if map color gray, material color 0xd0d0d0? For gold, color 0xd7b866; map bright/dark. OK.
Perlage:
```
c=1024; fill #999; for y=0..step, x=0.., arc r=40 stroke rgba(60,60,60,.2), fill radial gradient? draw overlapping circles with arcs. Use two passes.
```
Use for plate bumpMap and roughnessMap. Color maybe `color: 0xcfd3d8` (rhodium). `map=perlageMap`? If color texture grayscale, use. Set `metalness=1, roughness=0.35, map=perlageColor, bumpMap=perlage, clearcoat=0.1`. Need textures repeat maybe 6.
Text texture: transparent canvas, draw text multiple? Use `ctx.fillStyle='rgba(0,0,0,0.75)'`, font, stroke? Engraved text could be dark. For decal plane, map textTexture with color 0x222222 transparent. If using MeshPhysicalMaterial? MeshBasicMaterial no lighting; engraved may look flat. Use MeshStandardMaterial transparent, roughness0.7, metalness0.2. Or MeshBasicMaterial black transparent. Use plane slightly above bridge, depthWrite false.
```
const textMat = new THREE.MeshBasicMaterial({map:textTex, transparent:true, opacity:0.8, color:0x000000, depthWrite:false});
const textMesh = new THREE.Mesh(new THREE.PlaneGeometry(w,h), textMat); textMesh.rotation.x=-Math.PI/2; // plane face up (default plane x-y, rotate -π/2 => face +y? default normal +z, rotate -π/2 normal +y? yes). Position above bridge.
```
But if plane x-y rotates -π/2, its width along x, height along z? default plane width x height y; rotate -π/2 y maps -z? Not important. Use +π/2? To face up, normal +y. Default normal +z. rotate x -π/2 maps z to y? Matrix: (0,0,1)->(0,1,0). yes. height y maps? y->? (0,1,0)->(0,0,-1). So height along -z. OK.
Need not in parts. Add to scene or as child? If not child of bridge, when bridge explodes text not move? We can make textMesh child of bridge mesh. But if child, part explode moves bridge and text. However bridge mesh is part; adding child with no unique name? It's a mesh in scene hierarchy but not in parts. Requirement parts array minimum; child not in parts but has name? It is part of bridge? Unique? Could name `bridge_text` not in parts, okay. But it will rotate with bridge if bridge rotates? Bridges don't rotate. Good. For explode, child moves with parent. But if bridge mesh is part, text child's world position updated. Fine. However when compute explode for parts, child not in parts. OK.
Add text as child of train_bridge? Need local position relative to bridge center and y. Since bridge part geometry centered at local, child position local (x offset maybe 0,y=0.25,z=0). Good.
But if train_bridge geometry has UVs? We are using text decal plane; fine.
Also maybe put text on balance_cock? Use one main bridge. Requirement engraved text on the bridge. OK.

Materials code details:
```
const envIntensity = 1.0;
const stripeMap = stripeTexture(); stripeMap.repeat.set(2,1); stripeMap.offset? 
const perlageMap = perlageTexture(); perlageMap.repeat.set(8,8);
```
For bridges, shape geometry UV? Extrude UV generator uses x,y (world local). With stripeMap repeat maybe. If geometry local coordinates mm, UV default maybe geometry coordinates? In ExtrudeGeometry default WorldUVGenerator: UVs are x,y positions? It generates uv from x,y? Actually it uses x,y coordinates directly? That may be mm not 0..1. Texture repeat can adjust. For stripeMap repeat set 0.1 maybe. If UV are mm, repeat 0.1 gives stripes per 10mm. Need set `repeat.set(0.1,0.1)`. But with canvas stripe texture wrapping, if UV mm, repeat controls. Could set texture.repeat(0.1,0.1). For text decal independent.
For plate cylinder UV default radial; perlage repeat 6. OK.
For bridges: set stripeMap color; `roughnessMap=stripeMap` maybe, `bumpMap=stripeMap`.

Need `MeshPhysicalMaterial` with transmission for jewels. Transmission requires renderer physicallyCorrect? In three, `transmission:0.6, thickness:0.5, ior:1.7, roughness:0.05, clearcoat:1`. It may need `renderer.transmission`? Works with env. Red color 0x99001a. `transparent: false`? Transmission uses transparent. Use `transparent: true`? For transmission, set `transparent: true` maybe. But if no background? It will refract environment. OK.

Need avoid too many physical materials with transmission performance; 17 jewels okay.

Need shadows: MeshPhysicalMaterial cast shadows. Transmission shadows maybe not? Set jewel castShadow false, receive true.

Need camera controls: `controls.enableDamping=true; controls.target.set(5,0.2,-1.5); controls.maxPolarAngle=Math.PI/2.1?` Since movement horizontal, view from above; allow. `controls.minDistance=12; maxDistance=120;`

Need renderer size and pixel ratio: `renderer.setPixelRatio(Math.min(devicePixelRatio,2));`

Potential compile issue: `renderer.setAnimationLoop((time: number) => { ... })` param number. Good.

Need state type. Could define:
```
interface WatchState { t:number; balance:number; ... }
```
Or use any. Strict? `state(): Record<string, number>`? But return object with known. Define interface `State`.
```
interface WatchState { t: number; balance: number; ... }
```
AngleMap type: `Record<string, (s: WatchState)=>number>`.
Refs `Record<string, THREE.Mesh>`.

Need watch object:
```
const watch: any = {
 parts,
 paused: false,
 reset: () => { simTime=0; },
 step,
 state,
 explode: setExplode,
};
(window as any).__watch = watch;
```
`paused` property can be toggled. In loop `if(!watch.paused) step(...)`.
Need state() uses current simTime, not argument. `reset()` sets every angle to 0; time=0 enough. Also maybe hairspring reset? state(0). OK.
`step(dt)` if dt NaN? guard. `if (!Number.isFinite(dt) || dt<=0) return; simTime += dt;`

Need explode animation uses dt; when paused still. But if explode target changed by E, and paused, update still. If `explodeCurrent` target changed direct? Good.

Need first frame ready: after render, if (!ready){(window as any).__ready=true; ready=true;}

Need handle context? No.

Let's refine gear geometry: For train wheels with holes, using `ShapeGeometry` triangulation with many teeth and holes. Need set `curveSegments`? Extrude options `steps:1, depth:thickness, bevelEnabled:false, curveSegments:2?` The shape is polygon; curveSegments only for arcs. Holes are circles with curveSegments maybe default 12? In `absarc`, curveSegments? Path segments default curveSegments 12, okay. For gear holes use `path.absarc(cx,cy,r,0,Math.PI*2,false)`; extrude `curveSegments: Math.max(3, Math.floor(teeth/3))`? For gear shape line segments, curveSegments doesn't affect lines. For hole circles, curveSegments in ShapeGeometry? ExtrudeGeometry uses `curveSegments` for shape curves. Good.
Need ensure holes not too many.

`createGearGeometry(teeth,pitchR,module,thickness,tipFrac,rootFrac,hubR,holeCount)` uses createGearShape. But if teeth count small (8) and holeCount 0. For train wheel teeth 80? Actually wheel shape teeth=80 with holes; many segments 320, extrude geometry vertices maybe ~ (4*80 + holes*12) * extrude. OK. But teeth=80, module0.25 pitch radius10, tooth pitch angle4.5°, rootHalf 0.35 pitch=1.575°, tipHalf0.2=0.9°, fine.

Need create gear shape with holes: shape is outer gear; add holes to shape. For wheel with teeth=75 rootR=8.45? Wait pitch 9.375, ded module0.25*0.6=0.15, root 9.225? I earlier too. Actually tooth height module? add+ded=0.25? With add .105? Wait module .25, toothH=module? add .105? If toothH=0.25, add .125? In code toothH=module? tip=pitch+toothH*0.45? Let's decide. Use `tip = pitchR + module*0.45; root = pitchR - module*0.65;` tooth total 1.1m. For .25: add .1125, ded .1625. root center 8.7875. Hole center (8.79+1.5)/2=5.14; r=(7.29)*.33=2.4; outer7.54 safe. Good.
For center radius10 root8.84, holes fine.

Need teeth count of escape wheel with 15 teeth radius 1.875, module? same 0.25. tip 2.09, root1.68. Solid.

Need pinions: teeth=12, pitch1.5, tip1.61, root1.34. small.

Need wheel meshing with holes not interfering at teeth.

Need balance wheel torus geometry radius 6.0 tube 0.45, radialSegments? It will be direct part at balancePos y=0.65. Add balance hub/staff? Maybe not. But a smooth torus has no hub, looks hollow center. Need arbor? Maybe add balance staff cylinder at balance axis as part `balance_staff` not required? Could push. But balance wheel torus alone not attached to pivot. We can add balance_staff part direct, named `balance_staff`, rotates balance. Add to parts. It is separate mesh. Count more. Also balance cock jewel at center. Good. Add balance_staff cylinder radius0.25 height1.8 at y=0.4? It passes through balance. Use angleMap balance. But if staff at balance y maybe. Name `balance_staff` unique. Similarly train pivots arbor? We have one arbor only; can add extra axles? Requirement one arbor. Could add `train_arbor`? Not necessary. But for visual, wheels have hubs with central holes? Our gears solid (no center hole) so no arbor visible. Good.

Need hairspring attached to stud. Stud part at (balance.x + hairOuterR*cos, balance.y+?, balance.z + hairOuterR*sin) with hairOuterR maybe 3.4. Set balance cock above. If hairspring dynamic scale, stud fixed.

Need hairspring geometry local outer end +x at radius rEnd. If turns integer, start/end angle 0. `turns=5`; inner radius0.5, outer radius3.3. Outer at +x. Place hairspring mesh at balancePos + (0,0.72,0). Stud at balancePos + (hairOuterR,0.78,0). Good. But if hairspring breathes scale, outer moves; stud not. OK.
Material: side DoubleSide, transparent? Not.

Need pallet stones? Could add small jewels on pallet fork? Jewels_15-17 maybe. They should rotate with pallet? Since they are part of fork, if not angleMap they won't. We can set angleMap for those jewel names to pallet with phase? But jewels are separate direct meshes; if we set rotation around their own pivot not correct. Could place them at fork stones and rotate around pallet axis by updating their position? That is complicated. Instead make jewel_15-17 fixed near fork, or include in angleMap with no rotation and no movement? Not good. Could add pallet stones as small boxes merged into pallet_fork geometry (not separate jewels). Requirement 17 jewels at pivots; no need stones. So extra jewels as pivot jewels (maybe third upper? count). Let's ensure 17 pivot jewels: axes: barrel 2, center 2, third 2, fourth 2, escape 2, pallet 2, balance 2 =14. Need 3 more: setting lever jewel? cannon? minute axis? hour axis? Add jewels at cannon axis lower/upper? Cannon axis is center pivot maybe already center jewels. Minute wheel axis: two jewels (lower/upper), hour wheel axis maybe center? But hour axis concentric with center, upper jewel? Could add minute axis lower/upper and one setting lever. That's 17. Let's define positions:
1 barrel lower
2 barrel upper
3 center lower
4 center upper
5 third lower
6 third upper
7 fourth lower
8 fourth upper
9 escape lower
10 escape upper
11 pallet lower
12 pallet upper
13 balance lower
14 balance upper
15 minuteWheel lower
16 minuteWheel upper
17 settingLever pivot? near crown/setting. Use fixed at setting lever pivot.
Good. Chatons for each maybe.

Need `jewelDefs` positions as xz/y. Minute axis pos computed. Setting lever pos near (-9,0,?) maybe. We'll choose `settingPivot = new Vector3(-9.0, -0.1, -3.5)`.

Need setting lever geometry: a thin lever from pivot to near barrel. It may not rotate. Place at settingPivot. Crown/stem: Crown axis x at barrel side x=-13? Stem along x from crown to barrel. Setting lever maybe near crown.

Need click/ratchet: place on barrel axis at top y=0.6. Ratchet wheel radius 3, teeth 36? Use gear geometry no holes, thickness 0.25, phase maybe? Not meshing. It rotates barrel. Click fixed lever near ratchet at y=0.85. Use small box shape. Name click.

Need `ratchet_wheel` angle barrel. `click` no angle. `crown` maybe could rotate if user winds? No. Could leave.

Need `arbor`: vertical cylinder in barrel axis y=0, height1.5. It rotates with barrel? If barrel rotates, arbor might not? In real barrel arbor rotates due mainspring? Actually center arbor attached to center? Barrel arbor? Could rotate with barrel? Not critical. Set angle barrel.

Need `mainspring`: spiral inside barrel. Use ribbon spiral with turns=8, inner radius arbor 0.6, outer 7.8, thickness? y=0.0. It rotates barrel. It may be inside barrel gear solid? If barrel is solid drum, spring not visible. Need barrel have open top? Mainspring visible if barrel top open? We can make barrel gear as ring with inner radius? But then teeth? Could have barrel outer gear and drum walls, spring visible from top. Use barrel geometry: gear shape with central hole (hub radius2) and maybe top open? Extrude ring. Shape with central hole. Then spring visible inside. Need create barrel geometry with central hole and no spokes (drum wall). Use gear outer shape, add central circle hole radius6.5? But then teeth ring only? Need barrel has wall at outer radius, inner cavity radius ~7.8. Add inner wall? Shape outer gear, hole inner cavity radius7.8; extrusion makes annular ring, cavity open both sides. Spring inside visible. Good. For barrel teeth radius9, root8.84; inner hole radius7.5, ring width1.34, plausible barrel drum. Add central hole. Spring outer radius7.2, inner0.6, inside. Use `createGearGeometry` with a large central hole (not spokes). Need parameter `innerHoleRadius?`. Or create shape and add central circle hole radius=barrelInnerR. Use separate function `createBarrelGeometry`.
For wheels with holes, no central hole. For barrel, central hole radius=barrel.radius - module*2.5 ~8? If root 8.84, hole 7.2, ring width1.64. Good. Add central hole path. Extrude thickness 1.0. Spring at y=0.0. Arbor cylinder radius0.6 at center. Ratchet above.
Need `mainspring_barrel` userData teeth etc. Use gear data.
Need `mainspring` flat spiral geometry inside, visible. Material steel. Rotates barrel. It may poke outside? outer radius7.2 < hole 7.2 maybe. Use outer 7.0.

Need `createSpiralGeometry(innerR, outerR, turns, thickness, points, flat)` used for hairspring and mainspring. Mainspring thickness radial maybe 0.08, y? It's flat inside barrel. Use same. Mainspring geometry origin at barrel center, plane XZ. It rotates. It may not cast shadow.

Need hands? If hands at y=2.2, might be over balance cock but okay. Use transparent? They should be visible. Use blued/gold. Hands parts in angleMap. Geometry origin pivot. For minute hand length maybe 17 from center; if movement extends, okay. Hour length 10. Second length 8.
If motion gears at y=1.6 and hands y=2.0. Hour hand at center axis rotates hour, but hour wheel at center axis y=1.6, good. Cannon pinion at center. Minute hand at center. Seconds at fourth.

Need labels for motion gears maybe not clutter. Add.

Need exact state formulas and ratios using data:
```
const train = {
 barrel: {teeth:72},
 center: {teeth:80, pinion:12},
 third: {teeth:75, pinion:10},
 fourth:{teeth:80, pinion:10},
 escape:{teeth:15, pinion:8}
};
```
state:
```
const k = Math.floor(5*t);
const tau = k/5;
const fourth = 2π*tau/60;
const third = -fourth * train.fourth.pinion / train.third.teeth;
const center = 2π*tau/3600;
const barrel = -center * train.center.pinion / train.barrel.teeth;
```
Check third formula also equals -center*center.teeth/third.pinion? With center=fourth/60: -fourth*10/75 = -60center*10/75=-8center. Good. But if tau floor, center and fourth consistent? center=2πτ/3600, fourth=2πτ/60=60center. Yes.
Escape = -k*2π/30. Also equals -10*fourth? fourth=2π*k/(300)? 2π*(k/5)/60=2πk/300; *10=2πk/30. good.

Need update train parts with phase:
```
setAngle('mainspring_barrel', st.barrel);
setAngle('center_wheel', st.center);
setAngle('center_pinion', st.center);
...
```
`setAngle(name, angle)` gets refs[name], sets rotation.y = angle + userData.phase. For parts with phase.
Need for parts at same axis with geometry tooth centers: if geometry first tooth center at 0. Good.
Need phase map assign:
- centerPinion driven from barrel: phaseDriven(barrel->centerAngle, centerPinionTeeth)
- centerWheel driver to third: phaseDriver(center->thirdAngle)
- thirdPinion driven from center: phaseDriven(center->thirdAngle, thirdPinionTeeth)
- thirdWheel driver to fourth: phaseDriver(third->fourthAngle)
- fourthPinion driven from third: phaseDriven(third->fourthAngle, fourthPinionTeeth)
- fourthWheel driver to escape: phaseDriver(fourth->escapeAngle)
- escapePinion driven from fourth: phaseDriven(fourth->escapeAngle, escapePinionTeeth)
- escapeWheel maybe phase 0 or driver? no.
- cannonPinion driver to minute: phaseDriver(center->minuteAngle)
- minuteWheel driven from cannon: phaseDriven(center->minuteAngle, minuteWheelTeeth=25)
- minutePinion driver to hour: phaseDriver(minute->hourAngle (from minute to center))
- hourWheel driven from minutePinion: phaseDriven(minute->hourAngle, hourWheelTeeth=24)
- barrel wheel driver to center pinion: phaseDriver(barrel->centerAngle = atan2(center-barrel) = 0? barrel at -10.5 to center at 0 => angle 0). Good.

Need for pallet fork: phase = driverPhase? Use alignment to escape: `phasePallet = -Math.atan2(escapePos.z-palletPos.z, escapePos.x-palletPos.x)`. Since shape arms +z local? Mesh.rotation.y=phasePallet + st.pallet? Wait if local arms +z geometry angle? Our direct geometry arms at +z correspond geometry angle +π/2 (x=0,z=+). To make arms appear at world angle φ (atan2 z,x), mesh.rotation.y? Geometry angle α=π/2. World angle = α - θ. Want φ -> θ = α - φ = π/2 - φ. This equals `Math.PI/2 - contactAngle`. If driverPhase formula `driverPhase` = -contactAngle assumes geometry tooth center angle 0. For fork arms at geometry angle π/2, use `π/2 - φ`. Alternatively build fork shape in local with arms +x? We can draw arms +x local instead of +z. Let's design direct box arms +x? Then geometry angle 0, phase driver formula -φ. But tail -x. If arms +x, tail -x. Easier. Use pallet fork arms along +x, tail -x. Then phase = -contactAngle. Let's do that. Fork geometry: tail box extends negative x, arms at x positive (two boxes x from 0 to armLen, z=±0.8). Then phase -φ. Good. Pallet flip rotates around axis; arms flip ±0.2. Nice.
Balance direction should be opposite; if arms to escape +x local, tail -x local; with phase aligns arms to escape, tail aligns to balance (opposite) if escape-balance roughly collinear. Good.

Need pallet pivot position: choose such that escape vector angle maybe? Let's compute if pallet at escape + (0, -5)? Actually earlier pallet = (escape.x -0.5, 0, escape.z - 4.8) = (20.17,-7.65). Vector to escape (0.5,4.8) angle ~84°. Vector to balance (21.67,-11.45) from pallet (1.5,-3.8) angle -68.5°, not exactly opposite (difference ~152°). Fork tail may not point to balance. Could choose balance along opposite direction from pallet: balance = pallet + vector opposite escape *5.4. Escape angle from pallet φ, opposite φ+π. Let choose pallet first, then balance? Real balance not exactly opposite but okay. We can set palletPos = escape + (0,-5.5) => (20.67,-8.35). Vector to escape angle 90°. Choose balance at pallet + (0, +? opposite of escape means -? if escape vector +z, opposite -z? Wait φ=atan2(zE-zP=5.5, x=0)=90° (+z). Opposite is -90° (-z). So balance = pallet + (0,-5.5) = (20.67,-13.85). But we earlier wanted near. This is more compact vertically. Distance fourth to balance? fourth (18.58,7.95) diff 2.09,-21.8 dist21.9, radii16 gap. Good. Balance y 0.65, fourth y0.0 no collision. Balance cock center at balance. Movement z extends to -16. Main plate center adjust to include. Let's use collinear escapement for realism: escape -> pallet -> balance line. Set palletPos = escapePos + dir(φEP)*dEP? Actually want pallet between escape and balance, direction from escape to pallet? Let choose direction from escape to pallet = angle -Math.PI/2? In our layout escape at z=-2.85, we want balance further negative z, pallet between. So vector from escape to pallet = (0,-4.5). Then vector pallet to escape = (0,+4.5) angle π/2. Vector pallet to balance = (0,-4.8) angle -π/2, opposite. Good. Set `palletPos = new Vector3(escapePos.x, 0, escapePos.z - 4.5); balancePos = new Vector3(palletPos.x, 0, palletPos.z - 5.5);` Then balancePos (20.67,-12.85). Plate center maybe (4,-1), radius maybe 21? balance radius6, center plate center? Bounding x from -10.5 to 26.7, z -18.9 to 7.95. Center plate (8, -5), radius maybe 23 to cover. Good. Movement larger but OK.
Pallet fork phase arms to escape angle π/2: phase = -π/2. Mesh rotation.y=-π/2 + pallet. With arms local +x, positive rotation y? Need check local +x angle0; mesh rotation θ=-φ=-π/2. World angle α - θ =0 - (-π/2)=π/2 (+z), good. Tail local -x angleπ; world=π+π/2=3π/2=-π/2 (-z) to balance. Good.

Need balance staff at balancePos, balance wheel torus. Hairspring stud: outer radius maybe 3.2 at angle? Choose stud local +x relative to balance? If hairspring geometry outer +x, stud at balance + (hairOuterR,0.78,0). But balance cock should cover; okay. Balance cock center maybe balance + (1,0,0)? To include stud. But balance center (20.67,-12.85), stud (23.87,-12.85). Balance cock center (22.0,-12.5), width 16 height 14 maybe covers.

Need main plate cylinder center: compute bounding center maybe (5, -2.5). But if use circular plate radius 23, center (6,-2). Includes all? x min -10.5-9? barrel edge -19.5? Wait barrel position -10.5 radius9, edge x=-19.5. Balance edge x=26.7. Width 46; circle radius 23 center 3.6 maybe covers. z min balance -18.85, max fourth 17.95 (z radius10 edge? fourth z=7.95+10=17.95), center z=-0.45, height 36.8. radius 23 center (3.6,-0.5). x edges -19.4 to 26.6, good. Use plateCenter=(4,0,-1), radius=23. But movement not round maybe OK. Plate center for explode (4,-1). Camera target (4,0,-1).

Need bridge shapes cover:
- train_bridge covers third/fourth/escape/pallet? It may be too big. Use bbox of third (7.95,7.95), fourth(18.58,7.95), escape(20.67,-2.85), pallet(20.67,-8.35). center ~(17,0.75), w=16, h=16. Holes at these. y=0.75.
- escape_bridge maybe smaller around escape/pallet: center (20.67,-5.6), w=8,h=9. But overlaps train. Could have only train and balance cock? Requirement bridges plural; two enough. Maybe add barrel bridge? Let's add `barrel_bridge`? But main plate? Could add `barrel_bridge` covering barrel/ratchet/click. It would be visible. Use rounded rect center barrel (-10.5,0), w=14,h=14, y=0.9? It may cover barrel teeth but okay. Add name `barrel_bridge`. Parts count +1. Then train_bridge and balance_cock. Good.
- train_bridge covers third/fourth/escape/pallet. balance_cock covers balance/stud. barrel_bridge covers barrel/click/ratchet.
- main_plate. Good.

Need bridge shapes with holes for jewels. Build helper `createBridge(centerX, centerZ, width, height, holePositions, y)` shape rounded rect centered local; holes relative. `roundedRectShape` function.
```
function roundedRectShape(w,h,r){ const s=new THREE.Shape(); ... }
```
Use `new THREE.Path()` for holes: `path.absarc(x, y, radius,0,2π,true)` clockwise? Add to shape.holes.push(path).
Extrude: depth thickness, bevelEnabled true, bevelThickness=0.06, bevelSize=0.04, bevelSegments=2, steps=1. Rotate +π/2. Material stripe. Need bevel creates polished bevels. Set material metalness1 roughness0.2 maybe. Could add `clearcoat=0.3`.
Bridge holes should align with jewel positions. Hole radius 0.7 for chaton.
For train_bridge holes at axes xz minus center.
For balance_cock holes at balance and stud.
For barrel_bridge hole at barrel axis.
Need text on train_bridge: add plane child at local maybe y=0.25, z? Use textTexture "UNITAS 6497 17 JEWELS SWISS MADE". Plane width maybe 14, height 2. If train_bridge center (17,0.75), text local y (height) maybe -4? Since bridge height16. Set text position (0,0.25,-4) (maps local y? If bridge mesh local coordinates x,z? Actually bridge geometry local after rotate: x shape x, z shape y. Text plane as child: set position local x, y above, z relative shape y). Use `textMesh.position.set(0,0.25,-3);` text width along x, height along z maybe. Rotate x -π/2. Good.

Need screw positions: on bridges: train_bridge corners: center + (±w/2-1, ±h/2-1) at y=1.0? Balance cock corners. Barrel bridge. 10 screws. Place on bridges; they are parts direct. Add to angleMap? No. Screws fixed. Chatons? For jewel positions, add chaton if desired. Jewels parts direct. Chatons named `chaton_1`.

Need make screw geometry with slotted head. Use Shape: circle radius r, rectangle hole length slotL, width slotW. But Shape holes require closed path. Rectangle path:
```
const hole = new THREE.Path(); hole.moveTo(-slotL/2,-slotW/2); hole.lineTo(slotL/2,-slotW/2); hole.lineTo(slotL/2,slotW/2); hole.lineTo(-slotL/2,slotW/2); hole.closePath();
const shape = new THREE.Shape(); shape.absarc(0,0,r,0,2π,true); shape.holes.push(hole);
```
Extrude depth headH along z, then rotate +π/2? If we build screw directly: Shape XY, extrude along z, rotate +π/2 -> head disk in x-z, thickness y. Slot width along shape x? It will appear slot along x? After rotate shape x remains x, shape y maps z. Good. Merge stem cylinder below: CylinderGeometry(r*0.35, r*0.35, stemH,12) centered at y=-headH - stemH/2. Apply matrix. Geometries attributes: extrude has position, normal, uv. Cylinder too. Merge. Check mergeGeometries requires same attributes? yes. But extrude may have groups? use non-indexed? `mergeGeometries(geos, false)` if all indexed maybe. Need convert to non-indexed? merge can handle indexed? In three, mergeGeometries works if all have same attributes and either all indexed or all non-indexed? It handles? To be safe: `geos.push(geo.toNonIndexed());` For all. Then `merged = mergeGeometries(geos, false);`. If null fallback to circle geometry.
Screw head hole through head and maybe stem? Stem separate no slot. Good.

Need crown geometry with knurl via merge:
- CylinderGeometry(radius, radius, width, 32) axis y. rotate z π/2 -> axis x. Need if cylinder axis y, rotate around z: y axis -> x? yes. Apply matrix. Knurl boxes: for i 0..24, around circumference in y-z plane. Box geometry(width=1.6 along x? knurl radial length=0.25, tangential thickness=0.18). Position at x=0, y=cos* (r+0.08), z=sin*(r+0.08), rotation around x? Box dimensions: x=width, y=tangential?, z=radial. Need rotate box so radial direction aligns. Use matrix compose position and quaternion from x rotation angle. Since radial in y-z, rotate around x by angle so local y aligns radial? Simpler use BoxGeometry(width, tangential, radial) then apply quaternion from Euler? If radial is at angle θ in yz, local z? Let's choose box dimensions (width, radial, tangential). Apply rotation about x by -θ? Matrix from Euler. Use `new THREE.Matrix4().makeRotationX(theta)` then set position? Use `new THREE.Matrix4().compose(pos, quat, scale)`. Quat from axis x angle θ? Need local z (box depth?) align radial. If box dimensions (width, radial, tangential) and default z depth, local z should radial. At θ=0 radial along y. Need rotate local z to +y: rotate x by π/2? Then for angle θ around x, radial = (0, cosθ, sinθ). Could set quaternion setFromEuler(new Euler(0,0,?)). Might not matter visually. We can use torus? Simpler crown as cylinder with small radial cylinders merged. No need perfect.
Maybe crown: use gear geometry with teeth 40 radius 2.4 thickness1.5, then rotate geometry to axis x: create gear flat (axis y), then rotate z π/2 to make axis x. Teeth around circumference in y-z. Good and knurled enough. Use `createGearGeometry(40,2.4,0.12,1.5)` (module 0.12) returns flat axis y. Then geometry.rotateZ(Math.PI/2) (axis x), maybe rotate y? If rotate z, y axis -> x? For axis y cylinder, rotate z π/2 -> x? Point (0,1,0) -> (-1,0,0) or x. Teeth in x-z plane become y-z. Good. Material steel. Crown part direct at x=barrel.x - barrel.radius - 2.5, y=0, z=0. It doesn't rotate. Stem cylinder axis x from crown to barrel: radius0.4, length barrel.radius+? Position between. Use cylinder default y, rotate z π/2. Name stem. Good.

Need setting lever: Use BoxGeometry length 7, thickness0.25, width0.8, rotate maybe 30° around y. Merge with pivot cylinder? Could simple box. Part `setting_lever` no rotation. Place near crown/barrel.

Need click: small lever box, fixed near ratchet. `click` name.

Need `mainspring_barrel` userData: {teeth:72, pinion:?, radius, pinionRadius}. Requirement each train wheel stores data: {teeth,pinion,radius,pinionRadius}. For barrel pinion maybe its own pinion? It doesn't have pinion; set pinion=0, pinionRadius=0? But says each wheel stores data: teeth, pinion, radius, pinionRadius. For barrel maybe no pinion; can set pinion=1? Hmm. For center/third/fourth/escape set. For barrel maybe `pinion: 0, pinionRadius: 0`. It says each wheel stores its data; barrel is wheel maybe includes teeth only. But to be safe, add pinion property? Maybe `pinion: 0`. Same for hour/minute? Not required. For all train wheels (center,third,fourth,escape,barrel) set userData. For barrel maybe `pinion: 1, pinionRadius: 0.1` but mesh not. Better: `barrel: teeth=72, pinion=0`.
For center: teeth80, pinion12, radius10, pinionRadius1.5. etc.

Need mesh materials: train wheels brass with holes. Pinions steel. Escape wheel steel. Pallet steel. Balance steel/gold? Use polished steel. Hairspring blued. Hands blued/gold.

Need shadows for small parts? Set castShadow true for main parts, false for tiny screws/jewels maybe true small? It can be costly but okay. Use `mesh.castShadow = true; mesh.receiveShadow=true` for most. For labels false.

Potential performance: Many parts (100) shadows, transmission, extrude complex. Could be okay in browser. To improve, set jewels/chats cast false.

Need `tsc --strict` compile with `mergeGeometries` returns `BufferGeometry | null`. We'll handle:
```
const merged = mergeGeometries(geos, false);
const geo = merged ? merged : geos[0];
```
But if merged null, geos[0] maybe non-indexed. OK.
Need import `mergeGeometries`. If types not present? We'll hope.

Need all geometries have position attribute. ShapeGeometry? yes. Extrude? yes. Box/Cylinder/Torus.

Let's draft code mentally.

Helper `layFlat(geo: THREE.BufferGeometry)` used for shape/extrude: `geo.rotateX(Math.PI / 2);` But for ShapeGeometry with normals +z, after rotate +π/2 normal? (0,0,1) -> (0,-1,0)? Let's compute rotate x +π/2: vector z (0,0,1) -> y? y' = y cos - z sin = -1; normal -y. If we want face up (+y), rotate x -π/2. Earlier gear with rotate +π/2 had shape y -> +z? Let's re-evaluate matrix for rotate x θ:
R_x θ: x'=x; y'=y cosθ - z sinθ; z'= y sinθ + z cosθ.
For θ=+π/2: y'=-z, z'=y. Extrude depth z positive -> y'=-z (thickness downward), shape y -> z'=y (shape y maps +z). Normal (0,0,1) -> (0,-1,0) face down. For DoubleSide okay. For gear mesh, orientation not matter. For hands, normal down/up; DoubleSide or rotate -π/2. For plane text face up use -π/2.
For gear teeth, we want positive shape angle (x,y) maps to x,z with positive y -> +z. Using +π/2 does that. Good. Normal down, DoubleSide or cast shadows from top? Normal down might affect lighting but metal double? Material side FrontSide; normals down would make top face down -> dark? Need normals up. If geometry normals down, we can `geo.computeVertexNormals()` after rotate? That may still down? Or use rotate -π/2 which maps shape y -> -z (inverts angle direction). To keep angle direction and normals up, use +π/2 then flip normals? Or rotate -π/2 and adjust phase sign for world angle mapping.
Simpler: Use rotate -π/2: θ=-π/2, y'=z, z'=-y. Shape y maps -z. Geometry tooth angle α -> world angle -α. Then phase formula changes. But normals: normal z -> y positive (good). Extrude depth z -> y positive (up). We can use -π/2 and account that tooth at angle 0 +x still +x. Positive shape angle goes to negative z (clockwise looking from +y?). Contact angle atan2(z,x). If geometry tooth center angle α, world angle = -α. Need phase helpers with sign? Let's derive with rotate -π/2: world angle = -geometryAngle. For tooth center at geom α=θ_mesh? Actually mesh rotation θ applies to geometry after rotation? If geometry rotated first, then mesh.rotation.y. The local geometry after layFlat has tooth centers at world local angle α' = -α_geom (if mesh rotation 0). Tooth at geom 0 -> local +x angle0. Tooth at geom α -> local angle -α. For mesh rotation θ, final angle = α' - θ = -α_geom - θ. To put tooth at contact φ: choose phase θ = -φ for geom tooth center α=0. Same driverPhase as before! For driven gap: geometry gap center α=pitch/2; local angle = -pitch/2. Final gap = -pitch/2 - θ. Want = φ+π. θ = -pitch/2 - (φ+π) = -(φ+π) - π/teeth. Previously drivenPhase = π/teeth - (φ+π). Sign differs. Need test. If contactAngle 0, driven offset = -π - π/N. Geometry gap at α=+π/N (counterclockwise), after layflat local angle -π/N. Mesh rotation θ = -π - π/N. Final gap = -π/N - (-π -π/N)=π. Good. So drivenPhase = -(contactAngle + Math.PI) - Math.PI/teeth. DriverPhase = -contactAngle. Good. Let's use layFlat rotate -π/2 for normals up. Then phase helpers:
```
function driverPhase(contactAngle) { return -contactAngle; }
function drivenPhase(contactAngle, teeth) { return -(contactAngle + Math.PI) - Math.PI/teeth; }
```
Check with meshing relation: state relation object θ negative. Should work with signs. Use same.
For fork direct geometry built in x-z with local +x angle0. It's not extruded shape? If geometry arms +x, phase formula driverPhase(-contact) works. Good.
For shape hands, layFlat rotate -π/2 shape y -> -z; but hands mostly along +x, okay.

Need `layFlat` also translate depth: For extrude geometry created with depth `d` along +z, translate(0,0,-d/2), then rotateX(-Math.PI/2). Then thickness along y? Point z=-d/2 -> y'=z? Wait rotate -π/2: y' = z. So z=-d/2 -> y=-d/2. z top -> y top? z=+d/2 -> y=+d/2. Center 0. Good. Shape y -> z'=-y. Normals up. Great.

Phase helper with layFlat -π/2 as above. Need ensure gear geometry tooth center at local angle 0 after layFlat (x positive,z0). Yes.

Need for shape geometry from `ShapeGeometry` (not extruded): translate? no. layFlat rotate -π/2. Normals up. Good.

Need for custom direct geometries (boxes/cylinders) no layFlat. For extruded custom (screw, fork) use layFlat after creating XY? For screw head, if use extrude shape, layFlat rotate -π/2 and merge stem? But stem cylinder already axis y. To merge with screw head, layFlat head first, then merge. The head hole slot orientation shape y -> -z; fine.
Pallet fork can be built direct XZ; no layFlat. Or shape extrude direct? Direct easier. Use merge boxes direct XZ.

Need `makePart(name, geometry, material, position, opts)` sets cast/receive, position, name, push parts, refs. If geometry has UV? fine.
Potential issue parts array includes meshes with `userData.explodeOffset` after compute. For children like text not. OK.

Need dynamic geometry for hairspring/mainspring? We'll create spiral geometry with positions. Use `ShapeGeometry` maybe easiest. For dynamic hair breathing no need. But ShapeGeometry may have normals up. Use DoubleSide. Let's implement `createSpiralShapeGeometry(innerR, outerR, turns, width, points)`:
```
const shape = new THREE.Shape();
for i=0..points:
 t=i/points; angle=t*turns*2π; r=innerR + (outerR-innerR)*t; const outerRr=r+width/2; x=cos*outerRr; y=sin*outerRr; if first moveTo else lineTo
for i=points downto0:
 t; r; inner = r-width/2; x... lineTo
shape.closePath();
const geo=new THREE.ShapeGeometry(shape, 1);
layFlat(geo); return geo;
```
Need shape self not intersect. If width > radial gap, maybe. Use width small. For mainspring radial gap (outer-inner)/turns = (7-0.6)/8=0.8; width0.09 good. Hairspring gap (3.3-0.5)/5=0.56; width0.05.
For hairspring breathing, scale about local center. It might not be centered? Spiral starts near origin; scaling moves inner end too. But okay.

Need `makeSpiralGeometry` maybe returns flat geometry.

Need `createHandGeometry(length, width, tail)`: Shape in XY. Points:
```
const s=new THREE.Shape();
s.moveTo(-tail, -width*0.3);
s.lineTo(-tail, width*0.3);
s.lineTo(0, width*0.8);
s.lineTo(length, width*0.1);
s.lineTo(length, -width*0.1);
s.lineTo(0, -width*0.8);
s.closePath();
const geo=new THREE.ExtrudeGeometry(s,{depth:0.08, bevelEnabled:false, curveSegments:1}); geo.translate(0,0,-0.04); layFlat(geo); return geo;
```
Since layFlat -π/2 shape y -> -z, but symmetrical.
Need hand origin pivot at (0,0). Shape extends along +x. Good.

Need `createLeverGeometry(length, width, thickness)`? For click/setting: Use BoxGeometry? Direct. Setting lever maybe Box with slight offset.

Need `createBridgeGeometry(center, w,h,r, holes, thickness)` holes in world coordinates; subtract center. Use roundedRectShape local. Extrude; layFlat; no translate after rotate? The geometry shape centered at local origin. `geo.translate(0,0,-thickness/2)` before rotate. Mesh position set center/y. Holes: if hole at world hx,hz, local hx-center.x, hz-center.z. Since layFlat -π/2 maps shape y -> -z, but hole positions shape y = world z? Wait layFlat -π/2 maps shape y to -z. If we want bridge shape shape y coordinate to correspond to world z, we need pass shape y = -world z, or use rotate +π/2. For direct bridge with holes, easier: use rotate -π/2 for normals up but map shape y -> -z. If we set shape y = -worldZ + centerZ? Let's decide. For gears phase formulas assumed shape angle positive y maps local? Actually gear first tooth center at +x unaffected; holes/spokes symmetric so mapping y sign only rotates holes around center; phase formula for meshing uses contactAngle in x-z. Gear holes symmetric not matter. But for bridge text and screw positions? If we build bridge shape with holes subtracting center using shape y = worldZ? With layFlat -π/2, world z = -shape y relative to mesh position. Thus if shape point (x, shapeY), local world after rotate = (x, ?, -shapeY). Mesh position (center.x, y, center.z). So local z = -shapeY. To align a hole at world hx,hz, shapeY = -(hz-center.z), shapeX = hx-center.x. Similarly text. Or use a helper `bridgeShapeFromWorld` with that. For phase formula using gears: layFlat -π/2 maps tooth angle α to local angle -α. We adjusted phases. Good. But gear teeth geometry itself has symmetric teeth; holes maybe not. OK.
For `roundedRectShape` symmetric, holes need correct y sign. We'll implement `createBridgeGeometry` with shape coordinates: `sx = world.x - center.x; sy = -(world.z - center.z);` Holes with radius. For text plane child: to place text at local z relative world z, set child.position.z = worldZ - center.z (since local z = shapeY? Wait bridge geometry after rotate local z = -shapeY = worldZ-center.z). Yes child.position.z = targetLocalZ (worldZ-center.z). Good.
For bridge mesh position center.x, center.y, center.z.
For bridge center shape y? If roundedRect centered, symmetric no issue.

For `createHandGeometry` with layFlat -π/2, shape positive y maps -z. If shape symmetric along y, okay.

For `createSpiralGeometry` with layFlat -π/2, spiral angle α maps local angle -α. Outer end at α=0 (turns integer) maps +x, good.

For `createGearShape` holes: If adding holes at shape angles, local positions mirrored z. Since symmetric maybe fine.

Need phase helpers with layFlat -π/2 as above. But for gear geometry built with `createGearShape` first tooth at angle0 shape, after layFlat tooth center at local +x angle0. Good.

Need direct geometries: pallet fork arms +x local; phase formula driverPhase? For local +x angle0, yes driverPhase=-φ. Good.

Need `createForkGeometry()` direct boxes. Let's define:
```
const geos=[];
// hub cylinder radius0.5 height0.5
const hub = new THREE.CylinderGeometry(0.5,0.5,0.5,20); hub.translate(0,0,0); geos.push(hub.toNonIndexed());
// tail box x from -4 to -0.4, thickness y0.4, z width0.7: BoxGeometry(3.6,0.4,0.7).translate(-2.2,0,0)
// arms: two boxes x from 0.3 to 3.8, z=±0.85: Box(3.5,0.4,0.8).translate(2.05,0,±0.85)
// crossbar between arms? Box x 3.5? maybe.
// pallet stone boxes at arm tips: Box(0.5,0.4,0.8) at x=3.6, z=±1.2
```
All centered around origin. Good.
Merge. Material steel.

Need `createClickGeometry()`: small box with bend: merge two boxes.
`createSettingLeverGeometry()`: merge long box and pivot cylinder.

Need `createCrownGeometry()`: use gear geometry? `createGearGeometry(32,2.4,0.15,1.6)` returns flat axis y. Then rotate z? We want axis x. Gear geometry axis y (thickness y). Rotate z π/2 -> axis x? Cylinder axis y rotate z π/2 -> axis -x. Good. `geo.rotateZ(Math.PI/2)`. Maybe rotate y? Teeth orientation irrelevant. Crown part position.
But if createGearGeometry used layFlat -π/2, tooth geometry local x-z axis y. Rotate z maps y axis to x, and geometry teeth in x-z rotate into x-y? It will be a gear disk in x-y? The original gear plane x-z (flat horizontal). Rotating z π/2 tilts plane: points (x,0,z) -> (-z? Actually rotation z about z: x'=-y? original y0 -> x'=0, y'=x, z'=z). So disk plane y-z, axis x. Good. Knurl teeth around circumference in y-z. Nice.
Stem cylinder: CylinderGeometry radius0.35 length stemLen, rotate z π/2, translate.
Crown/stem fixed, not in angleMap. Could maybe crown rotate? no.

Need `createScrewGeometry` merge. We'll need helper `nonIndexed(geo)`. Use:
```
function ni(g: THREE.BufferGeometry){ const q = g.index ? g.toNonIndexed() : g; return q; }
```
If mergeGeometries expects arrays with same attributes; toNonIndexed returns BufferGeometry. For ShapeGeometry? Not merge. For merge parts use Box/Cylinder/Extrude. All have uv. Good.

Need `mergePartGeometry(geos, fallback)` function.

Need `addPart` with userData phase maybe.
```
function addPart(name:string, geo:THREE.BufferGeometry, mat:THREE.Material, pos:THREE.Vector3, opts?:{cast?:boolean,receive?:boolean,phase?:number}){
 const mesh=new THREE.Mesh(geo,mat); mesh.name=name; mesh.position.copy(pos); mesh.castShadow=opts?.cast??true; mesh.receiveShadow=opts?.receive??true; if(opts?.phase!==undefined) mesh.userData.phase=opts.phase; scene.add(mesh); parts.push(mesh); refs[name]=mesh; return mesh;
}
```
For jewels with small, cast false maybe.

Need compute jewel defs after positions. Use `const jewelDefs: {pos:THREE.Vector3, chaton:boolean}[]` where pos includes y. Chaton same y but slightly lower/upper? Add chaton at y same or y -0.05. Use gold material.
Need jewelMat transmission. But MeshPhysicalMaterial with transmission can't share for many? OK.

Need ensure chaton unique names and parts. Use loop.

Need `jewelDefs` for 17:
```
const minAxis = minuteWheelPos; // computed
const settingPivot = new THREE.Vector3(-8.5, -0.15, -3.2);
const defs = [
 barrel axis y -0.32, barrel y 1.0 (barrel bridge), center -0.32, center 0.9 (motion? maybe upper jewel in train bridge? center is under bridge? center axis maybe not train bridge but okay), third -0.32, third 0.8, fourth -0.32, fourth 0.8, escape -0.32, escape 0.8, pallet -0.32, pallet 0.8, balance -0.32, balance 1.2, minute lower -0.32, minute upper 1.25, setting pivot -0.2
];
```
Chaton positions same. Need jewel radius 0.32; chaton radius0.55.
Lower jewels inside plate; upper in bridges. For center upper y maybe 0.9 not attached to bridge? Could place center jewel lower only? But count. It's okay floating near motion. Real center has upper jewel in bridge. Maybe add barrel/center not under train? Barrel has barrel bridge; center has maybe train? Center arbor pivot jewel in train bridge? We'll place upper center jewel at y=0.9 (bridge maybe train? train bridge doesn't cover center if center not in bbox. Could still float. Or add center to train bridge bbox? Could extend train bridge to cover center? That would be large. Add `center_bridge`? Real center has center wheel bridge? Maybe. But requirement jewels at pivots, not necessarily attached to visible bridge. Fine.

Need `train_bridge` holes: third,fourth,escape,pallet. Not center. Fine.

Need `barrel_bridge` hole barrel, maybe ratchet. y=1.2 above ratchet? Ratchet y=0.7; barrel bridge bottom maybe1.0.
`balance_cock` holes balance and stud. y=1.35.

Need screw positions after bridges: train_bridge corners: centerTrain.x±8, z±8? Use bridge half width minus1. y=bridgeY+thickness/2 + 0.1. But bridge mesh thickness maybe 0.35 centered; top y = pos.y +0.175. Screw head height 0.2, set y= top+0.05.
Barrel bridge corners; balance cock corners. Add 3 each =9.
Also screws on main plate? Not needed.

Need label sprite function. Need canvas text with outline maybe.
```
function makeLabelSprite(text:string){ const c=makeCanvas(512,128); ctx...; const tex=canvasTexture(c,true); const mat=new THREE.SpriteMaterial({map:tex, transparent:true, depthTest:false, depthWrite:false}); const sp=new THREE.Sprite(mat); sp.scale.set(12,3,1); sp.renderOrder=1000; return sp; }
```
Add labels. Offsets: for wheels `(0,1.2,0)` maybe; for hands `(0,2.2,0)`. But labels for train wheels may overlap. Use offsets varying `(0,2,0)`.

Need `updateLabels` each frame. `v = new THREE.Vector3()`; target.getWorldPosition. Since labels depthTest false, visible. Good.

Need handle resize: update camera aspect, renderer size, controls. If we used composer none. If use composer? Not.

Let's think about meshing phases and sign thoroughly. We use layFlat -π/2, tooth center local angle = -geom angle. Mesh.rotation.y = phase + state. For driver with geometry tooth at geom0, local angle0, after mesh θ world = -θ? Earlier formula: local angle α=0, mesh rotation θ: final world angle = α - θ? Need verify with Three y rotation matrix. If vector at local angle α in x-z: coordinates (cosα, sinα in z?) In x-z plane, we represent angle φ=atan2(z,x). For point (x,z). Rotate y θ: x' = x cosθ + z sinθ? Wait standard three Matrix4.makeRotationY:
[x'] = cosθ x + sinθ z
[y'] = y
[z'] = -sinθ x + cosθ z
At θ positive, (1,0) -> (cosθ, -sinθ) = angle -θ. So final angle = α - θ. Good.
Driver tooth at geometry tooth center geom angle0 -> layFlat local angle0. Need at t=0 world angle = contact φ. θ=phase = -φ. Good.
Driven gap: geometry tooth centers at geom α=i*2π/N. Gap centers at α= (i+0.5)*pitch. LayFlat local gap angles = -α. Mesh θ phase. World gap = -α - θ. Want contact opposite from driven: from driver to driven contact direction φ; direction from driven to driver = φ+π. Need some gap at φ+π. Choose α=pitch/2. Then θ = -α - (φ+π) = -(φ+π) - pitch/2 = -(φ+π) - π/N. drivenPhase as above. Good.
Now relation: stateA = θ_A_state, stateB = -k θ_A_state (object rotations). actual θ_A=phaseA+stateA, θ_B=phaseB+stateB.
World tooth A (driver) = -θ_A. World gap B = -α - θ_B? For B gap α=pitch/2 world = -α-θ_B. At t=0 phaseA=-φ, phaseB=-(φ+π)-π/N, θ_A=-φ, θ_B=-(φ+π)-π/N. worldA=φ. worldBgap=-π/N - (-(φ+π)-π/N)=φ+π. Good.
At stateA=δ, stateB=-kδ. θ_A=-φ+δ, worldA=φ-δ. θ_B=-(φ+π)-π/N -kδ. worldBgap=-π/N - θ_B = φ+π + kδ. When driver tooth moves by world angle -δ (clockwise), the meshing gap moves by world angle +kδ? Is that correct? Contact point moves? For gears, if driver tooth moves clockwise away from contact, the driven gap moves? Pitch arc length: driver tooth angular change relative contact = -δ. Driven gap angular change relative contact (opposite side) should? At contact line, driver tooth approaching? Might be okay due sign. If not, teeth may interpenetrate? Could visually be off. Let's test simple: two gears x-axis, contact at x axis. Driver A at left, B at right. At t0 A tooth at right (+x), B gap at left (-x). A θ positive δ -> local world tooth angle = -δ (tooth moves downward if z positive? Actually angle -δ means +x -> -z). B state=-kδ, phaseB=-π-π/N. θ_B=-π-π/N -kδ. World gap B = -π/N - θ_B = π + kδ. Angle π + kδ means from +x rotate? angle π (-x) plus kδ -> slightly clockwise? At x-axis from B to A is angle π; +kδ moves to lower? For B contact side (left), to maintain mesh, if A tooth moves downward, B gap should move? The pitch line at contact x-axis. A tooth surface moving downward means contact point moves? B should move upward maybe? Hard.
Alternative could be phase sign opposite if rotations in object formula should correspond to world angle not object. But state formulas maybe intended object angle positive as visual rotation. We can adjust if teeth overlap by flipping contact angle phase sign? If wrong, simulation still moves but teeth may not mesh nicely. Could add small clearance and approximate teeth, so not critical. We need visible meshing roughly. Maybe use phases that put tooth/gap opposite at t=0 is enough; relation sign might cause teeth to follow with phase. If sign wrong, teeth will rotate opposite and not mesh (teeth clash) as they move. Need get sign correct.
Let's derive gear kinematics in terms of mesh angles (world tooth angles). For external gears tangent along line angle φ from A to B. Let contact direction at fixed line φ for A, φ+π for B. A has tooth center angle w_A. B has gap center angle w_B. No slip: when tooth/gap passes contact, angular velocities satisfy r_A dw_A/dt = - r_B dw_B/dt? Actually if driver tooth moves away in direction decreasing w_A? Suppose A tooth at contact φ, B gap at φ+π. If A rotates such that w_A = φ - ε (tooth moves clockwise), the meshing point along A pitch circle moved by arc -r_A ε. The B pitch circle must move by opposite arc along its pitch circle? At contact, the driven gear surface moves same linear velocity direction? For external gears, velocities at pitch point are equal (same direction), but angular directions relative to each gear's contact line are opposite signs? Let vector at contact for A is tangent direction maybe perpendicular. If A angular velocity ω_A (positive CCW looking from +y? world angle increasing CCW), velocity at contact point r_A vector (cosφ,sinφ) rotated ω = r_A ω_A tangent. For B at contact vector from B to contact is φ+π, velocity r_B ω_B tangent? The tangent directions at same physical point are opposite if radii opposite? Let's use scalar pitch angle relative to contact line. Define for each gear the angle of a tooth measured from contact line in its own frame: ψ_A = w_A - φ, ψ_B = w_B - (φ+π). At contact ψ_A=0, ψ_B=0 for gap. A tooth center at contact, B gap center. If A rotates CCW positive (w_A increases), the tooth moves away from contact along +tangent; to maintain meshing, B must rotate? The pitch arc distance along A from contact is r_A ψ_A. For B, corresponding gap center should move along its pitch circle in same linear direction at contact. The tangent direction at contact for B (vector from B to contact reversed) is opposite. If B rotates CCW positive (w_B increases), its gap at angle φ+π moves along tangent opposite? Therefore no slip gives r_A ψ_A = - r_B ψ_B -> ψ_B = -k ψ_A. Thus w_B - (φ+π) = -k(w_A - φ) => w_B = -k w_A + (1+k)φ+π. At t0 with gaps etc.
Our object state relation θ_B = -k θ_A + const. World w = -θ (for gear with geometry tooth? But B gap relation not direct tooth). Since w = -θ + constant? Actually for gear with geometry tooth centers α, w = -α - θ. For driver tooth α=0 -> w_A=-θ_A. For B gap α=pitch/2 -> w_B= -pitch/2 - θ_B. Then no-slip w_B = -k w_A + C. Substitute: -pitch/2 - θ_B = -k(-θ_A)+C = kθ_A+C. Thus θ_B = -kθ_A - pitch/2 - C. So object relation also negative. Good. Phases should satisfy at t0 and C. At t0 θ_A=-φ, θ_B=-(φ+π)-π/N. Compute left: -π/N - θ_B = φ+π. right: -k(-φ)+C = kφ+C -> C=π-? φ+π-kφ = π + φ(1-k). Not relevant. The relation with state: stateA=θ_A-statePhase? Since θ_A = stateA - φ. θ_B=stateB -(φ+π)-π/N = -k stateA -(φ+π)-π/N. Does it satisfy w relation? For any stateA, w_A = φ - stateA. w_B= -π/N - θ_B = -π/N + k stateA + (φ+π)+π/N = φ+π + k stateA. No-slip requires w_B - (φ+π) = -k (w_A - φ). w_A-φ=-stateA. RHS=k stateA. LHS=k stateA. Good! So sign is correct. Great.

Thus phases correct.

Need note gear state relation signs as formulas. Good.

Need train wheel tooth counts and phase formulas for driven wheel if driven by pinion? We always set drivenPhase using teeth count of driven part. For driven pinion from wheel, teeth=pinion leaves. Good. For driven wheel from pinion (motion), teeth=wheel teeth. Good.

Need if driver is pinion, driverPhase same because geometry tooth center at 0. Good.

Now code details for `createGearShape` after layFlat phase. For gear holes, if shape holes symmetric, no phase.

Need `createWheelGeometry` uses `createGearShape(teeth,pitchR, module, tipFrac, rootFrac)`, then if holeCount add holes. But for barrel central hole, use shape.holes.push circle.
Need `createGearGeometry` returns geo. For teeth=0? no.
`createCrownGeometry`: teeth maybe 36 radius2.4 module0.12. `createGearGeometry` layFlat. Then rotate z? If rotate z π/2, geometry normals? The gear top normal +y after layFlat. Rotate z doesn't affect normals y -> x? It becomes normal x, good.

Need create `mainspring_barrel` geometry: gear shape with central hole radius barrelInnerR (barrel radius - 1.6). Use createGearShape, add central hole, holes? Maybe no spokes. If central hole radius 7.4, root radius 8.84, ring width1.44. Need ensure tooth roots not intersect hole; 7.4 < root. Good.

Need `mainspring` geometry inside barrel radius 7.0. It might be visible from top through hole. But if main plate under barrel y=-0.7 and barrel centered y=0 thickness1, spring inside at y=0. Visible from top because open central hole top. But barrel top maybe open; okay.

Need ratchet wheel geometry radius maybe 4, teeth 36, thickness0.3, y=0.7, no holes. Use steel? It is on barrel. Click lever near ratchet at y=1.0.

Need barrel bridge y=1.3? Ratchet y=0.8; bridge above. Barrel radius9; bridge rectangle 14x14 y=1.5 might cover spring? That would hide mainspring. Better no barrel bridge? But requirement bridges plural; can have train and balance only. Barrel bridge would hide mainspring. Skip barrel_bridge. Instead add `center_bridge`? Center motion at top? Maybe. We can have `train_bridge`, `balance_cock` only (two bridges). Plural OK. Need jewels upper for barrel? Could float. No barrel bridge.
Need `setting_lever` not hidden. OK.

Need `click` above ratchet fixed, maybe visible.

Need main plate perlage; top at y=-0.3. Wheels y=0.0, bottom -0.175, gap 0.125. Good.

Need balance y: balance wheel torus at y=0.8? train bridge y=0.75 might collide? Balance far from train bridge. Set balance wheel y=0.75? Hairspring y=0.85, cock y=1.4. Pallet y=0? The fork height maybe y=0.0. Escape wheel y=0.0. Good. Balance staff lower jewel at plate, upper in cock y=1.3.
Balance staff cylinder height2.2 center y=0.2? If balance wheel y=0.75, staff from -0.2 to1.5. Add staff part y=0.65? Use CylinderGeometry(0.25,0.25,1.6) at y=0.7. Good.

Need hairspring attached to balance staff? Static at y=0.9.

Need hands at y=2.0. Motion gears y=1.6. Hands might overlap balance cock? Balance cock y=1.4, hands y=2.0 above.

Need labels offsets not too high.

Now possible TS compile issues:
- `RoomEnvironment` import path maybe `three/addons/environments/RoomEnvironment.js`. Good.
- `mergeGeometries` from utils. If types not available? Could define our own simple merge to avoid dependency? Maybe robust. Let's think. Strict compile with addons: Usually three types are provided in `three` package and addons types in `three/addons`. In many coding challenge environment, imports from three/addons are allowed. The prompt explicitly says addons from 'three/addons/...'. So OK.
- `THREE.SRGBColorSpace` exists in recent. If older, maybe error. Could use `THREE.LinearSRGBColorSpace`? Modern likely. To be safe, set `tex.colorSpace = THREE.SRGBColorSpace;` if property exists? TS error if not. Recent three has. Fine.
- `renderer.setPixelRatio(window.devicePixelRatio)` okay.
- `OrbitControls` type. Good.

Need maybe avoid `mergeGeometries` null type by:
```
const merged = mergeGeometries(geos);
const geo = merged ?? geos[0];
```
Strict target maybe ES2020? `??` supported. If target lower? Unknown. Use `if (merged === null)`. Fine.

Need `THREE.Matrix4().compose(position, quaternion, scale)` arguments are `Vector3, Quaternion, Vector3`. Good.
`Quaternion.setFromEuler(new THREE.Euler(...))`.

Need direct geometry merges: When using BoxGeometry/Cylinder, toNonIndexed if not indexed? Box is indexed; cylinder indexed. `toNonIndexed()` returns new geometry. For merge, all should have same attributes. BoxGeometry has `position`, `normal`, `uv`. ExtrudeGeometry has `position`, `normal`, `uv`. ShapeGeometry has position, normal, uv? yes. Good.
Need remove groups? mergeGeometries can handle groups if useGroups false? It may ignore. Use `mergeGeometries(geos, false)`. Good.

Potential performance of `toNonIndexed` many screws/crown okay.

Need create materials before adding parts; env map assigned. `brassMap` with stripe map? Could make stripeMap for bridges only. Train wheels no stripes. Bridges use `bridgeMat` with map stripe. Main plate perlage.
- `brass`: color 0xcbb377, metalness 1, roughness .25, clearcoat .1.
- `steel`: color 0xd8d8e0, metalness 1, roughness .18, clearcoat .1.
- `polishedSteel`: roughness .08.
- `blued`: color 0x264f8f, metalness .75, roughness .22, clearcoat .25.
- `gold`: color 0xf0c46a, metalness1, roughness.2.
- `chaton`: gold.
- `jewel`: red transmission.
- `bridge`: stripe map, color 0xbfc0c5? Rhodium? If map gray. For train bridge maybe gold? Let's use rhodium `0xc8cdd6` with stripe map, roughness .35. Balance cock maybe gold `0xd3b572`. But map stripe multiplies. Good.
- `plate`: perlage, color 0xbcc0c9, roughness .4.

Need stripe texture for bridge as `map` color. If map is grayscale and material color gold, stripes. Set `map.repeat.set(0.2,0.2)` if UV mm. For extrude UV may be mm; for roundedRect shape width ~16 mm, texture coordinate 0..16, repeat 0.2 -> 3.2 tiles. Good.

Need perlage texture on cylinder UV 0..1, repeat set 6.

Need `textTexture`: canvas transparent, maybe draw text twice (shadow and lighter) to look engraved. Use font `bold 72px Arial, sans-serif` but no network; default sans. It says no fonts, system OK. Draw dark and highlight offset. Material transparent. Plane size maybe width 12, height 1.6. Place on train bridge local z=2. Text orientation: after rotate x -π/2, text width along local x, height along -z. Good.

Need add text as child of train_bridge after it is made. But train_bridge is Mesh; add child textMesh. Not part. Need ensure bridge explode moves text. Good. But textMesh has no unique name? We can name '' or 'engraving'. If not in parts, OK. But if scene contains named meshes not in parts, no issue. To avoid unique name constraint? It says parts each unique non-empty. Not all meshes. We can set `textMesh.name = 'bridge_text'` unique too. Not in parts. OK.

Need labels for bridge text? no.

Need `window.__watch.parts` array contains Object3D; some are Mesh. Good.

Need reset angles? state(0) returns 0. But dynamic hairspring scale uses time. reset sets simTime=0. Also maybe explode unchanged.

Need pause property: `watch.paused = false`. In UI button maybe pause. If `watch.paused` true, loop still renders and explode animation. Good.

Need state() for large dt: k floor(5*t) may be huge, angles huge not wrapped. For t large, Math.sin uses large arg may lose precision but okay.

Need exact floor for negative? t starts 0 nonnegative.

Need if `step(dt)` called from render with `Math.min(delta,1/30)`. Good. If large delta, clamp for render. If user calls step(10) advances. Good.

Need explode animation: in render loop, even if paused, if explodeTarget changed. But if E pressed, target toggles. If `explodeTarget` and current difference, lerp. Use `dt` maybe 0 when paused? Still pass min(delta,1/30). Good.

Need `applyExplode` uses f clamped [0,1]. If f not finite? clamp.
```
function clamp01(f:number){ return Math.max(0, Math.min(1, f)); }
```

Need compute explode offsets after parts and labels? Labels update uses part world positions. OK.

Potential problem: Parts are direct scene children, but some parts should rotate around an axis; setting mesh.rotation.y rotates geometry around its own origin. For parts whose geometry origin is not pivot (bridge screws), no rotation. For gears, origin center. For hands, origin pivot. Good.

Need `minute_wheel` and `minute_pinion` direct at minutePos; rotation around their origin (same axis). Good.
Need `hour_wheel` at centerPos, rotation around center. Good. But hour wheel geometry origin center.

Need `balance_wheel` torus origin center; rotation around center. Good. `hairspring` dynamic rotation around center; its geometry origin center. Good.

Need `mainspring` spiral origin barrel center; rotation barrel. Good.

Need `crown/stem` fixed. Good.

Need `center_wheel` phase etc. But center wheel is below hands and motion gears? center wheel y=0, motion gears y=1.6. Center wheel meshing phases with center pinion at same axis. The pinion geometry origin center. Good.

Need `escape_wheel` 15 teeth. In escapement, escape wheel tooth shape should be pointed/club, not standard gear. But simplified. Could use gear with teeth narrow and pointed. Pallet stones approximate. Good.

Need balance cock shape: maybe rounded rect with arc? Use rounded rect.

Need setting lever and click geometries using merge. Let's define simple:
```
function makeBox(w,h,d) { return new THREE.BoxGeometry(w,h,d); }
function createLeverGeometry(length, width, thickness, bend=0.4): BufferGeometry { geos push Box length width thickness at x length/2; Box small at pivot; merge }
```
For setting lever: length 7, pivot cylinder at origin, arm to crown. Box along x maybe. Rotate mesh around y to place? Set lever mesh rotation maybe not state. Use fixed orientation angle. We can set `mesh.rotation.y = Math.PI*0.25` after creation. But angleMap doesn't touch setting_lever. Good.
For click: small lever at ratchet, maybe angle fixed.

Need `stem`: cylinder radius0.35 length from crown to barrel. Compute stemLen = barrel.radius + 2? Crown center x = barrelPos.x - barrel.radius - 2.0. Stem from crown to barrel: length = 3.0? Let's set:
`crownX = barrelPos.x - 3.0` (barrelPos.x=-10.5 => -13.5). Stem cylinder radius0.4, length=3.5, center x=-12.0? It enters barrel. Crown radius2.2, so from -13.5 to -10.5? Length3.0. Use length 4.5 center -11.25. Good.
Crown knurl radius2.4. Setting lever maybe from pivot (-9.5,0,-3) to stem. Not exact.

Need `crown` could rotate? no.

Need `click` near ratchet: ratchet radius3.5 at barrel y=0.7. Click pivot at (barrelPos.x+3.2,1.0,2.5) with lever toward ratchet. Fixed.

Need `setting_lever` near center maybe pivot at (barrelPos.x+1.5,0.2,-3.5). Fixed.

Need main plate holes? no.

Need labels: for parts that move (explode) update. For fixed labels, target positions. Use labels array target names. Some parts may not exist? Use if refs[name].
```
function label(name, text, offset) { const t=refs[name]; if(t) addLabel(text,t,offset); }
label('center_wheel','Center Wheel', new Vector3(0,2.5,0));
...
```

Need `window.addEventListener('resize', onResize)`. Use `renderer.setSize`. Controls update in loop.

Need first frame: renderer.setAnimationLoop callback. But controls.update before render. `if (!ready) { (window as any).__ready = true; ready = true; }` after render.

Potential issue: Using `document.createElement` before body? The script runs maybe body exists. OK.

Need CSS? Button style. `const ui = document.createElement('div'); ui.style.cssText=...;` Add button. Strict ok.

Need maybe `renderer.outputColorSpace = THREE.SRGBColorSpace;` In recent. Add.

Now let's write code carefully.

Detailed helper code:
```
function makeCanvas(w:number,h:number): HTMLCanvasElement { const c=document.createElement('canvas'); c.width=w; c.height=h; return c; }
function makeTexture(canvas: HTMLCanvasElement, srgb=false): THREE.CanvasTexture { const t=new THREE.CanvasTexture(canvas); t.wrapS=THREE.RepeatWrapping; t.wrapT=THREE.RepeatWrapping; t.anisotropy=8; if(srgb) t.colorSpace=THREE.SRGBColorSpace; return t; }
```
If `t.colorSpace` not in type? It is. Good.

`stripeTexture()`:
```
const c=makeCanvas(1024,1024); ctx=...; ctx.fillStyle='#b0b0b0'; fillRect; for(let i=0;i<18;i++){ x=i*58; const grad=ctx.createLinearGradient(x,0,x+58,0); grad.addColorStop(0,'#6e6e6e'); grad.addColorStop(0.5,'#f5f5f5'); grad.addColorStop(1,'#7a7a7a'); ctx.fillStyle=grad; ctx.fillRect(x,0,58,1024); }
for vertical noise? Add random lines deterministic with `i*37%`.
```
`perlageTexture()`:
```
ctx fill #8f8f8f; ctx.globalAlpha=0.3; for y=-40..1080 step72: for x=-40..1080 step72: ctx.beginPath(); ctx.arc(x,y,45,0,2π); ctx.strokeStyle='#5a5a5a'; ctx.lineWidth=2; ctx.stroke(); // fill maybe radial gradient not
ctx.globalAlpha=1;
```
For color map, too gray. OK.
Text texture:
```
function makeTextTexture(text:string): THREE.CanvasTexture { const c=makeCanvas(2048,256); ctx.clearRect; ctx.font='bold 90px Arial, sans-serif'; ctx.textAlign='center'; ctx.textBaseline='middle'; ctx.fillStyle='rgba(0,0,0,0.85)'; ctx.fillText(text,1024,135); ctx.fillStyle='rgba(255,255,255,0.25)'; ctx.fillText(text,1024,132); return makeTexture(c,true); }
```
Need texture transparent? CanvasTexture transparent? If `transparent:true` material. The alpha is set by fill. `ctx.clearRect` alpha 0. Good.

`roundedRectShape(w,h,r)`: use standard.

`layFlat(geo: THREE.BufferGeometry): void { geo.rotateX(-Math.PI/2); }`
Need for extrude: call `geo.translate(0,0,-depth/2)` before layFlat.

`createGearShape` parameters: Need `tipFrac` maybe for wheel 0.25, rootFrac 0.35; pinion tip 0.12 root 0.4. If teeth small, ensure rootHalf > tipHalf.
```
function createGearShape(teeth:number, pitchR:number, module:number, tipFrac:number, rootFrac:number): THREE.Shape {
 const shape = new THREE.Shape();
 const tipR = pitchR + module * 0.48;
 const rootR = pitchR - module * 0.62;
 const pitch = (Math.PI*2)/teeth;
 const rootHalf = pitch * Math.min(0.45, Math.max(0.12, rootFrac));
 const tipHalf = pitch * Math.min(rootHalf/pitch - 0.02, Math.max(0.05, tipFrac));
 for ...
```
For teeth=8 pitch0.785, rootFrac0.4 ->0.314, tipFrac0.12 ->0.094, okay. If rootFrac/pitch -0.02 =0.294. fine.
`Math.cos(a - rootHalf)` etc.

`addCircleHole(shape, cx,cy,r)`:
```
const h=new THREE.Path(); h.absarc(cx,cy,r,0,Math.PI*2,false); shape.holes.push(h);
```
Hole winding? In Three, holes can be clockwise; ShapeGeometry handles? It uses holes regardless. Use false (counterclockwise). OK.

`createGearGeometry(teeth, pitchR, module, thickness, tipFrac, rootFrac, holeRadius=0, holeCount=0, midHoleR=0, midHoleRadius=0, startAngle=0)`:
```
const shape=createGearShape(...);
if (holeRadius>0) addCircleHole(shape,0,0,holeRadius);
if (holeCount>0 && rootR-holeRadius?) ... add holes
const geo = new THREE.ExtrudeGeometry(shape, { depth: thickness, bevelEnabled:false, steps:1, curveSegments: Math.max(2, Math.floor(teeth/2)) });
geo.translate(0,0,-thickness/2); layFlat(geo); return geo;
```
Need rootR accessible. Compute in function.
Holes: if holeCount and rootR > hubR + something. midR=(rootR + hubR)/2, r=(rootR - hubR)*0.33.
For wheels, hubR maybe pitchR*0.12? Set 1.5.

`createTrainWheelGeometry(teeth, pitchR, module, thickness, hubR)`: holeCount=4 if pitchR>4 else 0. Use tip .24 root .36.
`createPinionGeometry(teeth, pitchR, module, thickness)`: tip .1 root .45, holes0.

Need `createForkGeometry` with `mergeGeometries`. But we have import. Use helper `mergeGeos`.
```
function nonIndexed(g: THREE.BufferGeometry) { return g.index ? g.toNonIndexed() : g; }
function mergeGeos(geos: THREE.BufferGeometry[]): THREE.BufferGeometry { const arr=geos.map(nonIndexed); const merged=mergeGeometries(arr,false); if(merged) return merged; return arr[0]; }
```
Need if arr[0] maybe empty? not.
But mergeGeometries may require geometries have same number of groups? no.

Create fork:
```
function createForkGeometry(): THREE.BufferGeometry {
 const geos = [];
 geos.push(new THREE.CylinderGeometry(0.45,0.45,0.55,16));
 const tail=new THREE.BoxGeometry(3.6,0.35,0.7); tail.translate(-2.1,0,0); geos.push(tail);
 const armL=new THREE.BoxGeometry(3.2,0.35,0.55); armL.translate(1.9,0,0.75); geos.push(armL);
 const armR=... translate(1.9,0,-0.75);
 const stoneL=new THREE.BoxGeometry(0.5,0.35,0.9); stoneL.translate(3.5,0,1.1);
 const stoneR=...;
 // pivot tube maybe torus? no
 return mergeGeos(geos);
}
```
Direct coordinates. Good.

`createClickGeometry`: Box arm 2.2x0.2x0.35 translate x=1.1; pivot cylinder radius0.25 h0.3. Merge.
`createSettingLeverGeometry`: Box 8x0.25x0.9 translate x=4, pivot cylinder radius0.35 h0.4. Maybe add hook.

`createScrewGeometry(headR, headH, slotW, slotL, stemR, stemH)`:
```
const headShape=new THREE.Shape(); headShape.absarc(0,0,headR,0,2π,false);
const hole=new THREE.Path(); hole.moveTo(-slotL/2,-slotW/2)...; headShape.holes.push(hole);
const head=new THREE.ExtrudeGeometry(headShape,{depth:headH,bevelEnabled:false}); head.translate(0,0,-headH/2); layFlat(head);
const stem=new THREE.CylinderGeometry(stemR,stemR,stemH,12); stem.translate(0,-headH/2 - stemH/2,0); // after head centered, top at? head thickness from -headH/2 to +headH/2? With layFlat, z->y? extrude centered. Head spans y -headH/2..+headH/2. Stem below top? We want stem below head: center y= -headH/2 - stemH/2? Then top at -headH/2, below head bottom? Actually head bottom -headH/2, stem top at -headH/2; center -headH/2 -stemH/2. Good.
return mergeGeos([head,stem]);
```
If layFlat rotates extrude, normals? OK.

`createSpiralGeometry` as above. For mainspring maybe extrude? Use ShapeGeometry flat. It has no thickness, side DoubleSide. For hairspring. Could use `geo.computeVertexNormals()` after ShapeGeometry? ShapeGeometry normals +z; layFlat normals +y? rotate -π/2: normal z -> y? yes. Good.

`createHandGeometry` as above.

`createBridgeGeometry(cx,cz,w,h,holesWorld, thickness)`:
```
const shape=roundedRectShape(w,h,Math.min(w,h)*0.18);
for hWorld: path absarc((x-cx), -(z-cz), radius, 0,2π,false); shape.holes.push(path);
const geo=new THREE.ExtrudeGeometry(shape,{depth:thickness, bevelEnabled:true, bevelThickness:0.07, bevelSize:0.05, bevelSegments:2, steps:1, curveSegments:12});
geo.translate(0,0,-thickness/2); layFlat(geo); return geo;
```
Need holes radius param maybe `holeR=0.7`. Function holesWorld: array of {x,z,r}.

Need `createLabelSprite` with transparent canvas. Add to scene labelHolder.

Now positions variables:
```
const module = 0.25;
const data = {...};
const centerPos = new THREE.Vector3(0,0,0);
const barrelPos = new THREE.Vector3(-(data.barrel.radius + data.center.pinionRadius), 0, 0);
const c2tAngle = Math.PI*0.25;
const thirdPos = dir(c2tAngle).multiply(center.radius+third.pinionRadius).add(center)
const t2fAngle = 0.0;
const fourthPos = ... third + dir(t2fAngle)*(third.radius+fourth.pinionRadius)
const f2eAngle = -Math.PI*0.45;
const escapePos = ... fourth + dir(f2eAngle)*(fourth.radius+escape.pinionRadius)
const palletPos = new THREE.Vector3(escapePos.x, 0, escapePos.z - 4.6);
const balancePos = new THREE.Vector3(palletPos.x, 0, palletPos.z - 5.6);
```
Need `dir(angle) => new THREE.Vector2(Math.cos(angle), Math.sin(angle))` for x,z.
Need ensure positions are Vector3 with y0. Use helper.

Motion module and positions:
```
const cannonTeeth=10, minuteWheelTeeth=25, minutePinionTeeth=5, hourWheelTeeth=24;
const cannonPitchR=0.6; const minuteWheelR=1.5; const minutePinionR=0.3625; const hourWheelR=1.7375; // D=2.1
const minuteModule1=2*(cannonPitchR+minuteWheelR)/(cannonTeeth+minuteWheelTeeth) = 4.2/35=0.12
const minuteModule2=2*(minutePinionR+hourWheelR)/(minutePinionTeeth+hourWheelTeeth)=4.2/29=0.1448276
const minuteAxisPos = new Vector3(center.x + Math.cos(150°)*2.1, 1.6, center.z + Math.sin(150°)*2.1)
```
Actually layFlat maps shape y -> -z; contact direction formula still uses world x,z. Phase helper works with geometry angle? Gear geometry after layFlat -π/2, contact phase as above independent. Good.
Need hourWheelPos=center (0,1.6,0). minuteWheel geometry radius1.5; minutePinion radius0.362.
Need minuteWheel and pinion at y=1.6. Cannon at center y=1.6? If cannon meshes with minute, both same y=1.6. Hour also y=1.6. Hands y=2.05.
But center wheel at y=0, center pinion at y=0. Cannon pinion on same axis but y=1.6. It rotates center. There is a vertical connection invisible? Maybe add `cannon_arbor`? Not required. Could add `center_arbor` cylinder from y=-0.3 to2.0, named? We already have arbor maybe barrel. Add `center_arbor`? Unique. Could push. But requirement arbor one? It lists `arbor` maybe could be central arbor. Better use `arbor` as central arbor? But barrel also. We can have `arbor` at center axis vertical through motion and center wheel. It should rotate center? Let's make `arbor` name refer to center/cannon arbor, not barrel. Then barrel has no named arbor? Requirement just arbor. We can set `arbor` position center y=0.7 height3, rotates center? But cannon rotates center. The mainspring barrel has its own arbor but not required. Maybe use `arbor` on center axis; it rotates center (or fixed? Cannon pinion on center arbor; center arbor rotates center). Good. Set angleMap arbor: st.center. It visually connects center wheel and hands. But center wheel has teeth radius10, arbor radius0.5 passes through. Good. Then barrel lacks arbor; fine.
But requirement "mainspring_barrel, mainspring, arbor" probably arbor for mainspring barrel? In a watch, mainspring barrel has barrel arbor. But it's okay if arbor is center? Maybe should be barrel arbor. But center arbor also essential. They said includes: mainspring_barrel, mainspring, arbor, center_wheel... Could be barrel arbor. If arbor rotates center, it is inside center wheel, okay. Let's use `arbor` on barrel? Hmm.
Maybe create both `barrel_arbor` and `arbor`? Unique `arbor` can be barrel arbor; `center_arbor` extra. But not necessary. Let's make `arbor` vertical in barrel axis rotates barrel; it connects spring. Then add `center_arbor` for motion. Both unique. Requirement arbor present. Good.
`barrel_arbor` name? It's not in list but OK.
`center_arbor` part direct y=0.9 height3, rotates center? Could.

Need `cannon_pinion` at center y=1.6; rotates center. `center_arbor` rotates center.

Need hour wheel at center y=1.6 radius1.74; center wheel below y0. It may be above center arbor? Center arbor passes through, hour wheel has central hole? Our hour wheel gear geometry solid (no central hole) would intersect arbor. Need give hour wheel central hole radius ~0.55. Similarly minute wheel central hole maybe. For train wheels solid but have arbor? No. For motion gears, add central hole radius 0.55 so arbor visible. Create geometry with `centralHoleRadius`. Modify `createGearGeometry` with `centralHoleRadius`.
For minute_wheel radius1.5, central hole0.45; minute_pinion solid. Hour wheel central hole0.55.
For balance wheel torus open center; staff visible.
For barrel central hole7.0, barrel arbor visible.

Need `createGearGeometry` signature with centralHoleRadius.

Need `center_arbor` radius0.4 height3.5 at center y=0.85. Rotate center. It intersects center wheel solid? Center wheel solid; no issue visually maybe hidden. Hour wheel hole passes.

Need motion gears materials gold/steel. Use gold for hour wheel/minute wheel, steel pinions.

Need `minute_wheel` userData? Not required but maybe.

Need state for motion: compute in update:
```
setAngle('cannon_pinion', st.center);
setAngle('minute_wheel', -st.center * 10/25);
setAngle('minute_pinion', -st.center * 10/25);
setAngle('hour_wheel', st.hour);
setAngle('minute_hand', st.minute);
setAngle('hour_hand', st.hour);
setAngle('second_hand', st.second);
```
Need angleMap can include formulas. But `minute_hand` maybe geometry origin center, rotates minute. `second_hand` at fourth axis, rotation second. `hour_hand` at center axis? In real hour hand concentric center; yes, place hour hand at centerPos y=2.0. Rotates hour. Hour wheel also center axis. Good.
Minute hand at centerPos y=2.05.
Seconds hand at fourthPos y=0.3? If seconds hand usually on dial side, but put y=0.4 maybe above train? fourth wheel y=0, seconds hand could be y=0.4 near fourth. But movement top view, it will sweep over plate. Use y=0.4. It might collide with train bridge y=0.75? no, below bridge? Fourth is under train bridge? If seconds hand above fourth but under bridge? bridge above, okay. But hand under bridge not visible. Put y=1.8 above everything. Use y=1.85 for all hands. Seconds extends from fourth axis. It will be over bridge. Fine.

Need hour wheel y=1.6, hour hand y=2.05.

Need label offsets for hands maybe not.

Need `setAngle` uses refs. If missing, skip.
```
function setAngle(name:string, angle:number){ const p=refs[name]; if(p) p.rotation.y = angle + (p.userData.phase as number || 0); }
```
Need for parts that should not rotate but phase? no.

AngleMap record:
```
const angleMap: Record<string, (s: WatchState)=>number> = {
 mainspring_barrel: s=>s.barrel,
 mainspring: s=>s.barrel,
 barrel_arbor: s=>s.barrel,
 ratchet_wheel: s=>s.barrel,
 center_wheel: s=>s.center,
 center_pinion: s=>s.center,
 center_arbor: s=>s.center,
 third_wheel: s=>s.third,
 third_pinion: s=>s.third,
 fourth_wheel: s=>s.fourth,
 fourth_pinion: s=>s.fourth,
 escape_wheel: s=>s.escape,
 escape_pinion: s=>s.escape,
 cannon_pinion: s=>s.center,
 minute_wheel: s=>-s.center*10/25,
 minute_pinion: s=>-s.center*10/25,
 hour_wheel: s=>s.hour,
 minute_hand: s=>s.minute,
 hour_hand: s=>s.hour,
 second_hand: s=>s.second,
 balance_wheel: s=>s.balance,
 balance_staff: s=>s.balance,
 hairspring: s=>s.balance*0.55,
 pallet_fork: s=>s.pallet,
};
```
But `pallet_fork` phase stored. Good.
`second_hand` rotation.y = angle + phase; hand geometry extends +x; phase to orient zero to some angle? Set hand base orientation: seconds hand at fourth axis, at state0 angle0 points +x. That's okay. Minute/hour point +x at t=0 (12 o'clock?) In watch hands point up? Our movement plane; +z maybe 12? Not important. Could set phase -π/2 to point +z? If hands should point towards -z or +z? Camera front maybe -z. At t=0 time 0, minute/hour at 12 o'clock. Usually 12 is away from camera? If camera at z negative looking to target, +z is far/up. We can set hands phase to point +z (12) = contact angle π/2. For geometry +x local, driver phase = -π/2. Set phase for hands to -π/2? Then at state0 angle0, world +z. Good. Seconds hand phase maybe -π/2 + some offset? At t=0 seconds at 12 too. Use `phase=-Math.PI/2` for hands. For hour/minute maybe same. For seconds maybe maybe +? Set phase `Math.PI?` We'll set all hands userData.phase = -Math.PI/2 so point +z at t=0. But seconds hand on fourth axis may overlap bridge? okay.

Need pallet phase set after creating: `palletMesh.userData.phase = Math.PI/2 - contactAngle?` Wait geometry fork arms +x local angle0, so phase = -contactAngle. ContactAngle = atan2(escape.z-pallet.z, escape.x-pallet.x) = +π/2. Phase = -π/2. But with layFlat? direct geometry no layFlat. So same.
If phase -π/2, arms +x world angle π/2. Tail -x world -π/2. Good.

Need balance/hairspring phases: balance wheel torus symmetric, phase 0. Hairspring geometry outer end +x. If hairspring angleMap balance*0.55 plus phase maybe align outer to stud? At t=0 state0, outer +x, stud at +x. Good. Phase 0.
If hairspring breathing scale uses state.t: `const breath = 1 + 0.035*Math.sin(2π*2.5*t)`. But if hairspring rotation partial, outer end moves; OK. Set `hair.rotation.y = st.balance * 0.4; hair.scale.set(breath,1,breath);` It may move stud? no.

Need update dynamic: after set angles:
```
const hair=refs['hairspring']; if(hair){ const s=1+0.035*Math.sin(2*Math.PI*2.5*st.t); hair.scale.set(s,1,s); }
```
Need hairspring scale base? If userData.baseScale? Not necessary.

Need labels update maybe before render. Good.

Need `state` type with all angles. Define:
```
interface WatchState { t: number; balance: number; pallet: number; escape: number; fourth: number; third: number; center: number; barrel: number; second: number; minute: number; hour: number; }
```
Return object.

Need `step` maybe called from UI? no.

Need window types? Use any for __watch and __ready.

Need `renderer.setAnimationLoop(loop)`; inside `controls.update()` each frame even paused. Good.

Need first frame: `let readySet=false;`.

Now let's think about strict errors with `window.__ready`? Use `(window as any).__ready = true;`.

Need ensure no variables unused? Not strict by default. But if noUnusedLocals in tsc? Prompt only strict, noUnusedLocals not part strict. OK.

Potential issue: `THREE.ExtrudeGeometry` `curveSegments` type number. Good.

Potential issue: `Shape.absarc` for holes with false. For holes, need clockwise? In Three examples, holes paths use `holes.push(path)`; path can be clockwise or not. If winding same, maybe issues. I think three uses shape holes regardless of winding. If not, we can make hole path clockwise by `true`? In Shape holes examples: `const holePath = new THREE.Path(); holePath.absarc(10,10,5,0,Math.PI*2,true); shape.holes.push(holePath);` clockwise true. We'll use `true` for holes. For central hole use true. `absarc(x,y,r,startAngle,endAngle,clockwise)` true gives clockwise. Good.

`roundedRectShape` uses lineTo/arcs? Implement:
```
const shape=new THREE.Shape(); shape.moveTo(-w/2+r,-h/2); shape.lineTo(w/2-r,-h/2); shape.absarc(w/2-r,-h/2+r,r,-Math.PI/2,0,false); ...
```
Or simpler polygon with no rounding? Use `THREE.ShapeUtils`? Let's write robust:
```
function roundedRectShape(w:number,h:number,r:number){
 const s=new THREE.Shape();
 s.moveTo(-w/2+r,-h/2);
 s.lineTo(w/2-r,-h/2);
 s.quadraticCurveTo(w/2,-h/2,w/2,-h/2+r);
 s.lineTo(w/2,h/2-r);
 s.quadraticCurveTo(w/2,h/2,w/2-r,h/2);
 s.lineTo(-w/2+r,h/2);
 s.quadraticCurveTo(-w/2,h/2,-w/2,h/2-r);
 s.lineTo(-w/2,-h/2+r);
 s.quadraticCurveTo(-w/2,-h/2,-w/2+r,-h/2);
 return s;
}
```
Good.

Need create gear shape with holes maybe central hole. If central hole and spoke holes both. `centralHoleRadius` if >0 add. For spoke holes, add if rootR > hubR*2. But if central hole, hub is hole edge. Use `holeInnerR = Math.max(centralHoleRadius, hubR)`. For wheels no central hole, hub solid. For motion wheel central hole. Spokes maybe for train only.
Function:
```
function createGearGeometry(teeth,pitchR,module,thickness, tipFrac, rootFrac, centralHole=0, hubR=0, holes=0) {
 shape=...;
 const rootR=pitchR-module*0.62;
 if(centralHole>0) addCircleHole(shape,0,0,centralHole);
 if(holes>0){ const inner=Math.max(centralHole, hubR); if(rootR - inner > 1.2){ const mid=(rootR+inner)/2; const r=(rootR-inner)*0.33; for... absarc }
 }
 extrude...
}
```
For wheels, centralHole=0, hubR=1.5, holes=4. For barrel centralHole=7.2, hubR=7.2, holes=0.

Need `gearShape` with teeth maybe 0? no.

Need `createTrainWheelGeometry(teeth,pitchR,module,thickness)` call with hubR=Math.max(1.2,pitchR*0.12), holes= pitchR>4 ? 4 : 0.
Pinion geometry: tip .12 root .45 holes0 central0.

Need `createEscapeWheelGeometry`: teeth15, pitch1.875, module0.25, thickness0.22, tip .12 root .35? escape teeth pointed, use tip .1 root .38, holes0.

Need `mainspring_barrel` geometry: teeth72,pitch9,module0.25,thickness1.1,tip .2 root .35, centralHole=7.2, hubR=7.2, holes0. Material brass. It has open drum. Teeth on outer.

Need `ratchet_wheel` gear teeth maybe 30 radius4 module? If module not important. Use `createGearGeometry(30,4.0,0.25,0.3,0.2,0.35,0,1.2,3)`. Steel.

Need `crown` gear: teeth36 radius2.4 module0.12 thickness1.4 tip .18 root .3, centralHole=0.4? maybe stem through. centralHole=0.35, holes0. Material steel. Then rotate z π/2. Add stem.

Need `stem` part: cylinder radius0.38 length 4.5, rotate z π/2. Position center between crown and barrel: crownX = barrelPos.x - 3.0; stem center x=(crownX+barrelPos.x)/2? barrelPos.x=-10.5, crownX=-13.5 => center -12.0 length4.5 (spans -14.25 to -9.75) enters barrel? maybe too long into barrel? length3.6 center -11.7 spans -13.5 to -9.9. Good. Use length3.6. Crown radius2.4, stem radius0.38. Set crown position x=crownX. stem position x=(crownX + barrelPos.x)/2? -12.0 length3.6. Good.

Need `setting_lever` near stem: geometry length maybe6, rotate y 0.5, position x=barrelPos.x+2, y=-0.1, z=-2.5. Not important.

Need `click` near ratchet: position barrelPos.x+3.2,y=1.1,z=2.6, rotate y -0.6.

Need `center_arbor`: cylinder radius0.45 height3.2 center y=0.9, rotate center? But if center_arbor rotates center, phase 0. It will rotate; okay.
`barrel_arbor`: cylinder radius0.6 height1.8 center y=0.0, rotate barrel.

Need `mainspring` spiral inner 0.8 outer6.8 turns7 width0.18 material steel. It is inside barrel; if barrel rotates, spring rotates. But spring outer should attach to barrel inner wall; rotates barrel. Inner attaches to arbor maybe; but arbor rotates barrel? If both rotate together, spring not winding. In simulation, no need.

Need `hairspring` inner0.5 outer3.2 turns5 width0.07 material blued.

Need `balance_wheel` torus: `new THREE.TorusGeometry(5.8,0.5,24,80)` rotate x π/2? Torus default in XY plane, hole along z. We want in x-z plane hole along y. Rotate x π/2. Then local angle? Torus symmetric. Material polished steel. Balance wheel y=0.75.
Could add balance screws? Not required. Smooth rim. If torus alone, no spokes. Accept.

Need `balance_staff` cylinder radius0.28 height2.2 y=0.6? Set y=0.75 maybe. Rotates balance.

Need `stud` cylinder radius0.25 height0.7 y=0.95 at balance + (3.2,0,0)? HairOuter radius 3.2. Maybe stud radius0.22. It attaches to cock. It should not rotate. Fixed.

Need balance cock shape around balance and stud: center at balancePos + (1.5,0,0.5)? It should cover balance center and stud. Use bounding of balance and stud: min x balance.x-6, max stud.x+2; width ~17, z width 16. Use center x=balance.x+1, z=balance.z+0.5. Holes: balance, stud. Thickness0.35. y=1.35. Material gold bridge stripe. Screws. Text on train bridge only.

Need train_bridge shape center maybe (16.5,0.5) width18 height17. holes: third, fourth, escape, pallet. But if pallet z=-8, bridge height from -8.5 to8.5 covers. Good. y=0.75 thickness0.35. Screws corners.
Need train_bridge not cover balance; balance x=20.67 z=-12.85, outside.
Need escape bridge? We have train bridge includes escape and pallet. Requirement bridges plural: train bridge and balance cock and maybe barrel bridge? Could add `barrel_bridge` maybe not hide spring? It could be an arc bridge above ratchet only, center barrel but with big hole? Maybe skip. But plural satisfied by two. "the main plate and the bridges" plural at least 2. Good.
Maybe add `escape_bridge` as small separate overlapping to satisfy bridge plural more. But not needed. Could add `train_bridge`, `balance_cock` enough. The word bridges plural could be two. OK.

Need screws: train_bridge four, balance_cock four, maybe setting lever one =9. Count 9. Good.

Need label for `train_bridge`, `balance_cock`.

Potential issue: Bridge geometry with holes for jewels but jewels themselves maybe at same positions, and bridge holes radius0.7. Chaton radius0.55, jewel radius0.32. Good.

Need jewels at minute axis: lower/upper y maybe -0.3,1.25. Minute axis is at x=-1.82,z=1.05; train bridge not cover. Fine.

Need chaton positions for lower jewels maybe inside plate but visible? OK.

Need all parts names unique. `barrel_arbor`, `center_arbor`, `balance_staff`, `minute_pinion`, chatons etc.

Let's estimate parts count:
main_plate 1
train_bridge 2
balance_cock 3
mainspring_barrel4
mainspring5
barrel_arbor6
center_arbor7
ratchet8 click9 setting10 crown11 stem12
center_wheel13 center_pinion14 third15 third_pinion16 fourth17 fourth_pinion18 escape_wheel19 escape_pinion20
pallet21 balance_wheel22 hairspring23 stud24 balance_staff25
cannon26 minute_wheel27 minute_pinion28 hour_wheel29
hands3
jewels17 = 49
chatons17 = 66
screws9=75. Good.
Parts array includes all, unique. Some small parts not in angleMap (jewels, chatons, screws). That's fine.

Need if parts array includes `center_arbor` rotating with center, but center_arbor geometry cylinder axis y, phase0. Good.

Need state updates for `center_arbor` maybe. `barrel_arbor` barrel.

Need `click` no angle; but if click should rock? no.

Need `setting_lever` fixed. Crown fixed. Stem fixed.

Need `pallet_fork` angleMap pallet, phase set. But angleMap `s=>s.pallet` returns ±0.2. Good.

Need `balance_staff` angle balance, full. `balance_wheel` full. Hairspring partial.

Need `mainspring` full barrel? In real spring inner attached to arbor and outer to barrel; if both same no relative. But OK.

Need `mainspring_barrel` userData set after creation:
```
mainspringBarrelMesh.userData.teeth = data.barrel.teeth; etc.
```
For center wheel etc. Use helper `setWheelUserData(mesh, teeth,pinion,radius,pinionRadius)`.

Need `train.wheelData` in userData maybe all. For barrel pinion=0 pinionRadius=0.
For escapeWheel: teeth15 pinion8 radius1.875 pinionRadius1.
For minute/hour maybe not.

Need maybe `window.__watch.parts` as `parts`. If `parts` typed `THREE.Object3D[]`. Good.

Need state formula uses `train` object. Use `const train = { barrel:{teeth:72}, center:{teeth:80,pinion:12}, ... }` but TS property types inferred number. Good.

Need avoid name conflict `center` variable and state property. In code use `centerPos`, `st.center`.

Need `dir2` helper:
```
function polar(x:number,z:number){ return new THREE.Vector3(x,0,z); }
function offsetDir(pos, angle, dist){ return new THREE.Vector3(pos.x + Math.cos(angle)*dist, 0, pos.z + Math.sin(angle)*dist); }
```
Positions y 0 for train axes. For motion y set separately.

Need compute positions with exact distances:
```
const thirdPos = offsetDir(centerPos, c2tAngle, train.center.radius + train.third.pinionRadius);
```
Need `train.center.radius` etc defined. Use data object with radius.
```
const module = 0.25;
const train = {
 barrel: { teeth:72, pinion:0, radius: module*72/2, pinionRadius:0 },
 center: { teeth:80, pinion:12, radius: module*80/2, pinionRadius: module*12/2 },
 third: { teeth:75, pinion:10, radius: module*75/2, pinionRadius: module*10/2 },
 fourth:{ teeth:80, pinion:10, radius: module*80/2, pinionRadius: module*10/2 },
 escape:{ teeth:15, pinion:8, radius: module*15/2, pinionRadius: module*8/2 },
};
```

Need `phaseContact` helpers:
```
function contactAngle(a: THREE.Vector3, b: THREE.Vector3){ return Math.atan2(b.z-a.z,b.x-a.x); }
function driverPhase(a,b){ return -contactAngle(a,b); }
function drivenPhase(a,b,teeth){ return -(contactAngle(a,b)+Math.PI) - Math.PI/teeth; }
```
For driven with teeth count. If teeth=0? no.
For pallet phase: `-contactAngle(palletPos, escapePos)`.
For hands: phase hand = -Math.PI/2 (point +z). Actually if want at t=0 12: +z angle π/2, geometry +x angle0 -> θ=-π/2. Good.

Need assign phases when creating parts? We can set after creation:
```
centerWheel.userData.phase = driverPhase(centerPos, thirdPos);
centerPinion.userData.phase = drivenPhase(barrelPos, centerPos, train.center.pinion);
...
```
Need `setPhase(mesh, value)`.

Need order of creation before phases. Create parts, then assign phases and userData, then compute explode, labels.

Need dynamic state: `updateMechanism` gets state and updates. But if explode animates, positions updated separately. Labels update after positions.

Need `applyExplode` should not overwrite positions of parts that are children? All direct. For text child of bridge, parent moves, child local unchanged. Good.

Need compute explode offsets after all positions assigned. But for parts at positions that were modified by labels? no.
```
function finalizeExplode(){
 const groups = new Map<string, THREE.Object3D[]>();
 for(const p of parts){ const bp=p.position.clone(); p.userData.basePosition=bp; const key=`${bp.x.toFixed(2)},${bp.z.toFixed(2)}`; ... }
 for(const [key,list] of groups) { ... }
 // overrides
 for (const p of parts) {
   if(!p.userData.explodeOffset) p.userData.explodeOffset = new THREE.Vector3(0,0,0);
 }
}
```
Generic offset: For each part, base = list? But for group horizontal direction from movement center (4,-2). If group center equals movement center (hour wheel, cannon, center wheels), horizontal length small; fallback maybe choose directions spread by index not all same. For center axis, all parts same base xz; generic `horiz` length 0 -> fallback (0,-1). Then all horizontal same but y spread. Good.
But for parts like minute wheel at (min.x,min.z) count? maybe jewel lower/upper/gears. Horizontal direction from center. Good.
For parts at same axis but many (barrel axis: barrel gear, spring, arbor, ratchet, jewel, chaton, screw) count 7, horizontal direction from movement center left, y spread. Good.
For screws at bridge corners unique.

Override map:
```
const overrides: Record<string, THREE.Vector3> = {
 main_plate: new THREE.Vector3(0,-25,0),
 train_bridge: new THREE.Vector3(6,28,4),
 balance_cock: new THREE.Vector3(6,32,-8),
};
for name in overrides: parts find? Use refs[name]. Set offset directly.
```
Also for `mainspring_barrel` maybe override outward left and up? Generic okay.
For `hairspring` and `stud` maybe move up more? Could override `balance_wheel`: new Vector3(5,22,-10); hairspring(7,24,-8); stud(5,26,-4). Not necessary but nice.

Need `applyExplode` uses `p.userData.basePosition` and `p.userData.explodeOffset` as `THREE.Vector3`. In strict, userData is any. Cast.
```
const base = p.userData.basePosition as THREE.Vector3;
const off = p.userData.explodeOffset as THREE.Vector3;
if(base && off) p.position.copy(base).addScaledVector(off, f);
```
Need if parts added after finalize? We finalize after creation. Good.

Need UI toggle: if explode target changes. But `window.__watch.explode` function direct sets target/current. If user drags? no.

Need keyboard E key only if not input? Fine.
```
window.addEventListener('keydown',(e)=>{ if(e.key.toLowerCase()==='e') toggleExplode(); if(e.key.toLowerCase()==='p') watch.paused = !watch.paused; });
```
Button: explode and pause.
```
function makeButton(text, onClick) { const b=document.createElement('button'); b.textContent=text; b.style.cssText='...'; b.addEventListener('click', onClick); ui.appendChild(b); }
```
CSS: bottom left, background black color white.

Need `scene.add(ui?)` UI DOM not scene.

Need environment PMREM: `const room = new RoomEnvironment(); scene.environment = pmrem.fromScene(room, 0.04).texture;` RoomEnvironment maybe uses MeshStandardMaterial and lights; no assets. Dispose room? not necessary. PMREM dispose after.
Potential TS: `pmrem.compileEquirectangularShader()` not needed.

Need renderer output: `renderer.outputColorSpace = THREE.SRGBColorSpace;` If older maybe `outputEncoding = THREE.sRGBEncoding`. Use modern. Prompt likely modern.

Need ACES tone mapping: `renderer.toneMapping = THREE.ACESFilmicToneMapping;`

Need shadows: directional shadow camera bounds. For movement size ~50, set key light:
```
const key = new THREE.DirectionalLight(0xffffff, 2.5); key.position.set(20,45,15); key.castShadow=true; key.shadow.mapSize.set(2048,2048); key.shadow.camera.left=-35; right=40; top=30; bottom=-25; near=1; far=120; scene.add(key);
const fill = new THREE.DirectionalLight(0xdde7ff, 0.6); fill.position.set(-25,18,-18); scene.add(fill);
const rim = new THREE.SpotLight(0xfff0d8, 3, 100, Math.PI/5, 0.3); rim.position.set(-10,16,-40); scene.add(rim); maybe rim.castShadow false.
const ambient = new THREE.AmbientLight(0x202025, 1); scene.add(ambient);
```
Maybe spot light target? Set rim.target.position.set(5,0,-1); scene.add(rim.target). Good.
Background dark. Maybe add fog? Not.

Need camera: PerspectiveCamera(35, aspect, 0.1, 500). position (30,38,-28), target (4,0,-1). Orbit controls.

Need labels sprite scale maybe `sprite.scale.set(10,2.5,1)`. If canvas aspect 4:1, scale width/height ratio 4. Use 12,3. Good.

Need ensure sprite material `depthTest: false` and `depthWrite:false`. It will draw over everything, good.

Potential issue: With many labels, text large over screen. Maybe smaller scale 7,1.8 and renderOrder 999. Good.

Need `makeLabelSprite`: canvas 512x128 aspect4. Draw semi rounded rect. `ctx.globalAlpha=0.4; fillRect black; globalAlpha=1; ctx.font='bold 54px sans-serif'; fillText white`.

Need `updateLabels`: if label target has `userData.basePosition`, but world position enough. For rotating parts, world position same if pivot at origin. For hands pivot axis. Good.

Need state() return object. In `step`, update time. `reset` time=0.
Potential requirement "sets the time t to 0 and every angle to 0." Since angles computed from t, okay. But explode maybe unchanged. Good.

Need `paused` initial false. Render loop if not paused step. But if step is called inside loop, then updateMechanism after step. If paused, no step but updateMechanism uses current state (maybe from reset). Good.

Need if `dt` negative on first frame: last initialized performance.now(); In animation loop time param maybe not matching? Use param; first delta maybe 0. If negative guard.

Need `performance.now()` not necessary if param used. `let last=performance.now();` callback time param may be performance.now-ish. Use param and if `!isFinite`.
```
renderer.setAnimationLoop((now:number)=>{ const delta=(now-last)/1000; last=now; if(delta>0) { ... } })
```
If first delta 0, no step. Good.

Need `applyExplode` called before first render? explodeCurrent=0 apply initial? Parts positions base already. But applyExplode(0) not necessary. Could call after finalize to set base? It doesn't change. OK.

Need ensure `__ready` after first render: after render call. If animation loop never? It will.

Let's think about depth of field optional: Skipping. Good.

Now code skeleton:
```
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

interface WatchState {...}
let simTime=0;
const parts: THREE.Object3D[]=[];
const refs: Record<string, THREE.Mesh>={};
// textures and materials
// scene setup
// helpers ... after scene? materials need textures.
```
Need helpers using THREE, can be defined before scene.

Strict: Functions return types maybe inferred. For arrays of BufferGeometry, define.

Potential problem: `mergeGeometries` import path maybe `BufferGeometryUtils.js` exports `mergeGeometries`. In older three, `mergeBufferGeometries`. Which version? The prompt likely current. But if version older, compile error. To be safer, import `import * as BufferGeometryUtils from 'three/addons/utils/BufferGeometryUtils.js';` and use `(BufferGeometryUtils as any).mergeGeometries ?? (BufferGeometryUtils as any).mergeBufferGeometries`? But TS strict and type any? We can do:
```
import * as BufferGeometryUtils from 'three/addons/utils/BufferGeometryUtils.js';
const mergeGeosFn: ((geos: THREE.BufferGeometry[], useGroups?: boolean) => THREE.BufferGeometry | null) = (BufferGeometryUtils as any).mergeGeometries || (BufferGeometryUtils as any).mergeBufferGeometries;
```
This avoids name uncertainty and strict? `any` okay. But import namespace might be typed. Good. Let's do this to be robust. If merge fn undefined, fallback: we can write a simple merge function ourselves. Better: implement own simple merge? We can avoid import entirely! Let's implement `simpleMergeGeometries(geos: THREE.BufferGeometry[]): THREE.BufferGeometry` manually. It can concatenate position, normal, uv arrays from non-indexed geometries. This avoids addon dependency beyond OrbitControls/RoomEnvironment. Good idea.
Implement:
```
function mergeGeos(geos: THREE.BufferGeometry[]): THREE.BufferGeometry {
 const nonIndexed = geos.map(g => g.index ? g.toNonIndexed() : g);
 let posCount=0; const attrs = ['position','normal','uv'];
 let total=0; for(g of nonIndexed) total += g.attributes.position.count;
 const posArr = new Float32Array(total*3); const normArr=...; const uvArr=...;
 let offset=0;
 for(const g of nonIndexed){ const pa=g.attributes.position; ... copy with set? 
   const count=pa.count; for(let i=0;i<count*3;i++) posArr[offset*3+i]=pa.array[i]; ... offset+=count;
 }
 const geo=new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(posArr,3)); ...
 return geo;
}
```
Need if some geometry lacks uv? Box/Cylinder/Extrude have uv. If not, create zeros. But we only use with uv. To be robust: if uv undefined fill zeros.
This avoids import BufferGeometryUtils. Nice. Then only imports three and two addons. RoomEnvironment maybe could also be manual? Prompt suggests RoomEnvironment; okay.
Need `mergeGeos` used for many small merges. Performance okay.
Potential issue: Non-indexed geometries from `toNonIndexed` have duplicated vertices; we then create new geometry. Normals copied. Good.

If geometry has other attributes? not needed.

Need `nonIndexed` returns BufferGeometry. For Cylinder, has index. Good.

Now RoomEnvironment import. If types? OK.

Potential issue: `RoomEnvironment` not exported in some three versions? It is. Could fallback with simple environment? Prompt suggests. Use import. If import fails, code fails. But required? "e.g. RoomEnvironment". We can also create a simple environment cube with canvas gradients to avoid addon? But prompt says addons from 'three/addons'. Use RoomEnvironment. Good.

Need no postprocessing. Good.

Let's design `mergeGeos` robust:
```
function mergeGeos(geos: THREE.BufferGeometry[]): THREE.BufferGeometry {
  const arr: THREE.BufferGeometry[] = [];
  for (const g of geos) arr.push(g.index ? g.toNonIndexed() : g);
  let total=0;
  for (const g of arr) total += g.attributes.position.count;
  const pos = new Float32Array(total*3);
  const nor = new Float32Array(total*3);
  const uv = new Float32Array(total*2);
  let off=0;
  for(const g of arr){
    const pc=g.attributes.position as THREE.BufferAttribute;
    const nc=g.attributes.normal as THREE.BufferAttribute | undefined;
    const uc=g.attributes.uv as THREE.BufferAttribute | undefined;
    const count=pc.count;
    pos.set(pc.array.subarray(0, count*3), off*3);
    if(nc) nor.set(nc.array.subarray(0,count*3), off*3); // normals zero otherwise
    if(uc) uv.set(uc.array.subarray(0,count*2), off*2);
    off += count;
  }
  const geo=new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos,3));
  geo.setAttribute('normal', new THREE.BufferAttribute(nor,3));
  geo.setAttribute('uv', new THREE.BufferAttribute(uv,2));
  return geo;
}
```
If `pc.array` may be Float32BufferAttribute; `subarray` works. Good. If no normals, default zero normals causing black? Our parts all have normals. But after merge, normals of translated boxes? Box geometry has normals; translations don't change. Rotations applied via geometry.rotate/applyMatrix4 update normals? `applyMatrix4` transforms normals? In Three, BufferGeometry.applyMatrix4 transforms position and normals (uses normalMatrix). Good. We use geometry.translate, rotate. Good.

Need for `CylinderGeometry` after rotate? Cylinder axis y to x via `geo.rotateZ(Math.PI/2)` updates normals. Good.

Potential issue: `ShapeGeometry` has index; if used in merge? We don't merge shapes except screw head extrude. OK.

Need `mergeGeos` normals from screw head extrude. Fine.

Now `createScrewGeometry` with merge uses `layFlat(head)` where head is extrude indexed; layFlat rotates. Then merge with stem. Good.

Now `createGearGeometry` for gear shape with holes might produce large geometry with normals from extrude. OK.

Need maybe set `geo.computeVertexNormals()` for spiral ShapeGeometry? ShapeGeometry normals +z. layFlat -π/2 -> normal? rotate -π/2: normal (0,0,1) -> y' = z? y' = y cos - z sin = 0*0 -1*(-1)=1. normal up. Good.

Need `mainspring` material DoubleSide, so normals not important.

Now `addPart` casts shadows. For very small jewels, cast false.

Let's detail materials and textures before parts. Need scene environment for PMREM before materials? Materials can use scene.environment globally automatically. We can create materials before scene env? It doesn't matter; env set scene.environment applies to all MeshPhysical if no material.envMap. So set scene.environment early. But PMREM uses renderer. Order: create renderer, scene, env, then materials. Good.

Need `renderer.domElement` style maybe absolute? default block. `document.body.appendChild`. Add `document.body.style.margin='0'; document.body.style.overflow='hidden';`.

Need `controls = new OrbitControls(camera, renderer.domElement);`

Now write full code in final. But before final, ensure no syntax mistakes.

Let's pseudo-code functions with types.

```
const parts: THREE.Object3D[] = [];
const refs: Record<string, THREE.Mesh> = {};

function addPart(name:string, geometry: THREE.BufferGeometry, material: THREE.Material, position: THREE.Vector3, opts: PartOpts = {}): THREE.Mesh {
 const mesh = new THREE.Mesh(geometry, material);
 mesh.name=name;
 mesh.position.copy(position);
 mesh.castShadow = opts.cast !== undefined ? opts.cast : true;
 mesh.receiveShadow = opts.receive !== undefined ? opts.receive : true;
 mesh.userData.phase = opts.phase ?? 0;
 scene.add(mesh);
 parts.push(mesh);
 refs[name] = mesh;
 return mesh;
}
```
But `scene` defined after? Functions can use scene if hoisted? We define addPart after scene. Helpers that need scene after scene creation. Good.

Need `PartOpts` interface.

`setWheelData`:
```
function setWheelData(mesh: THREE.Mesh, teeth:number, pinion:number, radius:number, pinionRadius:number){
 mesh.userData.teeth=teeth; mesh.userData.pinion=pinion; mesh.userData.radius=radius; mesh.userData.pinionRadius=pinionRadius;
}
```

`contactAngle` etc.

Now creation order:
1 textures/materials.
2 main plate.
3 bridges.
4 train parts.
5 barrel/ratchet/click/crown/stem/setting.
6 motion/hands.
7 balance/pallet/hair/stud.
8 jewels/chatons/screws.
9 labels.
10 finalize explode.

Need positions for motion before creating parts. Compute after train positions.

Let's compute variables:
```
const centerPos = new THREE.Vector3(0,0,0);
const barrelPos = new THREE.Vector3(-(train.barrel.radius + train.center.pinionRadius), 0, 0);
const c2tAngle = Math.PI * 0.25;
const thirdPos = new THREE.Vector3(centerPos.x + Math.cos(c2tAngle)*(train.center.radius + train.third.pinionRadius),0, centerPos.z + Math.sin(...));
const t2fAngle = 0.0;
const fourthPos = ... third + cos0*(third.radius+fourth.pinionRadius)
const f2eAngle = -Math.PI * 0.45;
const escapePos = ... fourth + ...
const palletPos = new THREE.Vector3(escapePos.x, 0, escapePos.z - 4.6);
const balancePos = new THREE.Vector3(palletPos.x, 0, palletPos.z - 5.6);
```
Motion:
```
const motionD = 2.1;
const minuteModule1 = (2*motionD)/(35) = 0.12;
const minuteModule2 = (2*motionD)/(29) ≈ 0.1448275862;
const minuteAxisAngle = Math.PI * 5/6;
const minuteWheelPos = new THREE.Vector3(centerPos.x + Math.cos(minuteAxisAngle)*motionD, 1.6, centerPos.z + Math.sin(...));
const hourWheelPos = new THREE.Vector3(centerPos.x, 1.6, centerPos.z);
const cannonPos = new THREE.Vector3(centerPos.x, 1.6, centerPos.z);
const minutePinionPos = minuteWheelPos;
```
Need minuteWheel radius = motionD - cannonR? cannonR = minuteModule1*10/2 =0.6; minuteR=1.5. Yes.
minutePinionR = minuteModule2*5/2 =0.3620689655. hourR=minuteModule2*24/2=1.737931. Sum=2.1.
Good.

Need for minuteWheel geometry: `createGearGeometry(25,1.5,0.12,0.28,0.22,0.35,0.45,0,0)` central hole 0.45, no spokes.
minutePinion: teeth5 pitch0.362, module0.1448, thickness0.3, tip0.1 root0.45.
Hour wheel: teeth24 pitch1.7379 module0.1448, thickness0.22 central hole0.55, tip0.24 root0.36.
Cannon pinion: teeth10 pitch0.6 module0.12 thickness0.3 tip0.1 root0.45.

Need hands positions y: minuteHandPos center (0,2.05,0), hourHandPos (0,2.15,0)? To avoid overlap, hour shorter maybe lower? Use minute y=2.05, hour y=2.15, seconds y=2.05 at fourth. Hands may overlap if same time? Fine.
Second hand at fourthPos x,z y=2.05.

Need labels offsets for hands maybe not.

Now bridge geometries positions:
Train bridge: use center `(16.5, 0.0?)` Actually bbox of third(7.95,7.95), fourth(18.58,7.95), escape(20.67,-2.85), pallet(20.67,-8.35). Center x ~17, z ~0.2. width=18, height=17. Use center `trainBridgeCenter = new THREE.Vector3(17, 0.75, 0.3); width 18 height 17`. But if center.z=0.3, holes: third z=7.95 -> local z=7.65 (within 8.5), pallet z=-8.35 -> local -8.65 just outside half 8.5. Need height 19 or center z=0.0? half9.5. Let's set center z=0.2, h=19 (half9.5), pallet local -8.55 OK. width: third x=7.95 center17 local -9.05 half9.5, OK. Use w=19, h=19. Holes radius0.7.
Balance cock: balance z=-12.85, stud z=-12.85 x+3.2=23.87. center x=22.0, z=-12.0, w=17, h=16. Holes balance local (-1.33, -0.85? shape y = -(z-center.z)= -0.85? if balance z -12.85, center -12 => shape y=0.85? Actually createBridgeGeometry expects world hole x,z and converts. Good.
Balance cock y=1.35.

Need `createBridgeGeometry` holesWorld array with r maybe 0.75 for jewels, stud hole radius0.28? Use different.
```
holes: [{x:thirdPos.x,z:thirdPos.z,r:0.75}, ...]
```

Need bridge material: stripe. For bridge bevel, maybe `side=THREE.FrontSide`. Good.

Need `bridgeMesh` receiveShadow true cast true. But holes may allow see through. OK.

Need text on train_bridge: local world z maybe center z - 4? We want text near bottom (negative z). local z = worldZ - center.z = -7? Plane height 2, width 16. Place at local z=-5. `textMesh.position.set(0,0.23,-5); textMesh.rotation.x=-Math.PI/2; textMesh.scale.set(16,2,1);` Plane geometry default 1x1? Use `new THREE.PlaneGeometry(16,2)`. Rotate. Add as child of train_bridge. But if bridge material has bevel top y=0.175, text y=0.2 relative child (since parent position y=0.75, local y above). Good.
Need material transparent, depthWrite false. `textMesh.name='bridge_text'; textMesh.renderOrder=2;` Not part.

Need labels maybe `labelHolder` group added to scene. Labels not in parts.

Now finalize explode overrides:
```
const explodeOverrides: Record<string,THREE.Vector3> = {
 main_plate: new THREE.Vector3(0,-28,0),
 train_bridge: new THREE.Vector3(8,30,5),
 balance_cock: new THREE.Vector3(7,35,-9),
 mainspring_barrel: new THREE.Vector3(-18,0,0),
 center_arbor: new THREE.Vector3(0,20,0),
 center_wheel: new THREE.Vector3(0,4,0), // maybe horizontal? center axis generic.
 center_pinion: new THREE.Vector3(0,10,0),
 cannon_pinion: new THREE.Vector3(-6,18,6),
 minute_wheel: new THREE.Vector3(-10,12,10),
 hour_wheel: new THREE.Vector3(6,14,-12),
 hairspring: new THREE.Vector3(8,24,-12),
 balance_wheel: new THREE.Vector3(10,18,-14),
 balance_cock: ...
};
```
But overrides can conflict with generic y spread. Direct override sets offset for part; same axis parts with separate overrides? Need for center stack: center_wheel, center_pinion, center_arbor, cannon, hour, hands all at center axis. If overrides for some, others generic y spread? Could be messy. Better rely generic y spread for same-axis, except big bridges/plate. For same-axis gears, generic offsets with spread good. But hour wheel at center axis has same base as center wheel; spread list includes centerWheel, centerPinion, centerArbor, cannon, hourWheel, hands, jewels/chatons. That is many (~10), spread 2.5 -> y range ±12. Good. But horizontal same fallback (0,-1) for center axis -> all move same horizontal and different y. That separates. So only override main_plate, train_bridge, balance_cock maybe. Maybe `mainspring_barrel` generic moves left/up spread; fine. `hairspring` at balance axis same as balance/staff/stud; spread. Could override for more visible. Keep minimal.
Generic for center axis horizontal length zero fallback direction (0,0,-1)? If center xz = movementCenter? We set movementCenter (4,-1), centerPos (0,0) distance sqrt17=4, not zero; horizontal dir from center to center axis: (-4,1) normalized. Good. Not all horizontal exactly same? For center stack yes all same. Good.
For minute axis, horizontal from movement center. OK.
Generic offset distance maybe `15 + horizLen*0.35 + Math.abs(base.y)*2`. For center stack horizLen=4.1 ->16.4. Spread y= (idx-(n-1)/2)*3.0. Good.
For parts at same axis but different y (jewels lower/upper), base.y in layerY? We'll include `base.y*2.5` maybe. But spread handles.
Need group list includes screws? Screws unique, no spread.
Compute:
```
const horiz = new THREE.Vector3(base.x-movementCenter.x, 0, base.z-movementCenter.z);
if(horiz.length()<0.5) horiz.set(0,0,-1);
horiz.normalize();
const hDist = 18 + horizLen*0.4;
const ySpread = (idx - (list.length-1)/2) * 3.0;
const offset = horiz.multiplyScalar(hDist);
offset.y += ySpread + base.y * 4;
```
If many at center n=10, ySpread range -13.5..13.5, base.y*4: center wheel y0, bridge? Not center. OK. For jewels lower base.y=-0.3 -> -1.2, upper1.2.
For parts at center arbor y0.9, plus spread. Good.
But for screws on train_bridge, unique groups, ySpread0, base.y1.0*4=4. horizontal out. OK.
For main_plate base center maybe movementCenter (4,-1) exactly if we set plate center (4,-1). Then horizontal len0 fallback, y base -0.7*4=-2.8, hDist18. Override to -28 y anyway.
For bridges, base center maybe not movement center, horizontal outward; override.

Need after finalize, call `applyExplode(0)`? Base positions already. But offsets set. Not needed but can.

Need state updates with phase. `refs` includes all parts. For parts like jewels with userData.phase default0; angleMap absent no update.

Need `updateMechanism` set rotations for parts in angleMap. It must not override parts fixed with non-zero rotation set manually (e.g. stem, crown, setting lever have mesh rotation.z etc). If they are in angleMap, rotation.y would override. Ensure angleMap only for parts that should rotate around y. Crown not. Click maybe no. setting lever no. Good.
But for parts with initial rotation other than 0 (e.g. pallet phase uses rotation.y, click maybe rotation.y set manually? We won't set click rotation.y if not angleMap? We can set `click.rotation.y = -0.6`. Since not angleMap, preserved.
For balance cock? no.

Need for hands: initial rotation maybe none; phase -π/2. `setAngle` sets rotation.y. Good.
For crown/stem: geometry rotated z; rotation.y maybe 0. Good.

Need `second_hand` at fourthPos y=2.05. Its rotation.y state angle + phase -π/2. At state0 points +z. Good.

Need state angles maybe very large; sin balance uses time directly, not tau. Good.

Now potential issue: In update, `setAngle('second_hand', st.second)` but second_hand phase -π/2; at tau0 angle0. But escape wheel state discrete; fourth hand should jump at beats, not continuous. State uses tau=floor(k/5), so fourth/fourth hand are stepwise. Good. Balance continuous sin. Pallet flips discrete. Escape discrete. Great.

Need ensure second hand at fourth axis jumps; yes.

Need maybe minute/hour hands jump? center=fourth/60 uses tau discrete; jumps every 5s by 0.01047 rad? Actually center step every beat? tau increments by 0.2, center increments 2π*0.2/3600=0.000349 rad, tiny. Real minute hand jumps with escapement. Good.

Need `state().tau`? Not required. Return no tau.

Need exact ratio for third formula: given `third = -fourth * fourth.pinion / third.teeth` (with fourth.pinion=10, third.teeth=75). Good. Not `third.pinion`. The prompt says `third(t) = -fourth(t) * fourth.pinion / third.teeth`. Use that.

Need center formula independent tau; center=2πτ/3600.

Need barrel = -center*center.pinion/barrel.teeth.

Need escape = -k * 2π/30.

Need pallet = 0.2 * (k even ?1:-1). If k=0 ->1. Real fork? At t0 maybe one side. OK.

Need `balance = 1.2*Math.PI*Math.sin(2*Math.PI*2.5*t)`.

Need if t exactly at beat, sin0. k floor includes beat? At t=0.2 (k=1) sin π=0; k odd -> -0.2. Good.

Now write code in final. But before final, let's check for possible runtime errors.

- `pmrem.fromScene(new RoomEnvironment(), 0.04)` returns WebGLRenderTarget; `.texture`. Need dispose? fine.
- `THREE.PMREMGenerator(renderer)` requires renderer created. Yes.
- `renderer.domElement` after create. Good.
- `scene.environment = envTex;` If using MeshPhysicalMaterial with transmission, needs `scene.environment`. Good.
- `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` if devicePixelRatio undefined? window has. Good.
- Resize: `camera.aspect=window.innerWidth/window.innerHeight; camera.updateProjectionMatrix(); renderer.setSize(...)`.
- Button `document.body.appendChild(ui)`; button style. Good.

Potential compile error with `THREE.Material` and `MeshPhysicalMaterial` properties like `clearcoat`? yes.
Potential compile error with `THREE.CanvasTexture` colorSpace property: In older TS types, maybe `encoding` only. But current likely. If not, code fails. Could avoid setting colorSpace to be safe. But prompt likely current. We can use `(tex as any).colorSpace = THREE.SRGBColorSpace;` to avoid strict error if property missing? If THREE.SRGBColorSpace missing also error. Could use `(tex as any).colorSpace = 'srgb';` But better use standard. Use `const tex = new THREE.CanvasTexture(canvas); (tex as any).colorSpace = THREE.SRGBColorSpace;` If SRGBColorSpace not in type but constant exists? Might compile if constant exists. If no, maybe. Could do `(tex as any).colorSpace = (THREE as any).SRGBColorSpace ?? 'srgb';` to be safe. Similarly `renderer.outputColorSpace = (THREE as any).SRGBColorSpace;` But strict? Assigning any to any? `renderer.outputColorSpace` maybe exists. Use `renderer.outputColorSpace = (THREE as any).SRGBColorSpace;`.
`renderer.toneMapping = THREE.ACESFilmicToneMapping;` standard.
`THREE.SRGBColorSpace` might exist. But to be extra robust:
```
const SRGB: any = (THREE as any).SRGBColorSpace || (THREE as any).LinearSRGBColorSpace || 'srgb';
```
But setting colorSpace to string OK. Use any.
Similarly `THREE.PCFSoftShadowMap` standard.

Potential compile error with `OrbitControls` import if no types? Should be. Could cast? Not.

Need use `let controls: OrbitControls;` and assign. `controls.update()` method. Good.

Potential issue: `document.createElement('canvas')` inside helper before DOM? OK.

Potential issue: `mergeGeos` normals zero if normal attribute missing. All have.

Potential issue: ExtrudeGeometry for screw head with Shape hole may produce UV; merge with cylinder. Normals ok.

Potential issue: `absarc` for holes: `path.absarc(0,0,radius,0,Math.PI*2,true);` This creates hole path but doesn't `closePath`? It closes arc. Good.

Potential issue: Gear shape with holes and extrude: Holes may be too close to root causing invalid triangulation. Check parameters:
- center wheel teeth80, pitch10, root=10-0.155? Wait module0.25: root = pitch - module*0.62 = 10 - 0.155 = 9.845. I earlier used 0.65? In createGearShape rootR = pitchR - module*0.62. So root ~9.845. HubR1.5, holes mid5.67 r2.47, outer8.14, inner3.2 safe. Good. But tooth root only 0.155 from pitch? Tooth very shallow? module0.25, add module*0.48=0.12, root 9.845. Real gear depth ~0.56mm. Our tooth height 0.27mm. Fine. Mesh clearance: tip A=10.12, root B pinion=1.5-0.155=1.345; pitch distance=11.5? For barrel->center: barrel root=8.845? center pinion tip=1.62, distance=10.5? Wait barrel radius9, center pinion1.5 distance10.5. Barrel tip=9.12, center pinion root=1.345, separation=10.5 -9.12 +1.345? =2.725? huge because root of B is 1.345 from center, tip A at9.12, gap from A center to B root along line =10.5-1.345=9.155, gap0.035. Good small. Tooth sides might approximate. OK.
For center->third: center tip10.12, third pinion root=1.095, distance11.25, gap=11.25-1.095=10.155, gap0.035. Good. Nice.
Need `rootR = pitchR - module*0.62`, `tipR = pitchR + module*0.48`; total tooth height1.1m, gap0.16m? With mesh: distance = pA+pB. TipA=pA+0.48m. rootB=pB-0.62m. Separation along line: d - rootB - tipA = pA+pB - (pB-0.62m) - (pA+0.48m)=0.14m. Good.

Potential issue: Gear teeth trapezoid at root: rootHalf maybe0.35 pitch, tipHalf0.22 pitch. At root, tooth width 0.7 pitch; gap0.3 pitch. At tip width0.44. Might look wide but okay. For pinion rootHalf0.45, tip0.1.

Potential issue: Escape wheel tooth count 15, module0.25, root=1.718, tip=1.995. Pallet fork stones at local x3.5 and z±1.1; distance to escape pivot? Escape axis world, pallet pivot; phase aligns. Stone positions after phase -π/2: local +x maps world +z; local ±z? Direct fork geometry has z ±1.1; after mesh rotation -π/2: local z maps? Rot y -π/2 transforms point (x,z) with x=3.5,z=±1.1. World x'=x cos + z sin = 3.5*0 + z*(-1)= -z? x' = -z, z'=-x sin? sin -π/2=-1, z' = -x*(-1)+z*0=3.5. So stones world relative pallet: (-1.1,+3.5) and (1.1,3.5). Escape center relative pallet: (0,+4.6). Stones bracket escape x ±1.1 at z+3.5, good near radius 1.995. Good.
Tail local (-2.1,0) world after phase -π/2: x'=0? local -2.1 -> z'=2.1? Wait x=-2.1,z=0 => x'=0, z'=-(-2.1)*(-1)? Formula z'=-x sinθ+z cosθ; θ=-π/2, sin=-1, z' = -x*(-1)=x? For x=-2.1, z'=-2.1. So tail world z -2.1 (toward balance at z-5.6), good.

Potential issue: Pallet stones maybe not exactly at escape teeth radius but okay.

Need balance cock hole for balance and stud. Hairspring outer radius 3.2; stud radius0.25; balance cock hole for stud r0.35. Balance hole r0.75 for jewel/chaton. Good.

Need chaton around balance jewel maybe at y1.1? Balance cock bottom y1.15? Jewel upper at y1.1, chaton y1.05? Could be under cock. OK.

Potential issue: `center_arbor` rotating center at y0.9 might intersect `center_wheel` solid, but inside; visible above center wheel maybe. OK.

Potential issue: `hour_wheel` at center y1.6 and `center_arbor` radius0.45, hour wheel central hole0.55; good. `cannon_pinion` also central hole? Cannon pinion solid? It should be on arbor, maybe hole0.35. Set centralHole0.4. `center_arbor` radius0.45 intersects cannon? Cannon radius0.6, central hole0.45? Use centralHole0.45. Good. `minute_wheel` central hole0.45 on minute axis; minute_pinion solid maybe has center? The pinion should have pivot on minute staff; we didn't add staff. Could add central hole? Pinion solid intersects no staff. Could add `minute_staff`? Not necessary. But for visual, add `minute_staff` cylinder at minute axis y0.9 height2.5, rotates minuteWheel angle? Unique name maybe. Not required. Could push. But angleMap? It should rotate with minute axis. Add `minute_staff` to angleMap. Good. Similarly hour staff? center_arbor.
Balance staff done. Escape/pallet staff? Could add `escape_staff`, `pallet_staff`? Not required. Maybe add `escape_staff` cylinder at escape y0.4, rotates escape. `pallet_staff` at pallet y0.4, rotates pallet. This adds realism and parts. But angleMap for staff. Add? Parts count already enough. Could add `escape_staff`, `pallet_staff`. Ensure no angleMap conflict. Good.
Third/fourth staff? Not needed.

Need maybe add `barrel_bridge`? no.

Need state for `minute_staff`: same as minuteWheel.

Now `makePart` opts for cast false: For tiny parts `cast:false`. Need still receive? maybe.

Now finalize `__watch` after loop? Set before loop too. `const watch: any = {...}; (window as any).__watch = watch;`

Need if `window.__watch.state()` called before scene ready? scene created before watch? Yes.

Potential issue: state uses `train` object; train defined before state function? We can define state function after train. But watch object needs state function; can use function declaration hoisted if defined. We'll use function declaration. `function state(): WatchState { ... }` after train.

Potential issue: `simTime` mutable; reset changes.

Potential issue: In loop, after step, call `applyExplode` if animating before `updateMechanism`? Positions and rotations independent. But if `explodeCurrent` lerp uses `dt`, do before update.

Loop code:
```
let last = performance.now(); let first = true; let explodeCurrent=0, explodeTarget=0;
function loop(now:number){
 const dt = Math.max(0, Math.min((now-last)/1000, 1/30));
 last=now;
 if(!watch.paused) step(dt);
 if(Math.abs(explodeTarget-explodeCurrent)>0.001){ explodeCurrent += (explodeTarget-explodeCurrent)*Math.min(1, dt*4+0.01); applyExplode(explodeCurrent); }
 else if(explodeCurrent !== explodeTarget){ explodeCurrent=explodeTarget; applyExplode(explodeCurrent); }
 updateMechanism();
 updateLabels();
 controls.update();
 renderer.render(scene,camera);
 if(!first){ first=false; (window as any).__ready=true; }
}
renderer.setAnimationLoop(loop);
```
If paused dt still used for explode. If dt 0 first, explode not animate. OK.
But if `dt` is clamped 1/30, animation speed constant.

Need `watch.explode` function: `setExplode(f:number){ const v=clamp01(f); explodeCurrent=v; explodeTarget=v; applyExplode(v); }`
Toggle: `explodeTarget = explodeTarget > 0.5 ? 0 : 1;`
But if current not equal target, direct setExplode sets both. If E pressed while animation, target toggles; current continues lerp. Good.

Need if `watch.explode` called while animating? sets both.

Potential issue: `watch.paused` is a property; UI pause button toggles. In loop `if (!watch.paused)` any. Good.

Need `updateMechanism` if state uses huge t; angles may be >1e9; Three rotation handles? It sets huge floats; sin/cos in GPU okay? Could wrap rotations to avoid precision loss? Requirement angles not wrapped in state(). But visual rotations could wrap for rendering to avoid artifacts. We can set rotation modulo 2π for meshes. State returns unwrapped. In `setAngle`, do `mesh.rotation.y = THREE.MathUtils.euclideanModulo(angle + phase, Math.PI*2)`? This preserves visual but not object.rotation exact; okay. Requirement says rotate every wheel with angles from state(), not necessarily unwrapped. But if large t, precision issue. Use modulo for rendering. However for gear meshing, using modulo of each part individually still correct because all related angles modulo 2π and phases. For pallet ±0.2 no issue. Balance sin small. Good.
```
function setAngle(name, angle){ const p=refs[name]; if(p){ const a=angle+(p.userData.phase as number||0); p.rotation.y = a % (Math.PI*2); } }
```
Modulo negative okay. JS `%` negative but rotation fine. Could use `a - Math.floor(a/(2π))*2π`. Not necessary.

But if we modulo each angle, the relative phases still okay? If stateB = -k stateA + constants, modulo separately should maintain because modulo of congruent values. Yes.

Need state returns unwrapped. Good.

Potential issue: `balance` sin with large t: precision maybe; state() as requested uses `Math.sin`, okay. Render uses same. Good.

Need if state called after huge t, `Math.floor(5*t)` huge maybe precision. OK.

Now labels offset vector creation: `new THREE.Vector3(0,2.2,0)`. Good.

Need maybe label positions for exploded parts: update target world position. But labels depthTest false. Good.

Need ensure `parts` array includes objects with `name` non-empty. `addPart` sets. Jewels loop names. Screws names. Good.

Now let's assemble final code. We need be careful with variable names not colliding with function `state`. Use `watchState`.

Let's write code. We'll include comments? OK. Final must be single ts block. Ensure no extraneous text.

Double-check imports: Only RoomEnvironment and OrbitControls. Good.

Potential TS: `let controls: OrbitControls;` used before assignment? In resize handler and loop after assignment. TS may complain "used before assigned"? We assign in top-level. If handler defined before assignment, TS can infer maybe assigned? Strict use before assign? For `let controls: OrbitControls;` then later `controls = new OrbitControls(...)`, and functions referencing controls. TS definite assignment? It might complain "Variable 'controls' is used before being assigned" if used in functions? For let with type no initializer, use in function after assignment might be considered not assigned? TypeScript doesn't track for closures maybe no error? It can error `controls` used before being assigned at call? Since top-level order: declare `let controls; ... resizeHandler references controls; ... controls = new...; setAnimationLoop`. TS may not error because function not called before assignment? But `resizeHandler` could be called before? It uses optional `controls.update`. To be safe: `let controls: OrbitControls | null = null;` and in loop/resize `if (controls) controls.update();`. Or use definite assignment `let controls!: OrbitControls;`. Prompt strict allows? Definite assignment. Use `let controls!: OrbitControls;` after new? `let controls: OrbitControls;` and after new, use `!`? Simpler `let controls: OrbitControls | null = null;`. Then `if (controls) controls.update();`. Resize: `if (controls) controls.update();`. Good.

Potential TS: `let watch: any;` used before assigned? Define before loop `const watch: any = {...};` before loop. But watch functions use `watch.paused`? We can define after step/state but before loop. UI button uses watch? Define UI after watch. Good.

Potential TS: `applyExplode` uses `parts` which is filled. OK.

Potential TS: `updateMechanism` uses `watchState` function and `refs`. OK.

Potential TS: `makeButton` uses `document` and DOM. OK.

Potential TS: In `createGearShape`, `shape.closePath()`? Not necessary. But call.

Potential TS: `mergeGeos`: `pc.array` type `TypedArray | number[]`, `subarray` exists on typed. Could cast to Float32Array: `const pc = g.getAttribute('position') as THREE.BufferAttribute; const pArr = pc.array as Float32Array;`. Good.
```
const pa = g.getAttribute('position') as THREE.BufferAttribute;
const pArr = pa.array as Float32Array;
pos.set(pArr.subarray(0, count*3), off*3);
```
Normals and uv similarly.

Potential TS: `THREE.BufferAttribute` constructor accepts Float32Array.

Potential TS: `new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: false, steps:1, curveSegments })` object type. Good.

Potential TS: `new THREE.ShapeGeometry(shape, 1)`. Good.

Potential TS: `new THREE.TorusGeometry(...).rotateX(...)`. Returns TorusGeometry? BufferGeometry. Good.

Potential TS: `new THREE.MeshBasicMaterial({ map, transparent:true, opacity, color:0x000000, depthWrite:false, side:THREE.FrontSide })`. Good.

Potential TS: `sprite.renderOrder` number. Good.

Potential TS: `renderer.domElement.style` not needed.

Potential issue: `RoomEnvironment` type maybe no default? import. OK.

Now think about visual correctness with materials and env: Metals with roughness low, env. Good.

Need main plate receive shadows; directional shadow camera. Good.

Need movement not too tiny? Camera at distance ~45, units mm, movement 50 mm. Fine.

Need background dark; labels white.

Potential issue: Transmission jewels with scene.background dark; transmission may render black if no background behind? They are small. OK.

Need maybe `jewelMat.transparent = true`? Use physical transmission. For MeshPhysicalMaterial with transmission, set `transparent: true`? In three docs, transmission works without transparent? For correct blending maybe true. Set `transparent: true, opacity: 0.95`. But shadows? OK.

Potential issue: `brassMap` stripe texture used as map and bumpMap; if map colorSpace sRGB and bump uses same, OK. `bridgeMat` has `map: stripeMap` and `roughnessMap: stripeMap`? If roughnessMap expects linear, sRGB texture may affect but visual OK. Maybe use same grayscale for bump only. Set `map: stripeColor, roughness:0.3, bumpMap: stripeColor`. Avoid roughnessMap. Good.

`stripeMap.repeat.set(0.12,0.12)` for mm UV. If bridge extrude UV generator uses x,y shape coords in mm but before layFlat, x shape mm, y shape mm. With rotate -π/2, UV unaffected. Repeat 0.08. Good.
`perlage.repeat.set(4,4)` for cylinder.

Need text texture: Use `MeshBasicMaterial` with `color: 0x000000`; if map alpha and color black, text dark. Could be too black. Use `color:0x101010`.

Potential issue: Add text child to train_bridge, but train_bridge material has map stripe. Child text depthWrite false, renderOrder 2. It may z-fight? Place y=0.25 above top (top local y=thickness/2=0.175). OK.

Now code.

Let's write with concise but complete. Ensure no markdown outside ts block.

One more check on `createBridgeGeometry`: shape coordinates `x = world.x - cx; y = -(world.z - cz);`. The rounded rect shape is centered, symmetric. Holes with `absarc(x, y, r,0,2π,true)`. After extrude and layFlat -π/2, hole world local z = -y = world.z-cz. Good.

Text plane rotation: default plane normal +z, after rotation.x=-π/2 normal +y. Width along x, height along -z. To place text along x, use position local x=0, z maybe desired. If desired local z = -4 (toward negative z). Good.

Need `makeBridge` adds screws? After creation. But screws positions based on bridge center and size. Use helper:
```
function addBridgeScrews(bridgeCenter: THREE.Vector3, w:number,h:number, countPerSide:number) { ... }
```
But screw positions relative world: corners `center.x ± (w/2-1.2)`, `center.z ± (h/2-1.2)`. Add to parts named screw_N. Use `createScrewGeometry(0.45,0.22,0.12,0.65,0.18,0.5)`, position y=bridgeCenter.y + thickness/2 +0.07. For train bridge thickness 0.35; top local y? Bridge mesh position y=center.y (thickness centered after layFlat? Extrude thickness centered at 0? `geo.translate(0,0,-thickness/2); layFlat`, top y=+thickness/2. Mesh position center y. So top = center.y+thickness/2. Screw head center maybe top+0.02; stem below enters bridge. Use y=top+0.05.
Balance cock thickness 0.35, top y=1.35+0.175=1.525.

Need add screws for train bridge 4, balance cock 4, maybe one on setting lever? Use 10? We'll make 8 plus 2 on train bridge middle? Enough. `screwIndex` global.

Need `screwIndex` increments. Unique names `screw_${i}`.

Jewels loop:
```
const jewelDefs: {pos: THREE.Vector3; r:number; chaton:boolean}[] = [];
function jd(x,z,y,r=0.32,chaton=true){ jewelDefs.push({pos:new THREE.Vector3(x,y,z),r,chaton}); }
```
Need pos x,y,z. For lower jewels y=-0.30. Chaton at pos but slightly y lower/upper? In loop create jewel at pos.y, chaton at same y-0.03 maybe? For lower in plate, top visible? OK.
List:
```
jd(barrelPos.x,barrelPos.z,-0.30);
jd(barrelPos.x,barrelPos.z,1.0);
...
jd(minuteWheelPos.x,minuteWheelPos.z,-0.30);
jd(minuteWheelPos.x,minuteWheelPos.z,1.2);
jd(settingLeverPivot.x,settingLeverPivot.z,-0.25);
```
Ensure exactly 17: barrel2, center2=4, third2=6, fourth2=8, escape2=10, pallet2=12, balance2=14, minute2=16, setting1=17.
Create jewel_1..17 and chaton_1..17 if chaton. Need if all chaton true, 17 chatons. Good.
Jewel radius maybe 0.32; r parameter for upper? Use same.

Need chaton material gold. `createGem` cylinder. For jewel with transmission, cast false. Chaton cast false.

Potential issue: 34 small physical materials? Chaton uses gold material shared. Jewel uses shared. Good.

Need `balance_cock` hole for stud; stud part maybe overlaps hole? Stud at x+3.2, y0.95; balance cock center y1.35 bottom1.175, stud top? Stud height0.7 from y0.6 to1.3? Maybe not connect. Set stud y=1.0, height0.7 spans0.65-1.35 reaches cock. Cock bottom1.175, overlap. Good.

Need hairspring y=0.9? Balance wheel y0.75, hairspring above 0.95. Stud y1.0. Good.

Need balance cock y=1.35, hairspring below. Good.

Need `balance_staff` cylinder radius0.25 height2.2 center y=0.7 spans -0.4 to1.6, through cock. Good.

Need `center_arbor` spans? height3.5 center0.9 spans -0.85 to2.65, through main plate? Main plate top -0.3; bottom -0.7, arbor lower -0.85 inside. Good.

Need `escape_staff` cylinder height1.4 center0.4 spans -0.3 to1.1. `pallet_staff` height1.2 center0.3 spans -0.3 to0.9. Add angleMap.

Need `third/fourth staff`? Not.

Need state update order: `updateMechanism` called after explode animation. For `hairspring` scale, if explode offset applied to position only, scale unaffected. Good.

Potential issue: `hairspring` scale about origin but origin center; if position exploded, scale still local. Good.

Now final code.

Double-check `state` function with floor: `const k = Math.floor(5 * t);` If t very large, 5*t maybe Infinity? no. If t NaN? guard in step; state maybe if NaN returns NaN. OK.

Potential issue: `tau = k/5` for k negative? no.

Potential issue: In `step`, if dt is large, simTime grows; good.

Now output final ts block. Ensure no syntax errors with braces.

Let's write final carefully.
