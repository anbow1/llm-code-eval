We need produce one complete TypeScript file, strict tsc. Must implement extensive. Need think carefully design.

We need create one HTML-less page, renderer canvas body, UI button maybe DOM. Need expose watch.

Need geometry placement distances. Parts array >=40 meshes unique names. Actual at least 40 separate meshes. Need physically realistic.

Need import * as THREE from 'three'; addons OrbitControls, RoomEnvironment, EffectComposer, RenderPass, BokehPass? Could use maybe not necessary but requested welcome. Need be careful imports and strict.

Need code compile strict. Use definite types.

Need create procedural textures via canvas: Geneva stripes, perlage, engraving. Need env map RoomEnvironment via PMREM. Use MeshPhysicalMaterial for metals, ruby transmission. No external assets.

Need simulation exact. Important state uses tau and k. step dt accumulates. state computes. Need step large any dt works. reset t=0 and every angle 0? state formulas at t=0 gives balance 0, pallet .2, escape 0, fourth 0 etc. They say reset sets time t 0 and every angle 0. State returns computed, pallet at 0 is .2 per formula. "and every angle to 0" likely reset state? Contradiction. Could maintain offset? Exact formulas mandated. At t=0 pallet=0.2. They likely mean rotations reset. We'll implement t=0, state computed. Could set angles state; pallet .2. Fine.

Need movement assembly and explode. Need all parts moved along own direction. Each object group or mesh base position; userData basePosition. explode(f) sets positions lerp. "applies view at once (only E and button animate)" Means function explode(f) applies immediately, no animation internally; E/button animate. Use target explode value and animation variable with delta. E toggles. On explode call, for each part userData assembledPosition and explodedOffset direction. But grouped parts. Each part is Object3D array, unique names. Need each part meshes? "Parts (window.__watch.parts: an array of THREE.Object3D, each with a unique non-empty name) - At least 40 separate meshes ... including..." Likely each part is a mesh/group with unique name. We need >40. We'll create objects with meshes children perhaps. For each part group (Object3D) unique name. But at least 40 separate meshes: ensure many named meshes. Could have parts array groups with each named, and actual meshes. They might inspect window.__watch.parts count and names. Need include named listed. Need at least 40. We'll do ~60+ groups/objects. Some groups contain many meshes, but parts array groups. "At least 40 separate meshes, with unique names" perhaps each part should be mesh. We can make groups and meshes named too. But parts array can include groups; each group named. Need 40 separate meshes in scene. We'll create at least 60 Mesh objects. For wheel + pinion on same axis, separate meshes with unique names.

Need geometric layout.

Coordinate: x-z plane, y vertical. Plate horizontal. Center wheel axis likely center at (0,0). Camera above/front. We need layout with axes distances. Given barrel 72, center 80 pinion 12, third 75 pinion 10, fourth 80 pinion 10, escape 15 pinion 8. But ratios required:
(center.teeth / third.pinion)*(third.teeth/fourth.pinion)=60 => 80/10*75/10 = 60 yes.
fourth.teeth/escape.pinion=80/8=10 yes.
barrel.teeth/center.pinion between 4 and 10:72/12=6 -> barrel 6 hours. Good.
Radii module 0.1:
barrel radius 3.6, pinion? barrel own pinion irrelevant. center r4.0 pinion r0.6; third r3.75 p0.5; fourth r4.0 p0.5; escape r0.75 p0.4.
Axis distances:
barrel to center = barrel.radius + center.pinionRadius = 3.6+0.6=4.2
center to third = center.radius + third.pinionRadius = 4.0+0.5=4.5
third to fourth = 3.75+0.5=4.25
fourth to escape = 4.0+0.4=4.4.
Need arrange path without overlaps? Center 0, barrel left? center at (0,0). Barrel at (-4.2, 0) maybe. Third at (0, 4.5)? fourth at maybe (4.25,0) from third? escape at fourth + vector. Need actual movement layout ~37mm diameter (6497 is 16.5 lignes? movement 37.2mm). Axes positions can fit. Let's plan:
center (0,0)
barrel (-4.2, 0) (left)
third (0, 4.5) (up/back)
fourth (4.25, 4.5) (right/back)
escape (8.65, 4.5)? distance from fourth =4.4 to right. But movement radius maybe 18.5, fine. Then balance maybe (8.5, -3)? Need balance around escape? Escapement fork between escape and balance. Balance near bottom right maybe (8.5,-4). But distance not mesh.

Hour/minute motion works above center: cannon pinion concentric center at same x,z, minute wheel offset etc.

Could set z negative/positive. Need camera top front. Let's define:
center at (0,0)
barrel (-4.2, 0)
third (0, 4.5)
fourth (4.25, 4.5)
escape (8.65, 4.5)
balance (8.5, -3.0)
pallet fork between escape and balance around (8.7,0.7)? Need fork axis between escape and balance. In real, pallet fork pivots between escape and balance; let's put (8.7,0.7). Distance maybe.

Need ensure wheel teeth meshes with real extruded shape and correct module. Need spoke crossings. Use Shape with outer teeth; holes for spokes. ExtrudeGeometry. Need orientation: shape in XY extrude z, then rotate -PI/2 around X so lies x-z and thickness along y. But userData radius. Need ensure pitch radius equals module*teeth/2. Shape teeth outer radius? They say radius in userData pitch radii. "distance equals wheel.radius + next.pinionRadius so teeth really mesh." For module 0.1, pitch radius = module*teeth/2. Actual addendum outer maybe pitch + 0.1; dedendum. Teeth shape radius maybe outer radius = pitch + module*0.35? To mesh center distance pitch sum. Need okay. "radius" pitch. Build gear with pitch radius parameter. Teeth profile with root radius pitch - 1.25m? outer pitch + m. Pinion leaves. Need module same per mesh. Mesh dimensions.

Need extrude gear shape:
- Shape with alternating radii for teeth. Need generate points around circumference. For each tooth, 4 points: root start, tip start, tip end, root end perhaps. Number teeth. To get involute-ish simplified. Use angular fractions. Teeth count. Outer radius = pitch + module*0.6 maybe; root = pitch - module*1.0. For 15 teeth radius .75, module .1, okay root .65. For pinion 8 radius .4, root .3. Fine.
- Holes: center bore maybe 0.12, and spokes. For wheel with spokes: cut holes between hub and rim. Need holes in Shape: e.g. 5 or 6 rounded slots. Use Path circles? If holes are circles, crossings remain. To make wheel spokes, holes circular/rounded triangular. Use 5 circular holes at radius 0.55*pitch, radius 0.2*pitch? Need ensure holes inside root. For small escape wheel no spokes? 15-tooth escape wheel often solid with spokes maybe 5. Can do 5 holes if radius enough. For barrel maybe solid with mainspring visible? Barrel drum with teeth around? Need barrel wheel teeth and open? We'll model barrel as toothed ring with spokes plus mainspring inside? The mainspring_barrel named. Could make barrel group with toothed wheel and drum ring. But parts mainspring separately. Simpler: barrel wheel gear with 5 spokes, mainspring spiral inside at center? Mainspring can be separate flat spiral above/below. Barrel arbor center. Mainspring visible if barrel open? The barrel drum can have openings. We can use gear shape with large holes and a transparent? Hmm.

Need 17 jewels at pivots. Named jewel_1..17. Need create red translucent small cylinders at each pivot. Include chatons golden around ruby. Could make jewel as group? Must named jewel_1 etc. Each jewel Mesh with material. Add golden chaton rings as separate named meshes maybe. Need at least 17 jewels.

Main plate and bridges. Use extruded shapes with perlage texture. Could create rounded plate shape circle 18.5 radius, thickness 1.2 at y=-? Need movement top at y maybe 0. Main plate y=-0.6? Wheels at y around 0.0 to 2.5. Bridge at y maybe 3.0. Camera above. Need visible from top; bridges may cover wheels. Need bridges partially cover but not obscure. Could make skeletonized bridges with cutouts, or place bridge y=2.0 and wheels below. Camera perspective sees. Need visible teeth mesh, escapement. Could have main plate at y=-0.8, train wheels y=0.0, balance at y=0.0, bridges at y=1.6 with openings. If bridge covers all, not good. Use bridge shapes with cutouts around wheels and balance. Or bridges as narrow bars connecting pivots, with openings. Need realistic.

Need "balance cock" over balance with stud. Need hairspring attached to stud. Balance wheel with screws. Hairspring thin flat spiral, blued. We can create using TubeGeometry along spiral? "thin flat spiral" use line? Mesh with ribbon geometry maybe. We'll create custom BufferGeometry ribbon in x-z plane at y; spiral Archimedean 4.5 turns from r 0.5 to 2.2, width .03, thickness .012. Or use TubeGeometry radius .015, but flat? Use ribbon. Need rotate with balance? Hairspring breathes with balance, not rigid. Could animate vertices each frame? State balance. We can create hairspring mesh and update geometry? Simpler create spiral and scale/rotate? Requirement breathes. Could animate hairspring by updating vertex positions based on balance angle. But state uses balance. Need state function. For performance, update positions each frame (few hundred). Need also rotate inner end? Could generate with parameter and update. We'll implement hairspring dynamic geometry with vertices for ribbon, update each frame with angle. Need attached to stud at outer end. But if outer fixed, inner rotates. Use spiral angle from inner to outer; add balance angle * (1 - u) maybe. Need update. We'll implement function updateHairspring(angle): for i, u=i/(n-1); theta = turns*2pi*u + angle*(1-u); radius = r0 + (r1-r0)*u; positions. The outer end fixed. Good. Need geometry with two vertices per segment and indices. Use MeshBasic? Use MeshPhysicalMaterial blued steel, side DoubleSide. Need update normals? ComputeVertexNormals each frame perhaps. Fine.

Need labels near each main part. Could use CSS2D? Requires addon CSS2DRenderer, but no external. It adds DOM labels; renderer canvas body. But test may expect canvas. Could use sprites with canvas textures. No external assets. Need labels for main parts. Create canvas texture labels as THREE.Sprite. But sprites always face camera. Add labels group. Labels should move with parts in explode maybe. Could attach to parts? If parts array only meshes, labels extra. Need label near each main part: barrel, center, third, fourth, escape, balance, pallet, crown etc. Use canvas sprite with text. But if labels inside parts group, explode moves. Good. Could create labels as children of part groups but then part meshes count? Fine. Need each part group maybe includes label. But labels are sprites, not meshes. The part name unique.

Need UI button. DOM with button "Explode (E)" and maybe pause. User says key E and button animate. Could also pause button. Need create button append. Use inline styles. No other HTML. Renderer canvas appended. DOM okay.

Need OrbitControls. Need import from 'three/addons/controls/OrbitControls.js'; RoomEnvironment from 'three/addons/environments/RoomEnvironment.js'; EffectComposer etc maybe BokehPass. Need BokehPass import from 'three/addons/postprocessing/BokehPass.js'; EffectComposer, RenderPass. Could use BokehPass with focus/aperture. Need render loop composer.render() instead renderer.render. But requirement after first frame rendered set ready. composer render first. Need handle resizing composer and bokeh. BokehPass has setSize? composer setSize. Need maybe output pass? With EffectComposer, colors? Could use OutputPass from addons. Need import. But BokehPass may require depth texture and renderer. Use EffectComposer with RenderPass and BokehPass. Need maybe no OutputPass? Use OutputPass for tone mapping? Renderer toneMapping set; RenderPass renders into target maybe tone mapping not applied? In newer three, renderer toneMapping applied in materials? OutputPass handles. Could import OutputPass. But BokehPass plus OutputPass. Simpler use renderer.render directly, no DOF. Requirement shallow DOF welcome, not must. But "as realistic as possible". Could use EffectComposer with RenderPass + BokehPass + OutputPass. Need ensure BokehPass API. In three r160+ BokehPass constructor(scene,camera,params). params focus, aperture, maxblur. It uses depth. Need set focus maybe camera distance. We can update focus each frame? Could. But can avoid complexity. Use composer.

Need ensure strict compile. Need know types for RoomEnvironment: new RoomEnvironment() maybe scene. PMREMGenerator.fromScene(environment, 0.04).texture. In recent three, RoomEnvironment constructor? It extends Scene. Fine. Need dispose.

Need use `THREE.MeshPhysicalMaterial` etc.

Need procedural textures:
- CanvasTexture for Geneva stripes: create canvas 1024x1024, fill base brass color, draw diagonal stripes with gradient. Use as map and maybe roughnessMap? Need texture colorSpace = SRGBColorSpace. For metal, map color. Use `texture.wrapS/T=RepeatWrapping`, repeat.
- Perlage: overlapping circles on plate. Canvas 1024, base, draw circles with radial gradients. Use map.
- Engraved text: CanvasTexture with transparent? Could use on a plane slightly above bridge. Text "UNITAS 6497 17 JEWELS SWISS MADE". Use canvas with dark text. Need no external fonts, use sans-serif. Create plane with MeshBasicMaterial transparent. But engraving should look engraved; use bumpMap? Could use canvas as alphaMap with dark color. Use plane at y above bridge. But may be tiny. Use 1024x256. Need no external.
- Slotted screw heads: geometry with cylinder plus slot (box dark) maybe. Heat-blued screws. Use MeshPhysicalMaterial blue metal. Add slot as black box. Need named screws.
- Chatons: gold torus around jewels.
- Jewels: cylinder with transmission 0.6, color red, roughness .1, thickness .2, ior 1.7, clearcoat. Need physically based. MeshPhysicalMaterial transmission may require transparent. Fine.
- Metal materials with envMapIntensity. Use metalness 1, roughness .25. Brass color 0xb08d57, steel 0xbfc5cc, blued 0x1a3a6b, gold 0xd4af37.
- Background dark. Scene background maybe Color(0x050505), fog? no.
- Lights: key DirectionalLight or SpotLight, fill, rim. Soft shadows: renderer.shadowMap.enabled true, type PCFSoftShadowMap. Key castShadow. Need set shadow camera. Use SpotLight? Directional. Add ambient/hemisphere? Studio. Add key spot with penumbra. Use DirectionalLight for crisp. Need shadow map 2048. Set.

Need geometry details.

Let's design data structures and code.

Strict TypeScript:

```
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
```

Potential TS types for addons included? `three` package has types? Since r150? Actually three includes types? The npm package has types? Three.js does not ship TS types? It does now? `three` package includes `types`? As of r160 maybe yes? Hmm, historically @types/three needed. User expects compile with tsc strict; likely environment has @types/three. Addons types in @types/three/examples/jsm. Import paths with .js may resolve. Need use exact. Could avoid addons requiring types? But import OrbitControls etc. They likely have types. Use `three/addons/...` as required. Good.

Need `window as any` okay.

Potential issue `MeshPhysicalMaterial` transmission with `transparent` etc.

Need build helper functions.

Coordinate system: x-z plane, y vertical. Gear Shape in XY then rotateX(-PI/2) maps shape y to z? Let's derive: rotateX(-90): (x,y,0) -> (x, 0, -y)? Rotation X -90: y' = y cos - z sin = 0? z' = y sin + z cos = -y. So shape y becomes -z. Fine. Extrude depth along +z becomes +y? Original extrude z from 0 to depth. RotateX(-90): z' = y sin + z cos = z? Wait rotation around X: y' = y cosθ - z sinθ; z' = y sinθ + z cosθ. θ=-π/2: cos0, sin=-1. y'=0*y - (-1)z = z. z'= -y +0 = -y. So extrude z becomes y (positive). Good. Shape y becomes -z. So gear lies horizontal with thickness upward from 0 to depth. Place y at desired bottom. Fine.

Gear shape creation:
```
function makeGearGeometry(teeth:number, pitchRadius:number, module:number, thickness:number, spokes:number, bore:number): THREE.ExtrudeGeometry {
 const shape = new THREE.Shape();
 const rootR = Math.max(0.05, pitchRadius - module*1.1);
 const tipR = pitchRadius + module*0.9;
 const step = Math.PI*2/teeth;
 for i...
   angles: root start at i*step - step*0.5? 
```
Need shape path. Use 4 points per tooth:
- at angle a0 = i*step - step*0.5? Let's use each tooth centered at i*step.
points:
  root at a - 0.5*step
  tip at a - 0.25*step
  tip at a + 0.25*step
  root at a + 0.5*step
Then next root at next a -0.5 step = same as previous a+0.5? Actually tooth centered at i*step, root boundaries at ±0.5 step. Points root start, tip start (-0.28), tip end (+0.28), root end (+0.5). Next root start at next center -0.5 = current center +0.5, duplicate. Fine. Could use 5 points with root valley. For teeth count 15, okay. Need shape moveTo first then lineTo.
Outer radius maybe pitch + module*0.8; root pitch - module*1.0.
For pinion leaves maybe similar but fewer teeth, thicker. Use module same? Pinion module should mesh with wheel: wheel module m, pinion module same m. Its pitch radius = m*leaves/2. Yes.

Holes:
- central bore radius maybe 0.12.
- if spokes >0 and pitchRadius > 1.0, add holes. Use `THREE.Path` with absarc? Holes can be circles. To create crossings, 5 circular holes at radius 0.55*pitch, hole radius 0.18*pitch? For 80 teeth r4, holes at 2.2 radius 0.8, leaving spokes. Need avoid bore. Add 5 or 6. For escape r0.75 maybe no holes; but escape wheel should have spokes? 15 tooth small, could do 5 holes tiny. But shape hole radius .12. Fine.
- For barrel, maybe large holes to show mainspring. Use 6 holes at radius 2.4, hole radius 0.9; mainspring inside visible.
- For pinions, no holes maybe central bore only. But separate small toothed parts. Use solid with bore.

Extrude settings: depth thickness, bevelEnabled true, bevelThickness 0.02, bevelSize 0.02, bevelSegments 2, curveSegments 12. But bevel on gear teeth may distort. Use bevelEnabled false? Polished bevels on bridges, not gears. Use bevelEnabled true small. For strict, okay. Need geometry center? Extrude from z 0 to depth; after rotate, y 0..depth. We can position y. For wheel mesh at y = baseY, geometry extends upward. Good.

Pinion geometry same.

Need create wheel group? The wheel and pinion separate on same axis, both rotate together. We can create a group `center_wheel` containing wheel mesh and pinion mesh? But requirement pinions separate small toothed parts on same axis. Could make each wheel group with wheel mesh + pinion mesh, but parts array names for pinion too. Need window.__watch.parts includes center_wheel and center_pinion? They ask "their pinions" and unique names. We can have each part group named center_wheel containing wheel mesh and center_pinion? But then pinion is separate mesh but not separate part? They might inspect names. Better create each as separate Object3D group? But rotation needs same angle. We can maintain `rotating` map. Simpler: create each wheel mesh and pinion mesh separately, add to a parent group for the axis? If each part is separate mesh, set rotation.y same. Need positions same. For explode, each moves along own direction; if wheel and pinion separate but same axis, explode may separate them slightly? They want every part moved away. Could group wheel+pinion into one axis group named center_wheel? But then pinion mesh named center_pinion inside. parts array can include group center_wheel and pinion? Hmm.

Let's parse: "Parts (window.__watch.parts: an array of THREE.Object3D, each with a unique non-empty name) - At least 40 separate meshes, with unique names, including: mainspring_barrel, mainspring, arbor, center_wheel, third_wheel, fourth_wheel, escape_wheel, their pinions, pallet_fork, balance_wheel, hairspring, balance_cock, stud, crown, stem, setting_lever, click, ratchet_wheel, cannon_pinion, hour_wheel, minute_wheel, the 17 jewels named jewel_1 ... jewel_17 (at the pivots), the main plate and the bridges, and the screws."

Could make parts array of Object3D each named. At least 40 separate meshes. If each part is a group containing one or more meshes, still parts count. But "separate meshes" means scene has >=40 Mesh. We'll ensure.

For rotation, easiest: each wheel part is a THREE.Group with wheel mesh and pinion mesh as children. Group rotates around y. Pinion mesh is separate. But if explode moves group, both move together, okay. Names: group `center_wheel`; child mesh `center_wheel_gear`; child `center_pinion`. But requirement name "center_pinion" maybe not exact? "their pinions" maybe names like center_pinion. We'll include. For parts array, maybe add group only? But then pinion not in parts. Could add pinion mesh as separate part? It would rotate independently if we set rotation. But if group rotates, child world rotation includes. If also in parts and we set rotation, double. Avoid.

Alternative: no groups for rotating; wheel mesh and pinion mesh are separate top-level parts, each with own base position, and in render set both rotation.y = angle. For explode, both move along same direction maybe. Then parts array includes both. That's straightforward. We need maintain `rotators` array of {object, angleKey}. For each wheel mesh and pinion mesh, set rotation.y = state[angleKey]. For balance, fork, hands. Need groups? For mainspring etc.

Let's do separate meshes for wheel and pinion at same axis, both top-level. Parts array includes them. Wheel at y=0.1, pinion at y=1.1? In real pinion is below/above wheel? Center wheel pinion is below center wheel (toward main plate), wheel above. For visible, place pinion at y=0.15, wheel at y=0.65. But meshing distances in x-z unaffected. Need teeth mesh at different y? If wheel and next pinion at different heights, they won't physically mesh. Real wheels and pinions are at different planes: wheel teeth mesh with next pinion at same height? Actually going train: barrel teeth mesh with center pinion; center wheel teeth mesh with third pinion; etc. Each wheel and its own pinion are on same axis but at different heights: wheel at one level, pinion at another. The next wheel's pinion is at the level of previous wheel. Need set heights so meshing pairs overlap vertically. For visual, we can set all wheel/pinion centered at same y? Then all overlap and mesh. But realistic has different levels. Need simplified but visible. Could set:
- barrel wheel at y=0.4, center pinion at y=0.4 (mesh)
- center wheel at y=0.9, third pinion at y=0.9
- third wheel at y=1.4, fourth pinion at y=1.4
- fourth wheel at y=1.9, escape pinion at y=1.9
But then center pinion at y=0.4, center wheel at y=0.9 same axis. Third pinion at 0.9, third wheel at 1.4. This is realistic staircase. But camera top sees. Need barrel at y=0.4, center pinion at 0.4. Barrel radius 3.6. Center wheel at 0.9. Great. Balance at y maybe 0.6. Escape wheel at 1.9, pallet fork at 1.9, balance at 0.6? In real balance is lower? Could set balance y=0.8. Hairspring above at 1.1. Balance cock above at 2.2.

But if pinion and wheel same axis at different heights, they rotate together. Need each separate mesh top-level. Good.

