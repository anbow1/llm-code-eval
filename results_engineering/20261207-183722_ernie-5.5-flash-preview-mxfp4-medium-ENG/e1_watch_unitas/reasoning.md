We need to produce a single TypeScript file satisfying everything. Need think carefully and code. Must compile strict. No assets. Need create renderer canvas, scene, camera controls, RoomEnvironment PMREM. Expose globals. Need window.__watch parts. Need at least 40 meshes unique names. Geometry procedural. Labels via canvas texture allowed (canvas generated). Engraved text procedurally perhaps canvas texture mapped to bridge top or a decal plane. Need plausible mechanics, exact state formulas. Need wheel teeth real extruded shape. Pinions separate toothed parts. Mesh ratios with specified teeth/pinion radii and placement meshing. Explode view. Need no errors.

We need design.

Units 1 mm. Movement in x-z plane horizontal, y vertical. Movement diameter 6497 about 37.2 mm (16.5 lignes). 6497 is 37.2 mm? ETA 6497 16.5''' = 37.2 mm. Thickness ~4.5 mm. Let's use radius 18.5.

Axis layout. Need barrel -> center -> third -> fourth -> escape axes with distances = radius + next pinionRadius. Need fit in plate. Choose ratios per example: barrel 72 center 80 pinion 12 third 75 pinion 10 fourth 80 pinion 10 escape 15 pinion 8. module m = 0.1 mm => radii: barrel r=3.6, center r=4.0, center pinion radius=0.6; third r=3.75 pinion=0.5; fourth r=4.0 pinion=0.5; escape r=0.75 pinion=0.4. Distances:
barrel-center = 3.6+0.6 = 4.2 (barrel drives center pinion). Center-third = 4.0 + 0.5 = 4.5. Third-fourth = 3.75+0.5=4.25. Fourth-escape = 4.0+0.4 = 4.4. Need overall positions. Can arrange along curve. Center wheel maybe at (0,0)? In 6497 center at center. Barrel at left-ish? 6497 layout: barrel at 9-ish, center at center, third at lower right, fourth at 6? Hmm 6497 layout: mainplate 37mm. Barrel at around 9-10 o'clock? Center wheel center, third at ~4:30, fourth at 6? Escape at ~? balance at 9? Let's not need exact but plausible. Need axes within radius maybe 15 mm. Center at origin. Barrel left at (-4.2, 0) maybe. Third at angle -30? Need total. Center -> third distance 4.5; third -> fourth 4.25; fourth -> escape 4.4. Balance at left maybe.

Need space for balance wheel large radius ~5.5 at left/bottom? 6497 balance at 9? The balance is at 9 o'clock (left) and barrel at 12? Hmm 6497 images: large balance at bottom left? Actually Unitas 6497: balance at 9 o'clock? Let's recall. 6497 pocket watch movement: large balance at 9? The crown at 3? 6497 has small seconds at 6. Balance at 9. Barrel at 12. Center at center. Third at 4? Fourth at 6. Escape near 7? Could design.

Need place axes with meshing. Let's use center at (0,0). Barrel at (-4.2, 0) (left), third at (4.5*cos? maybe +4.5 x? no) Need escape and balance. If balance at left, escape nearby. Let's set center (0,0). Third to lower right at angle 30° below x-axis: (3.897, -2.25) distance 4.5. Fourth from third continue to maybe (6.0, -5.0)? distance 4.25? vector 2.103,-2.75 length 3.46 no. Need arrange. We need all within radius and mesh.

Could choose line-ish: center at (0,0), third at (-3.182,-3.182) dist 4.5, fourth at (-6.182,-6.182)? dist 4.25, escape further? too far.

Could place barrel upper-left (-4.2,0), center (0,0), third (3.897,-2.25), fourth (6.68,-5.7) too far. Escape from fourth. Balance maybe left.

Alternative center at 0, barrel at (0, 4.2) top. Third at (-3.897,-2.25) bottom-left. Fourth at (-7.0,-4.5)? dist sqrt(3.103^2+2.25^2)=3.83 not 4.25. Need calculate path. Let's use vectors with desired distances. Choose:
center C=(0,0)
barrel B=(-4.2,0)
third T = (3.897, -2.25) (dist 4.5)
fourth F = (6.68, -5.7)? distance 4.45 maybe. We can tune F = T + (2.25, -3.6): dist 4.245, F=(6.147,-5.85) radius 8.5 within 18.5.
escape E = F + (-2.2, -3.78): dist 4.37, E=(3.95,-9.63), radius 10.4. Balance near (3.95,-9.63) with radius maybe 5.0, at lower area. That works, but escape near balance. Hands center. Barrel left. Crown at 3 o'clock. Bridges over.

But 6497 balance at 9? Not critical. Could put balance left, but then escape near left. We need camera from above/front. Maybe movement orientation x horizontal, z vertical on screen. Coordinates x-z. Camera at (0, 38, 32) looking at center? Top-down-ish from +y and +z. Need labels.

Balance should be at lower-left? Let's maybe set balance at left (x=-10,z=0) and train on right. Let's see meshing with center at 0:
barrel at (0, 4.2) (top). center (0,0). third at (3.897,2.25)? Need third then fourth lower, escape. Balance left maybe. Let's set:
C=(0,0)
B=(0,4.2)
T=(3.897, 2.25) (distance 4.5)
F = T+(1.8,-3.847)= (5.697,-1.597), dist 4.25
E = F+(1.0,-4.284) = (6.697,-5.881), dist 4.4
Balance at (-9,0) maybe, escape at (6.7,-5.9), fork near. The balance is far from escapement but can have pallet fork from escape to balance? In real watch pallet fork near balance. Could place balance at (6.7,-10.5) below escape, fork between. But movement center okay. Or use E around (7,-5.9), balance at (7,-10.5) radius 5.5, fits radius 12. That might be okay. Yet crown at right.

Barrels at top, balance bottom, center at center. Good.

Need pinions on same axis. For each wheel at position, create wheel (toothed) and pinion (toothed) separate meshes, plus arbor maybe. Need each mesh name unique. Mesh group? "Parts array of THREE.Object3D, each unique name". Could add group per part with children. If parts array contains groups and children also names, fine. At least 40 separate meshes with unique names. Need include 17 jewels named jewel_1 ... jewel_17 at pivots. Need main plate and bridges, screws. Need each object with unique non-empty name. Potential duplicate names among children? Ensure unique.

Use helper addPart(name, object, basePos, explodeDir, maybe parent?). The array parts each Object3D. Need unique names. Could have groups with children; each group name. But requirement "parts: array of THREE.Object3D, each with unique non-empty name" maybe all entries unique. Fine.

Need geometry:
- extruded toothed shape for wheels. Need create GearGeometry with teeth, module, teeth, thickness, spokes/crossings. THREE.Shape with outer gear profile, holes for spokes? ExtrudeGeometry supports holes. Build shape with alternating radii and maybe holes. For a wheel with spokes, create outer toothed ring plus inner holes? Extrude with holes that cut out spaces between spokes. Need wheel body ring and spokes. Simpler: gear ring (outer profile + inner circular hole), then add spokes as separate boxes/cylinders? But "Wheels with spokes (crossings), not solid discs" and real toothed gear extruded. We can make a gear shape with central hole and several wedge-shaped holes between spokes, extruded. If shape has holes, extrude creates spokes between holes? Actually material exists between holes and outer ring. Need define e.g. 5 circular/arc holes. For 80 teeth, 5 crossings, holes as sectors around center, leaving spokes. Use shape with holes as sector shapes? Could use 5 "kidney" holes. Simpler create gear ring with central hole plus spokes separate meshes, but wheel would be multiple meshes. Requirement each wheel mesh maybe. Could group wheel as one mesh with shape and holes. Let's implement holes as 5 annular sector holes? ExtrudeGeometry with holes that are sectors: Each hole path can be closed polygon approximating sector between radii r*0.28 and r*0.78 over angle width ~ (2pi/spokes - spoke width). Outer gear ring from r*0.8 to r. If holes sectors, leaves spokes (the material between sector holes) and inner hub. Need central hole? Could leave central material? Pinion separate. For wheel with spokes, center hub can be material. Add center hole? Extruded shape hole central circle radius 0.12 maybe. Good.

Shape coordinates in x-y plane, extrude along z by thickness, then rotate to horizontal: geometry lies in x-y, extrusion z. We want wheel plane x-z with axis y. Rotate mesh -PI/2 about X? A geometry in XY extruded z -> after rotateX(-PI/2), y maps to -z? Let's check: rotateX(-90): (x,y,z)->(x,z,-y). Extrusion z becomes y; shape y becomes -z. Good. Then position y. Could rotate geometry once and mesh.

Gear teeth: need 15-tooth escape wheel special shape maybe pointed/club teeth. Requirement real toothed gear; can use same gear function for escape 15 teeth but escape wheel visually distinct with pointed teeth. Use custom shape maybe. But state exact. Need teeth mesh. We can implement escape gear shape with 15 pointed teeth. Pinions 8 leaves small. For escape, use custom. For barrel etc standard involute-ish trapezoid teeth.

Need module per mesh same. Mesh distance radii. For all use module 0.1, radius = teeth*0.05. Pinion radius = leaves*0.05. Note pinion teeth count 8 => r 0.4. But real pinion leaves maybe 6-12. Good.

Need placement as given. Add wheel at positions with y levels:
- main plate y=0 thickness maybe 1.2 (from -0.6 to 0.6?) Coordinate top y=0? Let's define mainplate center y=-0.5 thickness 1.0, top at y=0. Bridges at y=1.2 maybe. Wheels between plate and bridges y around 0.6. Hands above at y=2.5 etc. Movement thickness 4.5. Let's set mainplate top at 0, thickness 1.2 center y=-0.6. Wheels y=0.55 thickness 0.18? Real wheel thickness 0.15. Pinions thickness 0.25. Arbor. Bridges top around y=1.8 thickness 0.5. Balance at y=0.7 with rim. Hairspring y=1.2 maybe. Balance cock over at y=1.8. Hands above y=2.8, 3.1, 3.4. Crown at side y=0? Stem horizontal.

Need environment. Use RoomEnvironment addon. Import from 'three/addons/environments/RoomEnvironment.js'. PMREMGenerator. Renderer tone mapping ACES, output color space SRGB, shadowMap enabled PCFSoft. Scene background dark. Add floor? A dark background, maybe plane below with shadow. Studio macro. Need soft shadows. Key DirectionalLight with shadow, fill, rim. Maybe SpotLight? Use directional.

Need procedural finishes via canvas:
- Geneva stripes texture: canvas with diagonal/vertical stripes, use as map/roughness maybe. Need no external. Create CanvasTexture. Use MeshPhysicalMaterial for bridges with map maybe color plus roughnessMap. Engraved text: canvas texture with transparent background, text dark? Use as map on a plane slightly above bridge? Could create CanvasTexture with text, apply to plane at y=bridge top + 0.01, rotated horizontal, transparent. That's a mesh; add name "engraving". But parts requirement includes engraved text. It says engraved text on bridge; a decal plane acceptable. Need "UNITAS 6497 17 JEWELS SWISS MADE" maybe split lines. Use canvas 1024x256 transparent, draw text. Plane geometry. Name engraving_text. It will be in parts? yes.

- Perlage on main plate: canvas with overlapping circles. Use as map/roughness/bump? Create 1024 canvas dark/gold base with circles. Set map. Main plate material maybe gold/rhodium. 6497 often rhodium? Could be gilded. We can do warm brass/gold with perlage. Bridge Geneva stripes in steel/rhodium. Need metalness environment. Use MeshPhysicalMaterial with metalness ~1, roughness .25. Maps in sRGB for color? For roughness maybe linear. Set colorSpace SRGB for color map; roughness map no colorSpace. Need maybe anisotropy? Not.

- Polished bevels on bridges: bevelEnabled true, bevelSize, bevelThickness, bevelSegments, and material. Create bridge shape extruded. Maybe use ExtrudeGeometry bevel. Need names.

- Heat-blued screws with slotted heads. Create screw geometry: cylinder shaft + head cylinder with slot (could use shape extrude with slot hole? Simpler cylinder head and a thin dark box slot on top). Each screw group with unique name. Need multiple screws. Heat-blued material blue metallic. Add slot as black/dark thin box. Each group children names unique. At least screws maybe 8.

- Jewels red translucent with gold chatons. Create chaton ring (torus? cylinder ring) gold, jewel as small cylinder/sphere red MeshPhysicalMaterial transmission .4, thickness .2, ior 1.76, clearcoat. Need 17 named jewel_1...jewel_17. Place at pivots: barrel arbor (2? top/bottom), center (2), third (2), fourth (2), escape (2), pallet (2), balance (2), maybe setting? total 14. Need 17. Add 3 extra at winding/setting? Could place at crown/stem? But requirement at pivots. Add jewel_15,16,17 at e.g. ratchet/click? Hmm "17 jewels named jewel_1 ... jewel_17 (at the pivots)". Need 17. We can place 2 at each of 7 pivots =14, plus 3 at motion works? But jewels at pivots. 6497 17 jewels: 2 each for barrel, center, third, fourth, escape, pallet, balance =14; plus 2 for? maybe 17 includes 2 at setting? Could add jewel_15/16 at minute/hour wheel pivots and jewel_17 at stem? But "at pivots" broad. Do 17. Each unique name. Need not necessarily all on axes? Could create small red cylinders at y levels.

- Mainspring: spiral ribbon inside barrel. Could use TubeGeometry along spiral curve? Mainspring is flat ribbon; use custom ribbon geometry or TubeGeometry with rectangular? Simpler create a flat spiral ribbon mesh via custom BufferGeometry with inner/outer edges and thickness. Need visible maybe inside barrel with open? Barrel could be a drum with open top? A cylinder shell plus lid? Need mainspring visible. Use barrel as ring (open top) and mainspring spiral inside. Barrel named mainspring_barrel; mainspring separate. Arbor center. Ratchet wheel on top of barrel arbor? Need click and ratchet wheel. Crown, stem, setting lever, click.

- Barrel wheel teeth on outside? The barrel itself is a toothed wheel (barrel teeth 72) and contains mainspring. In real, barrel is a drum with teeth. We can create barrel as gear ring with open center and bottom/top? Our gear shape extruded could be ring with central hole; but mainspring inside. Need visible from above. Create barrel as toothed ring (outer gear with large central hole), plus bottom disc maybe, plus lid? If lid covers spring, not visible. Could make barrel open top (skeletonized) for visibility. Use toothed ring and bottom plate. Add mainspring spiral at y slightly above bottom inside. Barrel teeth mesh center pinion. Good.

- Ratchet wheel on barrel arbor top maybe at y=1.3, toothed wheel with click. Add crown at x=18.5? Movement radius 18.5, crown at x=20. Stem along x from crown to setting lever. Ratchet wheel center at barrel position? In real ratchet wheel on barrel arbor. Add ratchet wheel at barrel axis top y=1.4. Click near. Winding stem at x maybe 18? Need within scene.

- Motion works: cannon pinion around center axis above, minute wheel, hour wheel. Cannon pinion at center (0,0), y maybe 2.2; minute wheel at some offset, hour wheel concentric? In real motion works: cannon pinion (center) drives minute wheel, which drives hour wheel (concentric with cannon). Need 12:1. We can create cannon pinion with e.g. 12 leaves? minute wheel 36? hour wheel 48? Need ratio. Requirement "cannon pinion, minute wheel and hour wheel (motion works, 12:1) drive hour hand." We can model with teeth counts and positions. Need maybe not measured. Use cannon pinion 12, minute wheel 36, hour wheel 48? Ratio hour/min = 1/12. If cannon pinion (12) drives minute wheel (36) and minute wheel pinion (12) drives hour wheel (48)? Then hour wheel turns 12/48=1/4 of minute wheel? Need 1/12 of center. Let's design: cannon pinion fixed to center (1 rev/hr). It drives minute wheel (say 36 teeth) -> minute wheel rotates 1/3 center. Minute wheel has pinion 12 that drives hour wheel 48 -> hour wheel rotates (1/3)*(12/48)=1/12 center. Good. Need minute wheel offset distance = cannon pinion radius + minute wheel radius (module maybe 0.08? use module 0.08 for motion works). But the hour wheel is concentric with center, so minute wheel must mesh with both cannon pinion and hour wheel? In real, minute wheel is between and meshes cannon pinion and hour wheel; hour wheel is concentric with center with internal teeth? Actually hour wheel is a ring gear around cannon pinion, driven by minute wheel. We can model hour wheel as a large ring with teeth on inner? Complex. Simpler: place minute wheel at offset, with two pinions? We can create cannon pinion at center, minute wheel at (distance) meshing cannon, and hour wheel as a large ring around center (maybe radius 3) with teeth on outside? Minute wheel's pinion meshes hour wheel's teeth. But if hour wheel surrounds center, minute wheel at radius ~? Need geometry. Could approximate: hour wheel as large toothed ring centered at center, radius ~2.5, with central hole; minute wheel at radius 3.0, its pinion meshes outer teeth of hour wheel. But cannon pinion at center inside hour wheel. Minute wheel drives cannon? Wait cannon pinion drives minute wheel; minute wheel pinion drives hour wheel. If hour wheel is concentric with center and toothed on outside, minute wheel at radius hour radius + pinion radius. Cannon pinion radius small; minute wheel radius maybe? Need minute wheel mesh cannon: distance = cannon radius + minute wheel radius. If minute wheel at radius R, cannon at center, distance R. So R = r_cannon + r_minuteWheel. Hour wheel radius maybe R - r_minutePinion? For minute wheel pinion to mesh hour wheel outer teeth, distance between centers = r_hour + r_minutePinion. If hour wheel centered at center, distance = R. So r_hour + r_minutePinion = R. Choose module 0.08, cannon 12 => r=.48. minute wheel 36 => r=1.44. R=1.92. minute pinion 12 => r=.48. hour wheel radius =1.44. So hour wheel outer radius 1.44, cannon radius .48, minute wheel at 1.92, pinion radius .48. But hour wheel and cannon pinion concentric with radii .48 and 1.44, fine. Minute wheel at 1.92, its body radius 1.44 extends from .48 to 3.36; it overlaps hour wheel? Real wheels at different y levels. We can put cannon y=2.2, minute wheel y=2.35, hour wheel y=2.5. Hour wheel ring at y=2.5. Minute wheel pinion at y=2.5? Could have minute wheel body at 2.35 and pinion at 2.5. Good. Need center wheel below. Hands: hour hand attached to hour wheel at y=3.0, minute hand to cannon at y=3.3, second hand to fourth at y=3.6? But fourth wheel at offset, small seconds subdial at fourth axis. Need seconds hand at fourth axis. In 6497 small seconds at 6. Our fourth at (5.7,-1.6), not at 6. Hmm. Could reposition train so fourth at bottom (0,-?); but center? Let's think.

Need small seconds hand at fourth wheel. In 6497 fourth at 6 o'clock (bottom). Our fourth at (5.7,-1.6), not ideal but okay. Could adjust layout to fourth at (0,-8)? Need mesh distances. Center at (0,0), third? If fourth at (0,-8), distance center-fourth not directly meshed (center->third->fourth). Need center-third 4.5, third-fourth 4.25. Place third at (4.0,-2.0), fourth at (0,-8)? distance from third sqrt(16+36)=7.2 no. Place third at (2.0,-4.0), fourth at (0,-8): distance 4.47 close. Center-third distance 4.47. Good! So center (0,0), third (2.0,-4.0), fourth (0,-8.0), escape from fourth. Then fourth at bottom center. Great. Need escape distance 4.4 from fourth. Place escape at (-3.5,-5.3)? distance from fourth sqrt(12.25+7.29)=4.42. Balance near escape maybe left/lower. Barrel top. This layout more 6497-like: barrel top, center, third lower-right, fourth bottom, escape left-bottom, balance left. Nice. Let's use:
C = (0,0)
B = (0, 4.2) (barrel above center)
T = (2.0, -4.0) (distance sqrt(4+16)=4.4721 not exactly 4.5; need exact 4.5). Choose T=(2.0,-4.031128874? sqrt(20.25-4)=4.03113). Let's use exact via angle: distance 4.5 at angle -63.435°? x=2.0, z=-sqrt(4.5^2-4)= -4.03113. Fine. Or choose T=(2.25,-3.897) distance 4.5. Fourth at (0,-8)? distance T-F = sqrt(2.25^2+4.103^2)=4.68 not 4.25. Need solve. Let T=(x,z), F=(0,-8), distance 4.25. Also center-T distance 4.5. Solve x^2+z^2=20.25; x^2+(z+8)^2=18.0625. Subtract: (z+8)^2 - z^2 = -2.1875 => 16z+64=-2.1875 => z=-4.13671875. x=sqrt(20.25-17.112)=1.771. So T=(1.771,-4.137), F=(0,-8). Good. Fourth at bottom. Escape distance 4.4 from F. Choose E=(-3.5,-5.5): dist sqrt(12.25+6.25)=4.301. Need exact. Let E = F + 4.4*(cos angle, sin angle). Choose angle 210°? (-3.81,-2.2) => E=(-3.81,-10.2) too low. Choose angle 150°? (-3.81,2.2) => E=(-3.81,-5.8). distance 4.4. Good. E=(-3.81,-5.8). Balance near E further left/down: maybe (-9,-8) radius 5.0. Movement radius 18.5, fine. Pallet fork between escape and balance. Good.

Barrel at (0,4.2) top. Crown at right x=19? Stem from crown to setting lever near x=14. Ratchet wheel at barrel top. Click near barrel.

Balance at (-9,-7.5) maybe. Need balance cock over. Hairspring.

Need gear meshing orientation. We place wheels at exact distances. But teeth need phase alignment to visually mesh. We can rotate each wheel initial phase to mesh. Since state angles start 0, if teeth not aligned may intersect. We can set base rotations for each wheel/pinion such that teeth mesh. Need not perfect but visible. We can compute phase offset based on center line. For external gears, if wheel A at angle θ from B, the tooth of A and gap of B should align. We can approximate with rotation offset. But since state rotates all by different angles, at t=0 assembled. Need set initial rotation offsets. For each mesh pair, choose phase. Could simply rotate pinion by half tooth relative to wheel. Need formula.

Gear shape generated with tooth centered at angle 0? Let's define gear profile starts at angle 0 with tooth? We can set. For two gears with centers along direction φ from A to B. For A, the contact point direction is φ; for B, direction φ+π. For proper mesh, if A has tooth centered at φ, B should have gap centered at φ+π. If gear tooth pattern period 2π/N. We can set A rotation offset such that tooth at contact, B offset such that gap at contact. But each gear also has initial state angle 0. We can set mesh.rotation.y? Since gear geometry rotated to horizontal, rotation about y. Need sign. We can define tooth pattern with tooth centered at angle 0. Then for A, rotation y = φ - 0? For B, gap centered at angle π/N? If tooth centers at multiples 2π/N, gaps at (m+0.5)*2π/N. Need B rotation = (φ+π) - (0.5*2π/N_B) maybe. But also pinion on same axis may need mesh with previous wheel. A wheel's pinion is on same axis and rotates with wheel, so its phase is tied. The wheel and pinion can have arbitrary relative rotation fixed. We can set pinion initial offset to mesh with previous wheel. Need choose.

Because each arbor has wheel and pinion. For barrel: barrel wheel drives center pinion. Barrel has no previous. Center wheel (on center arbor) has pinion driven by barrel, and center wheel drives third pinion. The center wheel and center pinion rotate together, so their relative phase fixed. We can set center pinion phase to mesh barrel, center wheel phase to mesh third pinion. For third: pinion meshes center wheel; wheel meshes fourth pinion. Etc. We can compute initial offsets sequentially. But state angles all zero; actual rotations = state angle + offset. Need ensure at t=0 mesh. We can implement a function to set initial phase offsets for each gear based on parent mesh. Might be complex but doable. Or ignore exact tooth phase; visual still okay. But "teeth really mesh" placement distance. They may intersect if phases off. Better approximate.

Need define gear geometry with tooth centered at angle 0. For a gear with N teeth, tooth angular width maybe 0.45*2π/N, gap 0.55. For meshing, contact should be tooth of driver into gap of driven. We'll set offsets.

Let's define each rotating arbor group? If we group wheel+pinion+arbor, rotating group around y at axis. But wheel and pinion have different initial rotations relative to group. Could create a group per arbor named e.g. center_arbor_group; children wheel and pinion with their own rotation offsets. But requirement parts array each object unique. We can add wheel and pinion as separate meshes with positions; rotate each individually around its own axis. Simpler: each wheel mesh positioned at axis, rotation.y = state angle + offset. Pinion mesh at same axis, rotation.y = state angle + pinionOffset. Arbor cylinder at axis (rotation irrelevant). For hands separate.

Need gear geometry orientation and rotation sign. State angles: fourth positive, third negative, center positive, barrel negative, escape negative. Meshing external gears rotate opposite. Good. Our state formulas already opposite. For wheel/pinion same axis same angle. Need pinion of next rotates same as its wheel. So center pinion angle = center(t)+offset; third wheel angle = third(t)+offset. At t=0, center pinion and third wheel mesh. Good.

To compute offsets:
For pair driver gear D at position pD with teeth ND, driven gear G at pG with teeth NG. Direction from D to G φ = atan2(zG-zD, xG-xD) in x-z plane. But our gear geometry after rotateX(-90) has shape coordinates x, y -> x, -z. The angle in shape coordinates? A point at shape angle α (x=cosα, y=sinα) maps to world x=cosα, z=-sinα. So world angle θ (atan2(z,x)) = -α. Rotation about y by β rotates world x-z: x' = x cosβ + z sinβ? Three rotation Y: x' = x cosβ + z sinβ, z' = -x sinβ + z cosβ. A shape point at α after geometry rotation has world angle -α. After mesh rotation β, world angle = -α - β? Let's derive: initial world (cosα, -sinα). Rotate Y β: x'=cosα cosβ + (-sinα) sinβ = cos(α+β)? cosα cosβ - sinα sinβ = cos(α+β). z' = -cosα sinβ + (-sinα) cosβ = -(sinα cosβ + cosα sinβ)= -sin(α+β). So world angle = -(α+β). Thus a tooth centered at shape α=0 appears at world angle -β. To place tooth at world angle θ, set β=-θ. Good.

For a gear with N teeth, tooth centers at shape α = 2πm/N. World angles = -(2πm/N + β). We can set β such that a tooth center at desired world angle θ: β = -θ - 2πm/N. Mod period. For gap center at θ, need tooth center at θ ± π/N? If tooth width less than half, gap center halfway between teeth. Set β = -θ - π/N (mod 2π/N) for gap at θ. So offsets can be chosen modulo tooth pitch.

But for each gear, the phase offset is fixed; we can choose based on mesh. For driver D, want tooth at contact direction φ (from D to G). Set β_D = -φ (mod 2π/ND). For driven G, want gap at contact direction φ+π (from G to D). Set β_G = -(φ+π) - π/NG (mod 2π/NG). But G may also be driver to next; its phase already determined. We can adjust by multiples of its tooth pitch without changing mesh with previous? Changing by full tooth pitch leaves same tooth pattern, so okay. For G as driver to next, we can choose its phase modulo its pitch to satisfy both? It is fixed by previous mesh modulo pitch; for next mesh, need a tooth at direction to next. We cannot independently set; but because gear has many teeth, there will be some tooth near direction; if not exact, can rotate by multiple of pitch only, which doesn't change pattern. The pattern is fixed; whether a tooth is exactly at contact depends on phase modulo pitch, which is fixed by previous. We can choose previous mesh phase with an integer tooth offset to make next contact align? The phase modulo pitch is fixed, but we can add integer pitches (no change). The contact direction relative to pattern is determined by β modulo pitch. Previous mesh sets β_G modulo pitch. We can choose which tooth of D contacts (integer m) but that changes β_D by full pitch, no effect. So β_G modulo pitch fixed by requirement gap at previous contact. For next mesh, the pattern at next direction may not have tooth exactly; but with many teeth, approximate. Could choose initial global rotation of entire train? Not.

Actually for a gear with N teeth, if gap at one direction, tooth positions are fixed relative. For next mesh, need tooth at another direction. The angular difference between contact directions must be multiple of pitch plus half? We can choose layout angles to satisfy? Not necessary; teeth can mesh with slight phase error if tooth width small. We can make teeth narrow (0.35 pitch) so tolerance. Or we can set each gear's phase independently ignoring previous, causing some intersections. Better to prioritize visual. Use narrow teeth and approximate.

Could also make each wheel/pinion phase independent and set based on its own mesh with next, not previous. For a wheel that is driven by previous and drives next, choose phase to mesh next; previous may be slightly off. With narrow teeth, okay. For pinion, choose phase to mesh previous. This is easier: for each mesh pair, set driver wheel phase to tooth at contact, driven pinion phase to gap at contact. But if driver wheel also driven, its phase set by its next mesh. Fine. For center wheel: set phase to mesh third pinion; center pinion set to mesh barrel. Third wheel set to mesh fourth pinion; third pinion set to mesh center wheel. Fourth wheel set to mesh escape pinion; fourth pinion set to mesh third wheel. Escape pinion set to mesh fourth wheel. Barrel set arbitrary. This yields all meshes except center wheel vs? center wheel drives third pinion, set. Third pinion meshes center wheel, set gap; center wheel phase set for third pinion. Consistent? For pair center wheel (driver) and third pinion (driven), we set center wheel tooth at contact and third pinion gap. Good. For pair barrel (driver) and center pinion (driven), set barrel tooth and center pinion gap. Center pinion phase independent of center wheel. Fine. Third wheel (driver) and fourth pinion: set third wheel tooth, fourth pinion gap. Fourth wheel (driver) and escape pinion: set fourth wheel tooth, escape pinion gap. Escape wheel no next. This works. The driven wheel's phase is set as driver to next; the previous pinion phase set to mesh it. So all meshes satisfied. Great. For each arbor, wheel and pinion phases independent. We can compute offsets:
- barrel wheel: arbitrary 0.
- center pinion: gap at direction from barrel to center (φ_BC). β_CP = -(φ+π) - π/N_CP.
- center wheel: tooth at direction from center to third (φ_CT). β_CW = -φ_CT.
- third pinion: gap at direction from center to third? For driven by center wheel, contact direction from third to center = φ_CT+π. β_TP = -(φ_CT+π) - π/N_TP.
- third wheel: tooth at direction from third to fourth (φ_TF). β_TW = -φ_TF.
- fourth pinion: gap at direction from third to fourth? contact from fourth to third = φ_TF+π. β_FP = -(φ_TF+π) - π/N_FP.
- fourth wheel: tooth at direction from fourth to escape (φ_FE). β_FW = -φ_FE.
- escape pinion: gap at direction from fourth to escape? contact from escape to fourth = φ_FE+π. β_EP = -(φ_FE+π) - π/N_EP.
- escape wheel arbitrary maybe.

Need note gear shape tooth centered at α=0. We'll implement.

But pinion and wheel separate meshes at same axis with different y. Their rotations around y. Good.

Need create gear geometry function. Let's design.

`function createGearGeometry(teeth: number, module: number, thickness: number, spokes = 5, hubRadius = 0.18, rimRatio=0.78): THREE.ExtrudeGeometry`
- pitch radius r = module*teeth/2.
- outer radius = r + module*0.5? For standard gear addendum = module, dedendum=1.25m. But placement uses pitch radii. Teeth outer radius r + 0.5*m? If module 0.1, addendum 0.1. Use outer = r + module*0.55, root = r - module*0.65. For small pinions, root maybe. Need shape.
- Build shape with alternating arcs? Use points for each tooth: for i in 0..teeth-1, angles. Tooth profile: root start, flank to tip, tip arc, flank down. Simpler polygon with 4 points per tooth:
  angle center = i*2π/N.
  halfTooth = (2π/N)*0.22 (tooth width at pitch ~0.44 pitch)
  rootHalf = (2π/N)*0.30
  points at root radius at center - rootHalf, outer radius at center - halfTooth, outer at center + halfTooth, root at center + rootHalf. But this creates gaps. Need closed shape.
Maybe use 6 points: root at center - 0.5*pitch? Let's define pitch angle p=2π/N. Tooth occupies from -0.22p to +0.22p at outer; root from -0.32p to +0.32p. For each tooth i:
  angle a0 = i*p - 0.32p, radius root
  a1 = i*p - 0.22p, radius outer
  a2 = i*p + 0.22p, radius outer
  a3 = i*p + 0.32p, radius root
Then next tooth root at (i+1)p -0.32p. This leaves gap between a3 and next a0 at root radius (arc). Need lineTo points. Good. Use shape.moveTo first, lineTo. This yields trapezoid teeth. For escape wheel, custom pointed teeth: maybe 15 teeth with long pointed. Use shape with each tooth: root at angle -0.5p? tip at center? Actually escape wheel teeth are pointed and lean. Could create 15 triangular teeth: for each i, root at i*p -0.45p, tip at i*p +0.1p at outer radius, root at i*p+0.45p? Hmm. Simpler use same gear but outer radius and 15 teeth; visually okay. But requirement 15-tooth escape wheel. Add distinct spokes maybe 3. We can create `createEscapeWheelGeometry` with pointed teeth: for each tooth, points at root radius angle i*p -0.35p, outer radius angle i*p +0.15p (tip), root radius angle i*p+0.35p. This gives sawtooth. Need closed.

Holes: For wheel with spokes, add central hole? If central hole, arbor visible. For gear ring, add `spokes` sector holes. Need create holes as THREE.Path. For each spoke sector between angles. Let innerR = hubRadius*1.4? outerR = root*0.82. Spoke width angle = 0.18 rad? Number sectors = spokes. For each sector center angle = (i+0.5)*2π/spokes? We want holes between spokes. If spokes at angles i*2π/spokes, holes centered between. Hole sector from angle center - holeHalf to center + holeHalf, radial innerR to outerR. Build path with arc? Use points along arcs. `hole.moveTo(innerR*cos(a0), innerR*sin(a0)); lineTo(outerR*cos(a0),...); absarc?` Need path in shape coordinates. Use lineTo along outer arc and inner arc. Simpler polygon with 8 segments. Add as hole. Ensure hole winding opposite? Three.js Shape holes should be opposite winding? It handles? Usually holes path can be any? ShapeUtils triangulate expects holes. Use `THREE.Path` with points; maybe orientation matters. We can create points clockwise? Outer shape likely CCW. Holes should be CW. We'll generate hole points in clockwise order. But not critical? Let's do.
- central hole: `new THREE.Path(); absarc(0,0,hubRadius,0,2π,true)`? For hole, clockwise true. Add.
- For spokes, if spokes=0 no holes.
Extrude settings: depth thickness, bevelEnabled true? For wheels maybe bevel small 0.01, bevelSegments 1. But many teeth; bevel may be heavy. Use bevelEnabled false for wheels? Polished look via material. Requirement polished bevels on bridges, not wheels. Use bevel false for gears. `curveSegments: 1` maybe. Shape has many line segments. ExtrudeGeometry.
After create, rotateX(-Math.PI/2) and translate? Geometry centered at y? Extrude from z=0 to depth; after rotate, y from 0 to -? Let's compute rotateX(-90): z -> y? Rotation X -90: y' = y cos - z sin = 0*y - (-1)z = z; z' = y sin + z cos = -y. So extrusion z 0..depth becomes y 0..depth. Shape y becomes z'=-y. So geometry lies y 0..thickness. To center at y=0, translate(0,-thickness/2,0). Good. Or position mesh at y center. We'll translate geometry y -thickness/2. Then mesh position y = level.

Need gear material. Steel wheels: MeshPhysicalMaterial color 0xd8dde2, metalness 1, roughness 0.22, clearcoat maybe. Pinions polished steel. Brass? Wheels steel, pinions steel. Bridges rhodium/gold. Main plate gold with perlage. Barrel brass? Use brass.

Need create `makeMetalMaterial` etc.

Need labels. Text label near each main part. Use canvas texture sprites or DOM. Since page only canvas, DOM labels okay? "page has no other HTML" but we can create DOM elements? It says page has no other HTML, but can append? Better use sprites with canvas textures. Create label sprite with canvas text, transparent, scale. Add to scene at positions, maybe always face camera (Sprite). Names unique. Need labels for main parts: barrel, center, third, fourth, escape, pallet, balance, crown, etc. Could create ~10 sprites. They are Object3D? Add to scene but not parts? Fine. Need no external fonts; use sans-serif.

Need environment map. `RoomEnvironment` import. PMREM. `scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;` Need RoomEnvironment constructor maybe no args. In newer three, `new RoomEnvironment()`; `pmrem.fromScene(environment, 0.04)`. Dispose. Set environment intensity? `scene.environmentIntensity = 0.8` maybe property exists in r160? To be safe, set material envMapIntensity individually. Use `scene.environment = envTex`. Need background dark color. Add fog? maybe.

Need renderer:
```
const renderer = new THREE.WebGLRenderer({antialias:true, alpha:false});
renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
```
Need body margin 0? Can set style. Page no other HTML. `document.body.style.margin='0'; document.body.style.overflow='hidden'; background`.
Camera Perspective 35, position maybe (0, 30, 30) looking at (0,0,-1)? Movement in x-z; camera from above/front. If camera at (0, 32, 28), looking at (0,0,-1). Up y. Need see top. Maybe camera at (0, 30, 34) with fov 30. Movement radius 18.5, need fit. Distance ~45, fov 30 vertical extent 2*45*tan15=24, too small. Need distance 70 or fov 40. Use camera at (0, 38, 42), fov 38, target (0,0,0). Vertical extent 2*56*tan19=38.5, fits 37. Good. Maybe (0, 34, 40) distance 52, fov 42 -> 40. Use fov 40, pos (0, 36, 42), target (0,0,0). OrbitControls target (0,0,0), enableDamping. Need import OrbitControls from 'three/addons/controls/OrbitControls.js'. Set minDistance 20 maxDistance 120, maxPolarAngle maybe 1.45 (not below). Camera above and front.

Need lighting. Key directional at (20,40,20), intensity 3? With physically correct? Three r155 lights use physical units? Directional intensity 3 okay. Fill at (-30,20,10) intensity 1.2. Rim at (0,15,-30) intensity 2.5. Add ambient/hemisphere low. Shadows: key castShadow, mapSize 2048, camera bounds ±30, bias. Parts cast/receive. Need floor? A large circle plane at y=-3 dark, receiveShadow, maybe MeshStandardMaterial color 0x050505 roughness .8. But background dark. Could add a subtle circular base. Movement plate itself receives.

Need main plate. Shape maybe circle with cutouts? Use CylinderGeometry radius 18.5 height 1.2 96 segments. But requirement main plate mesh. Could use ExtrudeGeometry circle with holes for jewels? Simpler cylinder. Add perlage texture on top? Cylinder material map applies all sides; okay. Could create a top disc with perlage and side ring. But main plate one mesh named main_plate. Use CylinderGeometry(18.5,18.5,1.2,128). Material with map perlage. Rotate? Cylinder axis y already. Position y=-0.6. Good. Add maybe bevel? Cylinder edges sharp. Could use `CylinderGeometry` with bevel? Not. Fine. Main plate gold/rhodium. Perlage canvas.

Bridges: Need shapes. Use ExtrudeGeometry from 2D shapes in x-z plane. We can create bridge shapes as rounded polygons/rectangles with holes. Need names: barrel_bridge, train_bridge, balance_cock, pallet_bridge, maybe crown/setting. At least bridges. Use `createBridge(name, points, holes, y, thickness, material)`. Shape in XY then rotateX(-90) to horizontal. Need position. Use bevel. Could make:
- barrel_bridge: covers barrel/ratchet area top, shape rounded rectangle from x=-6..6, z=1..8? In shape coords x, y -> world z=-y. Need careful. We can define shape points in world x,z and convert to shape (x, -z) before extrude? If shape coordinates (x, y_shape) map to world (x, z=-y_shape). So to get world z, use y_shape=-z. We'll create helper `shapeFromXZ(points)` mapping. Or define in shape coords and position. Simpler use `THREE.Shape` with points (x, -z). For rounded rectangle maybe use `Shape` with absarc? Could use `roundedRectShape(x,z,w,d,r)` in world coordinates then map. But easier use `THREE.Shape` and `moveTo(x, -z)`. For circles holes, path absarc(x, -z, r, 0, 2π, true). Need.
- Bridges should have holes for pivots/jewels. Add holes at axes. Extrude with bevel. Position y=1.4, thickness .45. Bevel .06. Material Geneva.
- balance_cock: shape over balance, from center to balance, with hole at balance. Maybe a curved arm. Use shape polygon. Add jewel/chatons on top.
- pallet_bridge: small over pallet fork.
- train_bridge: over third/fourth/escape maybe. But if bridge covers wheels, can't see. Real bridges cover some. Need visible mechanics. Use skeletonized bridges with large cutouts, or place bridges at y=1.6 above wheels, but from top they obscure. Could make bridges narrow arms, not full plates. Good. Use several narrow bridges with holes. The wheels visible between.

Need balance cock at y=1.8 over balance, with hairspring visible below? Hairspring at y=1.1, balance cock above at 1.8, but from top cock may cover center of hairspring. Use cock arm from edge to balance center, not full disc. Good.

Need balance wheel: rim torus? Use `TorusGeometry` rotated horizontal? Torus default in XY plane, axis z. Need axis y, rotateX(PI/2) to lie horizontal. Torus radius 5.0, tube 0.35, radialSegments 16, tubularSegments 96. Add screws around rim: small cylinders/spheres. But requirement balance wheel with screws or smooth rim. Add 8 screws as small cylinders on rim, named balance_screw_1... But parts unique. Could group balance wheel with rim and screws? If group, children names unique. But rotating group. Need balance wheel mesh named balance_wheel. Could make group `balance_wheel` containing torus and screws, rotate group. But requirement parts array includes balance_wheel; group is Object3D. Good. However "at least 40 separate meshes" groups with children count. We can add group to parts. Need unique names. We'll create group name balance_wheel, add torus mesh name balance_rim, screws names. Then parts includes group and maybe children? If parts includes group only, children still meshes. At least 40 separate meshes in scene. Fine. But if parts array each unique, adding group and children could duplicate? Not if unique. We can add all objects to parts via helper? Need manage.

Simpler: create each part as Group with unique name, add to scene and parts. For wheels, create group `center_wheel` containing gear mesh and maybe? But pinion separate group `center_pinion`. The wheel group rotates. The gear mesh child name `center_wheel_gear`. The group name unique. Parts array includes groups. At least 40 separate meshes: yes many child meshes. But requirement "parts: array of THREE.Object3D, each with unique non-empty name" groups okay. Need "including mainspring_barrel, mainspring, arbor, center_wheel..." We can name groups accordingly. For arbor maybe group. For jewels, each group or mesh named jewel_1. Good.

Need explode. Each part group has base position and explode direction. We can store in userData.basePosition and explodeDir. For groups with children, move group. For parts that are at origin? Need every part moved away from centre along own direction. For central parts (center wheel, cannon pinion) direction maybe (0,1,0) or based on position; if at center, use up. Need `explode(f)` sets group.position = base + dir * f * distance. For parts with base position. For labels maybe also move? Labels can stay or move with parts. We can attach labels to parts? Sprite as child of group, but then label moves. But labels should near main part. Could add sprites to scene and update in explode? Simpler create labels as children of part groups? But if group rotates, sprite rotates? Sprite always faces camera but inherits rotation? Sprite orientation ignores? It may still face camera but position rotates. If child of rotating wheel, label would orbit, bad. Better separate label sprites in scene, update positions based on part base + explode offset. Or attach to non-rotating anchor groups. We can create labels as scene sprites and store target part; update in explode. Not critical. We'll create labels at fixed positions near parts, maybe move with explode? Could update.

Need state and timing. `window.__watch` object:
```
const watch = {
  t: 0,
  paused: false,
  reset() { this.t=0; updateTransforms(0); },
  step(dt) { this.t += dt; },
  state() { const t=this.t; const k=Math.floor(5*t); const tau=k/5; ... return {...}; },
  explode(f) { ... },
  parts,
  ...
}
(window as any).__watch = watch;
```
Need exact formulas. `balance = 1.2*Math.PI*Math.sin(2*Math.PI*2.5*t)`. `pallet = 0.2*(k%2===0?1:-1)`. `escape = -k*2*Math.PI/30`. `fourth = 2*Math.PI*tau/60`. `third = -fourth * fourthPinion / thirdTeeth`. Here fourth.pinion = 10, third.teeth=75. `center = 2π tau/3600`. `barrel = -center * centerPinion / barrelTeeth` = -center*12/72. `second=fourth`, minute=center, hour=minute/12. Return angles not wrapped. Note `tau` is released time; at t large, k floor. For negative? t starts 0. step any dt including large. If dt negative? not needed. `Math.floor` for positive. If t large, angles huge but okay. Need reset every angle 0: update transforms with state at t=0. Note at t=0, k=0, tau=0, balance=0, pallet=0.2, escape=0, etc. "every angle to 0" but pallet formula at t=0 gives 0.2 not 0. They said reset sets time t to 0 and every angle to 0. But state formula at t=0 pallet=0.2. Contradiction? They likely mean reset time and transforms to state(0), pallet is 0.2. But "every angle to 0" maybe except pallet? Hmm. Need follow state exact. Reset sets t=0 and update. Pallet will be 0.2. Could set pallet angle 0? But then state mismatch. The spec says state computed exact; reset sets time t to 0 and every angle to 0. Maybe they expect pallet 0? But formula says pallet(t)=0.2*(k even?1:-1), at t=0 k=0 => 0.2. We must prioritize formula. Could interpret "every angle to 0" as all wheel angles; pallet initial offset? But state returns 0.2. We'll set transforms from state(0). Fine.

Need render loop:
```
let last = performance.now();
renderer.setAnimationLoop((time)=>{
  const dt = Math.min((time-last)/1000, 1/30); last=time;
  if(!watch.paused) watch.step(dt);
  updateTransforms(watch.state());
  controls.update();
  renderer.render(scene,camera);
  if(!ready){ ready=true; (window as any).__ready=true; }
});
```
Need first frame after render set ready. Use `let firstFrame=true`.
Need `step(min(delta,1/30))` exactly. Use delta seconds. `last` initial performance.now. If tab hidden large, clamp. Good.

Need update transforms every frame from state. Rotate wheel groups and pinions. Need store references:
```
const rotators: {obj: THREE.Object3D, axis:'y', angleKey:key, offset:number}[] = [];
```
For each wheel group and pinion group, set rotation.y = angle + offset. For balance group rotation.y = balance angle. Pallet group rotation.y = pallet angle? Pallet fork flips around vertical axis? In real pallet fork rotates around vertical axis (y) at its pivot, yes. Balance rotates around y. Hands rotate around y. Escape etc.
Need hands: hour, minute, second. Minute hand attached to center/cannon pinion, rotates center angle. Hour hand rotates hour angle. Second hand at fourth axis rotates fourth angle. Need create hand meshes. Use shape extrude or box. Names `minute_hand`, `hour_hand`, `second_hand`. Add to parts. Their group positions at center/fourth, y levels. Rotate group around y. For second hand at fourth axis, group position at fourth. For minute/hour at center. Need maybe cannon pinion rotates with center. Hour wheel rotates hour. Add.

Need barrel/mainspring arbor. Mainspring maybe rotate? In real mainspring arbor fixed? The barrel rotates, spring inside. Could rotate mainspring slowly? Not necessary. But requirement rotate every wheel, pinion, fork, balance, hands. Mainspring not wheel. Arbor maybe not. Barrel group rotates barrel angle. Mainspring could be static or rotate with barrel? We'll leave.

Need motion works: cannon pinion rotates center; minute wheel rotates? Need compute minute wheel angle. Not in state. Could derive: minute wheel = -center * cannonTeeth/minuteTeeth? Actually cannon pinion drives minute wheel opposite. Use `minuteWheelAngle = -center * 12/36`. Hour wheel = hour angle. Minute wheel pinion same as minute wheel. Need update. Could include in rotators with custom function. Simpler add to update: `minuteWheel.rotation.y = -center * 12/36 + offset`, `hourWheel.rotation.y = hour + offset`. But state doesn't return. Use state values. Fine.

Need click/ratchet. Ratchet wheel rotates with barrel? Ratchet wheel on barrel arbor rotates with barrel? In hand-wound, ratchet wheel fixed to arbor, barrel rotates? Actually ratchet wheel is on arbor, click prevents unwinding; when winding, arbor rotates and winds spring; ratchet wheel rotates with arbor. The barrel itself may not rotate during winding? But for model, rotate ratchet with barrel angle maybe. Click static. Add.

Need mainspring barrel: group at barrel position, rotates barrel angle. Contains toothed ring, bottom, maybe mainspring? Mainspring separate group at barrel position, maybe rotates? If barrel rotates, spring inside could be static relative? We'll keep mainspring group at barrel position and rotate maybe barrel angle*0.2? Not necessary. But mainspring should be visible. Could rotate with barrel? The outer end attached to barrel, inner to arbor. Complex. Leave static.

Need arbor: central shaft at barrel axis, maybe cylinder. Name arbor. Could be group. Add to parts. It might be inside barrel. Need visible top. Add cylinder radius .25 height 3 at barrel position. Maybe ratchet wheel on top.

Need click: a small lever near ratchet wheel. Use box/cylinder. Name click. Add spring? not required.

Need crown/stem/setting lever. Crown at x=20? Movement radius 18.5, crown outside at x=20.5, y=0.0, axis x. Use cylinder rotated Z? Cylinder default y; rotate z=PI/2 to align x. Add ridges? Could use torus? Simple cylinder with knurling via small boxes? Maybe crown as cylinder radius 1.6 length 2.0, with 12 small boxes around. Name crown group. Stem cylinder along x from x=14 to 20, radius .25. Setting lever near x=14, y=1.0. Add.

Need screws. Create `makeScrew(name, position, radius=0.45)` group with shaft cylinder and head cylinder, slot box. Material blued. Add to parts. Need at least 8. Place on bridges. Names screw_1...screw_10. Each group unique. Child names unique.

Need jewels. `makeJewel(name, position, radius=0.35)` group with chaton torus/cylinder gold and jewel cylinder red. Add to parts. Need 17. Place at pivots:
1 barrel top (0,1.55,4.2)
2 barrel bottom? (0,-1.0,4.2) maybe under plate not visible. But okay.
3 center top (0,1.55,0)
4 center bottom (0,-1.0,0)
5 third top (1.771,1.55,-4.137)
6 third bottom
7 fourth top (0,1.55,-8)
8 fourth bottom
9 escape top (-3.81,1.55,-5.8)
10 escape bottom
11 pallet top (near -6.5,1.55,-7.0)
12 pallet bottom
13 balance top (-9,1.55,-7.5)
14 balance bottom
15 minute wheel top (1.92? y=2.6)
16 hour wheel top (0,2.7,0)
17 stem/setting? maybe crown? "at pivots" maybe center? Add at ratchet? Let's place jewel_17 at fourth? Already. Could add at center motion works. Fine.

Need ensure jewels named exactly `jewel_1`...`jewel_17`. Use group names. If group contains child names `jewel_1_chaton`, etc. Good.

Need labels. Create canvas label texture. Use `makeLabel(text, position, scale)` returns Sprite. Add to scene. Need maybe labels for main parts. Use `label_...` names. Not in parts? Could add to parts? If add, explode moves? Sprites not meshes. Fine. We can keep separate array labels. But requirement parts array each unique; labels not necessary. Need maybe 10 labels. Use dark background rounded rectangle with white text. Canvas 512x128. SpriteMaterial map, transparent, depthTest false? If depthTest false always visible, maybe clutter. Use depthTest true? Labels near parts may be occluded. Use depthTest false and renderOrder 10, but then always on top. Fine. Scale 4x1. Position y=3.5. Need labels not too many. Use for mainspring_barrel, center_wheel, third_wheel, fourth_wheel, escape_wheel, pallet_fork, balance_wheel, crown, ratchet_wheel, main_plate. Maybe.

Need engraved text. Create canvas 1024x256 transparent, draw text "UNITAS 6497" large, "17 JEWELS SWISS MADE" smaller. Use MeshBasicMaterial? To look engraved, use MeshPhysicalMaterial with map? A plane with transparent map and color dark. Better use `MeshBasicMaterial({map, transparent:true, depthWrite:false})` but not affected by light; could look like engraving. Use `MeshStandardMaterial({map, transparent:true, roughness:0.4, metalness:0.8})`? Map has transparent background and dark text. It will be lit. Place on barrel bridge top. Need plane geometry width 8 height 2, rotateX(-PI/2), position (0,1.9,5.5)? But bridge shape maybe. Add name `engraving_text`. It's a mesh. Add to parts? yes. But if bridge rotates? no. Explode direction up. Fine.

Need procedural textures. Let's write functions.

`makePerlageTexture()`:
- canvas 1024.
- fill base color maybe #b08a4a? But material color multiplies. If map has color, set material color white. For gold plate, base #b9975b. Draw overlapping circles with radial gradients. Use deterministic pseudo-random? Use Math.random okay. For each grid with spacing 28, draw circle radius 22 with gradient from rgba(255,255,255,0.18) to transparent, and dark ring. Overlap. Need tile? Not necessary. Set wrapS/T Repeat? For cylinder top, map wraps. Use `texture.wrapS = texture.wrapT = THREE.RepeatWrapping; texture.repeat.set(2,2)`. ColorSpace SRGB.
- Maybe also roughness map? Could use same as bump? Use `bumpMap` with grayscale? We can create separate canvas grayscale. But not necessary. Use map and roughness .35.

`makeGenevaTexture()`:
- canvas 1024x1024, base #c9cdd2, draw diagonal stripes (or vertical) with alternating light/dark, plus fine lines. Use for bridge map. Set repeat maybe 1.5. ColorSpace SRGB. Material color white, metalness 1, roughness .28. Add `roughnessMap`? Could use same but color. Maybe create grayscale. Simpler map.
- For polished bevels, ExtrudeGeometry bevel with material. Could use same material; bevel catches light.

`makeTextTexture()`.

Need environment map. RoomEnvironment import. Need PMREM. `const pmrem = new THREE.PMREMGenerator(renderer); const env = pmrem.fromScene(new RoomEnvironment(), 0.04).texture; scene.environment = env;` Need RoomEnvironment maybe requires renderer? In three r160 `new RoomEnvironment()` no args. Good. Dispose pmrem after? `pmrem.dispose()`.

Need materials. Use MeshPhysicalMaterial for metals:
```
const steel = new THREE.MeshPhysicalMaterial({color:0xcfd6dd, metalness:1, roughness:0.22, clearcoat:0.4, clearcoatRoughness:0.15, envMapIntensity:1.2});
const polishedSteel = ...
const brass = ...
const gold = ...
const blued = new THREE.MeshPhysicalMaterial({color:0x1a3a8f, metalness:1, roughness:0.18, clearcoat:0.8});
const ruby = new THREE.MeshPhysicalMaterial({color:0x9b0f1f, metalness:0, roughness:0.08, transmission:0.55, thickness:0.4, ior:1.76, clearcoat:1, clearcoatRoughness:0.05, transparent:true, opacity:0.95});
```
Transmission requires renderer? Works. Need maybe `transmission` with transparent. Good.
`mainPlateMat` with map perlage, metalness .9, roughness .38.
`bridgeMat` with map geneva, metalness 1, roughness .25.
`barrelMat` brass.
`hairspringMat` blued, metalness 1, roughness .2.
`jewelMat` ruby.
`blackMat` for slots.

Need shadows: traverse scene after building, set castShadow/receiveShadow for meshes. But sprites no. For transparent jewels maybe cast. Fine.

Need geometry helpers.

Let's plan code structure:

Imports:
```
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
```

Constants:
```
const MODULE = 0.1;
const TEETH = { barrel:72, center:80, centerPinion:12, third:75, thirdPinion:10, fourth:80, fourthPinion:10, escape:15, escapePinion:8 };
const R = (teeth:number)=> MODULE*teeth/2;
```
Positions:
```
const POS = {
 barrel: new THREE.Vector3(0,0,4.2),
 center: new THREE.Vector3(0,0,0),
 third: new THREE.Vector3(1.771,0,-4.137), // exact maybe compute
 fourth: new THREE.Vector3(0,0,-8),
 escape: new THREE.Vector3(-3.81,0,-5.8),
 pallet: new THREE.Vector3(-6.2,0,-7.2),
 balance: new THREE.Vector3(-9.5,0,-8.0),
};
```
Need exact distances:
- barrel-center: 4.2 = 3.6+0.6 yes.
- center-third: distance sqrt(1.771^2+4.137^2). Let's compute exact using formula. We can compute in code:
```
const centerThirdDist = R(80)+R(10); // 4.5
const thirdAngle = -Math.PI/3? 
```
Better define positions programmatically to ensure distances:
```
const centerPos = new THREE.Vector2(0,0);
const barrelPos = new THREE.Vector2(0, R(72)+R(12)); // 4.2
const thirdAngle = -Math.PI/3; // -60 deg
const thirdPos = new THREE.Vector2(Math.cos(thirdAngle), Math.sin(thirdAngle)).multiplyScalar(R(80)+R(10)); // (2.25,-3.897)
```
But fourth at (0,-8) distance from third not 4.25. Need solve. We can choose fourth position based on third and desired distance, maybe not at bottom. Let's solve with third angle chosen such that fourth at (0,-8). We already solved T=(1.771,-4.137). We can compute:
```
const fourthPos = new THREE.Vector2(0,-8);
const dCT = R(80)+R(10); //4.5
const dTF = R(75)+R(10); //4.25
// solve x^2+z^2=dCT^2; x^2+(z+8)^2=dTF^2
const z = (dTF*dTF - dCT*dCT - 64)/16? Let's derive: x^2+(z+8)^2 - (x^2+z^2)=dTF^2-dCT^2 => 16z+64 = dTF^2-dCT^2 => z=(dTF^2-dCT^2-64)/16.
```
dCT^2=20.25, dTF^2=18.0625, diff=-2.1875, z=(-2.1875-64)/16=-4.13671875. x=sqrt(20.25-z^2)=1.771. Good. Use.
- escape from fourth distance dFE=R(80)+R(8)=4.4. Choose angle 150°? From fourth (0,-8) plus 4.4*(cos150=-0.866, sin150=0.5) => (-3.810, -5.8). Good. Use angle = Math.PI*5/6? 150° = 5π/6. cos=-√3/2, sin=0.5. E=(-3.810, -5.8).
- pallet between escape and balance. Balance at maybe (-10,-9). Need pallet at (-6.5,-7.5). Fine.
Need ensure all within plate radius 18.5: balance at (-10,-9) radius 13.45 + balance radius 5.2 = 18.65 slightly outside. Use balance (-9,-8) radius 12.0 +5.2=17.2. Good. Pallet (-6.3,-6.8). Escape (-3.81,-5.8). Distance escape-pallet ~2.7. Good.

Balance radius: 5.0. Center at (-9,-8). Fits. Hairspring radius 3.2.

Need `POS` as THREE.Vector3 with y=0. For placement y levels separate.

Wheel levels:
- main plate top y=0.
- barrel bottom y=0.15? Barrel height 1.0 from 0.15 to 1.15. Center y=0.65.
- center wheel y=0.55, pinion y=0.55? Pinion same axis but maybe different y. For meshing, wheel and pinion of different arbors need same y to mesh. Important! Center wheel (on center arbor) meshes third pinion. They must be at same y. Center pinion meshes barrel wheel; same y. But center wheel and center pinion are on same arbor at different y? In real, center wheel and pinion are at different heights? Actually center wheel and center pinion are on same arbor, but the center pinion is below/above center wheel? The barrel meshes center pinion at one level; center wheel meshes third pinion at another level. So center wheel and center pinion are at different y. But third pinion must be at center wheel y; third wheel at different y to mesh fourth pinion. Thus each arbor has wheel and pinion at different y. Need set levels:
  - Barrel wheel at y=0.55 (meshes center pinion at y=0.55).
  - Center pinion at y=0.55. Center wheel at y=0.85 (meshes third pinion at y=0.85).
  - Third pinion at y=0.85. Third wheel at y=1.15 (meshes fourth pinion at y=1.15).
  - Fourth pinion at y=1.15. Fourth wheel at y=1.45 (meshes escape pinion at y=1.45).
  - Escape pinion at y=1.45. Escape wheel at y=1.75.
But bridges at y=2.0. Movement thickness ~4.5. This is okay. Wheels stacked. However from top, upper wheels may obscure lower. But small. Need visible. Could reduce thickness: levels 0.35,0.55,0.75,0.95,1.15. Bridges 1.6. Balance at 0.7. Hairspring 1.1. Hands 2.2+. Let's use:
  - barrel wheel y=0.45, center pinion y=0.45.
  - center wheel y=0.65, third pinion y=0.65.
  - third wheel y=0.85, fourth pinion y=0.85.
  - fourth wheel y=1.05, escape pinion y=1.05.
  - escape wheel y=1.25.
Thickness wheel 0.12, pinion 0.18. They overlap y? Fine.
Bridges y=1.7 thickness .35. Balance wheel y=0.7, hairspring y=1.15, balance cock y=1.8. Hands y=2.4,2.7,3.0. Crown y=0.2.

Need barrel height: from y=0.2 to 1.3 maybe. It contains mainspring at y=0.5. But barrel wheel at y=0.45? The barrel is a drum with teeth at bottom? In real barrel teeth at bottom. Our barrel group includes toothed ring at y=0.45, bottom at y=0.2, mainspring at y=0.55, maybe top open. Good. Center pinion at y=0.45 meshes. Mainspring visible from top. Barrel outer radius 3.6, center at (0,4.2). It might overlap center wheel? distance 4.2, radii 3.6+4.0=7.6, but they are at different y? Barrel and center wheel overlap in x-z but different y? Center wheel radius 4.0 at y=0.65, barrel radius 3.6 at y=0.45; they overlap area but different y, okay. Real wheels overlap in plan? They mesh via pinions, so large wheels can overlap in plan at different levels. Fine.

Need gear geometry for barrel: a ring with large hole. Our `createGearGeometry` with spokes maybe 0 and central hole radius 2.8? Need barrel ring. Could create custom `createBarrelGeometry`: outer toothed ring with inner radius 2.9, bottom disc. Use gear shape with central hole radius 2.9. Add bottom cylinder. The mainspring inside radius 2.7. Good.
`createGearGeometry(72,0.1,0.12,0,2.85)`? Our function central hole radius param. For barrel, spokes=0, hubRadius=2.85. It will create ring. Good.
Need `createGearGeometry` signature `(teeth, module, thickness, spokes=5, hubRadius=0.18)`. For barrel call spokes=0, hubRadius=2.85. For wheels spokes=5, hubRadius=0.22. For pinions spokes=0, hubRadius=0.08 maybe. Pinion radius small; central hole .08.

Need escape wheel geometry custom with 15 teeth and 3 spokes. Could use `createEscapeGeometry(15,0.1,0.12,3,0.18)`. Implement.

Need pinion geometry. Standard gear with 8-12 teeth, spokes=0, hubRadius=0.06. Thickness 0.18. Material polished steel.

Need wheel spokes holes. For small pinions no holes.

Need mainspring geometry. Create flat spiral ribbon:
```
function createSpiralRibbon(innerR, outerR, turns, thickness, y) {
  const points = [];
  const segments = turns*64;
  for i 0..segments: angle = i/segments * turns*2π; r = innerR + (outerR-innerR)*i/segments; ...
  // build ribbon with width? Actually mainspring is a flat strip of thickness (radial width?) It's a long thin ribbon coiled. We can make a ribbon of height (y thickness) and radial width small? A spiral line with rectangular cross-section: width in radial direction maybe 0.12, height 0.5. Use TubeGeometry? Better custom: for each segment, create two vertices at r±w/2, y±h/2? That makes a flat ribbon vertical? Mainspring is a flat strip with width along axis (height) and thickness radial. So cross-section radial thickness 0.08, vertical height 0.6. Build a ribbon surface with 4 sides. Simpler use `THREE.TubeGeometry` with a custom curve and radius 0.06, radialSegments 4? That looks like wire, not ribbon. Could use `ExtrudeGeometry` along spiral? Complex.
```
Maybe create a spiral using `THREE.Shape`? A flat spiral ribbon in x-z plane with thickness y: create a 2D spiral strip shape (like a long thin curved rectangle) and extrude in y. Build shape by offsetting spiral: outer edge and inner edge. Use points along spiral with radial width 0.12, then close. Extrude thickness 0.5. Rotate to horizontal. This yields flat ribbon with height 0.5. Good.
Function:
```
const turns=5; const segments=turns*80; const r0=0.5, r1=2.7; const w=0.10;
const outerPts=[], innerPts=[];
for i=0..segments: a = i/segments*turns*2π; r = r0+(r1-r0)*i/segments; outer r+w/2, inner r-w/2.
shape.moveTo(outer[0]); lineTo outer...; then inner reverse; close.
```
But a spiral strip with constant radial width, extruded. Shape in XY, then rotateX(-90). Position at barrel. Material blued steel. Name mainspring. It will be a flat spiral. Good. Need maybe central arbor hole. Fine.

Need hairspring: thin flat spiral, blued. Similar but very thin ribbon width 0.03, height 0.03? Use `TubeGeometry` along spiral curve with radius 0.02, tubularSegments 400, radialSegments 4. That is a thin wire spiral. Requirement thin flat spiral; tube okay. Use `THREE.CatmullRomCurve3` points in x-z plane at y=0. Then TubeGeometry. But 400 segments. Fine. Or custom ribbon. Use TubeGeometry with radius 0.018. Name hairspring. Attach to stud: add small stud block at outer end. Hairspring group at balance center, maybe rotates? In real hairspring breathes; we can scale/rotate? Requirement hairspring breathes with balance. Could animate scale slightly? We can set hairspring group rotation.y = balance angle * 0.15? But it's attached to balance at inner and stud at outer; not simple. We can scale x/z with `1 + 0.03*sin`? But "breathes (coils in and out) with balance." Could update hairspring scale based on balance angle: `scale.setScalar(1 + 0.04*Math.sin(...))`? But then not physically exact. Maybe rotate inner? Simpler create hairspring as child of balance? If child of balance, it rotates with balance, not breathe. Could set hairspring group rotation.y = balance angle * 0.2 and scale 1+0.02*cos. But requirement visible. We'll add `hairspring.scale.setScalar(1 + 0.025 * Math.sin(2π*2.5*t))` maybe. But state balance already. Use balance angle normalized. `const breathe = 1 + 0.03 * Math.sin(2*Math.PI*2.5*t);` Set scale x,z? Since hairspring lies horizontal, scale x,z. But group scale y too? Use `hairspring.scale.set(breathe,1,breathe)`. This makes coils in/out. Good. Need not rotate? Could also rotate slightly with balance: `hairspring.rotation.y = balance*0.15`. But if attached to stud, outer fixed; inner moves. Not exact. Fine.

Need balance wheel group at balance pos. Contains torus rim, maybe 8 screws. Add a central staff cylinder. Rotate group. Hairspring separate at same pos, not child, so can breathe. Stud at outer end of hairspring, attached to balance cock. Name stud. Add.

Need pallet fork. Shape: a lever with two pallet jewels and a fork. Use group at pallet pos, rotate y. Create central body box/cylinder, two arms with ruby pallets. Use boxes. Name pallet_fork group. Add child meshes. Need maybe pallet fork pivot. Add.

Need escape wheel and pinion. Escape wheel group at escape pos, y=1.25. Pinion at y=1.05. Rotate both with escape angle + offsets. The escape wheel has 15 teeth. Need maybe club teeth. Good.

Need ratchet wheel. At barrel pos, y=1.55, radius maybe 2.2, teeth 40? Use gear geometry. Name ratchet_wheel. It rotates with barrel? We'll add to rotators with barrel angle maybe. Click near. Add click group static. Maybe click spring.

Need crown/stem. Crown at x=20.5, y=0.2. Stem cylinder along x from 13 to 20.5. Setting lever near x=13.5, y=0.8. Add.

Need motion works. Cannon pinion at center y=2.0? But center wheel at y=0.65; cannon pinion above. It rotates with center. Minute wheel at offset (1.92,0?) Need place. Use module 0.08. `motionModule=0.08`. Cannon teeth 12 r=.48. Minute wheel teeth 36 r=1.44. Distance =1.92. Place minute wheel at (1.92,0) maybe to the right. But center at (0,0), barrel above, third lower right. Minute wheel at (1.92,0) might overlap. y=2.2. Hour wheel ring at center radius 1.44, y=2.45. Minute wheel pinion at same axis y=2.45. Need hour wheel as ring gear with outer teeth? Our gear geometry with central hole radius maybe 0.55 (around cannon). Outer radius 1.44. It has teeth on outside. Minute wheel pinion at distance 1.92 meshes outer teeth. Good. But cannon pinion at center radius .48 inside hour wheel hole .55, no collision. Minute wheel body at y=2.2, pinion at y=2.45. Hour wheel at y=2.45. Minute wheel at (1.92,0) radius 1.44 extends to x=3.36, okay. But third wheel at (1.77,-4.14) far. Fine.
Cannon pinion: small gear at center y=2.0? It must mesh minute wheel at y=2.2? Need same y. Set cannon pinion y=2.2, minute wheel y=2.2. Hour wheel y=2.45, minute pinion y=2.45. Cannon pinion extends up to 2.3. Minute hand at y=2.8. Hour wheel at y=2.45, hour hand at y=2.65? But minute hand above. Need order: hour wheel below minute hand. Set hour wheel y=2.35, hour hand y=2.55; cannon pinion y=2.15, minute wheel y=2.15, minute pinion y=2.35, minute hand y=2.75. But cannon pinion and minute wheel at 2.15; hour wheel at 2.35. Minute pinion at 2.35. Good. Cannon pinion height .3 from 2.0 to 2.3. Minute hand at 2.8. Hour hand at 2.55. Second hand at fourth y=3.0? But fourth at (0,-8), second hand y=2.9. Fine.
Need cannon pinion group at center, rotates center. Minute wheel group at (1.92,0), rotates -center*12/36. Hour wheel group at center, rotates hour. But hour wheel is ring with central hole; group at center. Add to parts. Minute wheel pinion child? Could be separate group `minute_wheel_pinion` at same pos, rotates same. Requirement minute_wheel. We'll make minute_wheel group containing wheel and pinion? But they are at different y; group can contain both. Rotate group. Good. Name minute_wheel. Similarly hour_wheel group. Cannon_pinion group.

Need hands. `makeHand(name, length, width, color, tail)` shape. Use `THREE.Shape` with polygon, extrude thickness 0.06, bevel. For minute hand length 7.5, hour 5.5, second 6.5 with counterweight. Position at center/fourth, y. Rotate group. Need maybe center cap. Add.

Need bridge shapes. Let's design with helper `roundedRectShapeXZ(cx, cz, w, d, r)`? Use shape coordinates (x, -z). For a rectangle centered at (cx,cz) width w (x), depth d (z), corner radius r. Build path with arcs. Could use `THREE.Shape` and `absarc`. Need mapping. Simpler use polygon with rounded corners approximated by points. Function `roundedRectPoints(cx,cz,w,d,r,segments=4)` returns array of Vector2 in shape coords (x, -z). For each corner, generate arc. Or use `THREE.Shape` with `moveTo` and `quadraticCurveTo`. But mapping. Let's implement generic:
```
function roundedRectShape(cx, cz, w, d, r) {
  const s = new THREE.Shape();
  const x0=cx-w/2, x1=cx+w/2, z0=cz-d/2, z1=cz+d/2;
  // shape coords y=-z
  const y0=-z1, y1=-z0; // bottom/top
  s.moveTo(x0+r, y0);
  s.lineTo(x1-r, y0);
  s.quadraticCurveTo(x1, y0, x1, y0+r);
  ...
}
```
Need orientation. Fine.
For arbitrary bridge arm, use polygon points in world x,z mapped to shape. Function `shapeFromXZ(points, holes)`.

Bridge shapes:
- barrel_bridge: rounded rect centered (0,5.2) width 9, depth 5, r=1.2. But covers barrel at (0,4.2). Add hole at barrel center radius 0.6? Actually ratchet wheel on top; bridge may have hole. Add hole at (0,4.2) r=0.55, and at (0,6.5)? Maybe. Position y=1.55. But ratchet wheel at y=1.55 would intersect. Put bridge y=1.75, ratchet y=1.45. Good.
- train_bridge: an arm from center to third/fourth/escape. Could use polygon around (0,0) to (0,-8) etc. Maybe a curved bridge covering third/fourth. But need visible. Use narrow arm from (0,1.5) to (0,-9) width 2.0, with holes at third/fourth/escape. But would cover center. Maybe two bridges: `train_bridge` rounded rect centered (0,-4) width 7, depth 9, r=1.5, with large cutouts? If solid, covers wheels. Use skeletonized shape with holes. Could create a bridge as a ring-like frame with large holes. Simpler use narrow arms:
  - `third_bridge`: rounded rect centered (1.77,-4.14) width 3.2 depth 2.2, hole at third. But covers third wheel. Real bridge covers. From top, wheel hidden. But we need see teeth mesh. Maybe place bridges at y=1.7 and wheels below; from camera above, bridge hides. Could make bridges narrow (width 1.2) so wheels visible around. Use arms.
  - `train_bridge`: polygon from center to fourth, width 1.2, with holes at third/fourth. It will cover a strip. Fine.
  - `escape_bridge`: small arm near escape.
  - `balance_cock`: arm from edge to balance center, width 1.6, with hole at balance. It covers center of balance but rim visible.
  - `pallet_bridge`: small.
  - `barrel_bridge`: maybe a curved arm over barrel edge, not full. But engraved text needs surface. Could use a plate at top with text, but it may cover barrel. Put barrel bridge at y=1.9 above ratchet, with a large hole? Text on a solid area. Hmm.

Maybe use bridges as thin plates with large cutouts, but still visible. The camera from above will see bridges and wheels in gaps. Good enough.

Let's create:
- `barrel_bridge`: rounded rect centered (0,5.0), w=8, d=4.5, r=1.0, with hole at barrel center r=1.2? If hole, ratchet visible. Add hole at (0,4.2) r=1.0. But text on remaining area. Position y=1.9. It covers top of barrel but hole shows mainspring? Barrel at y up to 1.3, bridge at 1.9, hole shows. Good.
- `train_bridge`: a long rounded rect centered (0.8,-4.0), w=2.2, d=9.5, r=0.8, rotated? Our rounded rect axis-aligned. Could use polygon arm from (0,0.5) to (0,-8.5) width 1.6. Add holes at third/fourth. It covers center line. Maybe okay.
- `escape_bridge`: small rounded rect at escape.
- `balance_cock`: arm from (-14,-8) to (-9,-8) width 2.0, with hole at balance. Use polygon.
- `pallet_bridge`: small.
Need bridges names unique. Add to parts.

Need screws on bridges at corners. Place at e.g. (3.5,5.5), (-3.5,5.5), (1.5,-8.5), (-1.5,-8.5), etc. Screws y=2.1.

Need jewels on top of bridges at pivots. But if bridge has holes, jewel at y=1.95. For balance, jewel at balance center y=1.95. Good.

Need click/ratchet. Ratchet wheel at barrel y=1.45, radius 2.2. Click at (2.8,1.5,4.2) maybe. Add.

Need main plate perlage. Add maybe circular graining. Use cylinder.

Need background/floor. Add a large circle plane at y=-2.5 with dark material, receiveShadow. But movement plate at y=-0.6 bottom -1.2, floor -2.5. Good. Add `studio_floor` mesh name. Not in parts? Could add. It will receive shadow. But if camera orbits below? maxPolar. Fine.

Need labels positions. Use y=3.5. For balance label maybe at (-9,3.5,-8). For barrel (0,3.5,4.2). Center (0,3.5,0). Third (1.77,3.5,-4.14). Fourth (0,3.5,-8). Escape (-3.81,3.5,-5.8). Pallet (-6.3,3.5,-6.8). Crown (20,2.5,0). Ratchet (0,3.0,4.2). But labels may overlap. Use small scale 3.2x0.8. Fine.

Need update labels on explode? Could ignore; labels stay at assembled positions, exploded parts move away, labels not near. Better update label positions with part offset. Store label.userData.target = part; in explode, set label.position = baseLabel + dir*f*explodeDistance. But label base positions. We'll create labels after parts, with target part. In `explode`, loop labels and set. But labels are sprites; their position. Need base label position stored. For central parts, direction. We'll implement.

Need explode distances. Each part userData.explodeDir normalized, explodeDistance maybe 6-12. For parts at center, dir (0,1,0) or based on angle. For wheels, direction from center to part (x,z) normalized, plus y component? "moved away from centre, along its own direction, clearly separated." Use radial direction in x-z plus upward y. For each part, compute dir = (base.x, 0.6, base.z) normalized? If base at center, (0,1,0). For parts above, maybe up. For screws, radial. For jewels, radial. For main plate, maybe down? Main plate at center, move down (0,-1,0). But "away from centre" for plate could down. Use custom.
`registerPart(obj, basePos, dir, distance=8)`: set obj.position.copy(basePos); obj.userData.basePosition=basePos.clone(); obj.userData.explodeDir=dir.normalize(); obj.userData.explodeDistance=distance; parts.push(obj); scene.add(obj) maybe.
Need if object is child of scene. For groups with position. For meshes with geometry centered at origin and position set. Good.
Need unique names. Use helper `uniqueName`? We'll manually ensure.

Potential issue: parts array includes groups and also child meshes? We'll only push top-level part groups. At least 40 separate meshes in scene. Count:
- main_plate (mesh)
- barrel group (ring, bottom) 2
- mainspring 1
- arbor 1
- center_wheel group (gear) 1
- center_pinion 1
- third_wheel 1
- third_pinion 1
- fourth_wheel 1
- fourth_pinion 1
- escape_wheel 1
- escape_pinion 1
- pallet_fork group (body, 2 pallets, fork) 4
- balance_wheel group (rim, 8 screws, staff) 10
- hairspring 1
- balance_cock 1
- stud 1
- crown group (crown, ridges maybe 12) 13
- stem 1
- setting_lever 1
- click 1
- ratchet_wheel 1
- cannon_pinion 1
- hour_wheel 1
- minute_wheel group (wheel, pinion) 2
- jewels 17 groups each 2 meshes =34
- bridges 5
- screws 10 groups each 3 meshes =30
- hands 3
- engraving 1
- labels sprites 10
Total >100. Good.

Need ensure unique names for all meshes. We can use prefixes. For repeated screws, names `screw_1`, child `screw_1_head`, etc. Jewels `jewel_1`, child `jewel_1_chaton`, `jewel_1_stone`. Good.

Need create gear mesh with material. `new THREE.Mesh(geom, mat)`. Set name. For group, add. Need castShadow.

Need `createGearGeometry` details. Let's write robust.

```
function gearShape(teeth:number, module:number, spokes:number, hubRadius:number, escape=false): THREE.Shape {
  const pitchR = module*teeth/2;
  const addendum = module*0.55;
  const dedendum = module*0.65;
  const outerR = pitchR + addendum;
  const rootR = Math.max(pitchR - dedendum, module*0.6);
  const shape = new THREE.Shape();
  const p = Math.PI*2/teeth;
  if (escape) { ... } else {
    for (let i=0;i<teeth;i++){
      const c=i*p;
      const a0=c-0.32*p, a1=c-0.22*p, a2=c+0.22*p, a3=c+0.32*p;
      if(i===0) shape.moveTo(rootR*Math.cos(a0), rootR*Math.sin(a0));
      else shape.lineTo(...);
      shape.lineTo(outerR*Math.cos(a1),...);
      shape.lineTo(outerR*Math.cos(a2),...);
      shape.lineTo(rootR*Math.cos(a3),...);
    }
    shape.closePath();
  }
  // holes
  if (hubRadius>0) { const hole=new THREE.Path(); hole.absarc(0,0,hubRadius,0,Math.PI*2,true); shape.holes.push(hole); }
  if (spokes>0) {
    const innerR = Math.max(hubRadius*1.6, rootR*0.28);
    const outerR2 = rootR*0.82;
    const sector = Math.PI*2/spokes;
    const holeHalf = sector*0.32; // hole angular half width
    for (let s=0;s<spokes;s++){
      const center = s*sector + sector*0.5; // holes between spokes? If spokes at s*sector, holes centered between.
      const a0=center-holeHalf, a1=center+holeHalf;
      const path=new THREE.Path();
      // clockwise? points outer a0 -> outer a1 -> inner a1 -> inner a0
      const steps=6;
      path.moveTo(outerR2*Math.cos(a0), outerR2*Math.sin(a0));
      for (let j=1;j<=steps;j++){ const a=a0+(a1-a0)*j/steps; path.lineTo(outerR2*Math.cos(a), outerR2*Math.sin(a)); }
      for (let j=steps;j>=0;j--){ const a=a0+(a1-a0)*j/steps; path.lineTo(innerR*Math.cos(a), innerR*Math.sin(a)); }
      path.closePath();
      shape.holes.push(path);
    }
  }
  return shape;
}
```
Need orientation of holes. Outer shape generated CCW? Points angles increasing -> CCW. Holes should be CW. Our hole path: outer a0->a1 increasing (CCW), then inner a1->a0 decreasing (CW). The overall path maybe CCW? Let's check: outer arc CCW, inner arc CW, forms a sector ring. The path orientation might be CCW? For a hole, three.js uses ShapeUtils.isClockWise and reverses if needed? ExtrudeGeometry does `if (ShapeUtils.isClockWise(vertices)) vertices.reverse()` for shape, and holes reverse if not? It handles. Fine.

But for escape, shape points maybe. Use same holes.

`createGearGeometry`:
```
const shape = gearShape(...);
const geo = new THREE.ExtrudeGeometry(shape, {depth: thickness, bevelEnabled:false, curveSegments: 4, steps:1});
geo.rotateX(-Math.PI/2);
geo.translate(0,-thickness/2,0); // after rotate, extrusion y 0..thickness, center
geo.computeVertexNormals();
return geo;
```
Wait after rotateX(-90), extrusion z 0..depth -> y? Earlier: y' = z, so y 0..depth. Translate -thickness/2. Good. Shape y -> z'=-y. So world z = -shapeY. Our shape coordinates use standard x,y. For gear, no issue. For positioning, group at x,z. Good.

For escape shape, use pointed:
```
for i:
 c=i*p;
 // root at c-0.45p, tip at c+0.05p outer, root at c+0.45p
 shape.lineTo(rootR*cos(c-0.45p),...)
 shape.lineTo(outerR*cos(c+0.05p),...)
 shape.lineTo(rootR*cos(c+0.45p),...)
```
Need first move. This creates sawtooth. Good.

Need `createBridgeGeometry(shape, thickness)`:
```
const geo = new THREE.ExtrudeGeometry(shape, {depth: thickness, bevelEnabled:true, bevelThickness:0.05, bevelSize:0.05, bevelSegments:2, curveSegments:8});
geo.rotateX(-Math.PI/2);
geo.translate(0,-thickness/2,0);
```
But bevel extends beyond depth; center maybe. Fine. Position y.

Need shapeFromXZ. For rounded rect:
```
function roundedRectShapeXZ(cx,cz,w,d,r) {
  const s=new THREE.Shape();
  const x0=cx-w/2, x1=cx+w/2;
  const z0=cz-d/2, z1=cz+d/2;
  // shape y = -z, so bottom y0=-z1, top y1=-z0
  const y0=-z1, y1=-z0;
  s.moveTo(x0+r, y0);
  s.lineTo(x1-r, y0);
  s.quadraticCurveTo(x1, y0, x1, y0+r);
  s.lineTo(x1, y1-r);
  s.quadraticCurveTo(x1, y1, x1-r, y1);
  s.lineTo(x0+r, y1);
  s.quadraticCurveTo(x0, y1, x0, y1-r);
  s.lineTo(x0, y0+r);
  s.quadraticCurveTo(x0, y0, x0+r, y0);
  return s;
}
```
Need holes with `addHole(shape, x,z,r)`:
```
const p=new THREE.Path(); p.absarc(x, -z, r, 0, Math.PI*2, true); shape.holes.push(p);
```
For arbitrary polygon:
```
function polygonShapeXZ(points: [number,number][]) { const s=new THREE.Shape(); points.forEach(([x,z],i)=> i? s.lineTo(x,-z):s.moveTo(x,-z)); s.closePath(); return s; }
```
Need bridge arms. For balance cock, polygon from (-14,-8) to (-9,-8) with width. Could use rounded rect centered (-11.5,-8), w=5, d=2, r=0.8, hole at balance. That covers from -14 to -9. Good. Add hole at balance r=0.7. It will cover left part of balance rim? Balance radius 5, center -9, extends -14 to -4. Cock from -14 to -9 covers left half. Real cock covers center. Fine.

Train bridge: rounded rect centered (0.8,-4.0), w=2.4, d=9.0, r=0.8. Hole at third (1.77,-4.14) r=0.55, fourth (0,-8) r=0.55. It covers center line. Maybe okay. Add hole at center? no.

Barrel bridge: rounded rect centered (0,5.2), w=8.5,d=4.2,r=1.0. Hole at barrel (0,4.2) r=1.1. Add maybe hole at (0,6.5) r=0.5. Text on top. Position y=1.95. It may cover ratchet at y=1.45 but hole shows.

Escape bridge: rounded rect centered (-3.8,-5.8), w=3.0,d=2.0,r=0.6, hole at escape r=0.45. Position y=1.55? But escape wheel y=1.25, bridge 1.55. Good.

Pallet bridge: rounded rect centered (-6.3,-6.8), w=2.2,d=1.6,r=0.5, hole at pallet r=0.35. y=1.55.

Need maybe `main_plate` cylinder with perlage. Add holes? Not necessary.

Need `balance_cock` at y=1.9, with jewel at balance top. Hairspring at y=1.15. Balance wheel y=0.7. Cock above. Good.

Need `stud`: small block at outer end of hairspring. Hairspring center at balance (-9,-8), outer radius 3.2. Stud at angle maybe 0.5 rad: position balance + (3.2*cos, 0, 3.2*sin). But hairspring spiral outer end. Add small box at y=1.15. Name stud. It should attach to balance cock? Cock at y=1.9, stud at 1.15, not attached. Could add a vertical post from stud to cock. But name stud only. Fine.

Need click. Position near ratchet at (2.6,1.55,4.2). Create group with a small box lever and spring. Name click. Add.

Need setting lever. Position (13.5,0.8,0). Box. Name setting_lever.

Need crown. Position (20.0,0.2,0). Cylinder axis x. Add ridges as small boxes around circumference. Group. Need crown outside plate. Stem from x=13 to 20.5. Cylinder axis x: `new THREE.CylinderGeometry(0.25,0.25,7,16)` default y; rotate z=PI/2. Position x=16.75. Name stem. Add.

Need mainspring barrel group. Barrel at (0,4.2). Create ring gear at y=0.45 relative? If group position at (0,0,4.2), child gear at y=0.45. Bottom cylinder at y=0.2. Mainspring separate at (0,0.55,4.2). Arbor at (0,0.9,4.2). Ratchet at y=1.45. But if barrel group rotates, bottom and ring rotate. Mainspring static. Arbor static. Good.
Barrel group name `mainspring_barrel`, children `barrel_toothed_ring`, `barrel_bottom`. Add to parts with base pos (0,0,4.2), dir radial (0,0.4,1). The group position y=0? We'll set group at (0,0,4.2). Child y values. Explode moves group. Good.
Mainspring group at (0,0.55,4.2), geometry centered y=0? Our spiral geometry extruded thickness 0.5 centered. Position y=0.55. Add.
Arbor group at (0,0.9,4.2), cylinder height 2.0. Add.
Ratchet wheel group at (0,1.45,4.2). Add.
Click at (2.8,1.55,4.2).

Need wheel groups. For each:
```
function createWheelAssembly(name, pos, teeth, pinionTeeth, wheelY, pinionY, wheelSpokes, wheelHub, pinionHub) {
  const wheelGroup = new THREE.Group(); wheelGroup.name=name; wheelGroup.position.set(pos.x,0,pos.z); // group at y=0
  const wheelMesh = new THREE.Mesh(createGearGeometry(teeth,...), steelMat); wheelMesh.name=name+'_gear'; wheelMesh.position.y=wheelY; wheelGroup.add(wheelMesh);
  // pinion separate group? Requirement pinions separate small toothed parts on same axis. Could be child of wheel group? But then rotates with wheel, okay. But pinion should be separate mesh. If child of wheel group, its rotation relative? It rotates with group. But we need different initial phase. We can set pinionMesh.rotation.y = pinionOffset - wheelOffset? Since group rotates wheel angle+wheelOffset, pinion world = group rotation + pinion local. We want pinion world = angle+pinionOffset. So local = pinionOffset - wheelOffset. Good. But if pinion is child of wheel group, it's separate mesh. Name `center_pinion`. However parts array should include pinion as separate Object3D? It is child, not top-level. Requirement parts array includes their pinions. Could add pinion mesh to parts separately, but then it's child of group and also parts. That's okay? It has unique name. But explode would move both group and child? If pinion is child, moving group moves pinion; if also in parts with its own explode, double. Better make pinion separate top-level group at same axis, not child. Then rotate independently. Do that.
```
So create wheel group with gear only. Pinion group separate with gear. Both at same x,z, different y. Add both to parts. Rotators for each with angle key and offset. For wheel group, rotation.y = angle+wheelOffset. For pinion group, rotation.y = angle+pinionOffset. Since group position at axis, rotation around y. Good.

Need arbor maybe separate cylinder at axis. Add for each? Requirement arbor singular maybe barrel arbor. But each wheel has arbor. Could add `center_arbor`, etc. At least one arbor. We can add arbors for all, names unique. More meshes. Add cylinder radius 0.12 height 1.8 at axis, y=0.9. Material steel. For barrel arbor named `arbor` (required). For others `center_arbor`, etc. Add to parts. They don't rotate? Arbors rotate with wheel in real. Could rotate with wheel angle. Add to rotators? Arbor cylinder rotationally symmetric, no visual. Fine.

Need `userData` on each train wheel: `{ teeth, pinion, radius, pinionRadius }`. Requirement "Each train wheel stores its data in userData". For wheel group, set `wheelGroup.userData = { teeth, pinion: pinionTeeth, radius: R(teeth), pinionRadius: R(pinionTeeth) }`. Also maybe pinion group. Need exact. For barrel, center, third, fourth, escape. Set. For escape pinion 8. Good. Note center wheel pinion 12, third 10, fourth 10, escape 8. Barrel pinion? Barrel has no own pinion? It is driven by mainspring; its "pinion" maybe center? The spec says barrel.teeth / center.pinion between 4 and 10. For barrel userData maybe pinion = center.pinion? But "teeth of the wheel, leaves of its own pinion". Barrel has no pinion. Could set pinion: 12? Hmm. It says each train wheel stores data. Barrel is not exactly train wheel? We can set barrel userData `{teeth:72, pinion:12, radius:3.6, pinionRadius:0.6}` maybe. But pinion of barrel? Not. Could set pinion: 0? But ratio uses center.pinion. Maybe set `pinion: 12` for barrel? It might confuse. We'll set barrel userData `{teeth:72, pinion:12, radius:3.6, pinionRadius:0.6}`? The barrel's own pinion doesn't exist. Alternatively set `pinion: 0, pinionRadius:0`. But requirement each train wheel. Barrel not train? I'd set `pinion: 12` as the center pinion it drives? Hmm. Maybe not critical. For center etc correct.

Need state uses teeth counts. Use constants.

Need `updateTransforms(state)`:
```
const s = watch.state();
barrelGroup.rotation.y = s.barrel + barrelOffset;
centerWheel.rotation.y = s.center + centerWheelOffset;
centerPinion.rotation.y = s.center + centerPinionOffset;
...
escapeWheel.rotation.y = s.escape + escapeOffset;
escapePinion.rotation.y = s.escape + escapePinionOffset;
palletFork.rotation.y = s.pallet;
balanceWheel.rotation.y = s.balance;
hairspring.rotation.y = s.balance*0.12; hairspring.scale.set(breathe,1,breathe);
secondHand.rotation.y = s.second + secondOffset;
minuteHand.rotation.y = s.minute + minuteOffset;
hourHand.rotation.y = s.hour + hourOffset;
cannonPinion.rotation.y = s.center + cannonOffset;
minuteWheel.rotation.y = -s.center*(12/36) + minuteWheelOffset;
hourWheel.rotation.y = s.hour + hourWheelOffset;
ratchet.rotation.y = s.barrel + ratchetOffset;
```
Need minute wheel angle sign. Cannon pinion drives minute wheel opposite: `-center * 12/36`. Good.
Need maybe click static.

Need initial offsets computed. Use function `phaseForTooth(driverPos, drivenPos, teeth)`? We need set driver wheel offset to tooth at contact. For wheel group at pos, geometry tooth at shape angle 0. World tooth angle = -rotation.y. Want tooth at world angle φ from driver to driven. So rotation.y = -φ. Thus offset = -φ (mod). For driven pinion gap at contact from driven to driver (φ+π). Want gap at world angle θ. Gap centers at world angles = -( (m+0.5)*p + β ). Set β = -θ - 0.5*p. So offset = -θ - 0.5*p. Use.
Compute φ = Math.atan2(dz, dx) where dz = z2-z1. For driver to driven. For driven gap, θ = φ+π.
- centerPinionOffset = gapPhase(barrelPos, centerPos, 12) = -(φ_BC+π) - π/12.
- centerWheelOffset = toothPhase(centerPos, thirdPos, 80) = -φ_CT.
- thirdPinionOffset = gapPhase(centerPos, thirdPos, 10) = -(φ_CT+π) - π/10.
- thirdWheelOffset = toothPhase(thirdPos, fourthPos, 75) = -φ_TF.
- fourthPinionOffset = gapPhase(thirdPos, fourthPos, 10) = -(φ_TF+π) - π/10.
- fourthWheelOffset = toothPhase(fourthPos, escapePos, 80) = -φ_FE.
- escapePinionOffset = gapPhase(fourthPos, escapePos, 8) = -(φ_FE+π) - π/8.
- barrelOffset = 0.
- escapeWheelOffset = 0 maybe.
Need note pinion group rotation is around y at its position. Good.

But for center wheel and third pinion, center wheel offset tooth at φ_CT. Third pinion gap at θ=φ_CT+π. Good.
For third wheel and fourth pinion, third wheel offset tooth at φ_TF. Fourth pinion gap. Good.
For fourth wheel and escape pinion. Good.
For barrel and center pinion. Good.

Need hand offsets. Minute hand should point to 12 at t=0? State minute=0. If hand geometry points along +x or -z? We can design hand shape pointing along +x? At t=0, minute at 12 o'clock (up on dial). In our coordinate, 12 o'clock is +z? Camera from +z, top of screen maybe -z? Need define. Movement x-z plane; 12 o'clock could be +z (toward camera/front) or -z. Crown at +x (3 o'clock). So 12 o'clock is -z? If crown at 3 o'clock (+x), then 12 is -z? Standard clock: 3 at +x, 12 at -z? If looking from above with +z down? Camera at +z looking toward origin, screen up is -z? Actually camera at (0,36,42) looking at origin; screen up roughly -z? The top of screen corresponds to -z (farther). So 12 o'clock should be -z. But not critical. Hands can point +x at t=0; label. Need second hand at fourth. We can set hand geometry pointing +x, and offset -π/2 to point -z? Let's choose 12 at -z. A hand shape pointing +x; to point -z at angle 0, rotate y? World angle of +x is 0; -z is -π/2. Rotation y β maps +x to angle -β. To point -z (angle -π/2), β=π/2. So offset = π/2. But state angle increases clockwise? In our coordinate, positive rotation y rotates +x toward -z? Earlier world angle = -β, so positive β rotates clockwise (from +x to -z). Clock hands rotate clockwise. Good. So at t=0, minute hand should point 12 (-z). Set minuteOffset = π/2. As center angle increases, rotation.y = center + π/2, world angle = -(center+π/2), from -π/2 decreasing -> toward -x? That's counterclockwise? Let's check: at center small positive, world angle = -π/2 - center, which is more negative, from -z toward -x? On screen, -z top, -x left, that's counterclockwise? Clockwise from 12 goes to 3 (+x). Hmm. Need sign. Our state center positive. If rotation.y positive, world angle decreases (clockwise? In x-z plane with x right, z toward viewer/down? Need coordinate orientation). Let's define screen: camera at +z, looking -z, x right, y up. World z positive is toward camera/down on screen? With camera above and front, projection: x right, z? Camera at (0,36,42) looking origin, up vector y. Screen up roughly -z (since camera in +z, top of view is -z). So world -z is up. World +x right. Clockwise from up (-z) goes to right (+x). A vector at angle θ=atan2(z,x): up -z is θ=-π/2; right +x is 0. Clockwise from up to right increases θ from -π/2 to 0. Our rotation.y β gives world angle = -β (for initial +x). To get θ increasing, β must decrease. State center positive, so rotation.y = -center + offset would rotate clockwise. But state formula says center(t)=+2π tau/3600. They may expect positive angle. We can set hand mesh initial orientation and use rotation.y = -state? But requirement rotate with angles from state. It says rotate every wheel... with angles from state. For wheels, sign matters for meshing. State already has signs. For hands, we can set geometry pointing such that positive rotation appears clockwise? In Three, positive rotation around y is counterclockwise when viewed from +y? Actually right-hand rule: +y rotation rotates +x toward -z? Let's verify: rotation Y matrix: x' = x cos + z sin; z' = -x sin + z cos. For point +x (1,0,0), β=+90: x'=0, z'=-1. So +x goes to -z. Viewed from above (+y looking down), x right, z? If screen up is -z, then +x (right) to -z (up) is counterclockwise. So positive rotation is counterclockwise on screen. Clock hands should clockwise, so use negative state for hands? But spec says minute(t)=center(t) positive. They might not care visual direction? It should work like real. We can orient hand geometry pointing -x initially and use positive rotation? If geometry points -x (angle π), positive β rotates to? -x (angle π) -> at β=90: x'=0, z'=+1 (down). From left to down is counterclockwise? Hmm.

Maybe our screen orientation is opposite. If camera at (0,36,-42) looking origin, screen up +z. Then positive rotation from +x to -z is clockwise? Let's not overcomplicate. The simulation angles are given; we must apply them. The visual direction may be clockwise or counter depending camera. We can set hand geometry pointing +x and offset 0; at t=0 points 3 o'clock, not 12. Could set offset to point 12. The direction of rotation will be whatever. Realism less critical. But "hands move in small jumps" yes.

Need maybe camera from above and front with +z front. If 12 at -z, minute hand offset π/2. Positive center rotates counterclockwise (12 to 9). That's wrong. Could set minute hand rotation.y = -s.minute + offset, but spec says rotate with angles from state. It might allow sign? It says "Rotate every wheel, pinion, the fork, the balance and the hands with the angles from state()". Likely use directly. We'll use directly. Maybe choose 12 at +z so positive rotation from +x to -z? If 12 at +z, at t=0 hand points +z (down on screen), not. Hmm.

Let's check Three.js coordinate and camera. Camera at (0,36,42), up (0,1,0), looking at origin. View direction (0,-36,-42). Screen right = camera local x = world x. Screen up = camera local y = cross? It will have components (0, 42, -36) normalized, so screen up has +y and -z. Projected onto x-z plane, screen up is -z. So yes 12 at -z. Positive y rotation moves +x to -z (up), which is counterclockwise from right to up. Clockwise from up to right is negative y rotation. State center positive. So to make clockwise, use rotation.y = -center. But spec formula positive. They may not test visual direction. Could set hand geometry pointing -x and offset? At t=0, if geometry points -x (left), positive rotation moves -x to +z (down), which from left to down is counterclockwise? On screen left (9) to down (6) is counterclockwise? Clockwise from 9 goes to 12 (up), not down. So no.

Could set camera at (0,36,-42) so screen up +z, then positive rotation from +x to -z is clockwise? If screen up +z, +x right, -z down. +x to -z is right to down = clockwise. Then 12 at +z (up). At t=0 hand should point +z. Geometry +x, offset? To point +z (angle +π/2), rotation.y β gives world angle -β = π/2 => β=-π/2. Then positive center: β=-π/2+center, world angle = π/2 - center, from up toward right = clockwise. Good. So if camera at negative z, it works. But we wanted front maybe +z. We can set camera at (0,36,-42) looking origin, which is from above and back? "above and in front" ambiguous. Could set camera at (0,36,42) and use negative state for hands, but spec. Hmm.

Maybe use camera at (0,36,-42) and set 12 at +z. Crown at +x (3 o'clock). Then screen: camera at -z looking +z, screen up? View dir (0,-36,42), screen up has +y and +z. So +z is up. Good. Then positive rotation is clockwise. Great. Use camera at (0,36,-42). But then front is -z; movement front side? Fine. The balance at z=-8 would be closer to camera (bottom? Actually camera at -z, so z=-8 is closer/front, appears bottom? Screen up +z, so -z is down. Balance at -8 appears bottom. Good, 6497 balance bottom-left. Nice. Crown at +x right. Great. Use camera at (0,36,-42). Then 12 at +z (top). But our barrel at z=+4.2 appears top. Good. Fourth at z=-8 bottom. Perfect. So camera at (0,36,-42), target (0,0,0). Then positive y rotation appears clockwise? Let's verify with camera at -z, screen up +z. +x right, +z up. Positive rotation +x -> -z (down) = clockwise. Yes. Great. So state positive angles rotate clockwise. Perfect. Hand geometry pointing +x, offset? At t=0 minute should point 12 (+z). To point +z, world angle +π/2. rotation.y β -> world angle -β. Set -β=π/2 => β=-π/2. So minuteOffset = -π/2. Then as center positive, β=-π/2+center, world angle = π/2 - center, from up to right = clockwise. Good. Hour same offset -π/2. Second at fourth same. Great. Use camera at (0,36,-42). OrbitControls target. Good.

Need wheel meshing phase with camera orientation irrelevant.

Need labels positions. Fine.

Need `renderer.setAnimationLoop` with time parameter. `time` from setAnimationLoop is DOMHighResTimeStamp. Use `lastTime` initialized `performance.now()`. On first frame, dt maybe. Good.

Need window resize:
```
window.addEventListener('resize', () => {
 camera.aspect = window.innerWidth/window.innerHeight;
 camera.updateProjectionMatrix();
 renderer.setSize(window.innerWidth, window.innerHeight);
 renderer.setPixelRatio(Math.min(devicePixelRatio,2));
});
```
Need renderer size from inner. Good.

Need expose:
```
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
```
After first frame `__ready=true`.

Need `window.__watch` with parts. TypeScript strict: `(window as any).__watch = watch;` okay. Need avoid implicit any. Use types.

Need `parts` array type `THREE.Object3D[]`. Need `rotators` type. Define interfaces.

Potential strict errors:
- `THREE.Shape` holes type `THREE.Path[]`. okay.
- `MeshPhysicalMaterial` transmission property exists.
- `RoomEnvironment` import path. Types? three/addons types included? With `tsc --strict`, module resolution? The file imports 'three/addons/...' which types may be available via @types/three? In modern three, addons have types? The package includes? Usually `three/addons` types are in `three/examples/jsm` and package exports. TypeScript may resolve. Should be okay if using three with types. But to be safe, import from 'three/addons/controls/OrbitControls.js' and 'three/addons/environments/RoomEnvironment.js'. The prompt requires addons from 'three/addons/...'. Good.

- `renderer.outputColorSpace = THREE.SRGBColorSpace;` exists.
- `scene.environmentIntensity` maybe not in older types; avoid.
- `texture.colorSpace = THREE.SRGBColorSpace;` exists.
- `MeshPhysicalMaterial` `envMapIntensity` exists.
- `THREE.PMREMGenerator` fromScene returns WebGLRenderTarget. `.texture`.
- `RoomEnvironment` constructor may require renderer? In r160 no. If types require? Let's check: `new RoomEnvironment()` likely. Could pass renderer? In some versions `new RoomEnvironment(renderer)`? Actually RoomEnvironment extends Scene, constructor() no args. Good.
- `OrbitControls` import.

Need create canvas textures. `document.createElement('canvas')` returns HTMLCanvasElement. `getContext('2d')!`. Strict non-null assertion okay.

Need `CanvasTexture` colorSpace. For roughness maps, no.

Need label canvas. `ctx.roundRect` may not exist in older TS DOM? It exists in modern. To avoid, draw rect. Use `ctx.fillRect`. Fine.

Need text engraving. Use `ctx.font = 'bold 72px Arial';` no external.

Need `makeLabel` sprite scale. SpriteMaterial `depthTest:false`, `transparent:true`. Set `sprite.renderOrder=20`. Add to scene. Need labels array with target.

Need `addPart` helper:
```
const parts: THREE.Object3D[] = [];
function registerPart(obj: THREE.Object3D, base: THREE.Vector3, dir: THREE.Vector3, distance=8) {
  obj.name = obj.name || ...; // ensure
  obj.position.copy(base);
  obj.userData.basePosition = base.clone();
  obj.userData.explodeDir = dir.clone().normalize();
  obj.userData.explodeDistance = distance;
  scene.add(obj);
  parts.push(obj);
}
```
But for groups with children positions relative, base is group position. For meshes with geometry centered, base. Good.
Need if dir zero, set (0,1,0). Use.
`explode(f)`:
```
const ff = THREE.MathUtils.clamp(f,0,1);
for (const p of parts) {
  const base = p.userData.basePosition as THREE.Vector3;
  const dir = p.userData.explodeDir as THREE.Vector3;
  const dist = p.userData.explodeDistance as number;
  p.position.copy(base).addScaledVector(dir, ff*dist);
}
for (const l of labels) { ... }
```
Need labels target part; label base position. If target part moved, label position = labelBase + dir*ff*dist. But label base is world. Store `label.userData.basePosition`, `target`. Use.
Need if part is child of another? We only register top-level. Good.

Need main plate explode direction down. `registerPart(mainPlate, new Vector3(0,-0.6,0), new Vector3(0,-1,0), 6)`. But base y=-0.6. Good.
For central parts, dir (0,1,0) maybe. For center wheel at (0,0), explode up. But then it may collide with hands. Fine. Use distance 8.
For barrel at (0,4.2), dir (0,0.5,1). For third etc radial.
Need for screws/jewels, direction radial from center plus up. Compute helper `radialDir(x,z, up=0.4)`.
```
function radialDir(x:number,z:number, up=0.35) { return new THREE.Vector3(x, up*Math.max(1,Math.hypot(x,z))*0.2? , z).normalize(); }
```
Simpler `new THREE.Vector3(x, 0.5, z).normalize()`; if x,z zero use (0,1,0). For parts at center, use up.
Need explode distances maybe 8 for main, 5 for small. Use.

Need labels update. For label target part, use target.userData. But if target is group. Good.

Need `watch.explode(f)` applies at once. The E key and button animate. Need button? Page has no other HTML, but requirement "key E (and a button)". We can create a DOM button? It says page has no other HTML, but we can create a button element via JS and append. Is that allowed? "The page has no other HTML" means initial HTML empty; creating button is okay? It says no external assets. We can create a button overlay. But "Reply with single ts code block". We can create button in JS. Need button for explode. Use `document.createElement('button')`, style, text "Explode (E)", append to body. This adds HTML dynamically. Should be okay. But "page has no other HTML" maybe means don't rely on existing. We'll create. Need ensure canvas appended. Button absolute. Add event listener. Also key E. Animate explode between assembled and exploded. Need `explodeTarget` 0/1, `explodeCurrent` 0. In render loop, if animating, lerp current toward target with delta. Use `explodeCurrent += (target-current)*Math.min(1, dt*6)` or move. Need call `watch.explode(explodeCurrent)` each frame while animating. But `watch.explode` sets positions. Need not call every frame if not. Use `explodeAnimating` boolean. On E/button toggle target. In loop:
```
if (Math.abs(explodeCurrent-explodeTarget)>0.001) {
  explodeCurrent += (explodeTarget-explodeCurrent)*Math.min(1, dt*8);
  watch.explode(explodeCurrent);
}
```
Need `watch.explode` public. Initial assembled: call `watch.explode(0)` after building. Movement starts assembled. Good.
Need button text maybe update. Not necessary.
Need keydown E: `if (e.key.toLowerCase()==='e') toggleExplode();`. Prevent if input? no.

Need paused. No UI required. Could add button for pause? Not required. Maybe not.

Need `window.__watch` set before loop. `parts` array. Need `state` method uses `this.t`. In object literal, `this` type? With strict, `this` in object method may be any? We can define class or object with explicit type. Simpler:
```
const watch = {
  t: 0,
  paused: false,
  parts,
  reset() { watch.t=0; updateTransforms(watch.state()); },
  step(dt:number) { watch.t += dt; },
  state() { const t=watch.t; ... },
  explode(f:number) { ... }
};
```
Use `watch` closure, no this. Good.
Need `state()` return type inferred. Fine.
Need `step(dt)` for any dt including large. `watch.t += dt`. If dt NaN? no.
Need `reset` set every angle 0. We call updateTransforms(watch.state()) which sets pallet .2. Could also set all rotators to 0? But then state mismatch. Maybe after reset, set t=0 and update. Fine.
Need `paused` boolean. Render loop checks `if (!watch.paused) watch.step(Math.min(dt,1/30));`. Good.

Need updateTransforms uses `watch.state()` every frame. It computes. For performance okay.

Need initial update before first render. Call `updateTransforms(watch.state())`.

Need ready after first frame. In loop:
```
let firstFrame = true;
renderer.setAnimationLoop((time)=>{
  const dt = Math.min((time-lastTime)/1000, 1/30);
  lastTime=time;
  if(!watch.paused) watch.step(dt);
  updateTransforms(watch.state());
  ...
  renderer.render(scene,camera);
  if(firstFrame){ firstFrame=false; (window as any).__ready=true; }
});
```
Need if `time` undefined? setAnimationLoop callback time number. Good.

Need `lastTime` initial `performance.now()`. If first dt negative? no.

Need `controls.update()`.

Need shadows. After building, traverse:
```
scene.traverse(obj => {
  if ((obj as THREE.Mesh).isMesh) {
    obj.castShadow = true;
    obj.receiveShadow = true;
  }
});
```
But floor receive. Sprites not. For transparent jewels cast maybe. Fine. Need main plate receive. Good.
Need maybe `renderer.shadowMap.enabled`.

Need environment map. `const env = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;` Need `RoomEnvironment` scene maybe has lights. Good. `scene.environment = env;` `scene.background = new THREE.Color(0x050608);` Maybe add fog? no.

Need tone mapping exposure. `renderer.toneMappingExposure = 1.15`.

Need camera near/far. `new THREE.PerspectiveCamera(38, aspect, 0.1, 300)`. Position (0,36,-42). FOV 38. Distance 55.3, vertical extent 2*55*tan19=37.9, fits 37. Good. Maybe too tight. Use fov 42, pos (0,38,-46), distance 59.6, extent 45.8. Good. Use fov 40, pos (0,38,-46). Fine.
OrbitControls: target (0,0,0), enableDamping true, dampingFactor .08, minDistance 20, maxDistance 120, maxPolarAngle Math.PI*0.48? Camera above; maxPolarAngle maybe 1.45 (83°). minPolarAngle 0.1. Good.

Need lights. Key directional at (18,35,-20) (front-right above), intensity 3.5, castShadow. Shadow camera left/right ±25, top/bottom ±25, near 1 far 100. mapSize 2048. Fill directional at (-25,20,15) intensity 1.2. Rim directional at (0,15,30) intensity 2.5. Maybe point light? Use directional. Add hemisphere 0.2. Need dark background.

Need floor. `CircleGeometry(60,64)` rotateX(-PI/2), position y=-2.2, material MeshStandardMaterial color 0x050505 roughness .9 metalness .1. receiveShadow. Name studio_floor. Add to scene but not parts? Could add to parts? Not necessary. If added, explode? no. Keep separate.

Need create materials with envMapIntensity. Since scene.environment applies. Good.

Need procedural textures. Let's write.

`makePerlageTexture`:
```
const c=document.createElement('canvas'); c.width=c.height=1024; const ctx=c.getContext('2d')!;
ctx.fillStyle='#b08a52'; ctx.fillRect(0,0,1024,1024);
for (let y=-20; y<1044; y+=26) {
  for (let x=-20; x<1044; x+=26) {
    const ox = (Math.floor(y/26)%2)*13;
    const cx=x+ox, cy=y;
    const g=ctx.createRadialGradient(cx-6,cy-6,2,cx,cy,20);
    g.addColorStop(0,'rgba(255,240,200,0.35)');
    g.addColorStop(0.6,'rgba(255,255,255,0.08)');
    g.addColorStop(1,'rgba(60,40,20,0.18)');
    ctx.fillStyle=g; ctx.beginPath(); ctx.arc(cx,cy,20,0,Math.PI*2); ctx.fill();
    ctx.strokeStyle='rgba(80,55,25,0.18)'; ctx.lineWidth=1; ctx.stroke();
  }
}
const tex=new THREE.CanvasTexture(c); tex.wrapS=tex.wrapT=THREE.RepeatWrapping; tex.repeat.set(2,2); tex.colorSpace=THREE.SRGBColorSpace; tex.anisotropy=8; return tex;
```
Need `ctx.stroke()` after fill uses current path? We begin path arc, fill, stroke okay.

`makeGenevaTexture`:
```
ctx.fillStyle='#c8ccd2'; fillRect;
for (let i=-1024;i<2048;i+=64) {
  const g=ctx.createLinearGradient(i,0,i+64,1024);
  g.addColorStop(0,'rgba(255,255,255,0.20)');
  g.addColorStop(0.5,'rgba(120,130,140,0.10)');
  g.addColorStop(1,'rgba(40,50,60,0.18)');
  ctx.fillStyle=g; ctx.beginPath(); ctx.moveTo(i,0); ctx.lineTo(i+64,0); ctx.lineTo(i+64+1024,1024); ctx.lineTo(i+1024,1024); ctx.fill();
}
// fine lines
...
```
Maybe stripes diagonal. Set repeat 1.5. ColorSpace SRGB.

`makeEngravingTexture`:
```
canvas 1024x256; clear; ctx.fillStyle='rgba(20,20,25,0.9)'; ctx.textAlign='center'; ctx.font='bold 76px Arial'; fillText('UNITAS 6497',512,100); ctx.font='bold 40px Arial'; fillText('17 JEWELS  SWISS MADE',512,170); 
```
Maybe text dark on transparent. Use MeshBasicMaterial map transparent. It will look like dark engraving. Could use `MeshStandardMaterial` with map and transparent, metalness .8, roughness .4. But map alpha. Use `MeshBasicMaterial` with color 0x111111? Map already dark. `transparent:true`, `depthWrite:false`. It won't receive light but okay. Maybe use `MeshStandardMaterial({map, transparent:true, roughness:0.5, metalness:0.6, polygonOffset:true, polygonOffsetFactor:-1})`. The map has transparent background; text dark. Good.

Need label texture:
```
function makeLabelSprite(text:string) {
 const c=... 512x128; ctx.clearRect; ctx.fillStyle='rgba(0,0,0,0.65)'; roundRect? fillRect(8,8,496,112); ctx.strokeStyle='rgba(255,255,255,0.35)'; strokeRect; ctx.fillStyle='#fff'; ctx.font='bold 44px Arial'; ctx.textAlign='center'; ctx.textBaseline='middle'; ctx.fillText(text,256,64);
 const tex=new THREE.CanvasTexture(c); tex.colorSpace=SRGB;
 const mat=new THREE.SpriteMaterial({map:tex, transparent:true, depthTest:false, depthWrite:false});
 const sprite=new THREE.Sprite(mat); sprite.scale.set(4.2,1.05,1); sprite.renderOrder=20; return sprite;
}
```
Need labels not too large. Good.

Need create gear material. `steelMat` etc. Use `MeshPhysicalMaterial`. For wheels maybe `steelMat`. Pinions `polishedSteelMat`. Bridges `bridgeMat`. Main plate `plateMat`. Brass `brassMat`. Blued `bluedMat`. Ruby `rubyMat`. Gold `goldMat`. Black `blackMat`.

Need create `addMesh` helper maybe.

Let's outline code in detail.

```
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x040507);
const camera = ...
const renderer = ...
...
const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
scene.environment = envRT.texture;
pmrem.dispose();
```
Need `RoomEnvironment` maybe uses `MeshStandardMaterial` and lights; fromScene. Good.

Materials:
```
const steelMat = new THREE.MeshPhysicalMaterial({...});
...
```
Need `side: THREE.DoubleSide`? Gears extruded closed, no. For engraving plane, DoubleSide maybe.

Textures:
```
const perlageTex = makePerlageTexture();
const genevaTex = makeGenevaTexture();
const plateMat = new THREE.MeshPhysicalMaterial({map:perlageTex, color:0xffffff, metalness:0.95, roughness:0.38, clearcoat:0.2, clearcoatRoughness:0.4, envMapIntensity:1.0});
```
If map has color, color white. Good.
`bridgeMat` map geneva, color white, metalness 1, roughness .25, clearcoat .5.
`goldMat` for chatons.
`rubyMat` transmission. Need `transparent:true` maybe. `transmission` requires `transparent`? In three, transmission works with opacity 1 and transparent false? It uses transmission. Set `transparent:true` maybe. Fine.
`bluedMat` color 0x1b3f8f, metalness 1, roughness .18, clearcoat 1.
`blackMat` color 0x050505, metalness .2, roughness .5.

Need create main plate:
```
const mainPlate = new THREE.Mesh(new THREE.CylinderGeometry(18.5,18.5,1.2,128,1,false), plateMat);
mainPlate.name='main_plate';
mainPlate.position.y=-0.6;
registerPart(mainPlate, new THREE.Vector3(0,-0.6,0), new THREE.Vector3(0,-1,0), 6);
```
But registerPart sets position to base. Good. Geometry centered. Add maybe a bevel ring? Not.

Need create barrel:
```
const barrelGroup = new THREE.Group(); barrelGroup.name='mainspring_barrel';
const barrelRing = new THREE.Mesh(createGearGeometry(72,0.1,0.16,0,2.85), brassMat); barrelRing.name='barrel_toothed_ring'; barrelRing.position.y=0.45; barrelGroup.add(barrelRing);
const barrelBottom = new THREE.Mesh(new THREE.CylinderGeometry(2.85,2.85,0.12,64), brassMat); barrelBottom.name='barrel_bottom'; barrelBottom.position.y=0.2; barrelGroup.add(barrelBottom);
registerPart(barrelGroup, new THREE.Vector3(0,0,4.2), radialDir(0,4.2,0.6), 8);
barrelGroup.userData = {teeth:72, pinion:12, radius:R(72), pinionRadius:R(12)};
```
Need group position y=0, children y. Good. But barrelRing at y=0.45, center pinion at y=0.45. Good.
Mainspring:
```
const mainspring = new THREE.Mesh(createSpiralRibbonGeometry(0.45,2.65,5.5,0.12,0.55), bluedMat? steel?); name='mainspring'; position (0,0.55,4.2); register...
```
Mainspring material blued steel. Use `bluedMat` maybe too blue. Use `springSteelMat` color 0x8a97a8 metalness 1 roughness .25. Add.
Arbor:
```
const arbor = new THREE.Mesh(new THREE.CylinderGeometry(0.22,0.22,2.2,16), steelMat); name='arbor'; position (0,0.9,4.2); register...
```
Ratchet:
```
const ratchet = new THREE.Mesh(createGearGeometry(40,0.1,0.14,5,0.25), steelMat); name='ratchet_wheel'; position (0,1.45,4.2); register...
```
But ratchet teeth 40 module .1 radius 2.0, barrel radius 3.6. Good.
Click:
```
const clickGroup = new THREE.Group(); name='click'; position (2.6,1.55,4.2); add box etc; register...
```
Need click maybe rotates? no.

Wheels:
Define positions as `THREE.Vector2`? Use `THREE.Vector3` with y=0.
```
const centerPos = new THREE.Vector3(0,0,0);
const barrelPos = new THREE.Vector3(0,0,4.2);
const fourthPos = new THREE.Vector3(0,0,-8);
const dCT = R(80)+R(10);
const dTF = R(75)+R(10);
const zThird = (dTF*dTF - dCT*dCT - 64)/16; // because fourth z=-8
const xThird = Math.sqrt(dCT*dCT - zThird*zThird);
const thirdPos = new THREE.Vector3(xThird,0,zThird);
const dFE = R(80)+R(8);
const escapeAngle = Math.PI*5/6;
const escapePos = new THREE.Vector3(fourthPos.x + Math.cos(escapeAngle)*dFE, 0, fourthPos.z + Math.sin(escapeAngle)*dFE);
```
Check dCT=4.5, dTF=4.25. zThird = (18.0625-20.25-64)/16 = -66.1875/16=-4.13671875. x=sqrt(20.25-17.112)=1.771. Good.
Escape pos = (0 + cos150*4.4=-3.810, -8 + sin150*4.4=-5.8). Good.

Create wheel assembly function:
```
function createWheel(name:string, pos:THREE.Vector3, teeth:number, pinionTeeth:number, wheelY:number, pinionY:number, wheelOffset:number, pinionOffset:number, spokes=5) {
  const wg = new THREE.Group(); wg.name=name; wg.position.set(pos.x,0,pos.z);
  const wm = new THREE.Mesh(createGearGeometry(teeth,0.1,0.12,spokes,0.22), steelMat); wm.name=name+'_gear'; wm.position.y=wheelY; wg.add(wm);
  wg.userData = {teeth, pinion:pinionTeeth, radius:R(teeth), pinionRadius:R(pinionTeeth)};
  registerPart(wg, new THREE.Vector3(pos.x,0,pos.z), radialDir(pos.x,pos.z,0.5), 7);
  const pg = new THREE.Group(); pg.name=name+'_pinion'; pg.position.set(pos.x,0,pos.z);
  const pm = new THREE.Mesh(createGearGeometry(pinionTeeth,0.1,0.18,0,0.07), polishedSteelMat); pm.name=name+'_pinion_gear'; pm.position.y=pinionY; pg.add(pm);
  registerPart(pg, new THREE.Vector3(pos.x,0,pos.z), radialDir(pos.x,pos.z,0.5), 7);
  // arbor
  const ar = new THREE.Mesh(new THREE.CylinderGeometry(0.12,0.12,1.8,12), steelMat); ar.name=name+'_arbor'; ar.position.set(pos.x,0.9,pos.z); registerPart(ar, new THREE.Vector3(pos.x,0.9,pos.z), radialDir(pos.x,pos.z,0.5), 7);
  rotators.push({obj:wg, key:'center', offset:wheelOffset}); ...
}
```
But `name+'_pinion'` group name e.g. `center_wheel_pinion`; requirement pinions maybe named `center_pinion`. Better pass pinionName. Use `pinionName` parameter. For center: `center_pinion`; third: `third_pinion`; etc. Wheel name `center_wheel`. Good.
Need `rotators` key type. Define:
```
type AngleKey = 'barrel'|'center'|'third'|'fourth'|'escape'|'balance'|'pallet'|'second'|'minute'|'hour';
interface Rotator { obj: THREE.Object3D; key: AngleKey; offset: number; }
```
For minute wheel custom, not in rotators or key? Could add custom update. We'll handle separately.
`registerPart` for arbor: base y=0.9. But arbor geometry centered at y=0? Cylinder height 1.8 centered, position y=0.9. Good.

Need for barrel wheel group, not use createWheel because barrel has no pinion. Create separately. Add rotator key barrel offset 0.
Center: createWheel('center_wheel', centerPos, 80,12,0.65,0.45, centerWheelOffset, centerPinionOffset)
Third: wheelY=0.85, pinionY=0.65.
Fourth: wheelY=1.05, pinionY=0.85.
Escape: wheelY=1.25, pinionY=1.05, spokes=3.
Need escape wheel geometry custom. Modify createWheel to accept `escape=false` for wheel. For escape, use `createEscapeGearGeometry`. Pinion standard.
```
const wm = new THREE.Mesh(escape ? createEscapeGearGeometry(...) : createGearGeometry(...), steelMat)
```
Need `createWheel` param `wheelKind: 'normal'|'escape'`.
For barrel, no pinion, but userData.

Need pinion offsets computed before createWheel. Compute:
```
const phi = (a,b)=>Math.atan2(b.z-a.z,b.x-a.x);
const toothOffset = (a,b)=> -phi(a,b);
const gapOffset = (a,b,teeth)=> -(phi(a,b)+Math.PI) - Math.PI/teeth;
const centerPinionOffset = gapOffset(barrelPos, centerPos, 12);
const centerWheelOffset = toothOffset(centerPos, thirdPos);
...
```
Wait for driver wheel to driven pinion, driver wheel tooth at contact direction from driver to driven. For center wheel driver to third pinion: `centerWheelOffset = -phi(centerPos, thirdPos)`. Good.
For third wheel driver to fourth pinion: `-phi(thirdPos, fourthPos)`.
For fourth wheel driver to escape pinion: `-phi(fourthPos, escapePos)`.
For barrel driver to center pinion: barrelOffset=0? We need barrel tooth at contact direction from barrel to center. If barrelOffset=0, tooth at world angle 0 (+x), but contact direction from barrel (0,4.2) to center (0,0) is -z (angle -π/2). Not aligned. We can set barrelOffset = -phi(barrelPos, centerPos) = -(-π/2)=π/2. But barrel group rotation initial offset. Then barrel wheel tooth at contact. Good. Set barrelOffset = toothOffset(barrelPos, centerPos). But barrel group also contains bottom; rotation irrelevant. Ratchet maybe separate. Use barrelOffset.
Center pinion gap at contact from center to barrel? For driven by barrel, contact direction from center to barrel = +z (π/2). Gap offset = -(π/2+π) - π/12 = -3π/2 - π/12. Mod. Fine.
Need center wheel offset and center pinion offset independent.
Third pinion gap at contact from third to center = phi(third,center) = phi(center,third)+π. Use `gapOffset(centerPos, thirdPos, 10)`? Our gapOffset(a,b) computes phi(a,b)+π, which is direction from b to a. For driven at b, contact direction from b to a. So call `gapOffset(centerPos, thirdPos, 10)` where a=driver center, b=driven third. It returns -(phi(center,third)+π)-π/10. Good.
Fourth pinion: `gapOffset(thirdPos, fourthPos,10)`.
Escape pinion: `gapOffset(fourthPos, escapePos,8)`.
Need escape wheel offset maybe tooth at contact with? Escape wheel is driven by fourth? Actually fourth wheel drives escape pinion, escape wheel on same axis. Escape wheel has no next. Set 0.

Need ratchet offset maybe barrelOffset? Ratchet on barrel arbor rotates with barrel. Set ratchet.rotation.y = s.barrel + barrelOffset? But ratchet group separate. Add rotator key barrel offset barrelOffset. But barrel group also. Good.

Need motion works offsets. Cannon pinion at center, meshes minute wheel. Need compute with motion module. Positions: cannon at center (0,0), minute at (1.92,0). Driver cannon to minute: phi=0. Cannon offset = -0 =0. Minute wheel gap offset = -(0+π)-π/36? Wait minute wheel teeth 36. `gapOffset(cannonPos, minutePos, 36)`. But minute wheel group rotation also includes its own angle -center*12/36. The phase offset should account. Set minuteWheelOffset = gapOffset(centerPos, minutePos,36). Hour wheel is driven by minute pinion. Minute pinion at minutePos, hour wheel at center. Driver minute pinion to hour wheel: phi from minute to center = π. Hour wheel gap? Actually hour wheel is driven, so gap at contact from hour to minute = 0. `gapOffset(minutePos, centerPos, 48)`? Driver minute pinion at minute, driven hour at center. `gapOffset(minutePos, centerPos, 48)`. But hour wheel is a ring with external teeth; same. Set hourWheelOffset. Cannon pinion offset maybe 0. Minute wheel angle = -center*12/36 + minuteWheelOffset. Hour wheel angle = hour + hourWheelOffset. Need minute wheel pinion same group. Good.
Need cannon pinion at y=2.15, minute wheel at y=2.15, minute pinion at y=2.35, hour wheel at y=2.35. Create groups:
- cannonPinion group at center, gear 12 module .08 thickness .25 y=2.15. Name cannon_pinion. Add rotator? custom update.
- minuteWheel group at minutePos, contains wheel gear 36 at y=2.15 and pinion gear 12 at y=2.35. Name minute_wheel. Rotate group. But wheel and pinion at different y, same group. Good.
- hourWheel group at center, gear 48 with central hole radius .55 at y=2.35. Name hour_wheel. Rotate.
Need hour wheel central hole .55, cannon pinion radius .48, clearance .07. Good.
Need minute wheel at (1.92,0) radius 1.44; hour wheel radius 1.44; distance 1.92 = 1.44+0.48. Good.
Need cannon pinion radius .48; minute wheel radius 1.44; distance 1.92. Good.
Need minute wheel pinion radius .48; hour wheel radius 1.44; distance 1.92. Good.
Need module .08. Use `createGearGeometry(36,0.08,0.1,5,0.18)` etc. Pinion 12. Hour wheel 48 with spokes? It's a ring around center; use spokes=0, hubRadius=0.55. But gear with central hole .55 and outer 1.92? Wait teeth 48 module .08 => pitch radius 1.92, not 1.44. Oops. We need hour wheel radius 1.44. Teeth = 2*r/module = 2*1.44/0.08=36. So hour wheel 36 teeth, not 48. Ratio: minute wheel 36, pinion 12, hour wheel 36? Then hour wheel rotates minute pinion 12/36=1/3 of minute wheel. Minute wheel rotates -center*12/36=-center/3. Hour = (-center/3)*(12/36)= -center/9, not 1/12. Need ratio 1/12. Let's design correctly.

We need cannon pinion (12) drives minute wheel (36): minute wheel = -center*(12/36) = -center/3.
Minute wheel pinion (12) drives hour wheel (48): hour = minuteWheel*(12/48) = (-center/3)*(1/4)= -center/12. Sign negative; but hour should +center/12. External gears reverse, so two reversals? Cannon->minute reverses, minute pinion->hour reverses again, so hour same sign as center. Wait minute wheel angle = -center/3. Hour = minuteWheel * (12/48) with opposite sign? For external mesh, if driver minute pinion rotates angle θ, driven hour rotates -θ*(N_driver/N_driven). So hour = -(-center/3)*(12/48)= +center/12. Good. So hour wheel 48 teeth. Radius = 48*0.08/2=1.92. Then distance minute pinion to hour = r_hour + r_minutePinion =1.92+0.48=2.4. But minute wheel position distance from center must equal cannon r .48 + minute wheel r 1.44 =1.92. Contradiction: minute wheel cannot be at 1.92 and also 2.4 from hour center. In real motion works, minute wheel is between cannon and hour wheel, but hour wheel is concentric with center and has internal teeth? Actually hour wheel is a ring gear with teeth on inner circumference, so minute pinion meshes internally, distance = r_hour - r_pinion. If hour wheel radius 1.92 and minute pinion .48, distance =1.44, not 1.92. Hmm.

Let's recall motion works: cannon pinion (center) drives minute wheel; minute wheel pinion drives hour wheel. Hour wheel is concentric with center and has teeth on its outer edge? The minute wheel is offset; its pinion meshes with hour wheel's teeth. The hour wheel is a large ring around center, with teeth on the outside? If minute wheel at radius R, hour wheel outer radius r_h, distance R = r_h + r_p (external). Cannon at center radius r_c, minute wheel radius r_m, distance R = r_c + r_m. Thus r_h + r_p = r_c + r_m. With r_c=.48, r_m=1.44 => R=1.92. Need r_h + r_p=1.92. If minute pinion r_p=.48, r_h=1.44. Then hour wheel teeth = 2*1.44/.08=36. Ratio hour = minuteWheel * (12/36) with sign -> center/9? Wait minute wheel teeth 36, pinion 12, hour 36: hour = center/3 * 12/36 = center/9. Not 1/12. Need different teeth counts while radii satisfy. We can choose module and teeth to satisfy ratio and geometry. Need cannon pinion N_c, minute wheel N_m, minute pinion N_p, hour wheel N_h. Ratio hour/center = (N_c/N_m)*(N_p/N_h) = 1/12. Geometry with same module m: r_c + r_m = r_h + r_p (if hour external) => N_c + N_m = N_h + N_p (since same module). Need N_c/N_m * N_p/N_h =1/12. Choose N_c=12, N_m=36 => ratio 1/3. Need N_p/N_h=1/4 => N_h=4N_p. Geometry: 12+36=48 = N_h+N_p=5N_p => N_p=9.6 not integer. Choose N_c=12, N_m=48 (ratio 1/4), need N_p/N_h=1/3 => N_h=3N_p. Geometry 12+48=60=4N_p => N_p=15, N_h=45. Then ratio (12/48)*(15/45)=1/4*1/3=1/12. Great. Radii with module .08: cannon .48, minute wheel 1.92, distance R=2.4. Minute pinion .6, hour wheel 1.8, sum 2.4. Good. Hour wheel radius 1.8, central hole .55. Minute wheel at (2.4,0). This fits. Use N_c=12, N_m=48, N_p=15, N_h=45. But minute wheel 48 teeth radius 1.92, at x=2.4 extends to 4.32, okay. Hour wheel radius 1.8 around center, cannon .48 inside. Minute wheel pinion .6 at x=2.4, meshes hour outer at 1.8. Good. Ratio 1/12. Great.
Need motion module 0.08. Cannon 12, minute wheel 48, minute pinion 15, hour wheel 45. But hour wheel teeth 45 odd; okay. Geometry: r_h=1.8, r_p=.6, sum=2.4. Cannon r=.48, minute r=1.92, sum=2.4. Perfect. Use.
Minute wheel angle = -center*(12/48) = -center/4.
Hour wheel angle = minuteWheel * (15/45) with opposite sign? Driver minute pinion 15, driven hour 45: hour = -minuteWheel*(15/45)= -(-center/4)*(1/3)=center/12. Good.
Need minute wheel pinion same group. Hour wheel 45 teeth with central hole .55, outer radius 1.8+addendum. Minute wheel at (2.4,0). Good.
Cannon pinion at center y=2.15, minute wheel y=2.15, minute pinion y=2.35, hour wheel y=2.35. Hour wheel central hole .55. Cannon pinion radius .48. Good.
Need minute wheel group at (2.4,0), wheel radius 1.92, pinion .6. It may overlap barrel? Barrel at (0,4.2) radius 3.6, distance 4.8, sum 5.52, overlap in plan but different y (barrel y<1.3, motion y>2). Fine.
Need hour wheel at center radius 1.8, y=2.35. It may cover center. Fine.

Need hands. Minute hand length maybe 8.0, hour 5.8, second 6.5. At center. Second at fourth (0,-8). Need second hand length 5.5. Create hand shape pointing +x. Use extrude. For second hand, add counterweight circle. Name.

Need `createHandGeometry(length,width,thickness,tail)`:
```
const s=new THREE.Shape();
s.moveTo(-tail, -width*0.5);
s.lineTo(length*0.75, -width*0.5);
s.lineTo(length, 0);
s.lineTo(length*0.75, width*0.5);
s.lineTo(-tail, width*0.5);
s.closePath();
const geo=new THREE.ExtrudeGeometry(s,{depth:thickness,bevelEnabled:true,bevelSize:0.02,bevelThickness:0.02,bevelSegments:1});
geo.rotateX(-Math.PI/2); geo.translate(0,-thickness/2,0);
```
But shape y maps to z. Hand points +x. Good. For second hand, add a small cylinder counterweight at -tail. Group. Rotate.
Need hand material blued or steel. Minute/hour blued? Real 6497 hands often blued. Use bluedMat. Second maybe steel/red? Use blued.

Need create `handGroup(name, pos, y, length,width,tail, mat)`:
```
const g=new THREE.Group(); g.name=name; g.position.set(pos.x,y,pos.z); const m=new THREE.Mesh(geo,mat); m.name=name+'_blade'; g.add(m); if(tail>0) add cylinder...
registerPart(g, new THREE.Vector3(pos.x,y,pos.z), new THREE.Vector3(0,1,0), 9);
```
But group position y set. Base y. Rotator key minute/hour/second offset -π/2. Need second at fourth pos. Good.

Need balance wheel. Create group at balance pos. Torus:
```
const rim = new THREE.Mesh(new THREE.TorusGeometry(5.0,0.32,16,96), steelMat); rim.name='balance_rim'; rim.rotation.x=Math.PI/2; // torus default axis z; rotateX(PI/2) -> axis y? Torus in XY plane, normal z. Rotate X 90: normal z -> -y? yes horizontal.
rim.position.y=0.7; group.add(rim);
```
But group position at (x,0,z), rim y=0.7. Add screws around rim: small cylinders at radius 5.0, y=0.7, oriented radial? Use `CylinderGeometry(0.18,0.18,0.5,8)` default y, position at angle, y=0.7. They stand vertical, like screws on rim? Real balance screws are radial. Could rotate z? Simpler small cylinders vertical on rim, visible. Add 8. Names balance_screw_1... Add staff cylinder at center y=0.7 height 1.2. Add. Group name balance_wheel. Register. Rotator key balance offset 0.
Need hairspring at balance pos. Create TubeGeometry along spiral in x-z plane at y=1.15. Use points:
```
const pts=[]; for i 0..400: a=i/400*5*2π; r=0.35+ (3.0-0.35)*i/400; pts.push(new Vector3(cos(a)*r, 0, sin(a)*r));
const curve=new THREE.CatmullRomCurve3(pts);
const geo=new THREE.TubeGeometry(curve, 400, 0.018, 4, false);
```
But TubeGeometry curve in 3D; y=0. Mesh position y=1.15. Name hairspring. Material blued. Add to parts. Not rotator? We'll update scale/rotation. Need base position. `registerPart(hairspring, new Vector3(balance.x,1.15,balance.z), radialDir(...), 7)`. In update, set scale and rotation. But registerPart sets position. Good.
Need stud at outer end. Compute angle maybe 0.7 rad, radius 3.0. Position balance + (cos*3.0, 1.15, sin*3.0). Small box. Name stud. Register.
Need balance cock. Shape rounded rect centered (-11.5,-8) w=5.5 d=2.2 r=0.8, hole at balance r=0.65. Position y=1.9. Material bridge. Add. But it covers hairspring center? Hairspring at y=1.15 below. Cock at 1.9. Good. Add jewel at balance top y=2.0.
Need pallet fork. Group at pallet pos. Body: box 1.6x0.2x0.5? Use BoxGeometry. Add two arms with ruby pallets. Since group rotates y. Position y=1.35 maybe. Pallet fork should be at escape wheel level? Escape wheel y=1.25, pallet y=1.35. Good. Add central pivot cylinder. Add two pallet stones red at ends. Name pallet_fork. Register. Rotator key pallet offset 0. Need pallet state ±0.2 rad. Good.
Need escape wheel. Already.

Need jewels. Function:
```
function createJewel(name:string, pos:THREE.Vector3, radius=0.28) {
 const g=new THREE.Group(); g.name=name;
 const chaton=new THREE.Mesh(new THREE.CylinderGeometry(radius*1.6,radius*1.6,0.12,24), goldMat); chaton.name=name+'_chaton'; g.add(chaton);
 const stone=new THREE.Mesh(new THREE.CylinderGeometry(radius,radius,0.16,24), rubyMat); stone.name=name+'_stone'; stone.position.y=0.06; g.add(stone);
 g.position.copy(pos);
 registerPart(g,pos,radialDir(pos.x,pos.z,0.8),4);
}
```
Need cylinder axis y. Good. For bottom jewels y negative, visible? fine.
Place 17. Need unique names. Use array of positions. For top/bottom. `const jewelPositions = [...]`. Need y values. Use `new THREE.Vector3(x,y,z)`. For center etc. Add.
Need ensure jewel_1...17 exactly. Loop.

Need screws. Function:
```
function createScrew(name, pos, radius=0.38) {
 const g=new THREE.Group(); g.name=name;
 const shaft=new THREE.Mesh(new THREE.CylinderGeometry(radius*0.55,radius*0.55,0.5,12), bluedMat); shaft.name=name+'_shaft'; shaft.position.y=-0.15; g.add(shaft);
 const head=new THREE.Mesh(new THREE.CylinderGeometry(radius,radius,0.16,24), bluedMat); head.name=name+'_head'; g.add(head);
 const slot=new THREE.Mesh(new THREE.BoxGeometry(radius*1.6,0.03,radius*0.18), blackMat); slot.name=name+'_slot'; slot.position.y=0.09; g.add(slot);
 g.position.copy(pos); registerPart(g,pos,radialDir(pos.x,pos.z,0.8),5);
}
```
Need slot on top. Good.
Place screws at bridge corners. 10.

Need click. Group with box and spring. Use `BoxGeometry`. Name click. Add.

Need crown. Group at (20,0.2,0). Cylinder axis x:
```
const crownBody = new THREE.Mesh(new THREE.CylinderGeometry(1.5,1.5,1.8,32), steelMat); crownBody.rotation.z=Math.PI/2; crownBody.name='crown_body'; group.add(crownBody);
for i 0..15: small box at angle around x axis? Crown axis x, ridges around circumference in y-z plane. Position (0, cos*1.55, sin*1.55), box (1.9,0.12,0.12) maybe oriented? Add.
```
Group position (20,0.2,0). Register dir (1,0.3,0), distance 10.
Stem: cylinder axis x length 7.5 at x=16.25, y=0.2. Name stem. Register.
Setting lever: box at (13.5,0.8,0). Name setting_lever. Register.

Need ratchet wheel. Already.

Need main plate maybe add a raised rim? Could add `main_plate_rim` torus? Not required. Maybe add `plate_rim` as separate mesh. More detail. Use TorusGeometry(18.3,0.25) rotated horizontal at y=0.05. Name main_plate_rim. Add. But parts at least. Good.

Need bridges. Function `createBridge(name, shape, y, thickness, holes?)`:
```
const geo = new THREE.ExtrudeGeometry(shape,{depth:thickness,bevelEnabled:true,bevelThickness:0.05,bevelSize:0.05,bevelSegments:2,curveSegments:12});
geo.rotateX(-Math.PI/2); geo.translate(0,-thickness/2,0);
const mesh = new THREE.Mesh(geo, bridgeMat); mesh.name=name; mesh.position.y=y; registerPart(mesh,new Vector3(0,y,0)? Wait geometry already in world x,z coordinates. If shape coordinates are world x,z, mesh position should be (0,y,0), not base at shape center. For explode, base position (0,y,0) and dir? But part geometry is offset in x,z. If we move mesh position, it moves from origin. That's okay. But base position is (0,y,0), explode dir maybe (0,1,0) for all bridges? "along its own direction" maybe up. But if geometry offset, moving up is fine. For radial, need base at shape center. Simpler create bridge mesh with geometry centered at origin? Our shape uses world coords. Mesh position (0,y,0). Register base (0,y,0), dir (0,1,0), distance 6. It moves up. Good. But labels target? no.
```
Need holes in shape already. Good.
For balance cock, shape world coords. Mesh position y. Register base (0,y,0) dir (0,1,0). But explode all bridges up, okay. "every part moved away from centre along its own direction" up is away. Fine.
Need bridge names: barrel_bridge, train_bridge, escape_bridge, pallet_bridge, balance_cock. Add. Balance cock is a bridge. Good.
Need maybe `main_plate` and bridges.

Need engraving plane. Position on barrel bridge top. Barrel bridge y=1.95 thickness .35 top ~2.125. Plane at y=2.14, x=0,z=5.2. PlaneGeometry(7,1.75) rotateX(-PI/2). But plane default XY; rotateX(-90) -> XZ. Position. Name engraving_text. Material. Register base (0,2.14,5.2), dir (0,1,0), distance 6. Add to parts. It will be above bridge. Good.
Need if bridge shape has hole at barrel, text might overlay hole. Place text at z=6.2 maybe. Barrel bridge center z=5.2 depth 4.2 from 3.1 to 7.3. Hole at 4.2 r=1.1. Text at z=6.2 width 7, might overlap hole. Use smaller width 5.5, z=6.4. Fine. Text "UNITAS 6497" etc. Good.

Need labels. Create after parts. `const labels: {sprite:THREE.Sprite; target:THREE.Object3D; base:THREE.Vector3}[] = [];`
Function `addLabel(text, target, pos)`:
```
const s=makeLabelSprite(text); s.position.copy(pos); s.userData.basePosition=pos.clone(); scene.add(s); labels.push({sprite:s,target,base:pos.clone()});
```
Need target part. For main plate target mainPlate. For barrel target barrelGroup. etc.
Positions: y=3.2 maybe. Use x,z of part plus offset. For central, y=3.5. Labels may overlap. Use small.
- barrel label at (0,3.6,6.8)
- center at (0,3.6,0.8)? maybe.
- third at (3.5,3.4,-4.1)
- fourth at (0,3.4,-9.5)
- escape at (-5.5,3.4,-5.8)
- pallet at (-7.5,3.2,-7.0)
- balance at (-9,3.4,-11.5)
- crown at (20,2.8,0)
- ratchet at (2.8,3.2,4.2)
Need labels not too many. Good.

Need `updateTransforms` uses rotators. For hairspring, need base scale. `hairspring.scale.set(breathe,1,breathe)`. But if hairspring group has position, scale around origin of group (balance center). Good.
Need `hairspring.rotation.y = s.balance * 0.12` maybe. But outer end not fixed. Fine.
Need `palletFork.rotation.y = s.pallet` (offset 0). Good.
Need `balanceWheel.rotation.y = s.balance`.
Need `escapeWheel.rotation.y = s.escape + escapeOffset` etc. Rotators handle.
Need `secondHand.rotation.y = s.second - Math.PI/2` etc. Add rotators with key second offset -π/2. But second hand group at fourth. Good.
Need `minuteHand` key minute offset -π/2. `hourHand` key hour offset -π/2.
Need `cannonPinion` custom: `cannonPinion.rotation.y = s.center + cannonOffset`.
Need `minuteWheel.rotation.y = -s.center*(12/48) + minuteWheelOffset`.
Need `hourWheel.rotation.y = s.hour + hourWheelOffset`.
Need `ratchet` rotator key barrel offset barrelOffset.
Need `barrelGroup` rotator key barrel offset barrelOffset.
Need `centerWheel` etc rotators.
Need `arbor` maybe no.
Need `mainspring` no.
Need `click` no.
Need `crown` no.
Need `hairspring` update.
Need `balance` group.

Need `rotators` array includes wheel groups and pinion groups and hands and ratchet. For each, `obj.rotation.y = s[key] + offset`. But for groups with position at axis, rotation around y. For hands, group position at axis. Good. For ratchet at barrel. Good.
Need if object is mesh with geometry centered and position at axis, rotation works. For wheel group, group position at axis, child gear at y. Good.

Need `state` returns angles. Use `const k = Math.floor(5*t);` For t large, `5*t` maybe. `tau = k/5`. `fourth = 2*Math.PI*tau/60`. `third = -fourth * 10 / 75`. `center = 2*Math.PI*tau/3600`. `barrel = -center * 12 / 72`. `second=fourth`, etc. Return. Note `escape = -k * 2*Math.PI/30`. At each beat half tooth: 15 teeth, full tooth 24°, half 12° = 2π/30. Good.
Need `pallet = 0.2 * (k % 2 === 0 ? 1 : -1)`. For negative k? t positive. If t negative, modulo negative. Not needed.
Need `balance = 1.2*Math.PI*Math.sin(2*Math.PI*2.5*t)`.
Need angles not wrapped. Good.

Need `step(dt)` maybe if dt large, t increases. `state` uses floor. Good.
Need `reset()` sets t=0 and update. Also maybe reset explode? Not specified. No.

Need `explode(f)` sets current? The watch explode applies. The animation uses external `explodeCurrent`. Could store `watch.explodeValue`. Not necessary. But maybe test calls `watch.explode(1)` and expects immediate. Our function applies. Good.
Need if test calls `watch.explode(0.5)`, parts positions. Good.
Need `parts` array accessible. `watch.parts = parts`.

Need `window.__watch` set. Also maybe `window.__watch.state` etc. Good.

Need `window.__ready` after first frame. Good.

Need no external assets. Canvas textures okay. No network.

Need compile strict. Let's be careful with types.

Potential TS issues:
- `THREE.MeshPhysicalMaterial` parameters `transmission`, `thickness`, `ior`, `clearcoat` okay.
- `texture.anisotropy = 8` okay.
- `ctx.roundRect` avoid.
- `new THREE.CatmullRomCurve3(pts)` okay.
- `new THREE.TubeGeometry(curve, 400, 0.018, 4, false)` okay.
- `geometry.rotateX` returns geometry.
- `shape.holes.push(path)` path type `THREE.Path`.
- `new THREE.ExtrudeGeometry(shape, options)` options type `ExtrudeGeometryOptions`. `curveSegments` okay.
- `THREE.MathUtils.clamp`.
- `renderer.setAnimationLoop((time) => { ... })` time type number.
- `document.body.appendChild(button)` okay.
- `window.addEventListener('keydown', (e) => ...)` e KeyboardEvent.
- `button.addEventListener('click', ...)`.
- `const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);` RoomEnvironment extends Scene. Good.
- `scene.environment = envRT.texture;` okay.
- `pmrem.dispose()`.
- `renderer.outputColorSpace` exists.
- `THREE.SRGBColorSpace`.
- `MeshPhysicalMaterial` `envMapIntensity`.
- `SpriteMaterial` `depthTest` property? SpriteMaterial has depthTest. yes.
- `sprite.renderOrder`.
- `THREE.CanvasTexture` colorSpace.
- `texture.wrapS`.
- `geometry.translate`.
- `new THREE.CylinderGeometry` etc.
- `mesh.name`.
- `group.userData = {...}` okay.
- `obj.userData.basePosition` any.
- `parts.push`.
- `labels` type.
- `watch` object methods referencing `watch` before initialization? In object literal, methods close over `watch` const declared. At call time initialized. TypeScript may complain "Block-scoped variable 'watch' used before its declaration"? If object literal method body references `watch`, it's okay? Example `const watch = { reset() { watch.t=0; } };` TS allows? It might error TS2448? Usually no, because function body not executed immediately. But to be safe, define `let watch: Watch;` then assign? Or use `this` with interface. Simpler:
```
interface Watch { t:number; paused:boolean; parts:THREE.Object3D[]; reset():void; step(dt:number):void; state(): {...}; explode(f:number):void; }
const watch: Watch = {
  t:0, paused:false, parts,
  reset() { watch.t=0; updateTransforms(watch.state()); },
...
};
```
TS may still allow. If error, use function declarations and object. I think okay. Alternatively use class:
```
class Watch { t=0; paused=false; parts=parts; reset(){...} ...}
const watch = new Watch();
```
Class methods can reference this. But `state` return type. Use class simpler? Need `parts` property. 
```
class Watch {
  t = 0;
  paused = false;
  parts: THREE.Object3D[];
  constructor(parts: THREE.Object3D[]) { this.parts = parts; }
  reset() { this.t=0; updateTransforms(this.state()); }
  step(dt:number){ this.t += dt; }
  state() { const t=this.t; ... return {...}; }
  explode(f:number){ ... }
}
const watch = new Watch(parts);
```
This is clean. But `updateTransforms` defined later? Function declaration hoisted. `explode` uses parts and labels. `labels` defined before? Need class defined after labels? We can define class after all. `updateTransforms` function declaration can be later. Fine.
Need `state()` return type inferred. Good.
Need `window.__watch = watch`.

Need `updateTransforms` function uses `watch`? It can take state param. Define `function updateTransforms(s: ReturnType<Watch['state']>)`. But `Watch` class declared later? Type can be used before? We can define after class. Or use `any`? Strict no implicit any but explicit any okay. Better define interface `WatchState` and class. 
```
interface WatchState { t:number; balance:number; ... }
class Watch { state(): WatchState { ... } }
function updateTransforms(s: WatchState) { ... }
```
Define interface before. Good.
Need `rotators` defined before update. `hairspring` variable etc. Use `let hairspring: THREE.Mesh;` assigned. Strict property? Variables used before assigned? We can initialize with `new THREE.Mesh()`? Better declare `let hairspring: THREE.Mesh | null = null;` and check. Or create before update. Function update defined after all variables. Fine.

Need `registerPart` uses `parts` and `scene`. Define after scene. Good.

Need `radialDir` function.

Need `createGearGeometry` uses `THREE.Shape`. Good.

Need `makeLabelSprite` uses document. Good.

Need `createSpiralRibbonGeometry` shape. Let's implement carefully.

```
function createSpiralRibbonGeometry(innerR:number, outerR:number, turns:number, width:number, height:number): THREE.ExtrudeGeometry {
  const segments = Math.max(64, Math.floor(turns*80));
  const outer: THREE.Vector2[] = [];
  const inner: THREE.Vector2[] = [];
  for (let i=0;i<=segments;i++){
    const f=i/segments;
    const a=f*turns*Math.PI*2;
    const r=innerR+(outerR-innerR)*f;
    outer.push(new THREE.Vector2(Math.cos(a)*(r+width*0.5), Math.sin(a)*(r+width*0.5)));
    inner.push(new THREE.Vector2(Math.cos(a)*(r-width*0.5), Math.sin(a)*(r-width*0.5)));
  }
  const shape=new THREE.Shape();
  shape.moveTo(outer[0].x, outer[0].y);
  for(let i=1;i<outer.length;i++) shape.lineTo(outer[i].x, outer[i].y);
  for(let i=inner.length-1;i>=0;i--) shape.lineTo(inner[i].x, inner[i].y);
  shape.closePath();
  const geo=new THREE.ExtrudeGeometry(shape,{depth:height,bevelEnabled:false,curveSegments:1});
  geo.rotateX(-Math.PI/2);
  geo.translate(0,-height/2,0);
  return geo;
}
```
But shape is a spiral strip that may self-overlap? Width small, turns 5.5, radial spacing (2.65-0.45)/5.5=0.4, width .12, no overlap. Good. The shape is a long strip; extrude. It will have a seam at start/end. Fine.

Need `createGearGeometry` with holes. For barrel hubRadius 2.85, rootR ~3.535, inner hole 2.85 leaves ring. Good. For wheel hub .22, spokes holes innerR max(.352, root*.28). For center root ~3.935, inner .? 1.1, outer 3.22. Good. Spokes 5. Holes large. For third etc. For pinion hub .07, no spokes.

Need `createEscapeGearGeometry`:
```
function createEscapeGearGeometry(teeth, module, thickness, spokes, hubRadius) {
 const pitchR=...; outerR=...; rootR=...;
 const shape=new THREE.Shape(); const p=2π/teeth;
 for i...
  const a0=c-0.45*p, a1=c+0.05*p, a2=c+0.45*p;
  if i==0 moveTo(root at a0) else lineTo...
  lineTo(outer at a1)
  lineTo(root at a2)
 shape.closePath();
 addHoles...
 ...
}
```
Need for escape wheel 15 teeth, outer radius .75+.055=.805, root .75-.065=.685. Small. Spokes 3, hub .18. Holes maybe. Good.

Need `addGearHoles(shape, teeth, rootR, spokes, hubRadius)` helper to avoid duplicate. But rootR not needed except outer hole. Use.
```
function addGearHoles(shape: THREE.Shape, rootR:number, spokes:number, hubRadius:number) { ... }
```
Need `rootR` for outer hole. Good.

Need `createGearGeometry` call `addGearHoles`.

Need shape orientation for holes. Fine.

Need `createBridge` shape with holes. Use `roundedRectShapeXZ` and `addHole`. For train bridge, holes at third/fourth. But shape coordinates world. Good.

Need `addHole(shape, x,z,r)`:
```
const hole = new THREE.Path();
hole.absarc(x, -z, r, 0, Math.PI*2, true);
shape.holes.push(hole);
```
Need `absarc` signature `(aX, aY, aRadius, aStartAngle, aEndAngle, aClockwise)`. Good.

Need `roundedRectShapeXZ` with quadratic curves. Good.

Need `polygonShapeXZ` maybe not used. Could skip.

Need `createBridgeMesh(name, shape, y, thickness)`:
```
const geo = new THREE.ExtrudeGeometry(shape, {depth:thickness, bevelEnabled:true, bevelThickness:0.045, bevelSize:0.045, bevelSegments:2, curveSegments:12});
geo.rotateX(-Math.PI/2);
geo.translate(0,-thickness/2,0);
const mesh = new THREE.Mesh(geo, bridgeMat);
mesh.name=name;
mesh.position.y=y;
registerPart(mesh, new THREE.Vector3(0,y,0), new THREE.Vector3(0,1,0), 7);
return mesh;
```
But shape coordinates include world x,z; mesh position x=0,z=0. Good. Base position (0,y,0). Explode up. Fine.
Need if bridge shape has holes at world coords. Good.

Need `barrelBridge` shape. Add hole at barrel. `roundedRectShapeXZ(0,5.2,8.5,4.2,1.0); addHole(shape,0,4.2,1.05);` But hole at 4.2, shape from z=3.1 to7.3. Good. Add maybe hole at 0,6.4,0.5? Not necessary.
Train bridge: `roundedRectShapeXZ(0.8,-4.0,2.4,9.0,0.8); addHole(shape, thirdPos.x, thirdPos.z, 0.55); addHole(shape, fourthPos.x, fourthPos.z, 0.55);` It may cover center? shape x from -0.4 to2.0, z -8.5 to0.5. Good.
Escape bridge: `roundedRectShapeXZ(escapePos.x, escapePos.z, 3.0,2.0,0.6); addHole(...0.45);`
Pallet bridge: `roundedRectShapeXZ(palletPos.x,palletPos.z,2.4,1.8,0.5); addHole(...0.35);`
Balance cock: `roundedRectShapeXZ(-11.5,-8,5.5,2.2,0.8); addHole(shape,balancePos.x,balancePos.z,0.65);` Shape from x=-14.25 to -8.75, covers balance center -9? Hole at -9, r .65. Good. It extends to -8.75, just past center. Fine.
Need maybe bridge y: barrel 1.95, train 1.75, escape 1.55, pallet 1.55, balance 1.9. But train bridge at 1.75 may cover fourth wheel y=1.05, okay. Escape bridge 1.55 above escape 1.25. Pallet 1.55 above pallet 1.35. Balance cock 1.9 above hairspring 1.15. Good.
Need screws on bridges at y=2.15 etc. Place:
- screw_1 (3.6,2.15,5.8)
- screw_2 (-3.6,2.15,5.8)
- screw_3 (1.8,1.95,-8.3)
- screw_4 (-0.2,1.95,-8.3)
- screw_5 (-3.8,1.75,-5.0)
- screw_6 (-6.3,1.75,-6.0)
- screw_7 (-13.8,2.1,-8.0)
- screw_8 (-9.0,2.1,-9.0)? maybe on cock.
- screw_9 (0,2.15,7.0)
- screw_10 (2.4,2.15,4.2) near click? 
Need unique.

Need jewels positions. Let's list:
1 barrel top (0,1.55,4.2)
2 barrel bottom (0,-1.25,4.2)
3 center top (0,1.55,0)
4 center bottom (0,-1.25,0)
5 third top (third.x,1.55,third.z)
6 third bottom (third.x,-1.25,third.z)
7 fourth top (0,1.55,-8)
8 fourth bottom (0,-1.25,-8)
9 escape top (escape.x,1.55,escape.z)
10 escape bottom (escape.x,-1.25,escape.z)
11 pallet top (pallet.x,1.55,pallet.z)
12 pallet bottom (pallet.x,-1.25,pallet.z)
13 balance top (balance.x,2.0,balance.z) (on cock)
14 balance bottom (balance.x,-1.25,balance.z)
15 minute wheel top (minutePos.x,2.55,0) maybe
16 hour wheel top (0,2.55,0)
17 center motion? (0,2.55,0) duplicate. Need unique. Could place jewel_17 at stem/setting (13.5,1.0,0). But "at pivots" maybe. Use at ratchet? (0,1.65,4.2) duplicate barrel. Hmm. Add at crown stem pivot (13.5,1.0,0). Fine.
Need jewels 15/16 at motion works. Good.
Need y for top jewels: if bridge top around 2.1, jewel at 2.15. For center top, train bridge at 1.75, jewel at 1.85. But we set 1.55 maybe inside bridge. Better set top jewels y=2.0 for most. But barrel bridge top 2.125, jewel at 2.15. Center train bridge top 1.925, jewel at 1.95. Third same. Fourth same. Escape bridge top 1.725, jewel 1.75. Pallet 1.75. Balance cock top 2.075, jewel 2.1. Motion hour wheel top 2.5, jewel 2.55. Use.
Bottom jewels y=-1.3 below plate bottom -1.2. Visible from below only. Fine.
Need chatons gold.

Need `createJewel` group position. Register. For bottom, radial dir maybe down? Use radialDir with up negative? Our radialDir always up positive. For bottom, maybe dir (x,-0.5,z). Could ignore.

Need `createScrew` positions y. Good.

Need `mainspring_barrel` group userData. Need `center_wheel` etc userData. For pinion groups maybe userData? Not required. But could set.

Need `window.__watch.parts` array includes all top-level parts. Need at least 40. Good.

Need `window.__watch` state method returns object. Good.

Need `window.__watch.explode` applies. Good.

Need `window.__watch.paused` boolean. Good.

Need button. Create:
```
const button = document.createElement('button');
button.textContent = 'Explode (E)';
button.style.cssText = 'position:fixed;right:16px;bottom:16px;z-index:10;padding:10px 14px;border-radius:8px;border:1px solid rgba(255,255,255,.25);background:rgba(20,24,30,.8);color:#fff;font:14px Arial;cursor:pointer;backdrop-filter:blur(6px);';
document.body.appendChild(button);
```
Need body margin. `document.body.style.margin='0'; document.body.style.overflow='hidden'; document.body.style.background='#040507';`
Button click toggles. Key E. Need prevent repeat? `if(e.repeat) return;`.
Need `toggleExplode`:
```
let explodeTarget=0, explodeCurrent=0;
function toggleExplode(){ explodeTarget = explodeTarget > 0.5 ? 0 : 1; button.textContent = explodeTarget ? 'Assemble (E)' : 'Explode (E)'; }
```
In loop animate. Need `watch.explode(explodeCurrent)` only when changed. Initial call `watch.explode(0)`.
Need if user calls watch.explode directly, external animation state not synced. Not critical. Could set `explodeCurrent = f; explodeTarget=f;` inside watch.explode? But class doesn't know. Could add `watch.explode` sets. But button animation calls. If test calls, okay. Maybe in class `explode(f)` just apply. Fine.

Need render loop delta. `let lastTime = performance.now();` `renderer.setAnimationLoop((time)=>{ const dt = Math.min((time-lastTime)/1000, 1/30); lastTime=time; ...})`. If time is 0? okay.
Need if paused, still update transforms? It keeps rendering. We can still call updateTransforms with same state. Fine.
Need explode animation uses dt even paused? yes.
Need `controls.update()`.
Need first frame ready. Good.

Need maybe `renderer.setPixelRatio` on resize. Good.

Need `window.__scene` etc after creation. Good.

Need maybe `window.__watch` before loop. Good.

Need no `console` errors.

Potential issue: `RoomEnvironment` import path with `.js` and types. Good.

Potential issue: `THREE.PMREMGenerator` fromScene with RoomEnvironment may need `renderer` in constructor? no.

Potential issue: `MeshPhysicalMaterial` transmission with `transparent:true` and `opacity` maybe. Fine.

Potential issue: `CanvasTexture` colorSpace for roughness? We only use color maps. Good.

Potential issue: `ctx.createRadialGradient` with negative coords okay.

Potential issue: `ctx.stroke()` after `ctx.fill()` uses path still. okay.

Potential issue: `shape.holes` with hole path orientation. ExtrudeGeometry handles.

Potential issue: `ExtrudeGeometry` with many holes and bevel on bridges. Fine.

Potential issue: `createGearGeometry` with hubRadius 2.85 and spokes 0. The central hole path radius 2.85. Outer root ~3.535. Good.
For barrel ring thickness .16, y=0.45. Bottom cylinder radius 2.85 at y=0.2. Mainspring outer 2.65 inside. Good.

Potential issue: `createGearGeometry` for pinion with teeth 8, module .1, pitch .4, root .335, outer .455. Hub .07. Good. Teeth small but visible.

Potential issue: wheel and pinion meshing distances use pitch radii. Our gear outer radius > pitch, so teeth may overlap if phases off. We set phases. Good.

Potential issue: center wheel radius 4.0 at y=.65, third pinion radius .5 at y=.65, distance 4.5. Good. Third wheel radius 3.75 at y=.85, fourth pinion .5 at y=.85, distance 4.25. Fourth wheel radius 4.0 at y=1.05, escape pinion .4 at y=1.05, distance 4.4. Barrel radius 3.6 at y=.45, center pinion .6 at y=.45, distance 4.2. Good.
Need escape wheel radius .75 at y=1.25. Pallet fork near. Good.

Potential issue: balance at (-9,-8), radius 5.0, extends to x=-14, z=-13, within plate radius 18.5? Farthest point distance from origin sqrt(14^2+13^2)=19.1 >18.5. Slight outside. Use balance at (-8.5,-7.5), radius 4.8. Farthest sqrt(13.3^2+12.3^2)=18.1. Good. Let's set balancePos = (-8.5,0,-7.5), balance radius 4.8. Pallet at (-6.2,-6.6). Escape at (-3.81,-5.8). Distance escape-pallet ~2.5. Good. Hairspring outer 3.0. Balance cock center -11.0? Shape from -13.75 to -8.25. Good. Use balancePos (-8.5,-7.5). Balance radius 4.8. Farthest 18.1. Good. Update labels.
Need balance wheel torus radius 4.8, tube .3. Screws at radius 4.8. Good.

Potential issue: fourth at (0,-8), second hand length 5.5 extends to z=-13.5, within plate? 13.5 <18.5. Good.

Potential issue: crown at x=20, outside plate radius 18.5. Stem from 13 to 20.5. Good.

Need main plate radius 18.5. Crown outside.

Need camera frame includes crown x=20 and balance z=-13.5. FOV 40 at distance 60 vertical 43, horizontal depends aspect. Good.

Need labels maybe outside. Fine.

Need `window.__watch.state` exact. Good.

Let's write code. Need be careful with function order and variable declarations. We'll define helpers before use. Use function declarations hoisted.

Structure:
1 imports
2 DOM/renderer/scene/camera/controls/lights/environment
3 materials/textures
4 constants/positions
5 helper geometry functions
6 parts array, rotators, labels
7 registerPart, radialDir
8 build main plate, barrel, etc.
9 build wheels, escapement, balance, motion works, hands, bridges, screws, jewels, crown, labels.
10 watch class, updateTransforms, explode, loop, resize, button.

Need `updateTransforms` uses variables like `barrelGroup`, `centerWheel`, etc. Define `let` variables before. We can declare:
```
let barrelGroup: THREE.Group;
let centerWheel: THREE.Group;
...
```
Then assign. Strict property initialization? `let` variables used before assigned in function? TS may complain "Variable 'barrelGroup' is used before being assigned" if strictProperty? For local variables, TS does definite assignment analysis. If function updateTransforms defined before assignment but called after, TS may still complain? It might not because function body not analyzed? It may. To avoid, initialize with `new THREE.Group()`? Or use `const` assignments and define update after. We can build all parts first, then define updateTransforms after, so variables are assigned. Function declaration can be after. But `watch` class reset calls updateTransforms; class defined after update. Good. So build all, then define updateTransforms, then class. Need rotators array filled. Good.
But `registerPart` needs parts array defined before build. Good.
Need `hairspring` variable assigned. Define `const hairspring = ...` at build. Then update function after can access. Good.
Need `palletFork` const. Good.
Need `balanceWheel` const. Good.
Need `cannonPinion`, `minuteWheel`, `hourWheel`. Good.
Need `ratchetWheel`. Good.
Need `barrelGroup`. Good.

Need `rotators` array type. Define before build.
Need `parts` array. Define before.
Need `labels` array. Define before.

Need `registerPart` function uses `parts`. Good.

Need `radialDir` function.

Need `createGearGeometry` etc before build. Good.

Need `makeLabelSprite` before labels. Good.

Need `watch` class after update. It uses `labels` and `parts`. Good.
Need `updateTransforms` uses `watch`? No, takes state. Good.
Need `hairspring.scale` etc. Good.

Need `explode` class uses `parts` and `labels`. Good.

Need `state` interface. Define before class.

Need `window.__watch` after class. Good.

Need `renderer.setAnimationLoop` after class. Good.

Need `button` creation maybe before loop. Good.

Let's write code carefully.

Detailed code:

```
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const container = document.body;
container.style.margin = '0'; ...
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x040507);
const camera = new THREE.PerspectiveCamera(40, window.innerWidth/window.innerHeight, 0.1, 300);
camera.position.set(0, 38, -46);
const renderer = new THREE.WebGLRenderer({antialias:true, powerPreference:'high-performance'});
...
document.body.appendChild(renderer.domElement);
const controls = new OrbitControls(camera, renderer.domElement);
...
```
Need append canvas before button? Button after. Fine.

Lights:
```
const key = new THREE.DirectionalLight(0xfff2e0, 3.2);
key.position.set(18, 36, -22);
key.castShadow = true;
key.shadow.mapSize.set(2048,2048);
key.shadow.camera.left=-26; ...
key.shadow.bias=-0.0005;
scene.add(key);
...
```
Need `key.shadow.camera` is OrthographicCamera. Set. `key.shadow.normalBias=0.02`.
Fill `DirectionalLight(0xbfd4ff, 1.2)` at (-25,18,15). Rim `DirectionalLight(0xffffff,2.2)` at (0,18,30). Hemisphere `new THREE.HemisphereLight(0x8899bb,0x080808,0.35)`.
Maybe add `scene.add(new THREE.AmbientLight(0xffffff,0.08))`.

Environment:
```
const pmrem = new THREE.PMREMGenerator(renderer);
pmrem.compileEquirectangularShader(); // not needed
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
scene.environment = envRT.texture;
pmrem.dispose();
```
Need `RoomEnvironment` maybe has `dispose`? no.

Materials. Use `const perlageTex = makePerlageTexture();` function declaration later hoisted. Good.

Need `makePerlageTexture` uses `THREE.CanvasTexture` and `THREE.SRGBColorSpace`. Good.

Let's define materials:
```
const steelMat = new THREE.MeshPhysicalMaterial({color:0xd7dde4, metalness:1.0, roughness:0.24, clearcoat:0.35, clearcoatRoughness:0.18, envMapIntensity:1.25});
const polishedSteelMat = new THREE.MeshPhysicalMaterial({color:0xe8edf2, metalness:1.0, roughness:0.12, clearcoat:0.6, clearcoatRoughness:0.08, envMapIntensity:1.5});
const brassMat = new THREE.MeshPhysicalMaterial({color:0xc79a4b, metalness:1.0, roughness:0.28, clearcoat:0.25, clearcoatRoughness:0.2, envMapIntensity:1.2});
const goldMat = new THREE.MeshPhysicalMaterial({color:0xe0b45a, metalness:1.0, roughness:0.18, clearcoat:0.5, clearcoatRoughness:0.1, envMapIntensity:1.4});
const bluedMat = new THREE.MeshPhysicalMaterial({color:0x1b3f8f, metalness:1.0, roughness:0.16, clearcoat:0.9, clearcoatRoughness:0.08, envMapIntensity:1.4});
const springSteelMat = new THREE.MeshPhysicalMaterial({color:0x9aa7b8, metalness:1.0, roughness:0.22, clearcoat:0.3, clearcoatRoughness:0.15, envMapIntensity:1.3});
const rubyMat = new THREE.MeshPhysicalMaterial({color:0x9e1024, metalness:0.0, roughness:0.06, transmission:0.55, thickness:0.35, ior:1.76, clearcoat:1.0, clearcoatRoughness:0.04, transparent:true, opacity:0.96, envMapIntensity:1.6});
const blackMat = new THREE.MeshPhysicalMaterial({color:0x050505, metalness:0.2, roughness:0.5});
const plateMat = new THREE.MeshPhysicalMaterial({map:perlageTex, color:0xffffff, metalness:0.95, roughness:0.36, clearcoat:0.2, clearcoatRoughness:0.35, envMapIntensity:1.1});
const bridgeMat = new THREE.MeshPhysicalMaterial({map:genevaTex, color:0xffffff, metalness:1.0, roughness:0.24, clearcoat:0.45, clearcoatRoughness:0.16, envMapIntensity:1.3});
```
Need `transmission` with `transparent` maybe. Good.

Need `mainPlate` etc.

Let's write helper functions before build. Need `addGearHoles` uses `THREE.Path`. Good.

Potential issue: `shape.holes.push(hole)` expects `THREE.Path`. `new THREE.Path()` okay.

Need `roundedRectShapeXZ` uses `THREE.Shape`. Good.

Need `createBridgeMesh` uses `bridgeMat` defined. Good.

Need `createGearGeometry` uses `THREE.ExtrudeGeometry`. Good.

Need `createSpiralRibbonGeometry` uses `THREE.ExtrudeGeometry`. Good.

Need `makeLabelSprite` uses `THREE.SpriteMaterial`. Good.

Need `makeEngravingTexture` maybe.

Let's write code in final. Need ensure no syntax errors. We'll mentally compile.

Let's draft code fully.

Potential issue: `const key = new THREE.DirectionalLight` variable name `key` might conflict with `AngleKey`? no. But later `for (const [key, value] of ...)`? Avoid. Use `keyLight`.

Potential issue: `const parts: THREE.Object3D[] = [];` and class property `parts`. Fine.

Potential issue: `registerPart` sets `obj.name` if empty. We always set. It also sets position. For groups with children, okay. For meshes with geometry already world coords (bridges), base position (0,y,0). Good.

Potential issue: `registerPart` for `mainPlate` sets position y=-0.6. Geometry cylinder centered. Good.

Potential issue: `registerPart` for `barrelGroup` sets position (0,0,4.2). Children y. Good.

Potential issue: `registerPart` for `mainspring` sets position (0,0.55,4.2). Geometry centered. Good.

Potential issue: `registerPart` for `arbor` sets position (0,0.9,4.2). Cylinder centered. Good.

Potential issue: `registerPart` for `ratchetWheel` sets position (0,1.45,4.2). Geometry centered. Good.

Potential issue: `createWheel` group position set (pos.x,0,pos.z). Child gear y. Pinion group position same. Arbor mesh position (pos.x,0.9,pos.z) and register base same. Good.
Need `rotators.push` for wheel group and pinion group. For wheel group, key. For pinion group, same key. Offsets. Good.
Need `wg.userData` set before register? register doesn't overwrite. Good.
Need pinion group userData maybe. Not required.

Potential issue: `createWheel` uses `escape` boolean. For escape, `spokes=3`. Good.

Potential issue: `barrelGroup` rotator. Add after creation:
```
rotators.push({obj: barrelGroup, key:'barrel', offset: barrelOffset});
```
Need `barrelOffset` computed before. Good.
Need `ratchetWheel` rotator. Add.

Potential issue: `centerWheel` etc variables assigned from createWheel return? Make createWheel return `{wheel: wg, pinion: pg}`. Then assign.
```
const center = createWheel(...); const centerWheel=center.wheel; ...
```
Need names. Good.

Potential issue: `createWheel` adds arbor and registers. It returns. Good.

Potential issue: `palletFork` group. Add rotator. Good.
Potential issue: `balanceWheel` group. Add rotator. Good.
Potential issue: `hairspring` not rotator. Update manually.
Potential issue: `cannonPinion` group. Add no rotator, update manually.
Potential issue: `minuteWheel` group. Update manually.
Potential issue: `hourWheel` group. Update manually.
Potential issue: hands. Add rotators with keys. Good.

Need `secondHand` at fourth. `createHand` returns group. Add rotator key second offset -π/2. But second hand group position at fourth. Good.
Need `minuteHand` at center. `hourHand` at center. Good.

Need `createHand` geometry with tail. For second hand, tail maybe 1.2. Add counterweight cylinder. Good.

Need `createHand`:
```
function createHand(name:string, pos:THREE.Vector3, y:number, length:number, width:number, tail:number, mat:THREE.Material) {
 const shape=new THREE.Shape();
 shape.moveTo(-tail, -width*0.5);
 shape.lineTo(length*0.72, -width*0.5);
 shape.lineTo(length, 0);
 shape.lineTo(length*0.72, width*0.5);
 shape.lineTo(-tail, width*0.5);
 shape.closePath();
 const geo=new THREE.ExtrudeGeometry(shape,{depth:0.06,bevelEnabled:true,bevelSize:0.015,bevelThickness:0.015,bevelSegments:1});
 geo.rotateX(-Math.PI/2); geo.translate(0,-0.03,0);
 const g=new THREE.Group(); g.name=name;
 const blade=new THREE.Mesh(geo,mat); blade.name=name+'_blade'; g.add(blade);
 if (tail>0.2) { const cw=new THREE.Mesh(new THREE.CylinderGeometry(width*0.9,width*0.9,0.08,16),mat); cw.name=name+'_counterweight'; cw.position.set(-tail,0,0); g.add(cw); }
 g.position.set(pos.x,y,pos.z);
 registerPart(g,new THREE.Vector3(pos.x,y,pos.z),new THREE.Vector3(0,1,0),9);
 return g;
}
```
Need counterweight cylinder axis y, at x=-tail. Good.

Need `createJewel` group. Good.

Need `createScrew`. Good.

Need `createCrown`. Could inline.

Need `createClick`. Inline.

Need `createSettingLever`. Inline.

Need `createRatchet`. Already.

Need `createBalance`. Inline.

Need `createPallet`. Inline.

Need `createMotionWorks`. Inline.

Need `createBridges`. Inline.

Need `createLabels`. After.

Let's write actual code now in final. But before final, let's think about strict compile issues.

- `const perlageTex = makePerlageTexture();` function declaration later. Function declarations hoisted. Good.
- `const genevaTex = makeGenevaTexture();`
- `const engravingTex = makeEngravingTexture();` maybe.
- `makeLabelSprite` uses `document.createElement`. Good.

- `const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);` `RoomEnvironment` type maybe constructor expects `renderer?: WebGLRenderer`? If it requires, TS error. Let's check three r160 RoomEnvironment: `constructor()` no args. Good.
- `pmrem.compileEquirectangularShader()` not needed.

- `renderer.setAnimationLoop((time) => { ... });` `time` implicit any? The callback type is `XRFrameRequestCallback | null`? Actually `setAnimationLoop(callback: XRFrameRequestCallback | null)` where callback `(time: number, frame?: XRFrame) => void`. Type inferred. Good.

- `const dt = Math.min((time - lastTime) / 1000, 1 / 30);` time number. Good.

- `button.style.cssText` okay.

- `window.addEventListener('keydown', (event) => { ... });` event inferred KeyboardEvent. Good.

- `const watch = new Watch(parts);` class defined before. Good.

- `window.__watch = watch;` any.

- `window.__ready` any.

- `const labels: LabelEntry[] = [];` interface. Good.

- `interface LabelEntry { sprite: THREE.Sprite; target: THREE.Object3D; base: THREE.Vector3; }`

- `class Watch` uses `labels` and `parts` from outer. Good.
- `explode(f: number)` uses `THREE.MathUtils.clamp`. Good.
- `state(): WatchState` returns object. Good.
- `reset()` calls `updateTransforms(this.state())`. `updateTransforms` function declaration later? Class defined after update? We'll define update before class. Good.

- `updateTransforms` uses `rotators` and variables. All assigned before function definition? We'll build all, then define update. Good.
- `rotators` array of `Rotator`. Good.
- `AngleKey` type includes all keys. Good.
- `s[key]` where key AngleKey. WatchState has all. Good.
- `obj.rotation.y = s[key] + offset;` okay.

- `hairspring.scale.set(breathe, 1, breathe);` hairspring is Mesh. Good.
- `hairspring.rotation.y = s.balance * 0.12;` okay.

- `cannonPinion.rotation.y = s.center + cannonOffset;` cannonOffset const. Good.
- `minuteWheel.rotation.y = -s.center * (12/48) + minuteWheelOffset;` good.
- `hourWheel.rotation.y = s.hour + hourWheelOffset;` good.

- `barrelGroup` etc const. Good.

- `mainspring` maybe not used in update. Fine.

- `palletFork` const. Good.

- `balanceWheel` const. Good.

- `secondHand` etc const. Good.

- `ratchetWheel` const. Good.

Need `barrelOffset` computed before barrelGroup creation. We'll compute positions and offsets before build. Good.

Need `centerWheelOffset` etc. Compute after positions. Good.

Need `minuteWheelOffset` etc. Compute after motion positions. Good.

Need `cannonOffset` maybe 0. `minuteWheelOffset = gapOffset(centerPos, minutePos, 48)`? Wait minute wheel is driven by cannon pinion. Driver cannon at center, driven minute at minutePos. Gap offset for driven = `-(phi(center,minute)+π) - π/48`. `phi=0`, so `-π - π/48`. Good. `hourWheelOffset = gapOffset(minutePos, centerPos, 45)`? Driver minute pinion at minutePos, driven hour at center. `phi(minute,center)=π`. Gap offset = `-(π+π)-π/45 = -2π - π/45`. Mod. Good.
Need `cannonOffset = toothOffset(centerPos, minutePos)` = 0. Good.
Need minute wheel group rotation = -center/4 + minuteWheelOffset. Hour = hour + hourWheelOffset. Good.
Need minute wheel pinion same group. Good.

Need `gapOffset` function uses `Math.atan2(b.z-a.z, b.x-a.x)`. Good.

Need `toothOffset` uses `-phi`. Good.

Need `barrelOffset = toothOffset(barrelPos, centerPos)` = -(-π/2)=π/2. Good.
Need `centerPinionOffset = gapOffset(barrelPos, centerPos, 12)`.
Need `centerWheelOffset = toothOffset(centerPos, thirdPos)`.
Need `thirdPinionOffset = gapOffset(centerPos, thirdPos, 10)`.
Need `thirdWheelOffset = toothOffset(thirdPos, fourthPos)`.
Need `fourthPinionOffset = gapOffset(thirdPos, fourthPos, 10)`.
Need `fourthWheelOffset = toothOffset(fourthPos, escapePos)`.
Need `escapePinionOffset = gapOffset(fourthPos, escapePos, 8)`.
Need `escapeWheelOffset = 0`.
Need `ratchetOffset = barrelOffset` maybe. Ratchet wheel on barrel arbor, but ratchet teeth not meshing. Fine.

Need `barrelGroup` userData. Good.

Need `createWheel` for center uses wheelOffset centerWheelOffset, pinionOffset centerPinionOffset. For third etc. For escape wheel offset 0. Good.

Need `escapeWheel` group name `escape_wheel`, pinion `escape_pinion`. Good.

Need `centerWheel` group name `center_wheel`, pinion `center_pinion`. Good.

Need `thirdWheel` etc.

Need `barrelGroup` name `mainspring_barrel`. Good.

Need `mainspring` name. Good.

Need `arbor` name. Good.

Need `pallet_fork` name. Good.

Need `balance_wheel` name. Good.

Need `hairspring` name. Good.

Need `balance_cock` name. Good.

Need `stud` name. Good.

Need `crown` group name. Good.

Need `stem` name. Good.

Need `setting_lever` name. Good.

Need `click` name. Good.

Need `ratchet_wheel` name. Good.

Need `cannon_pinion` name. Good.

Need `hour_wheel` name. Good.

Need `minute_wheel` name. Good.

Need `jewel_1`...`jewel_17`. Good.

Need `main_plate` name. Good.

Need bridges names. Good.

Need screws names. Good.

Need `engraving_text` name. Good.

Need `main_plate_rim` maybe. Good.

Need labels names? Sprite names maybe `label_barrel`. Not required.

Need `window.__watch.parts` includes all. Good.

Potential issue: `registerPart` sets `obj.position.copy(base)`. For groups with children and group position already set, okay. For meshes with geometry world coords (bridges), base (0,y,0). Good. For `engraving_text` plane geometry centered, position (0,2.14,6.4), base same. Good.

Potential issue: `mainPlate` cylinder geometry radius 18.5 height 1.2, position y=-0.6. Good.

Potential issue: `main_plate_rim` torus at y=0.05, radius 18.3, tube .25. Torus default in XY, rotateX(PI/2) to horizontal. Position y=0.05. Register base. Good.

Potential issue: `barrelGroup` bottom cylinder at y=0.2, ring at 0.45. Mainspring at 0.55. Arbor at 0.9. Ratchet at 1.45. Barrel bridge at 1.95. Good.

Potential issue: `centerWheel` at y=.65, `thirdPinion` at .65. `centerPinion` at .45. Barrel ring at .45. Good.

Potential issue: `thirdWheel` at .85, `fourthPinion` at .85. `fourthWheel` at 1.05, `escapePinion` at 1.05. `escapeWheel` at 1.25. Good.

Potential issue: `palletFork` at y=1.35. Escape wheel at 1.25. Good.

Potential issue: `balanceWheel` at y=.7. Hairspring at 1.15. Balance cock at 1.9. Good.

Potential issue: `motion works` at y=2.15/2.35. Hands at 2.75/2.55/3.0. Good. But hour wheel at 2.35, minute hand at 2.75, hour hand at 2.55. Minute hand above hour. Good. Second hand at fourth y=3.0. Good.

Need `minuteHand` length 8.0, `hourHand` 5.8, `secondHand` 5.5. At center/fourth. Good.

Need `cannonPinion` at y=2.15, height .25. Minute wheel at y=2.15. Hour wheel at 2.35. Minute pinion at 2.35. Good.

Need `hourWheel` central hole .55, cannon radius .48. Good.

Need `minuteWheel` group at (2.4,0), wheel radius 1.92. It may overlap center wheel below? Different y. Good.

Need `hourWheel` radius 1.8, at center. It may cover center wheel below. Fine.

Need `engraving_text` on barrel bridge. Barrel bridge at y=1.95 thickness .35 top 2.125. Plane y=2.14. Good. Position z=6.4. Barrel bridge shape z 3.1..7.3. Text width 5.5 from x=-2.75..2.75, z around 6.4 height 1.4 -> z 5.7..7.1. Hole at z=4.2 r=1.05, no overlap. Good.

Need `barrelBridge` hole at barrel r=1.05. Ratchet wheel radius 2.0 at y=1.45 below bridge. Hole shows center. Good.

Need `trainBridge` at y=1.75, holes at third/fourth. It may cover center wheel? Shape x -0.4..2.0, z -8.5..0.5. Center at 0,0, so covers center partially. Hole? no. Could obscure center wheel. But camera sees. Maybe okay. Could add hole at center r=0.8? But center wheel below. Add hole at center? Then bridge has hole. But center wheel at y=.65, bridge 1.75. Hole shows. Add `addHole(shape, 0, 0, 0.9)`? But shape x range includes 0, z 0.5. Hole at 0,0 r .9. Good. But then bridge is more skeletonized. Do it. However center wheel radius 4.0, hole only .9, still covers. Fine.
Need `trainBridge` shape maybe too narrow. Good.

Need `escapeBridge` at y=1.55, hole at escape. Good.
Need `palletBridge` at y=1.55, hole at pallet. Good.
Need `balanceCock` at y=1.9, hole at balance. Good.

Need screws positions. Ensure not floating. Fine.

Need jewels top y. For center top y=1.95 (train bridge top 1.925). Good. Third/fourth same. Escape y=1.75. Pallet 1.75. Barrel 2.15. Balance 2.1. Motion 2.55. Good.
Bottom y=-1.3.

Need `createJewel` chaton cylinder height .12, stone .16. Group position. Good.

Need `createScrew` head at y=0, shaft below. Group position y. Good. Slot at y=.09. Good.

Need `click` group. Use box at y=0. Maybe position (2.8,1.55,4.2). Add a small cylinder pivot. Good.

Need `setting_lever` box at (13.5,0.8,0). Good.

Need `crown` group at (20,0.2,0). Crown body cylinder axis x. Ridges. Good. Stem cylinder axis x at (16.25,0.2,0) length 7.5. Good.

Need `mainspring` geometry. Good.

Need `hairspring` TubeGeometry. Need `curve` points. Good.

Need `stud` position. Compute:
```
const studAngle = 0.6;
const studPos = new THREE.Vector3(balancePos.x + Math.cos(studAngle)*3.0, 1.15, balancePos.z + Math.sin(studAngle)*3.0);
```
Add box. Register. Good.

Need `balanceWheel` screws. For i 0..7, angle = i/8*2π. Position (cos*4.8, 0.7, sin*4.8) relative to group? Group at balancePos, child positions relative. Add cylinder at (cos*4.8, 0.7, sin*4.8). But group position y=0. Child y=0.7. Good. Cylinder default y, height .5. It will stand vertical on rim. Fine.
Need `balance_rim` torus at y=0.7. Torus radius 4.8, tube .3. RotateX(PI/2). Good.
Need `balance_staff` cylinder at y=0.7 height 1.4. Good.

Need `palletFork` group at palletPos. Body box at y=1.35. Add two arms boxes rotated? Use boxes at x ±0.8, z ±0.2. Pallet stones red small boxes at ends. Add central pivot cylinder. Group rotation y. Good.

Need `ratchetWheel` gear at y=1.45. Add click. Good.

Need `barrelGroup` ring gear with 72 teeth. Good.

Need `mainspring_barrel` userData. Good.

Need `centerWheel` userData. Good.

Need `window.__watch.parts` array includes `main_plate_rim`? yes.

Need `scene.add` for floor and labels. `registerPart` adds parts to scene. Floor added separately. Labels added separately. Good.

Need `scene.traverse` after all build to set shadows. But labels sprites not meshes. Floor mesh cast? We can set floor receive only. Traverse sets cast true for floor too, maybe okay but floor casting shadow onto itself? Directional shadow. Could set floor.castShadow=false after. Do:
```
scene.traverse((obj)=>{ if ((obj as THREE.Mesh).isMesh) { obj.castShadow=true; obj.receiveShadow=true; }});
floor.castShadow=false;
```
Need `floor` variable. Good.

Need `renderer.shadowMap.enabled=true`. Good.

Need `renderer.setAnimationLoop` after `scene.traverse`. Good.

Need `watch.explode(0)` initial. Call after class. Good.

Need `updateTransforms(watch.state())` initial. Good.

Need `lastTime` set before loop. Good.

Need `firstFrame` true. Good.

Need `window.__ready` set after first render. Good.

Need `window.__scene` etc set before loop. Good.

Need maybe `window.__watch` set before loop. Good.

Need `button` event. Good.

Potential issue: `document.body.appendChild(renderer.domElement);` canvas style? Set `renderer.domElement.style.display='block';` maybe. Good.

Potential issue: `renderer.setSize(window.innerWidth, window.innerHeight);` before append. Good.

Potential issue: `window.innerWidth` in strict. Good.

Potential issue: `window.devicePixelRatio` maybe. Good.

Potential issue: `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` Good.

Potential issue: `camera.aspect` on resize. Good.

Potential issue: `controls` target. Good.

Potential issue: `OrbitControls` enableDamping. Good.

Potential issue: `keyLight.shadow.camera` properties. Need `keyLight.shadow.camera.top=26` etc. Good.
Need `keyLight.shadow.camera.near=1; far=100;`. Good.
Need `keyLight.shadow.mapSize.width=2048; height=2048;` or `.set`. Use `.set(2048,2048)`. Good.
Need `keyLight.shadow.bias=-0.0004; normalBias=0.02;`. Good.

Potential issue: `THREE.PCFSoftShadowMap` exists. Good.

Potential issue: `renderer.toneMapping = THREE.ACESFilmicToneMapping;` Good.

Potential issue: `scene.environment` with PMREM. Good.

Potential issue: `MeshPhysicalMaterial` `transmission` with `transparent` and `opacity` maybe. Good.

Potential issue: `CanvasTexture` `colorSpace` property. Good.

Potential issue: `texture.anisotropy = 8` maybe max. Fine.

Potential issue: `ctx.font = 'bold 44px Arial';` no external. Good.

Potential issue: `ctx.fillText` with text. Good.

Potential issue: `ctx.strokeRect` etc. Good.

Potential issue: `makeLabelSprite` uses `ctx.clearRect` and `fillRect`. Good.

Potential issue: `SpriteMaterial` `depthTest` property. Good.

Potential issue: `sprite.scale.set(4.2,1.05,1)`. Good.

Potential issue: `labels.push({sprite, target, base: pos.clone()})`. Good.

Potential issue: `watch.explode` updates labels:
```
for (const l of labels) {
 const base = l.sprite.userData.basePosition as THREE.Vector3;
 const target = l.target;
 const dir = target.userData.explodeDir as THREE.Vector3;
 const dist = target.userData.explodeDistance as number;
 l.sprite.position.copy(base).addScaledVector(dir, ff*dist);
}
```
Need label base stored in userData. In addLabel, set `sprite.userData.basePosition = pos.clone()`. Good.
Need if target has no userData? all parts. Good.

Potential issue: `parts` includes `mainPlate` etc. `target.userData.explodeDir` exists. Good.

Potential issue: `explode` class uses `labels` outer. Good.

Potential issue: `explodeCurrent` animation calls `watch.explode`. Good.

Potential issue: `watch.explode` doesn't update `explodeCurrent`. Fine.

Potential issue: `reset` should set every angle 0. It sets t=0 and update. Pallet .2. Fine.

Potential issue: `step` for large dt. Good.

Potential issue: `state` uses `Math.floor(5*t)`. For t=0.2 exactly, k=1? 5*0.2=1.0, floor 1. At t just below .2, k=0. Beat at .2. Good.
Balance passes 0 at t = n/5? sin(2π*2.5*t)=sin(5π t). At t=0.2, sin(π)=0. Good. k=1. Pallet flips. Good.
Escape at k=1 -> -12°. Good.
Fourth at tau=0.2 -> 2π*0.2/60=0.02094 rad. Good.
Center etc. Good.

Potential issue: `pallet` at t=0 is 0.2. Reset "every angle 0" conflict. Could maybe set pallet initial 0 in reset by setting t=0 and then override? But state returns .2. If test calls reset then state, expects .2 per formula. We'll follow formula.

Potential issue: `barrel` ratio: -center*12/72. Good.
Third: -fourth*10/75. Good.
Fourth: 2π*tau/60. Good.
Escape: -k*2π/30. Good.
Hour: minute/12. Good.

Need maybe `state` returns `t` as number. Good.

Potential issue: `WatchState` interface includes all keys. Good.

Potential issue: `rotators` key type includes `'second'|'minute'|'hour'`. Good.

Potential issue: `s[key]` for key `'pallet'` etc. Good.

Potential issue: `barrelGroup` rotation offset. Good.

Potential issue: `ratchetWheel` rotation offset. Good.

Potential issue: `hairspring` scale uses `breathe` based on t. Good.

Potential issue: `hairspring.rotation.y` maybe. Good.

Potential issue: `palletFork.rotation.y` set by rotator. Good.

Potential issue: `balanceWheel.rotation.y` set by rotator. Good.

Potential issue: `escapeWheel` etc. Good.

Potential issue: `minuteWheel` group contains wheel and pinion. It rotates as group. Good.
Potential issue: `hourWheel` group rotates. Good.
Potential issue: `cannonPinion` group rotates. Good.

Potential issue: `barrelGroup` contains ring and bottom; rotates. Good.

Potential issue: `mainspring` static. Good.

Potential issue: `arbor` static. Good.

Potential issue: `ratchetWheel` rotates with barrel. Good.

Potential issue: `click` static. Good.

Potential issue: `crown` static. Good.

Potential issue: `setting_lever` static. Good.

Potential issue: `stud` static. Good.

Potential issue: `balance_cock` static. Good.

Potential issue: `hairspring` not attached to stud visually? Stud near outer end. Good.

Potential issue: `mainspring` inside barrel visible from top? Barrel ring at y=.45, mainspring at y=.55, bottom at .2. From above, ring and spring visible. Good.

Potential issue: `barrelBridge` at y=1.95 with hole r=1.05, mainspring outer 2.65, hole only 1.05, so bridge covers most of mainspring! That's bad. Need barrel bridge hole larger or bridge not cover barrel. Real barrel bridge covers barrel but has opening? To see mainspring, make hole radius 2.4? But then bridge is ring. Could make barrel bridge a narrow arm at edge, not cover center. Let's adjust barrel bridge shape to a curved arm around top, with large hole at barrel. If hole radius 2.4, bridge ring around barrel, mainspring visible. Shape rounded rect 8.5x4.2, hole at barrel r=2.4. But hole extends beyond shape? Barrel center z=4.2, shape z 3.1..7.3, hole r=2.4 extends z 1.8..6.6, outside shape bottom. That would break. Make shape depth 5.5 centered 5.2 (z 2.45..7.95), hole r=2.2. Still. Or make barrel bridge a narrow strip at z=6.8, not over barrel. Engraving text on it. Let's do barrel bridge as rounded rect centered (0,6.6), w=8.5, d=1.8, r=0.6. It sits above barrel (z 5.7..7.5), not covering center. Add hole at (0,4.2)? no. It won't cover mainspring. But then no bridge over barrel arbor. Ratchet wheel at z=4.2, not covered. Fine. Add a small separate `barrel_bridge_arm` from center to barrel? Could. But requirement bridges plural. We have train, escape, pallet, balance. Barrel bridge can be top strip with engraving. Good. Name `barrel_bridge`. Position y=1.95. Text on it. This is better. But real barrel bridge covers. Fine.
Need engraving text on barrel bridge at z=6.6, width 7.5, height 1.2. Good.
Need screw positions on barrel bridge at x ±3.6, z=6.6. Good.
Need ratchet wheel visible at z=4.2. Good.
Need click at z=4.2. Good.
Let's change barrel bridge shape to `roundedRectShapeXZ(0,6.6,8.5,1.8,0.6)`. No hole. Add maybe two holes for screws? Not needed. Text plane at y=2.14, z=6.6, width 7.2, height 1.1. Good. But text may be too wide. Fine.
Need barrel bridge not cover barrel. Good.
Need `barrelBridge` still a bridge. Good.

Train bridge covers center/third/fourth. Could be okay. Maybe add large holes. Fine.

Need main plate perlage visible around. Good.

Need balance cock covers left half of balance. Fine.

Need `engraving_text` plane width 7.2 height 1.1. Canvas 1024x256 aspect 4:1, plane 7.2x1.8? Use 7.2x1.8. Barrel bridge depth 1.8, fits. Good.

Need `barrelBridge` y=1.95, thickness .35. Text y=2.14. Good.

Need `screw_1` at (3.6,2.15,6.6), `screw_2` (-3.6,2.15,6.6). Good.

Need `barrelBridge` no hole. Good.

Need `trainBridge` maybe covers center. Add hole at center r=1.0. Good.

Need `balanceCock` shape center -11.0? Balance at -8.5. Shape from -13.75 to -8.25, hole at -8.5 r=.65. It covers left part. Good.

Need `palletPos` maybe (-6.2,-6.6). Escape at (-3.81,-5.8). Balance at (-8.5,-7.5). Pallet between. Good.

Need `escapeBridge` at escape. Good.

Need `palletBridge` at pallet. Good.

Need `trainBridge` at x .8, z -4, d 9.0. It covers z -8.5..0.5. Good. Holes at third (1.77,-4.14), fourth (0,-8), center (0,0). Good.

Need `thirdPos` x=1.771, z=-4.137. Good.

Need `fourthPos` (0,-8). Good.

Need `escapePos` (-3.81,-5.8). Good.

Need `balancePos` (-8.5,-7.5). Good.

Need `palletPos` (-6.2,-6.6). Good.

Need `crown` at x=20, z=0. Good.

Need `setting_lever` at x=13.5. Good.

Need `stem` from x=13 to 20.5. Good.

Need `main_plate` radius 18.5. Crown outside. Good.

Need `camera` at (0,38,-46) looking origin. Crown at +x right, balance at -z bottom. Good.

Need labels. For barrel at (0,3.6,7.8) maybe. Center at (0,3.6,0.5). Third at (3.8,3.4,-4.1). Fourth at (0,3.4,-9.8). Escape at (-5.8,3.4,-5.8). Pallet at (-7.8,3.2,-6.8). Balance at (-8.5,3.4,-11.8). Crown at (20,2.8,0). Ratchet at (2.8,3.2,4.2). Good.

Need `makeLabelSprite` scale 4.2x1.05. Labels may be large. Fine.

Need `scene.add` labels. Good.

Need `floor` at y=-2.4. Circle radius 60. Material dark. Add. Good.

Need `scene.fog`? Maybe not. Dark background.

Need `renderer` canvas appended. Good.

Need `window.__renderer` etc. Good.

Let's now write final code. Ensure single ts code block. No extra text. Need code not too long? It will be long ~800 lines. Acceptable. Need be careful.

Let's compose final. 