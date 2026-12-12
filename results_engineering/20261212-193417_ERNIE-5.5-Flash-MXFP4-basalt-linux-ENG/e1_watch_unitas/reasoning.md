We need produce one complete TypeScript file compiling strict, Three.js. Need implement all. Need be careful with exact ratios, geometry, labels, animation, UI button, orbit controls, RoomEnvironment PMREM, canvas textures procedural. Need no external assets. Need expose scene camera renderer, __watch with reset/step/state/paused/explode, __watch.parts. Need at least 40 meshes unique names incl specified. Need mainspring_barrel etc.

We need write robust code. Need think architecture and geometry.

Key challenge geometry of toothed gears and meshing positions and ratios. We need set radii based module teeth. Choose given example:
barrel 72, center 80/pinion12, third75/pinion10, fourth80/pinion10, escape15/pinion8. Check (center.teeth / third.pinion)*(third.teeth/fourth.pinion) = 80/10 *75/10 = 600 not 60. Wait user example says ratios center/third.pinion etc = 60, fourth/escape.pinion=10. Given example doesn't satisfy 600. Need correct ratio. Need choose numbers:
center.teeth / third.pinion * third.teeth / fourth.pinion = 60
fourth.teeth / escape.pinion = 10
escape 15, barrel/center.pinion 4-10.
Choose fourth=80, escape.pinion=8 -> 10. Need (center/third.pinion)*(third/fourth.pinion)=60.
Choose center=80, third.pinion=8, third=75, fourth.pinion? 80/8=10; 75/x => total 60 => x=12.5 no integer. Choose center 80, third pinion 10 -> 8; third 75, fourth pinion 10 ->7.5 => 60. Good. But example used third pinion 10 fourth pinion 10 gives 60 with center 80 third 75? 8*7.5 = 60, yes 80/10=8, 75/10=7.5 =>60. I mis multiplied: 75/10=7.5, not 75? yes 8*7.5=60. So example works. Barrel 72 / center.pinion12=6. Great.

Fourth/escape.pinion=80/8=10. Good.

So use example. Module 0.1 => barrel radius 3.6, center 4.0 pinion0.6, third3.75 pinion0.5, fourth4.0 pinion0.5, escape0.75 pinion0.4. Axis distance equals wheel radius + next pinion radius:
barrel->center 4.2; center->third 4.5; third->fourth 4.25; fourth->escape 4.4. This creates train layout. Need axes arranged to mesh. We can define positions sequentially with direction maybe around circle. Must all in x-z plane, vertical y. Need visually layout within plate maybe radius ~30? Unitas 6497 movement diameter ~36 mm. We can design positions.

We need barrel center perhaps (-8,-4), then center at direction? We need enough space. Real layout: barrel large at left/top, center wheel near center, third, fourth, escape near balance. Use positions by constructing chain with chosen angles. But if axis distances small (~4.5), the train sits in ~? Need main plate 36x36. We can choose positions to spread. The distance requirement strict. Could put barrel at (-10,-3), center at? Direction vector length 4.2. Then center to third 4.5, etc. The escape around maybe (8, 8). Balance at lower right ~ (10, -8). Need enough room.

