We need produce one complete TypeScript file. Need think carefully architecture. Need comply all. Need likely lengthy. Need create scene, procedural textures, parts array with >=40 unique names. Need mechanics simulation exact formulas. Need expose __watch etc. Need single ts code block nothing else. Need ensure tsc strict compile. Need no external assets. Import three and addons: OrbitControls, RoomEnvironment, maybe EffectComposer/BokehPass? BokehPass could complicate and TypeScript. Could include optional? Use renderer only? Shallow DOF welcome optional. Avoid composer to simplify. Use ACES, PCFSoft shadows, environment PMREM RoomEnvironment. Use MeshPhysicalMaterial. Canvas textures for finishes and engraving labels. Need DOM labels? Page no other HTML but can create DOM elements in JS? "The page has no other HTML" likely no initial HTML; can append renderer and maybe overlay div. Could use canvas textures for labels as sprites instead. Need text near main part. Create label sprites with canvas textures. Text "UNITAS 6497..." engraved bridge as canvas texture? Use a plane slightly above bridge with text texture, transparent. Or mesh text? No fonts external, canvas uses system fonts allowed.

Need geometry and placement. Need derive axes positions satisfying distances. Need choose module per mesh. Problem: one tooth size per mesh e.g 0.1, radius=module*teeth/2. For each mesh: barrel -> center, center -> third, third -> fourth, fourth -> escape. Need center axis same for center wheel and pinion? Center wheel pinion driven by barrel; center wheel drives third pinion; third wheel has own pinion driven by center wheel. Third wheel axis same as third pinion. fourth axis same as fourth wheel and pinion. Need distances:
barrel center to center = barrel.radius + center.pinionRadius. Example barrel 72, center pinion 12, module? if module 0.1 all mesh? radius barrel 3.6, center pinion 0.6 = 4.2 mm. Is that too close? Real 6497 barrel huge ~10mm radius. Need "barrel turns once in 4-10 hours" ratio barrel.teeth/center.pinion between 4 and 10. Example barrel 72 / center pinion 12 = 6, barrel once 6h. Module 0.1 gives barrel radius 3.6, small but scale maybe movement diameter ~36mm? Real 6497 diameter 36.6mm, barrel ~? Need within 36mm. But modules maybe 0.1 okay. Gear radius teeth*0.05 => barrel 3.6 mm, center wheel 80 radius 4.0, third 75 radius 3.75, fourth 80 radius 4.0, escape 15 radius .75. Sum distances:
barrel->center = 3.6 + center pinion 0.6 = 4.2
center->third = center radius 4.0 + third pinion 0.5 = 4.5
third->fourth = 3.75 + fourth pinion 0.5 = 4.25
fourth->escape = 4.0 + escape pinion 0.4 = 4.4
These chain distances can fit in a circle. However center wheel with 80 teeth and radius 4, etc. 17 jewels. Plate ~? Could be diameter 36 or 40. But with all parts and barrel 3.6, watch small maybe scale. Need visible teeth mesh. Camera close. Could use larger module e.g. 0.2: barrel radius 7.2, center 8.0, third 7.5, fourth 8.0, escape 1.5. Distances: 7.8, 8.6, 8.0, 8.6. Movement diameter ~36? fits chain maybe. But 17 jewels, barrel large. Real Unitas barrel maybe ~13mm dia, center wheel maybe 11mm etc. Module maybe 0.15. Let's calculate with module .15: barrel 5.4, center pinion .9 =>6.3; center radius 6.0 + third pinion .75=6.75; third 5.625 + fourth pinion .75=6.375; fourth 6.0 + escape pinion .6=6.6. Total chain 26mm if straight, fits 36. Maybe module 0.16 or 0.18. Need mesh shapes and size. Choose module 0.16? Ratios specified. Barrel 72, center 80/pinion12, third 75/pinion10, fourth 80/pinion10, escape15/pinion8. Module 0.16: barrel radius 5.76, center pinion .96 => 6.72; center radius 6.4 + third pinion .8=7.2; third 6.0 + fourth pinion .8=6.8; fourth 6.4 + escape pinion .64=7.04. Total 27.76. Movement plate diameter maybe 36. Good. But centers: barrel at maybe (-8,0,-?); center (0,0,0); chain around. Need design coordinate.

We need mechanics visible and meshing distances exact assembled. Explode parts along own direction. Need positions assigned. For gears on same axis (wheel+pinion) maybe group containing wheel and pinion meshes? Parts array requires each mesh? At least 40 meshes with unique names including wheels and pinions. Could create each as Mesh and position. But explode should move parts. If group, parts array can include groups? Says array of THREE.Object3D each with unique name. At least 40 separate meshes. Better parts array all meshes/groups with unique names. Need apply explode for all parts with original position and direction. If wheel and pinion as separate meshes at same axis, each moved same direction? "every part moved away from centre along its own direction, clearly separated". Could explode each individually based on world center radial direction. But if wheel and pinion separate, same direction perhaps okay. Need maintain axis? For explode 1, no mesh. Assembled position must mesh distances.

Need build mesh positions. Need maybe create a root group for movement, rotate? Plate horizontal x-z, y up. Use object positions x,z.

Coordinates. Let's choose center wheel at (0,0,0). Center wheel radius 6.4. Third axis distance from center = 7.2. Fourth from third = 6.8. Escape from fourth=7.04. Need chain around. Need barrel to center = 6.72. Need avoid overlapping other parts, fit plate. Could lay out:
center (0,0)
third maybe (7.2,0) i.e x+7.2.
fourth from third at angle maybe +? Need chain turn? Escape near edge.
Barrel from center maybe (-6.72, 0) or angle.

But realistic Unitas layout maybe barrel left, center at center, third lower right, fourth lower center, escape near balance. Need visual.

Need ensure no collisions with center etc. Let's plan coordinate with x horizontal, z vertical (screen). We can choose barrel at (-8, 0, -2), center at (0,0,0), third at (7.2? but center+ vector). Wait center at origin, third at distance 7.2 from center. Let's choose third at (6.4,0,3.4)? distance sqrt(6.4^2+3.4^2)=7.25 close. Need exact maybe use angle. Use direction vector. Place using polar.

We need escape near balance. Balance maybe at (-? or +?).
Maybe better define chain as a ring:
center at (0,0,0)
third at (7.2, 0, 0)
fourth at third + direction ( -? ) = choose vector to lower left? Need distance 6.8. Suppose fourth at (7.2,0,0)+(-2.4,0,6.4) = (4.8,0,6.4) distance sqrt5.76+40.96=6.835. exact if direction chosen angle. Use angle.
escape at fourth + vector maybe to left. Need not collide balance.
barrel at (-6.72,0,0) from center; center wheel radius 6.4 and barrel radius 5.76, center distance 6.72. Good.
But barrel radius 5.76 at x=-6.72; center radius 6.4 at 0 overlap region; fine. Third at x=7.2; center radius 6.4 + third pinion .8, third wheel radius6.0. They mesh. The third wheel center at 7.2; its wheel extends to x=1.2 to 13.2, center wheel to 6.4. Overlap? Gear teeth meshes only at pinion? Actually center wheel drives third pinion; center wheel radius 6.4, third pinion .8 at distance 7.2, so their pitch circles touch. But third wheel radius 6.0 extends around, could overlap center wheel spatially at same height? Wheels lie in same plane maybe overlapping discs but crossing. In real movements wheels are at different heights to avoid collision. Need assign y levels. Good. Each wheel and pinion on axis but at different y levels: barrel low, center wheel maybe higher, third wheel, fourth, escape. Need avoid collisions. For assembled, each wheel at y according to train: barrel y maybe 0.9, center wheel y 1.5, third 2.1, fourth 2.7, escape 3.3? But if all axes and pinions mesh with next wheel? Wait meshing: barrel teeth drive center pinion. Barrel at y level, center pinion must be at same y as barrel to mesh. Center wheel at y of its own plane; its pinion? center pinion at barrel level. The center wheel and center pinion are on same axis but at different y heights. The next wheel third must be at same y as center wheel to mesh with third pinion? Actually center wheel drives third pinion; so third pinion at same y as center wheel; third wheel at different y. Thus alternating levels. Need model wheels and pinions at heights:
barrel wheel at y=barrelY; center pinion at y=barrelY. Center wheel at y=centerY; third pinion at centerY. Third wheel at thirdY; fourth pinion at thirdY. Fourth wheel at fourthY; escape pinion at fourthY. Escape wheel at escapeY. Need balance etc above.

This is crucial. But in assembled, all wheel axes same vertical. Each mesh at its y. Distances xz exact.

Need define each wheel group maybe position with y. Need names unique.

Need hand motion: center wheel carries minute hand? In watch, center wheel (minute) on center axis carries cannon pinion; hour wheel etc. Small seconds on fourth. Need hands rotate with angles state. Need minute hand at center axis (0,0), hour hand maybe offset? In 6497 small seconds at 9? But can approximate. Need minute hand and hour hand at center; seconds hand at fourth axis. Hands maybe above dial (but no dial? Movement only). Need create hands as meshes. Names unique. Their pivot groups? We need rotate every wheel, pinion, fork, balance and hands. We can rotate meshes directly? A mesh geometry centered at origin with position set axis; rotation.y = angle. If mesh is a gear shape centered. For wheels mesh direct rotation. Pinions likewise. For fork geometry maybe centered? Need pivot offset; create group? If object has geometry around origin and position at pivot; rotate. Fine.

But "each train wheel stores its data in userData: { teeth, pinion, radius, pinionRadius }". We need set on wheel meshes. Pinions perhaps userData leaves. Need all.

Need 17 jewels named jewel_1... jewel_17 at pivots. Need names unique. Need create ruby cylinders, maybe gold chatons around some. At least 40 separate meshes; we will have many.

Need mainspring_barrel, mainspring, arbor. Barrel wheel is toothed gear; mainspring inside barrel; arbor center. Maybe barrel as gear plus drum? Need at least meshes. mainspring can be spiral ribbon. arbor cylinder. ratchet wheel, click, crown, stem, setting_lever, balance cock, stud, screws, main plate, bridges. Need "bridges" plural? create bridge_train, bridge_balance maybe. 17 jewels.

Need environment. RoomEnvironment import from 'three/addons/environments/RoomEnvironment.js'. PMREMGenerator. Need physically based. renderer toneMapping ACESFilmic, exposure maybe 1.2, outputColorSpace? Three r? Use THREE.SRGBColorSpace. shadows.

Need procedural textures:
- Geneva stripes on bridges: canvas texture with diagonal stripes and brushed noise. Use CanvasTexture, repeat maybe. Use material map? Need physically based. For bridge top surface, use MeshPhysicalMaterial with map perhaps. Could make CanvasTexture. For perlage main plate: overlapping circles. Use canvas texture. Polished bevels: geometry chamfer? Use ExtrudeGeometry with bevelEnabled? For plate shape with holes? Need no CSG. Create plate as rounded shape? Use THREE.Shape with holes for axes maybe; extrude with bevel. For main plate horizontal. Use shape circle with holes? We can use shape with holes for each axis? Maybe no need, but realistic. Could create plate disc with holes (circle paths) around axes; extrude bevel. Need holes all. But if jewels at axes visible through. We'll create plate base disk radius maybe 18.0 with holes radius ~1.0 at each axis. ExtrudeGeometry depth 0.8, bevel. Rotate x? Extrude along z default; need plate horizontal in x-z plane, thickness y. ExtrudeGeometry extrudes along +z; rotateX(-PI/2) to align? Shape lies x-y, extrude z. rotateX(-PI/2): shape x stays x, y maps to? Rotate X -90: y-> -? z? Actually coordinates: shape in x,y, depth z. Rotate X(-π/2): y' = z? Let's compute rotation about x: y'=y cos - z sin = 0*y - (-1)z = z; z'= y sin + z cos = -y. So shape's y becomes -z, depth z becomes y. Good horizontal. Need perhaps position y. Use group? For bevel, okay. Need geometry coordinates; shape y becomes -z. Could instead rotateX(PI/2) etc. Fine.

But for moving/explode parts, if plate geometry rotated via mesh rotation.x? Then explode position unaffected. For all parts, set base position and rotation maybe. We'll set mesh position and rotations. Need labels.

Need texture maps coordinate orientation. Fine.

Need gear geometry. Use THREE.Shape with teeth. Need real toothed gears extruded. Generate shape with tooth profile. Need module and radius. Need center hole? For wheel with spokes/crossings, not solid disc. Can create shape ring with spokes: Could create shape outer toothed ring and inner holes between spokes? Simpler: create a toothed ring (outer shape with central hole) and add separate spoke boxes and hub. But requirement "Wheels with spokes (crossings), not solid discs". Could create gear as group with toothed rim + spokes + hub. But each wheel must be a mesh? At least 40 meshes, can have wheel group named. But userData on group? "Each train wheel stores its data in userData" object. Could be group. But "at least 40 separate meshes" includes named parts. We can make wheel group with multiple meshes? Need unique names. Better create each wheel as a THREE.Group with rim mesh and spokes and hub; but parts array can include group? It says parts array of Object3D each unique non-empty name. We can include group and sub-meshes? At least 40 separate meshes. Need "including mainspring_barrel, mainspring..." maybe parts names. If barrel group named mainspring_barrel and contains meshes, fine. But "each with unique non-empty name". Need all parts array entries unique names. If submesh names unique.

Maybe build each wheel as a Group with a toothed rim mesh (ExtrudeGeometry shape with hole), spokes (3-5 boxes), hub cylinder. The group can be the named object "center_wheel", with userData. The rim itself maybe name "center_wheel_rim". Add to parts array? Need part array include named group? Could include group and submeshes, but names unique. At least 40 separate meshes. If we add groups too, no issue. But requirement "parts: array of THREE.Object3D, each with a unique non-empty name" could include groups. Better make all top-level components groups/meshes named. Then parts includes only top-level? But "At least 40 separate meshes" count scene meshes not parts? Could ensure.

Need moving rotations. If wheel group contains rim/spokes/hub and group rotates around y, fine. userData on group. Pinion group separate, rotates. For explode, group moves. Great.

However requirement each wheel/pinion part at positions. If wheel group at y level, its child meshes relative. For wheel group rotation, need initial child geometry centered at origin. Set group.position = (x,y,z). Then rotate group. Pinion group at same x,z but y different. Fine. For escape wheel, small.

Need shape toothed gear with spokes? We can create gear rim as shape with outer toothed contour and inner hole radius maybe radius*0.72. Extrude depth thickness 0.18. Then spokes as boxes from hub to rim at y? Wheel lies horizontal, extrude along y. Need create box geometry length etc and position y. But rotation around y will rotate all. Use groups. Each spoke box oriented radial. Need mesh with BoxGeometry(length, thickness, width) along x, positioned at x = length/2 from center. For 5 spokes rotated around y. Need hub cylinder. Use CylinderGeometry radius, height, radialSegments, but cylinder axis y by default. Good. For wheel rim, ExtrudeGeometry after rotateX(-PI/2) yields thickness along y from 0 to depth? Need align. Shape at y? We can create geometry and rotateX(-PI/2), then translate? Need extrusion thickness centered? Extrude from z=0 to depth; after rotate, y = z, so from 0 to depth. We can center by geometry.translate(0,-depth/2? Actually after rotate, y from 0 to depth. We can translate y -depth/2). We'll create helper gearGeometry(radius, teeth, thickness, innerRadius maybe). Extrude settings depth thickness, bevelEnabled true small bevel. Then rotateX(-PI/2), translate y -thickness/2. For wheel rim with inner hole, shape.holes. For solid pinion maybe no hole? Pinion small with leaves, can use toothed shape with center hole? Could use gearGeometry no inner hole? Extrude solid disc with teeth; but pinion separate small toothed part, okay. For pinions use shape with central hole maybe. Need no solid discs for wheels, pinions can be solid-ish.

Tooth profile. Need realistic involute-ish simplified. We can generate with alternating root/tip arcs. Need teeth count. For each tooth, angles. Use shape.moveTo at root radius etc. Need ensure shape closes. For N teeth, each tooth has maybe 4 points: root start, tip start, tip end, root end. Use angles. We can create shape points around. For tooth thickness at pitch maybe half. Need no self-intersect. Use root radius = radius - module*0.9? Addendum = module*0.9, dedendum = module*1.0. Pitch radius = module*teeth/2. Tip radius = pitch + module*0.8; root = pitch - module*0.9. For each tooth i:
angle center = i*2π/N.
half tooth angle at pitch = π/N (since tooth thickness half pitch). At tip maybe 0.55*π/N, root maybe 0.65*π/N. Points: root at center - 0.5*pitchAngle? Let's define angular pitch = 2π/N.
For each tooth:
a0 = i*pitch - 0.5*pitch (root start)
a1 = i*pitch - 0.30*pitch (tip start)
a2 = i*pitch + 0.30*pitch (tip end)
a3 = i*pitch + 0.5*pitch (root end)
But between teeth root arc. Add root point at a0 and a3. Need shape from root radius at a0, line to tip at a1, arc/line tip to a2, line to root at a3, then next tooth root start at a0 next. This yields teeth. Use lineTo. Good. For 15 teeth, fine. Need shape outer contour CCW. Points angle increasing. start at a0 for i=0. For each tooth: lineTo tip start, lineTo tip end, lineTo root end, then next root start. At end close. The inner hole must be opposite winding? THREE Shape holes should be clockwise? ShapeUtils handles? Typically holes Path. We can create hole path with absarc maybe clockwise? For circle hole, new THREE.Path(); absarc(0,0,inner,0,Math.PI*2,true) maybe. Need shape.holes.push(hole). Should work. For wheels, inner radius maybe radius*0.72. For pinions, maybe inner radius radius*0.25? Pinion with leaves. Use solid? Let's create hole small. But small pinion teeth radius 0.64, hole maybe 0.18. Fine. Need separate pinion part. userData leaves.

But gear geometry with bevel might be expensive but okay.

Need metal materials:
- brass: MeshPhysicalMaterial color 0xc9a24b, metalness 1, roughness 0.28, clearcoat maybe. Env map intensity.
- steel: color 0xc8ccd2, metalness 1, roughness 0.22.
- blued steel: color 0x1b3a6b, metalness 0.9, roughness 0.25.
- ruby: MeshPhysicalMaterial color 0x9e0b1f, transmission 0.4? transparent true, opacity .9, roughness .1, metalness 0, clearcoat 1, ior 1.76, thickness .5. Need transmission requires renderer? fine.
- gold chaton: brass.
- plate: rhodium/gilded. Use map perlage. MeshPhysicalMaterial color 0xd8c08a maybe metalness .9 roughness .35 map. Need map color. For perlage canvas. Could use bumpMap too maybe same texture. Use map and roughnessMap? Could create grayscale. Use map. Need UV mapping on extrude? ExtrudeGeometry UV generator maps x,y coordinates? Texture repeat maybe. Could set map.wrapS/T RepeatWrapping and repeat. But extrude UVs may be weird; okay. For plate top maybe use a thin cylinder/disc with CircleGeometry and map? But main plate shape extruded with map. Need top visible. Could add a separate top plate disc with perlage texture? But main plate as mesh. We can create plate group with base extruded + top disc? At least main_plate name. Maybe group. Need not overcomplicate. Use MeshPhysicalMaterial map. Extrude UVs for shape coordinates actual mm; set texture.repeat 0.1 maybe. Better create CanvasTexture and set wrap repeat; for shape geometry UVs are x,y coordinates (in units), so map repeat 0.15. For side maybe weird but okay.

- Geneva stripes for bridges: create canvas diagonal stripes. Use as map. Extrude bridge shape with bevel. Need shape maybe rounded rectangle with holes? Use Shape roundedRect? Could use shape with holes for jewels? Simpler bridge as extruded shape. Need "polished bevels (chamfered edges) on bridges" use bevelEnabled true, bevelSize .15, bevelThickness .1. Good.
- Engraved text on bridge: create canvas texture transparent with text, plane slightly above bridge. Need "UNITAS 6497 17 JEWELS SWISS MADE". Could use CanvasTexture with alpha; MeshBasicMaterial transparent, depthWrite false, polygonOffset. Add plane geometry, rotateX(-PI/2), position y. Text dark maybe. Need align.

- Screws heat-blued with slotted heads. Create screw group: cylinder shaft + head cylinder + slot as thin box dark? Use blued material. Names screw_1 etc. At least screws. Use CylinderGeometry. Slot can be a thin box on top. Need rotate? Head axis y. Good. Add 6-8 screws.

- Jewels: 17 ruby cylinders at pivots. Need names jewel_1...jewel_17. At pivots. Need positions list: barrel arbor, center, third, fourth, escape, pallet fork pivots (2?), balance (2?), maybe motion works, etc. Need 17 unique. We'll create list positions. Each jewel mesh cylinder radius .28 height .12, y maybe plate top + .1 or bridge bottom? Could be at pivot positions. Add gold chatons around some (torus? cylinder ring). Need chatons separate meshes named chaton_1... maybe. At least jewels.

- Balance wheel: group with rim (torus? or cylinder ring) and spokes, maybe screws around rim. Need balance wheel with screws. Create torus geometry? Torus lies in XY plane by default, hole axis z. Need horizontal wheel axis y. TorusGeometry(radius, tube, radialSegments, tubularSegments); rotateX(PI/2) to lie horizontal? Default torus in XY plane with axis z. RotateX(PI/2): axis z -> y? yes. Or use CylinderGeometry ring? Could create ring using Shape with hole extrude; but balance rim smooth. Use TorusGeometry radius 4.2 tube .35, rotateX(PI/2). Add 3 spokes boxes. Add screws small cylinders around rim, maybe 8, gold/steel. Group named balance_wheel. Balance staff maybe cylinder. Hairspring: flat spiral line/tube? Use THREE.BufferGeometry line? Requirement thin flat spiral. Could use TubeGeometry along spiral curve, radius .025, radialSegments 4. Need blued. But a 3D tube may be okay. Create custom Curve? Use THREE.CatmullRomCurve3 points of Archimedean spiral in x-z plane at y. TubeGeometry. Or use Line2? Simpler TubeGeometry. Need hairspring attached to stud. Group named hairspring. Position at balance axis, y above balance. Rotation? Hairspring breathes with balance? Requirement hairspring breathes (coils in/out) with balance. Need animate scale? Could scale hairspring group radially with balance angle? But exact state doesn't include hairspring. We can set scale = 1 + 0.03*sin? Use balance angle. But if group rotates with balance? Hairspring inner end rotates with balance, outer fixed. Could approximate by rotating group slightly? Need visible. Maybe animate hairspring scale based on balance angle: scale.setScalar(1 + 0.04 * Math.sin(balanceAngle?))? But balance angle is 1.2π sin(2π2.5t); use normalized sin. Could rotate hairspring by balance*0.15? But outer stud fixed. Hmm. We can have hairspring group scale pulsing and rotate small. Need not exact. But "hairspring breathes (coils in and out) with the balance". We can set hairspring.scale.setScalar(1 + 0.05 * Math.sin(2π*2.5*t)) and rotation.y = balance*0.08. But if group at balance axis. Fine.

- Pallet fork: shape with two pallet arms and fork. Need group with mesh. Create shape maybe extruded. Need rotate around y with pallet angle. Position at pallet axis. Need geometry centered at pivot. Use shape coordinates. Need two ruby pallet stones? Could add small red boxes at ends named pallet_stone_1/2 maybe. But parts array includes pallet_fork group. Need visible. Create shape with central hub and arms. Could use boxes and cylinders. But "pallet_fork" mesh? Could be group. Need rotate. We'll create group with extruded shape. Need design in x-z plane. Shape 2D x,y then rotateX(-PI/2). Coordinates. Pallet fork at position between escape and balance. Need orientation. Use group rotation.y = pallet angle. Geometry shape with arms along x maybe. Fine.