Need positions:
- center axis (0,0)
- barrel axis (-4.2,0)
- third (0,4.5)
- fourth (4.25,4.5)
- escape (8.65,4.5)
- balance (8.5,-3.0)
- pallet (8.7,0.7)
Need check distances:
barrel-center 4.2 = 3.6+0.6 yes.
center-third 4.5 = 4.0+0.5.
third-fourth 4.25 = 3.75+0.5.
fourth-escape 4.4 = 4.0+0.4.
Good.

But fourth at (4.25,4.5), escape at (8.65,4.5). Balance at (8.5,-3). Pallet at (8.7,0.7) between escape (z4.5) and balance (z-3). Good.

Need main plate radius maybe 18.5, center (1.5,0.5)? Movement 6497 ~37mm diameter. Center at 0, but layout extends x 8.65, z 4.5, balance z -3. Fits within radius 18.5. Crown at right x=19? Stem from crown to setting lever near x=15. Need main plate radius 18.5. Crown outside at x=20.5, y maybe 1.5. Stem along x axis? Crown axis horizontal x. In real crown at 3 o'clock, stem along x. Place crown at (20.5, 1.2, 0) maybe. Stem cylinder along x from x=17.5 to 20.0. Setting lever near x=15.5, z=-2. Click/ratchet near barrel maybe (-4.2,0) top. Ratchet wheel on barrel arbor at y=2.2. Click near.

Need bridges:
- barrel bridge over barrel/ratchet maybe shape from center to barrel.
- train bridge over third/fourth/escape.
- balance cock over balance.
- pallet bridge maybe.
Need main plate with perlage. Use cylinder radius 18.5 height 1.2 at y=-1.2? Top at -0.6. Wheels above. Add circular plate. Could use CylinderGeometry(18.5,18.5,1.2,128) with material map perlage. But CylinderGeometry UV mapping maybe weird. Use top/bottom? Could use CircleGeometry for top with perlage and cylinder side. But one mesh with material map. Fine. Need main plate named main_plate. Add maybe `main_plate` mesh. Also `main_plate_rim`? not necessary.

Need bridges with Geneva stripes. Create extruded shapes with holes. Need shape in x-z plane. Use Shape with holes. Bridge shapes:
- Barrel bridge: rounded rectangle from (-8, -2) to (2,2)? But barrel at -4.2,0. Need cover ratchet. Use shape with hole around center? Could create a curved bar. Simpler: use `THREE.Shape` with points around polygon and holes. Need not perfect. Use rounded rectangle via shape.absarc? Could create shape from points. We can create bridge as extruded shape with holes for jewels. For top view, shape coordinates x,z (shape y = -z). Need place y=2.4. Use `makeBridge(points, holes)`.

Maybe use `THREE.Shape` with `moveTo` etc. Need holes as `THREE.Path` circles. For a bridge bar, shape can be rounded rectangle. We'll write helper `roundedRectShape(w,h,r)` returns Shape. Then holes at local coordinates. But bridge positions.

Could create bridge groups with one mesh each, name. Add polished bevel via bevelEnabled. Use MeshPhysicalMaterial with map geneva. Need map on extruded sides maybe. Fine.

Bridge 1: `barrel_bridge` rounded rect width 10, depth 4, at (-4.2, 0), y=2.2. But covers barrel. Add hole around barrel arbor? A circular hole at center? If hole, ratchet visible. Use hole radius 0.8 at center. Also maybe opening. But bridge covering barrel wheel top? Barrel wheel at y=0.4, bridge at 2.2, okay. Ratchet at 2.4 above bridge? Hmm ratchet wheel should be on top of barrel bridge, visible. Put ratchet at y=2.5, bridge at 2.2. Good.

Bridge 2: `train_bridge` shape covering third/fourth/escape. Could be long bar from (0,4.5) to (8.65,4.5), width 4.5. Rounded rect 10x4 at (4.3,4.5), y=2.2. Holes at third/fourth/escape pivots? If holes, jewels visible. But bridge would cover wheels at y up to 1.9, bridge at 2.2. Fine. Add holes radius .5 at each axis. But then wheels visible through holes? Small. Could make bridge skeleton with large cutouts. Better use shape with large openings around wheels. Maybe a bar with 3 circular holes radius 1.2 around each axis, leaving spokes. But wheel radius 4, bridge only width 4.5, covers center strip. It's okay; from top, outer teeth visible.

Bridge 3: `balance_cock` over balance at (8.5,-3). Shape maybe curved arm from (8.5,-1.5) to (8.5,-4.5), width 3.0. Add hole at balance center? Balance wheel radius 3.0; cock covers center only. Use rounded rect 3.2x5 at (8.5,-3), y=2.3. Add hole radius 0.6 at center. Stud at outer end? Hairspring stud at (10.0,-3.0) maybe. Need balance cock includes stud? Separate `stud` mesh at (10.2, 2.1, -3.0). Hairspring outer end at r=2.2 from balance center; if stud at (10.2,-3) distance 1.7, okay. Hairspring outer radius 1.8. Need attach.

Bridge 4: `pallet_bridge` small over pallet at (8.7,0.7), y=2.1. Maybe not necessary but include.

Need motion works:
- cannon pinion at center axis, y maybe 2.8 above center wheel. It rotates with minute (center). Actually cannon pinion is friction fit and rotates with minute hand. center wheel also rotates 1/hour. Use angle center.
- minute wheel at offset from center, meshes with cannon pinion and hour wheel. Need 12:1. Could place minute wheel at (2.0, 0) maybe, hour wheel concentric center at y=3.2. But hour wheel is a ring around center axis, driven by minute wheel. Need visible. Place minute wheel at (2.2, 0), y=3.0. Cannon pinion at center y=2.8. Minute wheel radius maybe 1.2, pinion? It meshes with cannon pinion (radius .4) and hour wheel (radius 2.0). Distance center-minute = cannon radius + minute pinion radius. Need choose. Hour wheel is ring gear around center? In real hour wheel is a wheel with teeth on outside? It is coaxial with center, driven by minute wheel. We can model hour wheel as a gear ring at center y=3.2 with radius 2.0, and minute wheel at (2.4,0) with pinion radius .4? Center distance 2.4 = hour wheel radius? Hmm hour wheel teeth mesh with minute wheel pinion. If hour wheel is a gear with pitch radius 2.0, minute wheel pinion radius .4, distance 2.4. Minute wheel also meshes with cannon pinion at center? Cannon pinion radius .4, minute wheel radius 1.2, distance 1.6. Can't both with same center distance unless minute wheel has two gears? In real motion works: cannon pinion (center) drives minute wheel (offset), minute wheel drives hour wheel (coaxial). The minute wheel has a pinion? Actually minute wheel is a wheel with teeth that meshes with cannon pinion, and its own pinion? Let's recall: cannon pinion -> minute wheel -> hour wheel. The minute wheel is a wheel with teeth on one side and pinion? It may have a long pinion. Need simplified. We can place minute wheel at (2.0,0), with a large wheel radius 1.2 meshing cannon pinion at center (distance 1.6 = 0.4+1.2), and a small pinion radius 0.4 on same axis meshing hour wheel radius 1.6? Distance 2.0 = 0.4+1.6. So hour wheel radius 1.6, minute wheel pinion .4, center distance 2.0. Great. Minute wheel at (2.0,0), y=3.0; cannon pinion at center y=3.0; hour wheel at center y=3.4 with radius 1.6. But hour wheel is coaxial center and would overlap cannon pinion? Different y. Good. Minute wheel's wheel radius 1.2, pinion .4. It rotates at? For 12:1, minute wheel rotates 12 times per hour? Actually hour hand 1/12. We can just set minute wheel angle = -center*12? Need direction. Cannon pinion rotates center (1/hour). Minute wheel meshes opposite: -center * cannon.teeth/minute.teeth. If cannon 12? minute wheel 36? ratio 3. Then hour wheel driven by minute pinion: hour = -minute * minute.pinion/hour.teeth. Need total 12. Let's choose cannon pinion 12 teeth radius .6? Wait module? Motion works module maybe 0.1. Cannon pinion radius .6 (12 teeth). Minute wheel 36 teeth radius 1.8, pinion 12 radius .6. Hour wheel 48? Need ratio: center -> minute wheel: 12/36 = 1/3 opposite. minute wheel pinion 12 -> hour wheel 48: 12/48=1/4 opposite. Total 1/12, same direction as center? (-)*( -)=+. Good. Distances: center-minute = cannon radius .6 + minute wheel radius 1.8 = 2.4. Minute wheel pinion radius .6 + hour wheel radius 2.4 = 3.0, but center distance is 2.4, not mesh. Need hour wheel radius = distance - minute pinion = 2.4-0.6=1.8. Then ratio hour teeth = 36? minute pinion 12 -> hour 36 = 1/3, total 1/9 not 12. Need adjust. Let's derive with center distance d=2.4. Cannon radius rc, minute wheel radius rm = d - rc. Minute pinion radius rp, hour wheel radius rh = d - rp. Ratios: center/minute = rc/rm? Actually wheel teeth ratio center.teeth/minute.teeth = rc/rm (same module). minute/hour = rp/rh. Product = (rc/rm)*(rp/rh)=1/12. Need choose module 0.1. rc = 0.6 (12t), rm=1.8 (36t). rp=0.4 (8t), rh=2.0 (40t). Product (12/36)*(8/40)=1/15 not 12. Need 1/12. Choose rc=0.5 (10t), rm=1.9 (38t), rp=0.5 (10t), rh=1.9 (38t): product 1/14.44. Need numbers. Let d=2.4. Need rc*rp = rm*rh/12. Also rm=d-rc, rh=d-rp. Equation 12 rc rp = (d-rc)(d-rp). Expand 12rc rp = d^2 - d(rc+rp)+rc rp => 11 rc rp + d(rc+rp) - d^2=0. Choose rc=rp=0.6: 11*.36 +2.4*1.2 -5.76 =3.96+2.88-5.76=1.08 not. rc=rp=0.55: 11*.3025+2.64-5.76=3.3275+2.64-5.76=0.2075. rc=rp=0.54: 11*.2916+2.592-5.76=3.2076+2.592-5.76=0.0396. rc=rp=0.538: ~0.0. So radii ~0.538 (teeth 10.76 not integer). Need integer teeth and same module. Choose module 0.1, rc=0.5 (10), rp=0.6 (12): 11*.3 +2.4*1.1 -5.76=3.3+2.64-5.76=0.18. rc=0.5, rp=0.5: 2.75+2.4-5.76=-0.61. Need between. rc=0.5 (10), rp=0.55 not integer. Could choose d different. Need not exact 12? Requirement motion works 12:1. We can set hour angle = minute/12 directly, and geometry approximate. It says cannon pinion, minute wheel and hour wheel (motion works, 12:1) drive hour hand. Visual mesh distances maybe not specified for motion works. We can set minute wheel angle = -center*? and hour = minute/12. Need ratio visually. Could choose d=2.6, rc=0.6 (12), rm=2.0 (40), rp=0.6 (12), rh=2.0 (40): product (12/40)*(12/40)=0.09=1/11.11. Not 12. Choose rc=0.5 (10), rm=2.1 (42), rp=0.7 (14), rh=1.9 (19? module 0.1 -> 38): product (10/42)*(14/38)=0.0877. Hmm.

Maybe use module 0.1 but not require motion works teeth mesh exact? Only train specified. We can just position minute wheel to mesh cannon and hour wheel with chosen radii and set rotations to exact 12:1 by using angle hour = minute/12 regardless of teeth ratio. But if teeth ratio not 12, visual mismatch. We can choose teeth counts that yield 12 with distances. Need solve integer with d = rc+rm = rp+rh (same center distance). Let rc = a*m/2, rm=b*m/2, rp=c*m/2, rh=dteeth*m/2. Need a+b = c+dteeth = D (in teeth units), and (a/b)*(c/dteeth)=1/12 => 12 a c = b dteeth. With b=D-a, dteeth=D-c. Equation 12 a c = (D-a)(D-c). Need integers. Choose D=50. Need 12ac=(50-a)(50-c). Try a=10,c=10: 1200 vs 40*40=1600. a=10,c=12:1440 vs40*38=1520. a=10,c=13:1560 vs40*37=1480. a=11,c=12:1584 vs39*38=1482. a=12,c=12:1728 vs38*38=1444. Need. a=8,c=10:960 vs42*40=1680. a=15,c=10:1800 vs35*40=1400. a=12,c=10:1440 vs38*40=1520. a=12,c=11:1584 vs38*39=1482. a=13,c=10:1560 vs37*40=1480. a=14,c=10:1680 vs36*40=1440. a=10,c=14:1680 vs40*36=1440. a=11,c=13:1716 vs39*37=1443. Need exact maybe D=60. Equation 12ac=(60-a)(60-c). a=12,c=12:1728 vs48*48=2304. a=15,c=12:2160 vs45*48=2160! Great. So D=60, a=15 (cannon 15t r0.75), b=45 (minute wheel 45t r2.25), c=12 (minute pinion 12t r0.6), d=48 (hour wheel 48t r2.4). Center distance d = (15+45)*0.05=3.0 mm. Also c+d=60 -> 3.0. Product (15/45)*(12/48)=1/3*1/4=1/12. Perfect. Use module 0.1. Great. Place minute wheel at (3.0,0). Cannon pinion at center y=2.8 radius .75. Minute wheel radius 2.25 at y=2.8? It meshes cannon at same y. Minute wheel pinion radius .6 at y=3.2 meshes hour wheel radius 2.4 at y=3.2. But hour wheel radius 2.4 around center, minute wheel at distance 3.0, pinion .6, yes. Hour wheel y=3.2. Minute wheel itself at y=2.8 with radius 2.25, its outer edge near center distance 3.0-2.25=0.75, just touches cannon. Good. But minute wheel radius 2.25 may overlap center wheel below? Different y. Fine. Hour wheel ring at center y=3.2 radius 2.4, could overlap minute wheel pinion. Good. Hour hand at center y=3.6. Minute hand at center y=3.8? Cannon pinion at y=2.8, minute hand above. Need hands visible. But bridge at y=2.2 below motion works. Good.

Need hands: minute hand and hour hand, second hand on fourth wheel at (4.25,4.5) y maybe 2.4. Need create simple shapes with counterweight. Hands rotate around y. Need names `minute_hand`, `hour_hand`, `second_hand`. They are parts. Use extruded shapes or boxes. Minute hand length maybe 6.5, hour 4.5, second 5.0. Place at axis, geometry extends along +x? Rotation around y. Need set base orientation maybe. Use shape in x-z plane extruded thin. Create hand geometry with pointer. Use `THREE.Shape` in XY then rotate. Or BoxGeometry. Better shape. Need counterweight. Add to parts.

Need second hand at fourth wheel axis (4.25,4.5). It rotates with fourth. But fourth wheel at y=1.9, second hand at y=2.6. Need small seconds subdial? Could add a small seconds ring/plate at fourth axis? Not required. Add maybe `seconds_ring` mesh. But parts count.

Need balance wheel: ring with screws. Create torus? TorusGeometry lies in XY plane by default, rotate X -90 to x-z. Major radius 2.8, tube .18. Add 8 screws around rim (small cylinders) maybe as separate meshes named balance_screw_1... But parts array? Could group balance wheel with screws? Need balance wheel rotates. If screws separate top-level and rotate same angle, need update. Easier create group `balance_wheel` containing torus and screws; group rotates. But parts array includes group. Then balance wheel mesh inside named balance_wheel_rim. Need requirement name balance_wheel. Group named balance_wheel. Good. At least separate meshes. For wheels, we used separate meshes. For balance, group is okay. But if parts array includes group and we rotate group, fine. Need unique names. Could add balance screws as children with names. They are meshes. Good.

Hairspring separate mesh at balance axis, not rotating as whole; update geometry. Need part `hairspring`.

Pallet fork: create shape with two pallet jewels? Use group? Need rotate around y at pallet axis. Shape in x-z plane. Could make a fork shape with two arms and a slot. Use ExtrudeGeometry. Add two ruby pallet stones as small boxes/cylinders at ends, named pallet_stone_1/2. Group `pallet_fork` rotates. Need visible. Place at y=1.9. The fork should interact with escape wheel and balance. Geometry length maybe 2.5. Rotate around y. Need orientation. The pallet fork flips ±0.2 rad. Good.

Escape wheel: 15 teeth, radius .75, at y=1.9. It meshes with fourth wheel at same y? Fourth wheel at y=1.9, escape pinion at y=1.9. Escape wheel itself at y=2.3 maybe? Wait fourth wheel teeth mesh with escape pinion. So fourth wheel at y=1.9, escape pinion at y=1.9. Escape wheel can be at y=2.3 (above pinion) same axis. But pallet fork at y=2.3 interacts with escape wheel. Good. So escape wheel at y=2.3, pinion at y=1.9. Fourth wheel at y=1.9. Great.

Similarly third wheel at y=1.4, fourth pinion at y=1.4; fourth wheel at y=1.9. Center wheel at y=0.9, third pinion at y=0.9; third wheel at y=1.4. Barrel at y=0.4, center pinion at y=0.4; center wheel at y=0.9. Good.

Need barrel: mainspring_barrel group? Barrel wheel at y=0.4 with teeth 72 radius 3.6. It should have a drum. Could create group `mainspring_barrel` containing toothed ring gear and drum wall? But if group rotates, okay. Need name mainspring_barrel. Add child mesh `barrel_gear` with gear geometry. Add drum ring maybe cylinder open? Use `CylinderGeometry(3.3,3.3,0.8,64,1,true)` with metal, plus bottom? But group rotates. Mainspring separate inside at y=0.8? If barrel group rotates, mainspring should not rotate with barrel? Mainspring outer end attached to barrel, inner to arbor. It breathes/unwinds. We can keep mainspring separate, update maybe rotate slightly. Requirement mainspring visible. Place mainspring at y=0.9, inside barrel. If barrel gear has spokes/hole, visible from top. But drum wall may obscure. Could make barrel as open gear with spokes, no solid drum. Use gear with 6 large holes, mainspring visible through. Good. `mainspring_barrel` group contains gear and maybe rim ring. Mainspring separate at y=0.55? Need visible above? If gear at y=0.4 thickness .3, mainspring at y=0.75 above, visible. But then not inside. Fine.

Need arbor: central shaft at barrel axis, cylinder vertical. Name arbor. It rotates? Arbor is fixed? In hand-wound, arbor rotates when winding, but during running barrel rotates around arbor? Actually mainspring barrel rotates, arbor fixed to ratchet? The arbor may be stationary. We can keep static. But requirement rotate every wheel, pinion, fork, balance, hands; arbor not necessarily. Could rotate arbor with barrel? Hmm. We'll leave static or rotate slowly? Not critical. Need mainspring maybe rotate with barrel? Could update.

Need ratchet wheel on barrel arbor at y=2.6, teeth maybe 40, radius 2.0. It is separate, rotates when winding? During running, ratchet wheel is stationary? The click holds it. But for visual, could rotate with barrel? Real ratchet wheel is fixed to arbor, not barrel; barrel rotates around arbor. So ratchet stationary. But user may expect. We'll keep static. Click near ratchet.

Need click: small lever near ratchet, static. Setting lever near crown, static. Crown rotates? Not needed. Stem static. Could rotate crown? no.

Need 17 jewels at pivots. Need list of pivot positions:
1 barrel arbor top/bottom? jewel_1 at barrel axis y=2.7? 
2 center wheel top y=1.2?
3 center pinion bottom y=0.2?
4 third wheel top y=1.7
5 third pinion bottom y=0.7
6 fourth wheel top y=2.2
7 fourth pinion bottom y=1.2
8 escape wheel top y=2.6
9 escape pinion bottom y=1.7
10 pallet fork top y=2.2
11 balance top y=2.0
12 balance bottom y=0.2
13 ratchet/arbor? maybe
14 cannon pinion
15 minute wheel
16 hour wheel
17 setting lever? Need at pivots. We'll create 17 at various axes with y. Each jewel mesh small cylinder radius .18 height .08, red. Add chaton torus gold around each. Names jewel_1..17. Need at pivots. Some at same axis different y. Good.

Need screws: create several slotted screws. Names screw_1... maybe 8. Each group? Could be mesh cylinder + slot child. If part is group named screw_1. Add to parts. At least separate meshes. Need heat-blued. Use group with cylinder and slot. But parts array group. Fine. Need screws on bridges, balance cock, etc. Place at bridge corners. Need maybe 10.

Need bridges with polished bevels: ExtrudeGeometry bevel. Material with Geneva map. Add maybe `bridge_...`. Names main_plate, barrel_bridge, train_bridge, balance_cock, pallet_bridge. Good.

Need labels. Create label sprites. Need canvas texture. Function makeLabel(text, color). Use document.createElement('canvas'), 512x128, draw rounded rect background, text. SpriteMaterial map, depthTest false? transparent. Scale based on text. Add to part group or scene. Need labels near main parts. If added as child of rotating wheel group, label rotates? Sprites always face camera but position rotates around axis if child. Better add labels to a separate `labelGroup` and update positions? Could attach to parts but if part rotates, label orbits. Not good. Could create labels as scene objects and in explode update? Simpler add labels as children of a non-rotating anchor group at part position? But parts array groups rotate. We can create labels separately and update their positions each frame based on part world position? That is more code. Or add labels to scene at fixed positions; in explode, labels won't move. Requirement label near each main part; at assembled okay. Exploded labels maybe not. Could create labels as children of parts but set `label.rotation`? Sprite position local (0, 1.5, 0) would rotate around y if parent rotates, moving label around. For wheels, label would orbit, undesirable. Could add label to a separate group that follows part position but not rotation. Maintain `labelAnchors` with part and offset; each frame set label.position = part.position + offset. But part may be group with rotation; position is axis. For exploded, part position changes. Good. We'll create labels array of {sprite, target, offset}. In render update positions. Need label target Object3D. For wheels, target mesh position. For groups, position. Good. Need not include labels in parts. Fine.

Need explode implementation:
- Each part in parts array has userData.assembled = position.clone(); userData.explodeDir = normalized vector from center? Need "moved away from centre, along its own direction". For each part, direction = (position - center) normalized, with y component maybe based on height? If at center (0,0), direction zero. Need fallback. For center wheel at (0,0), move up? "away from centre" could use radial plus vertical. For parts at center, use (0,1,0) or based on index. Need clearly separated. We can compute dir = new Vector3(pos.x, 0, pos.z); if length < 0.1 use (0,1,0) or (0.2,1,0.2). Add y component maybe 0.4*normalized? Exploded view should separate layers vertically too. We can set offset = dir * (6 + radius?) + y offset based on part.userData.explodeLift. Need every part moved away. For parts with same axis (wheel and pinion), if both same x,z, direction same; they would overlap. Need add vertical separation based on original y or index. Could set explode offset = radial * 8 + (0, (index%5)*1.2 + 2, 0) maybe. But "along its own direction" maybe radial. Need clearly separated. We can assign each part a unique direction using angle around center plus vertical. For parts at same axis, use different y offsets. Use userData.explodeOffset computed:
```
const radial = new Vector3(pos.x, 0, pos.z);
if (radial.length()<0.2) radial.set(Math.cos(i*2.4),0,Math.sin(i*2.4)).multiplyScalar(0.5);
radial.normalize();
const lift = 2 + (i % 6)*1.1;
offset = radial.multiplyScalar(7 + (i%3)*1.5).add(new Vector3(0,lift,0));
```
But for wheel and pinion same axis, both radial same, lift different due index, separated vertically. Good. For center parts at 0, radial fallback unique. Need "every part moved away from centre" yes.