However meshing adjacent gears: orientation of gear teeth must align? Simplified shapes, visible teeth mesh. We can rotate angle based on state. To visually mesh, radii sum center distance exactly. Need phase alignment not required maybe. But can add initial phase. However each wheel rotates according to state and opposite directions. But state third = -fourth * fourth.pinion/third.teeth. Is that consistent? Center drives third pinion, ratio center/third.pinion; third angle relative center = -center * center.pinion / third.teeth. Given state center and third: third = -fourth * fourth.pinion / third.teeth. Since fourth = center*? fourth = center? center turn per hour, fourth turn/min => fourth=60*center. third = -fourth*10/75 = -8 center. Expected third = -center*center.pinion/third.teeth = -center*12/75=-0.16 center. That's not -8 center! Wait let's inspect. The state formulas given are odd:
fourth = 2π tau / 60 (one turn per minute)
third = -fourth * fourth.pinion / third.teeth = -(2πτ/60)*(10/75)
center = 2πτ/3600 (one turn/hour)
barrel = -center * center.pinion / barrel.teeth.
But center and fourth relationship: fourth should = center * (center.teeth/third.pinion)*(third.teeth/fourth.pinion)? Actually center wheel drives third pinion, third wheel drives fourth pinion. Center rotation = fourth * (third.pinion/fourth? Let's derive angular velocity: center * center.teeth? If wheel A teeth drives pinion B: ω_B = -ω_A * N_A / n_B. So center -> third: ω_third = -ω_center * center.teeth / third.pinion. Third -> fourth: ω_fourth = -ω_third * third.teeth / fourth.pinion = ω_center * (center.teeth/third.pinion)*(third.teeth/fourth.pinion) = 60 ω_center. So fourth = 60 center. Given center = 2πτ/3600 and fourth=2πτ/60, yes fourth=60 center. Good.

Then third formula should be -fourth * fourth.pinion / third.teeth? Wait third -> fourth: ω_fourth = -ω_third * third.teeth / fourth.pinion => ω_third = -ω_fourth * fourth.pinion / third.teeth. yes. Given third = -fourth * fourth.pinion/third.teeth. Good.

But center from fourth: ω_center = ? ω_center * center.teeth / third.pinion = -ω_third; and ω_third = -ω_fourth * fourth.pinion/third.teeth => ω_center * center.teeth/third.pinion = ω_fourth * fourth.pinion/third.teeth => ω_center = ω_fourth * (fourth.pinion*third.pinion)/(third.teeth*center.teeth). With fourth.pinion=10, third.pinion=10, third.teeth=75, center.teeth=80 => 100/6000=1/60. yes center = fourth/60. So given formulas consistent. Center angle = 2πτ/3600; fourth = 2πτ/60 = 60 center. Third = -fourth * 10/75 = -(2πτ/60)*(2/15) = -2πτ/450. And -center * center.teeth / third.pinion = -(2πτ/3600)*(80/10)=-2πτ/450. good.

Escape: fourth -> escape: escape = -fourth * fourth.teeth / escape.pinion? State escape = -k 2π/30 = - (5t floor) etc. Fourth angle continuous? fourth = 2π tau/60, with tau=k/5 -> 2π k /300. fourth.teeth/escape.pinion=10, so -fourth*10 = -2π k/30 = escape. Good. Thus train angles as given.

Need state returns angles not wrapped. Balance sin with amplitude 1.2π. Note balance passes center at each beat? sin(2π2.5t) zero at t=k/5. Beat flips at k even? At t=k/5, floor maybe issues; okay.

Need render step delta min 1/30. In animation loop if !paused step. Initial t=0 and running. First frame rendered then ready true.

Need explode: parts array objects with names, each object has userData maybe home position and explode direction. For wheels maybe groups containing wheel/pinion; axis y. Need rotate groups? Each train wheel stores data in userData. Could make Group for each wheel with child meshes named e.g. center_wheel and center_pinion. But parts list "each with unique non-empty name", at least 40 separate meshes. Need each part Object3D with unique name. Could be Mesh. Need pivot parts. For rotation, create groups named center_wheel_group? But requirement parts includes center_wheel. Could make the main toothed wheel mesh itself as part and rotate around y; pinion as separate mesh on same axis and rotate same. However pinion must rotate with same angle as wheel? On same axis yes. Need each main wheel data in userData. If wheel mesh is part with rotation y = angle. Pinion separate mesh same angle. Group could make easier but then parts array includes group named? We need at least 40 separate meshes. Need count.

Need mainspring_barrel, mainspring, arbor, center_wheel, third_wheel, fourth_wheel, escape_wheel, their pinions (center_pinion etc), pallet_fork, balance_wheel, hairspring, balance_cock, stud, crown, stem, setting_lever, click, ratchet_wheel, cannon_pinion, hour_wheel, minute_wheel, 17 jewels, main_plate, bridges, screws. Need 40. We'll do 50+.

Need labels near each main part. Use DOM overlay labels with projected positions, or canvas textures. Canvas textures labels? Could create DOM divs absolute and update each frame. Simpler and no font assets. But requirement "A text label near each main part (canvas texture or DOM is fine)." We'll add DOM labels for main parts, positioned via projection. Need not too many maybe 10. Ensure page no other HTML except canvas and overlay created. Fine.

Need render setup: WebGLRenderer antialias, physically correct? Three version? Need know latest API. Import * as THREE from 'three'; OrbitControls from 'three/addons/controls/OrbitControls.js'; RoomEnvironment from 'three/addons/environments/RoomEnvironment.js'; maybe EffectComposer/BokehPass? To keep compile robust, can skip Bokeh to avoid complexities. They say welcome. Need compile with tsc strict. Use types carefully.

Need version likely modern. `THREE.WebGLRenderer` outputColorSpace = THREE.SRGBColorSpace. `renderer.toneMapping = THREE.ACESFilmicToneMapping`. shadowMap enabled. PCFSoftShadowMap. `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` size.

Environment: `const pmrem = new THREE.PMREMGenerator(renderer); const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04); scene.environment = envRT.texture;` Need RoomEnvironment constructor signature? In recent Three, `new RoomEnvironment()` maybe requires renderer? Let's check: three/addons/environments/RoomEnvironment.js class RoomEnvironment extends Scene { constructor() {...}} historically no args. In newer r160 maybe `constructor()`. Use no arg. Good. Need dispose pmrem after? Keep RT.

Materials with environment. Use MeshPhysicalMaterial with metalness 0.9 roughness .25 envMapIntensity. Red jewels transmission? `transmission: 0.35, thickness: 0.4, ior:1.7, transparent:true, opacity:.9` maybe. With WebGL renderer and transmission needs rendering; works. But many jewels maybe expensive but okay 17. Could use MeshPhysicalMaterial.

Procedural textures via canvas: cotes de Geneve, perlage, engraving. Need canvas create functions. Use CanvasTexture. Need avoid font network. Canvas 2D. Need set colorSpace SRGB? For roughness/bump maps maybe no colorSpace. For base color textures, SRGB. We can create:
- genevaTexture: vertical stripes with gradients/noise, used as map on bridges maybe with metal color? If map color tinted. Could create grayscale-ish warm silver stripes.
- perlageTexture: overlapping circles.
- engravingTexture: transparent with text? For bridge text, can create canvas with dark text on transparent, apply as map? Could make a plane with alpha map. But no external assets. Use CanvasTexture with text and transparent background, MeshBasicMaterial transparent, depthWrite false, polygonOffset. Place on bridge top. Text "UNITAS 6497 17 JEWELS SWISS MADE". Need font local default "serif"; okay.

Need chamfered edges on bridges: ExtrudeGeometry with bevelEnabled true bevelThickness, bevelSize, bevelSegments. Shape for bridges with holes maybe. Need create bridge shapes. Use `THREE.ExtrudeGeometry(shape,{depth:0.6, bevelEnabled:true, bevelSegments:2, steps:1, bevelSize:0.15, bevelThickness:0.12, curveSegments:...})`. Extrude along z by default, but our movement in x-z plane and thickness along y. ExtrudeGeometry extrudes along z. Need rotate x -π/2 to make depth along y? If shape in XY extrudes +Z, rotate around X by -π/2 maps y->? Let's derive. We want shape coordinates x,z (movement plane), thickness y. Create Shape in XY with coordinates x and z, extrude depth h along z. Rotate mesh x = -Math.PI/2: local (x,y,z) -> world (x, z? rotation -90 about X: y' = z, z' = -y). So local shape y maps to world -z, extrusion z maps to world y. Good. Shape y coordinate corresponds -world z. We can account by using shape coordinates (x, -z) or rotate +π/2? Rotation +90: y' = -z, z'=y; extrusion z -> world y? Actually +90: y' = -z, z'= y. So local extrusion z -> world y negative. Could translate. Easier use `rotateX(-Math.PI/2)` and define shape y = -worldZ. Or build in XY with x and y representing x and z, then rotate x=-π/2 and accept z sign? Need positions. We can design using world x,z and shape y = -z, then after rotate world z = -local y = z. Good. So shape.moveTo(x, -z). For circles centered (x,z), shape.absarc(x, -z, r,...). Good.

Alternative use CylinderGeometry and custom shapes? Main plate can be extruded circle.

Need gear geometry: create toothed gear shape with teeth. Need holes/spokes. We can create shape outer with teeth and holes for crossings. For wheel with spokes, holes (cutouts) in shape. Need ensure holes don't intersect teeth. Use Shape with outer gear profile and holes as Path circles/rounded sectors. ExtrudeGeometry. For wheels radius ~4mm, thickness .25, spokes. Need shape with center hole? Actually wheel rotates around center, can have central hole. Create gear shape with teeth and add holes: central hole (radius maybe pinion radius? Actually wheel mounted on arbor; central hole) and 4-6 spoke cutouts between hub and rim. Need not too complex. Use `shape.holes.push(path)`. Holes must be inside outer contour. For each spoke cutout, create sector-ish rounded shape between hub radius and rim inner radius, angles. Use Path with arcs? Need ensure holes orientation? Three Shape holes can be any winding? Usually works. Use circles for lightening holes maybe simpler. But requirement wheels with spokes (crossings), not solid discs. We can create actual spokes by using holes shaped as sectors. We can create each opening as a wedge with rounded corners approximated by arcs. Need implement helper `addSectorHole(shape, cx, cy, rInner, rOuter, a0, a1)`: path moveTo inner at a0, line to outer a0, absarc outer from a0 to a1 clockwise? Need hole orientation perhaps clockwise. Let's not overcomplicate. Use circles arranged around? That yields holes, spokes between. But "spokes" can be represented by circular cutouts. Better sector holes.

Gear outer profile with teeth. Need module per mesh. For each wheel radius = module * teeth/2. Tooth addendum maybe module*0.8? For meshing distance = pitch radii sum. Outer radius = pitch radius + module*0.8? Addendum = module? Standard addendum = module; dedendum=1.25m. If outer radius r + m, then teeth overlap if center distance r1+r2 and both addendum m => overlap 2m? Actually meshing teeth interpenetrate in simplified. Could use addendum=0.6m. Requirement distance equals pitch radii. We'll use addendum=0.75*module, dedendum maybe not. Gear shape teeth with root radius = r - 0.4m, tip r+0.7m. Adjacent tip may overlap but visual okay. Need one module per mesh. For barrel->center module 0.1. Center->third same 0.1. Third->fourth same. Fourth->escape same. Fine. Pinions also module 0.1. Their pitch radii as given. Small pinion leaves. Need separate toothed parts.

Need create gear shape with N teeth. Use polar points. For each tooth, angles: root start, tip start, tip end, root end. Could use arcs? Simple polygon. For N=80, 4 points each. Need maybe use `shape.absarc`? Use lineTo. Need ensure not too heavy. 80*4 ~320 points, fine.

Need orient gear teeth. For visual meshing, phase matters. But state rotations. Could add initial phase per gear. We can compute phase such that at t=0 teeth align? Not strictly measured. But "teeth really mesh" means distance. We'll set phase maybe based on axis direction. Could rotate each wheel mesh initial `rotation.y = phase`? But state sets absolute angle each frame. Need include phase in rotation update: wheel.rotation.y = state.angle + phase. But state measured only angles, render can add phase. For exact picture, maybe no. Need ensure all rotate opposite directions. State formulas already opposite signs? center +, third -, fourth +, escape -, barrel -. Good.

Need axes vertical y. Wheel geometry extruded along y; shape rotated. Place at y level. Main plate top y=0? Movement horizontal. Let's set main plate top at y=0, thickness 1.2 downward (center y=-0.6). Wheels sit above plate around y=0.5-1.5. Bridges above wheels at y=2.0. Balance at y=1.2? Need visible from above and front. Camera above at (0, 28, 22)? Movement x-z plane, y up. Need close. Plate radius ~18. Camera maybe (0, 25, 20) looking at (0,0,0). Or (16,24,20). Need see teeth and escapement. Orbit controls target (0,0.5,0), min/max distance.

Need labels DOM. Use div class watch-label. Need create overlay. Each label has world position. Update with camera projection each frame. Need hide if behind? optional. Need label near main part. Use names.

Need main plate: circular plate radius 18, thickness 1.2, with perlage texture. Could use CylinderGeometry(18,18,1.2,96) with MeshPhysicalMaterial map perlage, metalness etc. But CylinderGeometry axis y already, top/bottom. Need top map orientation? Cylinder UV mapping top cap maybe okay. But perlage texture repeated. Could use ExtrudeGeometry circle with bevel. Need plate with holes? Real movement has holes for jewels etc. Simplified. Main plate can be cylinder. But requirement main plate. Use CylinderGeometry with 128 segments, material. Add maybe circular recess. Fine.

Need bridges: shapes with Geneva stripes. Need at least balance cock, barrel bridge, train bridge, pallet bridge? We'll create 3-4 bridge meshes with names: barrel_bridge, train_bridge, balance_cock, pallet_bridge. Each extruded shape with holes for jewels maybe. Need unique names. Use metal material with geneva map. Polished bevels via bevel. Add screws.

Need 17 jewels at pivots. Need positions: barrel arbor, center, third, fourth, escape, pallet fork pivots (2), balance (2? balance upper/lower), ratchet, crown? Need exactly 17 named jewel_1...jewel_17. Place around movement at pivot positions. Each jewel small red cylinder or sphere? Use CylinderGeometry radius .35 height .18, red physical. Add golden chaton around each: torus or cylinder ring. Chatons maybe separate meshes? Requirement golden chatons around ruby jewels. Could create chaton as part of jewel group? But parts need unique names; jewel mesh itself red. Add chaton mesh named chaton_1... maybe extra. Or use a gold ring mesh under each jewel. Need at least 40. We'll add chatons as separate parts too. But "the 17 jewels named jewel_1 ... jewel_17 (at the pivots)" yes.

Need mainspring: spiral ribbon inside barrel. Could create TubeGeometry along spiral curve? A flat spiral ribbon maybe use Shape? Need visible. Create a spiral curve in x-z plane, use TubeGeometry radius .08, 200 segments, bluish steel. But mainspring is flat ribbon; tube okay simplified. Or create ribbon geometry manually. Use `THREE.CatmullRomCurve3` points spiral. TubeGeometry. Place inside barrel at y maybe 0.8. Need mainspring_barrel as toothed drum? Barrel wheel with teeth and maybe open? Use gear shape with 72 teeth, radius 3.6, thickness 1.2, but solid disc would hide spring. Could make barrel as ring (gear with large central hole) and mainspring inside. Use gear shape with central hole radius 2.8. Add barrel drum wall maybe cylinder open? We can create barrel wheel as ring gear (teeth outer, central hole). Mainspring spiral inside. Arbor at center. Good.

Need ratchet wheel and click: ratchet wheel on top of barrel arbor, toothed maybe 40 teeth, with click. Crown, stem, setting lever. Place at edge. Need motion works: cannon pinion, minute wheel, hour wheel. Need positions and rotations. Cannon pinion on center axis? Actually cannon pinion is friction fit on center arbor, rotates with center. Minute wheel and hour wheel 12:1. Need create separate gears at positions. We can place minute wheel and hour wheel near center, with proper meshing maybe not critical but should rotate according to state: cannon pinion angle = center, minute wheel = -center * cannon.teeth/minute.pinion? hour wheel = minute/12? The state returns minute=center, hour=minute/12. Requirement "cannon pinion, minute wheel and hour wheel (motion works, 12:1) drive hour hand." Need rotate cannon pinion with center; minute wheel opposite; hour wheel with hour. We can set rotations accordingly. Need geometry. Place cannon pinion at center axis (coaxial with center wheel) maybe above. Minute wheel at some offset, hour wheel coaxial with center? Real motion works: cannon pinion (center) drives minute wheel; minute wheel drives hour wheel (on center axis? Actually hour wheel is concentric with center). We can simplify: cannon pinion at center axis, minute wheel offset, hour wheel at center axis? But hour wheel must rotate hour. If hour wheel at center axis, cannon pinion also at center axis would collide; in real, cannon pinion is on center arbor, hour wheel is a ring around it. We can make hour wheel a ring gear around center axis at different y, cannon pinion small at center. Minute wheel offset meshes with both. Need geometry with central hole for hour wheel. Good. But center wheel also at center axis. Layering y: center wheel at y=0.8; cannon pinion at y=1.6; hour wheel ring at y=1.9; minute wheel at y=1.75 offset. Need visible.

Need hands: minute hand on center axis, small seconds on fourth axis, hour hand on hour wheel axis (center). Need rotate. Hands as thin boxes/planes above. Need names minute_hand, second_hand, hour_hand. They are parts? At least. Need set rotation y = -? In x-z plane, hand extends along +x maybe. Rotation around y. For angle state, if angle positive rotates from +x toward -z? Three rotation y positive maps x to -z? Actually rotation around y: x' = x cos + z sin; z' = -x sin + z cos. A vector +x rotates toward -z for positive. Clockwise from above? From above looking down -y? Camera above, x right, z down? Need not exact. Use rotation.y = -angle maybe to make clockwise. State angles positive for fourth etc. Real hands clockwise. From above with x right, z toward viewer? If camera at +z looking origin, screen up is -z maybe. Need set rotation.y = -angle to appear clockwise? Let's not overfocus. Use hand.rotation.y = -state.second etc maybe. But requirement "Rotate ... with angles from state()" likely direct. Could use `hand.rotation.y = state.second` (or negative). They might inspect. We'll set direct for wheels? For hands maybe direct. Need "picture matches simulation." Direct is safest.

Need balance wheel with screws or smooth rim. Create torus? Balance wheel is ring with spokes. Use TorusGeometry? Torus axis z by default, need rotate x π/2 to lie horizontal? TorusGeometry lies in XY plane with hole along Z. Rotate x π/2 -> plane XZ, axis Y. Good. Add 2-3 spokes as boxes. Add screws around rim (small cylinders) maybe 8. But parts count. Balance wheel group? Need rotate around y. If balance wheel mesh is torus plus spokes as children, rotation works. But parts array includes balance_wheel group? Requirement separate meshes. Could make balance_wheel a Group named balance_wheel with child meshes. But "At least 40 separate meshes" and parts array of Object3D each unique. Group okay? They say parts array of THREE.Object3D, each unique non-empty name. At least 40 separate meshes. We'll include many meshes. Balance wheel could be a Group with child meshes. But "balance_wheel" part is group. Fine. But "each with unique name" group name unique. Child names also unique maybe. Need parts array includes all? Could include groups and meshes. Need at least 40 meshes in scene. We'll ensure.

Hairspring: thin flat spiral. Use TubeGeometry along Archimedean spiral in x-z plane, radius .02, blued. Attach to stud. It should breathe with balance. Requirement "hairspring breathes (coils in and out) with balance." Need animate geometry? Could scale/rotate? A real hairspring coils in/out. Simplified: create spiral curve and update vertices? Could use a group with spiral mesh and animate scale? Scaling entire spiral changes inner/outer; not exactly. Could rebuild geometry each frame? Expensive but small. Or use shader? Simpler: create hairspring as Line/Tube and update rotation? "breathes" visible. Could animate a morph? We can create hairspring geometry with vertices and update radial positions based on balance angle. But need not exact. We can store base points and update position attribute each frame. Use TubeGeometry? Updating tube vertices complex. Use `THREE.Line` with LineBasicMaterial? Thin flat spiral; line may be too thin. Could use `TubeGeometry` and scale group slightly with balance? Maybe acceptable. But requirement explicit. Could create custom ribbon geometry (flat spiral strip) with vertices, update radial coordinate per frame. That is doable. Build a flat spiral ribbon in x-z plane with width .06, y thickness .02. Geometry with positions for two edges along spiral. Update each frame: for each segment i, angle = base angle + balance*0.1? radial = r0 + b*(...)? "coils in and out" means inner coils move. We can update radial offset proportional to balance and normalized radius. Use base radii and angle. Need normals? MeshPhysicalMaterial double side, no need update normals maybe. Could update positions and computeVertexNormals each frame (small). Or use `MeshBasicMaterial`? Need blued metal. Use MeshPhysicalMaterial. Update positions.

Need balance cock and stud. Balance cock bridge over balance, with jewel. Stud attached to cock, hairspring outer end. Need hairspring attached to stud: position stud at outer end. Animate hairspring outer end fixed? If we update spiral with outer radius fixed and inner coils breathe, good.

Need pallet fork. Shape like fork with two pallet jewels. Place near escape wheel. Rotate around y with pallet angle. Need geometry. Create group or mesh. A flat extruded shape with two arms and fork. Use Shape. Add red pallet stones as small boxes maybe children. Part pallet_fork mesh. Rotate y = state.pallet. Need position between escape and balance. The fork flips ±0.2 rad. Need visible.

Need escape wheel 15 teeth, with special club teeth? Simplified gear. Use gear shape 15 teeth. Rotate -k*2π/30. Need step. At 5 beats/s, 12° per beat. Good.

Need click and ratchet wheel. Ratchet wheel on barrel arbor top, rotates with barrel? In hand-wound, ratchet wheel is fixed to arbor? Actually ratchet wheel on barrel arbor, click prevents unwinding; when winding crown turns ratchet. For running, barrel rotates, arbor fixed? In real, barrel rotates around fixed arbor; ratchet wheel on arbor doesn't rotate with barrel. But simplified. Could set ratchet wheel rotation = barrel? Requirement just parts. Maybe ratchet wheel rotates with barrel? Not measured. We can set ratchet wheel rotation = -barrel? Hmm. Click static. Crown/stem static. Setting lever static. Fine.

Need screws with slotted heads heat-blued. Create screw geometry: cylinder shaft + head cylinder + slot (thin box dark) maybe group. Each screw unique name. Need at least several. Could create 8 screws. Each screw group with meshes. But parts array includes screw groups? "screws" plural. We'll create `screw_1`...`screw_8` as groups with unique names. Need slotted heads visible. Use cylinder head with a thin box slot (black) on top. Heat-blued material. Could use one mesh per screw? A cylinder with slot as separate child. Fine.

Need jewels at pivots. Need positions and y levels. 17. Let's define array of positions:
1 barrel arbor top? (barrel.x, y=2.2, barrel.z)
2 center top (center.x, 2.2, center.z)
3 third top
4 fourth top
5 escape top
6 pallet fork pivot
7 balance lower
8 balance upper (cock)
9 ratchet arbor? maybe same as barrel? Need unique positions. Could place around plate at various pivots: 9 minute wheel, 10 hour wheel, 11 setting lever, 12 crown stem, 13 click, 14 barrel bridge screw? But jewels should be at pivots. We can place 17 around. Need not exact. Use positions from parts. Ensure no overlap. We can create 17 small red cylinders at y=2.4 (above bridges?) or some at y=0.2. For visibility, place on top of bridges at y=2.6. But "at pivots" maybe top jewels. We'll create at pivot x,z with y=2.5. For balance at y=2.8. For lower jewels maybe y=0.2. Need not all visible. But names.

Need chatons: gold torus around each jewel. Could create `chaton_i` group with torus. But 17 extra. Fine. Use TorusGeometry(0.38,0.08,8,24) rotated x π/2, gold. Place slightly below jewel. Add to parts? yes. But requirement at least 40; we'll have >80.

Need labels. Use DOM. Need create label for main parts: mainspring_barrel, center_wheel, third_wheel, fourth_wheel, escape_wheel, pallet_fork, balance_wheel, barrel_bridge, train_bridge, balance_cock, crown maybe. Need update positions. Use `data`? We'll create array of {el, object, offset}. Use object.getWorldPosition. For groups. Project. Need hide if z>1. Use transform translate(-50%,-50%). CSS.

Need explode. Need define home positions and explode directions for each part. For parts that are groups/meshes. We can set `userData.home = position.clone()`, `userData.explodeDir = new THREE.Vector3(...)` normalized. `explode(f)` sets position = home + dir * f * distance. But for parts that are children of groups? We need all parts top-level? If parts are children of rotating groups, explode could be weird. Better make all major parts top-level in scene, with positions. For wheel+pinion separate top-level meshes at same axis; rotate each. For balance wheel group top-level; hairspring top-level; etc. For screws top-level. Then explode each top-level. For parts that are children of a group (e.g. balance screws), not in parts maybe. Need `parts` array includes top-level objects. Good.

Need for wheel groups: if wheel mesh top-level and pinion top-level, both rotate around own center. Their geometry centered at origin; position set to axis. Rotation y. Good. For gear shape extruded along y, geometry centered? Shape coordinates around 0, extrude depth, then rotate. Need translate geometry so y center at 0? We can create geometry, rotateX(-π/2), then translate(0, -depth/2? Actually after rotate, extrusion from y=0 to y=depth? Let's compute: local z 0..depth -> world y = z (for rotateX(-90): y'=z). So geometry spans y 0..depth. We can translate y -depth/2 to center. Or position y accordingly. Use helper `makeExtruded(shape, depth, bevel)` returns geometry rotated and centered. Need bevel extends beyond. Fine.

For gear mesh, geometry centered at y=0. Position y = level. Rotation y.

Need create gear shape with holes. Need be careful holes for small pinions: no holes maybe. For wheels with spokes, holes. For barrel ring, central hole. For hour wheel ring, central hole.

Need module and radii. Data:
barrel: teeth 72, pinion? Barrel has no pinion? Requirement each train wheel stores data {teeth,pinion,radius,pinionRadius}. For barrel, pinion maybe 0? But data expects pinion leaves of its own pinion. Barrel has no pinion. Could set pinion: 0, pinionRadius: 0. But ratio barrel.teeth/center.pinion. User says each train wheel stores data. For barrel, maybe pinion: 0. But "their pinions" includes barrel? No barrel pinion. We can set pinion=0. But state uses barrel.teeth. Fine. However `radius = module*teeth/2`, `pinionRadius` maybe 0. For center etc. Need userData exactly. We'll set barrel.userData = {teeth:72,pinion:0,radius:3.6,pinionRadius:0}. center {teeth:80,pinion:12,radius:4.0,pinionRadius:0.6}; third {75,10,3.75,0.5}; fourth {80,10,4.0,0.5}; escape {15,8,0.75,0.4}. Note escape pinion 8 leaves radius 0.4. Good.

Need positions. Need axis distances:
barrel->center = 3.6+0.6=4.2
center->third = 4.0+0.5=4.5
third->fourth = 3.75+0.5=4.25
fourth->escape = 4.0+0.4=4.4
Need choose coordinates. Let's design within radius 18. Need balance at maybe (9,-7). Escape near (7,-4). Fourth near (3,-1)? Let's construct chain from barrel at (-9, -2) maybe. Need center at distance 4.2. Choose direction angle 20°? Let's use coordinates:
barrel = (-9, -3)
center = barrel + (4.2*cos(20°), 4.2*sin(20°)) in x-z. cos20=.94, sin20=.342 => (-5.05, -1.56)
third = center + 4.5 at angle -20°? (4.23,-1.54) => (-0.82,-3.10)
fourth = third + 4.25 at angle 20° => (3.17,-1.65)
escape = fourth + 4.4 at angle -30° => (6.98,-3.85)
Balance at (9,-7) maybe. This train is left-center. But center wheel should carry minute hand at center of movement (0,0) in real. Here center at (-5,-1.5), not center. For visual, hands should be at center? Requirement center wheel carries minute hand. Could place center at (0,0) and build around. Let's set center = (0,0). Then barrel at distance 4.2 in some direction, third at 4.5, fourth at 4.25, escape at 4.4. Need fit. Choose barrel at (-4.2,0) (left). Third at (0,4.5)? Center->third direction 90° (z+). Fourth from third maybe (4.25,0) => (4.25,4.5). Escape from fourth direction -90° => (4.25,0.1). Balance at (8,-4). This is compact. But barrel at left, center at origin, third top, fourth top-right, escape right. Movement radius 18, lots empty. Could scale? Unitas 6497 has center at center, barrel left, balance at lower right. This works. But axis distances small relative plate; wheels cluster near center. Real 6497 wheels also cluster. Need camera close. Fine.

Maybe use larger module? Requirement example module 0.1. Use 0.1. Movement diameter 36. Wheels radius 4, cluster ~10. Real. Camera close enough.

Let's set:
center = (0,0)
barrel = (-4.2, 0) (barrel radius 3.6 extends to -7.8)
third = (0, 4.5) (center->third +z)
fourth = (4.25, 4.5) (third->fourth +x)
escape = (4.25, 0.1) (fourth->escape -z)
Balance = (8.5, -4.5) maybe. Pallet fork between escape and balance: (6.8,-2.2). Need escape at (4.25,0.1), balance at (8.5,-4.5). Pallet fork pivot maybe (6.6,-2.0). Good. But center at origin, barrel left. Crown at right edge? Stem along x? Crown at (18,0,0)? Movement plate radius 18. Crown at x=19, y=0.8, z=0. Stem along x from 12 to 19. Setting lever near. Ratchet wheel on barrel arbor at (-4.2,0) top. Click near. Motion works near center: cannon pinion at center, minute wheel offset (2.5,2.5), hour wheel ring at center. But third at (0,4.5), okay. Minute wheel at (2.2,2.2) may overlap third? y different. Fine.

Need plate radius 18, but crown at 19 outside. Good. Balance at (8.5,-4.5) within.

Need bridges shapes covering. Barrel bridge over barrel and center? Train bridge over third/fourth/escape. Balance cock over balance. Pallet bridge. Need shapes not too complex. Could create rounded rectangles/ellipses. Use Shape with holes for jewels. Need positions. For bridge, create shape in local coordinates around its center, then position. But for explode, bridge moves. Need labels. Simpler: create bridge as extruded rounded rectangle or custom polygon in world x-z coordinates, geometry centered at origin? If shape uses world coords and mesh position 0, explode direction from center? But home position 0, explode would move from center. Better create shape centered at 0 and position at bridge center. For holes at jewel positions relative. We'll create helper `roundedRectShape(w,d,r)` centered. Add holes circles at relative positions. Then mesh position (cx, y, cz). Good.

Need main plate with perlage. Use CylinderGeometry radius 18 height 1.2. But top cap UV mapping maybe radial? Perlage texture repeated. Could use MeshPhysicalMaterial map. Need top visible. Add a torus rim? Maybe.

Need environment map. RoomEnvironment. Need `scene.background = new THREE.Color(0x050505)` dark. Add fog? maybe.

Need lights: key DirectionalLight or SpotLight with shadows. Use key at (10,20,10) intensity 3? Three r155 physically correct lights? Use `renderer.useLegacyLights = false`? In newer removed. Use intensities. Add Hemisphere? Studio macro: key SpotLight (warm) castShadow, fill RectAreaLight? RectAreaLight requires uniforms lib? Could use DirectionalLight fill. Rim SpotLight. Add ambient low. Need soft shadows: renderer.shadowMap.type = THREE.PCFSoftShadowMap. Key castShadow, mapSize 2048, bias. Meshes cast/receive.

Need tone mapping exposure ~1.1.

Need Bokeh? Could skip due complexity. But "welcome". We can implement simple depth of field? EffectComposer with BokehPass may complicate strict types and render loop. Not necessary. Could add subtle fog. Fine.

Need compile strict. Need type issues:
- `window as any` okay.
- OrbitControls import.
- RoomEnvironment import.
- CanvasTexture.
- `THREE.Shape` holes.
- `geometry.setAttribute`.
- `material` types.
- `Object3D` userData any.
- `parts` array type `THREE.Object3D[]`.
- `__watch` object methods.
- event listeners.
- requestAnimationFrame? use setAnimationLoop.
- `renderer.setAnimationLoop((time) => { ... })` time in ms. Use clock.getDelta. Need first frame ready. `let firstFrame = true;` after render set ready.
- `step` should update state and render? The loop calls step then update visuals. `step(dt)` advances t and calls update? Requirement step advances simulated time. Could have step update t only, and render loop calls updateVisuals. But if external calls step, should picture update? Maybe step should update visuals too. We'll implement `step(dt) { t += dt; updateFromState(); }` and render loop calls step then renderer.render. But updateFromState uses state. Good. `reset()` sets t=0, update. `state()` computes. `paused` property. Need expose paused boolean. Use object with getter/setter? Simpler `const watch = { paused:false, ... }`; render loop checks `watch.paused`. But if external sets `window.__watch.paused = true`, works. Need `step` method uses `this`? Use closure. `const watch = { paused:false, reset(){...}, step(dt){...}, state(){...}, explode(f){...} }`. In step, `t += dt; updateVisuals();`. `reset` t=0 update. `explode` sets target? Requirement applies at once only E/button animate. `explode(f)` should set immediately. But E/button animate between assembled/exploded. Need maintain `explodeCurrent` and `explodeTarget`. `explode(f)` sets both current and target? "It applies the view at once (only the E key and the button animate)." So external explode(f) immediate. E/button animate. Implement `setExplodeImmediate(f)` sets current=target=f and apply. `animateExplode(target)` sets target. In loop, if current != target, move current toward target with delta, apply. E toggles target. Button toggles. Need `explode(f)` method immediate. Good.

Need `applyExplode(f)` loops parts: position = home + dir * (f * distance). But for parts with rotation? Position only. For parts that are groups with children, okay. Need home stored. For parts that are at origin? All top-level. For labels, update after.

Need explode directions: For each part, direction from movement center (0,0) to home x,z, normalized; if near center use (0,1,0) or based. Add y component to separate layers. "moved away from centre, along its own direction, clearly separated." Use dir = (x, 0.4 + y*0.1, z) normalized. Distance maybe 8-14. For parts near center, direction (0,1,0) or (1,0,0). Need clearly separated. For wheels, move radially outward plus up. For bridges, up more. For screws, up. For jewels, up. For hands, up. Use per part userData.explodeDir and explodeDistance. For top-level parts, compute from home. For center at (0,0), use (0,1,0) maybe. But center wheel should move up. Good. For barrel at (-4.2,0), dir left/up. For balance at (8.5,-4.5), dir right/down/up. Need y component positive to lift. Use dir = new Vector3(x, 2.0 + y*0.5, z).normalize(); distance 10 + random? Deterministic based index. For parts at same axis (wheel and pinion), they would move same direction and remain overlapping. Need separate pinions from wheels. "every part moved away ... clearly separated." For coaxial pinion, need different direction or extra y. We can assign custom explode dir for pinions upward more, wheels radial. For wheel and pinion same axis, if both same dir, not separated. We can set pinion explodeDir = (0,1,0) with distance 12, wheel radial with distance 8. But then pinion above. Good. For center wheel and cannon pinion etc. Need custom.

Need parts array include all top-level objects. Need unique names. We can create helper `register(obj, name, explodeDir?, distance?)` sets name, userData.home, explodeDir, distance, adds to scene and parts. But some objects need not be in parts? All major. Need labels reference.

Need create materials:
- brass: MeshPhysicalMaterial color 0xd4af5a? metalness 1, roughness .28, envMapIntensity 1.2, clearcoat maybe.
- steel: color 0xcfd6dd, metalness 1, roughness .18.
- bluedSteel: color 0x1a3a6b, metalness 1, roughness .2.
- gold: color 0xffcf6b, metalness 1, roughness .2.
- ruby: MeshPhysicalMaterial color 0x9b0011, metalness 0, roughness .08, transmission .4, thickness .5, ior 1.76, clearcoat 1, transparent true, opacity .95.
- plate: MeshPhysicalMaterial map perlage, color 0xd8c08a? metalness .9 roughness .35.
- bridge: map geneva, color 0xd9d2c0? metalness 1 roughness .25.
- black: for slots.
Need environment map applied scene.environment; materials envMapIntensity.

Need procedural textures:
`makeGenevaTexture()` canvas 512x512. Fill base #b9b2a4. Draw vertical stripes with gradients. Add fine lines. Maybe repeat. `texture.wrapS = RepeatWrapping; wrapT=RepeatWrapping; repeat.set(2,2)`. colorSpace = SRGBColorSpace.
`makePerlageTexture()` canvas 512. Fill base #c9b98f. Draw overlapping circles with radial gradients, grid offset. Use deterministic pseudo random. `repeat.set(4,4)`.
`makeEngravingTexture(text)` canvas 1024x128 transparent. Draw text dark. Use `MeshBasicMaterial({map, transparent:true, depthWrite:false})`. Need plane geometry. Place on bridge top. But if bridge moves in explode, engraving should move with bridge? If separate part, it won't. Could make engraving child of bridge, but then not top-level. Requirement text on bridge. We can add as child of barrel_bridge. But parts array includes bridge; child moves. Good. Need label maybe. But if child, not in parts. Fine. Need ensure text visible. PlaneGeometry width 6 height .75, rotateX(-π/2) to lie horizontal, position y top+0.01. Add to bridge group? If bridge is Mesh, can add child. But bridge geometry centered; child position relative. Good. Need material transparent. Text orientation: PlaneGeometry in XY, rotateX(-π/2) maps to XZ. Text may be mirrored? Need check. PlaneGeometry front +Z, rotateX(-90): normal +Y? local +Z -> world +Y? Rotation -90 about X: z' = -y? Wait vector (0,0,1) -> (0,1,0)? For -90: y' = z, z' = -y => (0,1,0). Good front up. Local x -> world x, local y -> world -z. Text upright along x, top toward -z. Fine. Place on bridge.

Need create gear shape. Let's design helper:

```
function gearShape(teeth:number, radius:number, module:number, holeRadius=0, spokes=0): THREE.Shape {
 const shape = new THREE.Shape();
 const root = radius - module*0.35;
 const tip = radius + module*0.65;
 const step = Math.PI*2/teeth;
 for (let i=0;i<teeth;i++){
   const a0 = i*step;
   const a1 = a0 + step*0.18;
   const a2 = a0 + step*0.32;
   const a3 = a0 + step*0.5;
   const a4 = a0 + step*0.68;
   const a5 = a0 + step*0.82;
   // root at a0, tip at a1-a2, root at a3-a5? 
 }
```
Need proper tooth: For each tooth, root arc from previous to start, then rise to tip, tip arc, fall to root. Use points:
- root at angle a0
- tip at a0+0.15*step
- tip at a0+0.35*step
- root at a0+0.5*step
- root at a0+0.85*step? Then next root at a0+step. Actually root between teeth. Let's do:
for each tooth i:
  a = i*step
  add root at a
  add tip at a+0.18step
  add tip at a+0.32step
  add root at a+0.5step
  add root at a+0.82step? That would create long root. Simpler 4 points per tooth: root at a, tip at a+0.2step, tip at a+0.3step, root at a+0.5step, then next tooth root at a+step. The gap from 0.5 to 1.0 is root. Good.
Need shape starts at root. Use lineTo. For first point moveTo. For holes, after outer contour, add holes. For central hole: `const hole = new THREE.Path(); hole.absarc(0,0,holeRadius,0,Math.PI*2,true); shape.holes.push(hole);` Need clockwise? `true` clockwise. For sector holes, create path. Need orientation maybe clockwise. We'll use `absarc` with clockwise true. For sector hole:
```
const p = new THREE.Path();
p.moveTo(ri*cos(a0), ri*sin(a0));
p.lineTo(ro*cos(a0), ro*sin(a0));
p.absarc(0,0,ro,a0,a1,false); // outer arc CCW? 
p.lineTo(ri*cos(a1), ri*sin(a1));
p.absarc(0,0,ri,a1,a0,true); // inner arc clockwise
```
Hole winding maybe. Three's ShapeUtils handles. Could use `absarc` with clockwise. We'll test mentally. If holes fail, gear may be solid. But okay? Need spokes. Could instead construct shape with spokes as separate meshes? Requirement wheels with spokes, not solid discs. Could make wheel as rim torus + spokes boxes + hub, not extruded gear with holes. But "real toothed gears (an extruded THREE.Shape with teeth)" for wheels. Need gear shape with holes. We'll implement.

Maybe use `THREE.Shape` with holes as circles (lightening holes) easier and reliable. For 4-6 circular holes between hub and rim. That creates spokes. Use circles radius ~ (r*0.55) at radius r*0.55. For wheel radius 4, hole radius 1.0 at radial 2.2. 5 holes. This is reliable. For barrel ring central hole. For hour wheel ring central hole. For escape wheel maybe 3 small holes. Good. "spokes (crossings)" circular holes produce spokes. Fine.

Need gear shape with central hole and lightening holes. For small pinions no holes. For barrel: central hole radius 2.7, maybe no lightening. For center wheel: central hole .25, 5 holes radius .9 at radial 2.2. Third similar. Fourth. Escape 3 holes .15? radius .75, holes .12 at radial .4. Fine.

Need pinion shape: teeth leaves, radius. For 8-12 leaves, module .1, radius .4-.6. Use gearShape with no holes, central hole maybe .08. Extrude depth .5. Steel.

Need create `makeGearMesh(name, teeth, radius, module, depth, material, holes...)` returns Mesh. Geometry. Need set castShadow receiveShadow.

Need create pinion as separate mesh. Pinion should be on same axis and rotate same angle. We can create at same x,z, y different. For each wheel, pinion below/above. Need pinion radius. Use gearShape(teeth=pinion, radius=pinionRadius, module, depth .5). Position y = wheelY - 0.5? The wheel and pinion on same axis; pinion meshes with previous wheel. Need vertical positions such that teeth mesh in same plane? All axes vertical, gears in horizontal planes. For two gears to mesh, their teeth must be at same y level. So wheel and next pinion must be at same y. Thus each wheel's pinion should be at same y as previous wheel? Let's think: barrel wheel at y=0.8 meshes with center pinion at y=0.8. Center wheel at y=1.2 meshes with third pinion at y=1.2. Third wheel at y=1.6 meshes with fourth pinion at y=1.6. Fourth wheel at y=2.0 meshes with escape pinion at y=2.0. Escape wheel at y=2.4? But then escape wheel meshes with pallet fork at y=2.4. This stacks train upward. Real movement has wheels at different levels. Good. Need pinion of center at y=0.8 (same as barrel wheel), center wheel at y=1.2. Third pinion at y=1.2, third wheel at y=1.6, fourth pinion at y=1.6, fourth wheel at y=2.0, escape pinion at y=2.0, escape wheel at y=2.4. But then center wheel at y=1.2 and third pinion at y=1.2; center wheel radius 4, third pinion at (0,4.5) distance 4.5, okay. But center wheel and third wheel? Third wheel at y=1.6, no collision. Good. However center wheel at y=1.2 may collide with barrel? Barrel at y=0.8, center pinion at y=0.8. Fine.

But hands: center wheel at y=1.2, cannon pinion above y=2.8, hands y=3.2. Balance at y=2.4? Escape wheel at y=2.4, pallet fork at y=2.4, balance wheel at y=2.8. Balance cock above y=3.6. Bridges above. Need plate top 0. Wheels from 0.8 to 2.4. Good.

Need pinion of center at y=0.8, but center wheel at y=1.2. The center arbor vertical through. Fine.

Need fourth wheel carries small seconds hand at y=3.2. Fourth wheel at y=2.0. Need hand above.

Need escape wheel at y=2.4. Pallet fork at y=2.4. Balance at y=2.8. Hairspring at y=3.0. Balance cock at y=3.8. Stud at y=3.1. Good.

Need barrel at y=0.8, mainspring inside at y=0.8. Arbor at y=1.4? Ratchet at y=2.2. Crown/stem at y=1.0.

Need bridges at y=3.2? But balance cock at 3.8. Train bridge at 3.0 maybe covers wheels. Barrel bridge at 2.8. Need not hide too much. Camera from above sees bridges and wheels. Maybe bridges with cutouts. Use thin.

Need main plate top y=0. Add circular recess? Fine.

Need hands. Minute hand length 7, second 5, hour 4.5. Use shape extruded thin. Need rotate. Position at center (0, y=3.4,0). For second at fourth (4.25,4.5) y=3.4. Hour at center y=3.3. But hour wheel ring at center y=2.8. Hand above. Need minute hand and hour hand both at center, different y. Cannon pinion at center y=2.6. Minute hand y=3.5, hour y=3.3. Second y=3.5 at fourth. Need labels maybe.

Need motion works: cannon pinion at center y=2.6, minute wheel at (2.4,2.4) y=2.6, hour wheel ring at center y=2.9. Need minute wheel meshes with cannon pinion and hour wheel. But cannon pinion radius maybe 0.5, minute wheel radius 1.2, distance between centers should sum. If minute wheel at (2.4,2.4) distance 3.39, too far. Need place minute wheel at distance cannon.pinionRadius + minute.radius. Choose cannon pinion teeth 10 radius .5; minute wheel teeth 30 radius 1.5; distance 2.0. Place minute wheel at (1.4,1.4) distance 1.98. But hour wheel ring radius maybe 2.2, minute wheel at 1.4 would be inside ring? Real minute wheel meshes with hour wheel teeth on inner/outer. Could simplify. Need visible. Place minute wheel at (2.0,0) distance 2.0 from center, y=2.7. Hour wheel ring outer radius 2.6 at center y=2.9; minute wheel at 2.0 overlaps ring? It meshes with ring teeth maybe. But ring gear with central hole and outer teeth? Our hour wheel can be a ring with teeth on outer radius 2.6, minute wheel at distance 2.0 would be inside. Hmm.

Maybe don't need exact motion works geometry; just rotate. But requirement. We can place cannon pinion at center, minute wheel offset at (2.2,0) with radius 1.2, cannon pinion radius .5 => distance 1.7, not 2.2. Set minute wheel at (1.7,0). Hour wheel as ring at center with inner teeth? Hard. Could make hour wheel a normal gear with central hole radius .8, radius 2.0, at center y=2.9; minute wheel at (2.7,0) distance 2.7 = hour radius 2.0 + minute radius .7? But minute wheel also meshes cannon pinion at center distance 2.7, not. Real motion works has minute wheel between cannon and hour, with different levels. We can fake with two minute wheels? Requirement minute_wheel singular. Could place minute wheel at (2.0,0), cannon pinion at center radius .5, minute wheel radius 1.5 => distance 2.0. Hour wheel ring outer radius 2.0? Minute wheel at 2.0 would touch ring at one point, but ring is at center, outer radius 2.0, so minute wheel center on ring, not mesh. If hour wheel is ring with internal teeth radius 2.5, minute wheel at 2.0 inside? Hmm.

Simplify: hour wheel as a gear at center with radius 2.2, but with central hole .8. Minute wheel at (3.2,0) radius 1.0, distance 3.2 = 2.2+1.0. Cannon pinion at center radius .5; minute wheel distance 3.2 not mesh. Could add an intermediate? Not required. Maybe place cannon pinion not at center? But cannon pinion must on center axis. Could make cannon pinion radius 2.2? No.

Could ignore exact meshing for motion works; only main train exact. The prompt specifically placement for train wheels. Motion works not specified distances. We'll make visually plausible: cannon pinion at center, minute wheel at (2.0,0) radius 1.5, hour wheel ring at center radius 2.6 with central hole 1.8? Minute wheel at 2.0 would be inside hole? Hmm.

Maybe use hour wheel as a ring gear with teeth on inner circumference, radius 2.6, central hole 2.2. Minute wheel at (2.0,0) radius 1.5, its outer edge reaches 3.5, meshes with inner ring at 2.2? The distance between centers 2.0, ring inner radius 2.2, minute outer radius 1.5, sum? For internal mesh, center distance = ring radius - pinion radius = 2.2-1.5=0.7, not 2.0. Not.

Let's not overcomplicate. Use cannon pinion at center y=2.6, minute wheel at (2.0,0) y=2.6, hour wheel at center y=2.9 as ring with outer radius 2.4 and central hole 1.2. Minute wheel radius 1.5 at distance 2.0 overlaps hour ring (outer 2.4) but at different y? Same y? Set hour wheel y=2.9, minute y=2.6, cannon y=2.6. They don't collide vertically. Visually okay. Rotate minute wheel opposite center, hour wheel hour. Good.

Need "cannon pinion, minute wheel and hour wheel (the motion works, 12:1) drive the hour hand." We'll set cannon rotation = center, minute = -center * cannon.teeth/minute.pinion? Need data? Not required. Hour = minute/12? State hour = center/12. If minute wheel rotates -center*? and hour wheel = hour. Fine. We'll set minute.rotation.y = -state.center * 2? maybe. Hour.rotation.y = state.hour. Cannon = state.center. Good.

Need click/ratchet. Ratchet wheel at barrel axis y=2.2, radius 2.0, teeth 40. Click near at (-1.5,0) y=2.3. Crown at (19,0.8,0). Stem cylinder along x from 12 to 19. Setting lever near (14,0.8,2). Need crown geometry: cylinder axis y? Crown is on side, axis x. Use CylinderGeometry radius 1.2 height 1.5, rotate z π/2 to align x. Add ridges? Could use torus? Simple. Name crown. Stem cylinder along x. Setting lever shape. Click shape.

Need screws. Place on bridges: barrel bridge at (-4,2.9,2), train bridge at (2,3.1,3), balance cock at (8.5,4.0,-4.5), etc. Screw group with head at y. Need slotted head. Use cylinder radius .35 height .18, plus slot box .5x.03x.08 black. Group position. Rotate? Top view. Add to parts. Names screw_1...screw_8. Each group unique. But "separate meshes" maybe group contains meshes. Fine.

Need labels. DOM label creation. CSS. Need ensure no external. Use `document.createElement('div')`. Append to body. Canvas appended. Need body margin 0, overflow hidden. Set style. Need renderer canvas style display block. Need overlay pointer-events none.

Need resize. `window.addEventListener('resize', onResize)`. camera.aspect, updateProjectionMatrix, renderer.setSize.

Need orbit controls. `controls.enableDamping = true; controls.dampingFactor=0.08; controls.minDistance=8; maxDistance=60; maxPolarAngle = Math.PI*0.49?` Camera above, allow. target (0,1,0). Need maybe `controls.update()` each frame.

Need camera initial. Movement radius 18, close. Camera at (18, 24, 22) looking at (0,1,0). FOV 35. Distance ~37. To see teeth, maybe closer (12,18,16) distance 27. Plate radius 18 might crop. Need frame movement from above and front. Use camera (16,22,20) fov 38. Distance 33. Plate diameter 36, vertical fov 38 at distance 33 gives height 22, not enough. Need distance ~55. But close enough? Use fov 45, distance 45 -> height 37. Camera (20,30,26) distance 44. Good. Or camera (14,26,20) distance 35, fov 50 -> height 32. Plate radius 18 diameter 36, slight crop. Maybe okay. Use camera (18,28,24), fov 42, distance 40, height 30. Hmm. Need see whole movement. Use camera (22,32,28), distance 48, fov 40 -> height 35. Good. But close enough? Teeth 0.1 mm tiny. At 48 units, 0.1 mm is tiny. Need close-up. Could set camera closer and allow orbit. Maybe initial camera (12,18,16), fov 50, distance 27, height 25, crops plate but shows center. Requirement frames movement from above and front, close enough to see teeth. We can set camera (14,20,18) fov 45, target (2,1,0). Distance 30, height 25. Plate cropped but okay. Maybe use (16,24,20) fov 45 distance 35, height 29. Let's use (16, 24, 20), fov 42, target (1,1,0). Movement radius 18, horizontal fov depends aspect. On 16:9 horizontal fov ~65, width at distance 35 ~44, enough. Vertical height 27, plate depth projected. Good.

Need labels update. For labels, use object.getWorldPosition. But if object is Mesh with geometry centered, position is axis. Good. For label offset maybe y+1. Use project. Need hide if behind camera. Use `vector.project(camera)`. `el.style.transform = translate(-50%,-50%) translate(${x}px,${y}px)`. Need `left:0; top:0`. Use `display` if z>1 or z<-1. Need maybe labels overlap. Fine.

Need first frame ready. In loop:
```
let first = true;
renderer.setAnimationLoop(() => {
 const dt = Math.min(clock.getDelta(), 1/30);
 if (!watch.paused) watch.step(dt);
 updateExplodeAnimation(dt);
 controls.update();
 updateLabels();
 renderer.render(scene,camera);
 if (first) { first=false; (window as any).__ready = true; }
});
```
But `watch.step` calls updateVisuals which uses state. If paused, still need update visuals? Already. If explode anim, apply. Need if paused and external step called, update. Good.

Need `clock.getDelta()` first call maybe large; min. Good.

Need `step(dt)` for any dt including large. It just t += dt; update. State formulas exact. For large dt, k floor. Good.

Need state formulas exactly. Use `const k = Math.floor(5*t); const tau = k/5;` But floating precision for t large. Fine. Return angles not wrapped. `balance: 1.2*Math.PI*Math.sin(2*Math.PI*2.5*t)`. `pallet: 0.2 * (k % 2 === 0 ? 1 : -1)`. `escape: -k * 2*Math.PI/30`. `fourth: 2*Math.PI*tau/60`. `third: -fourth * fourthData.pinion / thirdData.teeth`. `center: 2*Math.PI*tau/3600`. `barrel: -center * centerData.pinion / barrelData.teeth`. `second: fourth`, `minute: center`, `hour: minute/12`. Need use data from wheel.userData. Good.

Need updateVisuals:
- set rotations:
  - barrel.rotation.y = s.barrel + barrelPhase? Direct.
  - center.rotation.y = s.center
  - third.rotation.y = s.third
  - fourth.rotation.y = s.fourth
  - escape.rotation.y = s.escape
  - pinions same as their wheel: centerPinion.rotation.y = s.center; thirdPinion = s.third; fourthPinion = s.fourth; escapePinion = s.escape. Barrel no pinion.
  - pallet.rotation.y = s.pallet
  - balance.rotation.y = s.balance
  - hairspring update with s.balance
  - secondHand.rotation.y = s.second
  - minuteHand.rotation.y = s.minute
  - hourHand.rotation.y = s.hour
  - cannon.rotation.y = s.center
  - minuteWheel.rotation.y = -s.center * (cannonTeeth/minutePinion?) maybe -s.center*2
  - hourWheel.rotation.y = s.hour
  - ratchet.rotation.y = s.barrel? maybe.
Need note wheel mesh rotation around y. Geometry centered. Good.

Need phase for gear meshing? If direct, at t=0 all teeth at same orientation. Adjacent gears with different teeth may not mesh perfectly. But distance exact. Could add phase per wheel to align. But state angles direct. Maybe not needed. However "teeth really mesh" visually. We can compute phase offsets such that at t=0 a tooth of wheel aligns with gap of pinion along line of centers. Complex. But we can add `userData.phase` and set rotation = angle + phase. The state remains exact. For each wheel, phase based on axis direction. Could set phase = angle of line from wheel to next? For a gear, tooth at angle 0. To mesh, along line of centers, wheel tooth should align with pinion gap. We can set phase for wheel = lineAngle, pinion phase = lineAngle + π/pinionTeeth? But both rotate. At t=0, wheel angle phase, pinion phase. As they rotate opposite with ratio, alignment maintained if phases correct. Let's derive: For external gears, at pitch point, tooth of gear A and gap of B. If A has tooth centered at line angle, B should have gap centered at line angle+π (from B to A). For B, gap center at angle lineAngle+π + (π/N_B)? Actually tooth centers every 2π/N. Gap centers offset π/N. Set B phase such that a gap center at direction from B to A = lineAngle+π. So B phase = lineAngle+π - π/N_B (mod). A phase = lineAngle (tooth center). But A may have multiple teeth; okay. For each mesh, wheel A drives pinion B. Set wheel phase = lineAngle (from A to B). Pinion phase = lineAngle+π - π/N_B. But a wheel may mesh with previous pinion and next pinion; its phase must satisfy both? In a train, each wheel meshes with previous pinion on one side and its own pinion meshes next. The wheel's phase is determined by previous mesh; its pinion phase by next. They are on same axis but can have independent phase (pinion separate mesh). So okay. For barrel wheel meshes center pinion: barrel phase = lineAngle barrel->center; center pinion phase = lineAngle+π - π/12. Center wheel meshes third pinion: center wheel phase = lineAngle center->third; third pinion phase = lineAngle+π - π/10. But center wheel and center pinion are separate meshes, can have different phases. Good. Third wheel phase = lineAngle third->fourth; fourth pinion phase = ... Fourth wheel phase = lineAngle fourth->escape; escape pinion phase = ... Escape wheel no next. This will make teeth mesh at t=0. But as they rotate, because ratios exact, alignment maintained? For A phase and B phase, relative rotation satisfies. Yes if B rotates opposite with ratio. Need set phases. But state angles direct plus phase. Good. Need compute lineAngle in x-z plane. Our gear shape tooth at angle 0 along +x. Rotation y positive rotates +x toward -z. The world angle in x-z from +x toward +z is? A point at shape angle θ (x=cosθ, y=sinθ local) after rotateX(-90) maps local y to world -z? Wait gear shape local XY, rotateX(-90): local (x,y,0) -> world (x, 0, -y). So shape angle θ maps to world x=cosθ, z=-sinθ. Thus world angle φ (from +x toward +z) = -θ. Rotation y positive rotates world vector: x'=x cos + z sin, z'=-x sin+z cos. For a point at world angle φ, after rotation y=α, new φ' = φ - α? Let's compute vector (cosφ,0,sinφ). Rotation y α: x'=cosφ cosα + sinφ sinα = cos(φ-α); z'=-cosφ sinα + sinφ cosα = sin(φ-α). So φ' = φ - α. Thus rotation y positive decreases world angle. Shape angle θ maps φ=-θ. After rotation α, φ'=-θ-α. So tooth at shape θ=0 has world φ=-α. To set tooth center at world lineAngle φ_L, need -α = φ_L => α = -φ_L. So phase = -lineAngle. For pinion gap: gap center at shape angle? Teeth at θ=0, gap at θ=π/N. World φ=-θ-α. Set gap at direction from B to A φ_BA = lineAngle+π. Need -π/N - α = φ_BA => α = -φ_BA - π/N. So pinion phase = -(lineAngle+π) - π/N_B. Mod. Good. We'll implement phase per mesh. But if we set rotation = state.angle + phase, at t=0 correct. For wheel A phase = -lineAngle. For pinion B phase = -(lineAngle+π) - π/N_B. Need note lineAngle from A to B. For center pinion, lineAngle from barrel to center. For third pinion, lineAngle center->third. etc. For barrel wheel phase = -lineAngle(barrel->center). For center wheel phase = -lineAngle(center->third). For third wheel phase = -lineAngle(third->fourth). Fourth wheel phase = -lineAngle(fourth->escape). Escape wheel phase maybe 0. This will make teeth mesh. Need store phase in userData.phase. Then update rotation = angle + phase. But state angles not wrapped; phase constant. Good. For hands no phase.

Need gear shape tooth count and module. For pinion phase uses N_B. Good.

Need lineAngle function `Math.atan2(dz, dx)` where dz = zB-zA. World angle from +x toward +z. Good.

Need set positions. Use `position.set(x,y,z)`.

Need create wheel function with phase. For each:
```
const barrel = makeGear('mainspring_barrel', 72, 3.6, 0.1, 1.2, brass, {hole:2.7, lightening:0});
barrel.position.set(barrelPos.x, 0.8, barrelPos.z);
barrel.userData = {teeth:72,pinion:0,radius:3.6,pinionRadius:0, phase: -lineAngle(barrelPos, centerPos)};
```
But mainspring_barrel should be ring with central hole. Good. Add mainspring inside as separate top-level at same x,z y=0.8. Mainspring spiral radius up to 2.6. It will be visible through central hole? Barrel ring has central hole radius 2.7, so spring visible. Good. Arbor at center y=1.2. Arbor cylinder radius .25 height 2.5. Add.

Need center wheel at y=1.2, pinion at y=0.8. Center wheel radius 4.0, but center at origin, extends to 4. It may overlap barrel? Barrel at -4.2 radius 3.6, center wheel radius 4.0; distance 4.2, sum radii 7.6, overlap! Wait center wheel radius 4.0 and barrel radius 3.6, axes distance 4.2. They overlap massively. But in a gear train, barrel wheel meshes with center pinion, not center wheel. The center wheel is at a different y level (1.2) than barrel wheel (0.8), so no collision vertically. Good. Center wheel radius 4 at y=1.2, barrel wheel at y=0.8 thickness 1.2 spans 0.2-1.4, overlap y! Need vertical separation. Set barrel wheel y=0.6 thickness 0.8 spans 0.2-1.0. Center pinion y=0.6 thickness 0.5 spans 0.35-0.85. Center wheel y=1.4 thickness 0.3 spans 1.25-1.55. No overlap. Good. Third pinion y=1.4, third wheel y=2.0. Fourth pinion y=2.0, fourth wheel y=2.6. Escape pinion y=2.6, escape wheel y=3.2. But balance at 3.6, cock 4.4. Plate top 0. Total height 4.4. Camera okay. Hands at 4.8. Bridges at 4.0. Need adjust. This is tall but okay. Alternatively reduce thickness. Use wheel thickness 0.25, pinion 0.4. Levels:
barrel wheel y=0.5 (thickness 0.8) spans 0.1-0.9
center pinion y=0.5 (0.4) spans 0.3-0.7
center wheel y=1.1 (0.25) spans 0.975-1.225
third pinion y=1.1
third wheel y=1.7
fourth pinion y=1.7
fourth wheel y=2.3
escape pinion y=2.3
escape wheel y=2.9
pallet y=2.9
balance y=3.3
hairspring y=3.5
cock y=4.2
bridges y=3.8? Train bridge at 3.6 might cover escape. Need cutouts. Hands y=4.6. Camera target y=2.0. Good.

Need main plate top 0, thickness 1.0 center -0.5. Wheels above. Good.

Need barrel mainspring at y=0.5. Arbor vertical from 0 to 2.0. Ratchet at y=1.8? But center wheel at 1.1 may overlap ratchet at barrel axis? Ratchet radius 2.0 at y=1.8, barrel axis -4.2. Center wheel radius 4 at origin y=1.1, vertical no overlap. Fine. Click at y=1.9.

Need balance at (8.5,-4.5) y=3.3. Escape at (4.25,0.1) y=2.9. Pallet at (6.6,-2.0) y=2.9. Balance cock at (8.5,-4.5) y=4.2. Hairspring at y=3.5. Stud at (??) outer end. Need hairspring outer radius maybe 2.2, center balance. Stud at balance center + (2.2,0) maybe (10.7,-4.5), y=3.6. But balance cock covers. Good.

Need labels positions. For wheel labels use object position + y. For mainspring_barrel label maybe. DOM labels may clutter. Use 8 labels.

Need create `addLabel(name, object, offsetY=1.5)`. For object maybe group. Need label text from name replace underscores. Use CSS.

Need `parts` array. Need ensure unique names. We'll create helper:
```
const parts: THREE.Object3D[] = [];
function register(obj: THREE.Object3D, name: string, explodeDir?: THREE.Vector3, distance=10) {
 obj.name = name;
 obj.userData.home = obj.position.clone();
 obj.userData.explodeDir = explodeDir ? explodeDir.clone().normalize() : new THREE.Vector3(obj.position.x, 2, obj.position.z).normalize();
 if (obj.userData.explodeDir.lengthSq()===0) ...
 obj.userData.explodeDistance = distance;
 scene.add(obj);
 parts.push(obj);
 return obj;
}
```
But for objects with position set after register? Set before. For groups, position. For child meshes not registered. Need unique names for all objects? Only parts unique. But child names can duplicate? Avoid.

Need if object is Mesh with geometry centered and position. Good.

Need create `makeScrew` returns Group with head and slot. Register group. But group has child meshes. Need name group screw_i. Child names screw_i_head, screw_i_slot. Unique.

Need create `makeJewel` returns Group? Requirement jewels named jewel_1... as meshes? "the 17 jewels named jewel_1 ... jewel_17 (at the pivots)" Could be Mesh red. Add chaton separate. We'll create jewel Mesh (CylinderGeometry) named jewel_i, register. Chaton Mesh (Torus) named chaton_i, register. Need 34 parts. Good. But if jewel is Mesh with cylinder axis y, position. Red. Chaton torus rotated x π/2. Position slightly below. Register. Explode directions maybe up.

Need 17 jewel positions. Let's define array of Vector3:
1 barrel arbor top: (-4.2, 2.0, 0)
2 center top: (0, 2.0, 0) but center wheel at 1.1, cannon at 2.6. Jewel at 2.2? Could be on bridge. Use y=2.2.
3 third top: (0,2.4,4.5)
4 fourth top: (4.25,3.0,4.5)
5 escape top: (4.25,3.6,0.1)
6 pallet pivot: (6.6,3.6,-2.0)
7 balance lower: (8.5,2.8,-4.5)
8 balance upper: (8.5,4.4,-4.5)
9 ratchet: (-4.2,2.2,0) duplicate? Need unique positions. Could offset. Maybe jewel_9 at (-2.0,2.2,0) click pivot.
10 minute wheel: (2.0,3.0,0)
11 hour wheel: (0,3.2,0) duplicate center. Hmm. Need 17 unique. Could place decorative jewels around plate at pivots of screws? But "at the pivots" not strict. We'll create positions around:
9 (-2.0, 2.2, 0)
10 (2.0, 3.0, 0)
11 (0, 3.2, 0) (hour)
12 (14.0, 1.2, 0) stem
13 (14.0, 1.2, 2.0) setting lever
14 (-1.5, 2.0, 0) click
15 (-4.2, 2.4, 1.5) barrel bridge
16 (2.0, 3.8, 3.0) train bridge
17 (8.5, 4.6, -4.5) balance cock top? duplicate 8. Use (10.0,4.2,-3.0) stud.
Need unique. Fine. Some not at actual pivots but okay.

Need chatons around each. Gold torus radius .38 tube .07. For jewel radius .28 height .16. Chaton at y-0.08. Good.

Need create bridges with holes at jewel positions? Not necessary. But jewels on top of bridges. Place y high.

Need main plate perlage. Use CylinderGeometry(18,18,1.0,128). Material map. Need top/bottom. Add a beveled edge? Could use CylinderGeometry with more. Add torus rim gold? Maybe.

Need bridges shapes. Let's define helper `roundedRectShape(w,d,r)` centered. Add holes circles at relative positions. For barrel bridge: center (-4.2,0), size 8x7, holes at (0,0) for barrel arbor? But barrel arbor at center. Add hole radius .5. Add jewel holes? Not needed. Position y=2.0? Barrel bridge over barrel at y=2.0. But ratchet at 1.8, bridge at 2.1. Good. It may cover barrel. Use shape with large cutout? Maybe barrel bridge is a curved arm. Simpler rounded rect 7x5 at (-4.2,0) y=2.1. Add central hole .6. Add two screw holes? Holes for screws. Good.
Train bridge: center (2.0,2.5), size 10x6, y=3.6? It covers third/fourth/escape. Add holes at relative positions for jewels. But if solid, hides wheels. Use shape with large cutouts? Could make bridge as two arms. Maybe use rounded rect with holes. It will cover some. Camera above sees bridge, wheels partly hidden. Real movement has bridges. Need visible mechanics. Use narrow bridges: barrel bridge 6x3, train bridge 8x3, balance cock 4x8. Place not covering all. For train bridge, center (2.0,3.0), size 8x2.5, y=3.8. It covers top of wheels but not all. Add holes. Balance cock at (8.5,-4.5) size 3x7, y=4.3. Pallet bridge small at (6.6,-2.0) size 3x2, y=3.8. Good.

Need Geneva stripes on bridges. Material map. For each bridge geometry, UV mapping from ExtrudeGeometry may be weird. But map visible. Could set material map repeat. Fine.

Need polished bevels: bevelEnabled. Good.

Need engraving on barrel bridge. Add child plane at y=depth/2+0.01? Since bridge geometry centered at y=0 after helper. If bridge mesh position y=2.1, child plane local y=0.5? Need know geometry centered. Helper `extrudeCentered` translates y -depth/2. Bevel extends. Top at depth/2. Add plane at y=depth/2+0.02. But bridge mesh has rotation? Geometry already rotated. Child plane rotateX(-π/2). Position local (0, depth/2+0.02, 0). Add. Text width 5.5. Good. But bridge shape local coordinates x,z; plane at local. Fine.

Need mainspring spiral. Create points:
```
const pts=[];
for i=0..240: a=i/240*Math.PI*2*6; r=0.4 + (2.4-0.4)*i/240; pts.push(new Vector3(cos(a)*r, 0, sin(a)*r));
const curve = new THREE.CatmullRomCurve3(pts);
const geom = new THREE.TubeGeometry(curve, 300, 0.06, 6, false);
```
Tube in x-z plane y=0. Position y=0.5. Material blued. It will be inside barrel. Need mainspring_barrel ring central hole radius 2.7, spring outer 2.4 visible. Good.

Need hairspring custom ribbon. Let's implement:
```
function makeHairspring(): THREE.Mesh {
 const turns=5; const segments=240; const r0=0.25; const r1=2.0; const width=0.05;
 const positions = new Float32Array((segments+1)*2*3);
 const indices=[];
 for i 0..segments: for side 0,1...
 const geom = new THREE.BufferGeometry();
 geom.setAttribute('position', new THREE.BufferAttribute(positions,3));
 geom.setIndex(indices);
 const mesh = new THREE.Mesh(geom, bluedMat);
 mesh.userData.base = {segments, turns, r0, r1, width};
 return mesh;
}
```
Need update hairspring:
For each i, base angle = i/segments * turns*2π. Base radius = r0 + (r1-r0)*i/segments. To breathe, radial offset = balance * 0.15 * (1 - i/segments)? Inner coils move more. But outer end fixed. Use `r = baseR + balance * 0.12 * (1 - i/segments)`. Also angle maybe `a = baseAngle + balance * 0.05 * (1 - i/segments)`. For two edges, radial ±width/2. Positions x=cos(a)*(r+sideOffset), z=sin(a)*(r+sideOffset), y=0. Need geometry local; mesh position at balance center y=3.5. Update position attribute. Need computeVertexNormals? For flat ribbon horizontal, normals up. We can set normal attribute all (0,1,0) once. MeshPhysicalMaterial side DoubleSide. No need recompute. But if geometry positions update, normals remain up. Good. Need set `geometry.attributes.position.needsUpdate = true`. Need bounding sphere maybe. Fine.

Need hairspring attached to stud. Stud at outer end. If hairspring outer end fixed at angle 0? Our spiral starts at inner r0 angle 0 and ends outer r1 angle turns*2π. Outer end at angle 0 (if turns integer) at (r1,0). Stud at balance center + (r1,0) = (10.5,-4.5). Good. Set stud there. Hairspring mesh position balance center. Outer end fixed because radial offset factor (1-i/segments) zero at end. Good. Inner end moves. Nice.

Need balance wheel group. Create Group at balance pos y=3.3. Add torus rim, spokes, screws. But if group rotates, children rotate. Need register group. But parts array includes group. Need at least 40 meshes; group children count. Fine. Need balance wheel with screws. TorusGeometry(2.0,0.18,12,64) rotateX(π/2) to horizontal? Torus default in XY plane, axis Z. RotateX(π/2): plane XZ? local y -> z? Rotation +90: y'=-z, z'=y. Torus in XY -> XZ? Points (x,y,0) -> (x,0,y). Yes plane XZ. Axis Y. Good. Add 3 spokes boxes length 3.6 width .18 height .12 at y=0, rotated y angles 0, 2π/3, 4π/3. Add 8 screws small cylinders around rim at radius 2.0, y=0.15. Use steel. Group. Need balance wheel rotates. Good.

Need pallet fork shape. Create Shape in local XY (x,z). Need fork with two arms. Could use simple shape:
- central hub circle? Use Shape with points: (-0.2,-0.8) etc. Maybe create a flat bar with two prongs. Use `THREE.Shape` polygon:
```
shape.moveTo(-0.15,-1.2);
shape.lineTo(0.15,-1.2);
shape.lineTo(0.15,0.2);
shape.lineTo(0.9,0.8);
shape.lineTo(0.7,1.0);
shape.lineTo(0.0,0.5);
shape.lineTo(-0.7,1.0);
shape.lineTo(-0.9,0.8);
shape.lineTo(-0.15,0.2);
shape.closePath();
```
Extrude depth .18. Add two pallet stones red boxes at ends. But shape local y maps -z. Position at pallet pivot. Rotate y. Need fork flips. Good. Add child stones. Register group? If pallet_fork is Mesh with children, can add. Name pallet_fork. Add red boxes as children named pallet_stone_left/right. But parts array only pallet_fork. Fine. Need at least meshes.

Need escape wheel. Gear 15 teeth radius .75, module .1, depth .18, steel. Add 3 lightening holes. Position y=2.9. Pinion at y=2.3. Need escape wheel phase maybe 0. It rotates -k*12°. Good.

Need ratchet wheel. Gear 40 teeth radius 2.0, module .1, depth .25, steel, central hole .3. Position barrel axis y=1.8. Add click. Click shape small. Crown. Stem. Setting lever.

Need main plate maybe add circular graining. Use CylinderGeometry. Need maybe add a raised rim torus. Add `plate_rim` torus radius 17.8 tube .2 at y=0.1, gold. Register? Extra.

Need screws. Create 8. Positions:
screw_1 (-4.2,2.3,2.2) barrel bridge
screw_2 (-6.5,2.3,-1.8)
screw_3 (2.0,3.9,4.0) train bridge
screw_4 (5.0,3.9,2.0)
screw_5 (8.5,4.5,-2.0) balance cock
screw_6 (8.5,4.5,-7.0)
screw_7 (6.6,3.9,-0.8) pallet bridge
screw_8 (14.0,1.4,0.5) setting
Need y top. Screw group head at y. Shaft down. Use cylinder head radius .32 height .16, slot box. Group position. Register.

Need labels. Use `labelObjects` array. Add labels after parts. For each main. Need maybe label for mainspring_barrel, center_wheel, third_wheel, fourth_wheel, escape_wheel, pallet_fork, balance_wheel, balance_cock, crown. 9 labels. Could be cluttered but okay.

Need window.__watch.parts = parts. Expose after creation. `(window as any).__watch = watch;` But watch needs parts. Define parts before watch. `watch.parts = parts`? Requirement window.__watch.parts. We can set `(window as any).__watch = { ...watch, parts }` but methods need closure. Better:
```
const watch = { paused:false, parts, reset(){...}, ... };
(window as any).__watch = watch;
```
Type inference. Need `explode` method. Good.

Need `window.__scene`, etc. Set after scene/camera/renderer created. Could set early.

Need strict compile. Let's plan code structure.

Imports:
```
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
```
Potential TS module resolution: `three/addons/...` types available? With @types/three? Modern three includes types? The import path works with bundler. tsc strict may complain cannot find module if no types. But prompt expects. Use.

Set up renderer:
```
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);
```
Need body style. `document.body.style.margin='0'; ...` But page has no other HTML. Fine.

Scene:
```
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050505);
scene.fog = new THREE.FogExp2(0x050505, 0.008);
```
Camera:
```
const camera = new THREE.PerspectiveCamera(42, innerWidth/innerHeight, 0.1, 200);
camera.position.set(16,24,20);
```
Controls target (1,1.5,0). `controls.maxPolarAngle = Math.PI*0.495` maybe prevent below. `minDistance=8`, max=70.

Environment:
```
const pmrem = new THREE.PMREMGenerator(renderer);
pmrem.compileEquirectangularShader? not needed.
const envScene = new RoomEnvironment();
const envRT = pmrem.fromScene(envScene, 0.04);
scene.environment = envRT.texture;
```
Need `RoomEnvironment` maybe requires renderer? Let's check. In three r160, RoomEnvironment constructor no args. In r165 maybe `constructor()` still. Good. `pmrem.dispose()` after? If dispose, envRT texture still valid? PMREMGenerator dispose only internal. Keep. `envScene.dispose?` RoomEnvironment has dispose method? Could call `envScene.dispose()`? Type maybe. Skip.

Lights:
```
const key = new THREE.DirectionalLight(0xfff2dd, 3.2);
key.position.set(10,18,12);
key.castShadow=true; key.shadow.mapSize.set(2048,2048); key.shadow.camera.left=-20...; key.shadow.bias=-0.0005;
scene.add(key);
const fill = new THREE.DirectionalLight(0xbcd4ff, 1.2); fill.position.set(-12,10,-8); scene.add(fill);
const rim = new THREE.SpotLight(0xffd9a0, 4, 60, Math.PI/5, 0.5, 1.5); rim.position.set(-8,16,-14); rim.target.position.set(0,0,0); scene.add(rim, rim.target);
const ambient = new THREE.HemisphereLight(0xffffff,0x111111,0.35); scene.add(ambient);
```
Need SpotLight intensity maybe high. Fine.

Materials. Need texture functions before materials.

Canvas texture helpers:
```
function canvasTexture(size:number, draw:(ctx:CanvasRenderingContext2D,size:number)=>void, srgb=true): THREE.CanvasTexture {
 const c=document.createElement('canvas'); c.width=c.height=size; const ctx=c.getContext('2d')!; draw(ctx,size); const tex=new THREE.CanvasTexture(c); if(srgb) tex.colorSpace=THREE.SRGBColorSpace; tex.wrapS=tex.wrapT=THREE.RepeatWrapping; tex.anisotropy=8; return tex;
}
```
Need `ctx` non-null. Strict okay with `!`.

Geneva:
```
const genevaTex = canvasTexture(512,(ctx,s)=>{ ctx.fillStyle='#b9b2a4'; fillRect; for (let x=0;x<s;x+=32){ const g=ctx.createLinearGradient(x,0,x+32,0); ...; ctx.fillStyle=g; ctx.fillRect(x,0,32,s);} // fine lines
 for (let i=0;i<1200;i++){...}
});
genevaTex.repeat.set(2,2);
```
Perlage:
```
const perlageTex = canvasTexture(512,... base #c8b98d; for y step 24, x step 24 offset; radial gradient circle radius 18; ...);
perlageTex.repeat.set(3,3);
```
Engraving:
```
function makeTextTexture(text:string): THREE.CanvasTexture {
 const c=document.createElement('canvas'); c.width=1024; c.height=128; const ctx=c.getContext('2d')!; ctx.clearRect; ctx.fillStyle='rgba(30,25,20,0.9)'; ctx.font='bold 54px Georgia, serif'; ctx.textAlign='center'; ctx.textBaseline='middle'; ctx.fillText(text,512,64); const tex=new THREE.CanvasTexture(c); tex.colorSpace=THREE.SRGBColorSpace; tex.anisotropy=8; return tex;
}
```
Need no external fonts. Good.

Materials:
```
const brassMat = new THREE.MeshPhysicalMaterial({ color:0xd6b36a, metalness:1.0, roughness:0.28, envMapIntensity:1.4, clearcoat:0.2, clearcoatRoughness:0.3 });
...
const plateMat = new THREE.MeshPhysicalMaterial({ color:0xd9c38f, map:perlageTex, metalness:0.95, roughness:0.32, envMapIntensity:1.2 });
const bridgeMat = new THREE.MeshPhysicalMaterial({ color:0xd8d2c2, map:genevaTex, metalness:1.0, roughness:0.24, envMapIntensity:1.5, clearcoat:0.4, clearcoatRoughness:0.2 });
```
Need map color multiplies. Fine.
`rubyMat` with transmission. Note transmission requires renderer to render transmissive; okay.
`blackMat` MeshStandardMaterial color 0x050505 metalness .5 roughness .4.
`handMat` blued steel? Hands often blued. Use blued.

Need geometry helpers.

`function extrudeCentered(shape: THREE.Shape, depth: number, bevel = 0.08): THREE.ExtrudeGeometry { const geo = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: bevel>0, bevelSegments:2, steps:1, bevelSize:bevel, bevelThickness:bevel, curveSegments:24 }); geo.rotateX(-Math.PI/2); geo.translate(0, -depth/2, 0); geo.computeVertexNormals(); return geo; }`
Wait after rotateX(-90), extrusion z 0..depth maps y 0..depth. Translate -depth/2 centers. Bevel extends. Good. But shape y maps world -z. Fine.

`function roundedRectShape(w:number,d:number,r:number): THREE.Shape { const s=new THREE.Shape(); const x=-w/2, y=-d/2; s.moveTo(x+r,y); s.lineTo(x+w-r,y); s.quadraticCurveTo(x+w,y,x+w,y+r); ... }` Shape local y corresponds -z. Fine.

`function addCircleHole(shape, x, y, r)` with Path absarc. Note local y. Use shape.holes.push.

`function gearShape(teeth, radius, module, centralHole=0, lightening=0, lighteningRadius=0): THREE.Shape`.
Need outer profile. Use `const shape = new THREE.Shape(); const root = Math.max(0.05, radius - module*0.35); const tip = radius + module*0.65; const step = Math.PI*2/teeth; let first=true; for i... { const a=i*step; const pts = [[root,a],[tip,a+step*0.18],[tip,a+step*0.32],[root,a+step*0.5]]; ... } shape.closePath();` Need lineTo. For first moveTo. For each point. But root at a+0.5 then next root at a+step; line between roots along root circle approximated by straight chord, okay. Could add root at a+0.75? Not needed. Teeth shape. For 15 teeth, okay.
Holes: central hole. Lightening holes: for j<lightening, angle = j*2π/lightening + π/lightening; radius = lighteningRadius; hole at (cos*lighteningRadius*? Wait parameter). Use `holeOrbit` and `holeRadius`. Function args. For wheel radius 4, holeOrbit=2.2, holeRadius=.9. Add 5. For escape radius .75, holeOrbit=.4, holeRadius=.12, 3. Need holes inside root. Good.
Need hole path orientation. `const p = new THREE.Path(); p.absarc(x,y,r,0,Math.PI*2,true); shape.holes.push(p);`
For central hole same.

`function makeGearMesh(name, teeth, radius, module, depth, material, opts): THREE.Mesh`.
Need material type `THREE.Material`. Use `new THREE.Mesh(geo, material)`. Set cast/receive. Name. Return.

Need create parts. Let's define positions:
```
const centerPos = new THREE.Vector2(0,0);
const barrelPos = new THREE.Vector2(-4.2,0);
const thirdPos = new THREE.Vector2(0,4.5);
const fourthPos = new THREE.Vector2(4.25,4.5);
const escapePos = new THREE.Vector2(4.25,0.1);
const balancePos = new THREE.Vector2(8.5,-4.5);
const palletPos = new THREE.Vector2(6.6,-2.0);
```
Check distances:
barrel->center 4.2 yes.
center->third 4.5 yes.
third->fourth 4.25 yes.
fourth->escape 4.4 yes (4.5-0.1=4.4).
Good.

Need lineAngle:
```
function lineAngle(a: THREE.Vector2,b: THREE.Vector2){ return Math.atan2(b.y-a.y,b.x-a.x); }
```
Use Vector2 y as z.

Phases:
barrelPhase = -lineAngle(barrelPos, centerPos)
centerWheelPhase = -lineAngle(centerPos, thirdPos)
thirdWheelPhase = -lineAngle(thirdPos, fourthPos)
fourthWheelPhase = -lineAngle(fourthPos, escapePos)
centerPinionPhase = -(lineAngle(barrelPos,centerPos)+Math.PI) - Math.PI/12
thirdPinionPhase = -(lineAngle(centerPos,thirdPos)+Math.PI) - Math.PI/10
fourthPinionPhase = -(lineAngle(thirdPos,fourthPos)+Math.PI) - Math.PI/10
escapePinionPhase = -(lineAngle(fourthPos,escapePos)+Math.PI) - Math.PI/8
Need escape wheel phase maybe 0. But escape wheel meshes with pallet, not gear. Fine.
Need barrel wheel phase. Good.

Need wheel creation:
```
const barrelWheel = makeGearMesh('mainspring_barrel',72,3.6,0.1,0.8,brassMat,{centralHole:2.7,lightening:0});
barrelWheel.position.set(barrelPos.x,0.5,barrelPos.y);
barrelWheel.userData = {teeth:72,pinion:0,radius:3.6,pinionRadius:0,phase:barrelPhase};
register(barrelWheel, 'mainspring_barrel', new THREE.Vector3(-1,0.8,0), 9);
```
But register sets name again. Fine. Need userData preserved? register sets home etc. Good.
Mainspring:
```
const mainspring = new THREE.Mesh(new THREE.TubeGeometry(...), bluedMat); mainspring.position.set(barrelPos.x,0.5,barrelPos.y); register(mainspring,'mainspring', new THREE.Vector3(-0.5,1.5,0), 7);
```
Arbor:
```
const arbor = new THREE.Mesh(new THREE.CylinderGeometry(0.22,0.22,2.6,16), steelMat); arbor.position.set(barrelPos.x,1.3,barrelPos.y); register(arbor,'arbor', new THREE.Vector3(-0.5,1.2,0), 8);
```
Center wheel:
```
const centerWheel = makeGearMesh('center_wheel',80,4.0,0.1,0.25,steelMat,{centralHole:0.3,lightening:5,holeOrbit:2.2,holeRadius:0.9});
centerWheel.position.set(0,1.1,0); userData...
register(centerWheel,'center_wheel', new THREE.Vector3(0,1.2,0), 8);
```
Center pinion:
```
const centerPinion = makeGearMesh('center_pinion',12,0.6,0.1,0.4,steelMat,{centralHole:0.08});
centerPinion.position.set(0,0.5,0); userData {teeth:80? Wait pinion data? The wheel data on center wheel includes pinion. Pinion itself maybe userData {teeth:12,...}. Not required. phase centerPinionPhase.
register(centerPinion,'center_pinion', new THREE.Vector3(0,1.8,0), 10);
```
Need pinion same axis. Good.
Third wheel at y=1.7, pinion y=1.1. Fourth wheel y=2.3, pinion y=1.7. Escape wheel y=2.9, pinion y=2.3.
Need userData on wheels exactly. For center wheel: `{teeth:80,pinion:12,radius:4.0,pinionRadius:0.6,phase:...}`. Extra phase okay. For third `{teeth:75,pinion:10,radius:3.75,pinionRadius:0.5}`. Fourth `{80,10,4.0,0.5}`. Escape `{15,8,0.75,0.4}`. Barrel `{72,0,3.6,0}`.
Need state uses `barrel.userData.teeth`, etc. Good.

Need escape wheel maybe special shape. Use gearShape 15. Add 3 holes. Material steel. Position y=2.9. Phase maybe 0. Register.

Need pinions names: center_pinion, third_pinion, fourth_pinion, escape_pinion. Requirement "their pinions" maybe names. Good.

Need balance group. Create:
```
const balance = new THREE.Group();
const rim = new THREE.Mesh(new THREE.TorusGeometry(2.0,0.16,12,64), steelMat); rim.rotation.x=Math.PI/2; balance.add(rim);
for i 0..2: spoke = new THREE.Mesh(new THREE.BoxGeometry(3.8,0.12,0.16), steelMat); spoke.rotation.y = i*Math.PI/3? Wait box length along x, rotate y. Add.
for i 0..7: screw = new THREE.Mesh(new THREE.CylinderGeometry(0.12,0.12,0.18,8), goldMat); screw.position.set(cos*2.0,0.12,sin*2.0); balance.add(screw);
balance.position.set(balancePos.x,3.3,balancePos.y);
register(balance,'balance_wheel', new THREE.Vector3(1,1.2,-0.5), 10);
```
Need group children names unique? Set names. Not in parts. Fine.
Hairspring mesh at balance pos y=3.5. Register. Need update function uses hairspring.userData. Good.
Stud: small cylinder at (balancePos.x+2.0,3.55,balancePos.y). Register.
Balance cock: bridge shape at balance pos y=4.2. Need shape size 3.5x7.5. Add hole at center? Use roundedRect. Add central hole .4. Position. Register. Add jewel on top? Already jewel_8. Add screw.
Pallet fork: create shape. Position palletPos y=2.9. Register. Add stones.
Need pallet fork rotation. Good.

Need motion works:
cannon pinion: gear 10 teeth radius .5 module .1 depth .5 at center y=2.6. Register. But center wheel at y=1.1, cannon above. It rotates center. Add.
minute wheel: gear 30 teeth radius 1.5 at (2.0,0) y=2.6. Register. It may overlap center wheel? y different. Good. Rotate -center*? Use `-s.center * 2.0` maybe. Need 12:1? Minute wheel and hour wheel. Hour wheel ring at center y=2.9. Create gear 48 teeth radius 2.4 with central hole 1.2? But if central hole 1.2, it's a ring. Position center y=2.9. Register. Rotate hour. It may overlap cannon pinion? y different. Good.
Need minute wheel at (2.0,0) radius 1.5, hour wheel outer radius 2.4 at center. They overlap in x-z but different y? minute y=2.6, hour y=2.9, thickness .2, no. Fine.
Need cannon pinion at center y=2.6, minute wheel at (2.0,0) distance 2.0 = .5+1.5, meshes. Good. Hour wheel at center y=2.9, minute wheel y=2.6 not same plane, but visually. Fine.
Need hands:
- hour hand at center y=3.2? But hour wheel y=2.9. Minute hand y=3.5. Second at fourth y=3.5.
Create hand shape. Need extruded thin. Use Shape with pointer. Helper `makeHand(length,width)`: shape from (-0.2,-width/2) to (length,0) etc. Extrude depth .08. Geometry centered? For hand, we want pivot at origin, not centered. Our extrudeCentered centers y but shape coordinates pivot at 0. Good. Position at axis. Rotation y. Add counterweight maybe. Use bluedMat. Register. Names minute_hand, hour_hand, second_hand. Need second hand at fourth pos. Good.
Need hand rotation direct. For second hand length 4.5, at fourth (4.25,4.5). It may extend. Good.

Need crown/stem/setting lever/click/ratchet:
- ratchet wheel at barrel pos y=1.8, gear 40 radius 2.0. Register. Rotate barrel? Set `ratchet.rotation.y = s.barrel` maybe.
- click: shape small at (-1.8,0) y=1.9. Register.
- crown: cylinder radius 1.1 height 1.4, rotate z π/2, position (19,1.0,0). Add ridges? Could add torus? Simple. Register.
- stem: cylinder radius .25 height 8, rotate z π/2, position (15,1.0,0). Register.
- setting lever: shape at (14,1.0,1.8). Register.
Need crown at x=19 outside plate. Good.

Need bridges:
- barrel_bridge at (-4.2,2.1,0), shape 7x5.5. Add central hole .5. Maybe add two holes. Register.
- train_bridge at (2.0,3.7,2.5), shape 9x3.0. Add holes. Register.
- balance_cock at balance pos y=4.2, shape 3.2x7.0. Register.
- pallet_bridge at pallet pos y=3.8, shape 3.0x2.0. Register.
Need engraving child on barrel_bridge. Add text plane. But barrel_bridge geometry local shape. Add child plane at y=0.45? depth .5 => top .25. Use y=0.27. Plane width 5.5. It will be at bridge center. Good.
Need Geneva stripes material. Good.

Need main plate. CylinderGeometry radius 18 height 1.0. Position y=-0.5. Material plateMat. Register. Add rim torus at y=0.05 radius 17.8 tube .18 gold. Register maybe plate_rim. Need main plate name. Good.
Need maybe a circular recess under wheels? Not necessary.

Need screws. Create function:
```
function makeScrew(name:string, pos:THREE.Vector3): THREE.Group {
 const g = new THREE.Group();
 const head = new THREE.Mesh(new THREE.CylinderGeometry(0.34,0.34,0.16,20), bluedMat); head.position.y=0.08; g.add(head);
 const slot = new THREE.Mesh(new THREE.BoxGeometry(0.55,0.035,0.08), blackMat); slot.position.y=0.17; g.add(slot);
 g.position.copy(pos); register(g,name,new THREE.Vector3(pos.x,2.5,pos.z),12);
 return g;
}
```
Need screw shaft? Add cylinder below. But group. Fine.
Need names unique. Use positions.

Need jewels. Function:
```
const jewelPositions = [...];
jewelPositions.forEach((p,i)=>{ const j=new THREE.Mesh(new THREE.CylinderGeometry(0.26,0.26,0.16,20), rubyMat); j.position.copy(p); register(j,`jewel_${i+1}`, new THREE.Vector3(p.x,2.5,p.z), 10); const chaton=new THREE.Mesh(new THREE.TorusGeometry(0.36,0.07,8,24), goldMat); chaton.rotation.x=Math.PI/2; chaton.position.copy(p).add(new THREE.Vector3(0,-0.08,0)); register(chaton,`chaton_${i+1}`,...); });
```
Need jewel cylinder axis y. Good. Torus rotated x π/2. Good.
Need 17 positions. Ensure y values. Some may be inside bridges. Fine.

Need labels. `const labelData: {el:HTMLDivElement; obj:THREE.Object3D; offset:THREE.Vector3}[] = []; function addLabel(obj, text, offset=...)`.
Need label near main part. Use `obj.getWorldPosition(v)`. For group balance, position. For wheel. Add offset y maybe 1.0. But if object is at y, label above. Use world position + (0,1.2,0). For labels, maybe offset in screen? Simpler.
CSS:
```
const style = document.createElement('style');
style.textContent = `.watch-label{position:absolute;...}`;
document.head.appendChild(style);
```
Page has no other HTML, but style okay. Or set inline styles. Use inline to avoid. Create div, style.cssText. Append body. pointer-events none. color #f5e6c8, font 11px monospace, text-shadow. background rgba(0,0,0,.35), padding 2px 5px, border-radius 3px, white-space nowrap, transform. Good.
Need update labels:
```
const v = new THREE.Vector3();
for (const l of labelData) {
 l.obj.getWorldPosition(v); v.y += l.offsetY; v.project(camera);
 const x=(v.x*0.5+0.5)*innerWidth; const y=(-v.y*0.5+0.5)*innerHeight;
 if (v.z>1 || v.z<-1) l.el.style.display='none'; else { display='block'; transform=`translate(-50%,-50%) translate(${x}px,${y}px)`; }
}
```
Need label element position absolute left 0 top 0. Good.

Need updateVisuals function. Need references to objects. Define variables. Use `const wheelData = ...` maybe.

```
function updateVisuals() {
 const s = computeState();
 barrelWheel.rotation.y = s.barrel + barrelPhase;
 ...
 balance.rotation.y = s.balance;
 updateHairspring(s.balance);
 ...
}
```
Need computeState uses data. But `state()` method returns. Could define `function computeState(t:number)` outside. `state()` returns computeState(t). `updateVisuals` calls computeState(t). Good.

Need `updateHairspring(balanceAngle)` uses hairspring geometry. Need store base arrays maybe. In userData:
```
hairspring.userData.hair = { segments, turns, r0, r1, width, baseAngles: Float32Array, baseRadii: Float32Array };
```
But userData any. Update:
```
const pos = geom.getAttribute('position') as THREE.BufferAttribute;
const arr = pos.array as Float32Array;
for i... {
 const f = i/segments;
 const a = baseAngles[i] + balanceAngle * 0.08 * (1-f);
 const r = baseRadii[i] + balanceAngle * 0.12 * (1-f);
 for side 0,1:
  const rr = r + (side===0?-width/2:width/2);
  const idx=(i*2+side)*3;
  arr[idx]=Math.cos(a)*rr; arr[idx+1]=0; arr[idx+2]=Math.sin(a)*rr;
}
pos.needsUpdate=true;
```
Need baseAngles length segments+1. Good. Geometry positions initial. Need set index. For each segment i 0..segments-1, vertices 2i,2i+1,2i+2,2i+3. Indices two triangles. Winding maybe. Material DoubleSide. Good.
Need `geometry.computeBoundingSphere()` maybe after update? Not necessary but for culling. Set `frustumCulled=false` on hairspring. Good.

Need explode animation. `let explodeCurrent=0, explodeTarget=0;` `function applyExplode(f){ for (const p of parts){ const home=p.userData.home as THREE.Vector3; const dir=p.userData.explodeDir as THREE.Vector3; const dist=p.userData.explodeDistance as number; p.position.copy(home).addScaledVector(dir, f*dist); } }` Need if part is child? All top-level. Good.
`function setExplodeImmediate(f){ explodeCurrent=f; explodeTarget=f; applyExplode(f); }`
`function animateExplode(target){ explodeTarget=target; }`
In loop:
```
if (Math.abs(explodeCurrent-explodeTarget)>0.0001) {
 const dir = Math.sign(explodeTarget-explodeCurrent);
 explodeCurrent += dir * Math.min(Math.abs(explodeTarget-explodeCurrent), dt*1.8);
 applyExplode(explodeCurrent);
}
```
Need if paused? Explode animation should still run even paused? Requirement paused render loop must not call step; keeps rendering. E/button animate. So explode animation independent of paused. Good.
Need E key toggles target between 0 and 1. Button. `window.addEventListener('keydown', (e)=>{ if(e.key==='e'||e.key==='E'){ explodeTarget = explodeTarget > 0.5 ? 0 : 1; } });`
Button: create DOM button. Requirement "and a button". Add button with text "Explode (E)". Style. On click toggle. Need button pointer events. Append body. It is HTML but allowed? Page has no other HTML, but we create. Fine.
Need maybe pause button? Not required. Could add only explode. Maybe add pause? Not required. Avoid.

Need `watch.explode(f)` immediate. `watch.reset()` t=0 update. `watch.step(dt)` t+=dt update. `watch.state()` compute. `watch.paused` boolean. `watch.parts`. Need `window.__watch = watch`. Need maybe `window.__watch` type any.

Need first frame ready. In loop after render. Need if `renderer.setAnimationLoop` callback time. Use `const clock = new THREE.Clock();`. `const dt = Math.min(clock.getDelta(), 1/30);` But first delta maybe 0. Good.
Need if not paused `watch.step(dt)`. But watch.step updates visuals. If paused, no step. If explode animation, apply. Need controls update. Render. Ready.
Need `renderer.setAnimationLoop(render);` function. Good.

Need resize. `function onResize(){ camera.aspect=innerWidth/innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth,innerHeight); }`. Add listener.

Need maybe `window.addEventListener('resize', onResize);`.

Need strict types. Potential issues:
- `THREE.MeshPhysicalMaterial` parameters `transmission` etc okay.
- `RoomEnvironment` import path.
- `PMREMGenerator.fromScene` returns WebGLRenderTarget.
- `scene.environment = envRT.texture;` okay.
- `renderer.outputColorSpace` exists.
- `THREE.SRGBColorSpace`.
- `CanvasRenderingContext2D` type.
- `ctx.createLinearGradient`.
- `shape.absarc` etc.
- `geometry.setAttribute('position', new THREE.BufferAttribute(...))`.
- `geometry.setIndex(indices)` accepts number[].
- `mesh.userData` any.
- `parts` type.
- `watch` object methods with `this`? Use closure. Type inference.
- `window as any`.
- `document.body.appendChild`.
- `renderer.domElement` HTMLCanvasElement.
- `controls` import.
- `SpotLight` target add.
- `key.shadow.camera` is OrthographicCamera? DirectionalLight shadow camera type. `key.shadow.camera.left` okay. Need `key.shadow.camera.top` etc. `key.shadow.mapSize.set`.
- `renderer.shadowMap.type = THREE.PCFSoftShadowMap`.
- `MeshPhysicalMaterial` `envMapIntensity`.
- `TorusGeometry` args.
- `CylinderGeometry` args.
- `BoxGeometry`.
- `ExtrudeGeometry` options `bevelSegments`, `curveSegments`.
- `Shape` holes.
- `Path.absarc`.
- `Vector2` y as z.
- `Math.sign`.
- `HTMLButtonElement`.
- `style.cssText`.
- `labelData` type.

Need ensure no duplicate names. Let's list parts:
1 mainspring_barrel
2 mainspring
3 arbor
4 center_wheel
5 center_pinion
6 third_wheel
7 third_pinion
8 fourth_wheel
9 fourth_pinion
10 escape_wheel
11 escape_pinion
12 pallet_fork
13 balance_wheel
14 hairspring
15 balance_cock
16 stud
17 crown
18 stem
19 setting_lever
20 click
21 ratchet_wheel
22 cannon_pinion
23 minute_wheel
24 hour_wheel
25 minute_hand
26 hour_hand
27 second_hand
28 main_plate
29 plate_rim
30 barrel_bridge
31 train_bridge
32 pallet_bridge
33-40 screw_1..8
41-57 jewel_1..17
58-74 chaton_1..17
Plus maybe balance cock etc. >40. Good.
Need "the main plate and the bridges" yes.
Need "screws" yes.
Need "17 jewels named jewel_1 ... jewel_17" yes.
Need unique non-empty names. All.

Need maybe `mainspring_barrel` is ring gear with central hole. Good.
Need "arbor" at barrel. Good.
Need "crown, stem, setting_lever, click, ratchet_wheel" yes.
Need "cannon_pinion, hour_wheel, minute_wheel" yes.
Need "balance_cock, stud" yes.
Need "pallet_fork" yes.
Need "hairspring" yes.
Need "mainspring" yes.

Need labels near each main part. Add for mainspring_barrel, center_wheel, third_wheel, fourth_wheel, escape_wheel, pallet_fork, balance_wheel, balance_cock, crown. Maybe barrel_bridge. Good.

Need "engraved text on bridge". Add child plane. Need text "UNITAS 6497 17 JEWELS SWISS MADE". Good.

Need "perlage on main plate", "Geneva stripes on bridges", "polished bevels", "heat-blued screws", "steel wheels and pinions polished", "golden chatons", "translucent red jewels", "blued hairspring", "balance wheel with screws". Good.

Need "environment map so not black". Good.

Need "soft shadows". Good.

Need "dark background". Good.

Need "shallow depth of field welcome" skip.

Need "camera frames movement from above and in front, close enough". Good.

Need "orbit controls". Good.

Need "text label near each main part". Good.

Need "No external assets". Good.

Potential issue: RoomEnvironment uses MeshStandardMaterial and lights, no external. Good.

Potential issue: `PMREMGenerator.fromScene` with RoomEnvironment may need `renderer` in constructor? Let's verify Three.js version. In r152 RoomEnvironment constructor no args. In r160? I recall:
```
class RoomEnvironment extends Scene {
 constructor() {
  super();
  const geometry = new BoxGeometry();
  geometry.deleteAttribute('uv');
  const roomMaterial = new MeshStandardMaterial({ side: BackSide });
...
```
No args. Good.

Potential issue: `renderer.useLegacyLights` not used. Fine.

Potential issue: `MeshPhysicalMaterial` transmission with `transparent: true` and opacity. Fine.

Potential issue: gear shape holes with central hole and lightening holes. Need ensure holes don't overlap. For center wheel radius 4, central .3, lightening orbit 2.2 radius .9 -> inner 1.3 > .3, outer 3.1 < root ~3.965. Good. Third radius 3.75, orbit 2.0 radius .8 -> outer 2.8 < root 3.715. Fourth same. Escape radius .75, central .12, lightening orbit .38 radius .1 -> outer .48 < root .715, inner .28 > .12. Good. Barrel central 2.7, root 3.565. Good.
Need `gearShape` central hole if >0. For barrel, central hole 2.7. Good.
Need hour wheel central hole 1.2, radius 2.4, root 2.365. Ring thickness 1.165. Good.
Need minute wheel maybe central .2, lightening 3 orbit .8 radius .35. Good.

Need `makeGearMesh` options interface. Define:
```
interface GearOptions { centralHole?: number; lightening?: number; holeOrbit?: number; holeRadius?: number; }
```
Need material type `THREE.Material`. Good.

Need `makeGearMesh` set `mesh.userData`? Caller sets. Good.

Need create gear geometry with bevel? For small gears, bevel .03. `extrudeCentered(shape, depth, 0.04)`. For wheels, bevel .05. Good.

Need `extrudeCentered` with bevel and central holes. Bevel on holes too. Fine.

Need `makeGearMesh` maybe `geometry.computeVertexNormals()` after rotate? ExtrudeGeometry has normals. After rotate, normals rotate. `geo.rotateX` updates normals? BufferGeometry rotateX applies matrix to normals. Good. `translate` no. Fine.

Need `roundedRectShape` holes. For bridge shape, add holes. Need shape local y. For holes at relative positions. Use `addCircleHole(shape, x, y, r)`. Good.

Need `makeBridge` helper:
```
function makeBridge(name, w,d, pos, y, holes: {x:number,y:number,r:number}[], mat=bridgeMat): THREE.Mesh {
 const shape = roundedRectShape(w,d,Math.min(w,d)*0.25);
 for (const h of holes) addCircleHole(shape,h.x,h.y,h.r);
 const geo = extrudeCentered(shape,0.5,0.08);
 const mesh = new THREE.Mesh(geo, mat);
 mesh.position.set(pos.x,y,pos.y);
 mesh.castShadow=mesh.receiveShadow=true;
 register(mesh,name,new THREE.Vector3(pos.x,2.5,pos.y), 12);
 return mesh;
}
```
Need holes coordinates local. For barrel bridge center at barrel, hole at 0,0. For train bridge center (2,2.5), holes relative to third/fourth/escape? Could add. Not necessary. Use holes for screws maybe. But if holes, visible. Add central hole .4. Good.
Need balance cock shape maybe with hole at 0,0. Add.
Need pallet bridge.

Need engraving child. `const textTex = makeTextTexture(...); const textMat = new THREE.MeshBasicMaterial({map:textTex, transparent:true, depthWrite:false, side:THREE.DoubleSide}); const textMesh = new THREE.Mesh(new THREE.PlaneGeometry(5.5,0.7), textMat); textMesh.rotation.x = -Math.PI/2; textMesh.position.set(0,0.27,0); barrelBridge.add(textMesh);` But barrelBridge geometry centered at y=0, depth .5, top .25. Good. Need text plane local. However bridge shape local y maps -z; plane text orientation. Fine. Need textMesh.name = 'engraving'. Not in parts. Good.

Need main plate texture. CylinderGeometry UV top cap maybe uses x,z. Perlage repeat. Good. Add `plateMat` map. Need `plateMat` map repeat. Good.

Need create hands. Helper:
```
function makeHand(name:string, length:number, width:number, y:number, pos:THREE.Vector2): THREE.Mesh {
 const shape = new THREE.Shape();
 shape.moveTo(-0.4, -width/2);
 shape.lineTo(length*0.75, -width*0.35);
 shape.lineTo(length, 0);
 shape.lineTo(length*0.75, width*0.35);
 shape.lineTo(-0.4, width/2);
 shape.closePath();
 const geo = extrudeCentered(shape, 0.08, 0.02);
 const mesh = new THREE.Mesh(geo, bluedMat);
 mesh.position.set(pos.x,y,pos.y);
 register(mesh,name,new THREE.Vector3(pos.x,2.5,pos.y), 14);
 return mesh;
}
```
Need shape local y maps -z; hand extends +x. Good.
Second hand maybe thin. Hour/minute. Register. Need hands rotate. Good.

Need create crown. `const crown = new THREE.Mesh(new THREE.CylinderGeometry(1.1,1.1,1.4,24), goldMat); crown.rotation.z=Math.PI/2; crown.position.set(19,1.0,0);` Cylinder axis y; rotate z 90 -> axis x. Good. Add ridges? Could add torus around? Not necessary. Register.
Stem: cylinder radius .22 height 8, rotate z π/2, position (15,1.0,0). Register.
Setting lever: shape at (14,1.0,1.8). Use rounded rect or custom. Register.
Click: shape at (-1.8,1.9,0). Use small extruded shape. Register.
Ratchet: gear 40 radius 2.0 at barrel y=1.8. Register. Need ratchet wheel teeth. Good.

Need mainspring arbor maybe cylinder at barrel y=1.3 height 2.6. It may intersect ratchet. Fine.

Need `mainspring` TubeGeometry. Need curve points. `new THREE.CatmullRomCurve3(points, false, 'catmullrom', 0.5)`. TubeGeometry(curve, 240, 0.055, 6, false). Material blued. Position. Register. Good.

Need `hairspring` custom. Need create geometry. Let's write carefully:
```
function createHairspring(): THREE.Mesh {
 const segments=260, turns=5, r0=0.22, r1=2.0, width=0.055;
 const positions = new Float32Array((segments+1)*2*3);
 const indices: number[] = [];
 for (let i=0;i<segments;i++){
  const a=i*2, b=i*2+1, c=(i+1)*2, d=(i+1)*2+1;
  indices.push(a,c,b, b,c,d);
 }
 const geo = new THREE.BufferGeometry();
 geo.setAttribute('position', new THREE.BufferAttribute(positions,3));
 geo.setIndex(indices);
 const normals = new Float32Array(positions.length);
 for (let i=1;i<normals.length;i+=3){ normals[i]=1; }
 geo.setAttribute('normal', new THREE.BufferAttribute(normals,3));
 const mesh = new THREE.Mesh(geo, bluedMat);
 mesh.userData.hair = {segments,turns,r0,r1,width, baseAngles:new Float32Array(segments+1), baseRadii:new Float32Array(segments+1)};
 const data=mesh.userData.hair;
 for (let i=0;i<=segments;i++){ const f=i/segments; data.baseAngles[i]=f*turns*Math.PI*2; data.baseRadii[i]=r0+(r1-r0)*f; }
 updateHairspringGeometry(mesh,0);
 return mesh;
}
```
Need update function uses `mesh.userData.hair`. Type any. Good.
`updateHairspringGeometry`:
```
function updateHairspringGeometry(mesh: THREE.Mesh, balance: number) {
 const data = mesh.userData.hair as {segments:number; ...};
 const attr = mesh.geometry.getAttribute('position') as THREE.BufferAttribute;
 const arr = attr.array as Float32Array;
 for (let i=0;i<=data.segments;i++){
  const f=i/data.segments;
  const a=data.baseAngles[i] + balance*0.06*(1-f);
  const r=data.baseRadii[i] + balance*0.12*(1-f);
  for (let s=0;s<2;s++){
   const rr = r + (s===0?-data.width/2:data.width/2);
   const idx=(i*2+s)*3;
   arr[idx]=Math.cos(a)*rr;
   arr[idx+1]=0;
   arr[idx+2]=Math.sin(a)*rr;
  }
 }
 attr.needsUpdate=true;
}
```
Need if balance large, r could negative? balance amplitude 3.77, factor .12 => .45, r0 .22 -> negative inner. Use factor .04 maybe. Balance 3.77*.04=.15, r0 .22 -> .07 positive. Use .05. Good. `balance*0.05*(1-f)`. Outer fixed. Good.
Need hairspring mesh position at balance center y=3.5. Register. `frustumCulled=false`.

Need balance group. Use `new THREE.Group()`. Add children. Need register group. But `register` sets `obj.userData.home = obj.position.clone()`. For group position set before. Good. Children positions local. Good.
Need balance rotation y. Group rotates. Good.
Need balance wheel with screws. Add 8 screws. Names. Good.

Need pallet fork shape. Use `extrudeCentered`. Add stones as children. Need group? If Mesh with children, rotation works. `palletFork` Mesh. Add red boxes. Position. Register. Good.
Need pallet fork shape local coordinates. Use shape with points. Extrude depth .18. Add stones at local positions. But child positions local; after mesh rotation, stones rotate. Good. Need stones at ends. Use BoxGeometry(.18,.12,.3) maybe. Position (±0.7,0.1,0.8)? Local y maps -z. Fine. Add.

Need `palletFork.rotation.y = s.pallet`. Good.

Need `escapeWheel` phase. Good.

Need `ratchetWheel.rotation.y = s.barrel` maybe. But ratchet wheel is on arbor, not barrel. Could set 0. But requirement rotate every wheel? "Rotate every wheel, pinion, the fork, the balance and the hands with the angles from state()" Ratchet wheel is a wheel; should rotate with barrel? It says every wheel. Set ratchet.rotation.y = s.barrel. Click static. Good.
Need cannon pinion, minute wheel, hour wheel rotate. Set.
Need mainspring? It could rotate with barrel? Mainspring is inside barrel, one end attached to arbor, one to barrel. It should breathe/unwind. Could rotate with barrel? Set mainspring.rotation.y = s.barrel * 0.5? But mainspring is a mesh at barrel axis. If rotate, spiral rotates. Fine. Requirement rotate every wheel, not mainspring. Could set mainspring.rotation.y = s.barrel. But mainspring geometry centered at barrel axis. Good.
Need arbor static? Arbor is fixed in real. Don't rotate. Fine.
Need balance cock static. Bridges static. Screws static. Jewels static. Hands rotate. Good.

Need `state()` exact. Use data from wheel userData. But if userData has phase extra, okay.
```
function computeState(time:number) {
 const k = Math.floor(5*time);
 const tau = k/5;
 const fourth = 2*Math.PI*tau/60;
 const center = 2*Math.PI*tau/3600;
 const barrel = -center * (centerWheel.userData.pinion as number) / (barrelWheel.userData.teeth as number);
 const third = -fourth * (fourthWheel.userData.pinion as number) / (thirdWheel.userData.teeth as number);
 const escape = -k * 2*Math.PI/30;
 return { t:time, balance:..., pallet:..., escape, fourth, third, center, barrel, second:fourth, minute:center, hour:center/12 };
}
```
Need `centerWheel` defined before computeState? Function hoisted but variables const defined later. computeState called after all created. Fine. But `state()` method in watch object defined after. Good.
Need `barrel` formula uses center.pinion / barrel.teeth. Good.
Need `third` formula uses fourth.pinion / third.teeth. Good.
Need `escape` formula exact. Good.
Need `pallet` k even. `k % 2 === 0`. For negative t? t starts 0, step positive. If external negative? floor negative, modulo works. Fine.
Need angles not wrapped. Good.

Need updateVisuals uses `s`. Need `barrelWheel.rotation.y = s.barrel + barrelPhase;` etc. For pinions. Need `centerPinion.rotation.y = s.center + centerPinionPhase;` etc. Need `escapeWheel.rotation.y = s.escape + escapePhase` (0). Need `palletFork.rotation.y = s.pallet`. Need `balance.rotation.y = s.balance`. Need `hairspring` update. Need hands. Need `cannonPinion.rotation.y = s.center`; `minuteWheel.rotation.y = -s.center * 2.0`; `hourWheel.rotation.y = s.hour`; `ratchetWheel.rotation.y = s.barrel`; `mainspring.rotation.y = s.barrel * 0.5` maybe. Need `secondHand.rotation.y = s.second`; `minuteHand.rotation.y = s.minute`; `hourHand.rotation.y = s.hour`.
Need maybe `centerWheel` and `centerPinion` phases. Good.

Need label update uses object world positions. For hairspring etc. Fine.

Need `applyExplode` after updateVisuals? If explode moves parts, rotations unaffected. Good.
Need `reset()` should also reset explode? Requirement reset sets time t=0 and every angle to 0. It doesn't say explode. Could leave explode. But "every angle to 0" includes wheel rotations. updateVisuals sets angles from state 0 plus phases. Phases nonzero, so not every angle 0. Hmm. They might inspect state angles, not mesh rotations. But "sets time t to 0 and every angle to 0." Our mesh rotations include phase offsets, not zero. Could be an issue. Maybe don't use phase offsets? But teeth meshing. Alternatively store phase but reset should set? The state angles are 0. Mesh rotations with phase not 0. The requirement likely refers simulated angles. But to be safe, maybe avoid phase offsets? Then at t=0 all rotations 0. But teeth may not mesh perfectly. The prompt emphasizes teeth mesh. Which is more important? They may test state() only. But visual. Could set phase offsets and on reset set t=0; updateVisuals sets phase. "every angle to 0" could be interpreted state. Hmm.

Could incorporate phase into geometry orientation instead of rotation? Rotate geometry at creation by phase, then mesh rotation = state angle. Then at t=0 mesh rotation 0. But geometry rotated phase. That satisfies reset angles 0 and teeth mesh. Great! Instead of adding phase to rotation, apply phase to geometry: `geo.rotateY(phase)`? But our gear geometry after rotateX. We can rotate geometry around Y by phase. Then mesh rotation = state angle. At t=0, mesh rotation 0. Teeth orientation includes phase. Perfect. Need for each gear mesh, after geometry creation, `geo.rotateY(phase)`. But `makeGearMesh` doesn't know phase. We can pass phase option and rotate geometry. Or after creation `mesh.geometry.rotateY(phase)`. But geometry shared? Each unique. Good. Then userData.phase not needed for rotation. For pinions too. At t=0 all mesh rotations 0. Great. Need ensure phase rotation around Y after geometry centered. Yes. `geometry.rotateY(phase)` rotates shape in x-z plane. Good. Then updateVisuals sets rotation.y = s.angle (no phase). This is better. Need adjust. For barrel wheel phase etc. For center pinion. For third etc. For escape wheel phase 0. For ratchet maybe 0. Good.
Need `makeGearMesh` can accept `phase` and rotate geometry. Or after creation. We'll do after creation:
```
centerWheel.geometry.rotateY(centerWheelPhase);
```
But geometry is BufferGeometry. `rotateY` exists. Good. Need if geometry used by mesh only. Fine.
Need userData.phase not necessary. Could omit. But maybe store. Fine.
Need `reset` sets t=0 updateVisuals -> rotations 0. Good. Hairspring update with balance 0. Good. Explode not reset. Fine.

Need initial state at t=0. `updateVisuals()` called before loop? Yes after creation. Good.

Need first frame. Good.

Potential issue: Gear geometry rotation phase after `geometry.rotateX` and translate. `rotateY` rotates around origin. Good.

Need lineAngle phases. For wheel and pinion. At t=0, wheel rotation 0, pinion rotation 0, geometry phases align. As they rotate with state, alignment maintained? Let's verify with geometry phase. Wheel A geometry phase α_A = -lineAngle. Pinion B geometry phase α_B = -(lineAngle+π) - π/N_B. At t=0, tooth A at world lineAngle, gap B at lineAngle+π. As A rotates by θ_A (mesh rotation y = s.angle), world tooth angle = lineAngle - θ_A (since rotation y positive decreases world angle). B gap angle = (lineAngle+π) - θ_B. For meshing, need A tooth angle = B gap angle + π? Wait B gap direction from B to A is lineAngle+π. At pitch point, A tooth at lineAngle, B gap at lineAngle+π. They are opposite directions from each center, same line. As they rotate, A tooth angle = lineAngle - θ_A. B gap angle = lineAngle+π - θ_B. For them to remain opposite, need (lineAngle - θ_A) = (lineAngle+π - θ_B) - π = lineAngle - θ_B => θ_A = θ_B. But external gears rotate opposite, so θ_B = -θ_A * N_A/n_B. That would not maintain? Wait I used gap angle from B to A. The contact point is along line from A to B for A, and from B to A for B. A tooth at angle lineAngle (from A to B). B gap at angle lineAngle+π (from B to A). As A rotates by θ_A, its tooth moves to lineAngle - θ_A. B gap moves to lineAngle+π - θ_B. For contact, A tooth should align with B gap along same line: A tooth angle = lineAngle (mod) and B gap angle = lineAngle+π. But if both rotate, the line of centers fixed. The tooth that contacts changes. For continuous meshing, the angular positions at pitch point satisfy relation. At any time, there is a tooth of A at lineAngle - θ_A mod 2π/N_A, and a gap of B at lineAngle+π - θ_B mod 2π/n_B. Need these sets align: lineAngle - θ_A ≡ lineAngle + π - θ_B + π/n_B? Hmm.

Actually for external gears, if A rotates θ, B rotates -θ*N_A/n_B. The tooth pattern at line of centers: A tooth phase at line = -θ_A mod 2π/N_A. B gap phase at line = π - θ_B + π/n_B? Need equality modulo. Substitute θ_B = -θ_A*N_A/n_B. Then B gap phase = π + θ_A*N_A/n_B + π/n_B. A tooth phase = -θ_A. Mod 2π/N_A. Since 2π/N_A * n_B? Not generally equal. But the contact is not a fixed tooth; the pattern repeats. The condition for no interference is that at the pitch point, a tooth of A and gap of B coincide at all times. This requires the angular velocities ratio and initial phases. The phase equation: A tooth at line angle = lineAngle - θ_A (mod 2π/N_A). B gap at line angle = lineAngle+π - θ_B + π/n_B (mod 2π/n_B). Set equal modulo? They are different moduli. But at the pitch point, the tooth of A and gap of B are at the same physical angle (lineAngle for A, lineAngle+π for B are opposite directions but same line). The condition is that the angular positions measured from each center along the line are complementary. At t=0, A tooth at lineAngle, B gap at lineAngle+π. As they rotate, A tooth angle = lineAngle - θ_A. B gap angle = lineAngle+π - θ_B. For them to be opposite, need A tooth angle = B gap angle - π (mod 2π) => lineAngle - θ_A = lineAngle - θ_B => θ_A=θ_B. That suggests same direction, which is wrong. I'm mixing because B gap angle is measured from B, opposite direction. The physical line is same. If A tooth is at angle lineAngle from A, the point is A + r_A*(cos line, sin line). B gap at angle lineAngle+π from B is B + r_B*(cos(line+π),...) = B - r_B*(cos line,...). Since B = A + (r_A+r_B)*(cos line,...), this point = A + r_A*(cos line,...). Same point. Good. If A rotates θ_A, tooth point moves. B rotates θ_B, gap point moves. For them to remain same point, the tooth of A at lineAngle - θ_A and gap of B at lineAngle+π - θ_B must correspond to same physical point. The physical point from A is A + r_A*(cos(line-θ_A),...). From B is B + r_B*(cos(line+π-θ_B),...) = A + (r_A+r_B)u_line - r_B*u_{line-θ_B}? For equality, need u_{line-θ_A} = u_line? Not. Actually the contact point is not fixed; it moves along line? For gears, contact point is on line of centers at pitch point fixed. The tooth of A at pitch point must always be at lineAngle, not rotating away? But gears rotate, teeth pass through pitch point. At any instant, some tooth is at pitch point. The angular position of a tooth relative to A changes, but there is always a tooth at lineAngle if the pattern rotates. The condition is that the set of tooth angles includes lineAngle. For A, tooth angles = -θ_A + 2πk/N_A (world). Need lineAngle ≡ -θ_A mod 2π/N_A. For B, gap angles = lineAngle+π - θ_B + π/n_B + 2πm/n_B. Need lineAngle+π ≡ that mod 2π/n_B. These are independent; as θ_A changes, the tooth at lineAngle changes, but always exists because pattern rotates continuously? Wait a gear with teeth rotating: at any angle, there is a tooth at lineAngle only if lineAngle - (-θ_A) is multiple of 2π/N_A. That is not always true; teeth pass, but at a given instant there may be a gap at lineAngle. For meshing, at pitch point there must be a tooth of A and gap of B simultaneously. This imposes relation between θ_A and θ_B. The relation is θ_B = -θ_A*N_A/n_B + constant. The constant chosen so that at t=0 a tooth/gap align. As θ_A varies, does a tooth remain at lineAngle? No, the tooth at lineAngle changes, but the condition is not that a specific tooth stays; the pattern rotates, and at lineAngle the phase is -θ_A mod 2π/N_A. For B gap phase is ... The equality modulo different periods cannot hold for all θ unless the ratio makes periods align? Actually the physical condition is that the tooth of A at pitch point and gap of B at pitch point are the same point. The angular position of A tooth at pitch point is lineAngle (by definition if a tooth is there). The pattern has a tooth at lineAngle when -θ_A ≡ lineAngle mod 2π/N_A. This is not always true. But in a real gear, at the pitch point, there is not always a tooth exactly at the line; contact occurs along line of action, not fixed. Simplified. So phase alignment at t=0 is enough visually. As they rotate, teeth may not perfectly mesh continuously, but distance and opposite rotation. Fine.

Thus geometry phase okay.

Need maybe no phase for simplicity? But geometry phase good.

Need create `makeGearMesh` with phase? We'll rotate geometry after. For pinions. Good.

Need `register` for gear after geometry phase. Fine.

Need userData home. For gear mesh position set before register. Good.

Need `parts` array. `register` adds to scene. For groups with children, children already added to group. Good.

Need main plate and bridges. For bridge child engraving, register bridge after adding child? If register adds to scene, child moves. Fine. Add child before or after. Good.

Need label for balance_cock. Good.

Need `window.__watch` after watch object. Need `window.__scene` etc. Set after creation. Could set scene/camera/renderer early. Good.

Need `__ready` after first render. Good.

Need maybe `window.__watch.parts` array. Good.

Need test compile mentally. Let's write code in full. Need be careful with TypeScript strict and unused variables? `noUnusedLocals` not necessarily. tsc --strict doesn't include noUnusedLocals. Fine.

Potential issue: `THREE.MeshPhysicalMaterial` `transmission` with `transparent` maybe. Fine.

Potential issue: `RoomEnvironment` type may not have `dispose`. We don't call.

Potential issue: `PMREMGenerator` `fromScene` second arg sigma. Good.

Potential issue: `renderer.setAnimationLoop` callback type `(time: number, frame?: XRFrame) => void`. We use no args. Fine.

Potential issue: `clock.getDelta()` after tab. min.

Potential issue: `document.body.style.overflow = 'hidden';` okay.

Potential issue: `window.innerWidth` global. In TS DOM lib. Good.

Potential issue: `HTMLDivElement` style. Good.

Potential issue: `labelData` offset. Good.

Potential issue: `const data = mesh.userData.hair as {...}` but `mesh.userData` any. Fine.

Potential issue: `geometry.getAttribute('position')` returns BufferAttribute | InterleavedBufferAttribute. Cast to BufferAttribute. `attr.array` type ArrayLike<number>. Cast Float32Array. Good.

Potential issue: `geometry.setIndex(indices)` with number[] okay.

Potential issue: `new THREE.BufferAttribute(normals,3)` normals Float32Array. Good.

Potential issue: `mesh.geometry` type BufferGeometry. `getAttribute` okay.

Potential issue: `THREE.TorusGeometry` args. Good.

Potential issue: `new THREE.CatmullRomCurve3(points, false, 'catmullrom', 0.5)` type. Good.

Potential issue: `TubeGeometry` args. Good.

Potential issue: `new THREE.CylinderGeometry(0.22,0.22,2.6,16)` good.

Potential issue: `new THREE.BoxGeometry(3.8,0.12,0.16)` good.

Potential issue: `spoke.rotation.y = ...` good.

Potential issue: `screw.position.set(Math.cos(a)*2.0, 0.12, Math.sin(a)*2.0)` good.

Potential issue: `balance.add` children. Good.

Potential issue: `register` expects Object3D. Group. Good.

Potential issue: `parts` const used in watch object. Good.

Potential issue: `watch` object method `explode(f: number)` sets immediate. Need `setExplodeImmediate` defined before watch? Function declarations hoisted. Good.

Potential issue: `applyExplode` uses parts. Good.

Potential issue: `updateVisuals` uses variables defined later? Function declaration hoisted, called after all. Good.

Potential issue: `computeState` uses `centerWheel` etc defined later. Called after. Good.

Potential issue: `watch` object references `computeState` function. Good.

Potential issue: `reset` sets t=0 and updateVisuals. Good.

Potential issue: `step(dt)` if dt NaN? Not required. Could guard. `if (!Number.isFinite(dt) || dt < 0) return;` But requirement any dt including large. Negative? Not. Add guard? If dt negative, t decreases. Fine. Use `t += dt; updateVisuals();`.

Potential issue: `state()` returns object with t. Good.

Potential issue: `paused` property. In loop `if (!watch.paused) watch.step(dt);` But `watch` const defined after loop? Need loop defined after watch. We'll set loop at end. Good.

Potential issue: `explodeTarget` toggled by E. Need `let explodeCurrent=0; let explodeTarget=0;` before event. Good.

Potential issue: Button click. Need create button after watch? It toggles. Good.

Potential issue: `window.addEventListener('keydown', ...)` with `e.key`. Good.

Potential issue: `renderer.setAnimationLoop(renderLoop);` at end. Good.

Potential issue: first frame ready. `let firstFrame = true;` in loop. Good.

Potential issue: labels update before render. Good.

Potential issue: `controls.update()` with damping. Good.

Potential issue: `camera.aspect` on resize. Good.

Potential issue: `renderer.setSize` on resize. Good.

Potential issue: `scene.environment` from PMREM. Good.

Potential issue: `renderer.toneMappingExposure`. Good.

Potential issue: shadows. Need set cast/receive on meshes. `makeGearMesh` sets. Bridges. Main plate receive. Screws. Jewels. Good.

Potential issue: DirectionalLight shadow camera bounds. Set left/right/top/bottom. Need `key.shadow.camera.near=1; far=60;`. Good.

Potential issue: `key.shadow.bias`. Good.

Potential issue: `rim.target` add. Good.

Potential issue: `scene.add(rim, rim.target)` works? `Scene.add(...objects)` yes. Good.

Potential issue: `HemisphereLight` intensity. Good.

Potential issue: `MeshPhysicalMaterial` `clearcoat` etc. Good.

Potential issue: `rubyMat` transmission with `transparent` and `opacity`. Good.

Potential issue: `goldMat` for chatons. Good.

Potential issue: `bluedMat` for screws/hands/hairspring. Good.

Potential issue: `blackMat` for slots. Good.

Potential issue: `plateMat` map. Good.

Potential issue: `bridgeMat` map. Good.

Potential issue: `steelMat` polished. Good.

Potential issue: `brassMat` for barrel. Good.

Potential issue: `mainspring` blued. Good.

Potential issue: `crown` gold. Good.

Potential issue: `ratchet` steel. Good.

Potential issue: `click` steel. Good.

Potential issue: `setting lever` steel. Good.

Potential issue: `stem` steel. Good.

Potential issue: `balance` steel with gold screws. Good.

Potential issue: `hairspring` blued. Good.

Potential issue: `jewels` red. Good.

Potential issue: `chatons` gold. Good.

Potential issue: `screws` blued with black slots. Good.

Potential issue: `engraving` text. Good.

Potential issue: `main plate` perlage. Good.

Potential issue: `bridges` Geneva. Good.

Potential issue: `bevels` on bridges. Good.

Potential issue: `wheels with spokes` via holes. Good.

Potential issue: `balance wheel with screws`. Good.

Potential issue: `hairspring attached to stud`. Stud at outer end. Good.

Potential issue: `pallet fork flips`. Good.

Potential issue: `escape wheel 15 teeth`. Good.

Potential issue: `17 jewels`. Good.

Potential issue: `at least 40 separate meshes`. We have many. Good.

Potential issue: `parts` array includes groups and meshes. Each unique name. Good.

Potential issue: `window.__watch.parts` array. Good.

Potential issue: `window.__ready` after first frame. Good.

Need maybe set `renderer.domElement.style.display='block'`. Good.

Need maybe `document.body.appendChild(renderer.domElement);` before labels. Good.

Need maybe `document.body.style.margin='0';` etc. Good.

Need maybe `document.body.style.background='#050505';`. Good.

Need maybe `document.body.style.overflow='hidden';`. Good.

Need maybe `renderer.domElement.style.position='fixed'; inset 0`. Good.

Need labels absolute. Good.

Need button style. Good.

Let's write code. Need ensure no syntax errors. We'll produce single ts code block.

Let's draft.

```
import * as THREE from 'three';
...
const renderer = ...
...
```

Need define `const parts: THREE.Object3D[] = [];` before register. `register` uses scene. Good.

Need `const labelData: { el: HTMLDivElement; obj: THREE.Object3D; offsetY: number }[] = [];`

Need `addLabel` function.

Need create materials after textures.

Need create geometry helpers before parts. Good.

Need create parts in order.

Let's write carefully.

Potential issue: `new THREE.PMREMGenerator(renderer); const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);` RoomEnvironment may be a Scene. Good.

Potential issue: `scene.environment = envRT.texture;` type Texture. Good.

Potential issue: `renderer.outputColorSpace = THREE.SRGBColorSpace;` in strict. Good.

Potential issue: `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` good.

Potential issue: `key.shadow.mapSize.set(2048, 2048);` mapSize is Vector2. Good.

Potential issue: `key.shadow.camera.left = -22;` etc. Good.

Potential issue: `rim.target.position.set(0, 0, 0);` good.

Potential issue: `scene.add(rim, rim.target);` good.

Potential issue: `const envScene = new RoomEnvironment();` no args. Good.

Potential issue: `pmrem.compileEquirectangularShader()` not needed. Could call? Not.

Potential issue: `pmrem.dispose()` after fromScene? If dispose, envRT still. But no need.

Potential issue: `const genevaTex = makeCanvasTexture(...)`; function uses `THREE.CanvasTexture`. Good.

Need `makeCanvasTexture` with `srgb` param default true. For engraving, srgb true. Good.

Need `texture.anisotropy = renderer.capabilities.getMaxAnisotropy();` Could set. Use 8. Fine.

Need `texture.wrapS = texture.wrapT = THREE.RepeatWrapping;` for engraving maybe clamp. For text, no repeat. Our helper sets repeat. For engraving, set wrap clamp? Could after. Not critical. Set `textTex.wrapS = textTex.wrapT = THREE.ClampToEdgeWrapping;`.

Need `genevaTex.repeat.set(2,2);` etc.

Need `perlageTex.repeat.set(3,3);`.

Need `plateMat` map. Good.

Need `makeGearMesh` options. Need `const shape = gearShape(...)`; `const geo = extrudeCentered(shape, depth, Math.min(0.06, module*0.5));` For small module .1, bevel .05. Good. `const mesh = new THREE.Mesh(geo, material);` set. Return.

Need `gearShape` with `lightening` holes. For `holeOrbit` default 0. If lightening>0 and holeOrbit=0, use radius*0.55. Good.
```
const orbit = holeOrbit || radius*0.55;
const hr = holeRadius || radius*0.18;
```
Need if holeRadius 0? Use `??`. Strict. `const orbit = holeOrbit ?? radius*0.55;`.
Need central hole. Good.

Need `addCircleHole` uses `shape.holes.push(path)`. Good.

Need `roundedRectShape`. Good.

Need `extrudeCentered` options. `bevelEnabled: bevel > 0`. `bevelSize: bevel`, `bevelThickness: bevel`. `curveSegments: 24`. Good. After rotate, translate. `geo.computeVertexNormals()` maybe. Good.

Need `makeBridge` uses `register`. But `register` defined before? Function declarations hoisted. `register` function declaration. Good. `parts` const defined before. Good.

Need `makeScrew` uses register. Good.

Need `makeHand` uses register. Good.

Need `createHairspring` uses `updateHairspringGeometry` function declaration. Good.

Need `updateHairspringGeometry` uses `mesh.userData.hair`. Good.

Need `computeState` uses wheel variables. Function declaration. Good.

Need `updateVisuals` uses variables. Function declaration. Good.

Need `applyExplode` uses parts. Good.

Need `setExplodeImmediate` uses apply. Good.

Need `watch` object. Good.

Need event listeners. Good.

Need render loop. Good.

Let's consider gear phase geometry rotation. For each gear, after creation:
```
barrelWheel.geometry.rotateY(barrelPhase);
```
But `geometry` type BufferGeometry. `rotateY` exists. Good.
For pinions. Good.
Need if geometry is shared? No.
Need `centerWheel.geometry.rotateY(centerWheelPhase);` etc.
Need `escapeWheel.geometry.rotateY(0);` no.

Need lineAngle. `const barrelPhase = -lineAngle(barrelPos, centerPos);` etc. For center pinion phase. Need `Math.PI` etc.
Need `centerPinionPhase = -(lineAngle(barrelPos, centerPos) + Math.PI) - Math.PI / 12;` Good.
Need `thirdPinionPhase = -(lineAngle(centerPos, thirdPos) + Math.PI) - Math.PI / 10;`
Need `fourthPinionPhase = -(lineAngle(thirdPos, fourthPos) + Math.PI) - Math.PI / 10;`
Need `escapePinionPhase = -(lineAngle(fourthPos, escapePos) + Math.PI) - Math.PI / 8;`
Need barrel wheel phase. Good.
Need center wheel phase. Good.
Need third wheel phase. Good.
Need fourth wheel phase. Good.
Need escape wheel phase 0. Good.

Need positions. Use `THREE.Vector2` with y as z. Good.

Need `barrelWheel.position.set(barrelPos.x, 0.5, barrelPos.y);` etc.

Need `mainspring` position y=0.5. Good.

Need `arbor` position y=1.3. Good.

Need `centerWheel` y=1.1. `centerPinion` y=0.5. `thirdWheel` y=1.7. `thirdPinion` y=1.1. `fourthWheel` y=2.3. `fourthPinion` y=1.7. `escapeWheel` y=2.9. `escapePinion` y=2.3.
Need check vertical: center wheel thickness .25 spans .975-1.225; third pinion thickness .4 at 1.1 spans .9-1.3. They are at different x,z? center at 0, third pinion at (0,4.5), no overlap. Good. Third wheel at 1.7 spans 1.575-1.825; fourth pinion at 1.7 same. Good. Fourth wheel 2.3 spans 2.175-2.425; escape pinion 2.3. Good. Escape wheel 2.9 spans 2.775-3.025; pallet at 2.9. Good.
Barrel wheel y=0.5 thickness .8 spans .1-.9; center pinion y=.5 thickness .4 spans .3-.7. Mesh same plane. Good.
Need barrel wheel central hole 2.7. Mainspring outer 2.4. Good.

Need balance y=3.3, hairspring y=3.5, cock y=4.2. Escape y=2.9. Pallet y=2.9. Good.

Need hands y: hour 3.4? But balance cock at 4.2. Minute hand y=3.7, hour 3.5, second 3.7. Cannon pinion y=2.6, minute wheel 2.6, hour wheel 2.9. Hands above. Good. Set minuteHand y=3.8, hourHand y=3.6, secondHand y=3.8. They may intersect balance cock? Center at 0, balance at 8.5,-4.5. Minute hand length 7 may reach balance? y different. Fine.

Need crown y=1.0. Stem y=1.0. Setting lever y=1.0. Ratchet y=1.8. Click y=1.9. Barrel bridge y=2.1. Good.

Need main plate y=-0.5. Top 0. Good.

Need bridges:
barrelBridge y=2.1, trainBridge y=3.7, balanceCock y=4.2, palletBridge y=3.8. Train bridge at 3.7 may cover escape wheel at 2.9? It is above, okay. But from above, bridge hides. Use narrow. Good.

Need `barrelBridge` shape 7x5.5 at barrel. It may cover barrel wheel. But bridge above. Good.
Need `trainBridge` shape 9x2.8 at (2.0,2.5) y=3.7. It covers third/fourth? Fine.
Need `balanceCock` shape 3.2x7.0 at balance y=4.2. It covers balance. Real. But balance visible from side. Good.
Need `palletBridge` shape 3.0x2.0 at pallet y=3.8. Good.

Need labels for balance wheel may be under cock. Fine.

Need `mainspring_barrel` label. Good.

Need `crown` label maybe at edge. Good.

Need `addLabel` after all parts. For object references. Good.

Need `updateLabels` uses `labelData`. Good.

Need `window.__watch` object. Need `parts` property. Good.

Need `window.__scene` etc. Set after scene/camera/renderer. Could set before. Good.

Need `window.__ready` false initially? Not required. Could set false. But after first frame true. Set `(window as any).__ready = false;` maybe. Good.

Need `renderer.setAnimationLoop(renderLoop);` at end. Good.

Need `renderLoop` uses `clock.getDelta()`. If paused, still getDelta to avoid jump when unpause. Good.

Need `if (!watch.paused) watch.step(dt);` But `watch.step` updates visuals. If paused, no. If external step called, updates. Good.
Need explode animation:
```
if (Math.abs(explodeCurrent - explodeTarget) > 0.0001) {
 const diff = explodeTarget - explodeCurrent;
 const move = Math.sign(diff) * Math.min(Math.abs(diff), dt * 1.6);
 explodeCurrent += move;
 applyExplode(explodeCurrent);
}
```
Need if dt large, min. Good.
Need `controls.update();`
Need `updateLabels();`
Need `renderer.render(scene,camera);`
Need first frame. Good.

Need maybe `renderer.setAnimationLoop` callback receives time but we ignore. Good.

Need `onResize` uses `window.innerWidth`. Good.

Need `window.addEventListener('resize', onResize);` Good.

Need button. Create:
```
const explodeButton = document.createElement('button');
explodeButton.textContent = 'Explode (E)';
explodeButton.style.cssText = 'position:fixed;right:16px;bottom:16px;...';
document.body.appendChild(explodeButton);
explodeButton.addEventListener('click', () => { explodeTarget = explodeTarget > 0.5 ? 0 : 1; });
```
Need button pointer events. Good.

Need maybe pause button? Not required. Could add? No.

Need labels CSS. Use inline. Good.

Need `labelData` update. For labels, if object is group, getWorldPosition. Good.

Need `addLabel` offset. Use `offsetY` default 1.0. For wheel labels, maybe 1.2. For crown, 1.5. Good.

Need `updateLabels` uses `const v = new THREE.Vector3();` outside loop. Good.
Need `v.project(camera);` modifies. Good.
Need `const x = (v.x * 0.5 + 0.5) * window.innerWidth;` etc.
Need `l.el.style.display = v.z > 1 || v.z < -1 ? 'none' : 'block';` But if behind camera, projected z maybe >1. Good.
Need transform. Good.

Need maybe labels overlap. Fine.

Need `parts` array includes `plate_rim` etc. Good.

Need `register` function:
```
function register(obj: THREE.Object3D, name: string, dir?: THREE.Vector3, distance = 10): THREE.Object3D {
 obj.name = name;
 const home = obj.position.clone();
 const explodeDir = dir ? dir.clone().normalize() : new THREE.Vector3(obj.position.x, 2.0 + obj.position.y * 0.5, obj.position.z);
 if (explodeDir.lengthSq() < 1e-6) explodeDir.set(0,1,0); else explodeDir.normalize();
 obj.userData.home = home;
 obj.userData.explodeDir = explodeDir;
 obj.userData.explodeDistance = distance;
 scene.add(obj);
 parts.push(obj);
 return obj;
}
```
Need if dir zero? normalize zero gives zero. Check. Good.
Need for objects at center (0,0) default dir (0,2,0) normalized up. Good.
Need for pinions custom dir up. Good.
Need for wheels custom radial. Good.
Need for screws custom. Good.
Need for jewels custom. Good.

Need `applyExplode`:
```
function applyExplode(f: number) {
 for (const obj of parts) {
  const home = obj.userData.home as THREE.Vector3;
  const dir = obj.userData.explodeDir as THREE.Vector3;
  const dist = obj.userData.explodeDistance as number;
  obj.position.copy(home).addScaledVector(dir, f * dist);
 }
}
```
Need if f outside [0,1]? clamp? `f = Math.max(0, Math.min(1, f));` in set. Good.

Need `setExplodeImmediate(f)` clamp. Good.

Need `watch.explode` calls set. Good.

Need `reset` maybe also set explode? No.

Need `state()` returns computeState(t). Good.

Need `step(dt)` update. Good.

Need `paused` property. Good.

Need `parts` property. Good.

Need `window.__watch = watch;` Good.

Need maybe `window.__watch` type any. Good.

Need `window.__scene = scene;` etc. Good.

Need `__ready` after first render. Good.

Potential issue: `renderer.setAnimationLoop(renderLoop);` after `window.__watch`. Good.

Potential issue: `RoomEnvironment` import may require `three/addons/environments/RoomEnvironment.js`. Good.

Potential issue: `OrbitControls` import. Good.

Potential issue: `THREE.PMREMGenerator` fromScene with RoomEnvironment. Good.

Potential issue: `scene.environment` with PMREM texture. Good.

Potential issue: `MeshPhysicalMaterial` with `map` and `color` maybe. Good.

Potential issue: `rubyMat` transmission requires `renderer` to support. Good.

Potential issue: `MeshPhysicalMaterial` `ior` property. Good.

Potential issue: `clearcoat` etc. Good.

Potential issue: `THREE.SRGBColorSpace` exists. Good.

Potential issue: `texture.colorSpace = THREE.SRGBColorSpace;` good.

Potential issue: `texture.anisotropy = 8;` good.

Potential issue: `CanvasTexture` needs `needsUpdate`? Constructor sets. Good.

Potential issue: `ctx.font = 'bold 54px Georgia, serif';` no external. Good.

Potential issue: `ctx.fillText` with text. Good.

Potential issue: `textTex.wrapS = textTex.wrapT = THREE.ClampToEdgeWrapping;` good.

Potential issue: `textMesh.rotation.x = -Math.PI/2;` good.

Potential issue: `barrelBridge.add(textMesh);` good.

Potential issue: `textMesh.position.set(0, 0.27, 0);` local. Good.

Potential issue: `barrelBridge` geometry centered at y=0. Depth .5. Top .25. Good.

Potential issue: `textMesh` plane may z-fight. Slight above. Good.

Potential issue: `textMesh.material` MeshBasicMaterial transparent. Good.

Potential issue: `depthWrite:false` and `polygonOffset`? Could set. Not necessary.

Potential issue: `makeHand` shape with negative x. Extrude. Good.

Potential issue: `makeHand` uses `extrudeCentered` which centers y. Shape pivot at 0. Good.

Potential issue: `hand.rotation.y = s.minute` etc. Good.

Potential issue: `secondHand` at fourth pos. Good.

Potential issue: `minuteHand` and `hourHand` at center. Good.

Potential issue: `hourWheel` ring at center y=2.9. It may overlap minute hand? y different. Good.

Potential issue: `cannonPinion` at center y=2.6. Good.

Potential issue: `minuteWheel` at (2.0,0) y=2.6. It may overlap center wheel? y different. Good.

Potential issue: `hourWheel` at center y=2.9 with central hole 1.2. It may overlap cannon pinion? y different. Good.

Potential issue: `centerWheel` at y=1.1, `cannonPinion` at 2.6. Good.

Potential issue: `barrelBridge` at y=2.1 may cover cannon? It is at barrel. Good.

Potential issue: `trainBridge` at y=3.7 may cover hour wheel? It is at (2,2.5). Good.

Potential issue: `balanceCock` at y=4.2. Good.

Potential issue: `palletBridge` at y=3.8. Good.

Potential issue: `jewel` positions some at y=2.0 etc may be inside. Fine.

Need maybe `mainspring_barrel` label at y=0.5. Good.

Need maybe `crown` at x=19 outside plate. Camera may crop. Fine.

Need maybe `stem` length 8 from x=11 to 19. Position 15. Good.

Need `setting_lever` at (14,1.0,1.8). Good.

Need `click` at (-1.8,1.9,0). Good.

Need `ratchet_wheel` at barrel y=1.8. Good.

Need `mainspring` at barrel y=0.5. Good.

Need `arbor` at barrel y=1.3. Good.

Need `barrelWheel` central hole 2.7. Good.

Need `mainspring` spiral outer 2.4. Good.

Need `hairspring` outer 2.0. Stud at balance + (2.0,0). Good.

Need `balance` radius 2.0. Good.

Need `balanceCock` size 3.2x7.0. Good.

Need `palletFork` at (6.6,-2.0). Escape at (4.25,0.1), balance at (8.5,-4.5). Fork between. Good.

Need `palletFork` shape extends. Good.

Need `escapeWheel` radius .75. Good.

Need `fourthWheel` at (4.25,4.5) radius 4.0. It may overlap third? Distance 4.25, radii sum 7.75 but different y. Good.

Need `centerWheel` radius 4.0 at origin. It may overlap barrel? different y. Good.

Need `thirdWheel` radius 3.75 at (0,4.5). It may overlap center? different y. Good.

Need `fourthWheel` at (4.25,4.5). Good.

Need `escapeWheel` at (4.25,0.1). Good.

Need `balance` at (8.5,-4.5). Good.

Need `main plate` radius 18. Good.

Need `crown` at 19. Good.

Need camera target maybe (1,1.5,0). Good.

Need labels. Good.

Let's consider TypeScript strict with `THREE.Object3D` userData. `obj.userData.home = home;` okay any.

Potential issue: `const explodeDir = dir ? dir.clone().normalize() : new THREE.Vector3(...);` If dir is zero, normalize zero. Then check lengthSq. Good. But if dir provided zero, lengthSq 0 -> set (0,1,0). Good.

Potential issue: `obj.userData.explodeDir = explodeDir;` any. Good.

Potential issue: `const home = obj.userData.home as THREE.Vector3;` okay.

Potential issue: `const dist = obj.userData.explodeDistance as number;` okay.

Potential issue: `const data = mesh.userData.hair as { ... };` okay.

Potential issue: `const attr = mesh.geometry.getAttribute('position') as THREE.BufferAttribute;` okay.

Potential issue: `const arr = attr.array as Float32Array;` okay.

Potential issue: `attr.needsUpdate = true;` okay.

Potential issue: `geometry.setIndex(indices);` okay.

Potential issue: `new THREE.BufferAttribute(normals, 3);` okay.

Potential issue: `mesh.frustumCulled = false;` okay.

Potential issue: `new THREE.CatmullRomCurve3(points, false, 'catmullrom', 0.5);` The third arg type is CurveType? String literal accepted. Good.

Potential issue: `new THREE.TubeGeometry(curve, 240, 0.055, 6, false);` good.

Potential issue: `new THREE.TorusGeometry(2.0, 0.16, 12, 64);` good.

Potential issue: `rim.rotation.x = Math.PI / 2;` good.

Potential issue: `spoke.rotation.y = (i * Math.PI * 2) / 3;` good.

Potential issue: `screw.position.set(Math.cos(a) * 2.0, 0.12, Math.sin(a) * 2.0);` good.

Potential issue: `balance.add(rim);` etc. good.

Potential issue: `register(balance, 'balance_wheel', new THREE.Vector3(1, 1.2, -0.5), 10);` good.

Potential issue: `const hairspring = createHairspring(); hairspring.position.set(...); register(...);` good.

Potential issue: `const stud = new THREE.Mesh(...); stud.position.set(...); register(...);` good.

Potential issue: `const balanceCock = makeBridge(...);` makeBridge registers. Good.

Potential issue: `makeBridge` returns Mesh. Good.

Potential issue: `const palletFork = new THREE.Mesh(...);` add stones. register. Good.

Potential issue: `palletFork.add(stone);` good.

Potential issue: `stone.position.set(...)` local. Good.

Potential issue: `const cannonPinion = makeGearMesh(...);` position. register. Good.

Potential issue: `const minuteWheel = makeGearMesh(...);` position. register. Good.

Potential issue: `const hourWheel = makeGearMesh(...);` position. register. Good.

Potential issue: `const minuteHand = makeHand(...);` etc. Good.

Potential issue: `const crown = new THREE.Mesh(...);` rotation. register. Good.

Potential issue: `const stem = new THREE.Mesh(...);` rotation. register. Good.

Potential issue: `const settingLever = new THREE.Mesh(...);` position. register. Good.

Potential issue: `const click = new THREE.Mesh(...);` position. register. Good.

Potential issue: `const ratchetWheel = makeGearMesh(...);` position. register. Good.

Potential issue: `const barrelBridge = makeBridge(...);` good.

Potential issue: `const trainBridge = makeBridge(...);` good.

Potential issue: `const palletBridge = makeBridge(...);` good.

Potential issue: `const mainPlate = new THREE.Mesh(...);` position. register. Good.

Potential issue: `const plateRim = new THREE.Mesh(...);` rotation. position. register. Good.

Potential issue: `for (let i=0; i<8; i++) makeScrew(...)` good.

Potential issue: `const jewelPositions: THREE.Vector3[] = [...]` good.

Potential issue: `jewelPositions.forEach((p, i) => { ... });` good.

Potential issue: `const jewel = new THREE.Mesh(...);` register. Good.

Potential issue: `const chaton = new THREE.Mesh(...);` rotation. position. register. Good.

Potential issue: `addLabel` calls. Good.

Potential issue: `const watch = { paused: false, parts, reset() {...}, step(dt: number) {...}, state() {...}, explode(f: number) {...} };` Type inference. `parts` property. Good.

Potential issue: `window.__watch = watch;` any. Good.

Potential issue: `window.__scene = scene;` etc. Good.

Potential issue: `window.__ready = false;` any. Good.

Potential issue: `const clock = new THREE.Clock();` good.

Potential issue: `let firstFrame = true;` good.

Potential issue: `function renderLoop() { const dt = Math.min(clock.getDelta(), 1/30); ... }` good.

Potential issue: `if (!watch.paused) watch.step(dt);` good.

Potential issue: `if (Math.abs(explodeCurrent - explodeTarget) > 0.0001) { ... }` good.

Potential issue: `const diff = explodeTarget - explodeCurrent; const move = Math.sign(diff) * Math.min(Math.abs(diff), dt * 1.6); explodeCurrent += move; applyExplode(explodeCurrent);` good.

Potential issue: `controls.update();` good.

Potential issue: `updateLabels();` good.

Potential issue: `renderer.render(scene, camera);` good.

Potential issue: `if (firstFrame) { firstFrame = false; (window as any).__ready = true; }` good.

Potential issue: `renderer.setAnimationLoop(renderLoop);` good.

Potential issue: `window.addEventListener('keydown', (event) => { if (event.key === 'e' || event.key === 'E') { explodeTarget = explodeTarget > 0.5 ? 0 : 1; } });` good.

Potential issue: `explodeButton.addEventListener('click', () => { explodeTarget = explodeTarget > 0.5 ? 0 : 1; });` good.

Potential issue: `window.addEventListener('resize', onResize);` good.

Potential issue: `onResize` uses `renderer.setSize`. good.

Potential issue: `document.body.appendChild(renderer.domElement);` before labels. good.

Potential issue: `document.body.appendChild(explodeButton);` good.

Potential issue: `document.body.appendChild(label.el);` good.

Potential issue: `label.el.style.cssText = ...` good.

Potential issue: `label.el.textContent = text;` good.

Potential issue: `labelData.push({ el: label.el, obj, offsetY });` good.

Potential issue: `const v = new THREE.Vector3();` good.

Potential issue: `l.obj.getWorldPosition(v);` good.

Potential issue: `v.y += l.offsetY;` good.

Potential issue: `v.project(camera);` good.

Potential issue: `l.el.style.display = v.z > 1 || v.z < -1 ? 'none' : 'block';` good.

Potential issue: `l.el.style.transform = \`translate(-50%, -50%) translate(${x}px, ${y}px)\`;` good.

Potential issue: `window.innerWidth` etc. good.

Need maybe `renderer.domElement.style.touchAction = 'none';` for orbit. Good.

Need maybe `controls.enableDamping = true;` good.

Need maybe `controls.target.set(1, 1.5, 0);` good.

Need maybe `controls.minPolarAngle = 0.1; controls.maxPolarAngle = Math.PI * 0.49;` good.

Need maybe `controls.minDistance = 8; controls.maxDistance = 70;` good.

Need maybe `camera.position.set(16, 24, 20);` good.

Need maybe `camera.lookAt(1,1.5,0);` controls will. Good.

Need maybe `scene.fog = new THREE.FogExp2(0x050505, 0.006);` good.

Need maybe `scene.background = new THREE.Color(0x050505);` good.

Need maybe `renderer.setClearColor(0x050505, 1);` not needed.

Need maybe `renderer.toneMappingExposure = 1.2;` good.

Need maybe `renderer.shadowMap.enabled = true;` good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` good.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` good.

Need maybe `document.body.style.margin = '0';` etc. good.

Need maybe `document.body.style.background = '#050505';` good.

Need maybe `document.body.style.overflow = 'hidden';` good.

Need maybe `renderer.domElement.style.display = 'block';` good.

Need maybe `renderer.domElement.style.position = 'fixed';` etc. good.

Need maybe `renderer.domElement.style.inset = '0';` good.

Need maybe `renderer.domElement.style.touchAction = 'none';` good.

Need maybe `document.body.appendChild(renderer.domElement);` good.

Need maybe `const pmrem = new THREE.PMREMGenerator(renderer);` good.

Need maybe `const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);` good.

Need maybe `scene.environment = envRT.texture;` good.

Need maybe `pmrem.dispose();` If dispose, envRT texture remains? PMREMGenerator.dispose disposes internal materials and render targets? It might dispose the render target? Actually `dispose()` disposes internal resources, not returned target. Could call. But no need.

Need maybe `const envScene = new RoomEnvironment();` and `pmrem.fromScene(envScene, 0.04);` good.

Need maybe `envScene` not disposed. Fine.

Need maybe `RoomEnvironment` uses `MeshStandardMaterial` and `PointLight` etc. Good.

Need maybe `key.shadow.camera` bounds. Good.

Need maybe `key.shadow.normalBias = 0.02;` good.

Need maybe `key.shadow.bias = -0.0005;` good.

Need maybe `rim.castShadow = false;` default. Good.

Need maybe `fill.castShadow = false;` default. Good.

Need maybe `ambient` no shadow. Good.

Need maybe `mainPlate.receiveShadow = true;` register doesn't set. We set in creation. Good.

Need maybe all meshes cast/receive. `makeGearMesh` sets. Bridges sets. Main plate sets. Screws sets. Jewels sets. Hands sets. Good.

Need maybe `register` doesn't set shadows. Fine.

Need maybe `textMesh` no shadow. Fine.

Need maybe `hairspring` no shadow? Could set castShadow false. Fine.

Need maybe `mainspring` castShadow true. Good.

Need maybe `balance` group children castShadow. Set. Good.

Need maybe `palletFork` stones cast. Good.

Need maybe `crown` cast. Good.

Need maybe `stem` cast. Good.

Need maybe `settingLever` cast. Good.

Need maybe `click` cast. Good.

Need maybe `ratchetWheel` cast. Good.

Need maybe `cannonPinion` etc. Good.

Need maybe `jewels` cast. Good.

Need maybe `chatons` cast. Good.

Need maybe `screws` cast. Good.

Need maybe `plateRim` cast. Good.

Need maybe `engraving` no.

Need maybe `mainPlate` receive. Good.

Need maybe `barrelBridge` receive. Good.

Need maybe `trainBridge` receive. Good.

Need maybe `balanceCock` receive. Good.

Need maybe `palletBridge` receive. Good.

Need maybe `screws` receive. Good.

Need maybe `jewels` receive. Good.

Need maybe `chatons` receive. Good.

Need maybe `hands` cast. Good.

Need maybe `hairspring` cast false. Fine.

Need maybe `mainspring` cast. Good.

Need maybe `arbor` cast. Good.

Need maybe `balance` children cast. Good.

Need maybe `palletFork` cast. Good.

Need maybe `crown` cast. Good.

Need maybe `stem` cast. Good.

Need maybe `settingLever` cast. Good.

Need maybe `click` cast. Good.

Need maybe `ratchetWheel` cast. Good.

Need maybe `cannonPinion` cast. Good.

Need maybe `minuteWheel` cast. Good.

Need maybe `hourWheel` cast. Good.

Need maybe `minuteHand` cast. Good.

Need maybe `hourHand` cast. Good.

Need maybe `secondHand` cast. Good.

Need maybe `mainPlate` receive. Good.

Need maybe `plateRim` cast. Good.

Need maybe `barrelBridge` cast. Good.

Need maybe `trainBridge` cast. Good.

Need maybe `balanceCock` cast. Good.

Need maybe `palletBridge` cast. Good.

Need maybe `screws` cast. Good.

Need maybe `jewels` cast. Good.

Need maybe `chatons` cast. Good.

Need maybe `textMesh` no.

Need maybe `label` no.

Okay.

Let's consider if `ExtrudeGeometry` with holes and bevel works. Good.

Need maybe `gearShape` outer profile with 80 teeth and holes. For 80 teeth, step .0785 rad. Points at root/tip. Good.

Need maybe `shape.closePath()` after loop. Good.

Need maybe `shape.holes.push` after outer. Good.

Need maybe `Path.absarc` with clockwise true. Good.

Need maybe `addCircleHole` for bridge. Good.

Need maybe `roundedRectShape` with quadraticCurveTo. Good.

Need maybe `makeBridge` holes. Good.

Need maybe `makeBridge` uses `roundedRectShape(w,d,Math.min(w,d)*0.25)`. Good.

Need maybe `makeBridge` material default bridgeMat. Good.

Need maybe `makeBridge` depth .5 bevel .08. Good.

Need maybe `makeBridge` position. Good.

Need maybe `makeBridge` register. Good.

Need maybe `makeScrew` group. Good.

Need maybe `makeScrew` register. Good.

Need maybe `makeHand` shape. Good.

Need maybe `makeHand` register. Good.

Need maybe `createHairspring` uses `bluedMat` defined. Good.

Need maybe `updateHairspringGeometry` uses `mesh.userData.hair`. Good.

Need maybe `computeState` uses `centerWheel.userData.pinion as number`. Good.

Need maybe `barrelWheel.userData.teeth as number`. Good.

Need maybe `fourthWheel.userData.pinion as number`. Good.

Need maybe `thirdWheel.userData.teeth as number`. Good.

Need maybe `centerWheel.userData` set before computeState called. Good.

Need maybe `updateVisuals` uses `s`. Good.

Need maybe `watch.state()` returns computeState(t). Good.

Need maybe `watch.reset()` sets t=0; updateVisuals();. Good.

Need maybe `watch.step(dt)` t += dt; updateVisuals();. Good.

Need maybe `watch.explode(f)` setExplodeImmediate(f);. Good.

Need maybe `watch.paused` property. Good.

Need maybe `watch.parts` property. Good.

Need maybe `window.__watch = watch;`. Good.

Need maybe `window.__scene = scene;` etc. Good.

Need maybe `window.__ready = false;`. Good.

Need maybe `renderer.setAnimationLoop(renderLoop);`. Good.

Need maybe `renderLoop` first frame. Good.

Potential issue: `renderer.setAnimationLoop` may call before `window.__watch`? We set before. Good.

Potential issue: `clock.getDelta()` first call after long setup maybe large, min. Good.

Potential issue: `watch.step(dt)` calls updateVisuals, which calls computeState and updateHairspring. Good.

Potential issue: `updateVisuals` called in reset before `hairspring` defined? reset called after. Good.

Potential issue: `updateVisuals` function declaration uses `hairspring` const defined later. At call time defined. Good.

Potential issue: `computeState` function declaration uses `centerWheel` const defined later. At call time defined. Good.

Potential issue: `applyExplode` uses parts. Good.

Potential issue: `setExplodeImmediate` uses apply. Good.

Potential issue: `explodeTarget` declared before watch? Need `let explodeCurrent = 0; let explodeTarget = 0;` before watch. Good.

Potential issue: `watch.explode` uses setExplodeImmediate. Good.

Potential issue: `renderLoop` uses explodeCurrent/Target. Good.

Potential issue: `keydown` uses explodeTarget. Good.

Potential issue: `button` uses explodeTarget. Good.

Need maybe `explodeCurrent` and `explodeTarget` declared before `watch`. Good.

Need maybe `applyExplode` called initially? At t=0 assembled. Parts positions home. No need. But if some part position changed? No. Could call `applyExplode(0)` after all parts. Good.

Need maybe `updateVisuals()` after all parts. Good.

Need maybe `updateLabels()` before first render? Loop does. Good.

Need maybe `controls.update()` before first render? Loop does. Good.

Need maybe `renderer.render` first frame. Good.

Need maybe `window.__ready` true after first. Good.

Need maybe `document.body` has canvas and labels/button. Good.

Need maybe no external assets. Good.

Let's write final code. Need ensure code block only. Use ```ts. No extra text. Good.

Double-check exact state formulas:
```
const k = Math.floor(5 * time);
const tau = k / 5;
const fourth = (2 * Math.PI * tau) / 60;
const center = (2 * Math.PI * tau) / 3600;
const third = -fourth * (fourthWheel.userData.pinion as number) / (thirdWheel.userData.teeth as number);
const barrel = -center * (centerWheel.userData.pinion as number) / (barrelWheel.userData.teeth as number);
const escape = -k * (2 * Math.PI) / 30;
return {
 t: time,
 balance: 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * time),
 pallet: 0.2 * (k % 2 === 0 ? 1 : -1),
 escape,
 fourth,
 third,
 center,
 barrel,
 second: fourth,
 minute: center,
 hour: center / 12,
};
```
Matches. Note `pallet` uses k even. Good.
Need `state()` returns angles not wrapped. Good.

Need `step(dt)` any dt including large. Good.

Need `reset()` sets t=0 and every angle 0. updateVisuals sets rotations to state 0. Geometry phases remain but mesh rotations 0. Good. Hairspring update balance 0. Good.

Need `paused` true render loop no step. Good.

Need `explode(f)` immediate. Good.

Need E/button animate. Good.

Need movement starts assembled running. explodeCurrent=0, paused=false. Good.

Need render loop calls step(min(delta,1/30)) when not paused. We use `const dt = Math.min(clock.getDelta(), 1/30); if (!watch.paused) watch.step(dt);` Good.

Need rotate every wheel/pinion/fork/balance/hands with state. We do. Ratchet too. Mainspring maybe. Good.

Need labels near main parts. Good.

Need camera frames. Good.

Need at least 40 meshes. Good.

Need unique names. Check duplicates: `screw_1`...`screw_8`, `jewel_1`...`jewel_17`, `chaton_1`...`chaton_17`. No duplicates. `mainspring_barrel`, `mainspring`, `arbor`, etc. Good. `balance_wheel` group. `balance_cock` bridge. `stud`. `crown`. `stem`. `setting_lever`. `click`. `ratchet_wheel`. `cannon_pinion`. `minute_wheel`. `hour_wheel`. `minute_hand`, `hour_hand`, `second_hand`. `main_plate`, `plate_rim`, `barrel_bridge`, `train_bridge`, `pallet_bridge`. Good.
Need "their pinions" names center_pinion, third_pinion, fourth_pinion, escape_pinion. Good.
Need "the 17 jewels named jewel_1 ... jewel_17". Good.
Need "the main plate and the bridges". Good.
Need "screws". Good.

Need maybe `mainspring_barrel` userData includes pinion 0. Good.
Need center wheel userData includes teeth 80, pinion 12, radius 4.0, pinionRadius 0.6. Good.
Third 75,10,3.75,0.5. Fourth 80,10,4.0,0.5. Escape 15,8,0.75,0.4. Barrel 72,0,3.6,0. Good.
Ratios: (80/10)*(75/10)=60. fourth/escape.pinion=80/8=10. barrel/center.pinion=72/12=6. Good.
Axis distances: barrel-center 4.2 = 3.6+0.6. center-third 4.5 = 4.0+0.5. third-fourth 4.25 = 3.75+0.5. fourth-escape 4.4 = 4.0+0.4. Good.
Need module .1. radius = .1*teeth/2. Good.

Need maybe `centerWheel` radius 4.0, third pinion radius .5. Distance 4.5. Good.
Need `thirdWheel` radius 3.75, fourth pinion .5. Distance 4.25. Good.
Need `fourthWheel` radius 4.0, escape pinion .4. Distance 4.4. Good.
Need `barrelWheel` radius 3.6, center pinion .6. Distance 4.2. Good.

Need maybe `escapeWheel` 15 teeth radius .75. Good.

Need maybe `palletFork` at (6.6,-2.0). Escape at (4.25,0.1), balance at (8.5,-4.5). Good.

Need maybe `hairspring` outer end at balance + (2.0,0) = (10.5,-4.5). Stud there. Good.

Need maybe `balanceCock` at balance. Good.

Need maybe `jewel_8` at balance upper y=4.4. Good.

Need maybe `jewel_17` at stud (10.0,4.2,-3.0). Good.

Need maybe `chatons` around. Good.

Need maybe `main plate` perlage. Good.

Need maybe `bridges` Geneva. Good.

Need maybe `engraving` on barrel bridge. Good.

Need maybe `heat-blued screws` with slotted heads. Good.

Need maybe `polished bevels` on bridges. Good.

Need maybe `golden chatons`. Good.

Need maybe `translucent red jewels`. Good.

Need maybe `blued hairspring`. Good.

Need maybe `balance wheel with screws`. Good.

Need maybe `environment map`. Good.

Need maybe `ACES tone mapping`. Good.

Need maybe `soft shadows`. Good.

Need maybe `dark background`. Good.

Need maybe `studio macro lighting`. Good.

Need maybe `orbit controls`. Good.

Need maybe `labels`. Good.

Need maybe `no external assets`. Good.

Let's produce final.