- Escape wheel: 15 teeth, radius .? module .16 => 1.2? Wait radius = module*teeth/2 = .16*15/2=1.2. Pinion radius .64. Good. Escape wheel small. Need visible. Add spokes maybe 5. It rotates -k*2π/30 = -12° per beat? Actually 2π/30 = 12° yes. Good.

- Barrel: group with toothed rim radius 5.76, maybe drum cylinder inside? mainspring_barrel as group? Need name. Could be gear wheel with closed drum? Real barrel is a drum with teeth. Use gear rim plus cylinder wall and lid. Mainspring inside visible? If lid covers, not visible. Could make barrel open? Maybe mainspring visible inside as spiral. Need mainspring_barrel group with toothed rim and maybe transparent? Could create barrel as ring/gear with no top? Add mainspring spiral inside. Need name mainspring_barrel group; mainspring separate mesh. Arbor separate. Barrel rotates with barrel angle? Mainspring maybe rotates? Arbor fixed? In hand-wound, barrel rotates, arbor fixed? Actually mainspring outer end attached to barrel, inner to arbor; when running barrel rotates relative arbor. We can rotate barrel group with barrel angle; mainspring maybe rotate slightly? Keep arbor fixed. Mainspring could rotate with barrel? But if group inside barrel, rotate same? Need visible. We can set mainspring rotation.y = barrel angle * 0.3 maybe. But exact state only wheels. Need okay.

- Ratchet wheel and click on top of barrel arbor? Ratchet wheel maybe at barrel axis, above. Crown/stem at side. Setting lever. Need positions.

- Motion works: cannon pinion at center axis above, minute wheel, hour wheel. Need 12:1. Need place minute wheel and hour wheel with meshing distances? Could simplify but visible. Need cannon pinion rotates minute angle? Actually cannon pinion carries minute hand, rotates 1 turn/hour. Minute wheel and hour wheel. Need hour wheel rotates hour angle. Need maybe minute wheel idler. Need positions and rotations. Need not exact tooth ratios? But requirement motion works 12:1. We can model cannon pinion (12 leaves?) driving minute wheel (e.g. 30) and hour wheel (e.g. 40?) Hmm. Need 12:1 from cannon to hour. Could set minute wheel as idler and hour wheel 12x? Let's design:
cannon pinion at center (0,0) radius maybe 0.8, 12 teeth? It rotates minute.
minute wheel at some axis distance = cannon radius + minute pinion? Wait cannon pinion drives minute wheel pinion? Motion works: cannon pinion (on center arbor) drives minute wheel; minute wheel drives hour wheel. Hour wheel rotates 1/12. Need ratio. Could choose minute wheel teeth 30, pinion 10? Then cannon pinion 12? Ratio cannon/minute? Let's derive. Cannon pinion (12 teeth) drives minute wheel pinion (10 leaves): minute wheel rotates -12/10 * minute = -1.2 minute. Minute wheel (30 teeth) drives hour wheel pinion? Hour wheel maybe 40 teeth with pinion 10? Ratio minute wheel/hour pinion = 30/10=3, hour = -minuteWheel/3 = 0.4 minute, not 1/12. Need total 1/12. Could choose minute wheel 30, hour pinion 30? 30/30=1, plus 12/10=1.2 => 1.2 not. Need product (cannon.teeth/minute.pinion)*(minute.teeth/hour.pinion)=12. Choose cannon 12, minute pinion 10 =>1.2; need minute teeth/hour pinion=10. Choose minute 40, hour pinion 4 =>10. So hour = minute/12. Good. But hour wheel with 40 teeth and pinion 4? Hour wheel is large ring gear with 40? Actually hour wheel has 40 teeth? Fine. But placement distances: cannon radius (module .16*12/2=.96) + minute pinion radius .8? =1.76. Minute wheel radius 3.2 + hour pinion radius .32 =3.52. Need axes close. Could fit. But center at origin, minute wheel at distance 1.76, hour wheel at distance 3.52 from minute. Hour wheel axis maybe offset. But hour hand should be centered at center axis? In real motion works, hour wheel is concentric with center? Actually hour wheel is a ring gear around center, cannon pinion inside, minute wheel between. Hour wheel axis same as center, not separate. Hmm. In watch, hour wheel is coaxial with center, cannon pinion inside; minute wheel idler meshes both. The hour wheel rotates around center. So hour wheel at center axis, radius large, with internal teeth? But our gear external. Could approximate with hour wheel at center, cannon pinion at center, minute wheel offset; but external gears cannot mesh coaxially. Need maybe use ring gear internal teeth. Too complex. Requirement "cannon pinion, minute wheel and hour wheel (motion works, 12:1) drive the hour hand." Could simplify by placing hour wheel at center with cannon pinion and minute wheel offset, but teeth not meshing? Need visible. Could model hour wheel as ring with internal teeth around center, cannon pinion inside, minute wheel idler between. Need custom internal gear shape? Could create ring gear with internal teeth using shape hole with toothed inner contour. That's possible. But maybe overkill. Need 12:1. Could make hour wheel ring gear internal teeth 40? Cannon pinion 12, minute wheel pinion? Let's design actual:
Cannon pinion 12 teeth at center, radius .96. It drives minute wheel pinion 10 leaves, radius .8, center distance 1.76. Minute wheel has 30 teeth radius 2.4. It drives hour wheel internal teeth 40? For internal mesh, center distance = hour pitch radius - minute wheel pitch radius? If hour wheel internal radius 4.0, minute wheel radius 2.4, distance 1.6, not 1.76. Need adjust. Could choose hour wheel internal teeth 48 radius 3.84, minute wheel 30 radius2.4, distance 1.44. Not match. Need center distances consistent with two meshes: cannon-minute distance 1.76; minute-hour internal distance = hourRadius - minuteRadius. If minute wheel center at 1.76 from center, hour ring radius must = 1.76 + minuteRadius = 1.76+2.4=4.16. Internal teeth 52 (module .16 =>4.16). Ratio minute/hour =30/52? For internal, ratio? The minute wheel drives hour ring; hour rotation = - minute * (minute teeth / hour teeth)? For internal gear, same direction? Actually internal gear rotates same direction as pinion? Need formula. Ratio magnitude 30/52. Total cannon/minute pinion 12/10=1.2, minute/hour=30/52=.577, product .692 not 12. Need hour/minute ratio 10. Need hour teeth = minute teeth/10? For internal, hour rotation = minute * minuteTeeth/hourTeeth. Need 1/12 total: (12/10)*(30/hourTeeth)=1/12 => hourTeeth=12*30*12/10=432 huge. Not feasible. Could choose minute wheel small teeth? Hmm.

Alternative use external gears and place hour wheel offset, but hour hand not at center? Could use hour hand at hour wheel axis, not center? But requirement hour hand likely center. But maybe can have hour wheel offset and hour hand at center via tube? Not realistic. Could cheat: model motion works as separate gears with correct ratios but hour wheel axis offset; hour hand at center? Hmm.

Maybe use a simplified motion works with cannon pinion at center, minute wheel idler, hour wheel at center as ring internal. Need ratio 12:1. Choose cannon pinion 12, minute pinion 10 => 1.2. Need minute wheel/hour internal ratio 10. For internal gear, ratio magnitude = minuteWheelTeeth / hourWheelTeeth. Need hourWheelTeeth = minuteWheelTeeth/10. But internal ring must have more teeth than minute wheel to enclose; impossible if hour teeth smaller. For external, ratio = minute/hour; need hour=minute/10, also smaller. But hour wheel could be small? In real, hour wheel is large ring with 40? Wait ratio maybe cannon pinion 12 drives minute wheel 30? Then minute wheel drives hour wheel 40? 12/30? Let's recall: cannon pinion 12, minute wheel 30, minute pinion 10? hour wheel 40? Ratio (12/10)*(30/40)=0.9 not 12. Maybe cannon pinion 10, minute wheel 30, hour wheel 40? Not.

Actually motion works: cannon pinion (12) drives minute wheel (30) -> minute wheel pinion (10) drives hour wheel (40)? Ratio 12/30 * 10/40? Hmm. Need 12:1 reduction. Typical: cannon pinion 12, minute wheel 36, minute pinion 12, hour wheel 36? (12/36)*(12/36)? no.

Let's not need actual meshing for motion works? Requirement visible and measured. But can approximate with a gear train that has 12:1 and place hour wheel at center? Need maybe use a planetary? Simpler: create cannon pinion at center, minute wheel offset, hour wheel at center with a large ring gear but choose tooth counts to satisfy ratio using external? Wait if hour wheel at center and minute wheel offset, they can mesh if hour wheel is internal ring. For internal gear, ratio hour = -? Let's derive: internal gear with N_h teeth, pinion N_p. If pinion rotates θ_p, internal gear rotates θ_h = θ_p * N_p/N_h? Same direction? For internal, yes same direction? Magnitude N_p/N_h. To get hour = minute/12, need N_p/N_h=1/12 => N_h=12*N_p. If minute wheel has 30 teeth, hour ring 360 teeth, radius 28.8 mm too big. If minute wheel has 10 teeth, hour 120, radius 9.6, possible? Minute wheel radius 0.8, hour ring radius 9.6, center distance hourR - minuteR =8.8. But cannon-minute distance must equal 8.8, too large for cannon pinion. Could place minute wheel far, but cannon pinion at center radius .96 + minute pinion .8=1.76, not 8.8. Could use a larger cannon pinion? Hmm.

Maybe use external hour wheel offset but then hour hand at hour wheel axis; not center. Could still have hour hand at center with a 12:1 gear hidden? But requirement "hour wheel ... drive the hour hand" not necessarily coaxial? Realism. Hmm.

Could cheat by making hour wheel a large ring at center with 120 teeth, minute wheel 10 teeth at distance 8.8 from center, but cannon pinion drives minute wheel? Cannon pinion at center radius maybe 8.0? Too large. Could use an intermediate? Not.

Maybe choose motion works not necessarily meshing distances? But user says "cannon pinion, minute wheel and hour wheel (the motion works, 12:1) drive the hour hand." Could be approximate. Need at least visible. We can create hour wheel at center with 40 teeth? and minute wheel offset; not exact 12:1? But state hour = minute/12. Visual rotation exact. Meshing not measured for motion works? The explicit placement rule only for going train. So we can place motion works visually plausible, not exact. Fine. Use cannon pinion at center, minute wheel offset, hour wheel at center? Need avoid overlap. Could make hour wheel as a ring around center, cannon pinion inside, minute wheel idler between. Use internal ring with 40 teeth? But ratio not 12. But hour wheel rotates hour angle exact. Visual okay. Need name hour_wheel, minute_wheel, cannon_pinion. Add userData maybe. Could use hour wheel as ring with internal teeth? Maybe not necessary. Could make hour wheel a large external gear at center, but cannon pinion also at center; they'd overlap. Better hour wheel as ring (annulus) with teeth on outside? Place minute wheel outside meshing with hour wheel external at distance hourRadius+minuteRadius; cannon pinion at center inside ring? Cannon pinion drives minute wheel? Distance cannon-minute = cannonR+minutePinionR; but minute wheel also meshes hour ring outside; geometry can be arranged. If hour wheel is a large external gear at center radius e.g. 4.0, minute wheel outside at distance 4.0+minuteWheelRadius? Then minute wheel not near cannon. Hmm.

Maybe motion works can be above going train, not critical. We'll create cannon pinion at center, minute wheel at offset 1.76, hour wheel as a ring around center with internal teeth (radius 4.0), minute wheel at distance 1.76 from center and radius 2.4; its outer edge at 4.16, close to hour ring inner 4.0, could mesh. Ratio not 12 but hour wheel rotation set hour angle. Fine. Need internal teeth shape. Could create hour wheel as ring with internal teeth using shape with hole toothed. Need custom. But maybe simpler: hour wheel as torus/cylinder ring with 40 small teeth boxes around inner? We can create a ring with teeth as separate boxes? But at least mesh. Could create hour wheel group with ring (Torus or extruded annulus) and 40 small tooth boxes on inner circumference. But group named hour_wheel. Good. But requirement "real toothed gears (extruded THREE.Shape with teeth)" for wheels? It says Wheels: real toothed gears (an extruded THREE.Shape with teeth, not plain cylinders). For going train wheels. Hour wheel could be ring with teeth boxes? Better use extruded shape with internal teeth. Could implement internalGearGeometry.

But maybe not needed. We can make hour wheel external at center with 40 teeth radius 3.2, and place cannon pinion not at center? But cannon pinion must at center. Hmm.

Let's focus on main requirements.

Need animation:
state(t) exact. Need k=floor(5*t), tau=k/5. balance=1.2π sin(2π2.5t). pallet=0.2*(k even?1:-1). escape=-k*2π/30. fourth=2π*tau/60. third=-fourth*fourth.pinion/third.teeth. center=2π*tau/3600. barrel=-center*center.pinion/barrel.teeth. second=fourth, minute=center, hour=minute/12. Return t etc. Need handle large dt. t can be any. step(dt) t += dt. If dt negative? likely positive. reset sets t=0 and angles 0. Need "every angle to 0" maybe set rotations. We'll implement reset t=0; applyState(0) sets rotations. Need state uses t. Need expose __watch with reset, step, state, paused, explode. Also maybe parts.

Need render loop calls step(min(delta,1/30)) when not paused. Use clock.getDelta? Need elapsed. Use THREE.Clock. In setAnimationLoop((time)=>{ const dt = Math.min(clock.getDelta(),1/30); if(!paused) step(dt); updateVisuals(); controls.update(); renderer.render(scene,camera); if(!ready){...}}). Need first frame ready after render. Use let firstFrame=true. After render set __ready true. Need initial assembled running.

Need explode(f): f in [0,1]. Applies view at once (only E key and button animate). So explode(f) should set positions immediately. E key/button animate between assembled/exploded. Need maintain targetExplode and current? The function explode(f) applies immediately. For E animation, we can animate a variable from current to target over time in render loop, calling applyExplode(current) each frame. But requirement "It applies the view at once (only the E key and the button animate)." Means explode(f) immediate; E/button animate. Need implement. Need button? Page no HTML, but can create DOM button? "key E (and a button)" Need button. We can create a button element appended to body, styled. Page has no other HTML initially; JS creates. That's allowed? Probably. Need not external. Add button "Explode (E)". On click toggle target and animate. Key E toggles. Need ensure button not interfering with canvas? Position fixed. Fine. Also maybe pause button? Not required. Could add. But "page has no other HTML" means no static HTML; dynamic okay. We'll create button. Need maybe label overlay? Use sprites.

Need orbit controls. Import OrbitControls. Set target maybe (0,0,0), camera position (0, 30, 26) looking down. Movement radius 18. Need close enough. Maybe camera (0, 28, 22) fov 35. OrbitControls enableDamping. Need min/max distance.

Need lighting: key directional/spot, fill, rim. Use Hemisphere? Studio macro. Key SpotLight or DirectionalLight with shadows. Soft shadows. Use PCFSoftShadowMap. Key DirectionalLight (5,20,10) intensity 3? Three r155 physically correct lights? Need use intensity. Add fill DirectionalLight (-10,8,-5) intensity 1.2. Rim SpotLight behind. Add ambient? Environment provides. Dark background 0x050505. Fog maybe. Ground? No external. Could add circular dark plane under movement? But movement itself. Add shadow catcher? Maybe not.

Need environment map with RoomEnvironment. Use PMREMGenerator. `const env = pmrem.fromScene(new RoomEnvironment(), 0.04).texture; scene.environment = env;` Need RoomEnvironment import. Dispose? fine.

Need procedural textures. Canvas creation. Need no external fonts; use `bold 40px Arial` etc. Canvas text. For engraved text, canvas 1024x256, transparent, draw text dark gray with slight highlight. Use MeshBasicMaterial map transparent, color? Maybe map includes alpha. Need plane. For labels, create canvas 256x64 with text, SpriteMaterial. Need label near each main part. Use sprites with canvas textures. They always face camera. Need maybe scale. Add to scene. Names? labels not parts? Could be. Need "A text label near each main part". We'll create labels for mainspring_barrel, center_wheel, third_wheel, fourth_wheel, escape_wheel, pallet_fork, balance_wheel, hairspring, balance_cock, crown, ratchet_wheel, main_plate. Use canvas texture. Need labels follow explode? Could attach to part? If label sprite added as child of part group, it moves and rotates? Sprite child of rotating group would rotate? Sprites always face camera but position rotates. Better create label sprites separately and update positions based on part world position? Simpler attach to part group at local offset; but if group rotates, label orbits. Not ideal. Could create label objects in scene and update each frame to part world position + offset. Need maintain map. But labels not required to move? "near each main part" likely. We can attach labels to a non-rotating anchor? For each part group, add label as child? If group rotates, label rotates around axis; but small offset maybe. Better create labels as scene sprites and update positions from part.getWorldPosition plus y offset. Need store label entries. But explode moves parts, labels follow. Good. Need if part group rotates, world position of group origin unchanged. Use group position. For labels, update position = part.position + (0, labelHeight, 0) maybe plus x offset. But if part is child? All parts top-level. Good. Need labels for main parts. Use `labelSprites` array with target object and offset. Update each frame. Need label text maybe. Use canvas.

Need part hierarchy. We'll create root group `movement` maybe. But parts array should include objects. If parts are children of movement, their positions local. Explode directions computed from assembled positions relative to center. Need apply. If movement group at origin, fine. Could add all parts to scene directly. Simpler. But maybe group for rotation? We can add to scene. Need labels.

Need unique names. Need ensure every object name unique. We can use helper `register(obj,name)` sets name and pushes to parts if not already. Need if group contains child meshes with names. We need at least 40 separate meshes. We'll have many. Need avoid duplicate names. Use counters.

Need create parts:
1 main_plate (mesh or group)
2 barrel bridge? bridge_barrel
3 train bridge
4 balance cock
5 mainspring_barrel (group)
6 mainspring (mesh)
7 arbor (mesh)
8 center_wheel (group)
9 center_pinion (group)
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
26 minute_wheel
27 hour_wheel
28-44 jewels 1-17
45+ screws 1-8
46 chatons maybe 5
47 pallet stones
48 balance staff
49 hands (minute_hand, hour_hand, second_hand)
50 labels? not parts maybe.
Need at least 40 meshes; yes.

Need create geometry and materials. Need maybe use groups for wheels. Each group has multiple meshes; parts array includes group, but "at least 40 separate meshes" scene has many. Need maybe include all child meshes in parts? Could register groups only; but requirement parts array includes named parts. Fine. But "At least 40 separate meshes, with unique names, including..." If parts array has groups, maybe they count Object3D not meshes. To be safe, include all meshes in parts array too? But then parts array length >. Need unique names. We can register every mesh and group. But explode applies to all, including child meshes? If child meshes are in parts and we move them individually, would break group. So only top-level parts should be in parts array? Could include all top-level groups/meshes. "At least 40 separate meshes" maybe they inspect scene traverse. We'll have >40 meshes. Need each with unique name. We'll name child meshes unique. Parts array top-level. But requirement "parts: array of THREE.Object3D, each with a unique non-empty name" satisfied. At least 40 separate meshes in scene. Good.

Need ensure all top-level parts names unique and non-empty. Use names.

Need placement and explode. For each top-level part, store `basePosition` clone and `explodeDir` normalized from center (x,z) plus y? "moved away from centre, along its own direction". For parts at center (center wheel, cannon pinion, hands) direction zero; need assign custom direction (e.g. up) to separate. For all, compute dir = (x, 0.4? z) normalized; if length small use (0,1,0). For parts at same axis, wheel and pinion same direction. For exploded, move by distance maybe 12-18 * f. Need "clearly separated". Use per-part distance maybe 10 + radius? We can set `explodeDistance = 12 + (index%5)*2` or based on radius. Need not collide. For plate maybe move down? Main plate should maybe stay? "every part moved away from centre" including plate? Could move plate down slightly. But if plate moves, jewels etc. Hmm. Exploded view should show all. We can move plate down (0,-8,0) and bridges up. But "every part moved away from centre along own direction". For plate at center, direction (0,-1,0). Good. For center wheel at center, direction (0,1,0). For hands, up. For screws, radial plus up. Need apply.

Need base positions. For each part, position set. For groups with children, group position. For meshes with geometry centered? Need set position. For plate geometry shape centered? We'll create plate mesh with geometry centered at origin and position (0,0,0). For bridges positions. For wheels group at axis. For hands groups at axis. For screws positions. For jewels positions.

Need wheel group construction:
`createWheel(name, teeth, module, thickness, material, spokes=5, hubRadius, rimInnerFactor=0.72)` returns group. Group userData = {teeth, pinion:??, radius, pinionRadius}. But pinion separate. Need wheel userData includes pinion leaves and pinionRadius. For each train wheel, set after pinion creation. Could create wheel and pinion with known. `wheel.userData = { teeth, pinion: pinionLeaves, radius, pinionRadius }`. Need radius = module*teeth/2, pinionRadius = module*pinionLeaves/2. Use same module per mesh? For each mesh maybe module .16. Good.

Need create pinion group `createPinion(name, leaves, module, thickness, material)`: gear geometry radius module*leaves/2, teeth leaves, thickness maybe 0.22, spokes? no. Add hub maybe. Group. userData {leaves, radius}. For train wheel pinion data in wheel.

Need gear geometry with teeth and optional inner hole. For wheel rim: inner radius = radius*0.68 maybe. But for small escape radius 1.2, inner .8. Spokes length = inner? Need create spokes from hub to inner radius. Use BoxGeometry(length, thickness*0.8, width). For each spoke angle, position at (cos*length/2, 0, sin*length/2) and rotation.y = -angle? Need BoxGeometry length along x, width along z. To orient radial in x-z plane, rotation.y = -angle? A vector along x rotated by y angle: x' = cos(angle)*x + sin(angle)*z? Three rotation y: x' = cos*x + sin*z, z' = -sin*x + cos*z. For local x axis, world direction (cos, 0, -sin). If want direction angle θ in x-z with x=cosθ,z=sinθ, need rotation.y = -θ. So set rotation.y = -angle. Position = (cosθ*length/2, 0, sinθ*length/2). Good.
Hub cylinder radius hubRadius, height thickness*1.2. Add maybe center hole? Cylinder solid. Fine. For wheel rim geometry, extrude with hole. Need top/bottom. Use material.

Need bevel on gear? Extrude bevel small. Good.

Need shape for wheel rim with hole. Use `gearShape(radius, teeth, module, innerRadius?)`. For outer contour. For hole, if innerRadius >0, create Path absarc. Need shape.holes.push. For pinion, maybe innerRadius = radius*0.25. For wheel rim, innerRadius = radius*0.68. For barrel, maybe inner radius? Barrel is drum, maybe use gear rim with inner radius radius*0.75 and add drum cylinder? Mainspring visible. Could make barrel group with toothed rim (ring) and bottom/top? Maybe no top. Add a thin cylinder wall? Use CylinderGeometry openEnded? Could create `CylinderGeometry(radius*0.95, radius*0.95, thickness*2, 64,1,true)` with brass, but side. Add bottom disc? Mainspring inside. But if top open, visible. Real barrel has lid; but for visibility, open. Could add a transparent? Hmm. Maybe barrel as gear rim + drum wall (open) + mainspring inside. Name mainspring_barrel group. Good.