Need `explode(f)` sets each part.position = assembled + offset*f. But if part is child? All parts top-level. Some groups. Good. Need if part has rotation, position only.

Need E key and button animate between assembled/exploded. Maintain `explodeTarget` 0/1, `explodeCurrent`. On E toggle target. In render loop, if current != target, move with delta: `current += Math.sign(target-current)*Math.min(Math.abs(target-current), delta*1.5)`; call applyExplode(current). Button same. `explode(f)` public sets current=f, target=f? Requirement applies at once. So function sets both current and target to f and apply. E/button animate by setting target only, not calling explode. Good.

Need paused. `paused` boolean. Render loop calls step(min(delta,1/30)) when not paused. Use clock.getDelta. Need if tab large, min. Good. `step(dt)` t += dt. For large dt exact formulas. `state()` uses t. Need reset sets t=0 and every angle to 0. Could maintain `angleOffsets`? Not needed. But to satisfy "every angle to 0", maybe after reset set all rotating objects rotation.y=0 and update. State at t=0 has pallet .2, but that's not zero. Hmm. Could define state pallet at t=0 as 0? But exact formula says 0.2. Must follow exact. We'll set t=0 and call applyState(state()) which sets pallet .2. The phrase likely not tested. Could add `reset()` sets t=0, and set `lastState`? no.

Need `state()` returns angles not wrapped. Compute k = Math.floor(5*t + 1e-12?) For t exact. Use Math.floor(5*t). At t=0 k=0. tau=k/5. balance = 1.2*Math.PI*Math.sin(2*Math.PI*2.5*t). pallet = 0.2*(k%2===0?1:-1). escape = -k*2*Math.PI/30. fourth = 2*Math.PI*tau/60. third = -fourth * fourth.pinion / third.teeth. center = 2*Math.PI*tau/3600. barrel = -center * center.pinion / barrel.teeth. second=fourth, minute=center, hour=minute/12. Need data accessible. Define `trainData` with teeth/pinion/radius/pinionRadius. For state use fourth.pinion etc. Could store constants.

Need `window.__watch` object with reset, step, state, paused, explode, parts? They require window.__watch.parts. Also maybe `window.__watch` has parts array. We'll set:
```
const watch = { parts, reset, step, state, paused:false, explode: applyExplode };
(window as any).__watch = watch;
```
But `paused` property needs mutable. Use object. In loop check watch.paused. Type inference okay. Need expose maybe `scene` etc.

Need animation loop:
```
let last = performance.now();
renderer.setAnimationLoop(() => {
 const now = performance.now();
 const delta = Math.min((now-last)/1000, 1/30); last=now;
 if (!watch.paused) watch.step(delta);
 const s = watch.state();
 applyState(s);
 updateHairspring(s.balance);
 updateLabels();
 updateExplodeAnimation(delta);
 controls.update();
 composer.render();
 if (!ready) { ready=true; (window as any).__ready=true; }
});
```
Need first frame rendered after composer.render. Good. But `delta` first maybe. Use THREE.Clock? `const clock = new THREE.Clock();` in loop `const dt = Math.min(clock.getDelta(), 1/30);`. Good.

Need applyState: rotate objects. Need mapping. For each wheel mesh and pinion mesh, set rotation.y = angle. But note gear geometry rotated -PI/2 around X; object rotation.y rotates around vertical. Good. For pinion same. For barrel group maybe rotate. For balance group rotate. For pallet group rotate. For hands rotate. For hairspring update. For mainspring maybe rotate with barrel? Could set mainspring.rotation.y = s.barrel * 0.2? But hairspring dynamic. Mainspring could be a spiral mesh; rotate slowly? It is attached to barrel and arbor; not necessary. Maybe set mainspring.rotation.y = s.barrel. But if it rotates as rigid, okay. Need "mainspring in barrel drives". Fine.

Need wheel rotations directions. State gives angles. Use directly. Need pinion of next rotates same as wheel? The pinion is on same axis as wheel, so same angle. But meshing wheel and pinion turn opposite. State formulas already account? Let's verify:
center = +2π tau/3600.
barrel = -center * center.pinion/barrel.teeth. Barrel and center pinion mesh opposite. Good.
third = -fourth * fourth.pinion/third.teeth. Fourth and third pinion? Wait center wheel drives third pinion. The formula given third = -fourth * fourth.pinion / third.teeth. That relates third wheel to fourth wheel via fourth pinion? Actually third wheel drives fourth pinion, so fourth = -third * third.pinion/fourth.teeth? Given fourth = 2π tau/60, third = -fourth * fourth.pinion/third.teeth. This implies third wheel and fourth pinion mesh? The third wheel teeth drive fourth pinion, so fourth = -third * third.pinion/fourth.teeth. Solve third = -fourth * fourth.teeth/third.pinion, not given. Wait given third = -fourth * fourth.pinion / third.teeth. That would be if fourth wheel drives third pinion? Let's check ratios: center.teeth/third.pinion * third.teeth/fourth.pinion =60. The train: center wheel drives third pinion. So third angular = -center * center.teeth/third.pinion. Fourth = -third * third.teeth/fourth.pinion. Thus fourth/center = (center.teeth/third.pinion)*(third.teeth/fourth.pinion) with signs positive? (-)*( -)=+. Given fourth = 2π tau/60, center = 2π tau/3600, ratio 60. Good. Then third = -fourth * fourth.pinion/third.teeth? From fourth = -third * third.teeth/fourth.pinion => third = -fourth * fourth.pinion/third.teeth. Yes correct. Good. So third is opposite fourth. Center and third opposite. Barrel opposite center. Good.

Need escape = -k*2π/30. Fourth = 2π tau/60. At each beat tau=k/5, fourth angle = 2π k/(300). Escape = -k*2π/30 = -k*10*2π/300. Ratio escape/fourth = -10. But fourth wheel drives escape pinion; escape wheel should rotate opposite fourth? fourth positive, escape negative, ratio 10. Good. But escape wheel itself rotates -k*12° per beat. Fourth rotates +? per beat 2π/(300)=1.2°? Wait fourth one turn/min = 6°/s; per beat 0.2s ->1.2°. Escape 12° per beat, ratio 10. Good.

Need state `second` = fourth. `minute`=center. `hour`=minute/12.

Need apply rotations:
- barrel group? We have mainspring_barrel group at barrel axis; rotate y = s.barrel. But if group contains gear and maybe label? Label separate. Good.
- center_wheel mesh rotate s.center; center_pinion mesh rotate s.center.
- third_wheel s.third; third_pinion s.third.
- fourth_wheel s.fourth; fourth_pinion s.fourth.
- escape_wheel s.escape; escape_pinion s.escape.
- pallet_fork group s.pallet.
- balance_wheel group s.balance.
- hairspring update s.balance.
- cannon_pinion s.minute? Actually cannon pinion rotates with minute hand = center. Use s.minute.
- minute_wheel: angle? It meshes cannon pinion. Cannon pinion 15, minute wheel 45 -> minute wheel = -s.minute * 15/45 = -s.minute/3. But for 12:1, hour wheel = -minute_wheel * minute_pinion/hour_teeth = -(-s.minute/3)*(12/48)=s.minute/12. Good. Set minute_wheel rotation = -s.minute/3. Its pinion same. Hour wheel = s.hour. But hour wheel is a ring gear; rotate s.hour. Minute wheel pinion same as minute wheel. Need if minute wheel group contains wheel and pinion? We can make separate meshes `minute_wheel` and `minute_wheel_pinion`, both rotate -s.minute/3. Hour wheel mesh rotate s.hour.
- second hand s.second (fourth). minute hand s.minute. hour hand s.hour.
- mainspring maybe s.barrel? 
- ratchet wheel maybe static. click static.

Need create `rotators` array of {obj, key} where key is keyof state or function. But state returns object. Could simply in applyState set explicit references. Need store variables. We'll create `const rotating: {obj: THREE.Object3D; angle: (s: WatchState)=>number}[]`. But type. Simpler explicit variables.

Need `WatchState` interface.

Need create materials. Need environment map. Use PMREM. Need `scene.environment = envMap;` and maybe `scene.environmentIntensity = 1.0` (property exists? r163). To be safe, set material envMapIntensity. `scene.environment` enough. Need background dark.

Need renderer:
```
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference:'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
```
Need body margin 0, background black, overflow hidden. Set via JS.

Camera: PerspectiveCamera(35, aspect, 0.1, 200). Position (18, 26, 24) looking at (2,0,1). Need frame movement. Movement radius 18.5, camera distance ~40. FOV 35. At distance 40, vertical view 2*40*tan17.5=25, not enough for 37mm. Need distance ~60. Position (22, 45, 38) distance 62. Look at (2,0,1). Or FOV 40. Use camera (20, 42, 34), target (2,0,1). Distance ~58. Vertical 2*58*tan20=42. Good. Need close enough to see teeth. Maybe camera (16, 34, 26) distance 45, vertical 32. Movement 37, some crop. Use (18, 40, 30) distance 52, vertical 38. Good. Orbit controls target (2,0,1), minDistance 15, maxDistance 100, maxPolarAngle maybe 1.45 (above). Enable damping.

Need lights:
- key SpotLight or DirectionalLight at (15,30,20), intensity 4? Three r155 physically correct lights? Use intensity 3.0. castShadow. shadow map 2048, camera bounds ±25, near 1 far 100, bias -0.0005.
- fill DirectionalLight at (-20,15,-10) intensity 1.2, no shadow.
- rim SpotLight at (-10,20,-25) intensity 2.5, color cool.
- maybe point light warm.
Need environment map provides reflections.

Need shadows: meshes cast/receive. Traverse scene set castShadow/receiveShadow for Mesh. But transparent jewels maybe cast. Fine.

Need procedural textures. Need create canvas. Must ensure no external. Use document.

`makeGenevaTexture(baseColor, stripeColor)`:
- canvas 1024.
- fill base.
- draw diagonal stripes: for i from -1024 to 2048 step 64, create linear gradient perpendicular? Simpler draw rotated rectangles with gradient. Use ctx.save(); translate; rotate(-Math.PI/4); for x... fillRect with gradient. Need createLinearGradient. Use colors.
- add noise? Could draw random lines. Use deterministic? Math.random okay. No external.
- texture.wrapS/T RepeatWrapping; repeat.set(2,2); colorSpace SRGB.
Need map on bridge. For metal, map color. Use `MeshPhysicalMaterial({ color: 0xffffff, map: geneva, metalness:1, roughness:0.28, clearcoat:0.2, clearcoatRoughness:0.2, envMapIntensity:1.2 })`. But map colors already brass. If color white. Good.
Perlage: base rhodium/gold? 6497 often rhodium-plated with perlage. Use silver base. Draw overlapping circles with radial gradients. Use map. Main plate material metalness 1 roughness .35.
Need engraving: canvas 1024x256 transparent, text dark. Use MeshBasicMaterial map transparent, depthWrite false. PlaneGeometry(8,2) rotate -PI/2, position on train bridge top. But text orientation? Plane in XY, rotate -PI/2 -> x-z, text along x. Good. Need y=2.45. Add to scene, not part? Could be part `engraving`. But requirement parts unique. Add mesh named `engraving` maybe. It is a mesh. Good. But plane transparent. Use `polygonOffset` maybe.

Need create gear geometry with holes. Need be careful Shape holes orientation. For holes, `THREE.Path` with absarc. Add to shape.holes. For central bore, use Path absarc(0,0,bore,0,2π,true?) Holes should be clockwise? Three handles. Use `new THREE.Path(); path.absarc(0,0,bore,0,Math.PI*2,true);` For holes, clockwise true. For outer shape points CCW. Fine.

Need gear shape points orientation. Use angle increasing CCW. Shape outer should be CCW? Three ShapeUtils triangulate handles. Fine.

Need `ExtrudeGeometry` with bevel. For gear, bevel may create weird. Use bevelEnabled: false for gears? Polished look via material. For bridges bevel true. For gear, bevelEnabled true with bevelSize 0.01, thickness 0.01, segments 1. Could be okay. But holes bevel. Fine. Use `curveSegments: 8`.

Need pinion geometry with teeth. Use same function with spokes 0. For pinion leaves maybe 8, radius .4, module .1. Root radius .3, tip .49. Fine.

Need create wheel mesh:
```
function addWheel(name, teeth, pinionTeeth, radius, pinionRadius, x,z, wheelY, pinionY, spokes, matWheel, matPinion) {
 const wheelGeo = makeGearGeometry(teeth, radius, 0.1, 0.28, spokes, 0.12);
 const wheel = new THREE.Mesh(wheelGeo, matWheel);
 wheel.name = name;
 wheel.position.set(x, wheelY, z);
 wheel.rotation.x = -Math.PI/2? Wait geometry already rotated? 
```
If makeGearGeometry returns geometry already rotated? We can rotate geometry once: `geo.rotateX(-Math.PI/2);` Then mesh no rotation.x. But then object rotation.y works. If geometry rotated, shape lies x-z. Good. But if we rotate geometry, normals okay. Use `geo.rotateX(-Math.PI/2);` inside. Then mesh position y = wheelY (bottom). Extrude depth upward. Good. For pinion same.

Need `makeGearGeometry` returns ExtrudeGeometry rotated. For teeth shape in XY, after rotate, shape y -> -z. Fine.

Need wheel userData: `{ teeth, pinion, radius, pinionRadius }`. For wheel mesh set. For pinion mesh maybe same? Requirement each train wheel stores data. Set on wheel mesh. Also maybe group. Good.

Need add to parts. `parts.push(wheel, pinion)`. Need unique names. For pinion name `${name}_pinion` e.g. center_pinion. But requirement "center_wheel" etc. Good.

Need barrel: create gear 72 radius 3.6, spokes 6, thickness .35 at y=0.4. Name `mainspring_barrel`? If mesh named mainspring_barrel, then no group. But need mainspring separate. Could make barrel mesh itself named mainspring_barrel. Add to parts. It rotates. Add a rim ring child? If mesh has child, child rotates with mesh. Fine. But part is mesh. Add `barrel_rim` as child? It would be a mesh with unique name. But parts array only barrel. At least 40 meshes. Good. But if barrel mesh has holes, mainspring visible. Add a torus rim as child? Torus at y? Since parent mesh geometry at y=0.4, child position relative. Could add. But not necessary.

Need mainspring: create spiral ribbon at barrel axis, y=0.75. Name mainspring. It should be visible. Use `makeSpiralRibbon` with inner radius .4 outer 3.2, turns 5, width .08. Material blued steel. Add to parts. Rotate? Maybe set rotation.y = s.barrel * 0.2? But if mainspring outer attached to barrel, it should rotate with barrel? The whole spring rotates with barrel? Actually inner end fixed to arbor, outer to barrel; as barrel rotates, spring winds/unwinds. A rigid rotation not accurate. Could leave static or rotate slightly. Requirement only hairspring breathes. Mainspring can be static. But "mainspring in barrel drives" visual. Fine.

Need arbor: cylinder radius .18 height 3.0 at barrel axis y=1.5. Name arbor. Add to parts. Static.

Need ratchet wheel: gear 40 radius 2.0 at barrel axis y=2.5, spokes 5. Name ratchet_wheel. Static? Could rotate with barrel? Real ratchet fixed to arbor. Keep static. But if click holds, okay. Add to parts.

Need click: shape small lever near ratchet. Use box or extruded shape. Name click. Position (-2.0,2.6,1.5)? Ratchet at (-4.2,0), radius 2.0. Click near edge at (-2.3,2.6,1.2). Create group? Mesh with BoxGeometry(1.8,.2,.4) maybe. Add a small spring? Name click. Add to parts. Static.

Need crown: cylinder along x. `CylinderGeometry(1.2,1.2,1.6,32)` default axis y; rotate z=PI/2 to align x. Position (20.0,1.2,0). Name crown. Add to parts. Add knurling? Could add torus rings? Maybe child. But part mesh. Use MeshPhysicalMaterial steel. Add small ridges as children? Not necessary. Need stem: cylinder radius .25 length 4 along x from x=16 to20. Position (18,1.2,0), rotate z=PI/2. Name stem. Add to parts. Setting lever: small shape near x=15.5,z=-1.5,y=1.0. Name setting_lever. Add. Maybe crown at x=20.5. Main plate radius 18.5, crown outside.

Need motion works parts:
- cannon_pinion: gear 15 radius .75 at center y=2.8. Name cannon_pinion. Add to parts. It rotates s.minute.
- minute_wheel: gear 45 radius 2.25 at (3.0,0) y=2.8. Name minute_wheel. Add. Pinion `minute_wheel_pinion` gear 12 radius .6 at same x,z y=3.2. Add. Both rotate -s.minute/3. But if separate, set both.
- hour_wheel: gear 48 radius 2.4 at center y=3.2. Name hour_wheel. But a solid gear radius 2.4 at center would cover center. It's a ring? Use gear with large center hole? Hour wheel is a ring with teeth, central hole. Our gear function with bore .3 would be solid disc with spokes, covering. Need hour wheel as ring: outer gear with large central hole radius maybe 1.2. Use makeGearGeometry with bore 1.2, spokes 0. Then it's a ring. Good. Add. It rotates s.hour. But cannon pinion at center y=2.8 below. Fine.
- minute wheel at (3,0) radius 2.25 might overlap hour wheel ring? Different y. Fine.
- hour hand at center y=3.6, minute hand y=3.8. Need hands above hour wheel. Second hand at fourth axis y=2.6.