Need mainspring spiral. Create flat spiral ribbon. Use TubeGeometry? For ribbon, use custom BufferGeometry with two edges? Simpler use `THREE.Line` with LineBasicMaterial? But line width 1, not realistic. Use TubeGeometry with small radius .04, blued steel. Spiral in x-z plane at y. Need points: for i 0..N, angle = i*0.35, r = r0 + (r1-r0)*i/N. x=r cos, z=r sin. y=0. Use CatmullRomCurve3. TubeGeometry(curve, 200, 0.035, 4, false). This is a thin tube, okay. Name mainspring. Add to scene at barrel axis y. Need rotate? If group at barrel axis, mainspring mesh position maybe y. Could create mesh geometry centered around origin and position at barrel axis. Set rotation? Mainspring should rotate with barrel? We'll set rotation.y = barrel angle? But geometry spiral not centered? It is centered. Fine.

Need arbor: cylinder radius .35 height 3, at barrel axis. Name arbor. Maybe fixed. Add square? Fine.

Need ratchet wheel: gear with 40 teeth? At barrel axis above. Name ratchet_wheel. It rotates? In hand-wound, ratchet wheel fixed? Actually ratchet wheel on barrel arbor, click. Could rotate with barrel? Maybe not. We'll set rotation.y = barrel angle? Hmm. It is on arbor, arbor fixed? Ratchet wheel maybe rotates when winding, not running. Keep static or slight. Need part. Use gear radius 2.4, 30 teeth. Position at barrel axis y=4.5. Add click near.

Need crown/stem at side. Stem cylinder along x? Movement x-z plane, crown at side maybe x=-18, z=0. Stem along x from -14 to -18. Cylinder axis y by default; rotate z=PI/2 to align x. Crown cylinder axis x? Use CylinderGeometry radius 1.2 height 1.5, rotate z=PI/2, position (-18,1,0). Add knurling? Could add torus? Maybe simple. Name crown. Stem cylinder radius .25 length 6, rotate z=PI/2. Setting lever near stem. Click near ratchet. Need.

Need bridges: main plate + barrel bridge + train bridge + balance cock. Need shapes with Geneva stripes. Create extruded rounded shapes with holes? Use Shape rounded rectangle or custom. Need positions. Plate radius 18.5. Bridges maybe cover parts. But if bridges cover wheels, visibility? Need cutouts? Could make bridges as narrow arms over axes, not full cover. Real 6497 has bridges. Need visible. Use shapes with holes maybe. Could create bridge as rounded rectangle from barrel to center etc. But if too much covers. We can make three bridges:
- barrel bridge: rounded rectangle over barrel and ratchet, at y=5.0.
- train bridge: curved arm over center/third/fourth/escape, at y=4.2.
- balance cock: over balance at y=5.5.
Need not cover too much. Use extruded shapes with bevel, Geneva texture. Add screws/jewels on top.

Need balance cock shape: maybe a curved arm from edge to balance center. Use shape with rounded rectangle/ellipse. Position at balance axis? If geometry centered at balance axis and extends to edge. Could create shape in x-y then rotate. Need place. Simpler use a rounded box (BoxGeometry with bevel? Extrude shape). Use `roundedRectShape(width, depth, radius)` and extrude. For balance cock, shape length 8, width 3, centered at balance axis? It extends. Position at balance axis, maybe rotate y. Add jewel at balance center. Good.

Need main plate with perlage. Create shape circle radius 18.5 with holes for axes. Extrude depth .8 bevel. Use material with map. Need top surface maybe. Add `main_plate` mesh. Need maybe plate at y=0.0, thickness .8. Jewels at y=1.0. Wheels above. Need coordinate y levels. Let's define:
plate top y=0.4 maybe. Plate mesh centered at y=0? Extrude depth .8, after rotate and translate center? We'll set geometry centered y=0. Plate top y=0.4. Jewels at y=0.55.
Barrel wheel y=1.2 (barrelY)
center pinion y=1.2 (same as barrel) but center wheel y=1.8
third pinion y=1.8, third wheel y=2.4
fourth pinion y=2.4, fourth wheel y=3.0
escape pinion y=3.0, escape wheel y=3.6
Pallet fork y=3.8
Balance wheel y=4.2
Hairspring y=4.8
Bridges maybe y=5.2, balance cock y=5.8. But if bridges above wheels, cover. Need maybe y=4.8? Hmm. Real bridges above wheels. But camera from above sees bridges, wheels partially hidden. Need movement visible. Could make bridges narrow. Or set bridges at y=5.0 and wheels below, but still visible through gaps. Fine.
Cannon pinion y=4.0? Motion works above center. Minute wheel y=4.2, hour wheel y=4.4. Hands above y=6.0. But balance cock maybe. Need hands visible. Center hand at y=6.2. Second hand at fourth axis y=6.0. Hour hand y=6.0. They rotate. Need not collide.

Need center wheel at origin, radius 6.4. Barrel at (-6.72,0,0) radius 5.76. Third at (7.2,0,0) radius 6.0. Fourth at? Need choose. If third at (7.2,0,0), fourth at angle maybe 120° from third relative? Need distance 6.8. Let's choose fourth at (7.2 + 6.8*cos(120°), 0, 6.8*sin(120°)) = (7.2-3.4, 0, 5.889) = (3.8,0,5.889). Escape at fourth + 7.04 direction maybe angle 200°? Need near balance. Balance maybe at (-8,0,7)? Let's design. Need escape near pallet/balance. If fourth at (3.8,5.89), escape maybe at (-2.5,0,9.5) distance from fourth sqrt(6.3^2+3.6^2)=7.26. Need exact. Use angle 210° from fourth: vector (-6.1,-3.52) => escape (-2.3,0,2.37). That is near center, not edge. Hmm.

Let's map coordinate: x right, z down? Camera from +z? We can choose. Need chain not overlap. Let's use polar:
center (0,0)
barrel at angle 180° distance 6.72 => (-6.72,0)
third at angle 0° distance 7.2 => (7.2,0)
fourth from third at angle 120° distance 6.8 => (3.8,5.89)
escape from fourth at angle 210° distance 7.04 => (-2.3,2.37)
This puts escape near center-left, balance maybe at (-8,0,7) distance from escape ~7.4. Pallet between escape and balance. Could work. But escape wheel radius 1.2 at (-2.3,2.37) near center wheel radius 6.4 at origin; distance 3.3, overlap? Different y levels. Fine.
Balance at (-8,0,7) radius 4.2. Distance to escape sqrt(5.7^2+4.63^2)=7.35. Pallet at midpoint maybe (-5.2,0,4.7). Good. Movement radius 18.5. Barrel at -6.72, radius5.76 extends to -12.48. Balance at -8,7 radius4.2 extends to -12.2, z11.2. Plate radius 18.5. Good.

But fourth at (3.8,5.89) radius6.0 extends to z11.89, x9.8. Fine. Third at 7.2 radius6 extends x13.2. Plate 18.5. Good. Escape at -2.3,2.37. Fine.

Need center wheel radius 6.4; third pinion at 7.2 radius .8; center wheel teeth mesh at x=6.4? Center wheel outer radius 6.4, third pinion inner? Distance 7.2, sum radii 7.2. Good. But third wheel radius 6.0 at x=7.2 extends left to 1.2, overlapping center wheel (radius6.4) in xz but different y. Fine.

Need barrel to center: barrel radius 5.76 + center pinion .96 =6.72. Barrel at -6.72. Good.

Need fourth to escape: fourth radius 6.4 + escape pinion .64 =7.04. Good.

Need third to fourth: third radius 6.0 + fourth pinion .8 =6.8. Good.

Need gear ratios:
barrel 72, center 80 pinion12, third75 pinion10, fourth80 pinion10, escape15 pinion8. Check (center.teeth/third.pinion)*(third.teeth/fourth.pinion) = (80/10)*(75/10)=8*7.5=60. fourth.teeth/escape.pinion=80/8=10. barrel/center pinion=72/12=6. Good. Escape 15. Great.

Need `center(t)=2π*tau/3600` (1 turn/hour). But with ratio 60, fourth = 60*center = 2π*tau/60. Good. third = -fourth*fourth.pinion/third.teeth = -fourth*10/75 = -fourth*0.1333. But also center drives third pinion: center wheel 80 / third pinion10 =8, third = -center*8 = -8*center. Since fourth=60 center, third=-0.1333*60 center=-8 center. Good. Barrel = -center*center.pinion/barrel.teeth = -center*12/72=-center/6. Good.

Need update rotations:
- barrel group rotation.y = state.barrel (but if group contains mainspring? mainspring separate). 
- center wheel group rotation.y = state.center.
- center pinion group rotation.y = state.center? Wait center pinion is driven by barrel, so it rotates with center wheel? The center pinion is on same axis as center wheel, so yes rotates center angle. But center pinion meshes with barrel; barrel rotates -center/6; ratio barrel/center pinion =72/12=6, opposite. Good.
- third wheel group rotation.y = state.third.
- third pinion group rotation.y = state.third? Wait third pinion is on same axis as third wheel, driven by center wheel. Yes rotates third angle. But center wheel drives third pinion; center wheel angle center, third pinion angle third. Ratio center.teeth/third.pinion=80/10=8, third=-8 center. Good.
- fourth wheel rotation = state.fourth.
- fourth pinion rotation = state.fourth? Wait fourth pinion is driven by third wheel, on same axis as fourth wheel. Yes rotates fourth angle. Third wheel drives fourth pinion; third angle * third.teeth/fourth.pinion = third*75/10 = -7.5 third? Since third=-8 center, fourth=60 center. -7.5*(-8)=60. Good.
- escape wheel rotation = state.escape.
- escape pinion rotation = state.escape? Wait escape pinion is driven by fourth wheel, on same axis as escape wheel. Yes rotates escape angle. Fourth wheel drives escape pinion; fourth*80/8=10 fourth. Escape = -10 fourth? state.escape = -k*2π/30. fourth=2π*tau/60 = 2π*(k/5)/60 = k*2π/300. -10*fourth = -k*2π/30. Good.
- pallet fork rotation.y = state.pallet.
- balance wheel rotation.y = state.balance.
- hairspring maybe scale/rotation.
- hands: second hand at fourth axis rotation.y = state.second? Need orientation. Minute hand at center rotation.y = state.minute. Hour hand at center rotation.y = state.hour. But if hand geometry points along +x, rotation y positive rotates clockwise? In x-z plane, positive y rotation maps x to -z? Actually standard. Doesn't matter. Need second hand at fourth axis. 
- cannon pinion rotation.y = state.minute? Cannon pinion on center axis rotates minute. 
- minute wheel rotation maybe -state.minute * cannon teeth/minute pinion? But state only minute. Could set rotation.y = -state.minute * (12/10) maybe. Hour wheel rotation = state.hour. Need visual. But requirement "Rotate every wheel, pinion, the fork, the balance and the hands with the angles from state()" It says every wheel, pinion. For motion works, use state minute/hour. We can set minute wheel = -state.minute * 1.2, hour wheel=state.hour. But "with angles from state()" maybe okay. For going train exact. Need cannon pinion = state.minute. Minute wheel = -state.minute * (12/10). Hour wheel = state.hour. But if hour wheel is ring, rotate. Good.

Need maybe ratchet wheel rotation? Not in state. Could set 0 or barrel? "every wheel" includes ratchet? It is a wheel. Could rotate with barrel? Ratchet wheel on arbor maybe not. Set rotation.y = state.barrel? Hmm. It might be okay. Click static. Setting lever static.

Need `state()` returns angles not wrapped. Our state uses t. Need if t large, k floor. JS numbers okay. Need exact formulas. Need use Math.PI. `const k = Math.floor(5 * t); const tau = k / 5;` For negative t? floor works. balance uses t. pallet even? `k % 2 === 0` for negative? -1 %2 = -1 not 0; even check `Math.abs(k % 2) === 0` or `k % 2 === 0`. For negative even -2%2=-0 equals 0 true. Fine.
Return object.

Need reset: t=0; applyState(state())? But state uses t. Need set rotations. Could call updateFromState. Also reset explode? Not specified. Maybe not. Reset only time/angles. Need "every angle to 0" maybe also explode? No. We'll set t=0 and update visuals. Need if paused? no.

Need step(dt): t += dt; maybe update visuals? The render loop calls step then update. But external step should update? Could call applyState? It might be okay. But if paused and step called? Not. We'll have step just t += dt; maybe updateVisuals? But render loop also. To ensure immediate, call updateVisuals? But updateVisuals uses state. Could. But if step called large, fine. Need no recursion. We'll implement `step(dt){ t += dt; updateVisuals(); }`. But render loop calls step then updateVisuals again; okay. Or step only t. The requirement "step(dt): advances simulated time". Fine.

Need explode(f): clamp 0..1; currentExplode=f; applyExplode(f); maybe update labels. Need E animation: targetExplode = currentExplode <0.5?1:0; `explodeAnimating=true`. In render loop, if animating, currentExplode = damp? Use elapsed. Need use delta. `currentExplode += (target-current)*Math.min(1, dt*6)`? But requirement only E/button animate. Use time-based. When close set. Need applyExplode each frame. But if user calls explode(f), set animating false. Need button text maybe. E key toggles. Need prevent when typing? no.

Need labels. Create label sprites. Need canvas texture. Use `document.createElement('canvas')`, 2d context. Need no external. For text, use `ctx.font = 'bold 28px Arial'`. Need high resolution. Sprite scale maybe (4,1,1). Need position offset. For labels, create sprite material with map, transparent, depthTest false? If depthTest false, always visible. But may clutter. Use depthTest true? Maybe false for readability. Set renderOrder 10. Need labels near main parts. Need update positions. For each label target, offset maybe (0, 2.5, 0) plus x? Use part.position plus offset. But if part is group at axis, label above. For plate, label at (0,1,0). Need not rotate. Use sprite.position.copy(target.position).add(offset). But if target is child? top-level. Good. Need labels for main parts. Could also add label for "UNITAS 6497" on bridge? Engraved text.

Need procedural textures:
1. `makePerlageTexture()`: canvas 512. Fill base color? For map, color. Draw overlapping circles with radial gradients. Need tileable? Use repeat. Draw circles in grid with offset. Use rgba. Need map. Use CanvasTexture, wrap repeat, repeat maybe (4,4). colorSpace SRGB. For roughnessMap maybe grayscale. Could use same map as bumpMap? Maybe.
2. `makeGenevaTexture()`: canvas 512. Fill base. Draw diagonal stripes with gradient. Use repeat. For bridges. Need maybe map and roughnessMap. Use `CanvasTexture`.
3. `makeEngravingTexture(text)`: canvas 1024x256 transparent. Draw text. Use MeshBasicMaterial map transparent. Need plane.
4. `makeLabelTexture(text)`: canvas 512x128, rounded rect background, text. SpriteMaterial.
5. Maybe `makeBrushedTexture()` for steel? Could use procedural roughness map. Not necessary.

Need materials:
```
const brass = new THREE.MeshPhysicalMaterial({ color: 0xc9a24b, metalness: 1.0, roughness: 0.28, clearcoat: 0.4, clearcoatRoughness: 0.2, envMapIntensity: 1.2 });
const steel = ...
const blued = ...
const ruby = new THREE.MeshPhysicalMaterial({ color:0x9e0b1f, metalness:0, roughness:0.08, transmission:0.35, thickness:0.4, ior:1.76, clearcoat:1, transparent:true, opacity:0.95 });
const plateMat = new THREE.MeshPhysicalMaterial({ color:0xd8c08a, metalness:0.9, roughness:0.35, map: perlage, bumpMap: perlage, bumpScale:0.02, envMapIntensity:1.0 });
const bridgeMat = ... map geneva.
```
Need transmission with transparent maybe. For ruby, if transmission >0, need `transparent: true`? Three handles. Fine.

Need shadows: meshes cast/receive. For small parts, castShadow true. Renderer shadowMap enabled. DirectionalLight castShadow, mapSize 2048, camera bounds. Need soft. Use `renderer.shadowMap.type = THREE.PCFSoftShadowMap`. Need maybe `renderer.toneMappingExposure=1.1`.

Need scene background dark. Maybe add large circle plane under with dark material? Could add `shadowPlane` but not part? Use `MeshStandardMaterial color 0x050505 roughness 1`. But movement plate covers. Add ground at y=-1.0, receiveShadow. But if camera above, dark background. Fine. Not in parts.

Need camera and controls. Camera position (0, 26, 24) maybe. Movement radius 18.5. FOV 35. At distance ~35, vertical view ~2*35*tan17.5=21.9, too small. Need distance ~50. Camera (0, 34, 30), distance 45, vertical 28. Good. But close enough? Teeth module .16, small. Need see. Maybe camera (0, 28, 26), fov 40, distance 38, vertical 27.6. Movement diameter 37, may crop. Need camera (0, 38, 34), fov 38, distance 51, vertical 35. Good. But close enough? Could zoom. Set controls minDistance 15 max 80. Initial (0, 34, 30). Maybe movement fits. Let's compute fov 38, distance sqrt(34^2+30^2)=45.3, vertical 2*45*tan19=31.1, horizontal depends aspect 16:9 =>55. Movement 37 fits. Good. Camera from above/front. Use (0, 34, 30). Target (0,1,0). Good.

Need coordinate labels. Fine.

Need build parts with names. Need careful TypeScript strict. Avoid implicit any. Use types. Need no unused? tsc strict doesn't error unused unless noUnusedLocals? Not specified. But compile with strict. We can have unused. Need ensure all variables typed.

Need imports:
```
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
```
Need maybe `import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';` Could use for bridges? But no need. Avoid.

Need DOM types available. tsconfig likely DOM. Fine.

Need `window as any` exposures. Need `(window as any).__watch = watch;` etc.

Need `renderer.setAnimationLoop`. Need first frame. `let firstFrame = true;` in loop after render if firstFrame set ready true. Need `__ready` after first frame. Good.

Need `renderer.domElement` append to body. Need style. `renderer.domElement.style.display='block';` etc. Need body margin 0? Can set `document.body.style.margin='0'; document.body.style.overflow='hidden'; document.body.style.background='#050505';` That's DOM style not HTML. Fine.

Need button. Create `const button = document.createElement('button'); button.textContent='Explode (E)'; ... document.body.appendChild(button);` Need style. Also maybe pause button? Not required but could. But "key E (and a button)" only explode. Add one. Need keydown listener. `window.addEventListener('keydown', (e)=>{ if(e.key==='e'||e.key==='E'){ toggleExplode(); } });` Need prevent? no.

Need labels maybe DOM? Use sprites.

Need build order. Let's design code structure:

- Setup renderer, scene, camera, controls, lights, environment.
- Materials/textures.
- Helper functions:
  - `makeGearShape(radius, teeth, module, innerRadius)` returns Shape.
  - `makeGearGeometry(radius, teeth, module, thickness, innerRadius)` returns ExtrudeGeometry.
  - `createWheel(name, teeth, module, thickness, material, spokes, hubRadius, innerFactor)` returns Group.
  - `createPinion(name, leaves, module, thickness, material)` returns Group.
  - `createCylinder(name, radius, height, material, segments=32)` returns Mesh.
  - `createScrew(name, position)` returns Group? Need unique names. Could create group with meshes named `${name}_head`, etc. But parts array includes group. Need at least meshes. Fine.
  - `createJewel(name, position)` returns Mesh.
  - `createChaton(name, position)` returns Mesh (Torus?).
  - `addPart(obj,name)` sets name and parts push, base position, dir, distance. Need if obj is Group with position. For top-level.
  - `createLabel(text,target,offset)`.
- Build plate, bridges, wheels, etc.
- Build hands.
- Build labels.
- Define watch object and functions.
- Animation loop.

Need manage parts array and base positions. `interface PartRecord { object: THREE.Object3D; base: THREE.Vector3; dir: THREE.Vector3; distance: number; }` But parts array exposed should be Object3D[]. Keep `const parts: THREE.Object3D[] = [];` and `const partRecords: PartRecord[] = [];` `addPart(obj,name)` sets name, parts.push(obj), records push with base clone. Need compute dir after position set. For center parts, dir zero. Use `const dir = new THREE.Vector3(obj.position.x, 0.35, obj.position.z); if (dir.lengthSq()<0.0001) dir.set(0,1,0); dir.normalize();` But for plate at 0, dir up? We want plate down. Could pass custom dir. `addPart(obj,name, customDir?, distance?)`. For plate custom (0,-1,0). For center wheel custom (0,1,0). For screws radial. For parts at same axis, same dir. Need distance. Default `10 + (parts.length % 5)*1.5`. But for large plate maybe 8. For small jewels maybe 14. Need clearly separated. Could set distance based on object's bounding sphere? Simpler: `distance = 10 + (parts.length % 6) * 2`. For plate 6. For center 14. For hands 18. Need not too far. Exploded view camera maybe need zoom out? Not required. Could set max distance 80. Exploded parts may go beyond view. Need maybe distance 8-14. Movement radius 18; exploded parts at radius 18+12=30, camera view 31 vertical, may crop. Could increase camera? Or use distance 8. Need clearly separated. Use distance 8 + (index%5)*1.5 => 8-14. Exploded radius up to 32. Camera vertical 31, maybe crop. Could adjust camera on explode? Not required. Could set camera farther initial (0,40,34) vertical 37. Movement 37 fits exactly. Hmm. Use camera (0,42,36), fov 40, distance 55, vertical 40. Exploded 64 diameter maybe crop. But okay. Maybe explode distance 6-10. "clearly separated" with 6 mm enough? Parts radius up to 6, separation 6. Use 8. Let's use distance 8 + (index%4)*1.5 (8-12.5). Exploded radius 30.5. Camera vertical 40. Good. Set camera (0,40,34), fov 40. Distance 52.5, vertical 38.2. Movement diameter 37 fits. Exploded 61 may crop. Could set camera (0,46,40), fov 42, distance 61, vertical 46.8. Movement smaller but okay. Need close enough to see teeth? Could zoom. Maybe initial (0,36,30) and user can zoom. Exploded maybe crop but okay. Hmm.

Need maybe animate camera? Not required. Keep.

Need `applyExplode(f)`:
```
for (const rec of partRecords) {
  const p = rec.base.clone().addScaledVector(rec.dir, rec.distance * f);
  rec.object.position.copy(p);
}
```
But if object has rotation, position only. For groups with child meshes, fine. For labels, update.

Need base positions for objects that are groups with position. For child meshes not in records. Good.