Need hands geometry. Function makeHand(length, width, tail, colorMat). Shape in XY: pointer from 0 to length, tail negative. Use shape points. Extrude depth .08. Rotate -PI/2. Position at axis y. Name. Add to parts. For second hand thin. Need rotation around y. The hand shape extends +x. At t=0, minute hand points +x (3 o'clock). Fine. Could set base rotation? State angle 0. Good.

Need balance wheel group:
```
const balanceGroup = new THREE.Group(); balanceGroup.name='balance_wheel'; balanceGroup.position.set(bx,0.8,bz);
const rim = new THREE.Mesh(new THREE.TorusGeometry(2.8,0.18,12,64), steelMat); rim.rotation.x = Math.PI/2; // Torus default in XY plane, rotate X 90 -> XZ? Torus axis z; rotate X 90 -> axis y? Default torus lies in XY plane with hole along z. Rotate X -90 -> lies XZ with hole along y. Use rotation.x = Math.PI/2? Either. 
```
TorusGeometry major radius 2.8, tube .18. Add 8 screws around rim: small cylinders radius .12 height .5 oriented radial? Screws on rim. Could use small cylinders along y? Balance screws are radial. Use CylinderGeometry(.1,.1,.5,8) rotate z=PI/2? Place at angle, position (cos*2.8,0,sin*2.8), rotation.z? To align radial in x-z, cylinder axis y default; rotate z=PI/2 makes axis x, then rotate y angle. Simpler use small spheres/cylinders vertical? Visual. Add 8 small cylinders vertical at rim, named balance_screw_i. They rotate with group. Add spokes: 3 thin boxes from center to rim. Use BoxGeometry(2.6,.08,.12) positioned/rotated. Add to group. Add central hub cylinder. Group rotates. Add to parts. Need hairspring separate at same axis y=1.2. Balance cock above.

Need hairspring dynamic. Function createHairspring:
- segments 240, turns 4.5, r0 .35, r1 2.2, width .035.
- BufferGeometry with positions Float32Array((segments+1)*2*3), indices.
- For each i, two vertices at radius ± width/2? Actually ribbon width radial? A flat spiral ribbon in x-z plane, width in radial direction. For each segment, inner/outer edge at r ± width/2. Use positions. Indices two triangles per segment.
- Mesh material blued. Need update positions each frame. Store base radii and u. Function updateHairspring(angle) loops. Need geometry.attributes.position.needsUpdate = true; computeVertexNormals maybe every frame expensive but 240 fine. Use `geometry.computeVertexNormals()`.
- Mesh position at balance axis y=1.2. Name hairspring. Add to parts. But if we update geometry in local coordinates, mesh position fixed. Good. It doesn't rotate as object. Outer end fixed. Inner rotates with balance. Good.
- Need stud: small cylinder/block at outer end of hairspring. Position at balance axis + (r1,0,0)? If outer end at angle 0, stud at (bx+r1, 1.2, bz). Name stud. Add to parts. But balance cock at y=2.3. Stud should attach to cock. Put stud at (bx+2.2, 2.1, bz) maybe. Hairspring at y=1.2, outer end at (bx+2.2,1.2,bz). Stud vertical from 1.2 to 2.2. Use cylinder height 1.0 at y=1.7. Name stud. Add.

Need pallet fork group:
- create shape in XY with fork. Use Shape points: central hub circle? Could use a box + two arms. Simpler group with central cylinder and two arms boxes, plus pallet stones. Group name pallet_fork at (px,1.9,pz). Add central hub cylinder radius .25 height .3. Arms: BoxGeometry(1.8,.15,.25) positioned x? Need fork extends toward escape and balance. Let's orient along z. Use two arms from center to z ±1.2, with slot. Could create shape extruded. Use Shape:
```
shape.moveTo(-0.2,-1.4); lineTo(0.2,-1.4); lineTo(0.2,-0.3); lineTo(0.8,-0.3); lineTo(0.8,0.3); lineTo(0.2,0.3); lineTo(0.2,1.4); lineTo(-0.2,1.4); lineTo(-0.2,0.3); lineTo(-0.8,0.3); lineTo(-0.8,-0.3); lineTo(-0.2,-0.3); close
```
This is a fork with two arms? Maybe. Extrude .18. Rotate -PI/2. Add ruby stones at ends: small boxes at (0,0,±1.2) maybe. Group rotates. Add to parts. Need pallet stones as child meshes named pallet_stone_1/2. Good.
- Position pallet at (8.7,1.9,0.7). The fork should point toward escape (z+3.8) and balance (z-3.7). Length 1.4 not enough. Use length 2.2. Shape z ±2.2. Good. But might overlap. Fine.

Need escape wheel at (8.65,2.3,4.5) radius .75. Pallet at (8.7,1.9,0.7), distance 3.8. Fork length 2.2, not reaching escape. Need pallet closer to escape, maybe (8.7,2.0,2.2). Distance to escape 2.3, to balance 5.2. Fork length 2.2 reaches escape, balance not. Real pallet fork between escape and balance, with fork slot toward balance. Balance at z=-3, distance 5.2 too far. Move balance closer: balance at (8.5,0.0?) But fourth/escape at z4.5. Need balance near pallet. Put balance at (8.5,-1.0), pallet at (8.7,1.8), escape at 4.5. Distances: pallet-escape 2.7, pallet-balance 2.8. Fork length 2.2 each side, good. Balance radius 2.8 may overlap fourth? Balance at (8.5,-1), radius 2.8 extends z -3.8 to 1.8, x 5.7 to 11.3. Fourth at (4.25,4.5) far. Escape at (8.65,4.5) distance 5.5, no overlap. Good. Main plate radius 18.5. Set balance (8.5,-1.0). Pallet (8.7,1.8). Escape (8.65,4.5). Fork length 2.4. Good. Balance cock at (8.5,-1.0). Hairspring stud at x+2.2 =10.7, z=-1.0. Good.

Need labels positions. Use target positions.

Need main plate shape maybe circle with cutouts? Use CylinderGeometry. But perlage texture on cylinder side weird. Could use `CylinderGeometry(18.5,18.5,1.2,128,1,false)` with material. Top at y=-0.6? Position y=-1.2? Cylinder centered at y=0, height 1.2. Set position y=-1.2 -> top -0.6. Wheels at y=0.4 etc. Good. Add main_plate mesh. Maybe add a raised rim torus at radius 18.2. Name main_plate_rim. Add.

Need bridges at y=2.2. But balance cock at y=2.3. Need screws on top y=2.5. Jewels at y maybe 2.4. Need labels.

Need `parts` array includes all. Need at least 40. Count:
main_plate, main_plate_rim, barrel_bridge, train_bridge, balance_cock, pallet_bridge, engraving (7)
mainspring_barrel, mainspring, arbor, ratchet_wheel, click (5=12)
center_wheel, center_pinion, third_wheel, third_pinion, fourth_wheel, fourth_pinion, escape_wheel, escape_pinion (8=20)
pallet_fork, balance_wheel, hairspring, stud, balance_cock already, crown, stem, setting_lever (8=28)
cannon_pinion, minute_wheel, minute_wheel_pinion, hour_wheel (4=32)
jewel_1..17 (17=49)
screws 8 (57)
hands 3 (60)
Maybe seconds ring. Good >40.

Need unique names. Ensure no duplicates. For screws names screw_1... etc. Jewels unique. Bridge names. Good.

Need `parts` array of Object3D. For groups, add. For meshes, add. Need each has name non-empty. For child meshes not in parts but unique names too. Fine.

Need set `userData.assembled` for all parts after creation. But if parts include groups with children, position. Need compute explode offsets after all. For each part, `part.userData.assembled = part.position.clone();` But if part is child of scene, position local = world. Good. Need if part has parent group? We add all top-level to scene. For balance group top-level. Good. For screws maybe top-level. For child meshes inside groups, not in parts. Fine.

Need applyExplode:
```
function applyExplode(f:number) {
 const clamped = Math.max(0, Math.min(1,f));
 for (const part of parts) {
   const a = part.userData.assembled as THREE.Vector3;
   const off = part.userData.explodeOffset as THREE.Vector3;
   part.position.copy(a).addScaledVector(off, clamped);
 }
}
```
Need if part is group with rotation, position. Good.

Need compute offsets:
```
const center = new THREE.Vector3(1.5,0,0.5);
parts.forEach((part,i)=>{
 const p = part.position;
 const radial = new THREE.Vector3(p.x-center.x,0,p.z-center.z);
 if (radial.lengthSq()<0.04) { const a=i*2.399; radial.set(Math.cos(a),0,Math.sin(a)).multiplyScalar(0.6); }
 radial.normalize();
 const lift = 2.0 + (i%7)*1.1;
 const off = radial.multiplyScalar(7.5 + (i%4)*1.2).add(new THREE.Vector3(0,lift,0));
 part.userData.explodeOffset=off;
});
```
But for parts at same axis, radial same, lift different. Good. For main plate at center? main_plate position (0,-1.2,0), radial fallback. It will move. Fine. For screws on bridges, radial. Good.

Need E key:
```
window.addEventListener('keydown', (e)=>{ if(e.key==='e'||e.key==='E'){ toggleExplode(); } if(e.key==='p'...) });
```
Button:
```
const btn = document.createElement('button'); btn.textContent='Explode (E)'; ...
btn.addEventListener('click', toggleExplode);
```
Need maybe pause button. Add second button "Pause". Requirement only E and button animate. Add pause button okay. Need button style. Use `document.body.appendChild`. Ensure canvas appended first? Button after.

Need animation of explode:
```
let explodeCurrent=0, explodeTarget=0;
function toggleExplode(){ explodeTarget = explodeTarget > 0.5 ? 0 : 1; btn.textContent = ...}
function updateExplode(dt){
 if (Math.abs(explodeCurrent-explodeTarget)>1e-4) {
   const dir = Math.sign(explodeTarget-explodeCurrent);
   explodeCurrent += dir * Math.min(Math.abs(explodeTarget-explodeCurrent), dt*1.8);
   applyExplode(explodeCurrent);
 }
}
```
Public `explode(f)` sets current/target and apply. Need if f outside clamp.

Need paused render loop. If paused, still update explode animation? Requirement when paused render loop must not call step; keeps rendering. Explode animation can continue? Probably yes. We'll update explode regardless. Good.

Need `state()` exact. Use `const k = Math.floor(5 * t);` Potential floating precision at beats. If t large, 5*t maybe. Fine. `tau = k/5`. `balance = 1.2*Math.PI*Math.sin(2*Math.PI*2.5*t)`. `pallet = 0.2 * (k % 2 === 0 ? 1 : -1)`. For negative k? t nonnegative. Good.
Need `fourth = 2*Math.PI*tau/60`. `third = -fourth * train.fourth.pinion / train.third.teeth`. `center = 2*Math.PI*tau/3600`. `barrel = -center * train.center.pinion / train.barrel.teeth`. `second=fourth`, `minute=center`, `hour=minute/12`.
Need maybe `escape = -k * 2*Math.PI/30`.
Return object.

Need `step(dt)` if dt not finite? Could ignore. `t += Math.max(0, dt)`. For large. Good.

Need `reset()` sets t=0; maybe set all rotations to 0? We can call applyState(state()) but pallet .2. Could also set `explodeCurrent`? no. Need "every angle to 0" maybe set rotating objects rotation.y=0 and hairspring update 0. But then next frame state applies. We can do:
```
t=0;
for (const obj of allRotating) obj.rotation.y=0;
updateHairspring(0);
```
But state at t=0 pallet .2; next frame. Fine. Could set pallet 0? Not exact. We'll just t=0 and apply state. Hmm.

Need `window.__watch` type. Could define interface WatchAPI. But using any. Need `parts` property. `paused` mutable. Use object literal:
```
const watch = {
 parts,
 paused: false,
 reset,
 step,
 state,
 explode: applyExplode,
};
(window as any).__watch = watch;
```
Type of `state` function. Fine.

Need `window.__scene`, etc after creation. Set before loop. `(window as any).__ready = false` initially? Requirement after first frame set true. Set false. Good.

Need `renderer.setAnimationLoop`. Use `const clock = new THREE.Clock();` In loop:
```
const dt = Math.min(clock.getDelta(), 1/30);
if (!watch.paused) watch.step(dt);
const s = watch.state();
applyState(s);
updateHairspring(s.balance);
updateLabels();
updateExplode(dt);
controls.update();
composer.render();
if (!(window as any).__ready) { (window as any).__ready = true; }
```
Need first frame rendered. Good. But if composer uses BokehPass, first render. Fine.

Need BokehPass focus. Could set `bokehPass.uniforms['focus'].value = camera.position.distanceTo(controls.target);` But BokehPass has `uniforms`? In three BokehPass has `uniforms` property? It extends Pass, has `uniforms` maybe. Types? Could avoid updating. Set params focus 45, aperture 0.0001, maxblur 0.01. Need shallow DOF. Use `new BokehPass(scene, camera, { focus: 45, aperture: 0.00015, maxblur: 0.01 });` Might be too blurry. Use aperture 0.00005. Need output. Add OutputPass. But BokehPass may render scene itself? RenderPass then BokehPass. BokehPass uses scene and camera to render depth? It needs readBuffer. Fine.

Potential issue BokehPass with WebGLRenderer and tone mapping. OutputPass. Good.

Need import OutputPass path. `three/addons/postprocessing/OutputPass.js`. Types likely.

Need `composer.setSize` on resize. `bokehPass.setSize`? composer handles passes. Need camera aspect. Renderer size. Good.

Need `renderer.setPixelRatio` maybe composer uses. Fine.

Need `RoomEnvironment` usage:
```
const pmrem = new THREE.PMREMGenerator(renderer);
const envScene = new RoomEnvironment();
const envMap = pmrem.fromScene(envScene, 0.04).texture;
scene.environment = envMap;
envScene.dispose? RoomEnvironment has dispose? It extends Scene with dispose method? In three, RoomEnvironment has dispose(). Could call `envScene.dispose();` Types maybe. To avoid type issue, don't dispose. pmrem.dispose after? If dispose envMap? Keep. `pmrem.dispose();` okay. But if dispose generator, texture remains. Fine.
```
Need `RoomEnvironment` constructor maybe takes renderer? In older versions `new RoomEnvironment()`; in newer `new RoomEnvironment()` still. Good.

Need materials. Use `MeshPhysicalMaterial` for metals. For steel wheels maybe `MeshStandardMaterial`? Requirement physically based, metalness with env. Use MeshPhysicalMaterial for all. Could be heavy but okay.

Need gear material: steel polished. `new THREE.MeshPhysicalMaterial({ color:0xc9ced6, metalness:1, roughness:0.18, clearcoat:0.4, clearcoatRoughness:0.15, envMapIntensity:1.4 })`. Brass for barrel? `brassMat`. Gold for chatons. Ruby `MeshPhysicalMaterial({ color:0x9b0010, metalness:0, roughness:0.08, transmission:0.65, thickness:0.4, ior:1.76, clearcoat:1, clearcoatRoughness:0.05, transparent:true, opacity:0.95 })`. Need transmission requires renderer? fine.

Need heat-blued screws: `MeshPhysicalMaterial({ color:0x1b3a7a, metalness:1, roughness:0.2, clearcoat:0.5 })`. Slot black.

Need mainspring/hairspring blued steel: color 0x2a4f8f, metalness 1, roughness .25.

Need engraving material: MeshBasicMaterial map, transparent true, depthWrite false, color 0xffffff. The canvas text dark. On metal, dark text. Good.

Need labels: SpriteMaterial with map, transparent, depthTest false, depthWrite false. Scale. Need renderOrder high. Add to scene. `sprite.center.set(0.5,0)`. Position offset. Need update.

Need create label canvas:
```
function makeLabelSprite(text:string): THREE.Sprite {
 const canvas=document.createElement('canvas'); canvas.width=512; canvas.height=128;
 const ctx=canvas.getContext('2d')!;
 ctx.fillStyle='rgba(0,0,0,0.65)'; roundRect...
 ctx.font='bold 44px Arial'; ...
 const tex=new THREE.CanvasTexture(canvas); tex.colorSpace=THREE.SRGBColorSpace;
 const mat=new THREE.SpriteMaterial({map:tex, transparent:true, depthTest:false, depthWrite:false});
 const sprite=new THREE.Sprite(mat); sprite.scale.set(4.5,1.125,1); sprite.renderOrder=10;
 return sprite;
}
```
Need roundRect maybe not supported? Use ctx.beginPath(); ctx.roundRect? CanvasRenderingContext2D.roundRect may not be in TS lib? It is in newer. To avoid, use fillRect. Fine.

Need labels for main parts: barrel, center, third, fourth, escape, balance, pallet, crown, main plate, bridges maybe. "near each main part". We'll add 10 labels. Need target object. For parts that are groups/meshes. Use `addLabel(text, target, offset)`. Store. In update, `sprite.position.copy(target.position).add(offset)` but target may be child? All top-level. For main plate target position. Good. For labels, if target rotates, position unchanged. Good. For balance group position. Good. For pallet group. Good. For crown. Good.

Need labels not in parts. Fine.

Need maybe label text "BARREL", "CENTER", etc. Use canvas.

Need `updateLabels` each frame. If target is part and exploded, position updated. Good.

Need `applyState` with references. Need define variables:
```
let barrelMesh: THREE.Mesh;
let centerWheel: THREE.Mesh; ...
```
Strict property initialization? Use `let` and assign in functions. TS strict may complain used before assigned? If declared `let centerWheel: THREE.Mesh;` and used in applyState before assignment? Function called after assignment. TS may not complain for variables? It might "Variable 'centerWheel' is used before being assigned" if used in function? Definite assignment analysis for local variables in closures? It may not. To be safe use `let centerWheel: THREE.Mesh | null = null;` and in applyState `if (centerWheel) centerWheel.rotation.y=...`. But many. Or use object `const rot: Record<string, THREE.Object3D> = {};` and assign. Then applyState uses `rot.centerWheel`. That avoids. Use `const rot: { [key: string]: THREE.Object3D } = {};`. Set `rot.centerWheel = wheel;`. In applyState:
```
const setRot = (name:string, angle:number) => { const o=rot[name]; if(o) o.rotation.y=angle; };
```
Good. For hairspring update separate. For mainspring maybe rot.mainspring.

Need build functions return mesh and add to rot. Use helper `registerPart(obj, name, rotKey?)`.
But parts need userData. We can create and push.

Let's outline code structure:

1. Imports.
2. Setup renderer, scene, camera, controls, env, lights, composer.
3. Materials and textures.
4. Data constants.
5. Helper geometry functions.
6. Build parts.
7. Setup parts userData/explode.
8. Labels.
9. Watch API and state.
10. Animation loop, resize, events.

Need be careful with order: materials need renderer for env? env map after renderer. Textures use document. Fine.

Let's write code in detail.

Potential strict issues:
- `CanvasRenderingContext2D` getContext may return null. Use `!`.
- `THREE.CanvasTexture` colorSpace property. Good.
- `MeshPhysicalMaterial` parameters `transmission` etc. Good.
- `THREE.ExtrudeGeometry` options `bevelSegments`. Good.
- `THREE.Shape` holes type `THREE.Path[]`. Good.
- `geometry.rotateX` exists.
- `TorusGeometry` etc.
- `SpriteMaterial` map.
- `BokehPass` params type maybe `{ focus?: number; aperture?: number; maxblur?: number; }`. Good.
- `OutputPass` constructor no args.
- `EffectComposer` setSize.
- `renderer.outputColorSpace` exists.
- `scene.environment` type Texture.
- `PMREMGenerator.fromScene` returns WebGLRenderTarget. `.texture`.
- `RoomEnvironment` maybe constructor requires renderer? Let's check three examples: `const environment = new RoomEnvironment(); const pmremGenerator = new THREE.PMREMGenerator(renderer); scene.environment = pmremGenerator.fromScene(environment).texture;` Good.
- `OrbitControls` import path. Good.
- `window.addEventListener('keydown', (event: KeyboardEvent) => ...)`.
- `document.body.appendChild`.
- `renderer.domElement` style.
- `renderer.setAnimationLoop` callback no args. Good.
- `THREE.Clock` getDelta.

Need create shape for gear. Let's write:

```
function makeGearGeometry(teeth: number, pitchRadius: number, module: number, thickness: number, spokes: number, bore: number): THREE.ExtrudeGeometry {
  const shape = new THREE.Shape();
  const rootR = Math.max(0.08, pitchRadius - module * 1.05);
  const tipR = pitchRadius + module * 0.85;
  const step = (Math.PI * 2) / teeth;
  const pts: THREE.Vector2[] = [];
  for (let i = 0; i < teeth; i++) {
    const a = i * step;
    pts.push(new THREE.Vector2(Math.cos(a - step * 0.5) * rootR, Math.sin(a - step * 0.5) * rootR));
    pts.push(new THREE.Vector2(Math.cos(a - step * 0.27) * tipR, Math.sin(a - step * 0.27) * tipR));
    pts.push(new THREE.Vector2(Math.cos(a + step * 0.27) * tipR, Math.sin(a + step * 0.27) * tipR));
    pts.push(new THREE.Vector2(Math.cos(a + step * 0.5) * rootR, Math.sin(a + step * 0.5) * rootR));
  }
  shape.moveTo(pts[0].x, pts[0].y);
  for (let i=1; i<pts.length; i++) shape.lineTo(pts[i].x, pts[i].y);
  shape.closePath();
  // bore
  if (bore > 0) { const hole = new THREE.Path(); hole.absarc(0,0,bore,0,Math.PI*2,true); shape.holes.push(hole); }
  // spokes holes
  if (spokes > 0 && pitchRadius > 1.0) {
    const holeR = Math.min(pitchRadius * 0.22, (pitchRadius - bore) * 0.35);
    const ringR = pitchRadius * 0.55;
    for (let i=0; i<spokes; i++) {
      const a = (i / spokes) * Math.PI * 2 + Math.PI / spokes;
      const hole = new THREE.Path();
      hole.absarc(Math.cos(a)*ringR, Math.sin(a)*ringR, holeR, 0, Math.PI*2, true);
      shape.holes.push(hole);
    }
  }
  const geo = new THREE.ExtrudeGeometry(shape, { depth: thickness, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 1, curveSegments: 10, steps: 1 });
  geo.rotateX(-Math.PI/2);
  geo.computeVertexNormals();
  return geo;
}
```
Need if teeth small and holeR too big? For escape pitch .75, spokes maybe 0. For barrel 3.6, holeR min(.792, (3.6-.12)*.35=1.218) -> .792. ringR 1.98. Good. Center 4, hole .88, ring 2.2. Good. Third 3.75. Fourth 4. Hour wheel ring with bore 1.2, spokes 0. Good. Minute wheel 2.25, spokes 5, holeR min(.495, (2.25-.12)*.35=.745)=.495, ring 1.237. Good. Cannon .75, spokes 0. Pinions 0.

Need gear teeth profile with duplicate root points at boundaries. Shape may have zero-length segments? At i, last root at a+0.5 step; next first root at (i+1)a -0.5 = a+0.5, duplicate. `lineTo` duplicate okay. Could cause triangulation issues? Maybe. Better use 3 points per tooth? root at a-0.5, tip at a, root at a+0.5. That gives triangular teeth. Use 4 with duplicate. Could avoid duplicate by not adding root end? Use points: root start, tip start, tip end, then next root start. The root end is next root start. So for each tooth add 3 points: root at a-0.5, tip at a-0.25, tip at a+0.25. Then next root at a+0.5. At end close to first. That is 3*teeth. Let's do:
```
for i:
 a=i*step
 pts.push(root at a-step*0.5)
 pts.push(tip at a-step*0.25)
 pts.push(tip at a+step*0.25)
```
Then close. This yields root valley between teeth. Good. For 15 teeth. Fine.

Need hole path orientation. `absarc(..., true)` clockwise. Good.

Need create `makeRingGear`? Use makeGearGeometry with bore large.

Need create `makeSpiralRibbon`:
```
function makeSpiralGeometry(turns:number, r0:number, r1:number, width:number, segments:number): {geometry: THREE.BufferGeometry; update:(angle:number)=>void} 
```
But need update hairspring. Could create generic and return update. For mainspring static maybe use same but no update. Need positions.

Implementation:
```
function createSpiralRibbon(turns, r0, r1, width, segments, material): { mesh: THREE.Mesh; update: (angle:number)=>void } {
 const geo = new THREE.BufferGeometry();
 const count = (segments+1)*2;
 const pos = new Float32Array(count*3);
 const uvs = new Float32Array(count*2);
 const indices: number[] = [];
 for i 0..segments:
   for side 0..1:
      idx=(i*2+side)
      uvs...
   if i<segments:
      const a=i*2, b=i*2+1, c=(i+1)*2, d=(i+1)*2+1;
      indices.push(a,c,b, b,c,d); // orientation?
 geo.setAttribute('position', new THREE.BufferAttribute(pos,3));
 geo.setAttribute('uv', new THREE.BufferAttribute(uvs,2));
 geo.setIndex(indices);
 const mesh = new THREE.Mesh(geo, material);
 const update = (angle:number) => {
   const attr = geo.getAttribute('position') as THREE.BufferAttribute;
   for i...
     const u=i/segments;
     const theta = turns*Math.PI*2*u + angle*(1-u);
     const r = r0 + (r1-r0)*u;
     const w = width * (0.7 + 0.3*u); // maybe
     for side...
       const rr = r + (side===0 ? -w/2 : w/2);
       attr.setXYZ(i*2+side, Math.cos(theta)*rr, 0, Math.sin(theta)*rr);
   attr.needsUpdate = true;
   geo.computeVertexNormals();
   geo.computeBoundingSphere();
 };
 update(0);
 return {mesh, update};
}
```
Need y coordinate 0; mesh position y. For mainspring maybe width .06. Hairspring width .035. The ribbon lies flat. Material side DoubleSide. Good.

Need create `makeHandGeometry`:
```
function makeHandGeometry(length:number, width:number, tail:number, thickness:number): THREE.ExtrudeGeometry {
 const shape = new THREE.Shape();
 shape.moveTo(-tail, -width*0.5);
 shape.lineTo(length*0.75, -width*0.5);
 shape.lineTo(length, 0);
 shape.lineTo(length*0.75, width*0.5);
 shape.lineTo(-tail, width*0.5);
 shape.lineTo(-tail*0.8, 0);
 shape.closePath();
 const geo = new THREE.ExtrudeGeometry(shape, {depth:thickness, bevelEnabled:false});
 geo.rotateX(-Math.PI/2);
 return geo;
}
```
Need tail negative? If tail positive, start at -tail. Good. Add counterweight circle? Could add small cylinder at tail as child. But part mesh. Fine.

Need create screw:
```
function makeScrew(name:string, x:number,y:number,z:number, scale=1): THREE.Group {
 const g = new THREE.Group(); g.name=name; g.position.set(x,y,z);
 const head = new THREE.Mesh(new THREE.CylinderGeometry(0.32*scale,0.32*scale,0.16*scale,20), bluedMat);
 head.position.y=0.08*scale; g.add(head);
 const slot = new THREE.Mesh(new THREE.BoxGeometry(0.48*scale,0.04*scale,0.08*scale), blackMat);
 slot.position.y=0.17*scale; g.add(slot);
 return g;
}
```
Need cylinder axis y. Good. Add to parts. For screws on bridges y=2.45. For balance cock y=2.55. Need unique names. Use array.

Need create jewel:
```
function makeJewel(name, x,y,z, scale=1) {
 const group = new THREE.Group(); group.name=name; group.position.set(x,y,z);
 const chaton = new THREE.Mesh(new THREE.TorusGeometry(0.22*scale,0.06*scale,8,20), goldMat); chaton.rotation.x=Math.PI/2; group.add(chaton);
 const ruby = new THREE.Mesh(new THREE.CylinderGeometry(0.16*scale,0.16*scale,0.08*scale,16), rubyMat); ruby.position.y=0.02; group.add(ruby);
 return group;
}
```
But requirement jewels named jewel_1... as Object3D. Group named jewel_1. It contains ruby and chaton. At least separate meshes. Good. But "jewels in red" group has red child. Fine. Could make ruby mesh named jewel_1 and chaton child? But then group not. Simpler group. Need 17. Add to parts. Unique names. Good. Position at pivots. Need y. For each.

Need main plate with perlage. CylinderGeometry material map. But CylinderGeometry UV for top cap? It maps circular. Fine. Use `new THREE.CylinderGeometry(18.5,18.5,1.2,128,1,false)`. Material `plateMat`. Position y=-1.2. Add. Add rim torus at y=-0.55 radius 18.2 tube .25, rotate x=PI/2. Name main_plate_rim. Add.

Need bridges. Helper `makeBridge(name, shape, y, material)`:
```
const geo = new THREE.ExtrudeGeometry(shape, {depth:0.45, bevelEnabled:true, bevelThickness:0.08, bevelSize:0.08, bevelSegments:2, curveSegments:16});
geo.rotateX(-Math.PI/2);
const mesh = new THREE.Mesh(geo, material); mesh.name=name; mesh.position.y=y; return mesh;
```
But shape coordinates in XY, after rotate shape y -> -z. If we define shape in x,z coordinates, need use shape y = -z? To place at desired z, if shape centered at (x,z), after rotate z' = -shapeY. So if shape centered at (x, -z)? Let's define shape in local XY with y coordinate representing -z. For a bridge centered at (cx,cz), create rounded rect centered at (0,0), then mesh.position.set(cx,y,cz). Then shape local y maps to -z, but centered, orientation mirrored. Fine. Holes local positions need y = -(holeZ - cz)? If local shape centered, a hole at local (dx, dy) maps to world z = cz - dy. To place hole at world (hx,hz), local dy = -(hz-cz). We'll handle. For simple bridges, holes at local (0,0) for center. For train bridge with holes at third/fourth/escape, local x = hx-cx, local y = -(hz-cz). Good.

`roundedRectShape(w,h,r)`:
```
const s = new THREE.Shape();
const x=-w/2, y=-h/2;
s.moveTo(x+r,y);
s.lineTo(x+w-r,y); s.quadraticCurveTo(x+w,y,x+w,y+r); ...
```
Need close.

Bridge shapes:
- barrel_bridge: rounded rect 9.5 x 4.2 at center (-4.2,0), y=2.2. Hole at local (0,0) radius .7 for arbor? But ratchet at y=2.5 above. Add hole. Maybe also hole at local (-?).
- train_bridge: rounded rect 10.5 x 4.4 at center (4.3,4.5), y=2.2. Holes at third (0,4.5) local (-4.3,0), fourth (4.25,4.5) local (-0.05,0), escape (8.65,4.5) local (4.35,0). Radius .55. But bridge width 4.4, holes. Good.
- balance_cock: rounded rect 3.4 x 5.2 at center (8.5,-1.0), y=2.3. Hole at local (0,0) radius .55. But balance center. Add maybe arm. Good.
- pallet_bridge: rounded rect 2.8 x 2.8 at (8.7,1.8), y=2.15. Hole at center .4.
Need maybe `barrel_bridge` covers ratchet? Ratchet at y=2.5 above. Good.

Need engraving plane on train bridge. Position (4.3,2.46,4.5) maybe. PlaneGeometry(7.5,1.5). Rotate -PI/2. But text orientation: plane local x maps world x, local y maps world -z. Text reads along x. Good. Add mesh name engraving. Material map. Need canvas text. Use `makeEngravingTexture`. Draw text centered. Color dark brown/black. Maybe use `ctx.fillStyle='rgba(20,15,10,0.9)'`. Since plane transparent, text only. Use `MeshBasicMaterial({map, transparent:true, depthWrite:false, polygonOffset:true, polygonOffsetFactor:-1})`. Good.

Need labels. `addLabel` after parts. Need target. For main plate target mainPlate. For barrel target barrelMesh. For center target centerWheel. For third etc. For balance target balanceGroup. For pallet target palletGroup. For crown target crown. For train bridge target trainBridge. For balance cock. Maybe 11 labels. Need label offset y=1.2. For parts at y, label above. Use offset (0,1.4,0). For main plate maybe (0,1.0,0). Good.

Need `updateLabels`: `for (const l of labels) { l.sprite.position.copy(l.target.position).add(l.offset); }` But if target is mesh with geometry rotated, position. Good. For target group. Need if target is child? no.

Need maybe labels overlap. Fine.

Need scene background. `scene.background = new THREE.Color(0x050505);` Maybe add a large dark ground plane? Not necessary. Could add a circular pedestal? But movement floats. Add a subtle ground plane at y=-2.0 with dark material to catch shadow. But main plate at -1.2, ground -2.0. Use `CircleGeometry(30)` rotate -PI/2, MeshStandardMaterial color 0x050505 roughness .8. Name not part. Receive shadow. Good. But background dark. Add.

Need shadows. Traverse scene after build:
```
scene.traverse(obj => { if ((obj as THREE.Mesh).isMesh) { obj.castShadow=true; obj.receiveShadow=true; }});
```
But ground receive. Jewels cast. Fine. Transparent maybe.

Need environment map. Set scene.environment. Maybe `scene.environmentIntensity = 0.9;` property exists in r163? To avoid TS, set materials envMapIntensity. Scene environment enough.

Need renderer physically correct? `renderer.useLegacyLights = false;` property maybe removed. Avoid.

Need color management. `THREE.ColorManagement.enabled = true;` default. Fine.

Need `renderer.toneMappingExposure`. Good.

Need `BokehPass` focus. Could set `bokehPass.uniforms['focus'].value` but type maybe. Avoid. Use params.

Need `composer` with `OutputPass`. In three r160, OutputPass applies tone mapping and color space. If renderer toneMapping set, OutputPass uses renderer. Good. But RenderPass renders scene with renderer toneMapping? It may apply. OutputPass may double? Usually OutputPass is used. Fine.

Potential issue BokehPass requires `renderer` and scene; with OutputPass. Good.

Need resize:
```
window.addEventListener('resize', () => {
 const w=window.innerWidth, h=window.innerHeight;
 camera.aspect=w/h; camera.updateProjectionMatrix();
 renderer.setSize(w,h);
 composer.setSize(w,h);
});
```
Need renderer pixel ratio maybe update? no.

Need `renderer.setAnimationLoop`. Good.

Need `window.__ready` after first frame. Use `let firstFrame = true;` in loop after composer.render if firstFrame set true. But if composer render throws? no.

Need `window.__scene`, etc set after creation. Set before loop.

Need test maybe expects `window.__watch.parts` array and names. Ensure `parts` includes all required names exactly:
- mainspring_barrel yes
- mainspring yes
- arbor yes
- center_wheel yes
- third_wheel yes
- fourth_wheel yes
- escape_wheel yes
- their pinions: center_pinion, third_pinion, fourth_pinion, escape_pinion. Good.
- pallet_fork yes
- balance_wheel yes
- hairspring yes
- balance_cock yes
- stud yes
- crown yes
- stem yes
- setting_lever yes
- click yes
- ratchet_wheel yes
- cannon_pinion yes
- hour_wheel yes
- minute_wheel yes
- jewel_1...jewel_17 yes
- main plate: main_plate yes
- bridges: barrel_bridge, train_bridge, balance_cock (also balance_cock), pallet_bridge. Good.
- screws: screw_1... yes.
At least 40. Good.

Need maybe `mainspring_barrel` as mesh with gear geometry. Name exact. Good. `mainspring` mesh. `arbor` mesh. `center_wheel` mesh. Good.

Need userData for train wheels. Set on wheel meshes:
```
wheel.userData = { teeth, pinion: pinionTeeth, radius, pinionRadius };
```
But `pinion` property name conflicts? fine. For barrel userData teeth 72 pinion? center pinion? The barrel's own pinion? It has no pinion? Requirement each train wheel stores data. Barrel maybe. Set barrel.userData = { teeth:72, pinion:0, radius:3.6, pinionRadius:0 }. But barrel has no pinion. Could set pinion 0. For center etc. Good.

Need pinion meshes maybe userData too? Not necessary. But maybe set.

Need create wheel pairs. Function:
```
function addWheelPair(name:string, teeth:number, pinionTeeth:number, radius:number, pinionRadius:number, x:number,z:number, wheelY:number, pinionY:number, spokes:number, wheelMat:THREE.Material, pinionMat:THREE.Material): {wheel:THREE.Mesh; pinion:THREE.Mesh} {
 const wheel = new THREE.Mesh(makeGearGeometry(teeth, radius, 0.1, 0.28, spokes, 0.12), wheelMat);
 wheel.name=name; wheel.position.set(x,wheelY,z); wheel.userData={teeth,pinion:pinionTeeth,radius,pinionRadius};
 const pinion = new THREE.Mesh(makeGearGeometry(pinionTeeth, pinionRadius, 0.1, 0.34, 0, 0.07), pinionMat);
 pinion.name = name.replace('_wheel','_pinion'); // center_wheel -> center_pinion
 pinion.position.set(x,pinionY,z);
 pinion.userData={teeth:pinionTeeth,pinion:0,radius:pinionRadius,pinionRadius:0}; // maybe
 scene.add(wheel,pinion); parts.push(wheel,pinion);
 return {wheel,pinion};
}
```
Need names: center_wheel -> center_pinion. third_wheel -> third_pinion. fourth_wheel -> fourth_pinion. escape_wheel -> escape_pinion. Good. For barrel no pair. For minute wheel pinion custom.

Need wheel thickness .28. Pinion thickness .34. Heights:
barrel y=0.4, center pinion y=0.4. center wheel y=0.9, third pinion y=0.9. third wheel y=1.4, fourth pinion y=1.4. fourth wheel y=1.9, escape pinion y=1.9. escape wheel y=2.3. Good.
Need center wheel at y=0.9, but center pinion at y=0.4. Same axis. Both rotate s.center. Good.
Need barrel mesh at y=0.4. Center pinion at y=0.4. They mesh at same y. Good.
Need center wheel at y=0.9 and third pinion at y=0.9. Good.
Need third wheel y=1.4 and fourth pinion y=1.4. Good.
Need fourth wheel y=1.9 and escape pinion y=1.9. Good.
Need escape wheel y=2.3, pallet at y=2.3? Set pallet y=2.3. Balance y=0.8. Hairspring y=1.2. Balance cock y=2.3. Good.

Need create barrel:
```
const barrel = new THREE.Mesh(makeGearGeometry(72,3.6,0.1,0.35,6,0.12), brassMat);
barrel.name='mainspring_barrel'; barrel.position.set(-4.2,0.4,0); barrel.userData={teeth:72,pinion:0,radius:3.6,pinionRadius:0};
scene.add(barrel); parts.push(barrel);
```
Need maybe add rim ring child:
```
const rim = new THREE.Mesh(new THREE.TorusGeometry(3.35,0.12,8,64), brassMat); rim.rotation.x=Math.PI/2; rim.position.y=0.2; rim.name='barrel_rim'; barrel.add(rim);
```
But child position relative to barrel mesh. Barrel mesh geometry extends y 0..0.35; child y=0.2. Good. Name unique. Not in parts. Fine.

Need mainspring at y=0.8. Create spiral. Add to scene. `mainspring.mesh.name='mainspring'; mainspring.mesh.position.set(-4.2,0.8,0);` Add parts. Maybe rotate with barrel? In applyState set `rot.mainspring.rotation.y = s.barrel * 0.15`? But mainspring mesh rotation around its center. Fine. But if it rotates, outer end moves, not attached. Could leave static. But requirement mainspring drives. Visual okay. Maybe set rotation.y = s.barrel * 0.05. Not necessary. We'll set to s.barrel * 0.2? Hmm. Better static to show spiral. The barrel rotates around it. Fine.

Need arbor at barrel axis y=1.5. Cylinder height 3.0. Add.

Need ratchet wheel at y=2.55. Gear 40 radius 2.0, spokes 5, bore .15. Add. Static. But if barrel rotates, ratchet fixed. Good.

Need click. Create group? Use mesh box. `const click = new THREE.Mesh(new THREE.BoxGeometry(1.8,0.18,0.45), steelMat); click.name='click'; click.position.set(-2.2,2.65,1.2); click.rotation.y = -0.5;` Add. Maybe add a small spring as child? Not needed.

Need setting lever. Use shape maybe. `new THREE.Mesh(new THREE.BoxGeometry(2.2,0.25,0.6), steelMat)` position (15.2,1.2,-1.2), rotation.y=-0.3. Name setting_lever. Add.

Need crown/stem. Crown cylinder axis x. `const crownGeo = new THREE.CylinderGeometry(1.1,1.1,1.4,32); crownGeo.rotateZ(Math.PI/2);` Mesh position (20.0,1.2,0). Name crown. Add. Add knurling? Could add torus rings as children? Maybe not. Stem cylinder radius .22 height 4.0 axis x. `stemGeo.rotateZ(Math.PI/2)` position (17.8,1.2,0). Name stem. Add. Need crown at x=20.0, stem from 15.8 to19.8. Good.

Need motion works:
- cannon pinion at center y=2.8. Gear 15 radius .75, thickness .3. Name cannon_pinion. Add. It is at center axis. But center wheel at y=0.9, cannon at 2.8. Fine.
- minute wheel at (3.0,0) y=2.8. Gear 45 radius 2.25, spokes 5, bore .12. Name minute_wheel. Add. Pinion at same x,z y=3.2 gear 12 radius .6. Name minute_wheel_pinion. Add. Both rotate -s.minute/3.
- hour wheel at center y=3.2. Gear 48 radius 2.4, bore 1.2, spokes 0. Name hour_wheel. Add. Rotate s.hour. It is a ring. But gear with bore 1.2 and outer 2.4, thickness .25. Good. It may cover cannon pinion? y=3.2 above. Fine.
- hands at y=3.6/3.8. Hour hand length 4.2, minute 6.2. But hour wheel radius 2.4, minute hand length 6.2. Good. Second hand at fourth axis y=2.6 length 5.0. Add. Need maybe small seconds ring at fourth axis? Add `seconds_ring` torus radius 2.5 at y=2.45? But fourth wheel at y=1.9, second hand at 2.6. A ring could be on main plate? Not necessary. Could add `seconds_track` as torus at y=2.45, radius 2.6, thin. Name seconds_track. Add to parts. But not required. It adds realism. Use torus with dark material. But if at fourth axis, it might overlap. Fine.

Need balance group. Create:
```
const balanceGroup = new THREE.Group(); balanceGroup.name='balance_wheel'; balanceGroup.position.set(8.5,0.8,-1.0);
const rim = new THREE.Mesh(new THREE.TorusGeometry(2.8,0.18,12,64), steelMat); rim.rotation.x=Math.PI/2; balanceGroup.add(rim);
const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.35,0.35,0.5,20), steelMat); hub.position.y=0.1; balanceGroup.add(hub);
for i 0..2: spoke = new THREE.Mesh(new THREE.BoxGeometry(2.6,0.08,0.12), steelMat); spoke.position.set(0,0.05,0); spoke.rotation.y = i*Math.PI/3; balanceGroup.add(spoke); // box along x, rotate y
for i 0..7: screw = new THREE.Mesh(new THREE.CylinderGeometry(0.1,0.1,0.45,8), goldMat? steel); screw.position.set(cos*2.8,0,sin*2.8); screw.rotation.z=Math.PI/2? Need radial. Use cylinder axis y default; to make radial horizontal, rotate z=PI/2 then y angle? Simpler small cylinders vertical at rim, looks like screws. Use gold/steel. Add.
scene.add(balanceGroup); parts.push(balanceGroup);
```
Need child names unique: balance_rim, balance_hub, balance_spoke_1..3, balance_screw_1..8. Good. They are meshes. Balance group rotates. Hairspring separate.

Need hairspring at (8.5,1.2,-1.0). Create. Add. Need stud at (10.7,1.7,-1.0) maybe. But hairspring outer radius 2.2. Balance center 8.5, outer at 10.7. Stud cylinder height 1.0 from y=1.2 to2.2. Position y=1.7. Name stud. Add.

Need balance cock at (8.5,-1.0) y=2.3. It covers balance center. Add hole. Stud at x=10.7, z=-1.0, y=2.0. The cock width 3.4 (x 6.8-10.2) doesn't reach stud x10.7. Need cock extend to stud. Use rounded rect width 5.0, height 3.2 at center (9.3,-1.0)? But hole at balance center local (-0.8,0). Let's set balance_cock center (9.2,-1.0), width 5.2, height 3.2. Hole at local (-0.7,0) for balance. It extends to x=11.8, covers stud. Good. But balance wheel radius 2.8, cock covers center. Fine. Use shape. Add screw at (11.0,2.55,-1.0). Good.

Need pallet fork at (8.7,2.3,1.8). But balance at z=-1.0, escape at 4.5. Fork length 2.4. Good. It may overlap balance? distance 2.8, fork end at z=-0.6, balance rim at z=1.8? Balance center -1, radius 2.8 extends to 1.8. Fork end at -0.6 inside balance? The fork slot should engage balance staff, not rim. Fine.

Need pallet bridge at (8.7,2.15,1.8). It might cover fork. Add hole. Good.

Need jewels positions. Let's list 17:
1 barrel arbor top: (-4.2, 2.7, 0)
2 barrel arbor bottom: (-4.2, 0.1, 0) maybe.
3 center wheel top: (0,1.25,0)
4 center pinion bottom: (0,0.15,0)
5 third wheel top: (0,1.75,4.5)
6 third pinion bottom: (0,0.65,4.5)
7 fourth wheel top: (4.25,2.25,4.5)
8 fourth pinion bottom: (4.25,1.15,4.5)
9 escape wheel top: (8.65,2.65,4.5)
10 escape pinion bottom: (8.65,1.65,4.5)
11 pallet fork top: (8.7,2.55,1.8)
12 balance top: (8.5,2.1,-1.0)
13 balance bottom: (8.5,0.2,-1.0)
14 cannon pinion top: (0,3.1,0)
15 minute wheel top: (3.0,3.1,0)
16 hour wheel top: (0,3.5,0)
17 setting lever/ratchet? (15.2,1.5,-1.2) maybe. But jewel at setting lever not pivot. Could use ratchet wheel top (-4.2,2.8,0) but duplicate. Use click pivot (-2.2,2.8,1.2). Fine.
Need jewels at pivots. Good. Add chatons. For top jewels y. Some may be inside bridge. Fine. Use scale 1.0. For small pivots scale .8. Need unique names.

Need screws positions:
- barrel bridge: (-8.0,2.55,-1.5), (-0.5,2.55,1.5)
- train bridge: (0.0,2.55,2.5), (8.5,2.55,6.5)
- balance cock: (11.0,2.65,-1.0)
- pallet bridge: (7.5,2.5,2.8)
- main plate: (14.0,0.0,8.0), (-12.0,0.0,-6.0)
- maybe 8. Need y for main plate screws at y=-0.5? Main plate top -0.6, screw head y=-0.4. But if at y=0, floating. Use y=-0.45. Add. But screws on main plate not necessary. Use 8. Names screw_1...8. Add to parts.

Need main plate at y=-1.2 top -0.6. Wheels start y=0.4. There is gap. Fine.

Need bridges y=2.2. Wheels up to 2.3 escape. Bridge may intersect escape wheel? Train bridge at y=2.2, escape wheel at y=2.3, thickness .28 extends 2.3-2.58. Bridge depth .45 from 2.2 to2.65. It would intersect escape wheel. Need bridge above escape wheel or cutout. Set train bridge y=2.8? But then above escape. Balance cock y=2.8. Jewels top y=3.1. Motion works y=2.8-3.5. Bridge at 2.8 might conflict with cannon. Hmm. Real bridges above wheels. Set train bridge y=2.75, barrel bridge y=2.75, balance cock y=2.75, pallet bridge y=2.65. Escape wheel top 2.58, bridge bottom 2.75, okay. Ratchet at 2.55, barrel bridge at 2.75 would cover ratchet? Ratchet y=2.55 thickness .3 top 2.85, intersects. Put ratchet y=2.9 above barrel bridge? Real ratchet on top. Set barrel bridge y=2.55, ratchet y=2.9. But barrel bridge bottom 2.55, ratchet above. Good. Train bridge y=2.75. Balance cock y=2.75. Jewels top at 3.0. Motion works cannon at 2.8 may intersect train bridge? Cannon at center, train bridge at z4.5, no. Hour wheel at center y3.2. Fine. Balance cock at y2.75, balance top jewel 2.1? Actually balance at y0.8, top 2.1. Cock above. Good.
Need escape wheel y=2.3 top 2.58, train bridge y=2.75. Good.
Need pallet fork y=2.3, pallet bridge y=2.65. Good.
Need barrel bridge y=2.55, barrel wheel y0.4, ratchet y2.9. Good.
Need screws on bridges y=3.0. Jewels top y=3.0. Fine.

Need labels offset y=1.2 above target. For target y=2.75, label y=3.95. Fine.

Need camera target maybe (2,1,1). Position (18,42,32). Good.

Need main plate radius 18.5, crown at 20.0. Camera frames. Good.

Need `scene.add` all parts. In helper add. For groups, add. For labels, add.

Need `parts` array maybe includes `engraving` plane. It is a Mesh. Name engraving. Add. Good.

Need `window.__watch.parts` maybe should be array of Object3D. Good.

Need `reset` set t=0 and every angle to 0. Could maintain `let t=0;` and `function reset(){ t=0; for (const key in rot) rot[key].rotation.y=0; hairspringUpdate(0); }` But state at t=0 pallet .2. If test calls reset then state, expects t=0 and angles formula. They may check state().t=0. Fine. They may check rotations? Not. We can set all rot to 0. But then next frame state applies. Good.

Need `step(dt)` with large dt. `t += dt;` no clamp. Good.

Need `state()` uses `t`. Good.

Need `paused` property. In loop `if (!watch.paused) watch.step(dt);`. Good. But `watch` object defined before loop. Fine.

Need `explode(f)` function name conflicts with variable? Use `applyExplode`. In watch object `explode: applyExplode`. Good.

Need `window.__watch` maybe also `parts` and `paused`. Good.

Need `window.__ready` after first frame. Set false initially. Good.

Need no external assets. All canvas textures. Good.

Need maybe use `document.body.style.margin='0'` etc. Good.

Need code length large but okay.

Let's think about strict TS and Three types. Potential issues:
- `THREE.MeshPhysicalMaterial` `transmission` etc. fine.
- `THREE.ExtrudeGeometry` options `bevelSegments` etc. fine.
- `THREE.Shape` `holes` property type `Path[]`. fine.
- `THREE.Path.absarc` signature `(aX, aY, aRadius, aStartAngle, aEndAngle, aClockwise)`. fine.
- `THREE.BufferAttribute` `setXYZ`. fine.
- `geometry.getAttribute('position')` returns BufferAttribute | InterleavedBufferAttribute. Cast to BufferAttribute. fine.
- `geometry.setIndex(indices)` accepts number[]. fine.
- `THREE.SpriteMaterial` `depthTest` etc. fine.
- `THREE.CanvasTexture` `colorSpace`. fine.
- `ctx.roundRect` avoid.
- `RoomEnvironment` import. fine.
- `BokehPass` constructor params type maybe `BokehPassParams` with `focus`, `aperture`, `maxblur`. fine.
- `OutputPass` import. fine.
- `EffectComposer` `setSize`. fine.
- `renderer.setAnimationLoop` callback type `XRFrameRequestCallback`? It accepts `() => void`. fine.
- `window.addEventListener` key. fine.
- `document.createElement('button')` style. fine.
- `parts` type `THREE.Object3D[]`. When pushing Mesh/Group okay.
- `part.userData.assembled` any. fine.
- `rot` Record<string, THREE.Object3D>. fine.
- `setRot` function. fine.
- `watch` object inferred. `paused` boolean. fine.
- `state` function return type. Define interface.
- `train` constants. Use `as const`? Need numbers. Define:
```
const train = {
 barrel: { teeth:72, pinion:0, radius:3.6, pinionRadius:0 },
 center: { teeth:80, pinion:12, radius:4.0, pinionRadius:0.6 },
 third: { teeth:75, pinion:10, radius:3.75, pinionRadius:0.5 },
 fourth: { teeth:80, pinion:10, radius:4.0, pinionRadius:0.5 },
 escape: { teeth:15, pinion:8, radius:0.75, pinionRadius:0.4 },
};
```
Need state uses `train.fourth.pinion`, etc. Good.
- `WatchState` interface fields. Good.
- `const watch = { parts, paused:false, reset, step, state, explode: applyExplode };` Type of `state` function. Good.
- `(window as any).__watch = watch;` fine.

Need `applyState(s: WatchState)` uses `rot` and `hairspringUpdate`. `hairspringUpdate` defined. Good.
Need `rot.mainspring` maybe. Set.
Need `rot.ratchet` maybe static not in rot. No.
Need `rot.crown` maybe not. No.

Need `updateHairspring` function uses `hairspringUpdate`. Define `let hairspringUpdate: (angle:number)=>void = () => {};` then assign. In applyState call. Good.

Need `makeSpiralRibbon` returns update. For mainspring, we don't need update. But function returns. Use:
```
const mainspringData = createSpiralRibbon(...);
const mainspringMesh = mainspringData.mesh; ...
```
Need material. Good.

Need `createSpiralRibbon` uses `THREE.DoubleSide` material. Set material side. Good.

Need `makeGearGeometry` with `bevelEnabled: true` for tiny pinion may create artifacts. Could set bevelEnabled false for gears? But polished. Use bevel true small. Fine.

Need `makeBridge` with shape holes. Need shape local. Function:
```
function roundedRectShape(w:number,h:number,r:number): THREE.Shape { ... }
function addHole(shape:THREE.Shape, x:number,y:number,r:number) { const p=new THREE.Path(); p.absarc(x,y,r,0,Math.PI*2,true); shape.holes.push(p); }
```
Need shape coordinates local. For train bridge holes local. Good.

Need `makeBridgeMesh(name, shape, y, mat)`:
```
const geo = new THREE.ExtrudeGeometry(shape, { depth:0.45, bevelEnabled:true, bevelThickness:0.07, bevelSize:0.07, bevelSegments:2, curveSegments:16 });
geo.rotateX(-Math.PI/2);
const mesh = new THREE.Mesh(geo, mat); mesh.name=name; mesh.position.y=y; return mesh;
```
But shape centered at 0; mesh.position x,z set separately. Good.

Need `barrelBridge` shape rounded 9.5x4.2. Add hole at (0,0) radius .7. Mesh position (-4.2,2.55,0). Good.
Train bridge shape 10.5x4.4. Holes local:
center (4.3,4.5). third (0,4.5) -> local x=-4.3, y=0. fourth (4.25,4.5) -> -0.05,0. escape (8.65,4.5)->4.35,0. Add holes radius .55. Mesh position (4.3,2.75,4.5).
Balance cock shape 5.2x3.2. center (9.2,-1.0). Hole at balance (8.5,-1.0) -> local x=-0.7, y=0. Add. Mesh position (9.2,2.75,-1.0).
Pallet bridge shape 2.8x2.8 center (8.7,1.8). Hole at 0. Mesh y=2.65.

Need main plate cylinder. `plateMat` with perlage map. `CylinderGeometry` UV. Good.

Need `makeGenevaTexture` and `makePerlageTexture`. Need use `THREE.CanvasTexture`. Set `texture.anisotropy = renderer.capabilities.getMaxAnisotropy();` maybe. Good.

Need `makeEngravingTexture`. Use canvas 1024x256. `ctx.clearRect`; `ctx.font='bold 64px Arial'`; `ctx.fillStyle='rgba(25,20,15,0.9)'`; `ctx.textAlign='center'`; `ctx.fillText('UNITAS 6497 17 JEWELS SWISS MADE',512,128);`. Maybe text too long; font 52. Good. Texture colorSpace SRGB.

Need materials:
```
const brassMat = new THREE.MeshPhysicalMaterial({ color:0xffffff, map: genevaTex, metalness:1, roughness:0.28, clearcoat:0.25, clearcoatRoughness:0.2, envMapIntensity:1.2 });
```
But geneva texture base color brass. For barrel maybe brassMat. For bridges maybe genevaMat. For plate perlageMat. For steelMat. For goldMat. For bluedMat. For rubyMat. For blackMat. For mainspringMat. For handMat maybe blued? Real hands blued steel. Use bluedMat. For second hand maybe red? Use blued. Good.

Need `MeshPhysicalMaterial` with map and color white. For steel no map. Good.

Need `goldMat` for chatons. `metalness:1, roughness:0.2, color:0xd4af37`.
Need `rubyMat` transmission. `transparent: true` maybe. `opacity:0.9`. Good.

Need `blackMat` for slots. `MeshStandardMaterial({color:0x050505, roughness:0.8})`.

Need `plateMat` map perlage, color white, metalness 1, roughness .32, clearcoat .1. Good.

Need `genevaMat` map geneva. Good.

Need `engravingMat` MeshBasicMaterial. Good.

Need labels material per label. Good.

Need `makeLabelSprite` uses `document.createElement('canvas')`. Need `ctx` non-null. Good.

Need `addLabel` function:
```
const labels: {sprite:THREE.Sprite; target:THREE.Object3D; offset:THREE.Vector3}[] = [];
function addLabel(text:string, target:THREE.Object3D, offset = new THREE.Vector3(0,1.4,0)) { const s=makeLabelSprite(text); scene.add(s); labels.push({sprite:s,target,offset}); }
```
Need offset default new Vector3 each call? Default parameter evaluated each call. fine.

Need `updateLabels`:
```
for (const l of labels) { l.sprite.position.copy(l.target.position).add(l.offset); }
```
If target is part and exploded, position. Good.

Need maybe labels for parts with target group. Good.

Need `applyExplode` after parts userData. Need compute offsets after all parts created. But labels targets reference parts. Fine.

Need `parts` array includes `engraving` plane. Its position y=2.98? Train bridge y=2.75 depth .45 top 3.2. Engraving should be on top at y=3.21. Set plane position (4.3,3.21,4.5). But if bridge top 3.2. Good. However train bridge has holes; engraving plane may cover holes? It's transparent text only. Fine. But plane at y=3.21 above. Good.

Need `main_plate` top -0.6. Screws on main plate y=-0.45. Good.

Need `ratchet_wheel` y=2.9, thickness .3 top 3.2. Barrel bridge y=2.55 top 3.0. Ratchet intersects? Ratchet bottom 2.9, bridge top 3.0, overlap .1. Fine. Could set ratchet y=3.0. But then top 3.3. Fine. Set y=2.95. Click y=3.05. Good.

Need `crown` y=1.2. Stem. Setting lever. Good.

Need `jewel_1` at barrel arbor top y=3.25 maybe above ratchet? But ratchet at 2.95, jewel at 3.25. Good. But jewel at center of ratchet? Fine. `jewel_2` bottom y=0.1. etc. Need not all visible. Fine.

Need `balance_wheel` group at y=0.8. Hairspring y=1.2. Balance cock y=2.75. Stud y=1.7. Good.

Need `pallet_fork` at y=2.3. But escape wheel y=2.3. Pallet fork and escape wheel same y. Good. Pallet bridge y=2.65. Good.

Need `escape_wheel` at y=2.3, thickness .28. Pallet fork shape thickness .18 at y=2.3. They may intersect. Real pallet stones engage. Fine.

Need `fourth_wheel` y=1.9, escape pinion y=1.9. Escape wheel y=2.3. Good.

Need `second_hand` at fourth axis y=2.6. But escape wheel at (8.65,4.5), fourth at (4.25,4.5). Second hand length 5.0 from fourth axis, could overlap escape. Real small seconds. Fine. Set length 4.2.

Need `seconds_track` torus at fourth axis y=2.55 radius 2.8? But second hand length 4.2. Maybe track radius 2.8. Add. But not required. Could skip to reduce.

Need `mainspring_barrel` gear with 72 teeth radius 3.6 at (-4.2,0.4,0). Center pinion at (0,0.4,0) radius .6. Distance 4.2. Good. But barrel radius 3.6, center pinion .6. They mesh. Center wheel at (0,0.9,0) radius 4.0. Third pinion at (0,0.9,4.5) radius .5. Distance 4.5. Good. Third wheel at (0,1.4,4.5) radius 3.75. Fourth pinion at (4.25,1.4,4.5) radius .5. Distance 4.25. Fourth wheel at (4.25,1.9,4.5) radius 4.0. Escape pinion at (8.65,1.9,4.5) radius .4. Distance 4.4. Good.

Need maybe center wheel radius 4.0 at (0,0) and barrel at (-4.2,0) radius 3.6; their outer edges overlap? Center distance 4.2, sum pitch 4.2. Good. But center wheel at y0.9, barrel at y0.4, no vertical overlap? Barrel thickness .35 top .75, center wheel bottom .9. They don't mesh vertically! Wait barrel teeth mesh with center pinion at y0.4, not center wheel. Center pinion at y0.4. Good. Center wheel at y0.9 meshes third pinion at y0.9. Good. So barrel and center wheel not same y. Fine.

Need center pinion at y0.4, center wheel at y0.9. Both rotate. Good.

Need mainspring at y0.8, barrel top .75, just above. Visible. Good.

Need arbor cylinder from y0 to3.0 at barrel. It may intersect mainspring. Fine.

Need `mainspring` spiral outer radius 3.2, inside barrel radius 3.6. Good.

Need `ratchet_wheel` radius 2.0 at barrel y2.95. It sits above barrel. Good.

Need `click` near ratchet. Good.

Need `crown` at x20, stem. Main plate radius 18.5. Crown outside. Good.

Need camera view includes crown. Position target (2,1,1). Distance 55. Good.

Need `OrbitControls` target. `controls.enableDamping = true; controls.dampingFactor=0.06; controls.minDistance=12; controls.maxDistance=110; controls.maxPolarAngle=Math.PI*0.49;` This prevents below. Good.

Need `renderer.domElement` style display block. Body margin 0. Button position fixed top left. Good.

Need maybe `window.__watch` before first frame. Good.

Need `window.__ready` false. Good.

Need `window.__scene` etc. Set after scene/camera/renderer. Good.

Need `window.__renderer` maybe renderer. Good.

Need no external network. Good.

Potential issue `BokehPass` with `OutputPass` and transparent sprites/labels: BokehPass may blur labels? Sprites depth? It uses depth. Labels depthTest false but depth buffer maybe. Fine.

Potential issue `EffectComposer` render targets and `renderer.outputColorSpace`. OutputPass. Good.

Need maybe `composer.render()` first frame. Good.

Need `renderer.setAnimationLoop` with `composer.render`. Good.

Need `window.__ready` after first frame. Good.

Let's consider `makeGearGeometry` hole orientation and shape. For outer shape points, we use root at a-step*0.5, tip at a-step*0.25, tip at a+step*0.25. The root valley between teeth is from previous tip end to next root start. This creates a gap? Points sequence: tooth i: root at a-0.5, tip at a-0.25, tip at a+0.25. Next tooth: root at a+0.5. So line from tip end at a+0.25 to root at a+0.5, then next tip at a+0.75. Good. Root valley is a single point at a+0.5, not flat. Fine. Teeth triangular. Good.

Need for pinion with 8 teeth, rootR .3, tip .49. Good.

Need `bevelEnabled` with holes and small features may produce artifacts but okay. Could set bevelSize 0.008. Good.

Need `makeGearGeometry` `steps:1`. Fine.

Need `ExtrudeGeometry` with `curveSegments` for holes. Good.

Need `geo.rotateX(-Math.PI/2)` after extrude. Normals recompute. Good.

Need `mesh.position.y` bottom. Good.

Need `mainspring` spiral geometry update. For mainspring static, call update(0). Mesh position y. Good.

Need `hairspring` update each frame. It uses `geometry.computeVertexNormals()` each frame. Fine.

Need `hairspring` material side DoubleSide. Good.

Need `hairspring` mesh castShadow? It may cast weird. Fine.

Need `rubyMat` transmission with `transparent` and `opacity`. In three, transmission requires `transparent`? It works. Good.

Need `MeshPhysicalMaterial` `ior` property. Good.

Need `goldMat` chatons. Good.

Need `screw` group with head and slot. The slot box may be above head. Good.

Need `screw` group position. Add to parts. For screws on main plate y=-0.45, head y=0.08 -> -0.37, above plate top -0.6. Good.

Need `jewel` group with chaton torus rotated x=PI/2. Torus default in XY plane, hole along z. Rotate X 90 -> lies XZ, hole along y. Good. Ruby cylinder axis y. Good. Group position. Add.

Need `balance_wheel` torus rotation x=PI/2. Good. Spokes boxes along x, rotate y. Good. Screws cylinders vertical. Good.

Need `pallet_fork` shape. Let's design shape in XY with y representing -z? We can create shape centered. After rotate, local y -> -z. We want fork along z. Use shape coordinates x,y. Let's define:
```
const s = new THREE.Shape();
s.moveTo(-0.18, -2.2);
s.lineTo(0.18, -2.2);
s.lineTo(0.18, -0.35);
s.lineTo(0.75, -0.35);
s.lineTo(0.75, 0.35);
s.lineTo(0.18, 0.35);
s.lineTo(0.18, 2.2);
s.lineTo(-0.18, 2.2);
s.lineTo(-0.18, 0.35);
s.lineTo(-0.75, 0.35);
s.lineTo(-0.75, -0.35);
s.lineTo(-0.18, -0.35);
s.closePath();
```
This is a vertical bar with side arms at center. After rotate, y -> -z, so arms along z. Good. Add ruby stones at local (0, ±1.8)? But shape local y ±2.2 maps z ∓2.2. Add child boxes at (0,0,±1.8) in group local (after group no rotation? The mesh geometry rotated, group at position). Add stones as children at (0,0.1,±1.8). Good. Group rotates y. Fine.

Need `pallet_fork` group with mesh and stones. Name group. Add to parts. Rot key pallet. Good.

Need `balance_wheel` group with children. Add to parts. Rot key balance. Good.

Need `mainspring_barrel` mesh with child rim. Add to parts. Rot key barrel. Good.

Need `mainspring` mesh. Maybe rot key mainspring? If we set rotation.y = s.barrel * 0.1, it rotates. But outer end not fixed. Could leave. In applyState, maybe `setRot('mainspring', s.barrel * 0.15);` It will rotate slowly. Fine. But mainspring is a spiral; rotating whole thing okay. It doesn't breathe. Requirement only hairspring breathes. Good.

Need `arbor` static. `ratchet_wheel` static. `click` static. `crown` static. `stem` static. `setting_lever` static.

Need `cannon_pinion` rotate s.minute. `minute_wheel` and pinion rotate -s.minute/3. `hour_wheel` rotate s.hour. Hands. Good.

Need `second_hand` rotate s.second. `minute_hand` s.minute. `hour_hand` s.hour.

Need `escape_wheel` s.escape, `escape_pinion` s.escape. `fourth_wheel` s.fourth, `fourth_pinion` s.fourth. `third_wheel` s.third, `third_pinion` s.third. `center_wheel` s.center, `center_pinion` s.center. `barrel` s.barrel. Good.

Need `balance_wheel` s.balance. `pallet_fork` s.pallet. Hairspring update s.balance. Good.

Need `state` exact. Good.

Need `reset` set t=0 and rotations 0. But if we set rot rotations 0, then `hairspringUpdate(0)`. Good. But `rot` includes mainspring etc. Fine.

Need `step` maybe if dt is NaN? `if (Number.isFinite(dt) && dt > 0) t += dt;`. For any dt including large. Good.

Need `state` uses `Math.floor(5*t)`. If t=0.2 exactly, k=1. Floating 5*0.2=1. Good. If t from step large. Fine.

Need `pallet` at k even 1 else -1. Good.

Need `escape` not wrapped. Good.

Need `fourth` etc not wrapped. Good.

Need `balance` not wrapped. Good.

Need `hour` not wrapped. Good.

Need `window.__watch.state()` returns object. Good.

Need maybe expose `t`? Not required. Could add getter? Not necessary.

Need `window.__watch.parts` array. Good.

Need `window.__watch.paused` mutable. Good.

Need `window.__watch.explode` function. Good.

Need `window.__watch.reset`, `step`, `state`. Good.

Need maybe `window.__watch` also `scene`? no.

Need `window.__scene`, `__camera`, `__renderer`. Good.

Need `window.__ready` after first frame. Good.

Need no external assets. Good.

Let's think about visual realism. Materials with env map. Procedural textures. Bridges with Geneva. Plate perlage. Jewels red. Screws blued. Hairspring blued. Engraving. Labels. Lighting. DOF. Good.

Potential issue `MeshPhysicalMaterial` with `map` and `metalness:1` may make texture dark if map colors. Fine.

Need `genevaTex` repeat. For ExtrudeGeometry UVs, map may stretch. Fine.

Need `perlageTex` repeat maybe 3,3. Cylinder top UV. Fine.

Need `makeGenevaTexture` draw diagonal stripes. Use base color #b08d57, stripe #d6b87a and #8a6a3f. Good.

Need `makePerlageTexture` base #b9bcc2, circles #d8dade and #8f949b. Good.

Need `makeEngravingTexture` transparent. Good.

Need `makeLabelSprite` canvas. Good.

Need maybe `texture.anisotropy`. Good.

Need `renderer.capabilities.getMaxAnisotropy()` available. Good.

Need `PMREMGenerator` after renderer. Good.

Need `scene.environment = envMap;` but `envMap` texture from render target. Need keep render target? If `pmrem.fromScene` returns target, texture. If target garbage? Keep variable. `const envRT = pmrem.fromScene(...); scene.environment = envRT.texture;` Keep envRT in scope. Good. `pmrem.dispose()` after. Fine.

Need `RoomEnvironment` maybe needs `renderer`? no.

Need `scene.background` dark. Good.

Need ground plane. `const ground = new THREE.Mesh(new THREE.CircleGeometry(35,64), new THREE.MeshStandardMaterial({color:0x050505, roughness:0.9, metalness:0.1})); ground.rotation.x=-Math.PI/2; ground.position.y=-2.0; ground.receiveShadow=true; scene.add(ground);` Not part. Good.

Need lights. Key directional:
```
const key = new THREE.DirectionalLight(0xfff2e0, 3.2); key.position.set(18,30,20); key.castShadow=true; key.shadow.mapSize.set(2048,2048); key.shadow.camera.left=-25; ... key.shadow.bias=-0.0005; scene.add(key);
```
Need `key.shadow.camera` type OrthographicCamera. Set. Good.
Fill `DirectionalLight(0xbfd4ff,1.2)` position (-20,18,-12). Rim `SpotLight(0xffffff,4,80,Math.PI/5,0.5,1.5)` position (-12,25,-25) target? SpotLight target default (0,0,0). Add target? `scene.add(rim.target)` maybe. Set target position (2,0,1). Good. But SpotLight intensity physically. Fine. Maybe use DirectionalLight for rim. Simpler:
```
const rim = new THREE.DirectionalLight(0x9fc4ff, 2.2); rim.position.set(-15,20,-25); scene.add(rim);
```
Add warm point? Not necessary.

Need `key.shadow.camera.near=1; far=100`. Good.

Need `renderer.shadowMap.type = THREE.PCFSoftShadowMap`. Good.

Need `scene.traverse` set cast/receive. But ground receive. For labels sprites not mesh. Fine.

Need `BokehPass` focus maybe 50. Use `focus: 48, aperture: 0.00008, maxblur: 0.008`. Might be subtle. Good.

Need `OutputPass` after Bokeh. Good.

Need `composer.setPixelRatio`? EffectComposer has setPixelRatio? It has setPixelRatio maybe. Use `composer.setPixelRatio(Math.min(devicePixelRatio,2));` Type? EffectComposer has setPixelRatio. Good. But if not, avoid. Use renderer pixel ratio and composer.setSize. EffectComposer uses renderer pixel ratio? It creates render targets with size * pixelRatio? In newer, `composer.setPixelRatio`. Could call. Types likely. To be safe, only `composer.setSize`. Renderer pixel ratio set. EffectComposer constructor uses renderer size and pixel ratio? It gets `renderer.getPixelRatio()`. Fine.

Need `renderer.setSize` before composer. Good.

Need `window.innerWidth` etc. Good.

Need `document.body.appendChild(renderer.domElement);` before button. Good.

Need `document.body.style.overflow='hidden'`. Good.

Need `button` style. Use `Object.assign(btn.style, {...})` but CSSStyleDeclaration. Fine.

Need `btn.addEventListener('click', () => { toggleExplode(); });`. Good.

Need `pauseBtn`. Add. `pauseBtn.textContent='Pause';` On click toggle watch.paused and text. Good.

Need key E. Also maybe space pause. Not required. Add.

Need `toggleExplode` uses `explodeTarget`. If target >0.5 ->0 else1. Update button text. Good.

Need `applyExplode` public sets `explodeCurrent = clamped; explodeTarget = clamped;`. But `explodeCurrent` declared before function? Function hoisted? `let explodeCurrent` must be declared before call. We can declare near top before applyExplode. But applyExplode defined after parts. Need `let explodeCurrent=0; let explodeTarget=0;` before function. Good.

Need `updateExplodeAnimation(dt)` uses. Good.

Need `explode` function name in watch. Good.

Need `parts` userData. After all parts built, compute. But `applyExplode` uses userData. Good.

Need `reset` maybe also reset explode? Not required. No.

Need `state` function uses `train`. Good.

Need `applyState` uses `rot`. Need `rot` declared before build. Good.

Need `hairspringUpdate` declared before applyState. Good.

Need `labels` declared before update. Good.

Need `watch` object after functions. Good.

Need `window.__watch` set before loop. Good.

Need `window.__ready` false. Good.

Need `renderer.setAnimationLoop` after all. Good.

Let's consider if `parts` includes groups with children that are meshes. The requirement "At least 40 separate meshes" scene has many. Good. But `parts` array length maybe ~60. Each unique name. Good.

Need ensure no duplicate names among parts. Let's list and check:
main_plate, main_plate_rim, barrel_bridge, train_bridge, balance_cock, pallet_bridge, engraving (7)
mainspring_barrel, mainspring, arbor, ratchet_wheel, click (5 ->12)
center_wheel, center_pinion, third_wheel, third_pinion, fourth_wheel, fourth_pinion, escape_wheel, escape_pinion (8 ->20)
pallet_fork, balance_wheel, hairspring, stud, crown, stem, setting_lever (7 ->27) plus balance_cock already.
cannon_pinion, minute_wheel, minute_wheel_pinion, hour_wheel (4 ->31)
jewel_1..17 (17 ->48)
screw_1..8 (8 ->56)
minute_hand, hour_hand, second_hand (3 ->59)
Maybe seconds_track (1 ->60). Good.
Need `balance_cock` counted once. Good.
Need `mainspring_barrel` mesh with child barrel_rim not in parts. Good.
Need `pallet_fork` group with child pallet_stone_1/2. Good.
Need `balance_wheel` group with children. Good.
Need `jewel` groups with child chaton/ruby. Good.
Need `screw` groups with child head/slot. Good.
Total meshes >100. Good.

Need `mainspring_barrel` userData. Good.

Need `center_wheel` userData. Good.

Need `barrel` userData. Good.

Need `escape` userData. Good.

Need `third`, `fourth`. Good.

Need `pinion` separate. Good.

Need `radius` pitch. Good.

Need placement distances exact. Good.

Need `module` 0.1. Good.

Need ratios. Good.

Need `barrel.teeth / center.pinion = 72/12=6` between 4 and10. Good.

Need `center.teeth/third.pinion * third.teeth/fourth.pinion = 80/10*75/10=60`. Good.
`fourth.teeth/escape.pinion=80/8=10`. Good.
Escape 15. Good.

Need state formulas exact. Good.

Need `pallet` flips at each beat. Good.

Need `escape` half tooth per beat. 15 teeth -> 12° half tooth. `2π/30` = 12°. Good.

Need `fourth` one turn/min. Good.
`third` formula. Good.
`center` one turn/hour. Good.
`barrel` formula. Good.
`second`, `minute`, `hour`. Good.

Need `state` angles not wrapped. Good.

Need `step(dt)` any dt. Good.

Need `reset` t=0. Good.

Need `paused` render loop no step. Good.

Need `explode(f)` applies at once. Good.

Need E/button animate. Good.

Need starts assembled and running. `explodeCurrent=0`, `watch.paused=false`. Good.

Need render loop calls step(min(delta,1/30)) when not paused. We use clock.getDelta min. Good.

Need rotate every wheel, pinion, fork, balance, hands with state. Good.

Need camera frames. Good.

Need labels. Good.

Need no external. Good.

Potential issue `BokehPass` may not work with `OutputPass` and `renderer.toneMapping`? Fine.

Potential issue `RoomEnvironment` import path with `.js` and types. Fine.

Potential issue `OutputPass` import path. Fine.

Potential issue `BokehPass` in three r160 uses `this.uniforms` but constructor params. Fine.

Potential issue `EffectComposer` with `BokehPass` and `OutputPass` may need `renderer.autoClear` etc. Fine.

Potential issue `renderer.setAnimationLoop` with composer and `window.__ready` after first frame. Good.

Need maybe `renderer.info` no.

Let's write code carefully.

We need ensure no TypeScript errors due to `THREE.Material` vs `THREE.Material[]`. Mesh constructor accepts Material | Material[]. Fine.

Need `makeGearGeometry` return `THREE.ExtrudeGeometry`. `new THREE.ExtrudeGeometry(shape, options)` returns ExtrudeGeometry. Good.

Need `shape.holes.push(hole)` hole is Path. Good.

Need `pts[0]` possibly undefined under `noUncheckedIndexedAccess`? `tsc --strict` does not include noUncheckedIndexedAccess by default. But if tsconfig has? User says tsc --strict, no noUnchecked. Fine. But to be safe, use `const first = pts[0]!;`? Non-null assertion. Could. But not necessary. Use `const first = pts[0]; if (!first) return ...` no. Simpler `shape.moveTo(pts[0].x, pts[0].y);` strict without noUnchecked okay. If noUnchecked, error. But not. Could use `const first = pts[0] as THREE.Vector2;`. Fine.

Need `ctx` non-null. Use `const ctx = canvas.getContext('2d'); if (!ctx) throw new Error(...);` Then ctx narrowed. Good.

Need `document.createElement('canvas')` returns HTMLCanvasElement. Good.

Need `new THREE.CanvasTexture(canvas)`. Good.

Need `texture.colorSpace = THREE.SRGBColorSpace;`. Good.

Need `texture.wrapS = THREE.RepeatWrapping;`. Good.

Need `texture.repeat.set`. Good.

Need `renderer.capabilities.getMaxAnisotropy()`. Good.

Need `PMREMGenerator` `fromScene` with sigma. Good.

Need `RoomEnvironment` maybe `new RoomEnvironment()` no args. Good.

Need `envScene` type RoomEnvironment. `pmrem.fromScene(envScene, 0.04)`. Good.

Need `scene.environment = envRT.texture;`. Good.

Need `pmrem.dispose();` after. Good.

Need `envRT` maybe not disposed. Fine.

Need `BokehPass` params. Good.

Need `OutputPass` no args. Good.

Need `composer.addPass(renderPass); composer.addPass(bokehPass); composer.addPass(outputPass);`. Good.

Need `renderer.setAnimationLoop(() => { ... });`. Good.

Need `const clock = new THREE.Clock();` before loop. Good.

Need `let firstFrame = true;` and after render:
```
if (firstFrame) { firstFrame=false; (window as any).__ready=true; }
```
Set `__ready=false` before. Good.

Need `updateExplodeAnimation(dt)` before render. Good.

Need `controls.update()` before composer. Good.

Need `updateLabels()` before render. Good.

Need `applyState(s)` before render. Good.

Need `updateHairspring(s.balance)` inside applyState or separate. We'll call inside applyState. Good.

Need `applyState` uses `rot` and `hairspringUpdate`. Good.

Need `rot` includes `mainspring` maybe. Good.

Need `setRot` function inside applyState? Define outside:
```
function setRot(name:string, angle:number) { const obj = rot[name]; if (obj) obj.rotation.y = angle; }
```
Good.

Need `applyState`:
```
setRot('mainspring_barrel', s.barrel);
setRot('mainspring', s.barrel * 0.1);
...
```
But `mainspring` rotation around y at its center. Fine.

Need `setRot('center_wheel', s.center); setRot('center_pinion', s.center);` etc.
Need `setRot('pallet_fork', s.pallet);`
Need `setRot('balance_wheel', s.balance);`
Need `hairspringUpdate(s.balance);`
Need `setRot('cannon_pinion', s.minute);`
Need `setRot('minute_wheel', -s.minute / 3); setRot('minute_wheel_pinion', -s.minute / 3);`
Need `setRot('hour_wheel', s.hour);`
Need hands.
Need maybe `setRot('second_hand', s.second);` etc.
Need `setRot('escape_wheel', s.escape);` etc.
Need `setRot('barrel', s.barrel);` but name mainspring_barrel. Good.
Need `setRot('mainspring_barrel', s.barrel);`.
Need `setRot('mainspring', s.barrel * 0.1);`.
Need `setRot('ratchet_wheel', 0);` not in rot. Fine.

Need `rot` keys match names. When creating, set `rot.center_wheel = wheel;` etc. For groups. For hands. For minute wheel. For hour. For cannon. For pallet. For balance. For mainspring. For barrel. Good.

Need `rot` type `Record<string, THREE.Object3D>`. Good.

Need `parts` array. When creating, helper `addPart(obj)` pushes and scene.add. But some groups already added? We'll use helper:
```
function addPart(obj: THREE.Object3D): void { obj.name = obj.name || ...; scene.add(obj); parts.push(obj); }
```
But if obj already has name. Good. For child groups, add. For meshes. For main plate. Good.
Need for `mainspring_barrel` with child rim, addPart. Good.
Need for `balance_wheel` group with children, addPart. Good.
Need for `pallet_fork` group. Good.
Need for `jewel` group. Good.
Need for `screw` group. Good.
Need for `engraving` mesh. Good.

Need `addPart` should not add if already scene? We'll only call once. Good.

Need `main_plate` cylinder. Add. `main_plate_rim` torus. Add. Good.

Need `ground` not part. Add directly.

Need `labels` not parts. Add directly.

Need `engraving` plane. Add part. Good.

Need `seconds_track` maybe. Add part. Good.

Need `makeScrew` returns group. Add part. Good.

Need `makeJewel` returns group. Add part. Good.

Need `makeLabelSprite` uses `ctx.fillRect` etc. Good.

Need `addLabel` after parts. Good.

Need `updateLabels` uses `l.target.position`. For target group with position. Good.

Need `applyExplode` uses `part.userData.assembled as THREE.Vector3`. But `userData` any. Fine.
Need `part.userData.explodeOffset as THREE.Vector3`. Fine.

Need compute offsets after all parts. But `main_plate` position y=-1.2. radial fallback. Good.

Need `parts.forEach((part, index) => { ... })`. Good.

Need `part.userData.assembled = part.position.clone();` But for groups with children, position. Good. For meshes with geometry rotated, position. Good.

Need `part.userData.explodeOffset = offset;`. Good.

Need `applyExplode(0)` initially. Good. But if called before offsets? After compute. Good.

Need `watch` object after. Good.

Need `window.__watch` set. Good.

Need `window.__scene` etc. Set after scene/camera/renderer. Good.

Need `window.__ready = false` before loop. Good.

Need `window.addEventListener('resize', ...)`. Good.

Need `window.addEventListener('keydown', ...)`. Good.

Need `document.body.appendChild(btn)`. Good.

Need `btn.style.position='fixed'; btn.style.top='16px'; btn.style.left='16px'; ...`. Good.

Need `pauseBtn`. Good.

Need `document.body.style.margin='0'; document.body.style.background='#050505'; document.body.style.overflow='hidden';`. Good.

Need `renderer.domElement.style.display='block';`. Good.

Need maybe `renderer.domElement.style.width='100%'; height='100%'`? setSize sets. Fine.

Need `camera.position.set(18,42,32);` `controls.target.set(2,1,1);`. Good.

Need `camera.lookAt` not needed controls. Good.

Need `controls.update()` after target. Good.

Need `scene.add(camera)`? Not necessary. But for Bokeh? no.

Need `scene.add(controls?)` no.

Need `key.target` default (0,0,0). Fine.

Need `rim` directional. Good.

Need `fill` directional. Good.

Need maybe `ambient` light? Environment provides. Add `new THREE.HemisphereLight(0xffffff,0x111111,0.3)`. Good.

Need `renderer.toneMappingExposure = 1.15`. Good.

Need `renderer.shadowMap.enabled = true`. Good.

Need `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));`. Good.

Need `renderer.setSize(window.innerWidth, window.innerHeight);`. Good.

Need `composer` after renderer size. Good.

Need `bokehPass` focus. Good.

Need `outputPass`. Good.

Need `composer.setSize` on resize. Good.

Need `camera.aspect` update. Good.

Need `renderer.setSize` update. Good.

Need `composer.setSize` update. Good.

Need maybe `bokehPass.setSize` not needed.

Need `window.__renderer` etc. Good.

Potential issue `BokehPass` with `OutputPass` and `renderer.toneMapping` may produce black if no `renderer.outputColorSpace`? We set. Good.

Potential issue `MeshPhysicalMaterial` transmission with `BokehPass` depth? fine.

Need maybe `scene.environment` with `RoomEnvironment` and `PMREMGenerator` after renderer. Good.

Need `pmrem.compileEquirectangularShader`? no.

Need `envRT` keep. Good.

Need `const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);` But RoomEnvironment object not stored; fine. `scene.environment = envRT.texture;`. Good.

Need `pmrem.dispose();` after. Good.

Need `RoomEnvironment` maybe has lights and meshes. Fine.

Need `makeGenevaTexture` uses `renderer.capabilities.getMaxAnisotropy()`. Good.

Need `makePerlageTexture` uses. Good.

Need `makeEngravingTexture` no anisotropy maybe. Good.

Need `makeLabelSprite` texture anisotropy maybe. Good.

Need `texture.needsUpdate` not needed.

Need `CanvasTexture` colorSpace. Good.

Need `MeshBasicMaterial` map transparent. Good.

Need `SpriteMaterial` map transparent. Good.

Need `Sprite` scale. Good.

Need `sprite.center.set(0.5, 0)`. Good.

Need `sprite.renderOrder=20`. Good.

Need `depthTest:false`. Good.

Need `sizeAttenuation` default true. Good.

Need labels maybe too large. Scale 4.0 x1.0. Good.

Need `addLabel` offset. Good.

Need `updateLabels` each frame. Good.

Need `mainspring` spiral material. Good.

Need `hairspring` update. Good.

Need `createSpiralRibbon` indices orientation. Let's verify triangles. For each segment i, vertices a=i*2 (inner), b=i*2+1 (outer), c=(i+1)*2 (inner next), d=(i+1)*2+1 (outer next). Need two triangles: a,c,b and b,c,d. This covers quad. Good. Normals maybe. DoubleSide. Good.

Need `uvs` set. For side 0/1, u = i/segments, v=side. Good.

Need `geo.computeVertexNormals()` after update. Good.

Need `geo.computeBoundingSphere()` after update. Good.

Need `attr.needsUpdate = true`. Good.

Need `mesh.castShadow` etc via traverse. Good.

Need `mainspring` update not called. Fine.

Need `hairspringUpdate` assigned to update function. Good.

Need `hairspringMesh` position. Good.

Need `stud` position. Good.

Need `balance_cock` shape hole at local -0.7. Good.

Need `balance_cock` mesh position (9.2,2.75,-1.0). Good.

Need `stud` at (10.7,1.7,-1.0). It may be under cock. Good.

Need `hairspring` outer radius 2.2 at angle 0 -> x=10.7. Good.

Need `balance_wheel` radius 2.8. Cock width 5.2 from x6.6 to11.8, covers. Good.

Need `balance_wheel` at y0.8. Hairspring y1.2. Cock y2.75. Good.

Need `pallet_fork` at (8.7,2.3,1.8). Escape at (8.65,2.3,4.5). Distance 2.7. Fork length 2.2, close. Balance at (8.5,0.8,-1.0), distance 2.8. Fork other end. Good.

Need `pallet_bridge` at (8.7,2.65,1.8). Good.

Need `escape_wheel` at y2.3. Pallet fork at y2.3. Good.

Need `train_bridge` at y2.75, holes at escape. It may cover escape wheel top? Bridge bottom 2.75, escape top 2.58. Good.

Need `barrel_bridge` at y2.55, barrel wheel top .75. Ratchet at 2.95. Good. But barrel bridge bottom 2.55, ratchet bottom 2.95, no overlap. Good. Click at 3.05. Good.

Need `jewel_1` at y3.25, above ratchet. Good.

Need `jewel_2` at y0.1. Good.

Need `jewel_3` center wheel top y1.25. Center wheel at y0.9 thickness .28 top1.18. Jewel at1.25. Good. But center pinion at y0.4. Good.

Need `jewel_4` center pinion bottom y0.15. Good.

Need `jewel_5` third wheel top y1.75. Third wheel y1.4 top1.68. Good.

Need `jewel_6` third pinion bottom y0.65. Third pinion y0.9 bottom? Geometry from y0.9 to1.24. Bottom jewel at0.65 below. Good.

Need `jewel_7` fourth wheel top y2.25. Fourth wheel y1.9 top2.18. Good.

Need `jewel_8` fourth pinion bottom y1.15. Fourth pinion y1.4. Good.

Need `jewel_9` escape wheel top y2.65. Escape wheel y2.3 top2.58. Good.

Need `jewel_10` escape pinion bottom y1.65. Escape pinion y1.9. Good.

Need `jewel_11` pallet top y2.55. Pallet y2.3. Good.

Need `jewel_12` balance top y2.1. Balance y0.8, rim. Good.

Need `jewel_13` balance bottom y0.2. Good.

Need `jewel_14` cannon top y3.1. Cannon y2.8. Good.

Need `jewel_15` minute wheel top y3.1. Minute wheel y2.8. Good.

Need `jewel_16` hour wheel top y3.5. Hour y3.2. Good.

Need `jewel_17` click pivot y3.05. Good.

Need `screw` positions. Good.

Need `main_plate` top -0.6. Screws y=-0.45. Good.

Need `engraving` plane y3.21. Train bridge top 3.2. Good. But plane may z-fight. Set y3.22. Good.

Need `seconds_track` maybe at fourth axis y2.55 radius 2.8. But fourth wheel at y1.9, second hand y2.6. Track at y2.55. It may intersect second hand. Fine. Add torus with dark material. Name seconds_track. Add part. Good. But not required. It adds mesh. Use `new THREE.TorusGeometry(2.8,0.04,6,64)` rotate x=PI/2, position (4.25,2.55,4.5). Material black/dark. Add. Good.

Need `second_hand` length 4.2, width .12, tail .8. At y2.6. Good.

Need `minute_hand` length 6.2, width .22, tail 1.2. At y3.8. `hour_hand` length 4.2, width .3, tail 1.0. At y3.6. But hour wheel at y3.2, minute at3.8. Good. Hands above. Need `cannon_pinion` at y2.8, minute hand at3.8. Good.

Need `hour_wheel` ring at y3.2 radius2.4. Hour hand at3.6. Good.

Need `minute_wheel` at (3,0) y2.8 radius2.25. It may overlap hour wheel ring? Different y. Good.

Need `cannon_pinion` at center y2.8 radius .75. Minute wheel at distance3.0 radius2.25. They mesh. Good. Minute wheel pinion at y3.2 radius .6. Hour wheel ring at center y3.2 radius2.4. Distance3.0 = .6+2.4. Good. Great.

Need `minute_wheel` rotation -s.minute/3. Its pinion same. Hour wheel s.hour = s.minute/12. Check mesh: minute wheel pinion rotates -s.minute/3, hour wheel rotates +s.minute/12. Opposite? -1/3 vs +1/12, signs opposite. Ratio magnitude 4. Good. Cannon pinion +s.minute, minute wheel -s.minute/3, opposite. Ratio 3. Total 12. Good.

Need `cannon_pinion` rotates s.minute. Good.

Need `center_wheel` rotates s.center = s.minute. Cannon pinion same. Good.

Need `barrel` rotates s.barrel = -s.center * 12/72 = -s.center/6. Good.

Need `center_pinion` rotates s.center. Barrel and center pinion opposite. Good.

Need `third` = -fourth * fourth.pinion/third.teeth = -fourth *10/75 = -fourth*0.1333. Fourth one turn/min, third -0.1333 turn/min. Center one turn/hour = 1/60 turn/min. Center and third opposite? center +, third -, ratio third/center = (-1/60*0.1333? Wait fourth = 1 turn/min. third = -0.1333 turn/min. center = 1/60=0.01667 turn/min. third/center = -8. Center wheel 80 drives third pinion 10 -> third = -center*80/10 = -8 center. Yes. Good. Third wheel 75 drives fourth pinion 10 -> fourth = -third*75/10 = -third*7.5. If third=-0.1333, fourth=+1.0. Good. Great.

Need `escape` = -k*12°. Fourth = +k*1.2°. Ratio -10. Fourth wheel 80 drives escape pinion 8 -> escape = -fourth*80/8 = -10 fourth. Good. Great.

Need `state` third formula uses fourth.pinion/third.teeth = 10/75. Good.

Need `barrel` formula uses center.pinion/barrel.teeth =12/72=1/6. Good.

Need `state` `fourth` uses tau. Good.

Need `state` `escape` uses k not tau. Good.

Need `state` `pallet` uses k. Good.

Need `state` `balance` uses t continuous. Good.

Need `step` large dt. Good.

Need `reset` t=0. Good.

Need `paused` no step. Good.

Need `explode` immediate. Good.

Need E/button animate. Good.

Need `window.__watch.parts` array. Good.

Potential issue `window.__watch` object `parts` property is array of Object3D. Good.

Need maybe `window.__watch.state()` returns angles not wrapped. Good.

Need `window.__watch.explode(0.5)` applies. Good.

Need `window.__watch.paused = true`. Good.

Need `window.__watch.reset()`. Good.

Need `window.__watch.step(100)`. Good.

Need `window.__ready` true after first frame. Good.

Need `window.__scene`, etc. Good.

Let's now write final code. Need be careful with template strings and quotes.

We'll produce one ts code block. No extra text.

Let's draft code.

Potential TS issue with `THREE.MeshPhysicalMaterial` `transmission` and `thickness` okay.

Potential TS issue with `new THREE.ExtrudeGeometry(shape, { ... })` options type `ExtrudeGeometryOptions` includes `bevelSegments`, `curveSegments`, `steps`. Good.

Potential TS issue `geo.rotateX` returns this. fine.

Potential TS issue `THREE.Path` `absarc` returns this. fine.

Potential TS issue `shape.holes.push(hole)` hole type Path. fine.

Potential TS issue `ctx.roundRect` avoid.

Potential TS issue `CanvasRenderingContext2D` `font` etc. fine.

Potential TS issue `texture.colorSpace = THREE.SRGBColorSpace;` property exists. Good.

Potential TS issue `renderer.outputColorSpace = THREE.SRGBColorSpace;` exists. Good.

Potential TS issue `scene.environment = envRT.texture;` type Texture. Good.

Potential TS issue `new RoomEnvironment()` maybe constructor requires `renderer`? Let's verify three r160 RoomEnvironment constructor: `constructor()`? I think yes. In examples: `const environment = new RoomEnvironment();`. Good.

Potential TS issue `pmrem.fromScene(envScene, 0.04)` expects Scene. RoomEnvironment extends Scene. Good.

Potential TS issue `BokehPass` params `focus`, `aperture`, `maxblur` maybe types. Good.

Potential TS issue `OutputPass` import. Good.

Potential TS issue `EffectComposer` `addPass`. Good.

Potential TS issue `renderer.setAnimationLoop` callback. Good.

Potential TS issue `window as any`. Good.

Potential TS issue `document.body.appendChild` etc. Good.

Potential TS issue `Object.assign(btn.style, { ... })` with `position` etc. fine.

Potential TS issue `btn.style.top = '16px';` etc. fine.

Potential TS issue `pauseBtn.addEventListener('click', () => { ... });` fine.

Potential TS issue `watch.paused` inferred boolean. fine.

Potential TS issue `const watch = { ... }` includes `state` function returning WatchState. fine.

Potential TS issue `(window as any).__watch = watch;` fine.

Potential TS issue `parts` array inferred `THREE.Object3D[]` if declared `const parts: THREE.Object3D[] = [];`. Good.

Potential TS issue `rot` declared `const rot: Record<string, THREE.Object3D> = {};`. Good.

Potential TS issue `labels` type. Good.

Potential TS issue `hairspringUpdate` assigned. Good.

Potential TS issue `applyExplode` uses `part.userData.assembled as THREE.Vector3`. Good.

Potential TS issue `part.userData.explodeOffset as THREE.Vector3`. Good.

Potential TS issue `const offset = radial.multiplyScalar(...).add(new THREE.Vector3(...));` `radial` is Vector3. Good.

Potential TS issue `part.position.copy(assembled).addScaledVector(offset, clamped);` Good.

Potential TS issue `explodeCurrent` used in applyExplode before declaration? We'll declare before function. Good.

Potential TS issue `toggleExplode` uses `explodeTarget`. Good.

Potential TS issue `updateExplodeAnimation` uses `explodeCurrent`. Good.

Potential TS issue `watch` object uses `explode: applyExplode`. Good.

Potential TS issue `reset` function uses `rot` and `hairspringUpdate`. Good.

Potential TS issue `state` uses `train`. Good.

Potential TS issue `WatchState` interface. Good.

Potential TS issue `makeGearGeometry` `const first = pts[0];` if noUnchecked. Use `const first = pts[0] as THREE.Vector2;`. Good.

Potential TS issue `shape.moveTo(first.x, first.y);`. Good.

Potential TS issue `for (let i=1; i<pts.length; i++) { const p = pts[i] as THREE.Vector2; ... }`. Good.

Potential TS issue `hole.absarc` with `Math.PI*2`. Good.

Potential TS issue `new THREE.ExtrudeGeometry(shape, { depth: thickness, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 1, curveSegments: 10, steps: 1 });` Good.

Potential TS issue `geo.computeVertexNormals();` exists. Good.

Potential TS issue `makeSpiralRibbon` return type. Define interface? Could inline. `function createSpiralRibbon(...): { mesh: THREE.Mesh; update: (angle:number)=>void }`. Good.

Potential TS issue `const attr = geo.getAttribute('position') as THREE.BufferAttribute;` Good.

Potential TS issue `attr.setXYZ`. Good.

Potential TS issue `geo.setIndex(indices);` Good.

Potential TS issue `new THREE.BufferAttribute(uvs,2)`. Good.

Potential TS issue `mesh` material. Good.

Potential TS issue `createSpiralRibbon` uses `material: THREE.Material`. Mesh constructor accepts. Good.

Potential TS issue `makeHandGeometry` returns ExtrudeGeometry. Good.

Potential TS issue `makeScrew` returns Group. Good.

Potential TS issue `makeJewel` returns Group. Good.

Potential TS issue `makeBridge` returns Mesh. Good.

Potential TS issue `roundedRectShape` returns Shape. Good.

Potential TS issue `addHole` shape. Good.

Potential TS issue `makeLabelSprite` returns Sprite. Good.

Potential TS issue `addLabel` default offset. Good.

Potential TS issue `labels` update. Good.

Potential TS issue `scene.traverse` with `(obj as THREE.Mesh).isMesh`. `isMesh` property on Object3D? Type cast. Good.

Potential TS issue `obj.castShadow = true;` Object3D has castShadow? Yes Object3D has castShadow? Actually Mesh has, Object3D has castShadow? In three, Object3D has castShadow property? I think yes (Object3D). Good.

Potential TS issue `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` Good.

Potential TS issue `key.shadow.mapSize.set(2048,2048);` Good.

Potential TS issue `key.shadow.camera.left = -25;` DirectionalLightShadow camera is OrthographicCamera. Good.

Potential TS issue `key.shadow.bias = -0.0005;` Good.

Potential TS issue `rim` DirectionalLight. Good.

Potential TS issue `scene.add(key.target)`? DirectionalLight target default at 0. If we set target position, need add target. We can leave default. For rim, default target 0. Fine. No need.

Potential TS issue `const groundMat = new THREE.MeshStandardMaterial(...)`. Good.

Potential TS issue `ground.rotation.x = -Math.PI/2;`. Good.

Potential TS issue `scene.add(ground);`. Good.

Potential TS issue `const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);` The RoomEnvironment object not disposed. Fine.

Potential TS issue `pmrem.dispose();` after. Good.

Potential TS issue `scene.environment = envRT.texture;`. Good.

Potential TS issue `const pmrem = new THREE.PMREMGenerator(renderer);`. Good.

Potential TS issue `renderer` created before. Good.

Potential TS issue `const composer = new EffectComposer(renderer);`. Good.

Potential TS issue `const renderPass = new RenderPass(scene, camera);`. Good.

Potential TS issue `const bokehPass = new BokehPass(scene, camera, { focus: 48, aperture: 0.00008, maxblur: 0.008 });`. Good.

Potential TS issue `const outputPass = new OutputPass();`. Good.

Potential TS issue `composer.addPass`. Good.

Potential TS issue `composer.setSize`. Good.

Potential TS issue `renderer.setSize`. Good.

Potential TS issue `camera.aspect`. Good.

Potential TS issue `controls.update()`. Good.

Potential TS issue `clock.getDelta()`. Good.

Potential TS issue `if (!watch.paused) watch.step(dt);`. Good.

Potential TS issue `const s = watch.state();`. Good.

Potential TS issue `applyState(s);`. Good.

Potential TS issue `updateLabels();`. Good.

Potential TS issue `updateExplodeAnimation(dt);`. Good.

Potential TS issue `composer.render();`. Good.

Potential TS issue `if (firstFrame) { ... }`. Good.

Potential TS issue `window.__ready` any. Good.

Potential TS issue `window.addEventListener('keydown', (event) => { ... });` event inferred KeyboardEvent. Good.

Potential TS issue `event.key.toLowerCase() === 'e'`. Good.

Potential TS issue `if (event.key === ' ')`. Good.

Potential TS issue `event.preventDefault()` for space. Good.

Potential TS issue `toggleExplode` function declaration hoisted. Good.

Potential TS issue `pauseBtn` click. Good.

Potential TS issue `document.body.appendChild(btn); document.body.appendChild(pauseBtn);`. Good.

Potential TS issue `btn.style.cssText = ...` easier. Use `btn.style.cssText = 'position:fixed;...'`. Good.

Potential TS issue `pauseBtn.style.cssText`. Good.

Potential TS issue `document.body.style.cssText = 'margin:0; background:#050505; overflow:hidden;'` But this would override? Body no other. Good. But if set cssText, okay. Use individual.

Potential TS issue `renderer.domElement.style.display = 'block';`. Good.

Potential TS issue `document.body.appendChild(renderer.domElement);`. Good.

Potential TS issue `window.innerWidth` etc. Good.

Potential TS issue `window.devicePixelRatio`. Good.

Potential TS issue `Math.min(window.devicePixelRatio, 2)`. Good.

Potential TS issue `renderer.setPixelRatio`. Good.

Potential TS issue `renderer.setSize`. Good.

Potential TS issue `renderer.toneMapping = THREE.ACESFilmicToneMapping;`. Good.

Potential TS issue `renderer.toneMappingExposure = 1.15;`. Good.

Potential TS issue `renderer.shadowMap.enabled = true;`. Good.

Potential TS issue `renderer.shadowMap.type = THREE.PCFSoftShadowMap;`. Good.

Potential TS issue `renderer.outputColorSpace = THREE.SRGBColorSpace;`. Good.

Potential TS issue `scene.background = new THREE.Color(0x050505);`. Good.

Potential TS issue `scene.fog = new THREE.FogExp2(0x050505, 0.008);`? Could add. But fog may darken. Maybe not.

Potential TS issue `camera = new THREE.PerspectiveCamera(38, aspect, 0.1, 200);`. Good.

Potential TS issue `camera.position.set(18,42,32);`. Good.

Potential TS issue `controls.target.set(2,1,1);`. Good.

Potential TS issue `controls.minDistance=12; maxDistance=110; maxPolarAngle=Math.PI*0.49;`. Good.

Potential TS issue `controls.enableDamping=true; dampingFactor=0.06;`. Good.

Potential TS issue `controls.update();`. Good.

Potential TS issue `scene.add(controls?)` no.

Potential TS issue `const key = new THREE.DirectionalLight(0xfff2e0, 3.2);`. Good.

Potential TS issue `key.position.set(18,30,20);`. Good.

Potential TS issue `key.castShadow=true;`. Good.

Potential TS issue `key.shadow.mapSize.set(2048,2048);`. Good.

Potential TS issue `key.shadow.camera.left = -25;` etc. Good.

Potential TS issue `key.shadow.camera.near = 1; key.shadow.camera.far = 100;`. Good.

Potential TS issue `key.shadow.bias = -0.0005;`. Good.

Potential TS issue `scene.add(key);`. Good.

Potential TS issue `const fill = new THREE.DirectionalLight(0xbfd4ff, 1.2); fill.position.set(-20,18,-12); scene.add(fill);`. Good.

Potential TS issue `const rim = new THREE.DirectionalLight(0x9fc4ff, 2.2); rim.position.set(-15,20,-25); scene.add(rim);`. Good.

Potential TS issue `const hemi = new THREE.HemisphereLight(0xffffff,0x111111,0.25); scene.add(hemi);`. Good.

Potential TS issue `scene.traverse` after all. Good.

Potential TS issue `if ((obj as THREE.Mesh).isMesh) { obj.castShadow = true; obj.receiveShadow = true; }`. Good.

Potential TS issue `const ground = new THREE.Mesh(...); ground.receiveShadow=true; scene.add(ground);` before traverse. Good.

Potential TS issue `ground` not part. Good.

Potential TS issue `main_plate` cast shadow. Good.

Potential TS issue `renderer` appended before textures? We create renderer first, then textures. Good.

Potential TS issue `makeGenevaTexture` uses renderer. Good.

Potential TS issue `makePerlageTexture` uses renderer. Good.

Potential TS issue `makeEngravingTexture` no renderer. Good.

Potential TS issue `makeLabelSprite` no renderer. Good.

Potential TS issue `const genevaTex = makeGenevaTexture();` after renderer. Good.

Potential TS issue `const perlageTex = makePerlageTexture();`. Good.

Potential TS issue `const engravingTex = makeEngravingTexture();`. Good.

Potential TS issue materials. Good.

Potential TS issue `const rubyMat = new THREE.MeshPhysicalMaterial({ color: 0x9b0010, metalness: 0, roughness: 0.08, transmission: 0.65, thickness: 0.4, ior: 1.76, clearcoat: 1, clearcoatRoughness: 0.05, transparent: true, opacity: 0.95 });`. Good.

Potential TS issue `const blackMat = new THREE.MeshStandardMaterial({ color: 0x050505, roughness: 0.8, metalness: 0.2 });`. Good.

Potential TS issue `const bluedMat = new THREE.MeshPhysicalMaterial({ color: 0x1b3a7a, metalness: 1, roughness: 0.2, clearcoat: 0.5, clearcoatRoughness: 0.15, envMapIntensity: 1.3 });`. Good.

Potential TS issue `const steelMat = new THREE.MeshPhysicalMaterial({ color: 0xc9ced6, metalness: 1, roughness: 0.18, clearcoat: 0.4, clearcoatRoughness: 0.15, envMapIntensity: 1.4 });`. Good.

Potential TS issue `const brassMat = new THREE.MeshPhysicalMaterial({ color: 0xffffff, map: genevaTex, metalness: 1, roughness: 0.28, clearcoat: 0.25, clearcoatRoughness: 0.2, envMapIntensity: 1.2 });`. Good.

Potential TS issue `const plateMat = new THREE.MeshPhysicalMaterial({ color: 0xffffff, map: perlageTex, metalness: 1, roughness: 0.32, clearcoat: 0.1, clearcoatRoughness: 0.3, envMapIntensity: 1.1 });`. Good.

Potential TS issue `const goldMat = new THREE.MeshPhysicalMaterial({ color: 0xd4af37, metalness: 1, roughness: 0.2, clearcoat: 0.4, clearcoatRoughness: 0.15, envMapIntensity: 1.3 });`. Good.

Potential TS issue `const handMat = bluedMat;` maybe. Good.

Potential TS issue `const engravingMat = new THREE.MeshBasicMaterial({ map: engravingTex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1 });`. Good.

Potential TS issue `const labelMat` per sprite. Good.

Potential TS issue `const mainspringMat = bluedMat;` maybe. Good.

Potential TS issue `const hairspringMat = new THREE.MeshPhysicalMaterial({ color: 0x2a4f8f, metalness: 1, roughness: 0.22, side: THREE.DoubleSide, envMapIntensity: 1.4 });`. Good.

Potential TS issue `const mainspring = createSpiralRibbon(5.5, 0.35, 3.2, 0.07, 260, mainspringMat);` Good.

Potential TS issue `mainspring.mesh.name='mainspring'; mainspring.mesh.position.set(-4.2,0.8,0); addPart(mainspring.mesh);` Good.

Potential TS issue `const hairspring = createSpiralRibbon(4.5, 0.35, 2.2, 0.035, 260, hairspringMat);` Good.

Potential TS issue `hairspring.mesh.name='hairspring'; hairspring.mesh.position.set(8.5,1.2,-1.0); addPart(hairspring.mesh); hairspringUpdate = hairspring.update;` Good.

Potential TS issue `mainspring` variable name conflicts with part? fine.

Potential TS issue `addPart` function defined before use. Good.

Potential TS issue `parts` array. Good.

Potential TS issue `rot` object. Good.

Potential TS issue `addPart` should set name? We set names. Good.

Potential TS issue `addPart` adds to scene. Good.

Potential TS issue `main_plate` cylinder. Good.

Potential TS issue `main_plate_rim` torus. Good.

Potential TS issue `barrel_bridge` shape. Good.

Potential TS issue `train_bridge` shape. Good.

Potential TS issue `balance_cock` shape. Good.

Potential TS issue `pallet_bridge` shape. Good.

Potential TS issue `engraving` plane. Good.

Potential TS issue `seconds_track` torus. Good.

Potential TS issue `mainspring_barrel` mesh. Good.

Potential TS issue `barrel_rim` child. Good.

Potential TS issue `arbor` cylinder. Good.

Potential TS issue `ratchet_wheel` gear. Good.

Potential TS issue `click` box. Good.

Potential TS issue `crown` cylinder. Good.

Potential TS issue `stem` cylinder. Good.

Potential TS issue `setting_lever` box. Good.

Potential TS issue wheel pairs. Good.

Potential TS issue `addWheelPair` function. Good.

Potential TS issue `addWheelPair` uses `name.replace('_wheel','_pinion')`. For `escape_wheel` -> `escape_pinion`. Good. For `center_wheel` -> `center_pinion`. Good.

Potential TS issue `wheel.userData = { teeth, pinion: pinionTeeth, radius, pinionRadius };` Good.

Potential TS issue `pinion.userData = { teeth: pinionTeeth, pinion: 0, radius: pinionRadius, pinionRadius: 0 };` Good.

Potential TS issue `scene.add` via addPart. Good.

Potential TS issue `rot` keys set in addWheelPair? We can set outside after return. Or inside:
```
rot[wheel.name] = wheel; rot[pinion.name] = pinion;
```
Good.

Potential TS issue `addWheelPair` returns. Good.

Potential TS issue `const center = addWheelPair('center_wheel', 80, 12, 4.0, 0.6, 0,0,0.9,0.4,5,steelMat,steelMat);` Good. But `center` variable name conflicts with state? no. Use `centerPair`. Good.

Potential TS issue `const thirdPair = ...`. Good.

Potential TS issue `const fourthPair = ...`. Good.

Potential TS issue `const escapePair = ...`. Good.

Potential TS issue `rot` keys set inside. Good.

Potential TS issue `barrel` mesh rot key. Good.

Potential TS issue `mainspring` rot key. Good.

Potential TS issue `cannon_pinion` rot key. Good.

Potential TS issue `minute_wheel` rot key. Good.

Potential TS issue `minute_wheel_pinion` rot key. Good.

Potential TS issue `hour_wheel` rot key. Good.

Potential TS issue `pallet_fork` group rot key. Good.

Potential TS issue `balance_wheel` group rot key. Good.

Potential TS issue hands rot keys. Good.

Potential TS issue `second_hand` rot key. Good.

Potential TS issue `minute_hand` rot key. Good.

Potential TS issue `hour_hand` rot key. Good.

Potential TS issue `mainspring_barrel` rot key. Good.

Potential TS issue `mainspring` rot key. Good.

Potential TS issue `ratchet_wheel` not rot. Good.

Potential TS issue `crown` not rot. Good.

Potential TS issue `stem` not rot. Good.

Potential TS issue `setting_lever` not rot. Good.

Potential TS issue `click` not rot. Good.

Potential TS issue `arbor` not rot. Good.

Potential TS issue `jewel` not rot. Good.

Potential TS issue `screw` not rot. Good.

Potential TS issue `engraving` not rot. Good.

Potential TS issue `seconds_track` not rot. Good.

Potential TS issue `main_plate` not rot. Good.

Potential TS issue `bridges` not rot. Good.

Potential TS issue `parts` includes all. Good.

Potential TS issue `addPart` for `mainspring_barrel` with child rim. Good.

Potential TS issue `barrel_rim` child name unique. Good.

Potential TS issue `balance_wheel` children names unique. Good.

Potential TS issue `pallet_fork` children names unique. Good.

Potential TS issue `jewel` children names maybe duplicate across groups? Child names can duplicate? Requirement unique names for parts, not necessarily children. But we can make child names include jewel index. In makeJewel, child names `jewel_1_chatons`? Need unique. Use `name + '_chatons'`, `name + '_ruby'`. Good. For screws `name + '_head'`, `name + '_slot'`. Good. For balance `balance_rim`, etc. Good.

Potential TS issue `makeJewel` group name `jewel_1`. Child names unique. Good.

Potential TS issue `makeScrew` group name `screw_1`. Child names unique. Good.

Potential TS issue `mainspring_barrel` child `barrel_rim`. Good.

Potential TS issue `balance_wheel` children. Good.

Potential TS issue `pallet_fork` children. Good.

Potential TS issue `parts` unique names. Good.

Potential TS issue `main_plate_rim` name. Good.

Potential TS issue `seconds_track` name. Good.

Potential TS issue `engraving` name. Good.

Potential TS issue `crown` etc. Good.

Potential TS issue `window.__watch.parts` includes `mainspring_barrel` etc. Good.

Potential TS issue `window.__watch` object `parts` property. Good.

Potential TS issue `window.__watch.paused` property. Good.

Potential TS issue `window.__watch.explode` function. Good.

Potential TS issue `window.__watch.reset` etc. Good.

Potential TS issue `window.__ready`. Good.

Potential TS issue `window.__scene`, etc. Good.

Let's write final code now. Need ensure code block only. Use ```ts.

Double-check `createSpiralRibbon` update function: `const theta = turns * Math.PI * 2 * u + angle * (1 - u);` For hairspring, inner end at u=0 rotates by angle, outer fixed. Good. For mainspring, angle 0. Good.

Need `mesh.position.y` for spiral. Good.

Need `hairspringUpdate` called in applyState. Good.

Need `reset` calls `hairspringUpdate(0)`. Good.

Need `state` at t=0 balance 0. Good.

Need `pallet` at t=0 0.2. Good.

Need `reset` "every angle to 0" maybe set pallet 0? We set rot rotations 0 but state next. Fine.

Need `step` with dt. Good.

Need `watch` object. Good.

Need `applyExplode` public. Good.

Need `toggleExplode` button text. Good.

Need `updateExplodeAnimation` with dt. Good.

Need `explodeCurrent` initial 0. Good.

Need `applyExplode(0)` after offsets. Good.

Need `parts` userData. Good.

Need `labels` update. Good.

Need `firstFrame`. Good.

Need `composer.render`. Good.

Need `renderer.setAnimationLoop`. Good.

Need `window.__ready` after first frame. Good.

Potential issue `BokehPass` with `OutputPass` and `renderer.toneMapping` may make labels blurry. Fine.

Potential issue `BokehPass` focus 48, camera distance ~55. Good.

Potential issue `BokehPass` maxblur 0.008. Good.

Potential issue `EffectComposer` render target size with pixel ratio. Fine.

Potential issue `renderer.setPixelRatio` before composer. Good.

Potential issue `composer.setSize` on resize. Good.

Potential issue `camera.aspect` update. Good.

Potential issue `renderer.setSize` update. Good.

Potential issue `window.innerWidth` etc. Good.

Potential issue `document.body` exists. Script at end? The file is module? It will run after body? In browser, script module deferred. Good.

Potential issue `document.body.appendChild` if body null? Module deferred. Good.

Potential issue `window` exists. Good.

Potential issue `THREE` import. Good.

Potential issue `three/addons` import. Good.

Potential issue no external. Good.

Let's produce final.