Need `explode(f)` clamp and set currentExplode, apply. Also maybe update button text. Need `let currentExplode=0; let targetExplode=0; let explodeAnimating=false;`
`function setExplodeImmediate(f){ currentExplode=clamp; target=current; explodeAnimating=false; applyExplode(current); }`
`function toggleExplode(){ targetExplode = currentExplode < 0.5 ? 1 : 0; explodeAnimating=true; }`
In loop: if explodeAnimating { const speed=4; currentExplode += (target-current)*Math.min(1, dt*speed); if(Math.abs(target-current)<0.001){current=target; explodeAnimating=false;} applyExplode(current); }`
Need "only E key and button animate" yes.

Need updateVisuals:
```
const s = state();
barrelGroup.rotation.y = s.barrel; ...
hairspring.scale.setScalar(1 + 0.04 * Math.sin(2*Math.PI*2.5*t)); // but t from state? state returns t.
hairspring.rotation.y = s.balance * 0.05;
...
```
Need if hairspring group has geometry centered. Scaling group scales around origin. Good.
Need maybe mainspring rotation? `mainspring.rotation.y = s.barrel * 0.6;` But mainspring mesh position at barrel axis, geometry centered. Fine.
Need ratchet wheel rotation? `ratchet.rotation.y = s.barrel * 0.2` maybe. But ratchet is on arbor; okay.
Need click? static.
Need cannon pinion rotation = s.minute. Minute wheel rotation = -s.minute * (12/10) maybe. Hour wheel = s.hour. But if hour wheel is ring with internal teeth, rotate. Good.
Need second hand at fourth axis. `secondHand.rotation.y = s.second;` But if hand group at fourth axis. Minute/hour at center. Need hand geometry points along +x. Rotation y. Good.
Need balance wheel rotation = s.balance. Hairspring maybe.
Need pallet fork rotation = s.pallet.
Need escape wheel rotation = s.escape.
Need escape pinion rotation = s.escape.
Need fourth pinion rotation = s.fourth.
Need third pinion rotation = s.third.
Need center pinion rotation = s.center.
Need barrel rotation = s.barrel.
Need maybe mainspring barrel group includes mainspring? If mainspring separate, barrel group rotation. Good.

Need update labels: for each label, target.getWorldPosition? Since target top-level, `target.position` plus offset. But if target is group with position, okay. `sprite.position.copy(target.position).add(offset);` Need if target is mesh with geometry? fine. For plate label offset (0,2,0). For wheels offset (0,2.5,0). Need labels not rotate. Good.

Need state exact. Need `const state = () => { const k=Math.floor(5*t); const tau=k/5; ... }` But function name `state` conflicts with watch state? fine. Use `computeState`.

Need watch object:
```
const watch = {
  get paused(){ return paused; },
  set paused(v:boolean){ paused=v; },
  reset(){ t=0; updateVisuals(); },
  step(dt:number){ t += dt; updateVisuals(); },
  state: computeState,
  explode: setExplodeImmediate,
  parts,
};
(window as any).__watch = watch;
```
Need paused property boolean. In object literal getter/setter. TypeScript okay. Or define `const watch = { paused: false, ... }` and update `watch.paused`. Simpler. But render loop uses `watch.paused`. Need `step` method uses t. `reset` sets t=0. `state` returns computeState. `explode` function. `parts`. Expose. Need `window.__watch = watch`. Type any.

Need `window.__scene`, etc after creation. Set after scene/camera/renderer. Could set early. Need `__ready` after first frame. Need maybe `window.__watch` after watch defined. Good.

Need `renderer.setAnimationLoop(animate);` Need animate signature `(time: number) => void` maybe. Use `const clock = new THREE.Clock();` In animate:
```
const dt = Math.min(clock.getDelta(), 1/30);
if (!watch.paused) { t += dt; } // but step? Requirement render loop calls step(min(delta,1/30)) when not paused. So call watch.step(dt) not t+=. But watch.step calls updateVisuals; then update again. Fine. Use `if(!watch.paused) watch.step(dt);`
if (explodeAnimating) ...
updateVisuals();
controls.update();
renderer.render(scene,camera);
if(firstFrame){ firstFrame=false; (window as any).__ready=true; }
```
Need `watch.step` calls updateVisuals, then updateVisuals again. Could make step not update. But external step should maybe update? Not necessary. Let's make step only t += dt; render loop calls updateVisuals. But if user calls step externally, view won't update until next frame (which renders). Fine. `reset` updateVisuals. `step` just t. Good.
Need `updateVisuals` uses `const s = computeState();` and `t` global. Good.

Need clock delta first frame maybe large? `clock.getDelta()` first call returns time since clock creation, maybe small. Fine. Clamp.

Need `renderer.setSize(window.innerWidth, window.innerHeight); camera.aspect...` on resize. Need handle. `window.addEventListener('resize', onResize);`.

Need `renderer.domElement` style width/height? setSize sets. Append.

Need labels and button. Need maybe `button.style.position='fixed'; button.style.left='16px'; button.style.bottom='16px'; ...` Use CSS. Need no external.

Need code length. We need produce complete. Need be careful with TypeScript types and Three APIs.

Let's design geometry helpers in detail.

`function gearShape(radius: number, teeth: number, module: number, innerRadius: number): THREE.Shape {`
- `const shape = new THREE.Shape();`
- `const pitchAngle = Math.PI * 2 / teeth;`
- `const tipR = radius + module * 0.85;`
- `const rootR = Math.max(radius - module * 0.95, radius * 0.55);`
- For i=0..teeth-1:
  - `const a0 = i*pitchAngle - pitchAngle*0.5;`
  - `const a1 = i*pitchAngle - pitchAngle*0.28;`
  - `const a2 = i*pitchAngle + pitchAngle*0.28;`
  - `const a3 = i*pitchAngle + pitchAngle*0.5;`
  - if i==0 shape.moveTo(cos(a0)*rootR, sin(a0)*rootR) else shape.lineTo(...)
  - shape.lineTo(cos(a1)*tipR, sin(a1)*tipR)
  - shape.lineTo(cos(a2)*tipR, sin(a2)*tipR)
  - shape.lineTo(cos(a3)*rootR, sin(a3)*rootR)
- shape.closePath();
- if innerRadius>0: `const hole = new THREE.Path(); hole.absarc(0,0,innerRadius,0,Math.PI*2,true); shape.holes.push(hole);`
Need check hole winding. `absarc(..., true)` clockwise. Outer contour is CCW? Points angle increasing => CCW. Hole clockwise. Good.
Return.

`function gearGeometry(radius, teeth, module, thickness, innerRadius): THREE.ExtrudeGeometry {`
- shape = gearShape...
- `const geo = new THREE.ExtrudeGeometry(shape, { depth: thickness, bevelEnabled: true, bevelSegments: 2, steps: 1, bevelSize: Math.min(module*0.25,0.06), bevelThickness: Math.min(module*0.2,0.05), curveSegments: 24 });`
- `geo.rotateX(-Math.PI/2);`
- `geo.translate(0, -thickness/2, 0);` Wait after rotate, extrusion depth along y from 0 to thickness. To center, translate y -thickness/2. But bevel extends? okay.
- `geo.computeVertexNormals();`
Return.
Need for pinion thickness maybe .22. For wheel thickness .18.

`function createWheel(name, teeth, module, thickness, material, spokes, hubRadius, innerFactor): THREE.Group {`
- radius = module*teeth/2
- group = new THREE.Group(); group.name=name;
- rimGeo = gearGeometry(radius, teeth, module, thickness, radius*innerFactor)
- rim = new THREE.Mesh(rimGeo, material); rim.name = `${name}_rim`; rim.castShadow=true; rim.receiveShadow=true; group.add(rim);
- spokeLen = radius*innerFactor - hubRadius*0.8; if >0.1
- for i<spokes: angle = i*2π/spokes; box = new THREE.Mesh(new THREE.BoxGeometry(spokeLen, thickness*0.75, Math.max(0.18, radius*0.07)), material); box.name=`${name}_spoke_${i+1}`; box.position.set(cos* (hubRadius + spokeLen/2), 0, sin*(...)); box.rotation.y = -angle; cast...
- hub = new THREE.Mesh(new THREE.CylinderGeometry(hubRadius, hubRadius, thickness*1.4, 24), material); hub.name=`${name}_hub`; group.add.
- maybe center hole? no.
- group.userData.radius = radius; group.userData.teeth=teeth;
Return.
Need if spokes=0? For escape maybe 5. Good. For barrel maybe spokes? Barrel has drum, not spokes. We'll create custom.

`function createPinion(name, leaves, module, thickness, material): THREE.Group {`
- radius = module*leaves/2
- group; rim = Mesh(gearGeometry(radius, leaves, module, thickness, radius*0.25), material); name `${name}_teeth`; add.
- hub maybe cylinder radius*0.35 height thickness*1.5. name `${name}_hub`.
- group.userData.leaves=leaves; radius.
Return.

Need `createCylinderMesh(name, radius, height, material, segments=32)` returns Mesh with CylinderGeometry. Cylinder axis y. Name. cast/receive. Good.

Need `createScrew(name, x,y,z, scale=1)` returns Group:
- group.name=name; position.set(x,y,z)
- shaft = Mesh(CylinderGeometry(0.18*scale,0.18*scale,0.5*scale,16), blued); name `${name}_shaft`; position y=-0.1? 
- head = Mesh(CylinderGeometry(0.45*scale,0.45*scale,0.18*scale,24), blued); name `${name}_head`; position y=0.25*scale
- slot = Mesh(BoxGeometry(0.7*scale,0.04*scale,0.12*scale), darkSteel?); name `${name}_slot`; position y=0.35*scale; maybe rotation.y random.
- group.add...
Return group. Need addPart group. But requirement screws named? unique names. Good. At least 8 screws. Each group has meshes. Fine.

Need `createJewel(name, x,y,z)` returns Mesh:
- CylinderGeometry(0.28,0.28,0.14,24) ruby. name. position. cast? no. Add.
Need chaton: TorusGeometry? A gold ring around jewel. `new THREE.TorusGeometry(0.38,0.09,8,24)` rotateX(PI/2) to horizontal. Name. Position y+0.02. Material gold. Add. But torus default axis z; rotateX(PI/2) axis y. Good. Could add 5 chatons. Need names.

Need `createLabel(text, target, offset)`:
- canvas 512x128. ctx. Need rounded rect. Use `ctx.fillStyle='rgba(10,10,10,0.75)'`; `ctx.strokeStyle='rgba(255,255,255,0.35)'`; draw. Text white. Texture colorSpace SRGB. SpriteMaterial map, transparent true, depthTest false, depthWrite false. Sprite scale (4.5,1.1,1). Add scene. label.userData? Not part. Store.
Need if text long, font size 26. Use measure? Fine.

Need `makePerlageTexture`: 
```
const c=document.createElement('canvas'); c.width=c.height=512; const ctx=c.getContext('2d')!;
ctx.fillStyle='#b9a06a'; ctx.fillRect...
for (let y=-32; y<544; y+=32) for (let x=-32; x<544; x+=32) { const ox = (Math.floor(y/32)%2)*16; const cx=x+ox; const cy=y; const g=ctx.createRadialGradient(cx-6,cy-6,2,cx,cy,22); g.addColorStop(0,'rgba(255,245,210,0.55)'); g.addColorStop(0.6,'rgba(180,150,90,0.25)'); g.addColorStop(1,'rgba(60,45,20,0.0)'); ctx.fillStyle=g; ctx.beginPath(); ctx.arc(cx,cy,22,0,2π); ctx.fill(); }
```
Need tile? Not perfect but okay. Texture wrap repeat, repeat.set(3,3). colorSpace SRGB. anisotropy maybe renderer.capabilities.getMaxAnisotropy(). Need after renderer. Use.
`makeGenevaTexture`: canvas 512. Fill base #c8b27a. Draw diagonal stripes: for i=-512; i<1024; i+=32, gradient? Use `ctx.save(); ctx.translate(i,0); ctx.rotate(-Math.PI/4); ...` Simpler draw lines at 45°. Need stripes. Use `ctx.strokeStyle='rgba(255,255,255,0.18)'` lineWidth 10; for (let i=-512;i<1024;i+=28){ ctx.beginPath(); ctx.moveTo(i,0); ctx.lineTo(i+512,512); ctx.stroke(); }` plus dark lines. Add noise. Texture repeat (2,2).
`makeEngravingTexture(text)`: canvas 1024x256, clear. ctx.font='bold 64px Georgia'; fillStyle='rgba(30,25,15,0.9)'; textAlign center; fillText. Add highlight offset. Return CanvasTexture. Need plane material transparent. Use `MeshBasicMaterial({map, transparent:true, depthWrite:false, polygonOffset:true, polygonOffsetFactor:-1})`. Plane geometry width maybe 8, height 2. rotateX(-PI/2). Position on bridge. Need text orientation. If plane in x-z, rotateX(-PI/2). Text may be mirrored? PlaneGeometry in XY, rotateX(-PI/2): y->? Text top? Should be okay. Need maybe rotate z? We'll see. Could set rotation.x=-PI/2, rotation.z? Not critical.

Need `makeLabelTexture` similar.

Need build plate:
```
const plateShape = new THREE.Shape();
plateShape.absarc(0,0,18.5,0,Math.PI*2,false);
const holePositions = [barrel, center, third, fourth, escape, balance, pallet, ...];
for each add hole Path absarc(x, z? careful shape y maps to -z after rotateX(-PI/2). If shape coordinates (x,y) and rotateX(-PI/2), world z = -y. So to place hole at world (x,z), shape hole center (x, -z). Need remember. For plate shape, use shape coords x, y = -z. For gears, shape centered no issue. For bridges shapes with positions? We'll create geometry centered and position group, so no issue. For plate holes, need use -z. 
```
Alternatively rotateX(Math.PI/2) maps y-> z? Rotate X +90: y' = -z, z'=y. Shape y -> z. Extrude z -> -y. Could use rotateX(Math.PI/2) then translate y? Let's choose rotateX(-PI/2) and shape y = -world z. Need consistent. For plate holes, use shape hole at (x, -z). For gear shapes centered, no issue. For custom pallet shape, geometry centered; group position. Fine.
Plate geometry extrude depth .8, bevel .12. After rotateX(-PI/2), y from 0 to .8? Actually shape z depth -> y. Then translate y -0.4 to center. Position y=0. Top y=.4. Good.
`plateGeo = new THREE.ExtrudeGeometry(plateShape, {depth:0.8, bevelEnabled:true, bevelSize:0.12, bevelThickness:0.1, bevelSegments:2, curveSegments:64}); plateGeo.rotateX(-Math.PI/2); plateGeo.translate(0,-0.4,0);`
Mesh material plateMat. name main_plate. position (0,0,0). addPart custom dir (0,-1,0), distance 6.
Need holes for axes. Use `addHole(shape, x,z,r)` with `const p = new THREE.Path(); p.absarc(x, -z, r, 0, Math.PI*2, true); shape.holes.push(p);`
Need holes for barrel, center, third, fourth, escape, balance, pallet, maybe motion works. Use radius 0.8. But plate holes under wheels. Good.
Need perlage map on plate. UV mapping. Fine.

Need bridges. Create `roundedRectShape(width, depth, radius)` centered at 0. Use shape with quadratic curves. Need shape in x,y. For bridge geometry, extrude depth .35, bevel .08. After rotateX(-PI/2), y thickness. Position. Need shape centered at 0; group position at midpoint. For barrel bridge maybe from barrel to center? Could create shape length 10 width 4 centered at midpoint between barrel and center? But if geometry centered, position midpoint. Need rotation.y to align. Simpler create bridge as rounded rectangle length 12, width 4, position at (-3.36, 5.0, 0) covering barrel-center. But it may cover center. Could be okay. Need addPart. But if bridge covers wheels, maybe. Use narrow width 3.5. 
Train bridge: maybe from center to fourth? A curved arm. Could use rounded rectangle length 14 width 3.5 at (3.6,4.8,2.9) rotated? Need not exact. Balance cock at balance axis length 8 width 3.5.
Need "bridges" plural. We'll create `barrel_bridge`, `train_bridge`, `balance_cock`. Each with Geneva texture. Need addPart. Need screws on top. Need jewels on top? Jewels at pivots maybe on bridges. We can place jewels at y=5.2 above bridges? But jewels should be at pivots. If bridge covers, jewel visible on top. Good. Need 17 jewels at pivots. We'll place jewels at y=5.3 for those under bridges, and some at plate. But "at the pivots" xz. y can be top. Good.

Need bridge shapes with holes? Could add holes for jewels? Not necessary. Jewels on top.

Need create bridge geometry:
```
function createBridge(name, length, width, thickness, position, rotationY, material) {
 const shape = roundedRectShape(length,width,Math.min(width/2,1.2));
 const geo = new THREE.ExtrudeGeometry(shape,{depth:thickness,bevelEnabled:true,bevelSize:0.12,bevelThickness:0.08,bevelSegments:2,curveSegments:24});
 geo.rotateX(-Math.PI/2); geo.translate(0,-thickness/2,0);
 const mesh = new THREE.Mesh(geo, material); mesh.name=name; mesh.position.copy(position); mesh.rotation.y=rotationY; ...
 return mesh;
}
```
But if mesh rotation.y set, addPart base position. Explode dir based position. Good. For labels target mesh. Fine.
Need roundedRectShape:
```
const shape = new THREE.Shape();
const x=-w/2, y=-h/2;
shape.moveTo(x+r,y);
shape.lineTo(x+w-r,y);
shape.quadraticCurveTo(x+w,y,x+w,y+r);
...
```
Need shape centered. Good.

Need balance cock maybe shape length 9 width 3.2 at balance position? If centered at balance axis, extends both sides. Could position at balance + offset toward edge. Maybe use length 10, position at balance + (0,0,-?); rotation. Simpler at balance position, length 9. It covers balance center. Fine.

Need mainspring barrel. Build:
- group at barrel position (x=-6.72,y=1.2,z=0). 
- rim = gearGeometry(radius=5.76, teeth=72, module=.16, thickness=.35, innerRadius=radius*0.72) material brass. Name `mainspring_barrel_rim`.
- drum wall = CylinderGeometry(radius*0.94, radius*0.94, 0.9, 64,1,true) material brass; name `mainspring_barrel_drum`; position y=0? open ended. Need side. But cylinder open ended, no caps. Add bottom disc? Maybe `CylinderGeometry(radius*0.94, radius*0.94, 0.08,64)` at y=-0.45. Name `mainspring_barrel_bottom`. Add. Top open. 
- group.userData = {teeth:72, pinion:12, radius:5.76, pinionRadius:0.96}. Wait barrel has no pinion? Requirement each train wheel stores pinion. Barrel maybe pinion? It is driven by mainspring, not pinion. But example includes barrel.teeth/center.pinion. The barrel itself maybe no pinion. But user says each train wheel stores {teeth,pinion,radius,pinionRadius}. For barrel, pinion maybe 0? But ratio uses center.pinion. Could set barrel.userData = {teeth:72, pinion:0, radius:5.76, pinionRadius:0}. But "their pinions" includes barrel? Barrel has no pinion. Hmm. Could set pinion=12? That would be center pinion? No. Maybe set barrel pinion=0. But requirement each train wheel. Could set `pinion: 0, pinionRadius: 0`. But maybe they expect barrel data. We'll set `pinion: 0`. For center wheel, pinion=12. Third=10, fourth=10, escape=8. Good.
- mainspring separate at barrel position y=1.2? If barrel group at y=1.2, mainspring mesh position same. AddPart. Mainspring geometry centered. Need maybe y offset 0.0. 
- arbor cylinder at barrel position y=1.2? height 3.0. Name arbor. AddPart. It might be inside barrel. Good.
Need barrel group rotation. But if group contains rim/drum, rotates. Mainspring separate. Arbor separate.

Need center wheel group at (0,1.8,0). But center pinion at (0,1.2,0). Wait center wheel group at y=1.8. Center pinion group at y=1.2. Need both at x=0,z=0. AddPart. Center wheel userData with pinion 12. Pinion group userData leaves 12. Good.
Third wheel at (7.2,2.4,0). Third pinion at (7.2,1.8,0). Fourth wheel at (3.8,3.0,5.889). Fourth pinion at (3.8,2.4,5.889). Escape wheel at (-2.3,3.6,2.37). Escape pinion at (-2.3,3.0,2.37). Need exact positions. Let's compute exact using angles. Use JS at runtime:
```
const centerPos = new THREE.Vector3(0,0,0);
const barrelPos = new THREE.Vector3(-6.72,0,0);
const thirdPos = new THREE.Vector3(7.2,0,0);
const fourthAngle = THREE.MathUtils.degToRad(120);
const fourthPos = new THREE.Vector3(thirdPos.x + 6.8*Math.cos(fourthAngle), 0, thirdPos.z + 6.8*Math.sin(fourthAngle));
const escapeAngle = THREE.MathUtils.degToRad(210);
const escapePos = new THREE.Vector3(fourthPos.x + 7.04*Math.cos(escapeAngle), 0, fourthPos.z + 7.04*Math.sin(escapeAngle));
```
Need distances exact. Use module .16. Barrel radius 5.76, center pinion .96 => 6.72. Center radius 6.4, third pinion .8 =>7.2. Third radius6.0, fourth pinion .8 =>6.8. Fourth radius6.4, escape pinion .64 =>7.04. Good.
Need balance pos maybe (-8,0,7.5). Pallet pos maybe midpoint between escape and balance? Need pallet fork between escape and balance. Let's compute balance at (-8,0,7.5). Escape at (-2.3,2.37). Midpoint (-5.15,4.935). Pallet at (-5.2,0,5.0). Distance to escape ~3.4, to balance ~3.9. Good. Pallet fork length ~3. Need. Balance radius 4.2. Escape radius1.2. Good.
Need balance cock at balance pos y=5.8. Hairspring at balance y=4.8. Balance wheel y=4.2. Pallet y=3.8. Good.

Need motion works positions:
- cannon pinion at center (0,4.0,0), radius .96, 12 teeth. It is above center wheel. AddPart.
- minute wheel at maybe (1.76,4.2,0) (distance cannonR + minutePinionR = .96+.8=1.76). But minute wheel radius? If minute wheel teeth 30 radius2.4. It might overlap center. Different y. AddPart. 
- hour wheel at center (0,4.4,0) as ring internal? If at center, overlaps cannon. Need ring. Could create hour wheel as ring with inner radius 3.2, outer 4.0, 40 teeth internal? But cannon pinion at center radius .96, minute wheel at 1.76 radius2.4 extends to 4.16. Hour ring inner radius maybe 4.0, so minute wheel teeth mesh. Good. Hour wheel group at center y=4.4. Ring with internal teeth. Need create internal gear geometry. Could implement `internalGearGeometry(innerRadius, outerRadius, teeth, module, thickness)`. Shape outer circle, hole with internal teeth. Need hole contour with teeth pointing inward. For internal gear, hole path should have teeth. Need create Path with points around inner radius alternating root/tip. For internal teeth, tip radius = innerRadius - module*0.85? Actually internal gear teeth point inward. The hole boundary is toothed. Need shape outer circle radius outerRadius, hole path with internal teeth. The hole path should be clockwise? For shape hole, use Path. Need points around. For internal teeth, the hole boundary radius varies between innerRadius (root?) and innerRadius - addendum? Let's define `baseR = innerRadius` (pitch?); tooth tips inward at `innerRadius - module*0.85`, roots at `innerRadius + module*0.2`? Hmm. Simpler: hole path with alternating radii `innerRadius - module*0.6` and `innerRadius + module*0.2`. Need not exact. Use 40 teeth. Outer radius = innerRadius + 0.8. Add spokes? Hour wheel ring with spokes? It's a ring, could have 3 spokes? But ring around center, cannon inside. Spokes would cross center and collide. Maybe no spokes, just ring. Requirement wheels with spokes, but hour wheel is ring. Fine.
Need `internalGearGeometry` maybe. But perhaps simpler: create hour wheel as a torus/cylinder ring with small tooth boxes around inner circumference. But requirement extruded shape for wheels. Let's implement internal gear shape.

`function internalGearShape(innerRadius, outerRadius, teeth, module): THREE.Shape {`
- outer shape absarc(0,0,outerRadius,0,2π,false)
- hole = new THREE.Path();
- pitchAngle=2π/teeth;
- for i=0..teeth-1:
  - a0 = i*pitch - 0.5*pitch
  - a1 = i*pitch - 0.28*pitch
  - a2 = i*pitch + 0.28*pitch
  - a3 = i*pitch + 0.5*pitch
  - rRoot = innerRadius + module*0.2? rTip = innerRadius - module*0.8.
  - Need hole path orientation. If outer shape CCW, hole should clockwise. We can generate points with decreasing angle? Use for i from teeth-1 down to 0? Or use `hole.absarc`? For toothed hole, create points in clockwise order. Could generate angle decreasing. Simpler create points for i=0..teeth-1 with angle = -i*pitch? That is clockwise. Need shape. Let's implement:
```
const hole = new THREE.Path();
for (let i=0; i<teeth; i++) {
  const base = -i*pitchAngle; // clockwise
  const a0 = base + 0.5*pitchAngle? Need order.
}
```
Maybe easier: create points array CCW then reverse. Use `const pts: THREE.Vector2[] = [];` for i 0..teeth-1 angle increasing, push root/tip. Then reverse and create path. But Path methods. We can create `hole.moveTo(pts[0].x, pts[0].y); for ... lineTo`. If pts reversed, clockwise. Good.
Need outer shape absarc CCW. Hole reversed. Good.
- `shape.holes.push(hole)`.
Need geometry extrude. Good.
Hour wheel group with ring mesh. Add maybe 3 spokes? No. Name hour_wheel. UserData maybe teeth 40, pinion? Not train. Fine.

Need minute wheel group at (1.76,4.2,0). It is external gear radius2.4, 30 teeth, with spokes. AddPart. It may overlap hour ring. Fine.
Need cannon pinion group at center y=4.0. AddPart.
Need hour wheel group at center y=4.4. AddPart. But cannon pinion and hour wheel both at center; hour ring around. Good. Minute wheel at x=1.76, radius2.4 extends to x=4.16, hour ring inner radius maybe 4.0. Mesh. Good. Need hour ring outer radius 4.8. Plate radius 18.5. Fine. But center wheel radius6.4 below. Different y.

Need hands:
- `createHand(name, length, width, material, tail=0.5)` group? Could create shape extruded. Need hand mesh with geometry centered? For rotation around axis, geometry should extend from center along +x. If group at axis, child mesh position x=length/2? Or shape from 0 to length. Use Shape with points (0,-w/2), (length*0.8,-w*0.2), (length,0), ... extrude. After rotateX(-PI/2), shape x stays x, y-> -z. Need geometry not centered. Group at axis. Add mesh. Name. 
- minute hand length 7.5, width .45, at center y=6.2. 
- hour hand length 5.0, width .6, at center y=6.0. 
- second hand length 5.5, width .18, at fourth axis y=6.1. Need small seconds. 
Need hands cast shadow. AddPart. But if hand group at center, explode dir up. Good.
Need hand rotation. `minuteHand.rotation.y = s.minute;` But geometry extends +x. Good.
Need second hand at fourth pos. 
Need maybe center cap. Add small cylinder at center y=6.4. Name center_cap. AddPart? Could.

Need balance wheel:
- group at balance pos y=4.2.
- rim = Mesh(TorusGeometry(4.0,0.32,12,64), steel); rim.rotation.x=Math.PI/2; name `balance_wheel_rim`. Torus default in XY, rotateX(PI/2) -> XZ? Let's verify: Torus axis z. RotateX(90): z axis -> -y? Actually rotation X +90: y'=-z, z'=y. Axis z becomes y'=-1? yes axis along y. Good. 
- spokes 3 boxes length 3.6, width .25, thickness .18, at y=0. 
- hub cylinder radius .5 height .5. 
- screws around rim: 8 small cylinders at radius 4.0, y=0.2, axis y? Use CylinderGeometry(.12,.12,.25,8) at positions. Name `balance_screw_1` etc. Add to group. They rotate with balance. Good.
- balance staff cylinder radius .18 height 2.0 at y=-0.5? Name `balance_staff`. Could be separate part? Requirement balance wheel. Add as child or separate. If separate, addPart. Maybe child.
Need group userData? not train.

Need hairspring:
- group at balance pos y=4.8. 
- create spiral curve points. Need radius from 0.4 to 3.4, turns 6. `const pts=[]; for i=0..240 { const a=i/240*Math.PI*2*6; const r=0.4+(3.4-0.4)*i/240; pts.push(new THREE.Vector3(Math.cos(a)*r,0,Math.sin(a)*r)); }`
- `const curve = new THREE.CatmullRomCurve3(pts); const geo = new THREE.TubeGeometry(curve, 300, 0.025, 4, false);` Material blued. Mesh name `hairspring_coil`. Group name hairspring. Add. Need maybe outer stud at end? Stud separate at balance cock. Hairspring attached to stud. Add a small cylinder at outer end? Could add child `hairspring_end`. But stud separate. 
- group rotation? We'll scale. 
Need hairspring group position at balance. AddPart. But if group rotates/scales, explode position. Fine.

Need stud: small cylinder at balance pos + offset (3.4? maybe outer end). Name stud. Position at balance + (3.4,5.0,0)? Need attached to balance cock. AddPart. Could be at (balance.x+3.2,5.2,balance.z). 
Need balance cock at balance pos y=5.8. Add jewel at balance center y=6.0. But balance cock may cover hairspring. Fine.

Need pallet fork:
- group at pallet pos y=3.8.
- shape in x-y plane. Need geometry. Create shape with central hub and two arms. Could use boxes/cylinders. But requirement pallet_fork mesh? Group okay. Use extruded shape:
```
const shape = new THREE.Shape();
shape.moveTo(-0.4,-0.3); ... 
```
Maybe simpler create group with central cylinder and two arms boxes rotated. But "pallet_fork" group. Need shape? Not necessarily. Use boxes. But at least mesh. 
- central hub cylinder radius .35 height .25.
- arm1 box length 2.2 width .25 at x=1.1, rotation.y? 
- arm2 box length 2.2 at x=-1.1? 
- fork end two small boxes. 
- pallet stones red boxes at ends. Names `pallet_stone_entry`, `pallet_stone_exit`. Add to group. 
Need group rotation.y = pallet. Good. 
Need orientation: pallet fork between escape and balance. The fork should point toward balance, arms toward escape. Our group local x axis maybe. We can rotate group base? But rotation.y is animated. Need initial orientation? We can set group.rotation.y = pallet angle only. If geometry arms along x, then at pallet=0.2, etc. It will flip. Fine. But to align with escape/balance, maybe set group.rotation.y = baseAngle + pallet? But state pallet is absolute? Requirement rotate fork with angle from state. Could set `palletFork.rotation.y = s.pallet;` and geometry oriented along x. The actual direction not critical. Could set group's child geometry rotated? Hmm. We can create group and set `palletFork.rotation.y = s.pallet;` no base. The fork flips around. Fine. But if we want align, set child group rotation? Could create inner group with base rotation, outer group rotates. But part group rotation used. Simpler okay.

Need escape wheel and pinion. Escape wheel small with 15 teeth, spokes 5, hub .2, innerFactor .55. Radius1.2. Thickness .12. Material steel. AddPart. Pinion leaves8 radius .64. AddPart. 
Need escape wheel maybe at y=3.6. Pinion y=3.0. Good.

Need click: small lever near ratchet. Use box/cylinder. Name click. Position near barrel. AddPart. Maybe group. 
Need setting lever: near stem. Use box. Name setting_lever. AddPart.
Need stem: cylinder along x. Name stem. AddPart.
Need crown: cylinder along x with knurling? AddPart.
Need ratchet wheel: gear at barrel pos y=4.6? But barrel bridge at y=5.0. Ratchet wheel maybe above barrel, y=4.4. Radius 2.4, 30 teeth. AddPart. It may overlap barrel bridge. Fine. Add click near.
Need screws: positions on bridges/plate. Create 8 screws. AddPart each. Need names screw_1...screw_8. 
Need jewels: 17 positions. Need list:
1 barrel arbor (barrel x,z, y=5.2 maybe)
2 center (0,0, y=5.2)
3 third (7.2,0,y=5.2)
4 fourth (3.8,5.889,y=5.2)
5 escape (-2.3,2.37,y=4.2?) 
6 pallet (-5.2,5.0,y=4.2)
7 balance (-8,7.5,y=6.0)
8 balance other? maybe same axis? Need 17 unique at pivots. Could add at:
9 cannon pinion center (0,0,y=4.6)
10 minute wheel (1.76,0,y=4.6)
11 hour wheel center? same as center but different y; name jewel_11 at (0,0,4.8)
12 ratchet/barrel arbor (barrel, y=5.0) but duplicate xz. 
13 click pivot (barrel+?).
14 setting lever pivot near stem.
15 stem pivot.
16 crown? 
17 main plate? 
Need "17 jewels named jewel_1 ... jewel_17 (at the pivots)". Need at pivots. We can use 17 pivot positions, some same xz different y. That's okay. Need unique names. 
Let's define array of Vector3:
- barrel (x,5.2,0)
- center (0,5.2,0)
- third (7.2,5.2,0)
- fourth (3.8,5.2,5.889)
- escape (-2.3,4.2,2.37)
- pallet (-5.2,4.2,5.0)
- balance (-8,6.0,7.5)
- center cannon (0,4.6,0)
- minute wheel (1.76,4.6,0)
- hour wheel (0,4.8,0) maybe same center but y.
- ratchet (barrel x,4.8,0)
- click (barrel x+2.0,4.8,0.5)
- setting lever (-12,2.0,0.5)
- stem (-15,2.0,0)
- crown (-18,2.0,0)
- fourth upper (3.8,5.8,5.889)
- third upper (7.2,5.8,0)
Need 17. Good. Add chatons around first 5 maybe. Chatons names chaton_1...chaton_5. AddPart? Could be separate meshes. Need at least 40. Fine.

Need main plate holes for these? Not all. Fine.

Need labels. Main parts list. Use `createLabel('MAINSPRING BARREL', barrelGroup, new THREE.Vector3(0,2.5,0))`, etc. Need label positions update. For plate label maybe. Need labels not too many. Add 10. Need "near each main part". Good.

Need maybe DOM button. Need ensure labels don't block. SpriteMaterial depthTest false, renderOrder 100. Fine.

Need environment map. RoomEnvironment may be heavy but okay. `const pmrem = new THREE.PMREMGenerator(renderer); const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture; scene.environment = envTex;` Need RoomEnvironment constructor maybe takes renderer? In newer three, `new RoomEnvironment()` no args. Good. `pmrem.dispose()`? If dispose, env texture still? Could keep. Fine.

Need tone mapping. `renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15; renderer.outputColorSpace = THREE.SRGBColorSpace;` Need `renderer.useLegacyLights`? In r155 removed? Avoid.

Need shadows. Directional light:
```
const key = new THREE.DirectionalLight(0xfff2dd, 3.2);
key.position.set(12, 28, 16);
key.castShadow = true;
key.shadow.mapSize.set(2048,2048);
key.shadow.camera.left=-25; right=25; top=25; bottom=-25; near=1; far=80;
key.shadow.bias=-0.0005;
scene.add(key);
const fill = new THREE.DirectionalLight(0xbcd4ff, 1.2); fill.position.set(-18,12,-10); scene.add(fill);
const rim = new THREE.SpotLight(0xffe0b0, 4, 80, Math.PI/5, 0.5, 1.5); rim.position.set(-10,20,-20); rim.target.position.set(0,0,0); scene.add(rim, rim.target);
```
Need maybe ambient? `scene.add(new THREE.HemisphereLight(0xffffff,0x111111,0.4));` Environment enough. Add.
Need ground plane? `const ground = new THREE.Mesh(new THREE.CircleGeometry(40,64), new THREE.MeshStandardMaterial({color:0x050505, roughness:0.9, metalness:0.1})); ground.rotation.x=-Math.PI/2; ground.position.y=-1.2; ground.receiveShadow=true; scene.add(ground);` Not part. Good.

Need camera. `camera.position.set(0, 40, 34);` target (0,1,0). `controls.minDistance=12; maxDistance=90; maxPolarAngle=Math.PI*0.49;` maybe allow from above only? User wants above/front. Set maxPolarAngle = Math.PI*0.48 to not go below. `controls.enableDamping=true; dampingFactor=0.08;`.

Need resize. `function onResize(){ camera.aspect=window.innerWidth/window.innerHeight; camera.updateProjectionMatrix(); renderer.setSize(window.innerWidth, window.innerHeight); }`

Need maybe renderer pixel ratio. `renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));`

Need code compile strict. Need avoid `ctx` possibly null. Use `const ctx = canvas.getContext('2d'); if (!ctx) throw new Error(...)`; then ctx non-null. Good.

Need `THREE.CanvasTexture` colorSpace. `tex.colorSpace = THREE.SRGBColorSpace;` For roughness map maybe NoColorSpace. Fine.

Need materials map with texture repeat. For plate map, if using same texture for bumpMap, colorSpace? bump map should NoColorSpace maybe. Could create separate grayscale? Simpler use map only and roughness. `bumpMap: perlage` with SRGB maybe not ideal but okay. Could set `perlage.colorSpace = THREE.SRGBColorSpace`. Bump uses. Fine.

Need `MeshPhysicalMaterial` transmission with `transparent: true`. For ruby, `transmission: 0.45, thickness: 0.6, ior: 1.76, roughness: 0.08, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.05, color: 0x9e0b1f, transparent: true, opacity: 0.95`. Transmission may require `renderer` with `alpha`? fine.

Need `MeshPhysicalMaterial` for gold chatons. Use brass.

Need `createGearGeometry` bevel. For very small pinion radius .64, bevel size min(module*0.25=.04, .06) okay. For escape radius1.2. Fine. For teeth 15, shape. Good.

Need potential issue: ExtrudeGeometry with holes and bevel can be heavy but okay. 72 teeth barrel, 80 center, 75 third, 80 fourth, 15 escape, pinions. Fine.

Need `gearShape` for 72 teeth with 4 points each = 288 points, okay. Extrude with bevel segments 2. Fine.

Need internal gear shape for hour wheel. Implement:
```
function internalGearGeometry(innerRadius: number, outerRadius: number, teeth: number, module: number, thickness: number): THREE.ExtrudeGeometry {
  const shape = new THREE.Shape();
  shape.absarc(0,0,outerRadius,0,Math.PI*2,false);
  const pitch = Math.PI*2/teeth;
  const pts: THREE.Vector2[] = [];
  for (let i=0; i<teeth; i++) {
    const a0 = i*pitch - pitch*0.5;
    const a1 = i*pitch - pitch*0.28;
    const a2 = i*pitch + pitch*0.28;
    const a3 = i*pitch + pitch*0.5;
    const rRoot = innerRadius + module*0.25;
    const rTip = innerRadius - module*0.85;
    pts.push(new THREE.Vector2(Math.cos(a0)*rRoot, Math.sin(a0)*rRoot));
    pts.push(new THREE.Vector2(Math.cos(a1)*rTip, Math.sin(a1)*rTip));
    pts.push(new THREE.Vector2(Math.cos(a2)*rTip, Math.sin(a2)*rTip));
    pts.push(new THREE.Vector2(Math.cos(a3)*rRoot, Math.sin(a3)*rRoot));
  }
  pts.reverse();
  const hole = new THREE.Path();
  hole.moveTo(pts[0].x, pts[0].y);
  for (let i=1; i<pts.length; i++) hole.lineTo(pts[i].x, pts[i].y);
  hole.closePath();
  shape.holes.push(hole);
  const geo = new THREE.ExtrudeGeometry(shape, {depth: thickness, bevelEnabled: true, bevelSize: 0.04, bevelThickness: 0.03, bevelSegments: 2, curveSegments: 48});
  geo.rotateX(-Math.PI/2);
  geo.translate(0,-thickness/2,0);
  return geo;
}
```
Need outer shape absarc false (CCW). Hole reversed (clockwise). Good. Hour wheel group with mesh. Add maybe 3 spokes? Since ring, no. Could add 3 small spokes from outer to inner? They would cross hole and collide with cannon/minute. Not. Fine.

Need create `createRingWheel` maybe. Use internalGearGeometry. Hour wheel radius inner 4.0 outer 4.8, teeth 40, module .16. But internal teeth module should match minute wheel module .16. Minute wheel radius 2.4, teeth30. Inner radius 4.0, module .16 => teeth? pitch circumference 2π*4 / .16 =157 teeth? Wait module = pitch diameter / teeth. For internal gear pitch radius = module*teeth/2. If innerRadius=4.0 and module .16, teeth = 2*4/.16=50. So 50 teeth, not 40. Use 50. Outer 4.8. Ratio minute/hour =30/50=.6. Not 12. But okay. Need if we want 40, inner radius 3.2. But minute wheel outer 4.16, no. Use 50. Hour wheel teeth 50. Fine. 
Need minute wheel radius 2.4, center at 1.76. Outer edge 4.16. Hour ring inner 4.0, overlap .16. Good mesh. 
Cannon pinion radius .96, minute pinion? Minute wheel has pinion? We can add a small pinion on minute wheel axis? Requirement minute wheel maybe with pinion. Add `minute_pinion` group at minute wheel pos y=3.8? Wait cannon pinion at y=4.0, minute wheel at y=4.2. To mesh, minute pinion at y=4.0. Add separate `minute_pinion` leaves10 radius .8 at (1.76,4.0,0). Then minute wheel at y=4.2. Good. AddPart. Cannon pinion radius .96 + minute pinion .8 =1.76. Good. Minute wheel radius2.4 at y=4.2. Hour ring at y=4.4. Minute wheel teeth mesh with hour ring at same y? Hour ring y=4.4, minute wheel y=4.2; thickness .18, vertical gap .2, maybe not mesh. Need set minute wheel y=4.4 same as hour ring? But cannon pinion y=4.0, minute pinion y=4.0. Minute wheel can be y=4.4. Hour ring y=4.4. Good. Minute wheel group y=4.4. Hour ring y=4.4. Cannon pinion y=4.0. Minute pinion y=4.0. Good. But minute wheel and hour ring same y, mesh. Great. Hour wheel group at center y=4.4. Minute wheel at (1.76,4.4,0). AddPart. 
Need hour wheel rotation = s.hour. Minute wheel rotation = -s.minute * (12/10)? But cannon pinion 12 drives minute pinion 10 => minute wheel rotates -1.2 minute. Hour ring rotation = s.hour. Visual. Good.
Need cannon pinion rotation = s.minute. Minute pinion rotation = minute wheel angle? It is on same axis as minute wheel, so rotation = -1.2 minute. Good.
Need add `minute_pinion` group. 
Need hour wheel maybe ring with 50 teeth. Good.

Need motion works labels? Not necessary.

Need mainspring barrel and ratchet. Ratchet wheel at barrel pos y=4.8, radius 2.4, 30 teeth. But barrel bridge at y=5.2 maybe. Ratchet wheel may be under bridge. Fine. Add click near. Click group maybe at barrel pos + (2.5,4.8,0.5). Use box. 
Need crown/stem at x=-18. But plate radius 18.5, crown outside. Stem from x=-14 to -18. Add. Setting lever near -13. 
Need maybe crown at (-18.5,1.5,0). Stem cylinder length 6 along x, position (-15,1.5,0), rotate z=PI/2. Crown cylinder radius1.2 height1.5, rotate z=PI/2, position (-18.5,1.5,0). Add knurling? Could add torus around? Not necessary. Maybe add 12 small boxes around crown? Too much. Simple.

Need `createCylinder` with rotation? For stem, create mesh then rotation.z=Math.PI/2. AddPart. For crown, same. For arbor, vertical no rotation. For screws, group.

Need `addPart` for mesh with rotation. Base position. Explode dir. Good.

Need `parts` array exposed. Need maybe `window.__watch.parts = parts`. Good.

Need `window.__watch` after parts built. Good.

Need `window.__scene` etc. Set after scene/camera/renderer created. Could set before parts. Fine.

Need `window.__ready` false initially? Not required. Could set false. After first frame true. Good.

Need code. Let's outline full code.

Potential TypeScript issues:
- `THREE.ExtrudeGeometry` options `curveSegments` etc. okay.
- `THREE.CatmullRomCurve3` points Vector3. okay.
- `THREE.TubeGeometry` args. okay.
- `THREE.SpriteMaterial` map. okay.
- `renderer.outputColorSpace` exists in recent three. If older? likely. Could use `THREE.SRGBColorSpace`. Fine.
- `RoomEnvironment` import path. okay.
- `PMREMGenerator.fromScene` returns WebGLRenderTarget. `.texture`. okay.
- `key.shadow.mapSize.set` okay.
- `spot.target` add. okay.
- `controls.maxPolarAngle`. okay.
- `window as any`. okay.
- `document.body.appendChild`. okay.
- `button.addEventListener`. okay.
- `window.addEventListener('keydown', (event) => { ... })` event type KeyboardEvent inferred. okay.
- `requestAnimationFrame` not used.
- `renderer.setAnimationLoop((time) => { ... })` time unused? Could omit parameter? setAnimationLoop callback receives time, but can define `() => {}`? Type expects `XRFrameRequestCallback | null` maybe `(time: number, frame?: XRFrame) => void`. A zero-arg function is assignable? In TS, function with fewer params is okay. Use `renderer.setAnimationLoop(() => { ... });` fine.
- `clock.getDelta()`.
- `Math.min(clock.getDelta(), 1/30)`. Good.
- `const s = computeState();` returns object. Need type inference.
- `watch` object with methods referencing functions. Need define before animate. 
- `parts` array of THREE.Object3D. `partRecords` type. 
- `addPart` customDir optional. Need `const dir = customDir ? customDir.clone().normalize() : new THREE.Vector3(...)`; if zero set. 
- `distance` optional. 
- Need base position for objects with position. For groups. Good.
- For labels, target type THREE.Object3D. offset Vector3. 
- `labelSprites` array of `{sprite: THREE.Sprite; target: THREE.Object3D; offset: THREE.Vector3}`. 
- `updateLabels` uses target.position. But if target is child? top-level. Good. If target is mesh with geometry and position. 
- For plate label target plate mesh. Good.
- Need labels after parts built. 
- Need `createLabel` uses `document.createElement`. 
- Need `ctx.roundRect`? Not supported in older TS DOM? CanvasRenderingContext2D.roundRect may exist in newer. To avoid, draw rounded rect manually or use fillRect. Use simple fillRect with border. Fine.
- Need text align. 
- `texture.anisotropy = renderer.capabilities.getMaxAnisotropy();` okay.
- `texture.wrapS = texture.wrapT = THREE.RepeatWrapping;` okay.
- `texture.repeat.set`. 
- `MeshPhysicalMaterial` `envMapIntensity` property. okay.
- `transmission` property. okay.
- `clearcoat` etc. okay.
- `THREE.TorusGeometry` args. okay.
- `geometry.rotateX` method. okay.
- `geometry.translate`. okay.
- `shape.absarc` method. okay.
- `Path.absarc`. okay.
- `shape.holes.push(hole)`. okay.
- `new THREE.ExtrudeGeometry(shape, options)`. okay.
- `new THREE.Mesh(geo, mat)`. okay.
- `mesh.castShadow = true`. okay.
- `group.add`. okay.
- `group.userData = {...}`. okay.
- `object.name = name`. okay.
- `parts.push(obj)`. okay.
- `partRecords.push({ object: obj, base: obj.position.clone(), dir, distance })`. okay.
- `obj.position` exists. 
- `customDir` type THREE.Vector3 | undefined. 
- `distance` number. 
- `const dir = customDir ? customDir.clone() : new THREE.Vector3(obj.position.x, 0.35, obj.position.z);` If customDir zero? normalize. If lengthSq < 1e-6 set (0,1,0). 
- For plate custom (0,-1,0), length 1. Good.
- For center custom (0,1,0). 
- For parts at center with no custom, dir (0,0.35,0) normalized (0,1,0). Good.
- For parts at x,z, dir has y .35, so moves up/out. Good.
- Distance default `8 + (partRecords.length % 5) * 1.4`. 
- For plate distance 6. 
- For hands distance 14. 
Need applyExplode uses `rec.object.position.copy(rec.base).addScaledVector(rec.dir, rec.distance * f);` But `copy` then add. Good.
Need if object has rotation and position. fine.
Need if object is group with child labels? no.

Need build order. Let's write code in sections.

Detailed build:

```
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050505);
scene.fog = new THREE.FogExp2(0x050505, 0.008);
const camera = new THREE.PerspectiveCamera(40, innerWidth/innerHeight, 0.1, 200);
camera.position.set(0, 40, 34);
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
...
```
Need `window.innerWidth` etc. Use `window`. 
Set body styles. 
Expose scene/camera/renderer after creation. 
Environment after renderer. 
Lights.

Textures:
```
const perlageTex = makePerlageTexture();
perlageTex.wrapS = perlageTex.wrapT = THREE.RepeatWrapping;
perlageTex.repeat.set(3,3);
perlageTex.anisotropy = renderer.capabilities.getMaxAnisotropy();
...
```
Need make functions defined before use? Function declarations hoisted. Good.

Materials. Need `const goldMat = new THREE.MeshPhysicalMaterial(...)`. Use for chatons. 
Need `const darkMat = new THREE.MeshStandardMaterial({color:0x111111, metalness:0.6, roughness:0.4});` for slots. 
Need `const rubyMat`. 
Need `const plateMat` with map. 
Need `const bridgeMat` with map. 
Need `const steelMat`, `bluedMat`, `brassMat`. 
Need maybe `const handMat = new THREE.MeshPhysicalMaterial({color:0xdfe6ee, metalness:1, roughness:0.18, clearcoat:0.6})`. 
Need `const blackMat` for background? no.

Build plate:
```
const plateShape = new THREE.Shape();
plateShape.absarc(0,0,18.5,0,Math.PI*2,false);
const holeData = [ [barrelPos.x,barrelPos.z,0.9], ... ];
for (const [x,z,r] of holeData) { const hole = new THREE.Path(); hole.absarc(x, -z, r, 0, Math.PI*2, true); plateShape.holes.push(hole); }
const plateGeo = new THREE.ExtrudeGeometry(plateShape, {depth:0.8, bevelEnabled:true, bevelSize:0.12, bevelThickness:0.1, bevelSegments:2, curveSegments:64});
plateGeo.rotateX(-Math.PI/2);
plateGeo.translate(0,-0.4,0);
const plate = new THREE.Mesh(plateGeo, plateMat);
plate.name='main_plate'; plate.castShadow=true; plate.receiveShadow=true;
scene.add(plate); addPart(plate,'main_plate', new THREE.Vector3(0,-1,0), 6);
```
Need `holeData` type. `const holeData: Array<[number, number, number]> = [...]`. Good.
Need positions defined before plate. Define positions at top after constants:
```
const MODULE = 0.16;
const barrelPos = new THREE.Vector3(-6.72,0,0);
...
```
Need y positions separate. Use `const Y = { plate:0, barrel:1.2, centerWheel:1.8, ... }` or constants. Use numbers. 
Define `const barrelPos = new THREE.Vector3(-6.72, 0, 0);` etc. Then for groups set y. 
Need `fourthPos` computed. 
Need `balancePos`, `palletPos`. 
Need `const centerPos = new THREE.Vector3(0,0,0);`.
Need `const barrelRadius = MODULE*72/2` etc maybe. Use for userData. 
Need `const centerRadius = MODULE*80/2`, etc. 
Need `const centerPinionRadius = MODULE*12/2`, etc. 
Need positions exact. Use constants:
```
const centerToThird = centerRadius + thirdPinionRadius; // 7.2
const thirdToFourth = thirdRadius + fourthPinionRadius; //6.8
const fourthToEscape = fourthRadius + escapePinionRadius; //7.04
const barrelToCenter = barrelRadius + centerPinionRadius; //6.72
```
Then positions:
```
const barrelPos = new THREE.Vector3(-barrelToCenter,0,0);
const thirdPos = new THREE.Vector3(centerToThird,0,0);
const fourthAngle = THREE.MathUtils.degToRad(120);
const fourthPos = new THREE.Vector3(thirdPos.x + thirdToFourth*Math.cos(fourthAngle), 0, thirdPos.z + thirdToFourth*Math.sin(fourthAngle));
const escapeAngle = THREE.MathUtils.degToRad(210);
const escapePos = new THREE.Vector3(fourthPos.x + fourthToEscape*Math.cos(escapeAngle), 0, fourthPos.z + fourthToEscape*Math.sin(escapeAngle));
```
Need `barrelToCenter` etc computed from radii. Good.
Balance pos maybe `new THREE.Vector3(-8.0,0,7.5)`. Pallet `new THREE.Vector3(-5.2,0,5.0)`.
Need maybe adjust balance to be near escape. Fine.

Build barrel:
```
const barrelGroup = new THREE.Group(); barrelGroup.name='mainspring_barrel'; barrelGroup.position.set(barrelPos.x, 1.2, barrelPos.z);
const barrelRim = new THREE.Mesh(gearGeometry(barrelRadius,72,MODULE,0.35,barrelRadius*0.72), brassMat); ...
const drum = new THREE.Mesh(new THREE.CylinderGeometry(barrelRadius*0.94, barrelRadius*0.94, 0.9, 64,1,true), brassMat); drum.name='mainspring_barrel_drum'; ...
const bottom = new THREE.Mesh(new THREE.CylinderGeometry(barrelRadius*0.94, barrelRadius*0.94, 0.08,64), brassMat); bottom.position.y=-0.45; ...
barrelGroup.add(rim,drum,bottom);
barrelGroup.userData = {teeth:72,pinion:0,radius:barrelRadius,pinionRadius:0};
scene.add(barrelGroup); addPart(barrelGroup,'mainspring_barrel', undefined, 8);
```
Need if group at y=1.2, children y relative. Rim geometry centered y=0. Drum height .9 centered. Bottom y=-.45. Good.
Mainspring:
```
const mainspring = new THREE.Mesh(makeSpiralGeometry(0.8, barrelRadius*0.8, 7, 0.035), bluedMat);
mainspring.name='mainspring'; mainspring.position.set(barrelPos.x,1.2,barrelPos.z); scene.add; addPart(..., new THREE.Vector3(0,1,0), 10);
```
Need makeSpiralGeometry helper returns TubeGeometry. For hairspring too. `function spiralGeometry(r0,r1,turns,tubeRadius,segments=240)`.
Need mainspring maybe rotate. Good.
Arbor:
```
const arbor = new THREE.Mesh(new THREE.CylinderGeometry(0.32,0.32,3.2,24), steelMat); arbor.name='arbor'; arbor.position.set(barrelPos.x,1.2,barrelPos.z); ...
```
Need arbor maybe extends. AddPart.

Center wheel:
```
const centerWheel = createWheel('center_wheel',80,MODULE,0.18,steelMat,5,0.55,0.68);
centerWheel.position.set(0,1.8,0);
centerWheel.userData = {teeth:80,pinion:12,radius:centerRadius,pinionRadius:centerPinionRadius};
scene.add; addPart(centerWheel,'center_wheel', new THREE.Vector3(0,1,0), 10);
```
Need createWheel sets userData radius/teeth, then override. Good.
Center pinion:
```
const centerPinion = createPinion('center_pinion',12,MODULE,0.22,steelMat); centerPinion.position.set(0,1.2,0); ...
```
Need addPart. 
Third wheel at (thirdPos.x,2.4,thirdPos.z). userData teeth75 pinion10 radius thirdRadius pinionRadius thirdPinionRadius.
Third pinion at y=1.8. 
Fourth wheel y=3.0, pinion y=2.4. 
Escape wheel y=3.6, pinion y=3.0.
Need order.

Need createWheel for escape with spokes 5, hub .18, innerFactor .55. For small radius, spokeLen = radius*innerFactor - hub*.8 =1.2*.55-.144=.516. okay.
Need createPinion for escape leaves8 radius .64. Good.

Need pallet fork. Build group:
```
const palletFork = new THREE.Group(); palletFork.name='pallet_fork'; palletFork.position.set(palletPos.x,3.8,palletPos.z);
const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.35,0.35,0.28,20), steelMat); ...
const armGeo = new THREE.BoxGeometry(2.4,0.18,0.28);
const arm1 = new THREE.Mesh(armGeo, steelMat); arm1.position.x=1.2; ...
const arm2 = ... x=-1.2;
const fork1 = new THREE.Mesh(new THREE.BoxGeometry(0.8,0.16,0.18), steelMat); fork1.position.set(2.6,0,0.25); ...
const fork2 = ... z=-0.25;
const stone1 = new THREE.Mesh(new THREE.BoxGeometry(0.35,0.22,0.22), rubyMat); stone1.position.set(1.9,0,0.32); name='pallet_stone_entry'; ...
...
palletFork.add...
scene.add; addPart(palletFork,'pallet_fork', undefined, 9);
```
Need arms along x. The fork flips. Good.
Need maybe pallet fork base rotation? no.

Balance wheel:
```
const balanceWheel = new THREE.Group(); name='balance_wheel'; position.set(balancePos.x,4.2,balancePos.z);
const rim = new THREE.Mesh(new THREE.TorusGeometry(4.0,0.32,12,64), steelMat); rim.rotation.x=Math.PI/2; rim.name='balance_wheel_rim'; ...
for i<3 spokes...
hub...
for i<8 screws...
scene.add; addPart(balanceWheel,'balance_wheel', undefined, 11);
```
Need torus radius 4.0. Balance radius maybe 4.0. Good.
Need balance staff separate? Could add child `balance_staff` cylinder. Name unique. But if child, not in parts. Fine. Add.
Need balance screws names unique. Good.

Hairspring:
```
const hairspring = new THREE.Group(); name='hairspring'; position.set(balancePos.x,4.8,balancePos.z);
const coil = new THREE.Mesh(spiralGeometry(0.35,3.2,6,0.025,300), bluedMat); coil.name='hairspring_coil'; ...
hairspring.add(coil); scene.add; addPart(hairspring,'hairspring', new THREE.Vector3(0,1,0), 12);
```
Need maybe outer end. Fine.

Stud:
```
const stud = new THREE.Mesh(new THREE.CylinderGeometry(0.18,0.18,0.5,16), steelMat); stud.name='stud'; stud.position.set(balancePos.x+3.2,5.2,balancePos.z); ...
```
AddPart.

Balance cock:
```
const balanceCock = createBridge('balance_cock', 9, 3.2, 0.35, new THREE.Vector3(balancePos.x,5.8,balancePos.z), 0, bridgeMat);
scene.add; addPart(balanceCock,'balance_cock', new THREE.Vector3(0,1,0), 8);
```
Need createBridge returns Mesh. It sets name. Good.
But balance cock centered at balance, extends. Fine.

Barrel bridge:
```
const barrelBridge = createBridge('barrel_bridge', 12, 3.6, 0.35, new THREE.Vector3((barrelPos.x+0)/2,5.2,0), 0, bridgeMat);
```
Position midpoint between barrel and center (-3.36,5.2,0). It covers. AddPart. 
Train bridge:
Maybe from center to fourth? Use length 14 width 3.4 at midpoint between center and fourth? `new THREE.Vector3((0+fourthPos.x)/2,5.0,(0+fourthPos.z)/2)` rotation? Need align along vector from center to fourth. Compute angle `Math.atan2(fourthPos.z, fourthPos.x)`? For a box length along x, rotation.y = -angle? Need if shape length along x, to align with vector (dx,dz), rotation.y = -Math.atan2(dz,dx). Use. Position midpoint. Length = distance center-fourth maybe 7.2? Actually center to fourth distance sqrt(3.8^2+5.889^2)=7.0. Use length 9. Add. But train bridge should cover third/fourth. Could position at (3.6,5.0,2.9), rotation -atan2(5.889,3.8)=-0.998. Good. AddPart. 
Maybe another bridge for escape? Not necessary. 
Need `createBridge` with rotationY. Good.

Need motion works:
- cannon pinion group at center y=4.0. `createPinion('cannon_pinion',12,MODULE,0.22,steelMat)` position (0,4.0,0). AddPart.
- minute pinion at (1.76,4.0,0). `createPinion('minute_pinion',10,MODULE,0.22,steelMat)`. AddPart.
- minute wheel at (1.76,4.4,0). `createWheel('minute_wheel',30,MODULE,0.18,steelMat,4,0.45,0.65)` radius2.4. AddPart.
- hour wheel ring at center y=4.4. `const hourGeo = internalGearGeometry(4.0,4.8,50,MODULE,0.18); const hourWheel = new THREE.Mesh(hourGeo, steelMat); hourWheel.name='hour_wheel'; ...` AddPart. Need maybe add 3 spokes? no. 
Need hour wheel userData? not train. Could set `{teeth:50, radius:4.0}`. 
Need hour wheel rotation = s.hour. 
Need minute wheel rotation = -s.minute*(12/10). 
Need minute pinion rotation = same as minute wheel? It is on same axis, yes. 
Need cannon pinion rotation = s.minute. 
Need maybe hour wheel at center, cannon pinion inside. Good.

Need ratchet wheel:
```
const ratchet = createWheel('ratchet_wheel',30,MODULE,0.18,steelMat,5,0.45,0.65); ratchet.position.set(barrelPos.x,4.8,barrelPos.z); ...
```
But radius 2.4. AddPart. It may overlap barrel bridge. Fine.
Click:
```
const click = new THREE.Group(); name='click'; position.set(barrelPos.x+2.8,4.8,barrelPos.z+0.8);
const clickArm = new THREE.Mesh(new THREE.BoxGeometry(2.0,0.18,0.35), steelMat); ...
const clickTip = ...
click.add; scene.add; addPart(click,'click', undefined, 8);
```
Need maybe click near ratchet. Good.
Crown/stem/setting lever:
```
const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.22,0.22,6.0,16), steelMat); stem.name='stem'; stem.rotation.z=Math.PI/2; stem.position.set(-15,1.5,0); ...
```
Cylinder axis y, rotate z 90 -> axis x. Good. AddPart.
Crown:
```
const crown = new THREE.Mesh(new THREE.CylinderGeometry(1.2,1.2,1.6,32), steelMat); crown.name='crown'; crown.rotation.z=Math.PI/2; crown.position.set(-18.2,1.5,0); ...
```
AddPart. Maybe add knurl? Could add 12 small boxes as children? But if child, not part. Could create group `crown` with cylinder and knurl boxes. But name crown. Use group. 
```
const crownGroup = new THREE.Group(); crownGroup.name='crown'; crownGroup.position.set(-18.2,1.5,0);
const crownBody = new THREE.Mesh(new THREE.CylinderGeometry(1.2,1.2,1.6,32), steelMat); crownBody.rotation.z=Math.PI/2; ...
for i<16 { const k = new THREE.Mesh(new THREE.BoxGeometry(0.12,0.18,0.25), steelMat); ... } 
```
But boxes positions around x? Crown axis x, knurl around circumference in y-z plane. Position x=0, y=cos*1.2, z=sin*1.2, rotation.x? Could skip. Simple cylinder. AddPart. 
Setting lever:
```
const settingLever = new THREE.Group(); name='setting_lever'; position.set(-12.5,2.0,0.8);
const lever = new THREE.Mesh(new THREE.BoxGeometry(3.0,0.2,0.5), steelMat); ...
const pivot = new THREE.Mesh(new THREE.CylinderGeometry(0.25,0.25,0.4,16), steelMat); ...
```
AddPart.
Need maybe click spring? no.

Need screws. Create 8 at positions:
- barrel bridge (-3.36,5.5,-1.4)
- barrel bridge (-3.36,5.5,1.4)
- train bridge (2.0,5.3,2.0)
- train bridge (5.5,5.3,4.5)
- balance cock (balance.x-2.5,6.1,balance.z-1.0)
- balance cock (balance.x+2.5,6.1,balance.z+1.0)
- plate (10,0.6,-8)
- plate (-10,0.6,8)
Need names screw_1... screw_8. `createScrew` group. AddPart. 
Need screws maybe not on plate? fine.

Need jewels. Create 17. Use array of positions. Need y values. Use `const jewelPositions: THREE.Vector3[] = [...]`. For each createJewel(`jewel_${i+1}`, pos). AddPart with custom dir? For jewels, move radially/up. Default dir from x,z with y .35. For center jewels at x=0, dir up. Good. Distance maybe 14. 
Need chatons around first 5. `createChaton` returns Mesh torus. Position same xz, y+0.05. AddPart. Names chaton_1...chaton_5. 
Need maybe chatons not cover jewel? Torus around. Good.

Need labels. Create after parts. 
```
createLabel('MAINSPRING BARREL', barrelGroup, new THREE.Vector3(0,2.2,0));
...
```
Need label target for plate maybe plate. For balance cock. For crown. For ratchet. For main plate. 
Need labels follow explode. Good.

Need `updateVisuals` function uses variables. Need define after all parts. It references `barrelGroup`, etc. Need all in scope. Good.

Need `computeState` function. It uses `t` global. Need `let t=0;`. 
Need `const state = computeState` maybe. 
Need `const watch = { paused:false, reset:..., step:..., state: computeState, explode: setExplodeImmediate, parts };`
Need `setExplodeImmediate` defined before watch. It uses applyExplode. 
Need `toggleExplode` uses currentExplode. 
Need `let currentExplode=0; let targetExplode=0; let explodeAnimating=false;`
Need `function applyExplode(f:number){ const clamped = Math.max(0, Math.min(1, f)); for... }`
Need `function setExplodeImmediate(f:number){ currentExplode = clamp; targetExplode=currentExplode; explodeAnimating=false; applyExplode(currentExplode); }`
Need `function toggleExplode(){ targetExplode = currentExplode < 0.5 ? 1 : 0; explodeAnimating = true; }`
Need button click. 
Need keydown. 
Need maybe update button text? not necessary.
Need `window.__watch = watch;` after watch. 
Need `window.__ready` after first frame. 
Need `renderer.setAnimationLoop(animate);`

Need `animate`:
```
const clock = new THREE.Clock();
let firstFrame = true;
function animate() {
  const dt = Math.min(clock.getDelta(), 1/30);
  if (!watch.paused) watch.step(dt);
  if (explodeAnimating) {
    const k = 1 - Math.exp(-dt * 5.0); // frame-rate independent
    currentExplode += (targetExplode - currentExplode) * k;
    if (Math.abs(targetExplode - currentExplode) < 0.001) { currentExplode = targetExplode; explodeAnimating = false; }
    applyExplode(currentExplode);
  }
  updateVisuals();
  controls.update();
  renderer.render(scene, camera);
  if (firstFrame) { firstFrame = false; (window as any).__ready = true; }
}
```
Need `watch.step` only t. Good. But if paused, no step. 
Need `updateVisuals` called every frame. It computes state. Good.
Need `applyExplode` only when animating or immediate. Good.
Need if user calls explode(f) while animating, set false. Good.

Need `reset()`: `t=0; updateVisuals();` Should it reset explode? No. "sets time t to 0 and every angle to 0." updateVisuals sets rotations. Good.
Need `step(dt)`: `t += dt;` maybe if dt large. Good. Does not update visuals; next frame. But if paused and external step, render loop still renders and updateVisuals. Good.
Need `state()` returns computeState. Good.
Need `paused` boolean. 
Need `parts` array. 
Need `explode` function. 
Need maybe expose `__watch` before animation. Good.

Need `updateVisuals`:
```
function updateVisuals() {
  const s = computeState();
  barrelGroup.rotation.y = s.barrel;
  mainspring.rotation.y = s.barrel * 0.65;
  arbor.rotation.y = 0; // fixed
  centerWheel.rotation.y = s.center;
  centerPinion.rotation.y = s.center;
  thirdWheel.rotation.y = s.third;
  thirdPinion.rotation.y = s.third;
  fourthWheel.rotation.y = s.fourth;
  fourthPinion.rotation.y = s.fourth;
  escapeWheel.rotation.y = s.escape;
  escapePinion.rotation.y = s.escape;
  palletFork.rotation.y = s.pallet;
  balanceWheel.rotation.y = s.balance;
  hairspring.rotation.y = s.balance * 0.08;
  const breath = 1 + 0.045 * Math.sin(2 * Math.PI * 2.5 * s.t);
  hairspring.scale.setScalar(breath);
  cannonPinion.rotation.y = s.minute;
  minutePinion.rotation.y = -s.minute * (12 / 10);
  minuteWheel.rotation.y = -s.minute * (12 / 10);
  hourWheel.rotation.y = s.hour;
  minuteHand.rotation.y = s.minute;
  hourHand.rotation.y = s.hour;
  secondHand.rotation.y = s.second;
  ratchetWheel.rotation.y = s.barrel * 0.15; // maybe
  // labels
  for (const l of labelSprites) { l.sprite.position.copy(l.target.position).add(l.offset); }
}
```
Need `s.t` exists. computeState returns t. Good.
Need `hairspring.scale.setScalar` scales group including position? Group scale doesn't affect position. Good.
Need `mainspring.rotation.y` but mainspring mesh position at barrel. Good.
Need `arbor.rotation.y = 0` not necessary. 
Need `ratchetWheel` variable. 
Need `minuteHand` etc variables. 
Need if `hairspring` group has child coil; scale. Good.
Need maybe `balanceWheel.rotation.y = s.balance` but balance screws rotate. Good.
Need `palletFork.rotation.y = s.pallet` flips. Good.
Need `escapeWheel.rotation.y = s.escape` negative. Good.
Need `centerWheel` etc. 
Need `secondHand` at fourth axis. Good.
Need `hourWheel` ring rotation. Good.
Need `minuteWheel` rotation. Good.

Need `computeState`:
```
function computeState() {
  const k = Math.floor(5 * t);
  const tau = k / 5;
  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = -k * (2 * Math.PI / 30);
  const fourth = 2 * Math.PI * tau / 60;
  const third = -fourth * (fourthPinionLeaves / thirdTeeth); // 10/75
  const center = 2 * Math.PI * tau / 3600;
  const barrel = -center * (centerPinionLeaves / barrelTeeth); // 12/72
  return { t, balance, pallet, escape, fourth, third, center, barrel, second: fourth, minute: center, hour: center / 12 };
}
```
Need constants `fourthPinionLeaves=10`, `thirdTeeth=75`, `centerPinionLeaves=12`, `barrelTeeth=72`. Use numbers. Could use userData? But computeState before? Use constants. Good. Need exact. 
Need `pallet` even check. `k % 2 === 0` works. For negative even -2%2 = -0, -0 === 0 true. Good.
Need `escape` half tooth per beat. Good.
Need `fourth` one turn per minute. `tau` seconds released. Good.
Need `third` formula. Good.
Need `center`. Good.
Need `barrel`. Good.
Need `second`, `minute`, `hour`. Good.

Need `reset` sets t=0 and updateVisuals. But `updateVisuals` uses `labelSprites` defined. Good. 
Need `watch` object. 
Need `window.__watch = watch;` 
Need maybe `window.__watch.parts = parts` already. 
Need `window.__watch.state` function. Good.

Need `createLabel` uses `labelSprites` array defined before. Need define `const labelSprites: LabelSprite[] = [];` before function? Function can reference later const? If function called after initialization, okay. But `createLabel` defined before `labelSprites`? Function declaration hoisted, but `labelSprites` const in TDZ until initialized. Called after. Fine. But TypeScript may complain block-scoped variable used before declaration? If function body references later const, TS allows? It might error "Block-scoped variable 'labelSprites' used before its declaration" only if used in initializer? Function body not executed. Usually okay. To be safe define `const labelSprites: LabelSprite[] = [];` near top before createLabel. Need type `interface LabelSprite { sprite: THREE.Sprite; target: THREE.Object3D; offset: THREE.Vector3; }`. Define before. Good.

Need `createLabel` uses `renderer.capabilities.getMaxAnisotropy()`? renderer defined. Good.

Need `makeLabelTexture` uses `document`. Good.

Need `makeEngravingTexture` and plane. Need add engraving to train bridge. 
```
const engravingTex = makeEngravingTexture('UNITAS 6497 17 JEWELS SWISS MADE');
const engravingMat = new THREE.MeshBasicMaterial({map:engravingTex, transparent:true, depthWrite:false, polygonOffset:true, polygonOffsetFactor:-2});
const engraving = new THREE.Mesh(new THREE.PlaneGeometry(9,2.25), engravingMat);
engraving.rotation.x = -Math.PI/2;
engraving.position.set(0,5.55,2.5); // on train bridge? Need bridge at y=5.0, top y=5.2. Put y=5.45.
engraving.name='engraving';
scene.add(engraving); // not part? Could addPart? It is text. Maybe not. But unique name. 
```
Need if train bridge position not at 0. Engraving on bridge maybe at (2.0,5.35,2.0). Need rotate to align? PlaneGeometry in XY, rotateX(-PI/2) -> XZ. Text orientation along x. Good. Position on train bridge. 
Need maybe addPart? If explode, engraving should move with bridge? If not, it stays. Better attach as child of trainBridge? But trainBridge is mesh with geometry; can add child plane. But child position relative. If trainBridge rotates, engraving rotates. Good. Add as child. But trainBridge is Mesh; can add child. Need name unique. `trainBridge.add(engraving);` But engraving position local. Need set local y = thickness/2 + .02? Since trainBridge geometry centered at y=0, top y=0.175. Child plane at y=0.2. But trainBridge mesh position at y=5.0, rotation.y. Child local. Good. Need plane rotation.x=-PI/2. Text. But if trainBridge rotates, child rotates. Fine. Need not addPart. 
Need create trainBridge before engraving. Good. 
Need if trainBridge is Mesh with geometry and material. Add child. Good. 
Need engraving text maybe on bridge. Good.

Need labels. Use `createLabel` after all. Need target `trainBridge` maybe. Good.

Need `createBridge` function returns Mesh. It uses `roundedRectShape`. Need shape length along x, width along y. After rotateX(-PI/2), shape y -> -z. So width along z. Good. Position. Rotation.y. Good.

Need `roundedRectShape(width, height, radius)` with width along x, height along y. For bridge length width. Good.

Need `createScrew` group. Need `slot` material dark. Use `darkMat`. Need group position. AddPart. Good.

Need `createJewel` mesh. Need `rubyMat`. AddPart. 
Need `createChaton` mesh. Use TorusGeometry. Need rotateX. AddPart. 
Need `jewelPositions` array. Need y values. 
Let's list 17 with names:
1 barrel arbor: (barrelPos.x, 5.2, barrelPos.z)
2 center: (0,5.2,0)
3 third: (thirdPos.x,5.2,thirdPos.z)
4 fourth: (fourthPos.x,5.2,fourthPos.z)
5 escape: (escapePos.x,4.2,escapePos.z)
6 pallet: (palletPos.x,4.2,palletPos.z)
7 balance: (balancePos.x,6.0,balancePos.z)
8 cannon: (0,4.6,0)
9 minute wheel: (1.76,4.6,0)
10 hour wheel: (0,4.8,0)
11 ratchet: (barrelPos.x,4.9,barrelPos.z)
12 click: (barrelPos.x+2.8,4.9,barrelPos.z+0.8)
13 setting lever: (-12.5,2.2,0.8)
14 stem: (-15,1.8,0)
15 crown: (-18.2,1.8,0)
16 fourth upper: (fourthPos.x,5.8,fourthPos.z)
17 third upper: (thirdPos.x,5.8,thirdPos.z)
Need some jewels at same xz but different y. Fine. 
Need chatons around first 5? `for i<5 createChaton`. Position y+0.05. AddPart. 
Need if jewel at crown outside plate? okay.

Need screws positions. Use `createScrew` with y. Need maybe screw heads above bridges. Good.

Need `addPart` for screws. For screw group, base position. Explode dir radial. Good.

Need labels target. 
```
createLabel('MAINSPRING BARREL', barrelGroup, new THREE.Vector3(0,2.4,0));
createLabel('CENTER WHEEL', centerWheel, new THREE.Vector3(0,2.0,0));
...
```
Need labels for main plate maybe at (0,2.0,0) but center wheel label. Use plate label at (-12,2.0,-10)? Actually target plate position 0, offset (-10,2,-10). Good. 
Need label for balance cock. 
Need label for crown. 
Need label for ratchet. 
Need maybe label for hairspring. 
Need label for pallet. 
Need label for escape. 
Need label for fourth. 
Need label for third. 
Need label for mainspring. 
Need label for minute/hour? Not main. 
Need at least main parts. Good.

Need `createLabel` sprite scale. For long text, scale 5.5. Use `const scale = Math.max(3.5, text.length * 0.11);` Sprite scale (scale, scale*0.25,1). But canvas aspect 4:1. Use (5,1.25). For long text maybe 6.5. 
Need label material depthTest false. Good.

Need `makeLabelTexture`:
```
const canvas = document.createElement('canvas'); canvas.width=512; canvas.height=128; const ctx=...; ctx.clearRect; ctx.fillStyle='rgba(8,8,8,0.78)'; ctx.fillRect(4,4,504,120); ctx.strokeStyle='rgba(255,255,255,0.35)'; ctx.lineWidth=3; ctx.strokeRect(4,4,504,120); ctx.fillStyle='#f5f0e6'; ctx.font='bold 34px Arial'; ctx.textAlign='center'; ctx.textBaseline='middle'; ctx.fillText(text,256,64); const tex=new THREE.CanvasTexture(canvas); tex.colorSpace=THREE.SRGBColorSpace; return tex;
```
Need if text too long, font 30. Fine.

Need `makeEngravingTexture`:
```
canvas 1024x256; ctx.clearRect; ctx.font='bold 58px Georgia'; ctx.textAlign='center'; ctx.textBaseline='middle'; ctx.fillStyle='rgba(20,15,8,0.92)'; ctx.fillText(text,512,128); ctx.fillStyle='rgba(255,255,255,0.18)'; ctx.fillText(text,512,126); ...
```
Need text maybe width. Fine.

Need `makePerlageTexture`: Use `ctx.createRadialGradient`. Need `ctx` non-null. 
Need `makeGenevaTexture`. 
Need maybe `makeNoise`? no.

Need `spiralGeometry`:
```
function spiralGeometry(r0:number, r1:number, turns:number, tubeRadius:number, segments=240): THREE.TubeGeometry {
  const pts: THREE.Vector3[] = [];
  for (let i=0; i<=segments; i++) {
    const u = i/segments;
    const a = u * Math.PI * 2 * turns;
    const r = r0 + (r1-r0)*u;
    pts.push(new THREE.Vector3(Math.cos(a)*r, 0, Math.sin(a)*r));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  return new THREE.TubeGeometry(curve, segments, tubeRadius, 4, false);
}
```
Need for mainspring maybe turns 7. Good.

Need `createWheel` uses `gearGeometry`. Need `spokeLen` maybe negative? For small. Use `const innerR = radius * innerFactor; const spokeLen = Math.max(0.1, innerR - hubRadius*0.8);` Position at hubRadius + spokeLen/2? Actually if spoke starts at hubRadius*0.8 and ends at innerR, length = innerR - hubRadius*0.8. Center = (hubRadius*0.8 + innerR)/2. Use. 
```
const start = hubRadius*0.8; const len = Math.max(0.1, innerR-start); const mid = start + len/2;
box.position.set(Math.cos(angle)*mid,0,Math.sin(angle)*mid);
```
Need box geometry length along x, width along z. rotation.y=-angle. Good.
Need hub cylinder height thickness*1.4. Good.
Need rim geometry with hole. Good.
Need `rim.castShadow`. 
Need group. 
Need `group.userData = { teeth, radius }` then override. Good.

Need `createPinion`: rim geometry with inner radius radius*0.25. For leaves 8 radius .64, inner .16. Good. Hub radius radius*0.35. Add. 
Need `group.userData = { leaves, radius }`. Good.

Need `createBridge`: 
```
function createBridge(name:string, length:number, width:number, thickness:number, pos:THREE.Vector3, rotY:number, mat:THREE.Material): THREE.Mesh {
  const shape = roundedRectShape(length,width,Math.min(width*0.45,1.2));
  const geo = new THREE.ExtrudeGeometry(shape,{depth:thickness,bevelEnabled:true,bevelSize:0.1,bevelThickness:0.08,bevelSegments:2,curveSegments:24});
  geo.rotateX(-Math.PI/2); geo.translate(0,-thickness/2,0);
  const mesh = new THREE.Mesh(geo, mat); mesh.name=name; mesh.position.copy(pos); mesh.rotation.y=rotY; mesh.castShadow=true; mesh.receiveShadow=true; return mesh;
}
```
Need `mat` type THREE.Material. Mesh constructor accepts Material | Material[]. Good.
Need `roundedRectShape`:
```
function roundedRectShape(w:number,h:number,r:number): THREE.Shape {
 const s=new THREE.Shape(); const x=-w/2, y=-h/2;
 s.moveTo(x+r,y); s.lineTo(x+w-r,y); s.quadraticCurveTo(x+w,y,x+w,y+r); s.lineTo(x+w,y+h-r); s.quadraticCurveTo(x+w,y+h,x+w-r,y+h); s.lineTo(x+r,y+h); s.quadraticCurveTo(x,y+h,x,y+h-r); s.lineTo(x,y+r); s.quadraticCurveTo(x,y,x+r,y); return s;
}
```
Need shape close? It ends at start. Good.

Need `createScrew`:
```
function createScrew(name:string, x:number,y:number,z:number, scale=1): THREE.Group {
 const g=new THREE.Group(); g.name=name; g.position.set(x,y,z);
 const shaft=new THREE.Mesh(new THREE.CylinderGeometry(0.16*scale,0.16*scale,0.5*scale,16), bluedMat); shaft.name=`${name}_shaft`; shaft.position.y=-0.1*scale; ...
 const head=new THREE.Mesh(new THREE.CylinderGeometry(0.42*scale,0.42*scale,0.16*scale,24), bluedMat); head.name=`${name}_head`; head.position.y=0.22*scale; ...
 const slot=new THREE.Mesh(new THREE.BoxGeometry(0.62*scale,0.035*scale,0.1*scale), darkMat); slot.name=`${name}_slot`; slot.position.y=0.31*scale; slot.rotation.y=0.4; ...
 g.add(shaft,head,slot); return g;
}
```
Need `bluedMat` and `darkMat` defined before function? Function called after materials. Function declaration can reference later const? It is called after. TypeScript may allow. To be safe define materials before functions? But functions use materials. We can define materials before helper functions? But materials need textures/renderer. We can structure: setup renderer, textures, materials, then helper functions, then build. Function declarations hoisted, but const materials initialized before calls. Fine. TypeScript may complain "Block-scoped variable 'bluedMat' used before its declaration" if function body references const declared later? I think TS allows function declarations referencing later variables because not executed. Example `function f(){ console.log(x); } const x=1;` compiles. Yes.

Need `createJewel`:
```
function createJewel(name:string, pos:THREE.Vector3): THREE.Mesh {
 const m=new THREE.Mesh(new THREE.CylinderGeometry(0.28,0.28,0.14,24), rubyMat); m.name=name; m.position.copy(pos); m.castShadow=false; m.receiveShadow=false; return m;
}
```
Need `createChaton`:
```
const m=new THREE.Mesh(new THREE.TorusGeometry(0.38,0.08,8,24), goldMat); m.rotation.x=Math.PI/2; m.name=name; m.position.copy(pos); return m;
```
Need torus axis y after rotate. Good.

Need `createLabel` uses `labelSprites`. 
```
function createLabel(text:string, target:THREE.Object3D, offset:THREE.Vector3) {
 const tex=makeLabelTexture(text); const mat=new THREE.SpriteMaterial({map:tex, transparent:true, depthTest:false, depthWrite:false});
 const sprite=new THREE.Sprite(mat); sprite.name=`label_${text.replace(/\s+/g,'_').toLowerCase()}`; sprite.scale.set(5.2,1.3,1); sprite.renderOrder=100; scene.add(sprite); labelSprites.push({sprite,target,offset});
}
```
Need unique names? Labels not parts, but names unique. Good. 
Need `sprite.position` initial. updateVisuals sets. 
Need `labelSprites` type. Good.

Need build labels after all. 
Need `updateVisuals` references labelSprites. Good.

Need `window.__watch` after watch. Need `window.__scene` etc. Set after renderer. 
Need maybe `window.__watch.parts` includes parts. Good.

Need `parts` array includes main_plate, barrelGroup, mainspring, arbor, centerWheel, centerPinion, thirdWheel, thirdPinion, fourthWheel, fourthPinion, escapeWheel, escapePinion, palletFork, balanceWheel, hairspring, stud, balanceCock, barrelBridge, trainBridge, cannonPinion, minutePinion, minuteWheel, hourWheel, ratchetWheel, click, stem, crown, settingLever, screws 8, jewels 17, chatons 5. Count >40. Good.
Need "mainspring_barrel, mainspring, arbor, center_wheel, third_wheel, fourth_wheel, escape_wheel, their pinions, pallet_fork, balance_wheel, hairspring, balance_cock, stud, crown, stem, setting_lever, click, ratchet_wheel, cannon_pinion, hour_wheel, minute_wheel, the 17 jewels named jewel_1 ... jewel_17 (at the pivots), the main plate and the bridges, and the screws." We have all. Need `mainspring_barrel` group name. Good. Need `mainspring` mesh. Good. Need `arbor`. Good. Need `center_wheel`, `third_wheel`, `fourth_wheel`, `escape_wheel`. Good. Pinions: center_pinion, third_pinion, fourth_pinion, escape_pinion. Good. `pallet_fork`. `balance_wheel`. `hairspring`. `balance_cock`. `stud`. `crown`. `stem`. `setting_lever`. `click`. `ratchet_wheel`. `cannon_pinion`. `hour_wheel`. `minute_wheel`. `jewel_1`...`jewel_17`. `main_plate`. bridges: barrel_bridge, train_bridge, balance_cock. Screws: screw_1...screw_8. Good. 
Need "At least 40 separate meshes" scene has many. Good.
Need "Each train wheel stores its data in userData: { teeth, pinion, radius, pinionRadius }". We set for barrel, center, third, fourth, escape. Barrel pinion 0. Good. Need maybe center wheel userData pinion 12. Third 10. Fourth 10. Escape 8. Good. 
Need "their pinions" separate. Good.
Need "Placement: with explode(0), distance between axes equals wheel.radius + next.pinionRadius". We set positions exact using radii. Need verify barrel->center: barrelPos.x=-6.72, center 0, distance 6.72 = barrelRadius 5.76 + centerPinionRadius .96. Good. Center->third: thirdPos.x=7.2, distance 7.2 = centerRadius 6.4 + thirdPinionRadius .8. Good. Third->fourth: distance 6.8 = thirdRadius 6.0 + fourthPinionRadius .8. Good. Fourth->escape: distance 7.04 = fourthRadius 6.4 + escapePinionRadius .64. Good. 
Need "Each wheel drives the PINION of the next one; meshing wheels turn in opposite directions." Our angles: barrel negative, center positive, third negative, fourth positive, escape negative. Good. Center pinion rotates center positive; barrel negative. Third pinion rotates third negative; center positive. Fourth pinion rotates fourth positive; third negative. Escape pinion rotates escape negative; fourth positive. Good. 
Need "escape wheel turns once per 6 s, 10 times a minute". state escape -k*2π/30. k=5t, so angle rate -5*2π/30=-π/3 rad/s = -60°/s, one turn 6s. Good. 
Need "whole train moves in small jumps 5 per second." state uses tau=k/5. Good. 
Need "balance passes 0 at each beat" balance=1.2π sin(2π2.5t). At t=k/5, sin(2π2.5*k/5)=sin(π k)=0. Good. 
Need "pallet flips at each beat". k even. Good.
Need "hairspring breathes". We scale. Good.
Need "cannon pinion, minute wheel and hour wheel (motion works, 12:1) drive hour hand." We set hour = minute/12. Visual hour wheel rotates hour. Good. 
Need "The movement starts ASSEMBLED and running". currentExplode=0, paused=false, t=0. Good. 
Need "E key and button animate". Good. 
Need "explode(f) applies at once". setExplodeImmediate. Good. 
Need "render loop calls step(min(delta,1/30)) when not paused". We do `const dt=Math.min(clock.getDelta(),1/30); if(!watch.paused) watch.step(dt);`. Good.
Need "Rotate every wheel, pinion, fork, balance and hands with angles from state()". We do. Need also ratchet? not state. But every wheel maybe includes ratchet, minute wheel, hour wheel. We set. Need maybe `mainspring` not wheel. Good. 
Need "state returns angles not wrapped". Our formulas no wrapping. Good. 
Need "reset sets time t to 0 and every angle to 0." updateVisuals with t=0. At t=0, k=0, tau=0, balance=0, pallet=0.2 (not 0!). Wait reset says every angle to 0. But state at t=0 gives pallet = 0.2 (k even). That's not 0. Hmm. Requirement reset sets time t to 0 and every angle to 0. But state(0) pallet=0.2. Contradiction? They likely mean reset simulation, angles computed at t=0 (pallet 0.2). But "every angle to 0" maybe they expect rotations zero? Hmm. Need follow exact state formulas. At t=0, pallet=0.2. If reset sets every angle to 0, then state not matching? The spec explicitly says state formulas. I'd prioritize state. But reset should set t=0 and update visuals from state, which gives pallet 0.2. Could manually set pallet rotation 0 on reset? But then picture not match state. Hmm. The phrase "reset(): sets the time t to 0 and every angle to 0." Maybe they expect all rotations zero at reset, but state(0) has pallet 0.2. Could interpret "every angle" as internal angle variables? But state computed. I think use state. Maybe at t=0 pallet should be 0.2 per formula. We'll keep. Could set `palletFork.rotation.y = 0` in reset? But updateVisuals overrides. Not. 
Need maybe `reset` also resets explode? no. 
Need "state(): returns, in radians, computed from t with exact formulas". We do. 
Need "paused boolean: when true render loop must not call step; keeps rendering." We do. 
Need "explode(f): f in [0,1]. 0 assembled, 1 exploded. applies view at once (only E key and button animate)." We do. 
Need "The movement starts ASSEMBLED and running". yes.
Need "camera frames movement from above and in front, close enough to see teeth mesh and escapement; orbit controls." yes.
Need "text label near each main part". yes.
Need "No external assets". yes.

Need potential issue: `RoomEnvironment` uses no external. Good.

Need maybe `PMREMGenerator` fromScene with RoomEnvironment may use WebGL. fine.

Need code compile. Let's write carefully.

Potential issue with `THREE.ExtrudeGeometry` and shape holes: For gear shape, outer contour points start at angle -0.5 pitch for i=0, then line to tip etc. The last tooth ends at angle (teeth-1)*pitch +0.5pitch = 2π -0.5pitch. closePath connects to first at -0.5pitch. Good. The shape is CCW? Points angle increasing, yes. 
Need for inner hole, `absarc(..., true)` clockwise. Good.
Need for internal gear hole, points generated CCW then reversed. Good.
Need for plate holes, `absarc(x, -z, r, 0, 2π, true)` clockwise. Good.

Need `createWheel` rim geometry with inner hole. For wheel with spokes, rim is ring. Good. 
Need `createWheel` for minute wheel etc. Good.

Need `createPinion` with inner hole. Good.

Need `gearGeometry` bevel size maybe too large for small pinion. Use `const bevel = Math.min(module * 0.18, 0.04);` For module .16, .0288. Good. `bevelThickness = Math.min(module*0.15,0.03)`. Good.
Need `curveSegments` maybe 16. Fine.

Need `createBridge` bevel. Good.

Need `makePerlageTexture` repeat. For plate map, if texture repeat 3,3. Good. For bridge map repeat 2,2. 
Need `perlageTex` used as bumpMap. If repeat same. Good.
Need `bridgeTex` used as map. Good.

Need `MeshPhysicalMaterial` with map and color. If map has color, color multiplies. Use color 0xffffff for plate? If map base gold, color white. But we want gilded. Use color 0xffffff, map perlage. For bridge map. Good. 
Need `plateMat` metalness .85 roughness .32. 
Need `bridgeMat` metalness .9 roughness .28. 
Need `brassMat` color 0xc9a24b. 
Need `steelMat` color 0xcfd6df. 
Need `bluedMat` color 0x1b3a6b. 
Need `goldMat` color 0xd4af37. 
Need `rubyMat` color 0x9e0b1f. 
Need `darkMat` color 0x111111. 
Need `handMat` color 0xe8edf5. 
Need `blackMat`? no.

Need `renderer.setClearColor`? scene background. 
Need `scene.environment = envTex;` 
Need maybe `scene.environmentIntensity`? not in older. Use material envMapIntensity. 
Need `scene.fog` maybe. 

Need labels maybe too many. Fine.

Need `button` style. Use `button.style.cssText = 'position:fixed;left:16px;bottom:16px;z-index:10;...'`. TypeScript okay. 
Need keydown. 
Need maybe prevent E when button focused? no.

Need `window.addEventListener('resize', onResize);` 
Need `onResize` uses `window.innerWidth`. Good.

Need `renderer.setAnimationLoop(animate);` after animate defined. 
Need `const clock = new THREE.Clock();` before animate. 
Need `let firstFrame = true;` before animate. 
Need `animate` uses `watch` defined. Good.

Need `updateVisuals` uses `s.t`. computeState returns t. Good.
Need `hairspring.scale.setScalar(breath);` If hairspring group has child coil, scale. Good.
Need `mainspring.rotation.y = s.barrel * 0.65;` But mainspring mesh position at barrel. Good.
Need `ratchetWheel.rotation.y = s.barrel * 0.15;` Maybe ratchet should not rotate? Fine.
Need `arbor` maybe no rotation. 
Need `crown` static. 
Need `click` static. 
Need `settingLever` static. 
Need `stem` static. 
Need `balanceCock` static. 
Need `barrelBridge` static. 
Need `trainBridge` static. 
Need `plate` static. 
Need screws static. 
Need jewels static. 
Need chatons static. 
Need labels follow. Good.

Need `updateVisuals` also update label positions. But if target is `barrelGroup` and group rotation changes, target.position unchanged. Good. If target is `trainBridge` mesh with rotation, position unchanged. Good. 
Need labels for `main_plate` target plate position 0, offset (-10,2,-10). Good.

Need `applyExplode` moves objects. But labels follow target positions. Good. 
Need if explode moves plate down, labels follow. Good.

Need `reset` maybe also `applyExplode`? no.

Need `state` exact. Need `pallet` even check. Good.

Need `watch` object type. Could define:
```
const watch = {
  paused: false,
  reset(): void { t = 0; updateVisuals(); },
  step(dt: number): void { t += dt; },
  state: computeState,
  explode: setExplodeImmediate,
  parts,
};
```
Need `parts` property. Good.
Need `window.__watch = watch;` 
Need maybe `(window as any).__watch = watch;` 
Need `(window as any).__scene = scene;` etc. 
Need `(window as any).__ready = false;` maybe. 
Need after first frame true.

Need `window.__watch.parts` array. Good.

Need `computeState` uses `t` global. Good.
Need `reset` sets t=0. But if `t` is `let t = 0;`. Good.

Need `step(dt)` if dt large. t += dt. Good.

Need `setExplodeImmediate` clamps. Good.
Need `toggleExplode` uses currentExplode. Good.

Need `button` click toggles. 
Need keydown toggles. 
Need maybe `event.key.toLowerCase() === 'e'`. Good.

Need `createLabel` text names. Need sanitize. Use `text.replace(/[^a-z0-9]+/gi,'_')`. Good.

Need `labelSprites` update. 
Need `sprite.position.copy(target.position).add(offset);` If target is group with position. Good. But if target is mesh with geometry and position, okay. 
Need if target is plate with position 0, label offset. Good.

Need `createLabel` initial position maybe. Good.

Need `makeLabelTexture` uses `ctx.fillText`. Good.

Need `makeEngravingTexture` uses `ctx.fillText` twice. Good.

Need `createBridge` with material. Good.

Need `internalGearGeometry` uses `shape.absarc` and hole. Good.

Need `createWheel` with `innerFactor` maybe 0.68. For barrel custom. Good.

Need `createWheel` group userData. Good.

Need `barrelGroup` custom not createWheel. Good.

Need `mainspring` geometry. Good.

Need `arbor` maybe cylinder. Good.

Need `crown` group? Let's create simple mesh. Need name crown. AddPart. Good.

Need `stem` mesh. Good.

Need `settingLever` group. Good.

Need `click` group. Good.

Need `ratchetWheel` createWheel. Good.

Need `jewelPositions` with `new THREE.Vector3`. Need `for (let i=0; i<jewelPositions.length; i++)`. Good.

Need `chaton` positions first 5. Use `jewelPositions[i].clone(); pos.y += 0.06;`. Good.

Need `screws` array. Use `const screwPositions: Array<[number,number,number]> = [...]`. For each createScrew. AddPart. Good.

Need `createScrew` uses `bluedMat` and `darkMat`. Good.

Need `engraving` child of trainBridge. Need trainBridge variable. Build trainBridge before engraving. Good.
Need `trainBridge` position and rotation. Compute:
```
const trainMid = new THREE.Vector3((0 + fourthPos.x)/2, 5.0, (0 + fourthPos.z)/2);
const trainAngle = -Math.atan2(fourthPos.z - 0, fourthPos.x - 0);
const trainBridge = createBridge('train_bridge', 10.5, 3.4, 0.35, trainMid, trainAngle, bridgeMat);
```
But length 10.5 along x. It covers center to fourth. Good. 
Need engraving local position: `new THREE.Vector3(0, 0.22, 0)`? Plane geometry width 8, height 2.0. If child of trainBridge, local y = thickness/2 + 0.02 = 0.195. But trainBridge geometry centered at y=0, top y=0.175. Child plane at y=0.2. Good. `engraving.position.set(0,0.2,0);` `engraving.rotation.x=-Math.PI/2;` But plane geometry in XY, rotateX(-PI/2) -> XZ. Text orientation. Good. 
Need if trainBridge rotation.y, child rotates. Good.
Need `engraving.name='engraving';` unique. 
Need not addPart. 
Need maybe `engraving.renderOrder=2`. 
Need material depthWrite false. Good.

Need `barrelBridge` position midpoint barrel-center. `new THREE.Vector3(barrelPos.x/2,5.2,0)`. Length 11.5, width 3.6, rot 0. AddPart. 
Need `balanceCock` at balance. Length 9, width 3.2, rot 0. AddPart. 
Need maybe `balanceCock` covers hairspring. Fine.

Need `createLabel` for `trainBridge` maybe. Good.

Need `main_plate` holes. Need hole data includes all axes. Use `holeData` with positions. Need shape y = -z. Good. 
Need `plateGeo` bevel. Good.

Need `ground` not part. Add after plate? Before. Good.

Need `scene.add` for all. `addPart` does not add to scene? It should. We can have addPart only register; we must scene.add separately. Or addPart can add to scene? Better addPart just register; but to reduce errors, we can make `addPart` also `scene.add(obj)`? But some objects already added? Could. But if addPart adds, then no need scene.add. But for groups with children, okay. For plate, etc. However for objects like engraving not part. For labels separate. Let's make `addPart(obj,name,customDir?,distance?)` set name, `scene.add(obj)`? But if obj already added? We won't add separately. This simplifies. But for objects that are children? We only call addPart for top-level. Good. Then no scene.add calls. But for `main_plate`, etc. Good. Need `addPart` also push. Let's implement:
```
function addPart(obj: THREE.Object3D, name: string, customDir?: THREE.Vector3, distance?: number): void {
  obj.name = name;
  scene.add(obj);
  parts.push(obj);
  const base = obj.position.clone();
  let dir = customDir ? customDir.clone() : new THREE.Vector3(obj.position.x, 0.35, obj.position.z);
  if (dir.lengthSq() < 1e-6) dir.set(0,1,0);
  dir.normalize();
  const dist = distance ?? (8 + (partRecords.length % 5) * 1.4);
  partRecords.push({object:obj, base, dir, distance:dist});
}
```
Need if obj already has name? We set. Good. 
Need for groups with child names. Good.
Need for plate custom dir. Good.
Need for center wheel custom dir. Good.
Need for mainspring custom dir up. Good.
Need for arbor maybe default radial? At barrel x, dir radial. Good.
Need for crown at x=-18, dir radial. Good.
Need for screws. Good.
Need for jewels. Good.
Need for chatons. Good.
Need for hands. Good.
Need for `balanceCock` etc. Good.
Need for `trainBridge` with rotation. Good.
Need for `engraving` not part. Good.
Need for `ground` not part. Good.

Need `addPart` uses `partRecords` defined before. Good. 
Need `parts` array defined before. Good. 
Need `scene` defined. Good.

Need `createLabel` uses scene.add. Good.

Need `createScrew` returns group. addPart adds. Good.

Need `createJewel` returns mesh. addPart adds. Good.

Need `createChaton` returns mesh. addPart adds. Good.

Need `createBridge` returns mesh. addPart adds. Good.

Need `createWheel` returns group. addPart adds. Good.

Need `createPinion` returns group. addPart adds. Good.

Need `barrelGroup` addPart. Good.

Need `mainspring` addPart. Good.

Need `arbor` addPart. Good.

Need `palletFork` addPart. Good.

Need `balanceWheel` addPart. Good.

Need `hairspring` addPart. Good.

Need `stud` addPart. Good.

Need `crown` addPart. Good.

Need `stem` addPart. Good.

Need `settingLever` addPart. Good.

Need `click` addPart. Good.

Need `ratchetWheel` addPart. Good.

Need `cannonPinion` etc. Good.

Need `minuteWheel`, `hourWheel`. Good.

Need `minuteHand`, `hourHand`, `secondHand`. Good.

Need `centerCap` maybe. AddPart. Good.

Need `jewels` and `chatons`. Good.

Need `screws`. Good.

Need labels. Good.

Need `updateVisuals` references `centerCap`? no. 
Need `minuteHand` etc. Good.

Need `createHand`:
```
function createHand(name:string, length:number, width:number, mat:THREE.Material, tail=0.6): THREE.Group {
 const g=new THREE.Group(); g.name=name;
 const shape=new THREE.Shape();
 shape.moveTo(-tail, -width*0.5);
 shape.lineTo(length*0.75, -width*0.35);
 shape.lineTo(length, 0);
 shape.lineTo(length*0.75, width*0.35);
 shape.lineTo(-tail, width*0.5);
 shape.closePath();
 const geo=new THREE.ExtrudeGeometry(shape,{depth:0.08,bevelEnabled:true,bevelSize:0.02,bevelThickness:0.02,bevelSegments:1,curveSegments:8});
 geo.rotateX(-Math.PI/2); geo.translate(0,-0.04,0);
 const mesh=new THREE.Mesh(geo,mat); mesh.name=`${name}_blade`; mesh.castShadow=true; g.add(mesh);
 return g;
}
```
Need shape y -> -z. Hand extends +x. Good. Tail negative. Group at axis. 
Need minute hand length 7.2, width .45. Hour 4.8, width .6. Second 5.2, width .16. 
Need second hand at fourth axis. 
Need maybe second hand has counterweight tail. Good.

Need `centerCap` cylinder at center y=6.4. Name center_cap. AddPart. 
Need `secondCap` at fourth y=6.3. Name second_cap. AddPart. 
Need not required but nice.

Need `balance staff` child. Good.

Need `hairspring` outer stud. Good.

Need `mainspring` geometry maybe too large. Good.

Need `barrelGroup` children names unique. `mainspring_barrel_rim`, `mainspring_barrel_drum`, `mainspring_barrel_bottom`. Good.

Need `centerWheel` children names unique. createWheel names. Good.

Need `palletFork` children names. Good.

Need `balanceWheel` children names. Good.

Need `crown` simple mesh. Good.

Need `settingLever` group children. Good.

Need `click` group children. Good.

Need `screws` group children. Good.

Need `jewels` names. Good.

Need `chatons` names. Good.

Need `labels` names. Good.

Need maybe `engraving` name. Good.

Need `ground` name? Could set. Not part. 
Need `key` etc no names. 

Need `renderer.domElement` style. 
Need `document.body.style.margin='0';` etc. 
Need `button` style. 
Need `button` text. 
Need maybe `button` aria. no.

Need `window.addEventListener('keydown', (event) => { if (event.key === 'e' || event.key === 'E') { toggleExplode(); } });` 
Need if key repeat? Could ignore `event.repeat`. 
Need `button.addEventListener('click', () => toggleExplode());`

Need `onResize`. 
Need `window.addEventListener('resize', onResize);`

Need `renderer.setAnimationLoop(animate);`

Need `window.__ready` after first frame. Good.

Need maybe `window.__watch` before animate. Good.

Potential TypeScript issue: `const watch = { ... state: computeState, explode: setExplodeImmediate, parts };` `parts` is `THREE.Object3D[]`. Good. 
Need `window.__watch = watch;` 
Need `(window as any).__scene = scene;` etc. 
Need `(window as any).__ready = false;` 
Need after first frame `(window as any).__ready = true;`

Need `computeState` returns object with `t` number. Good.

Need `updateVisuals` uses `const s = computeState();` and `s.t`. Good.

Need `hairspring.scale.setScalar(breath);` If group scale, labels? no.

Need `mainspring.rotation.y = s.barrel * 0.65;` mainspring mesh. Good.

Need `ratchetWheel.rotation.y = s.barrel * 0.15;` Maybe not exact. Fine.

Need `minuteWheel.rotation.y = -s.minute * 1.2;` and `minutePinion.rotation.y = -s.minute * 1.2;` But minute pinion is on same axis as minute wheel. Good.
Need `cannonPinion.rotation.y = s.minute;`
Need `hourWheel.rotation.y = s.hour;`
Need `minuteHand.rotation.y = s.minute;`
Need `hourHand.rotation.y = s.hour;`
Need `secondHand.rotation.y = s.second;`
Need `balanceWheel.rotation.y = s.balance;`
Need `palletFork.rotation.y = s.pallet;`
Need `escapeWheel.rotation.y = s.escape;`
Need `escapePinion.rotation.y = s.escape;`
Need `fourthWheel.rotation.y = s.fourth;`
Need `fourthPinion.rotation.y = s.fourth;`
Need `thirdWheel.rotation.y = s.third;`
Need `thirdPinion.rotation.y = s.third;`
Need `centerWheel.rotation.y = s.center;`
Need `centerPinion.rotation.y = s.center;`
Need `barrelGroup.rotation.y = s.barrel;`
Need `mainspring.rotation.y = s.barrel * 0.65;`
Need `hairspring.rotation.y = s.balance * 0.08;`
Need `hairspring.scale...`
Need labels.

Need maybe `balanceWheel` group has child screws; rotation. Good.

Need `palletFork` group rotation. Good.

Need `escapeWheel` group rotation. Good.

Need `centerWheel` group rotation. Good.

Need `barrelGroup` rotation. Good.

Need `mainspring` mesh rotation. Good.

Need `ratchetWheel` group rotation. Good.

Need `minuteWheel` group rotation. Good.

Need `hourWheel` mesh rotation. Good.

Need `cannonPinion` group rotation. Good.

Need `minutePinion` group rotation. Good.

Need `secondHand` group rotation. Good.

Need `minuteHand` group rotation. Good.

Need `hourHand` group rotation. Good.

Need `centerCap` maybe static. Good.

Need `secondCap` static. Good.

Need `balanceCock` static. Good.

Need `barrelBridge` static. Good.

Need `trainBridge` static. Good.

Need `main_plate` static. Good.

Need `screws` static. Good.

Need `jewels` static. Good.

Need `chatons` static. Good.

Need `crown` static. Good.

Need `stem` static. Good.

Need `settingLever` static. Good.

Need `click` static. Good.

Need `stud` static. Good.

Need `arbor` static. Good.

Need `hairspring` scale. Good.

Need `mainspring` maybe. Good.

Need `barrelGroup` userData. Good.

Need `centerWheel` userData. Good.

Need `thirdWheel` etc. Good.

Need `barrelGroup` userData pinion 0. Maybe requirement "barrel.teeth / center.pinion" uses center pinion. Good.

Need `state` uses constants not userData. Good.

Need maybe `window.__watch.parts` includes parts. Good.

Need no external assets. Good.

Need maybe `RoomEnvironment` uses `PMREMGenerator` which may create render target. Good.

Need `renderer.setAnimationLoop` with `animate` function. Good.

Need `clock.getDelta()` first call maybe 0. Good.

Need `firstFrame` set after render. Good.

Need `window.__ready` true. Good.

Need `window.__scene` etc. Good.

Need final answer single ts code block. No extra. Need ensure code block only. Good.

Let's write code now. Need be meticulous.

Potential issue: `THREE.MeshPhysicalMaterial` `transmission` with `transparent` and `opacity` maybe. Fine.
Potential issue: `CanvasTexture` colorSpace property in older three? likely. If not, TS error? In three r152+, `colorSpace` exists. Good.
Potential issue: `renderer.outputColorSpace` exists. Good.
Potential issue: `RoomEnvironment` import path. Good.
Potential issue: `PMREMGenerator.fromScene` second arg sigma. Good.
Potential issue: `scene.environment` type Texture. Good.
Potential issue: `key.shadow.mapSize.set` okay.
Potential issue: `spot.target` add. Good.
Potential issue: `new THREE.SpotLight(color, intensity, distance, angle, penumbra, decay)` okay.
Potential issue: `new THREE.FogExp2` okay.
Potential issue: `new THREE.CircleGeometry` okay.
Potential issue: `MeshStandardMaterial` ground. Good.
Potential issue: `button.style.cssText` okay.
Potential issue: `document.body.appendChild(button)` okay.
Potential issue: `window.addEventListener('keydown', (event) => { ... })` event inferred KeyboardEvent. Good.
Potential issue: `event.key` okay.
Potential issue: `event.repeat` okay.
Potential issue: `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` okay.
Potential issue: `window.innerWidth` okay.
Potential issue: `camera.aspect` okay.
Potential issue: `renderer.setSize` okay.
Potential issue: `controls.update()` okay.
Potential issue: `renderer.render` okay.
Potential issue: `THREE.MathUtils.degToRad` okay.
Potential issue: `THREE.Vector2` okay.
Potential issue: `THREE.Path` okay.
Potential issue: `shape.holes.push(hole)` okay.
Potential issue: `geo.rotateX` okay.
Potential issue: `geo.translate` okay.
Potential issue: `new THREE.ExtrudeGeometry(shape, { ... })` options type. `bevelSegments` etc. okay.
Potential issue: `curveSegments` in ExtrudeGeometry options? Yes.
Potential issue: `steps` maybe. okay.
Potential issue: `new THREE.TubeGeometry(curve, segments, tubeRadius, 4, false)` okay.
Potential issue: `new THREE.CatmullRomCurve3(pts)` okay.
Potential issue: `new THREE.TorusGeometry` okay.
Potential issue: `new THREE.CylinderGeometry` okay.
Potential issue: `new THREE.BoxGeometry` okay.
Potential issue: `new THREE.PlaneGeometry` okay.
Potential issue: `new THREE.SpriteMaterial` okay.
Potential issue: `new THREE.Sprite` okay.
Potential issue: `sprite.scale.set` okay.
Potential issue: `sprite.renderOrder` okay.
Potential issue: `labelSprites.push` okay.
Potential issue: `const labelSprites: LabelSprite[] = [];` interface. Good.
Potential issue: `target.position` exists. Good.
Potential issue: `offset` Vector3. Good.
Potential issue: `sprite.position.copy(target.position).add(offset);` okay.
Potential issue: `partRecords` interface. Good.
Potential issue: `addPart` uses `partRecords.length` before push. Good.
Potential issue: `distance ?? ...` nullish coalescing. TS target? likely ES2020. If older, maybe. Use ternary to be safe: `const dist = distance !== undefined ? distance : (8 + ...)`. Good.
Potential issue: `customDir ? customDir.clone() : ...` okay.
Potential issue: `dir.lengthSq()` okay.
Potential issue: `dir.normalize()` okay.
Potential issue: `obj.position.clone()` okay.
Potential issue: `scene.add(obj)` okay.
Potential issue: `parts.push(obj)` okay.
Potential issue: `partRecords.push({ object: obj, base, dir, distance: dist });` okay.
Potential issue: `applyExplode` uses `rec.object.position.copy(rec.base).addScaledVector(rec.dir, rec.distance * f);` okay.
Potential issue: `setExplodeImmediate` uses `Math.max`. okay.
Potential issue: `toggleExplode` uses `currentExplode`. okay.
Potential issue: `watch` object methods. okay.
Potential issue: `window.__watch = watch;` okay.
Potential issue: `window.__scene = scene;` okay.
Potential issue: `window.__camera = camera;` okay.
Potential issue: `window.__renderer = renderer;` okay.
Potential issue: `(window as any).__ready = false;` okay.
Potential issue: `firstFrame` variable. okay.
Potential issue: `renderer.setAnimationLoop(animate);` okay.
Potential issue: `animate` function uses `watch` defined. okay.
Potential issue: `clock` defined. okay.
Potential issue: `const dt = Math.min(clock.getDelta(), 1 / 30);` okay.
Potential issue: `if (!watch.paused) watch.step(dt);` okay.
Potential issue: `watch.step` method. okay.
Potential issue: `updateVisuals()` defined. okay.
Potential issue: `controls.update()`. okay.
Potential issue: `renderer.render`. okay.
Potential issue: `if (firstFrame) { firstFrame = false; (window as any).__ready = true; }` okay.

Need maybe `window.__ready` set after first frame but if animation loop not called? It will. Good.

Need `scene.add` for ground. Good.

Need `key` light target? DirectionalLight target default (0,0,0). Good.
Need `rim.target` add. Good.

Need `renderer.shadowMap.enabled = true;` before materials? okay.

Need `plateMat` map. Good.

Need `makePerlageTexture` uses `renderer.capabilities`? no. Set anisotropy after. Good.

Need `makeGenevaTexture` uses. Good.

Need `makeEngravingTexture` uses. Good.

Need `makeLabelTexture` uses. Good.

Need `createLabel` uses `makeLabelTexture`. Good.

Need `createLabel` sprite scale maybe based on text length:
```
const w = Math.max(3.8, Math.min(7.5, text.length * 0.13));
sprite.scale.set(w, w * 0.25, 1);
```
Good.

Need `createLabel` name sanitize. Good.

Need `labelSprites` update. Good.

Need `updateVisuals` after labels created. Good.

Need `reset` calls updateVisuals. Good.

Need `step` doesn't update. Good.

Need `watch.state` returns computeState. Good.

Need `computeState` uses `fourthPinionLeaves` etc constants. Define constants near top:
```
const BARREL_TEETH = 72;
const CENTER_TEETH = 80;
const CENTER_PINION = 12;
const THIRD_TEETH = 75;
const THIRD_PINION = 10;
const FOURTH_TEETH = 80;
const FOURTH_PINION = 10;
const ESCAPE_TEETH = 15;
const ESCAPE_PINION = 8;
const MODULE = 0.16;
```
Need radii:
```
const barrelRadius = MODULE * BARREL_TEETH / 2;
...
```
Need positions use. Good.
Need `computeState` uses `FOURTH_PINION / THIRD_TEETH`, `CENTER_PINION / BARREL_TEETH`. Good.
Need `state` exact. Good.

Need `barrelGroup.userData = { teeth: BARREL_TEETH, pinion: 0, radius: barrelRadius, pinionRadius: 0 };`
Need `centerWheel.userData = { teeth: CENTER_TEETH, pinion: CENTER_PINION, radius: centerRadius, pinionRadius: centerPinionRadius };`
Need third etc. Good.
Need `escapeWheel.userData` with pinion 8. Good.

Need `createWheel` sets userData radius/teeth. Then override. Good.

Need `createPinion` sets userData leaves/radius. Good.

Need `minuteWheel` maybe userData? not required. Could set. Good.
Need `hourWheel` userData. Good.

Need `barrelGroup` custom. Good.

Need `mainspring` mesh. Good.

Need `arbor` mesh. Good.

Need `palletFork` group. Good.

Need `balanceWheel` group. Good.

Need `hairspring` group. Good.

Need `stud` mesh. Good.

Need `balanceCock` mesh. Good.

Need `barrelBridge` mesh. Good.

Need `trainBridge` mesh. Good.

Need `cannonPinion` group. Good.

Need `minutePinion` group. Good.

Need `minuteWheel` group. Good.

Need `hourWheel` mesh. Good.

Need `ratchetWheel` group. Good.

Need `click` group. Good.

Need `stem` mesh. Good.

Need `crown` mesh. Good.

Need `settingLever` group. Good.

Need `screws`. Good.

Need `jewels`. Good.

Need `chatons`. Good.

Need `hands`. Good.

Need `centerCap`, `secondCap`. Good.

Need `engraving` child. Good.

Need `labels`. Good.

Need `ground`. Good.

Need `scene.add` via addPart. Good.

Need `addPart` for `plate` with custom dir. Good.

Need `addPart` for `barrelGroup` with custom? default radial from x=-6.72, y=.35 -> dir (-.999, .052,0). Good. 
Need `addPart` for `mainspring` custom up. Good.
Need `addPart` for `arbor` default radial. Good.
Need `addPart` for centerWheel custom up. Good.
Need `addPart` for centerPinion default at 0 -> up. Good.
Need `addPart` for thirdWheel default radial. Good.
Need `addPart` for thirdPinion default radial. Good.
Need `addPart` for fourthWheel default radial. Good.
Need `addPart` for fourthPinion default radial. Good.
Need `addPart` for escapeWheel default radial. Good.
Need `addPart` for escapePinion default radial. Good.
Need `addPart` for palletFork default radial. Good.
Need `addPart` for balanceWheel default radial. Good.
Need `addPart` for hairspring custom up. Good.
Need `addPart` for stud default radial. Good.
Need `addPart` for balanceCock default radial. Good.
Need `addPart` for barrelBridge default radial. Good.
Need `addPart` for trainBridge default radial. Good.
Need `addPart` for cannonPinion default up (0). Good.
Need `addPart` for minutePinion default radial. Good.
Need `addPart` for minuteWheel default radial. Good.
Need `addPart` for hourWheel default up. Good.
Need `addPart` for ratchetWheel default radial. Good.
Need `addPart` for click default radial. Good.
Need `addPart` for stem default radial. Good.
Need `addPart` for crown default radial. Good.
Need `addPart` for settingLever default radial. Good.
Need `addPart` for screws default radial. Good.
Need `addPart` for jewels default radial. Good.
Need `addPart` for chatons default radial. Good.
Need `addPart` for hands custom up. Good.
Need `addPart` for centerCap custom up. Good.
Need `addPart` for secondCap custom up. Good.

Need `applyExplode` moves all. Good.

Need `explode(0)` assembled. `currentExplode=0`, apply not called initially but positions base. Good. 
Need `explode(1)` immediate. Good.

Need `toggleExplode` from assembled to exploded. Good.

Need `button` text maybe "Explode / Assemble (E)". Good.

Need maybe `button` click toggles. Good.

Need `key E` toggles. Good.

Need `paused` not exposed via button. Fine.

Need `window.__watch.paused` boolean. Good.

Need `window.__watch.reset` etc. Good.

Need `window.__watch.parts`. Good.

Need `window.__watch.state` function. Good.

Need `window.__watch.explode` function. Good.

Need `window.__watch.step`. Good.

Need `window.__watch.paused`. Good.

Need `window.__ready`. Good.

Need final code. Let's compose. Ensure no markdown outside. Use ```ts. Good.

Let's write code.