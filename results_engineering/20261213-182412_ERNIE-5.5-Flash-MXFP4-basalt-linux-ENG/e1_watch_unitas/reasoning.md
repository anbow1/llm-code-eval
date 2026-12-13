We need answer single ts code block nothing else. Need write complete TS file compiling strict, Three.js. Need implement sophisticated watch. Need be careful API imports: * as THREE from 'three'; addons OrbitControls from 'three/addons/controls/OrbitControls.js'; RoomEnvironment from 'three/addons/environments/RoomEnvironment.js'; maybe BokehPass from 'three/addons/postprocessing/BokehPass.js'; EffectComposer, RenderPass, OutputPass? Need no external assets. Must compile strict. Need window __watch parts etc.

We need design geometry. Need at least 40 meshes unique names, data for train wheels. Need state exact. Need mechanics, motion.

Let's parse requirements meticulously.

Scene x-z plane, plate horizontal, wheel axes vertical y. Unit mm. Movement dimensions 6497 large pocket watch: diameter ~37mm? ETA 6497 36.6 mm? Unitas 6497 36.6 x 4.5mm. Use radius 18.3 mm plate. Need many parts inside. Camera above/front. Orbit controls. Labels. Textures procedural.

Mechanics:
barrel -> center -> third -> fourth -> escape. Each wheel drives pinion next; opposite. Given example barrel 72, center 80/pinion12, third 75/pinion10, fourth 80/pinion10, escape15/pinion8. Check ratios:
(center 80 / third pinion 10)*(third 75/fourth pinion10)=8*7.5=60 yes.
fourth 80/escape pinion 8=10. barrel72/center pinion12=6. Good.
Placement distance between axes of wheel and next wheel = wheel.radius + next.pinionRadius. Note convention: wheel drives pinion of next: distance = wheel radius + pinion radius. Need position wheels such that chain distances. We can lay along maybe an arc/line. Need fit within plate. Need place center axis at (0,0) (carries minute hand at center). Fourth wheel also needs small seconds hand likely offset? In 6497 small seconds at 6? Actually Unitas 6497 has small seconds at 6 o'clock? Unitas 6497 small seconds at 6? ETA 6497 is small seconds, yes subdial at 6. Need center wheel center at 0, fourth wheel at (0,? maybe z 10). Need place chain accordingly. Let's compute using example module 0.1. Radius wheel = teeth*0.05: barrel 3.6; center 4.0; third 3.75; fourth 4.0; escape 0.75. Pinion radius = leaves*0.05: center pinion 0.6, third pinion0.5, fourth pinion0.5, escape pinion0.4.
Distances:
barrel->center = barrel radius 3.6 + center pinion 0.6 = 4.2.
center->third = center radius 4.0 + third pinion 0.5 = 4.5.
third->fourth = third radius 3.75 + fourth pinion 0.5 = 4.25.
fourth->escape = fourth radius 4.0 + escape pinion 0.4 = 4.4.
Total if straight chain from barrel through center to fourth to escape: 4.2+4.5+4.25+4.4 =17.35. Fits 36.6 diameter radius 18.3. But fourth needs at center? Actually center at 0 and fourth maybe at z 10 to display subseconds. Chain geometry can route around. Need all axes positions with distances exact. Need center at (0,0). Barrel maybe (-10, -?); third etc. We can arrange aesthetically and physically. Need escape near pallet fork and balance.

In actual movement, barrel at upper left? Let's choose top view: x horizontal right, z downward? Camera from above maybe (0, 30, 20) looking at origin; screen x horizontal, z vertical. Place center at (0,0). Fourth wheel perhaps at (0, 11) for seconds subdial. Need chain from center to third to fourth to escape. Third must at distance 4.5 from center and fourth distance 4.25. If center at (0,0), fourth at (0,11): two possible third positions intersection circles radius 4.5 around center and 4.25 around fourth. Distance center-fourth=11. For third: x^2+z^2=20.25; x^2+(z-11)^2=18.0625. subtract: -22z+121=-2.1875 =>22z=123.1875=>z=5.599; x=sqrt20.25-31.35 impossible. So center-fourth cannot be 11 with given distances? Wait center->third 4.5, third->fourth 4.25 total 8.75 max. So fourth must be within 8.75 from center. Actual small seconds at 6 could be ~10mm from center? But tooth distances small. Hmm if center axis at center and fourth at 6 with radius ~? actual 6497 center seconds? Let's recall Unitas 6497 has small seconds at 6, center wheel at center? It has center wheel? The small seconds is fourth wheel at 6 o'clock, distance perhaps 9mm. But our radius calculations maybe module 0.1 too small? Real module 0.12? Given example use module 0.1, radius distances small. Need all fit. Could use fourth at (0, 7). Chain from center to third to fourth. center(0,0), fourth(0,7): intersection of circles 4.5 and 4.25. Subtract x^2+z^2=20.25; x^2+(z-7)^2=18.0625 => -14z+49=-2.1875 => z=3.6518; x=sqrt(20.25-13.335)=2.628. Third at x ~2.63,z3.65. Third->fourth distance 4.25. Good. Then barrel distance from center 4.2. Place barrel at perhaps (-4.2,0) or elsewhere. Third->fourth path. Escape distance from fourth 4.4, escape near perhaps (4.0,8) etc. Need escape wheel 15 radius 0.75 and pallet fork. Need place.

But center at (0,0), fourth at (0,7) means small seconds at 6 o'clock (z=7). Good. Third at maybe (2.63,3.65). Barrel at (-4.2,0). Escape at (4.3? from fourth) maybe (4.2,7) distance from fourth =4.2? Need exact 4.4. Choose escape (4.4,7). This is right of fourth, near rim? radius 4.4+0.75=5.15 from center (0,7) actually distance from origin sqrt(4.4^2+7^2)=8.27, within 18.3. Fine. Pallet fork between escape and balance. Balance large radius maybe 5.5? 6497 balance ~10.5mm diameter? radius 5.25. Could place balance center at (8, -6)? Need within plate and avoid wheels. Balance cock at maybe (8, -6). Escape at (4.4,7), distance balance-escape sqrt(3.6^2+13^2)=13.5, too far for pallet fork. Pallet fork must interact escape and balance. Need balance near escape. Real balance is large at bottom? Small seconds at 6, balance at 12 maybe. Escape near 4-5. Could place balance at (10, 4) perhaps. Need distance to escape ~5-7. Let's design.

Actual Unitas 6497: balance at 12? Looking at dial: small seconds at 6, crown at 3? Movement layout: barrel at 9? center at center, fourth at 6, escape near 4, balance at 12. Hmm.

Our chain from center to fourth at 7; escape at (4.4,7), balance maybe (10, 3) (right and up). Distance escape-balance ~7.2. Pallet fork can span. Balance radius 5.5, center (10,3) distance 10.4 from center within plate? plate radius 18.3; outer extent 15.5. Good. But crown at 3 o'clock x=18; stem. Movement width.

Need all parts unique names. Need train wheel data userData. Need wheel meshing distance from axes exactly. Need account "explode(0) distance equals radius + pinionRadius". We'll position axis group and then explode offsets. But note "placement with explode(0) distance..." If exploded, parts moved. Need each mesh own direction. We'll define explode offsets.

Need at least 40 separate meshes with unique names. Parts array array of THREE.Object3D, each unique name. Each object can be Group? They say each with unique name, including meshes. We'll make many Object3D groups, but at least 40 separate meshes? "At least 40 separate meshes, with unique names" likely add mesh objects to parts. We can create groups but also 40 mesh children. parts array can contain groups and meshes. Need ensure all named. We'll aim >100 meshes.

Need metalness with env map. Create RoomEnvironment with PMREMGenerator. Need be careful no network. import RoomEnvironment. Use new RoomEnvironment() perhaps requires renderer? In recent three, RoomEnvironment constructor no args? It takes renderer optional? Let's check current three r170: RoomEnvironment extends Scene, constructor() { super(); ... } maybe no renderer. Examples: const environment = new RoomEnvironment( renderer );? In r160, RoomEnvironment(renderer?) maybe. We'll avoid uncertainty by constructing PMREM from RoomEnvironment? Need compile. In three/addons/environments/RoomEnvironment.js exports class RoomEnvironment extends Scene { constructor() { ... } }. Usually `new RoomEnvironment()` and `pmremGenerator.fromScene(environment, 0.04).texture`. We'll use no args.

Need postprocessing? BokehPass can add DOF. But with orthographic? Camera perspective. EffectComposer. Need manage resize. However BokehPass requires depth; can be expensive but okay. Could skip BokehPass to reduce complexity, "welcome" optional. Need studio macro, soft shadows. Could add subtle vignette? We can use simple renderer, shadows, ACES, environment. Avoid postprocessing complications. Could use BokehPass? Need import and implement maybe. It complicates output and strict types. We can use EffectComposer RenderPass BokehPass OutputPass? With ACES renderer toneMapping, output pass may apply tone mapping? Could cause. Simpler no postprocessing. "shallow depth of field welcome" optional. Maybe add CSS vignette via scene background? Not necessary. We can add DOM labels.

Need all geometry. Let's plan architecture.

TS strict:
- Imports.
- Interfaces for WatchState and PartRecord maybe.
- Window augmentation? We can use `(window as any)` all exposures. No need declare.
- Need initialize after DOM. script in body appended canvas. No HTML.
- Use DOM elements labels. Could create label layer div. Since no other HTML. Use document.createElement.

Renderer:
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference:'high-performance'});
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0; outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
scene = new THREE.Scene(); background dark #070707 maybe. fog? no.
camera PerspectiveCamera(32, aspect, 0.1, 200); position maybe (0, 34, 24) looking at (0,0,3). Need frame movement diameter 37. FOV 32 at distance 42 gives vertical span ~24? Need movement 37 wide; aspect maybe 1.6. Vertical span = 2*d*tan(16°)=0.573*d. Need 37? d ~64. But camera angled. Use camera position (0, 38, 26), target (0,0,2). Distance ~46. FOV 35 vertical span 29; width 46. Good enough maybe. Need close enough see teeth. Could use camera position (0, 34, 28) and FOV 35; target 0. Movement diameter 37 projected width. OrbitControls minDistance 15 max 100, target (0,0,2), enableDamping. Maybe camera at (0, 38, 30) and fov 38. Let's estimate vertical: distance to target sqrt(38^2+28^2)=47.2; fov 36 vertical span 30.7. With aspect 1.6 width 49. Movement 37 fits. Good. We want macro close. Fine.

Lighting: Hemisphere? Key DirectionalLight warm/cool. Ambient low. Use environment for reflections. Add key directional (10,25,12) intensity 3; fill (-15,12,-8) intensity 1.5; rim (0,8,-20) intensity 3. Use rect area? RectAreaLight requires uniforms? Could use SpotLight. Soft shadows PCF. Add point? Directional casts shadows with map 2048. Need shadow camera. Use renderer physicallyCorrect? Removed. Use intensity units.

Materials:
- environment map assigned to scene.environment. For metals need envMapIntensity.
- Brass: MeshPhysicalMaterial({color:0xc7a04a, metalness:1, roughness:0.28, clearcoat:0.2? envMapIntensity:1.2})
- Steel: color 0xb8bcc0 metalness1 roughness0.22
- rhodium: 0xd8d8d8 metalness1 roughness0.18
- blued steel: 0x1b3f8f metalness0.9 roughness0.25.
- ruby: MeshPhysicalMaterial({color:0x8c0f24, metalness:0, roughness:0.12, transmission:0.65, thickness:0.6, ior:1.76, clearcoat:1, transparent:true, opacity?}) with transparent transmission. Need transmission requires renderer? Works.
- gold chaton.
- plate with canvas textures.

Procedural textures:
1. Geneva stripes texture: Canvas 1024x1024, base brass/gold maybe. Draw diagonal stripes with gradients, lines. Use CanvasTexture, repeat? For bridge surfaces. Need apply to bridge top and maybe side? We can create material with map. Need texture anisotropy. We can set wrap repeat. For bridge geometry extruded shape in x-z plane with thickness y. ExtrudeGeometry shape in XY then rotate? We need top surfaces. We can create shape in x-z? Three Shape is 2D XY; Extrude along Z by depth; then rotate X 90 to make plate horizontal (extrude along y). For shapes in x-z plane, define shape coords x,z and extrude depth y; rotate geometry? If Shape uses x,y coordinates; extrude along z; rotateX(Math.PI/2) maps local y to? Rotation X 90: y->z? Let's derive: rotateX(π/2): (x,y,z) -> (x, -z, y) maybe. If shape plane XY with y coordinate as z, extrude z thickness. After rotateX(π/2), original y becomes z, original z becomes -y. So top at y=0, bottom y=-depth. Good. Use shape coordinates (x, z). Then mesh position y = thickness etc. We need map on top face. ExtrudeGeometry UV generator default maps x,y; after rotate, top map orientation may be okay. We can use material array? ExtrudeGeometry groups material index 0 front/back, 1 sides. Could assign [topMaterial, sideMaterial] with bevel. But top/back both same. Fine. Need "polished bevels (chamfered edges)" use bevelEnabled true, bevelSegments 2, bevelSize 0.15, bevelThickness 0.1. Top material map. Good. Bridges use extruded shapes with holes maybe. Shape holes. Need shapes of bridges around wheels and balance cock.

2. Perlage texture: Canvas 512; fill plate color; draw overlapping circles grid with radial gradients/rings. Use as map on plate top. Need correct mapping. For plate cylinder top, CylinderGeometry UV top? We can use CircleGeometry with perlage material as top overlay, cylinder sides separate. Cylinder geometry material array [side, top, bottom] maybe. Top UV. Use CircleGeometry radius 18.3, segments 128, rotateX(-π/2) and y=thickness? Could add separate plate top mesh with CircleGeometry and perlage texture. Main plate cylinder sides. Or use CylinderGeometry with material array, top material map. But UV mapping top of cylinder is circular. Good. Create cylinder height 1.2, radius 18.3, radialSegments 128; materials [side, top, bottom]. Top map. Use group? Main plate mesh. Need plate holes? Maybe not.

Need create wheel teeth. Critical: real toothed gears, extruded THREE.Shape with teeth. Need function createGearGeometry(teeth, module, thickness, options). Each tooth approximated as polygon in x-z? Use Shape with alternating radii. Standard gear: root radius = pitchR - 1.25m? addendum = m; dedendum =1.25m. For module 0.1, tooth height ~0.225. Need teeth visible. Use 4 points per tooth: root start, tip start, tip end, root end. Or involute-ish. Shape points around. Need holes for spokes/crossings. "wheels with spokes (crossings), not solid discs". Need gear with central hole and spoke cutouts. Could create Shape with outer toothed contour and holes: central hole and 4/5/6 spoke openings. ExtrudeGeometry with holes. But pinion separate small toothed part on same axis. We can create gear shape with holes in shape. Need shape hole paths. For each wheel with radius > maybe 2, cut 4-6 sector/rounded openings between hub and rim. Simpler: create holes as circles/rounded rectangles? Use Path with arcs. Need no self-intersect. We'll create N=4 or 5 curved sector holes between hub radius and rim radius. For gear with spokes, central hub remains; holes as annular sectors between hubR and rimR. Path: start at angle a0, line/arc outer, etc. Need correct. Could use shape.holes.push(path). Need path orientation opposite? Three handles. Use Path points. For each sector between spokes, use two arcs. Could use absarc for outer and inner. Path.absarc(cx,cy,r,start,end,clockwise). Need path in local XY. Shape outer coordinates. Then holes. Fine.

Need teeth count and shape. Use `THREE.Shape` with points:
const step=2π/teeth.
for i:
angle center = i*step
root radius rRoot = pitchR - 1.25m
tip radius rTip = pitchR + 1.0m
points:
root at angle center - step*0.28
tip at center - step*0.15
tip at center + step*0.15
root at center + step*0.28
then next root etc.
Need path closed. Actually each tooth sequence. Use lineTo.
Add central hole? If using holes. For pinion no spokes, central hole maybe.

Important meshing distances use pitch radii = module*teeth/2. We set positions from data. Rotation angles from state: wheel group rotates around y. Need mesh orientation. Our gear geometry lies in x-z? Shape local XY rotated. The teeth mesh physically if axes distance pitchR + pinionR. Need initial phase alignment to ensure teeth mesh? Requirement "so the teeth really mesh" with distance. But if rotation phases arbitrary, teeth may overlap visually. We can set initial phase maybe half tooth offset for meshing? But state angles exact. Need at assembled, the wheel and pinion teeth positions should interlock. We can adjust geometry orientation offset for each gear (rotation y) so teeth interleave. But when rotating, exact ratios and opposite direction maintain mesh? The state formulas: center positive, third negative etc. For barrel negative? Let's verify directions:
center = +2π tau/3600.
barrel = -center * center.pinion / barrel.teeth (negative) -> barrel and center opposite.
third = -fourth * fourth.pinion/third.teeth. fourth positive. third negative. center positive. Are center and third opposite? yes center positive third negative. fourth and third opposite. fourth positive. escape negative. All alternate. Good.
But relation between fourth and center? center positive, third negative, fourth positive, center also positive. They are not directly meshed, so okay. Escape negative.

Need phase offsets to align. The angular relation for external gears: θ2 = - (N1/N2) θ1 + phase. Our state formulas align ratios with signs. Need phase constants so teeth intermesh. We can set each gear's group rotation.y = state.angle + phase[i]. Need calculate phase from initial positions and tooth angular offset. For a gear with teeth N and pinion n, at contact line between centers, tooth of wheel should fit gap of pinion. If axes along vector. We can set phase approximate. Requirement likely not visually test exact meshing beyond distance; but we can make good. Need compute phase using contact direction. For wheel i at position p_i, next pinion at p_j. At t=0, wheel angle 0. We need tooth pattern phase. Could choose phases such that at contact direction, one has tooth center and other gap center. But because both rotate, the phase relation must satisfy θ_j = -(N_i/n_j) θ_i + const. We can define phase_j = base - ratio*phase_i. With all state angles zero at t=0, need positions. We can compute phase for each axis maybe based on contact angle. Let's derive.

Gear geometry: tooth centers at local angle 0? Our shape with first tooth centered around angle 0? In loop i=0 center=0, tips at ±0.15step. So tooth center at local angle 0. For gear wheel i, world tooth angular position = rotationY? Need mapping local XY to x-z after rotateX. Need determine sign. If shape local x,y -> world x,z? rotateX(π/2): local (x,y,z) -> world (x, -z, y) as above. Local angle φ measured from +x toward +y; world x=cosφ, z=sinφ (since y -> z). So local angle φ corresponds world direction angle in x-z with z=sin. Rotation about Y in Three: positive rotation y transforms x->? RotationY θ: x' = cosθ x + sinθ z, z' = -sinθ x + cosθ z. For local point angle φ world (cosφ, sinφ in x,z). After rotationY θ: x'=cosθ cosφ + sinθ sinφ = cos(φ-θ); z'=-sinθ cosφ + cosθ sinφ = sin(φ-θ). So world angle = φ - θ. Thus rotation y positive decreases world angle. Fine. Contact direction angle α from wheel i to pinion j. World tooth center angle = local φ - rotation. For tooth center at local 0, world angle = -rotation_i. For gear with N teeth, tooth centers at -rotation_i + 2πk/N.

Pinion at j has teeth n, tooth centers at -rotation_j + 2πl/n. Direction from pinion to wheel is α+π. At contact, wheel tooth center should align with pinion gap. Pinion gap centers are halfway between teeth: -rotation_j + π/n + 2πl/n. For wheel tooth at α: -rotation_i + 2πk/N = α. For pinion gap at α+π: -rotation_j + π/n + 2πl/n = α+π. At t=0 rotations 0, phases maybe. We can choose rotation_i = -α + 2πk/N; rotation_j = -(α+π) + π/n + 2πl/n. But phases are arbitrary per gear. Since state angles at t=0 zero, set group rotation = state + phase. Need phase_i = -α + 2πk/N? For gear i, to have tooth center at contact. phase_j = -(α+π)+π/n + 2πl/n. But if gear i also meshes previous, cannot satisfy all independent? There is a global phase relation. For a gear train, phases determined recursively. We can set center phase perhaps based on barrel contact; then third phase from center contact; fourth from third; escape from fourth. But also barrel-center. Let's set barrel phase to align with center maybe. Need each wheel's phase. We can compute recursively:
phase_center arbitrary 0.
For barrel -> center: barrel drives center pinion. Contact direction from barrel to center α_bc. We need barrel tooth at α_bc and center pinion gap at α_bc+π. Given center phase 0, center pinion gap at contact requires relation for phase_barrel? Actually phase_center fixed. For external mesh, phase_barrel = ? From formula: phase_center = -(α_bc+π)+π/n_center + 2πl/n_center (mod 2π/n_center). But phase_center is fixed; may not equal. We can instead choose phase_center to satisfy barrel? Since barrel phase can be set. Let's derive relation between phases for a mesh:
At contact direction α from i to j:
Tooth of i at α: -phase_i + 2πk/N_i = α (mod 2π/N_i)
Gap of j at α+π: -phase_j + π/n_j + 2πl/n_j = α+π (mod 2π/n_j)
These congruences. We can choose phase_i arbitrary, then solve phase_j. But if phase_i set, phase_j determined modulo 2π/n_j. For a chain, set barrel phase arbitrary, solve center, then third, fourth, escape. But center also? center drives third; okay. Barrel->center. That works. The center phase determined by barrel. It doesn't need any other. Good.
For wheel i to pinion j:
Need choose k,l integers. We can solve phase_j = - (α+π) + π/n_j - 2π l/n_j? Wait equation: -phase_j + π/n_j + 2πl/n_j = α+π (mod 2π/n_j). So phase_j = -α - π + π/n_j + 2πl/n_j. Mod 2π/n_j. Choose l=0 maybe. This doesn't depend on phase_i! Hmm because tooth of i at α requires phase_i relation, but if phase_i arbitrary, the tooth may not be exactly at α. But because N_i teeth, there is always some tooth near α; exact mesh requires phase_i satisfy congruence. If not, teeth overlap. Need solve both. For given phase_i, contact may not align exactly; but if phase_i not satisfying, we can adjust by tooth index? Congruence exact. Need choose phase_i to satisfy. Since phase_i arbitrary from previous mesh, for it to mesh with next, it must satisfy its own contact congruence. This imposes phase_i. In a gear train, phase_i determined by previous, and may or may not allow exact mesh with next? In real gears, center distances and tooth counts designed; assembly phase can be chosen but if a gear has two meshes (center wheel meshes barrel pinion? Actually center wheel is driven by barrel; center pinion drives third. The center wheel and center pinion are on same axis with fixed relative orientation. This imposes relation between barrel mesh and third mesh. Need choose center wheel/pinion relative phase (arbor orientation) to satisfy both. We can rotate pinion relative to wheel independently? They are separate parts on same axis, but in real watch pinion fixed to wheel; can choose assembly. We can set initial orientation of center pinion relative to wheel to satisfy. Since we create separate meshes with their own phase offsets, we can choose. State rotates both same angle. Good.
Similarly third wheel/pinion same axis but can have relative phase.

So easiest: set each wheel group rotation = state angle + phase. For each mesh, create pinion with its own local rotation offset `pinionPhaseOffset` relative to wheel. We can choose phases recursively and relative offsets. But for visual only, can set approximate. Need maybe not overcomplicate.

Simpler: Create each axis group at position; add wheel mesh and pinion mesh as children. Set group rotation.y = state angle + phase. The pinion child has rotation.y = pinionOffset. The wheel mesh rotation 0. For meshing, choose phase for each axis and pinionOffset to satisfy both adjacent contacts. Could solve.

But requirement only says distance equals radius+pinion radius, not exact tooth phase. They may inspect positions and state. We can still implement approximate.

Need mainspring barrel: barrel is a wheel with teeth? The barrel has teeth 72 and contains mainspring. "mainspring_barrel, mainspring, arbor". Need barrel as toothed wheel maybe with open? Could create barrel drum as cylinder with gear teeth around; mainspring as flat spiral inside visible? Need visible? The barrel likely covers mainspring; could make barrel with cutout? We can create barrel gear ring (toothed) with spokes? Actually mainspring barrel is a drum with teeth, closed. To show mainspring, maybe make barrel as a ring gear with transparent/open top? Requirement mainspring visible? It says mainspring in barrel drives; parts include mainspring. We can make barrel as toothed ring with spokes? Hmm. Could create barrel wheel as gear with large central hole? Then mainspring spiral inside visible. But real barrel closed. For didactic, make barrel as open cage: outer toothed ring, bottom/top? We'll create barrel wheel gear with spokes maybe 6, central hole; inside a spiral mainspring (thin flat ribbon) and arbor. That shows. But "mainspring_barrel" as mesh. Need barrel data {teeth:72,pinion:12? Wait barrel has own pinion? UserData for each train wheel: { teeth, pinion, radius, pinionRadius } (teeth of wheel, leaves of its own pinion, pitch radii). For barrel, "barrel.teeth / center.pinion" ratio. Barrel's own pinion? The barrel itself is driven by mainspring; its "pinion" maybe not used? But data requires pinion. Example barrel 72, center 80/pinion12. Barrel has no pinion? It says each train wheel stores data {teeth, pinion, radius,pinionRadius}; for barrel maybe pinion? Could set barrel.pinion = 12? But barrel's pinion not meshed. They may expect barrel data with pinion maybe 12? Actually barrel is a wheel with teeth 72 and no pinion, but userData field required. Could set pinion: 12? Hmm. "barrel.teeth / center.pinion between 4 and 10" only barrel teeth. For barrel userData, set pinion maybe 0? But "pinion leaves of its own pinion"; barrel has no own pinion. Could set 12? Might be weird. Could set `pinion: 0, pinionRadius:0`? But then "each train wheel" includes barrel? It might expect pinion property. We can set barrel pinion=12? But no separate barrel pinion mesh? We can add a small "barrel_pinion" maybe not meshed. Better set `pinion: 12, pinionRadius:0.6`? But barrel doesn't have pinion. Yet user data schema requires. Could set `pinion: 0, pinionRadius: 0` and note? Tests may check >0? Hmm.

Maybe interpret barrel as wheel with its own pinion? In a going train, barrel has teeth and is driven by mainspring; no pinion. But user explicitly says "their pinions" for center, third, fourth, escape. Barrel not. Yet data object for barrel can have pinion? The example "barrel 72, center 80 / pinion 12..." The barrel's data maybe `{teeth:72,pinion:0,radius:3.6,pinionRadius:0}`. But "pinionRadius in mm" perhaps 0. I think okay. But to be safe, could set pinion to 12 and add barrel_pinion? But then ratio barrel.teeth/center.pinion unaffected. Add an extra small toothed part on barrel axis? Not physically. Better set 0. However tests may require all train wheel userData teeth,pinion,radius,pinionRadius numbers. 0 is number. Fine.

Need mainspring spiral geometry. Use TubeGeometry along spiral curve? Thin flat ribbon: could use ExtrudeGeometry of spiral shape? A flat spiral ribbon in x-z plane. Build Shape? A spiral as a thin strip with inner/outer edges. Use BufferGeometry custom ribbon: vertices along spiral with width in radial direction, thickness. Or use TubeGeometry with small radius but round not flat. Requirement thin flat spiral. We can create custom ribbon mesh: for t from 0..1, angle = turns*2π*t, r = r0 + (r1-r0)*t. Build two edges r±width/2, y top/bottom. Indices. Material blued steel. Add to barrel group, rotate with barrel? Mainspring is attached to arbor and barrel; in real, one end fixed to arbor, other to barrel; when running, arbor? For visual, mainspring can rotate with barrel? We can animate slight breathing? Not required. Keep with barrel group. But if barrel group rotates, mainspring rotates too. Fine.

Need arbor: central cylinder at barrel axis, maybe square. Name arbor. Add to parts. It could be static? Real arbor rotates when winding; not in state. Keep static. But mainspring barrel rotates around arbor. Good.

Need ratchet wheel, click, crown, stem, setting lever. Winding mechanism. Place crown at x=18? Movement radius 18.3. Stem along x from crown into movement at y maybe 0.5. Crown outside x=20.5. Ratchet wheel on top of barrel? In 6497, ratchet wheel at barrel arbor, click. Place ratchet wheel above barrel at y=2.0, radius 4? It meshes with click. Need unique names. Ratchet wheel toothed maybe 40 teeth. Click small lever. Crown at x=20.5, z=0? But movement center at 0; crown at 3 o'clock x=18.5. Stem from x=18.5 to x=10? y=0.5. Setting lever near. Need not collide.

Motion works: cannon pinion at center, minute wheel, hour wheel. Center wheel at (0,0), cannon pinion around center axis (friction). Minute wheel and hour wheel offset. Need 12:1. Need place minute wheel and hour wheel with meshing distances. Cannon pinion radius maybe 0.6? minute wheel radius 2.0, pinion? hour wheel radius 2.6? Need not exact? Requirement "cannon pinion, minute wheel and hour wheel (motion works, 12:1) drive hour hand." Need implement ratios. We can set cannon pinion 12 leaves? minute wheel 36 teeth? hour wheel? Standard motion works: cannon pinion (12) drives minute wheel pinion (12?) minute wheel (36) drives hour wheel (36?) ratio 12? Let's design: cannon pinion 12 teeth, minute wheel 36 teeth / pinion 12, hour wheel 36 teeth? Ratio cannon->minute wheel =36/12=3; minute wheel pinion 12 -> hour wheel 36 =3; total 9 not 12. Need 12:1. Could use cannon pinion 10, minute wheel 40/pinion 10, hour wheel 40? ratio4*4=16. Need 12 = (minuteWheel.teeth/cannonPinion)*(hourWheel.teeth/minuteWheel.pinion). Example cannon 12, minute wheel 36/pinion 12 =>3; hour wheel 48/pinion12=>4 total12. But hour wheel 48 teeth radius 2.4 at module0.1. Good. Need positions distances: cannon at center (0,0), minute wheel axis at distance cannon radius 0.6 + minute wheel pinion radius 0.6? If minute wheel pinion 12 r0.6, distance1.2 too close. Hmm cannon pinion radius 0.6, minute wheel pinion 0.6 -> axes 1.2 mm, but minute wheel radius 1.8. It would overlap center. In real motion works, cannon pinion at center, minute wheel nearby. Could use module 0.05 for motion works? But requirement one tooth size per mesh, not necessarily same as train. Use module 0.05. Cannon pinion 12 r0.3; minute wheel 36 r0.9, pinion 12 r0.3; hour wheel 48 r1.2, pinion? Need hour wheel maybe 48 with no pinion? It is driven by minute wheel pinion. Distance minute wheel axis to hour wheel axis = minute wheel radius 0.9 + hour wheel pinion? Wait each wheel drives pinion next: minute wheel (36) drives hour wheel pinion (12) distance = minute radius 0.9 + hour pinion radius 0.3 =1.2. Cannon pinion drives minute wheel pinion: distance = cannon radius0.3 + minute pinion0.3=0.6. Very close. Need place minute wheel at (0.6,0), hour wheel at (1.8,0) maybe. But hour wheel should be centered on center axis? In real hour wheel is concentric with center, driven by minute wheel. Ah yes hour wheel is a ring around center axis, not separate axis. It has internal teeth? Actually hour wheel is concentric with center, cannon pinion inside. Minute wheel drives hour wheel. So hour wheel axis at center (0,0), radius maybe 2.5, and minute wheel axis offset such that distance = hour wheel radius? But hour wheel is a wheel with teeth on outer? It meshes with minute wheel pinion? Wait motion works: cannon pinion (on center arbor) drives minute wheel; minute wheel pinion drives hour wheel (concentric). So hour wheel axis same as center, minute wheel axis offset. Distance between minute wheel axis and center = minute wheel radius + hour wheel pinion radius? But hour wheel is the wheel driven by minute wheel pinion, so hour wheel has teeth (internal? external) at center. The minute wheel's pinion drives hour wheel teeth. Distance = minute wheel pinion? Let's label: cannon pinion (at center) drives minute wheel (teeth) -> minute wheel rotates; minute wheel has pinion that drives hour wheel (teeth) at center. So distance center-minute axis = cannon pinion radius + minute wheel radius? Actually cannon pinion drives minute wheel teeth, distance = cannon radius + minute wheel radius. Then minute wheel pinion drives hour wheel teeth at center, distance = minute wheel pinion radius + hour wheel radius. Both must equal same center-minute distance. Need choose radii such that cannonR + minuteWheelR = minutePinionR + hourWheelR. Example module 0.05: cannon 12 r0.3; minute wheel 36 r0.9 => distance1.2. minute pinion 12 r0.3; hour wheel 48 r1.2 => distance1.5 not equal. Need choose hour wheel radius =0.9? 36 teeth r0.9, distance1.2. Ratio: cannon 12 -> minute 36 =3; minute pinion 12 -> hour 36=3 total9. Need 12. Could choose cannon 10 r0.25, minute wheel 40 r1.0 =>1.25; minute pinion 10 r0.25, hour wheel 50 r1.25 =>1.5 no. Need equality: r_cannon + r_minuteWheel = r_minutePinion + r_hourWheel. With module m, teeth: c + M = p + H. Ratio (M/c)*(H/p)=12. Need integer. Choose c=10, M=30 ratio3; p=10, H=40 ratio4 total12. Equality 10+30=10+40? 40=50 no. Need c+M = p+H => c-p = H-M. Ratio (M/c)*(H/p)=12. Let p=c? then H-M=0 => H=M, ratio (M/c)^2=12 not integer. Let c=12, M=36 ratio3; need H/p=4, H=4p. Equality 12+36 = p+4p=5p => p=9.6 not integer. c=10,M=40 ratio4; need H/p=3, H=3p. equality 50=4p => p=12.5. c=12,M=48 ratio4; H/p=3, H=3p; equality60=4p=>p15. c=15,M=45 ratio3; H/p=4, H=4p; equality60=5p=>p12. Great! c=15, M=45, p=12, H=48. Ratio (45/15)*(48/12)=3*4=12. Equality c+M=60, p+H=60. Module 0.05: cannon r0.375, minute wheel r1.125, minute pinion r0.3, hour wheel r1.2. Distance center-minute =1.5. Good. Place minute wheel at (1.5,0) maybe. Hour wheel at center radius1.2 with internal? It is a ring around center; but center wheel radius4.0 occupies same axis, so hour wheel must be above center wheel (different y). Fine. Minute wheel at x=1.5, z=0, y=2.0. Cannon pinion at center y=2.2. Hour wheel at center y=1.8, radius1.2. Need avoid center wheel at y=0.8. Good.

Need hour hand at center, minute hand at center. In real, hour hand on hour wheel, minute on cannon pinion. We'll create hands as meshes at y above. Need rotate according to state. Minute hand angle? State minute = center(t) = 2π tau/3600. But in watch, minute hand rotates clockwise. Our coordinate angle maybe. Need visual. `hand.rotation.y = -state.minute`? Since positive rotation y decreases world angle; to rotate clockwise when viewed from above? Camera above looking down, x right, z? If z down screen maybe. Need choose. Not critical. Use rotation.y = -angle maybe. State returns angles not wrapped. We'll rotate groups with `rotation.y = state.center` etc. For hands, minute group rotation.y = state.minute? If positive y rotation turns counterclockwise in x-z? Viewed from +y, positive y rotation is counterclockwise? Right-hand rule around +y: x-> -z? Actually positive y maps x to -z? Matrix: x'=cos x + sin z, z'=-sin x + cos z. A point at +x goes to z negative, which on screen if z down is up; that's counterclockwise? With x right, z down, +x to -z (up) is counterclockwise. Clockwise would negative. Use -state.minute. But exact formula not specified for hand rotation direction, just rotate with angles. We can use `rotation.y = -state.minute` or `state.minute`. Need labels maybe.

Need balance wheel: large ring with screws or smooth rim. Create torus? Torus in x-y plane by default; need horizontal x-z. TorusGeometry lies in XY plane with axis Z; rotateX(π/2) to horizontal. But balance wheel should rotate around y. Use group at balance position, add torus mesh rotated X. Add 2 arms? Balance wheel with screws: torus plus small cylinders around rim. Could use 8 screws as small cylinders. Need unique names? If each screw mesh unique names, parts. We can add. Balance wheel group rotates with state.balance. Hairspring attached to stud on balance cock. Need hairspring flat spiral. Create ribbon spiral geometry, add to balance group? In real hairspring inner end attached to balance, outer to stud fixed. If entire hairspring rotates with balance, outer end moves; not exact. Could animate deformation? Requirement "hairspring breathes (coils in and out) with balance." Need implement breathing. We can create hairspring geometry and update vertices each frame based on balance angle? Or simpler create spiral mesh as child of balance and scale/rotate? To show breathing, we can rebuild geometry? Need efficient. Could create custom hairspring mesh with base spiral and update positions by angle-dependent radial modulation. Since 5 beats/s, can update BufferGeometry each frame. Need attach outer end to stud? Could approximate.

Hairspring: thin flat spiral, blued. Use custom ribbon geometry with N turns, inner radius 0.5, outer 3.5, width 0.04, thickness 0.02. Need update to breathe: radial displacement proportional to sin? The balance angle θ; hairspring coils in/out. Could modulate radius by factor 1 + 0.03*sin(θ?) Actually breathing with balance: inner end rotates with balance; outer fixed. We can create geometry with vertices at parameter s, base angle = turns*2π*s + θ*(1-s) maybe inner rotates, outer fixed; radius = baseR + amplitude*sin(θ)*s? Need update each frame. For performance 300 segments. We can update positions. But requirement only rotate balance and hairspring? It says "hairspring breathes (coils in and out) with the balance." We can implement a shader? Simpler update geometry each frame using current balance angle. Need store base data. Use BufferGeometry with position attribute and update. We can create hairspring mesh with custom geometry and update function. Need normals? Use MeshStandardMaterial side double; compute normals each update? Could skip normals? Need lighting. Use MeshPhysicalMaterial with flat? We can compute vertex normals each update maybe expensive but small. Or use `MeshBasicMaterial`? No. Could use `MeshStandardMaterial` and update normals every few frames? Fine 200 segments.

Alternatively use a `THREE.Line`? But needs mesh. Use ribbon. Update positions and computeVertexNormals. Good.

Need balance cock: bridge over balance with stud. Place above balance at y maybe 3.5. Shape extruded. Add stud as small cylinder at outer end of hairspring. Need label.

Need pallet fork: shape with two pallet jewels and fork. Place between escape and balance. Need animate rotation around its axis with state.pallet. Create group at pallet axis, add fork mesh (extruded shape) and two ruby pallet stones. Rotate group y = state.pallet. Need ensure fork interacts. Place pallet axis maybe midpoint between escape and balance? Let's compute. Escape at (4.4,7), balance at (10,3). Mid ~ (7.2,5). Pallet fork axis at (7.2,5). Distance to escape ~3.2, to balance ~3.2. Fork length ~4.5. Good. Need pallet stones near escape wheel. Place two small boxes at ends. Since fork rotates ±0.2 rad. Fine.

Need escape wheel 15 teeth, radius0.75, pinion 8 r0.4. Fourth at (0,7), escape at (4.4,7) distance4.4 = fourth radius4.0 + escape pinion0.4. Good. Escape wheel axis at (4.4,7). The escape wheel is small; pallet fork at (7.2,5) distance sqrt(2.8^2+(-2)^2)=3.44. Pallet stones can reach.

Need fourth wheel at (0,7) carries small seconds hand. But center at (0,0), fourth at (0,7). Good. Need seconds hand at fourth axis above. The fourth wheel rotates once/min. Add small seconds hand mesh at y maybe 3.0, length 3.5. It will rotate with state.second. Need label.

Need center wheel at (0,0), third at (2.628,3.652), fourth at (0,7), barrel at (-4.2,0), escape at (4.4,7). Check distances:
barrel-center 4.2 = 3.6+0.6.
center-third sqrt(2.628^2+3.652^2)=4.5 =4.0+0.5.
third-fourth sqrt((2.628)^2+(3.348)^2)=4.25 =3.75+0.5.
fourth-escape 4.4 =4.0+0.4.
Great.
Need all within plate. Balance at (10,3) radius5.2 outer 15.2, within 18.3. But balance might overlap fourth/escape? Balance center (10,3), radius5.2; fourth at (0,7) distance10.4, no. Escape at (4.4,7) distance7.2, balance radius5.2 + escape0.75=5.95, gap. Pallet at7.2,5. Good.

Crown at (20.5,0,0), stem along x. Plate radius 18.3; crown outside. Camera frame maybe width 45. Good.

Need main plate with perlage. Bridges: barrel bridge, train bridge, balance cock. Need shapes. Could create several extruded shapes with Geneva stripes. Need holes? We can make simple rounded shapes. Need not cover wheels too much. Place bridges above wheels y=2.5, with cutouts? For visibility, maybe bridges as narrow arms over pivots, not full plates. But requirement bridges. We can create:
- barrel_bridge: shape around barrel and ratchet, y=2.4, maybe a curved arm from center to barrel.
- train_bridge: shape covering third/fourth/escape pivots, y=2.2, with holes? Could be a long curved bridge.
- balance_cock: over balance, y=3.8.
- main_plate at y=0.
Need labels near main parts. Use DOM labels anchored to 3D positions, update each frame. Could create labels for main parts: barrel, center, third, fourth, escape, pallet, balance, crown, etc. Need maybe 10 labels. Use div with class. Update projection. Need hide if behind? fine.

Need screws: create screw geometry with slotted head. Use CylinderGeometry for head + slot as thin box dark? To be heat-blued, material blued. Add 8 screws at bridges. Each unique name screw_1... Need parts. Screw mesh could be group with head and slot? Requirement screws meshes unique. We can create each screw as Group named screw_i, containing cylinder and slot. But parts array includes group. At least 40 meshes overall. Fine. Or create head mesh named screw_i and slot child. Need unique non-empty names. We'll add group to parts and also maybe head? "parts array of Object3D each unique name" groups okay. But "at least 40 separate meshes" means scene has >40 meshes. We'll have many.

Need jewels 17 named jewel_1...jewel_17 at pivots. Need create ruby cylinders with gold chatons. Each jewel group? Requirement jewels named jewel_1... maybe each mesh named. We can create a ruby mesh named jewel_i, plus chaton mesh named chaton_i. Add both to parts. Need positions at pivots: barrel arbor, center, third, fourth, escape, pallet, balance, etc. 17 jewels. Place at various y levels. Use small cylinder radius 0.35 height0.15, ruby. Chaton torus/cylinder gold radius0.55. Need 17. We can distribute at wheel pivots top/bottom. For each train wheel two jewels? 5 wheels*2=10, balance 2, pallet 2, escape? Already. Need 17. We'll create list positions and y. Names jewel_1..17. Chatons maybe not counted? Add.

Need environment map. PMREM. Need dispose? not necessary.

Need procedural textures:
- `makeGenevaTexture(baseColor, stripeColor)` canvas 1024. Draw base gradient, diagonal stripes. Add fine lines. Return CanvasTexture. Set colorSpace = SRGBColorSpace, wrapS/T RepeatWrapping, repeat maybe (2,2), anisotropy.
- `makePerlageTexture`: canvas 1024, base rhodium/gold, draw overlapping circles with radial gradients and rings. Use deterministic pseudo random. Need no external.
- `makeEngravingTexture`: canvas 1024x256 transparent? Text "UNITAS 6497 17 JEWELS SWISS MADE". Use as map on a small plane on bridge? Could create a plane with CanvasTexture transparent, material MeshBasicMaterial? But engraving should be dark. Use canvas with transparent background and dark text; plane slightly above bridge. Or use texture as map on bridge? Simpler add a small plane mesh with transparent texture at y top of barrel bridge, rotated horizontal. Need label. Use MeshBasicMaterial({map, transparent:true, depthWrite:false}) maybe. It will not be affected by light but okay. Could use MeshStandardMaterial with map and transparent, metalness? Text dark. Need no external font; canvas uses sans-serif. Good.

Need "polished bevels (chamfered edges) on bridges" ExtrudeGeometry bevel. Good.

Need "gilded or rhodium-plated plates" use brass/gold plate with perlage. Maybe main plate rhodium with perlage, bridges gilded. 6497 often rhodium. We'll use warm brass/gold bridges, rhodium plate? "gilded or rhodium-plated plates" either. Use main plate rhodium with perlage, bridges gilded with Geneva. Good.

Need "steel wheels and pinions with polished look". Use steel material.

Need "golden chatons around ruby jewels". Add.

Need "translucent red jewels (transmission or clearcoat)". Use physical transmission. Note transmission requires `transparent`? Set transmission 0.7, thickness 0.4, roughness 0.1, ior 1.76, color 0x9b1028, metalness 0, clearcoat 1. Might be black without env? env map. Fine.

Need "engraved text on bridge". Add.

Need "crown, stem, setting lever, click, ratchet wheel". Need create.

Need "mainspring_barrel, mainspring, arbor". Barrel group maybe includes gear ring and mainspring. Need parts unique. We'll create barrel wheel mesh named mainspring_barrel (gear with 72 teeth, maybe spokes). Add mainspring mesh named mainspring, arbor mesh named arbor. Add barrel_pinion? No.

Need "center_wheel, third_wheel, fourth_wheel, escape_wheel, their pinions". Create each wheel mesh and pinion mesh names e.g. center_wheel, center_pinion, third_wheel, third_pinion, fourth_wheel, fourth_pinion, escape_wheel, escape_pinion. Add to parts. Need userData on wheel mesh? "Each train wheel stores its data in userData". Set on wheel mesh and maybe group. We'll set on wheel mesh. Also maybe on group. For barrel, center, third, fourth, escape. Pinion userData maybe leaves? Not required. Could set.

Need create gear geometry with spokes. For pinion, no spokes, small. For escape wheel, special club teeth? Requirement 15-tooth escape wheel. Use gear with 15 teeth, maybe pointed. We can create custom escape wheel geometry with 15 pointed teeth. But "real toothed gears (extruded THREE.Shape with teeth)" for wheels. Escape wheel can use gear shape with 15 teeth. Fine.

Need wheel groups and positions. For each train:
- barrel at (-4.2, 0), y maybe 0.6. Wheel thickness 0.35. Pinion? none.
- center at (0,0), y 0.8? Need vertical stacking to avoid collisions. All wheel axes vertical. In real wheels at different heights. We can set:
  main plate top y=0.0? Let's define plate from y=-1.2 to 0.0. Wheels above plate:
  barrel center y=0.6 (thickness0.5)
  center wheel y=1.0
  third y=1.4
  fourth y=1.8
  escape y=2.2
But if axes distance small, wheels at different heights can overlap vertically? They mesh in same plane ideally. In real, wheel and pinion mesh at different heights: wheel of one at height of pinion of next. Need align. For visual, if all at different y, teeth won't mesh. Requirement distance in x-z equals sum radii, but if y differs, not physically meshing. Should place meshing wheel and pinion at same y. Need design vertical levels: Each wheel drives next pinion; the wheel and next pinion must be at same y. The next wheel is on same axis as its pinion but at different y. So:
- Barrel wheel at y=0.8, center pinion at y=0.8.
- Center wheel at y=1.2, third pinion at y=1.2.
- Third wheel at y=1.6, fourth pinion at y=1.6.
- Fourth wheel at y=2.0, escape pinion at y=2.0.
- Escape wheel at y=2.4, pallet fork at y=2.4.
This is a staircase. But then center wheel (y=1.2) and barrel (y=0.8) mesh via center pinion at y=0.8. Good. Center wheel at y=1.2 drives third pinion at y=1.2. Third wheel at y=1.6 drives fourth pinion at y=1.6. Fourth wheel y=2.0 drives escape pinion y=2.0. Escape wheel y=2.4. This is realistic. Need pinion of each axis at appropriate y. For center axis, pinion at y=0.8, wheel at y=1.2. Third pinion y=1.2, wheel y=1.6. Fourth pinion y=1.6, wheel y=2.0. Escape pinion y=2.0, wheel y=2.4. Great. Need wheel groups? If group at axis with rotation, children at different y. We can create axis group at (x,0,z), add wheel mesh at y=wheelY, pinion mesh at y=pinionY. Group rotation y. Good. But userData on wheel mesh. The group's position x,z. For explode, move group? Need parts individually moved. If group contains wheel and pinion, explode moves both together. But requirement each part moved away along own direction. Could treat axis group as part? But parts array should include meshes. If we move group, children move. Need explode each part individually? We can store base positions for each mesh and apply explode offsets. For wheel/pinion same axis but different heights, explode could separate them vertically? "every part moved away from centre, along its own direction". We can apply to each mesh individually. But if wheel and pinion are children of rotating group, their local positions can be offset for explode. Need rotation still. We can store base local positions and explode offsets. For each mesh, set position = base + explodeDir * f * distance. For groups, maybe. Simpler: create each mesh directly in scene with position (x, y, z), and rotate around its own axis? For wheel rotation around y, if mesh geometry centered at origin, set mesh.position = axis + explode offset, mesh.rotation.y = angle. Pinion similarly. Then no group needed. But for wheel and pinion on same axis, both rotate same angle. We can set each mesh rotation.y = angle + phase. This is straightforward. Need for hands etc. Use meshes directly. For parts with multiple submeshes (screw), group. For explode, move group.

Thus create wheel mesh at world position (x, wheelY, z). Pinion mesh at (x, pinionY, z). Set rotation.y each frame. Add to scene and parts. For explode, each mesh has basePosition and explodeDir. Apply position = base + dir * f * dist. Need if mesh rotates, position unaffected. Good.

For barrel mainspring and arbor: barrel wheel mesh at y=0.8, mainspring mesh at y=0.85 maybe inside, arbor at y=1.0. If barrel rotates, mainspring should rotate? We can set mainspring rotation.y = barrel angle maybe, but its geometry centered at barrel axis. It will rotate. Arbor static. Good. Need mainspring mesh position at barrel axis. Add to parts. For explode, move separately.

Need labels anchored to parts. Use positions from base plus explode offset? Update label positions each frame based on object's world position. For wheel meshes, label at object position + y offset. For groups, getWorldPosition. Need label for main parts. Could create label entries with object and offset. Update.

Need `window.__watch` object with reset, step, state, paused, explode. Need expose parts. Need initial assembled and running. Need E key and button animate explode. Need button DOM. Since no other HTML, create button. Need keydown listener. `explode(f)` applies at once; E/button animate between assembled/exploded. Need maintain targetExplode and currentExplode? Requirement: explode(f) applies view at once (only E and button animate). So `explode(f)` sets currentExplode=f and applies immediately. E/button animate: set target 0/1 and in render loop lerp currentExplode toward target using delta. But if user calls explode(f), set target=f too? Probably. Need if E pressed toggles target. Button toggles. `explode(f)` sets current and target to f, apply. Render loop if not paused still animates explode? It says render loop calls step when not paused. E/button animate. Should animate regardless paused? likely yes. Use delta. Need clamp.

Need reset(): t=0 and every angle 0. Since state computed from t, set t=0. Also set current? "every angle to 0" state at t=0 gives balance 0, pallet 0.2 (k=0 even -> 0.2), escape0, etc. But "every angle to 0" maybe pallet should 0? Formula pallet(0)=0.2. They explicitly state state formula. reset sets t=0; state returns pallet 0.2. "every angle to 0" conflicts. Maybe they mean simulated angles computed; at t=0 pallet is 0.2 per formula. We should follow formula. Could set t=0. Maybe also set mesh rotations immediately. Fine.

Need step(dt): t += dt. For any dt including large. State uses floor(5*t), exact. Floating precision. Need if dt negative? not specified. Could allow. Use `t += dt`. Need maybe clamp? no.

Need state exact formulas:
const k = Math.floor(5*t);
const tau = k/5;
balance = 1.2*Math.PI*Math.sin(2*Math.PI*2.5*t);
pallet = 0.2 * (k % 2 === 0 ? 1 : -1); // for negative k, modulo? Use ((k%2)+2)%2. But t likely >=0. Use k even check `k % 2 === 0`.
escape = -k * 2*Math.PI/30;
fourth = 2*Math.PI*tau/60;
third = -fourth * fourthPinion / thirdTeeth; // fourth.pinion / third.teeth. Need data.
center = 2*Math.PI*tau/3600;
barrel = -center * centerPinion / barrelTeeth;
second=fourth; minute=center; hour=minute/12.
Return angles not wrapped. Need data accessible. Use constants.
Potential issue: fourth formula uses tau, so at t between beats, fourth constant. Good.
Balance uses t continuous, passes 0 at beats? sin(2π2.5t) zero at t=k/5? 2.5*k/5 = k/2, sin(π k)=0. yes.
Pallet flips at each beat. At t=0 k=0 even +0.2. At t just after 0.2, k=1 -> -0.2. Good.

Need render loop:
const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
 const dt = Math.min(clock.getDelta(), 1/30); // requirement calls step(min(delta,1/30)) when not paused. Use raw delta? `const delta = clock.getDelta(); if(!paused) step(Math.min(delta,1/30));`
 // animate explode: current += (target-current)*min(1, delta*6) maybe. But if paused, still.
 // apply state to meshes
 // update hairspring
 // labels
 // controls.update
 // renderer.render
 // if first frame __ready=true
});
Need first frame after render set ready. Use let firstFrame=true.

Need camera controls. OrbitControls import. `controls.target.set(0,0,2); controls.enableDamping=true; controls.dampingFactor=0.08; controls.minDistance=12; maxDistance=90; maxPolarAngle=Math.PI*0.49?` Camera above; allow orbit. Maybe maxPolarAngle = Math.PI*0.48 to stay above. minPolarAngle 0.1. Enable pan? yes. Need update.

Need renderer resize. On resize camera.aspect, update projection, renderer.setSize. Also composer if any none.

Need environment:
const pmrem = new THREE.PMREMGenerator(renderer);
const envScene = new RoomEnvironment();
const envRT = pmrem.fromScene(envScene, 0.04);
scene.environment = envRT.texture;
Maybe `RoomEnvironment` constructor may require renderer? Let's verify. In three r160 examples: `const environment = new RoomEnvironment(); const pmremGenerator = new THREE.PMREMGenerator(renderer); scene.environment = pmremGenerator.fromScene(environment).texture;` Yes.

Need background dark. Could add large circular ground? Movement floating? Studio macro. Maybe add a dark plane below with shadow? But no external. Add a large circle/plane at y=-1.5 with MeshStandardMaterial dark, receiveShadow. But scene background dark. Could add a subtle ground plane to catch shadow. However camera above, plate casts shadow. Add plane 100x100 at y=-1.4, material color 0x050505 roughness 0.8 metalness0.1. It might fill background. Fine. But labels. Could use scene.background = new Color(0x050505). Add fog? no.

Need shadows: DirectionalLight castShadow, mapSize 2048, camera bounds -25..25, near1 far80. All meshes cast/receive. For small parts, shadow map may be heavy but okay. Need set `mesh.castShadow = true; mesh.receiveShadow = true` in helper.

Need geometry helpers:
- `roundedRectShape(w,h,r)` maybe for bridges.
- `makeBridgeShape(points?)` Could use Shape with moveTo/lineTo/quadraticCurveTo. Need shapes for bridges. Simpler use rounded rectangle or capsule shapes. For barrel bridge: a curved arm from (-10,-4) to (-4,0) etc. Could create shape with bezier. Need holes? not necessary. We'll create a few rounded rectangles/capsules:
  - barrel_bridge: capsule from (-10,-5) to (-4,0) width 5? But covers barrel. Maybe a curved arm above barrel. Use shape with points around. Could create `capsuleShape(x1,z1,x2,z2,r)` returns Shape. Use for bridges. Extrude.
  - train_bridge: capsule from (0,0) to (4.4,7) width 2? But would cover wheels. Maybe a curved bridge with cutouts. Use capsule from (-1,-1) to (4.4,7) width 2.2, plus another arm to third. Hmm.
  - balance_cock: capsule from (7,0) to (10,3) width 2.5, with a circular boss at balance center. Add stud.
Need bridges not obscure too much. Place at y=3.0 above wheels. Camera sees top; bridges may cover wheels. Use narrow arms. Good.

Need create `capsuleShape(x1,z1,x2,z2,r)`:
const dx=x2-x1, dz=z2-z1; len=hypot; angle=atan2(dz,dx); shape moveTo(x1+cos(angle+π/2)*r, z1+sin(...)*r) etc. Use absarc? Simpler use rounded rectangle oriented? Could create shape with two arcs. Implement:
const a = Math.atan2(dz,dx);
const nx = -Math.sin(a)*r, nz=Math.cos(a)*r;
shape.moveTo(x1+nx, z1+nz);
shape.lineTo(x2+nx,z2+nz);
shape.absarc(x2,z2,r,a+Math.PI/2,a-Math.PI/2,true?) Need orientation. Might be tricky. Could use `THREE.Shape` with points sampled around capsule: for i 0..N around two semicircles. Simpler generate polygon points:
for i=0..N: angle = a+π/2 + i*π/N around end2? Hmm.
Capsule outline: start at p1 + normal*r, line to p2 + normal*r, arc around p2 from angle a+π/2 to a-π/2 (clockwise?); line to p1 - normal*r; arc around p1 from a-π/2 to a+π/2. Use shape.absarc. Need orientation. Could use `shape.absarc(x2,z2,r,a+Math.PI/2,a-Math.PI/2,true)`? In Three Path.absarc(aX,aY,aRadius,aStartAngle,aEndAngle,aClockwise). If clockwise true, goes decreasing. From a+π/2 to a-π/2 clockwise? That's decreasing by π, yes. Then line to p1 - normal. Then absarc p1 from a-π/2 to a+π/2 clockwise? decreasing from -π/2 to +π/2 would go long way; need false? Let's not risk. Use polygon sampling:
const pts=[];
const N=16;
for i=0..N: ang = a + Math.PI/2 + (i/N)*Math.PI; // from +normal around end2 to -normal? At i=0 p2+normal; at i=N angle a+3π/2 = a-π/2 -> p2-normal. This goes counterclockwise? fine.
pts.push(p2 + r*(cos,sin)).
for i=0..N: ang = a - Math.PI/2 + (i/N)*Math.PI; // from p1-normal to p1+normal around p1.
pts.push(p1 + ...).
Then shape moveTo pts[0], lineTo. This creates capsule. Good. Use shape from points.

Need `roundedRectShape` maybe not.

Need gear geometry with holes. Implement:
function createGearGeometry(teeth:number, module:number, thickness:number, options:{spokes?:number; hubRadius?:number; rimWidth?:number; holeRadius?:number; toothHeight?:number; bevel?:boolean}={}): THREE.ExtrudeGeometry
- pitchR = module*teeth/2
- addendum = module*0.9? Use module.
- dedendum = module*1.25
- rTip = pitchR + module*0.9
- rRoot = Math.max(0.1, pitchR - module*1.1)
- shape = new THREE.Shape()
- for i 0..teeth-1:
  const a0 = i*step;
  // root before tooth
  const aRootStart = a0 - step*0.30;
  const aTipStart = a0 - step*0.16;
  const aTipEnd = a0 + step*0.16;
  const aRootEnd = a0 + step*0.30;
  if i==0 moveTo(rRoot*cos(aRootStart), rRoot*sin(...)) else lineTo...
  lineTo tip start, tip end, root end.
- closePath.
- holes:
  central hole radius maybe 0.18? For wheel with spokes, central hole radius = max(0.15, pitchR*0.12). But pinion has central hole maybe 0.08.
  For spokes: if pitchR > 1.2 and spokes>0:
    hubR = Math.max(centralHole+0.15, pitchR*0.28)
    rimInner = rRoot - rimWidth (e.g. 0.35)
    for s in 0..spokes-1:
      sector between spokes: angle start = s*2π/spokes + gapAngle/2? Need holes between spokes. Let's define spokes at angles s*2π/spokes. Hole sector centered between spokes, from a0+gap to a1-gap. Use outer radius rimInner, inner hubR. Create path:
        const a0 = (s+0.5)*2π/spokes - sectorHalf; a1 = ... + sectorHalf;
        path.moveTo(hubR*cos(a0), hubR*sin(a0));
        path.lineTo(rimInner*cos(a0), ...);
        path.absarc(0,0,rimInner,a0,a1,false);
        path.lineTo(hubR*cos(a1),...);
        path.absarc(0,0,hubR,a1,a0,true);
      Need path orientation. Holes should be opposite outer. Three handles? ShapeUtils triangulation may handle. Use `THREE.Path`. For absarc, false = counterclockwise. Outer arc from a0 to a1 CCW. Inner arc from a1 to a0 clockwise true. Good. This creates hole.
    central hole path absarc(0,0,holeR,0,2π,true?) For hole, use `new THREE.Path(); path.absarc(0,0,holeR,0,Math.PI*2,true);` maybe. Shape holes orientation not critical? Use true.
- Extrude settings: depth thickness, bevelEnabled true, bevelSegments 2, steps1, bevelSize module*0.15? For small pinion bevel maybe 0.02. bevelThickness 0.02. curveSegments 24.
- geometry.rotateX(Math.PI/2); // shape XY -> x-z, extrude along y? After rotate, depth along -y. Need center vertically? Extrude from z=0 to depth. After rotateX(π/2), z->? rotation X: y' = y cos - z sin = -z; z'= y sin + z cos = y. So original z (0..depth) -> y' = -z (0..-depth). So geometry extends downward from y=0 to -depth. We want centered? Could translate y by depth/2? If mesh position y is center, geometry should be centered. Do `geometry.translate(0, depth/2, 0)` after rotate? Original after rotate y from 0 to -depth; translate +depth/2 -> -depth/2..depth/2. Good. But top at +depth/2. Fine.
- Need normals. computeVertexNormals? Extrude does. After rotate okay.
- UVs for top map? For steel no map. For bridges use separate.

For pinion: createGearGeometry(leaves, module, thickness, {spokes:0, hubRadius:..., holeRadius:...}). Pinion radius = module*leaves/2. Need separate small toothed part. Use same module as mesh. Good.

Need escape wheel maybe custom with 15 teeth. Use gear geometry with spokes 3? radius0.75, spokes maybe 0? It is small; use 3 crossings? Could use spokes 3 with tiny. Fine.

Need barrel: gear with 72 teeth radius3.6, spokes 6, hub. Add mainspring inside. Barrel wheel at y=0.8. Mainspring at y=0.85 inside. But gear with spokes and central hole; mainspring visible through. Good.

Need create wheel mesh helper:
function addWheel(name, teeth, pinionLeaves, module, x,z, wheelY, pinionY, spokes, material, pinionMaterial?) returns {wheel,pinion,data}
- data radius = module*teeth/2, pinionRadius=module*pinionLeaves/2.
- wheel geometry createGearGeometry(teeth,module,thickness,{spokes,...})
- mesh = new Mesh(geom, steelMat); name; position.set(x,wheelY,z); cast/receive; scene.add; parts.push; userData = data; userData.basePosition = new Vector3(x,wheelY,z); userData.explodeDir = new Vector3(x,0,z).normalize? Need if x,z zero (center) direction zero. For center, use (0,1,0)? "moved away from centre along own direction". For center at origin, direction maybe up. We'll assign explodeDir based on position; if length<0.1 use (0,1,0). For wheels, direction radial outward plus maybe y. Need store.
- pinion mesh at (x,pinionY,z), geometry leaves, material steel; name `${name}_pinion`; userData maybe {leaves, radius}; add.
- For barrel no pinion? We can create optional.
Need wheel group? no.

But if wheel and pinion separate meshes at same x,z but different y, their rotations need same angle. We'll maintain arrays `trainParts` with wheel and pinion and angleKey. In render loop set rotations.

Need initial phase. We can set `mesh.rotation.y = phase` initially. But state at t=0 angles zero. Need phases. We can compute approximate phases to mesh. Let's implement a function to compute phase for each axis recursively. But since wheel and pinion separate, need wheel phase and pinion local offset. We can set both same group rotation? If wheel mesh rotation.y = angle + wheelPhase; pinion mesh rotation.y = angle + pinionPhase. They can differ. Need for each mesh.

Let's derive phases properly for visual. We'll define axes:
barrel B at pB, center C at pC, third T, fourth F, escape E.
Each axis has wheel with N_i and pinion with n_i. For barrel no pinion. The mesh phase for wheel i = φW_i, pinion i = φP_i. State angle θ_i (same for wheel/pinion). World tooth center angle for wheel = local 0 - (θ_i+φW_i) = -θ_i - φW_i. For pinion = -θ_i - φP_i.

Mesh between wheel i and pinion j (i drives j): contact direction α from i to j. Need at t=0 (θ=0):
Wheel i tooth center at α: -φW_i + 2πk/N_i = α.
Pinion j gap center at α+π: -φP_j + π/n_j + 2πl/n_j = α+π.
We can choose φW_i and φP_j. For chain, choose φW_barrel = 0 maybe. Then solve φP_center from barrel-center. But center wheel phase φW_center is independent? Center wheel and center pinion are on same axis but can have relative offset. We can set φW_center = φP_center + offset? Actually wheel and pinion rotate together but can be assembled with relative phase. So φW_center can be chosen to satisfy center->third, while φP_center satisfies barrel->center. Thus no conflict. Great. So for each mesh, we can choose the driven pinion phase to satisfy, and the driving wheel phase is already chosen from previous mesh? Wait center wheel phase must satisfy barrel? No, barrel wheel drives center pinion, not center wheel. Center wheel is not involved. So center wheel phase can be chosen independently to mesh with third pinion. Third pinion phase can be chosen to mesh with center wheel. Third wheel phase independent to mesh with fourth pinion. Thus each wheel's phase can be chosen to mesh with next pinion, and each pinion's phase chosen to mesh with previous wheel. There is no constraint between wheel and pinion on same axis because they can be assembled at any relative angle. In reality they are fixed but can choose. So we can set:
- For each mesh i->j, choose φW_i such that wheel i tooth at α. Then choose φP_j such that pinion j gap at α+π. But φW_i might be used for previous mesh? Wheel i is driven by previous pinion, not driving? Wait wheel i (e.g., center wheel) is not driven by barrel; center pinion is driven. Center wheel drives third pinion. So wheel i only meshes with next pinion. Thus its phase can be chosen for next mesh. Pinion i only meshes with previous wheel. Thus independent. Great. So for each axis i with next j, set wheel phase φW_i = -α + 2πk/N_i (choose k=0). Set pinion phase φP_j = -(α+π)+π/n_j + 2πl/n_j (choose l=0). This yields exact tooth-gap at t=0. But note for pinion j, it may be driven by wheel i; yes. For barrel no next? Barrel wheel drives center pinion, so set barrel wheel phase for barrel->center. Center pinion phase for barrel->center. Center wheel phase for center->third. Third pinion phase for center->third. Etc. Perfect. Need for escape wheel no next; its phase can be arbitrary (maybe align with pallet). Set 0. For barrel arbor? fine.

But our state angles all zero at t=0. At later t, ratios ensure meshing? For external gears, if θ_j = - (N_i/n_j) θ_i + const, then tooth/gap relation maintained. Our state: center θ_C positive, third θ_T = -fourth * n_F/N_T. But center drives third: relation should θ_T = - (N_C/n_T) θ_C + const. Does our state satisfy? Let's check with numbers: N_C=80, n_T=10 ratio8. θ_C=2π tau/3600. θ_T = -fourth * n_F/N_T = -(2π tau/60)*(10/75)= -2π tau *10/(4500)= -2π tau/450. θ_C*8 = 16π tau/3600 = 2π tau/225? Wait compute: θ_C = 2π tau/3600. *8 = 16π tau/3600 = 2π tau/225 ≈0.0279 tau. θ_T = -2π tau/450 ≈ -0.01396 tau. Not equal. Hmm! The given formulas for third and fourth may not satisfy center-third ratio? Let's check requirement: state formulas explicitly:
fourth = 2π tau/60
third = -fourth * fourth.pinion / third.teeth
center = 2π tau/3600
barrel = -center * center.pinion / barrel.teeth
They did not define third relative to center! They define third from fourth. But center and third are meshed; for consistency, center/third ratio must match. Given example: center 80/pinion12, third75/pinion10, fourth80/pinion10. Center->third ratio should center wheel 80 / third pinion10 =8. So third angle should -center*80/10 = -8 center. But formula gives third = -fourth*10/75. Fourth = center *? From center->third->fourth: fourth = -third * third.teeth/fourth.pinion? Actually third wheel 75 drives fourth pinion10, so fourth = -third *75/10 = -7.5 third. Thus third = -fourth/7.5 = -fourth*10/75. Center =? center drives third pinion10: third = -center*80/10 = -8 center. Then fourth = -third*75/10 = 60 center. Fourth formula 2π tau/60; center 2π tau/3600; fourth/center=60. Yes. Third from fourth = -fourth*10/75 = -(60 center)*10/75 = -8 center. Good. My numeric check: fourth = 2π tau/60. third = -fourth*10/75 = -2π tau*10/(60*75)= -2π tau/450. center=2π tau/3600. -8 center = -16π tau/3600 = -2π tau/225? Wait 16/3600=1/225, yes -2π tau/225. But third computed -2π tau/450. Factor 2 discrepancy. Let's recalc fourth/center: fourth = 2π tau/60. center = 2π tau/3600. Ratio = 3600/60 =60. Good. third = -fourth * fourth.pinion / third.teeth = -(2π tau/60)*(10/75)= -2π tau *10/(4500)= -2π tau/450. -8 center = -8*(2π tau/3600)= -16π tau/3600 = -2π tau/225. Not equal. But from ratio: third = -fourth * (fourth.pinion / third.teeth) = -fourth*(10/75). Since fourth = -third*(third.teeth/fourth.pinion) = -third*7.5 => third = -fourth/7.5 = -fourth*10/75. Correct. Center->third: third = -center*(center.teeth/third.pinion)= -center*80/10=-8 center. Then fourth = -third*(third.teeth/fourth.pinion)= -(-8 center)*7.5=60 center. Good. So third = -8 center. But formula third = -fourth*10/75 = -(60 center)*10/75 = -8 center. Wait 60*10/75 = 600/75=8. Yes! I arithmetic: 60*10=600, /75=8. But fourth = 2π tau/60; multiply 10/75 => 2π tau *10/(60*75)=2π tau*10/4500=2π tau/450. 8 center = 8*2π tau/3600 =16π tau/3600=2π tau/225. But 60*10/75 = 8, so fourth*10/75 = (2π tau/60)*(10/75) = 2π tau *10/(4500)=2π tau/450. 8 center = 8*(2π tau/3600)=16π tau/3600 = 2π tau/225. These differ by factor 2. Where is error? 60*10/75 = 600/75=8. But fourth = 2π tau/60. Multiply by 10/75 = (2π tau/60)*(10/75) = 2π tau *10/(60*75) = 2π tau *10/4500 = 2π tau/450. 8 center = 8*(2π tau/3600)=16π tau/3600 = 2π tau/225. But 8 center should equal fourth*10/75. Let's compute fourth*10/75 with fourth=60 center: 60 center *10/75 = 600/75 center =8 center. Algebra says equal. Numeric: center = 2π tau/3600. 60 center = 120π tau/3600 = 2π tau/60 yes. 60 center *10/75 = (2π tau/60)*(10/75). But 60 center = 2π tau/60. Multiply by 10/75 = 2π tau *10/(60*75)=2π tau*10/4500=2π tau/450. 8 center = 8*2π tau/3600 =16π tau/3600 = 2π tau/225. Wait 16/3600 = 1/225. 10/4500=1/450. But 60*10/75 = 8, so (2π tau/60)*(10/75) = 2π tau * (10)/(60*75) = 2π tau *10/4500. 8 center = 8*2π tau/3600 = 16π tau/3600 = 2π tau *16/3600 = 2π tau * (16/3600). 16/3600=0.004444; 10/4500=0.002222. Factor 2. But 60*10/75 = 8? 60*10=600; 600/75=8 yes. Then (2π tau/60)*(10/75) = 2π tau * (1/60)*(10/75) = 2π tau *10/(4500)=2π tau/450. 8 center = 8*(2π tau/3600)=16π tau/3600=2π tau/225. But 60 center = 60*(2π tau/3600)=120π tau/3600=2π tau/60. Then 60 center *10/75 = (2π tau/60)*(10/75). But 60 center = 2π tau/60. So 8 center =? 8 center = 8*(2π tau/3600)=16π tau/3600. But 60 center *10/75 = (60*10/75) center =8 center. So (2π tau/60)*(10/75) should equal 8 center. But 2π tau/60 = 60 center, yes. Multiply by 10/75 = 8 center. Numeric 8 center = 8*(2π tau/3600)=16π tau/3600. (2π tau/60)*(10/75)=2π tau *10/(4500)=2π tau/450. Are these equal? 16/3600 = 0.004444; 1/450=0.002222. Wait 16π/3600 = π/225. 2π/450=π/225. Ah! 2π tau/450 = π tau/225. 16π tau/3600 = π tau/225. Equal! I mistakenly wrote 2π/225. Yes equal. Good. So formulas consistent. Great.

Need phase calculations with contact direction. Our state ratios consistent. Good.

Need compute α for each mesh. For barrel->center: from barrel to center. pB(-4.2,0), pC(0,0): α=0 (positive x). Wheel barrel phase φW_B = -α + 2πk/N_B =0. Pinion center phase φP_C = -(α+π)+π/n_C + 2πl/n_C = -π + π/12. That is -11π/12. Mod 2π/12. Fine.
Center->third: pC(0,0) to pT(2.628,3.652): α=atan2(3.652,2.628)=0.947 rad. φW_C = -α. φP_T = -(α+π)+π/10.
Third->fourth: pT to pF(0,7): vector(-2.628,3.348), α=atan2(3.348,-2.628)=2.236 rad. φW_T=-α. φP_F=-(α+π)+π/10.
Fourth->escape: pF(0,7) to pE(4.4,7): α=0. φW_F=0. φP_E= -π+π/8.
Escape wheel phase arbitrary maybe align with pallet; set 0.
Need note wheel phase for center is -α (center->third), pinion center phase from barrel. They differ; okay.
Need barrel wheel phase 0, barrel rotates negative. Mainspring maybe same as barrel.
Need pinion rotations: center pinion phase -11π/12, third pinion etc. In render loop set pinion.rotation.y = state.center + phaseP_C. Wheel center = state.center + phaseW_C. Good.
Need escape wheel phase maybe 0. Pallet fork rotation state.pallet. Balance state.balance. Hairspring update.

Need gear teeth meshing at t=0. But wheel and pinion at different y? We set same y for mesh. Good.

Need vertical positions and pinion y:
barrel wheel y=0.8; center pinion y=0.8.
center wheel y=1.2; third pinion y=1.2.
third wheel y=1.6; fourth pinion y=1.6.
fourth wheel y=2.0; escape pinion y=2.0.
escape wheel y=2.4.
Balance wheel y=2.8? Balance large at y=2.8, hairspring y=3.0, cock y=3.6.
Pallet fork y=2.4 (same as escape wheel). Good.
Need main plate top y=0.0. Wheels above. Bridges at y=3.2. Balance cock y=3.8. Crown/stem y=1.0.

Need center wheel at y=1.2, but cannon pinion at y=2.6 above. Minute wheel y=2.4, hour wheel y=2.2. Hands y=3.0/3.2. Need avoid balance cock.

Need motion works positions:
center axis (0,0). Cannon pinion at (0,2.6,0) radius0.375, 15 teeth module0.05. Minute wheel axis at (1.5,0) y=2.4, wheel 45 teeth r1.125, pinion12 r0.3 at y=2.4? It meshes with cannon pinion at y=2.6? Need same y. Cannon pinion y=2.4, minute wheel y=2.4. But cannon pinion at center y=2.4. Minute wheel at (1.5,0) y=2.4. Distance1.5 =0.375+1.125. Good. Minute wheel pinion at same axis y=2.2? It drives hour wheel at center y=2.2. Hour wheel at center y=2.2 radius1.2. Distance1.5=0.3+1.2. Good. So minute wheel wheel at y=2.4, minute pinion at y=2.2. Hour wheel at center y=2.2. Cannon pinion y=2.4. Great. But center wheel at y=1.2, no conflict. Cannon pinion rotates with center? In real cannon pinion friction, but minute hand. We can set cannon rotation = state.minute? Actually cannon pinion drives minute wheel; minute wheel rotates opposite? State minute = center. Need hour = minute/12. We can set cannon pinion rotation = -state.minute? Need ratio. For visual, set cannon pinion angle = state.minute (or -). Minute wheel angle = -state.minute * cannonTeeth/minuteWheelTeeth? Then minute pinion same as minute wheel. Hour wheel angle = -minuteWheelAngle * minutePinion/hourTeeth? Need hour = minute/12. Let's compute with signs. Let cannon θc = state.minute. Minute wheel θm = -θc * c/M = -state.minute *15/45 = -state.minute/3. Minute pinion same θm. Hour wheel θh = -θm * p/H = -(-state.minute/3)*(12/48)= state.minute/12. Good. So hour = minute/12. Great. Set cannon rotation = state.minute + phase; minute wheel = -state.minute/3 + phase; hour wheel = state.minute/12 + phase. Need phases for motion works mesh. Could approximate. Need hour hand rotation = state.hour? Since hour wheel angle = state.hour. Minute hand = state.minute. Use negative for clockwise. Good.

Need minute wheel at (1.5,0) might overlap center wheel? y different. Fine. Hour wheel at center radius1.2 y=2.2, above center wheel. It may cover center. Fine.

Need hands:
- minute hand: long thin steel/blued? In 6497, hands maybe steel. Create shape extruded, length 8? Center at (0,0), y=3.2. Rotate with -state.minute. Need not cover too much. Use a tapered shape. Could create `makeHandShape(length,width)` in x-z plane, extrude thickness0.08. Add counterweight. Name minute_hand.
- hour hand: shorter length5.5, y=3.0, rotation -state.hour.
- second hand: at fourth axis (0,7), length3.2, y=3.0, rotation -state.second. Need small seconds subdial. Add a small ring/track? Could add a chapter ring? Not required. Maybe add small seconds subdial plate circle at y=2.9 around fourth? But hands. Could add `seconds_subdial` ring mesh. Not necessary but realism. Add a thin torus at (0,7) y=2.95 radius3.2? It might obscure. Maybe a ring with 60 marks? Too much. Could add a small circular brushed ring. Fine.

Need main plate with perlage. Cylinder radius18.3 height1.2 at y=-0.6. Top at y=0.0. Add a chapter ring? 6497 has no dial, movement. We can add a thin outer ring maybe. Not required. Need movement diameter. Add plate.

Need bridges:
- main plate top y=0.
- barrel bridge at y=3.0? But barrel wheel y=0.8, ratchet y=2.0. Bridge above. Shape capsule from (-12,-4) to (-4,0) width 3? It might cover barrel. Use y=2.8. Add Geneva texture.
- train bridge at y=2.8 from (-1,-2) to (4.4,7) width2? It covers third/fourth/escape. But escape wheel y=2.4, bridge above. Good. However center wheel at y=1.2, cannon at2.4; train bridge might cover. Use narrow.
- balance cock at y=3.8 from (7,0) to (10,3) width2.5, with circular boss at balance. Add stud.
Need bridges cast shadows. Add bevel.

Need ratchet wheel at barrel axis y=2.2, radius3.0, teeth 60? It sits above barrel. Click near. Crown/stem. Ratchet wheel rotates? Not in state. Keep static. Click static. Winding not simulated. Fine.

Need click: small lever shape near ratchet, with spring? Create box/capsule. Name click. Add screw.

Need setting lever: near stem at x=14,z=-2, y=1.2. Shape. Name setting_lever.

Need crown: cylinder with ridges. Use CylinderGeometry radius1.6 height2.0, rotateZ? Axis along x. Cylinder default y axis; rotateZ(π/2) to align x. Position (20.5,1.0,0). Add ridges maybe torus? Could use cylinder with 24 radial segments and a torus? Simpler cylinder plus small boxes around? Need unique crown mesh. Add `crown` mesh. Maybe add `crown_stem`? Stem cylinder along x from 18.3 to 14, radius0.35. Name stem. Add.

Need screws: create screw group with head cylinder radius0.45 height0.18, slot box 0.6x0.06x0.08 dark. Position on bridges. Names screw_1... Add to parts. Need heat-blued material. Add 8.

Need jewels: create ruby cylinder radius0.32 height0.12, gold chaton cylinder radius0.55 height0.08 with hole? Could use torus? Use cylinder gold plus ruby on top. Name jewel_i for ruby, chaton_i for gold. Add to parts. Need 17 positions. Let's list:
1 barrel arbor top (barrel x,y=2.4,z)
2 center top (0,2.8,0)
3 center bottom (0,0.2,0) maybe under plate? y=-0.2
4 third top (2.628,2.8,3.652)
5 third bottom (2.628,0.2,3.652)
6 fourth top (0,3.0,7)
7 fourth bottom (0,0.2,7)
8 escape top (4.4,3.0,7)
9 escape bottom (4.4,0.2,7)
10 pallet top (7.2,3.0,5)
11 pallet bottom (7.2,0.2,5)
12 balance top (10,4.2,3)
13 balance bottom (10,0.2,3)
14 minute wheel top (1.5,2.8,0)
15 hour wheel center? (0,2.6,0) maybe conflict. 
16 ratchet top (-4.2,2.6,0)
17 click pivot ( -1.5,2.4,2?) 
Need jewels at pivots. Good.

Need labels: create DOM label for main parts. Use object references. Need label positions. For wheel meshes, object position. For balance group? We'll use mesh. Need labels for barrel, center, third, fourth, escape, pallet, balance, crown, ratchet, mainspring? Maybe 10. Style. Update each frame:
const v = new THREE.Vector3(); object.getWorldPosition(v); v.y += offsetY; v.project(camera); if z>1 hide; left=(v.x*0.5+0.5)*innerWidth; top=(-v.y*0.5+0.5)*innerHeight; label.style.transform=`translate(-50%,-50%) translate(${left}px,${top}px)`; Need label container absolute. Use pointer-events none.

Need button: fixed bottom right, text "Explode (E)". Add event. Need maybe pause button? Not required. Could add pause button? Only E and button animate. Maybe add pause button? Not necessary. Could add instructions. But no other HTML? We can create. Fine.

Need animate explode:
let explodeCurrent=0, explodeTarget=0;
function applyExplode(f) { for each part with userData.basePosition and explodeDir: position.copy(base).addScaledVector(dir, f*distance); } But some parts are groups with children. Need store on group too. For groups, base position. For meshes. We'll create helper `registerPart(obj, explodeDir?, distance?)` sets userData.basePosition = obj.position.clone(); if no dir compute from base x,z; if length small use (0,1,0); distance maybe 6-12. For parts at center, direction up. For labels, object world position updates.
Need not move lights/camera. Parts array includes all registered. Some meshes like plate should maybe not explode? Requirement every part moved away from centre. Main plate maybe stays? "every part moved away from centre" could include plate? But plate is base; exploding plate maybe weird. We can move plate down? If every part, plate could move down. But then assembled. We'll register plate with direction (0,-1,0) distance 4? But "away from centre" plate at center; down. Fine. But if plate moves, other parts base positions relative? They all move independently. Good.
Need for parts with position at origin (center wheel), direction up. For center wheel at (0,1.2,0), radial length zero -> up. Good.
Need if part is child of group? We'll mostly add meshes directly. For screw group, register group. For hands, mesh. For labels, object. For hairspring mesh, update geometry and position. If explode moves hairspring, its geometry local. Fine.
Need applyExplode sets positions for all parts. But some parts like hands need rotation; position set. Good.
Need for mainspring inside barrel, explode direction maybe radial. Fine.
Need if object has basePosition stored. For groups with children, position. Good.

Need E key and button animate:
function toggleExplode(){ explodeTarget = explodeTarget > 0.5 ? 0 : 1; }
window.addEventListener('keydown', e=>{ if(e.key==='e'||e.key==='E'){ toggleExplode(); }});
button.addEventListener('click', toggleExplode);
In loop: if (Math.abs(explodeTarget-explodeCurrent)>0.001) { const speed = 3.5; explodeCurrent += Math.sign(explodeTarget-explodeCurrent)*Math.min(Math.abs(...), delta*speed); applyExplode(explodeCurrent); } But requirement `explode(f)` applies at once only E/button animate. If user calls explode, set current/target. In loop, if target differs due to animation. Good.
Need when paused, still animate explode? yes.

Need update rotations:
const s = state();
wheelMeshes: barrel.rotation.y = s.barrel + phaseW_B; center wheel = s.center + phaseW_C; etc.
Pinions: center pinion = s.center + phaseP_C; third pinion = s.third + phaseP_T; fourth pinion = s.fourth + phaseP_F; escape pinion = s.escape + phaseP_E.
But note state.third is negative, etc. Good.
Pallet fork group rotation.y = s.pallet.
Balance wheel group/mesh rotation.y = s.balance. Hairspring update with s.balance.
Hands: minuteHand.rotation.y = -s.minute + phase? hourHand = -s.hour; secondHand = -s.second. Need if hands are meshes with geometry centered? We'll create geometry extending along +x, position at axis. Rotation around y at mesh origin. Good.
Cannon pinion rotation = s.minute + phase; minute wheel = -s.minute/3 + phase; hour wheel = s.hour + phase. Need hour wheel mesh at center. Good.
Ratchet static.
Need maybe barrel mainspring rotation = s.barrel. Arbor static.

Need state function uses constants. Need `train` data accessible. Define:
const MODULE = 0.1;
const TRAIN = {
 barrel: {teeth:72, pinion:0, radius:3.6, pinionRadius:0},
 center:{teeth:80,pinion:12,radius:4.0,pinionRadius:0.6},
 third:{teeth:75,pinion:10,radius:3.75,pinionRadius:0.5},
 fourth:{teeth:80,pinion:10,radius:4.0,pinionRadius:0.5},
 escape:{teeth:15,pinion:8,radius:0.75,pinionRadius:0.4}
};
Need barrel data pinion maybe 12? Hmm. Could set pinion: 12, pinionRadius:0.6 but no pinion mesh. But user data says pinion leaves of its own pinion; barrel has none. I'd set 0. But maybe tests check `barrel.userData.pinion`? Not sure. Could add a `barrel_pinion` mesh? But not physically. Alternatively set barrel pinion=12 and add a small pinion at barrel axis below? It would be extra. But requirement "their pinions" not barrel. I think 0 acceptable. But "Each train wheel stores its data ... { teeth, pinion, radius, pinionRadius } (teeth of the wheel, leaves of its own pinion...)" For barrel, own pinion doesn't exist; maybe they still expect a number. Could set pinion=12, pinionRadius=0.6 and create a barrel_pinion mesh? But then barrel has a pinion, weird but harmless. It could be a winding pinion? Hmm. Better to satisfy schema with positive. But ratio barrel.teeth/center.pinion uses barrel.teeth only. Extra barrel pinion not used. We can set barrel.pinion=12 and create a small pinion at barrel axis y=0.4? But not meshed. It might confuse. Alternatively set pinion=0 and pinionRadius=0. I lean 0 because physically correct. But "at least 40 meshes including ... their pinions" likely center/third/fourth/escape. Fine.

Need module per mesh. For train all 0.1. For motion works 0.05. For ratchet maybe 0.1.

Need gear geometry with `bevelEnabled` for tiny pinions may cause issues if bevel size > radius. Use bevelSize = Math.min(module*0.12, 0.03). For module0.1 ->0.012. Good. For pinion leaves8 radius0.4, okay. For escape radius0.75. For motion module0.05 ->0.006.

Need create gear with holes: For small pinion no holes except central. For wheel with spokes, holes. Need ensure hole path doesn't intersect teeth. Use rimInner = rRoot - Math.max(0.18, module*2.0). For radius4, rRoot3.89, rimInner3.5. hubR = max(holeR+0.25, pitchR*0.22=0.88). Holes between. Good.
For third radius3.75, etc.
For barrel radius3.6, spokes6, hubR1.0, rimInner3.2. Mainspring visible through holes? The holes are sectors; mainspring behind. Good.
For escape radius0.75, spokes 0? Use 3 tiny spokes maybe. rRoot0.64, rimInner0.45, hubR0.22. Holes tiny. Fine.

Need create `createSpiralGeometry` for mainspring and hairspring. Implement generic:
function createSpiralRibbonGeometry(innerR, outerR, turns, width, thickness, segments): {geometry, base: Float32Array?}
We need update hairspring. Could create BufferGeometry with positions for top/bottom? For a flat ribbon in x-z plane with thickness y. Build vertices for each segment i: center angle = turns*2π*t; r = inner + (outer-inner)*t. Two radial edges r±width/2. Four vertices per segment? top/bottom for each edge. Simpler create a ribbon as a flat strip with thickness by duplicating top/bottom. For each i, vertices:
inner edge top (r-w/2, +th/2), outer edge top (r+w/2,+th/2), inner bottom, outer bottom. Indices connect. Need normals. For hairspring update, we can update x,z for all vertices based on angle offset and radial modulation. Store base t and edge sign. Could create geometry with position attribute and userData arrays. For mainspring static, same.
Maybe simpler use `THREE.Shape` with spiral outline? But update harder.
Implement function `createSpiralRibbon(innerR, outerR, turns, width, thickness, segments)` returns BufferGeometry. For i=0..segments:
 t=i/segments; angle=turns*2π*t; r=innerR+(outerR-innerR)*t;
 for edge of [-1,1] (radial offset width/2*edge):
  x=cos(angle)*(r+off); z=sin(angle)*(r+off);
  vertices top y=+th/2, bottom y=-th/2.
Indices for each segment between i and i+1: for each edge? Need connect top surface between inner and outer edges: vertices order per i: [innerTop, outerTop, innerBottom, outerBottom] maybe. Let's define 4 vertices per i:
0 inner top (r-w/2, +th/2)
1 outer top (r+w/2, +th/2)
2 inner bottom (r-w/2, -th/2)
3 outer bottom (r+w/2, -th/2)
For each segment i to i+1:
top face: 0_i,1_i,1_j,0_j (two triangles)
bottom: 2_i,3_i,3_j,2_j (reverse)
inner side: 0_i,2_i,2_j,0_j
outer side:1_i,3_i,3_j,1_j
Need indices. Use BufferGeometry setIndex. computeVertexNormals. Material side DoubleSide maybe. Good.
For hairspring update, we can store base t and edge offset and angle. But geometry positions can be recomputed from arrays. We'll create function `updateSpiralRibbon(geometry, innerR, outerR, turns, width, thickness, segments, angleOffset, breathe)`:
for i: t; angle=turns*2π*t + angleOffset*(1-t) maybe inner rotates with balance, outer fixed. r = inner + (outer-inner)*t + breathe * Math.sin(angleOffset?) * Math.sin(Math.PI*t)? Need coils in/out. Let breathe = 0.06 * Math.sin(angleOffset*2?) maybe. Use `radial = breathe * Math.sin(Math.PI*t) * Math.sin(angleOffset*2.0)`? The hairspring should breathe with balance; angleOffset = balance angle. Use `r += 0.08 * Math.sin(angleOffset) * Math.sin(Math.PI*t)`. This makes coils in/out. Also angle offset inner rotates: `angle = baseAngle + angleOffset*(1-t)` so inner end rotates with balance, outer fixed. Good.
Need update positions and computeVertexNormals. For mainspring static no update. For hairspring, call each frame with s.balance. Need geometry attributes. Use `position.needsUpdate=true; geometry.computeVertexNormals();` Might be okay. Need bounding sphere? set geometry.boundingSphere = new Sphere(center, radius) maybe. Not necessary.
Need hairspring mesh position at balance axis, y=3.0. It rotates? We update geometry with angle offset, mesh rotation 0. Good. Outer end at angle turns*2π (fixed orientation) but stud at outer end. Need stud position at outer end. If outer end fixed at angle = turns*2π, position = (outerR*cos, outerR*sin). Place stud there on balance cock. Good. Hairspring inner end at angle 0 + balance? At t=0 inner angle0. Fine.

Need balance wheel group? We'll create balance wheel mesh (torus) at (10,2.8,3) with rotation y = s.balance. Add screws as children? If screws are separate meshes, they need rotate with balance. Could create a group `balance_wheel` containing torus and screws, register group, rotate group. But requirement parts unique names; group named balance_wheel, child screws named balance_screw_1 etc. At least 40 meshes. Good. But if group rotates, hairspring separate. Balance wheel group position at (10,2.8,3). Add torus mesh rotated X, plus rim? TorusGeometry(5.0,0.35,16,64) lies in XY; rotateX(π/2) to horizontal. Add 3 arms? Could add cylinders from center to rim? Balance wheel usually has 2/3 arms. Add 3 thin boxes/cylinders in x-z plane. Use BoxGeometry(length,0.15,0.25) positioned/rotated. Add screws around rim: small cylinders axis radial? Use CylinderGeometry(0.18,0.18,0.5) rotateX? Screws on rim, axis radial horizontal. Could add 8 small cylinders oriented radially. Need names. Group rotates. Good.
Need balance staff? Add cylinder at center y. Name balance_staff maybe. Add to parts. But group includes? Could add separate.

Need pallet fork group: create shape in x-z plane. Need fork shape with two arms and pallet stones. Use Shape points maybe. Simpler: central bar box + two arms boxes + fork horns. Use meshes in group. Group named pallet_fork. Add ruby pallet stones as children named pallet_jewel_1/2. Rotate group. Need group position at (7.2,2.4,5). The shape extends toward escape and balance. Need orientation. We can create a group with a central cylinder and two arms using BoxGeometry. But requirement pallet_fork mesh? Group okay. At least mesh. Could create an extruded shape for fork. Let's make shape:
- central hub circle? Use Shape with points: from (-0.2,-1.8) to (0.2,-1.8) etc. But orientation. Simpler group with boxes:
  - body: BoxGeometry(0.35,0.18,2.2) along z? 
  - arm1: BoxGeometry(0.25,0.18,1.6) rotated y ±0.5, positioned.
  - fork horns: two small boxes at end.
But group rotation. Add pallet stones at ends near escape. Need visible. Fine.
Need label.

Need escape wheel and pallet interaction: pallet fork at (7.2,5), escape at (4.4,7). Vector from pallet to escape (-2.8,2). The fork should point toward escape. Our group local orientation maybe. We can rotate group base? But group rotation.y = state.pallet. If geometry built along local -z? Need align. Could create group and set `baseRotationY` to angle toward escape, then rotation = base + state.pallet. But state.pallet is absolute? Requirement pallet(t) returns angle; "Rotate every ... fork ... with angles from state()". Could set group.rotation.y = s.pallet + baseRotation. That's still with angle. Fine. Need base orientation. Let's compute angle from pallet to escape: atan2(dz,dx)? Our local geometry along +x maybe. If fork points along local +x, base rotation y? World direction angle α; rotation y = -α (since local +x world angle = -rotation). So baseRot = -atan2(2,-2.8)? Actually vector from pallet (7.2,5) to escape (4.4,7): dx=-2.8,dz=2, α=2.52 rad. baseRot=-2.52. Then rotation = baseRot + s.pallet. But s.pallet flips ±0.2. Good. Need pallet stones at local +x end. Fine.
Balance at (10,3) from pallet vector (2.8,-2), opposite. Fork tail toward balance. Good.

Need balance cock and stud. Balance cock shape from (7,0) to (10,3). Add stud at hairspring outer end. Hairspring outer end angle = turns*2π. Choose turns=4.5? Outer angle = 9π = π mod 2π, so outer end at (-outerR,0) relative balance. That would be left of balance, not on cock? Need stud on balance cock. Choose turns=4.0 -> outer angle 8π=0, outer end at +x (right). Balance at (10,3), outerR3.2 -> stud at (13.2,3). Cock extends to (10,3), maybe stud at (13.2,3) outside. Could choose turns=3.5 -> outer angle7π=π, outer end left (6.8,3), near cock from (7,0) to (10,3). Good. Hairspring outer end at (6.8,3). Stud there. Balance cock can extend to (6.8,3). Let's set turns=3.5, outerR=3.2. Outer end at angle 7π = π -> (-3.2,0) relative balance -> (6.8,3). Good. Stud at (6.8,3.2,3). Balance cock shape from (6.5,1) to (10,3) width2.0. Good.
Need hairspring inner radius0.5, outer3.2, width0.035, thickness0.02, segments 240. Material blued. Add mesh at balance axis y=3.05. Update.
Need balance wheel radius5.0, outer 5.35, center (10,3), within plate radius sqrt(10^2+3^2)+5.35=15.8 <18.3. Good.

Need main plate perlage texture. Create CanvasTexture 1024. For top material map. Need cylinder top UV. Use `MeshPhysicalMaterial({map: perlageTex, color:0xffffff, metalness:0.9, roughness:0.35, clearcoat:0.2})`. But map colors. For rhodium, base #b9bcc0. Perlage circles lighter/darker. Good.
Need side material steel. Cylinder materials array. `new THREE.Mesh(geometry, [sideMat, topMat, bottomMat])`. CylinderGeometry groups: 0 side,1 top,2 bottom. Good. Name main_plate. Add to parts. Position y=-0.6. Cast/receive.

Need bridges with Geneva texture. Use `MeshPhysicalMaterial({map:genevaTex, color:0xffffff, metalness:1, roughness:0.25, clearcoat:0.4, clearcoatRoughness:0.2})`. But map on extrude top. Side material maybe polished bevel gold. Use material array [topMat, sideMat]? ExtrudeGeometry groups: material 0 front/back, 1 sides. After rotate, top/bottom both map. Fine. Add bevel. Need maybe texture repeat. For each bridge, same texture. Good.
Need engraved text plane. Create canvas 1024x256, clear, draw text dark brown/black with slight shadow. Use MeshBasicMaterial transparent. PlaneGeometry(8,2) rotateX(-π/2), position on barrel bridge top y=3.05, maybe at (-8,3.06,-2). But plane local XY; rotateX(-π/2) maps to x-z. Need text orientation. Fine. Name engraving. Add to parts? It's a mesh. Good.

Need labels. Use DOM. Need maybe label text. Add class. CSS via style. Since no external. We can set inline styles. Need create container. Use `document.body.appendChild(labelLayer)`. labelLayer.style.position='fixed'; inset 0; pointerEvents none; zIndex 10. Labels absolute. Button z-index 20. Canvas z-index 0.

Need renderer canvas style display block. body margin 0 overflow hidden background #050505. Set via JS.

Need window resize. Use `window.addEventListener('resize', onResize)`. On resize renderer.setSize, camera.aspect. Also label positions update next frame.

Need `__ready` after first frame. Use let firstFrame = true; in loop after render if firstFrame { (window as any).__ready = true; firstFrame=false; }.

Need expose `__scene`, `__camera`, `__renderer` after creation. Also `__watch`. Need maybe before loop. Good.

Need strict TS issues:
- `THREE.PMREMGenerator` etc types.
- `RoomEnvironment` import path. Need `three/addons/environments/RoomEnvironment.js` types? @types/three includes? The package `three` includes types? Modern three has types? Actually three package includes types? Since r150? It includes `types`? The addons types maybe in `@types/three`? In a TS project with `three` and `@types/three`, imports from 'three/addons/...' may resolve? @types/three has `examples/jsm` but path `three/addons` is mapped? Modern three package exports `./addons/*` to examples/jsm. TypeScript module resolution may need `moduleResolution: bundler` or node. The instruction explicitly says addons from 'three/addons/...'. We'll follow. If no types, tsc may error "Could not find declaration file". But likely environment has. Could avoid addons except OrbitControls/RoomEnvironment. Need RoomEnvironment. Could implement own environment scene to avoid import? But requirement e.g. RoomEnvironment. We can import. If types issue, could use `// @ts-ignore`? But strict zero errors; ts-ignore suppresses. But better not. We can use `import { OrbitControls } from 'three/addons/controls/OrbitControls.js';` and `import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';`. Should compile with @types/three? In @types/three, addons path maybe `three/examples/jsm/...` not `three/addons`. Actually three package's `exports` maps `./addons/*` to `./examples/jsm/*`. TypeScript with `moduleResolution: node` may not use exports? It might resolve `three/addons/controls/OrbitControls.js` to node_modules/three/addons? There is no addons folder, only examples/jsm. But package exports maps. With `moduleResolution: bundler` or node16, works. The prompt likely assumes. Could instead import from 'three/examples/jsm/controls/OrbitControls.js' but hard rule says addons from 'three/addons/...'. Must use addons. We'll do.

Need maybe `RoomEnvironment` constructor type. Use `new RoomEnvironment()`.

Need `renderer.outputColorSpace = THREE.SRGBColorSpace;` available.
Need `texture.colorSpace = THREE.SRGBColorSpace;`.
Need `MeshPhysicalMaterial` transmission with `transparent: true`? Set.
Need `THREE.MathUtils.damp`? Could use manual.
Need `Math.sign` etc.

Need labels update with camera. Need label object type. Define interface LabelEntry { el: HTMLDivElement; object: THREE.Object3D; offset: THREE.Vector3; }. Use `object.getWorldPosition(v)`. For mesh with geometry centered, position is axis. For group, position. Good. Add offset y.

Need parts array type `THREE.Object3D[]`. Each unique name. Need ensure no duplicate names. We'll use helper `register(obj, name, explodeDir?, distance?)` that sets name if empty, adds to scene? We can add separately. Need avoid duplicate. We'll manually unique.

Potential issue: `parts` includes groups and meshes; some child meshes also added? If group added to parts and child meshes also added to parts, names unique. At least 40. Fine. But explode applying to group and child both could double move. So only register top-level objects that are directly in scene. For groups, register group, not children. For wheel meshes direct. For screws groups direct. For balance group direct, not child screws. For pallet group direct. For hairspring direct. Good. Child meshes not in parts? Requirement parts array includes parts; child screws not necessary. But "at least 40 separate meshes" scene has. Parts array maybe >40 top-level. We'll have many.

Need create screw group and add to scene; register group. Child meshes not parts. Good.
Need create balance group and add; register group. Child meshes not parts. But requirement parts includes balance_wheel; group named. Fine.
Need create pallet group; register. Child pallet jewels not parts. Fine.
Need create hands meshes direct; register.
Need create motion works meshes direct; register.
Need create jewels direct; register each ruby and chaton? If chaton separate direct, yes. 17*2=34 parts. Good.
Need main plate direct. Bridges direct. Screws groups 8. Total >100.

Need unique names for all. Use helper `uniqueName`? We'll manually.

Need userData on train wheel meshes. For barrel wheel, center wheel, third, fourth, escape. Set `mesh.userData = { teeth, pinion, radius, pinionRadius }`. Also maybe group? no.
Need pinion meshes names. Add userData maybe `{ leaves, radius }`.

Need gear geometry material. For steel wheels, use steelMat. For pinions, polishedSteelMat maybe. For barrel, brass? Real barrel steel? Use steel. Ratchet steel. Bridges brass. Main plate rhodium.

Need create `steelMat`, `polishedSteelMat`, `brassMat`, `goldMat`, `bluedMat`, `rubyMat`, `darkMat`, `plateMat`, `bridgeMat`, `sideGoldMat`.
Need envMapIntensity. For MeshPhysicalMaterial, envMapIntensity property. Set.

Need shadows. Helper `prepMesh(mesh)` sets cast/receive. For transparent jewels maybe cast false? fine.

Need `createCylinder` helper? Could use.

Need text label near each main part. Use labels for:
- mainspring_barrel at barrel
- center_wheel
- third_wheel
- fourth_wheel
- escape_wheel
- pallet_fork
- balance_wheel
- crown
- ratchet_wheel
- main_plate maybe.
Maybe 10 labels. Good.

Need camera frames. `camera.position.set(0, 36, 30);` target (0,0,2). But crown at x20.5, movement radius18.3, width41. FOV 36 at distance47 vertical span30, width48 at aspect1.6. Fits. Good. If aspect narrow, width smaller. Could set camera fov 40. Use 38. Position (0,38,32), target (0,0,2). Distance50. vertical span 2*50*tan19=34.4, width55. Good. Macro close enough. Use fov 36? Let's use 38. Camera (0, 36, 30). Distance47.6, vertical span32.8, width52.5. Movement 37 plus crown 41. Good.

Need OrbitControls target (0,0,2). minDistance 15 max 90. maxPolarAngle Math.PI*0.48 (86°). minPolarAngle 0.05. enablePan true. Maybe screenSpacePanning false.

Need lighting positions relative. Key directional at (15,30,18), intensity 3.5, color 0xfff2e0. Fill at (-18,15,10) intensity1.5 color 0xbfd4ff. Rim at (0,10,-25) intensity4 color 0xffffff. Add ambient? HemisphereLight(0xffffff,0x111111,0.3). Environment provides. Need shadows key only. Set shadow camera left/right ±25, top/bottom ±25, near1 far80, bias -0.0005, normalBias 0.02. mapSize 2048. `key.shadow.radius = 4` for PCFSoft? radius works with PCF? okay.

Need ground plane receive shadow. PlaneGeometry(120,120) rotateX(-π/2), y=-1.35, material dark. It might be visible as background. Good.

Need maybe add circular base under movement? Not necessary.

Need `renderer.setAnimationLoop` callback. Need clock delta. `const delta = Math.min(clock.getDelta(), 1/30);` But requirement render loop calls step(min(delta,1/30)) when not paused. If we clamp delta before step, okay. But for explode animation use raw delta maybe. Use `const rawDelta = clock.getDelta(); const stepDelta = Math.min(rawDelta, 1/30); if(!paused) step(stepDelta);` For explode use rawDelta. Good.

Need state computed each frame. `const s = getState();` Use function not window. Expose `state: getState`. Need reset sets t=0. Maybe also set `lastState`? no.

Need `step(dt)` should advance t by dt. If paused, loop not call. External can call step even paused? yes.

Need `explode(f)` clamp 0..1. Set current and target, apply. Need if f outside clamp. Good.

Need initial assembled and running. current=0 target=0 paused=false. Loop steps. Good.

Need apply rotations initially before first render? Loop does. Good.

Need update hairspring each frame. Need if geometry update expensive. Fine.

Need create hairspring geometry and update. Need store `hairspringGeo` and parameters. Function updateHairspring(angle). Use positions. Need compute normals. For 240 segments, 4*241=964 vertices. Fine.

Need mainspring geometry static. Could use same createSpiralRibbon with inner0.6 outer3.2 turns5 width0.18 thickness0.06 segments300. Material blued? Mainspring steel. Add at barrel axis y=0.85. It will be inside barrel. Need barrel wheel with spokes; mainspring visible. Good. Mainspring rotation = s.barrel. But if barrel rotates, mainspring rotates. Fine. Arbor static.

Need create arbor: cylinder radius0.35 height2.2 at barrel axis y=1.0. Maybe square? Use CylinderGeometry(0.35,0.35,2.2,16). Name arbor. Add. It might intersect mainspring center. Fine.

Need barrel wheel with central hole. Mainspring inside. Good.

Need ratchet wheel at barrel axis y=2.4, radius3.0, teeth60, thickness0.25. It may cover barrel. Add. Click near. Need ratchet wheel maybe rotates? no. Add to parts. Use steel. Add a screw at center.

Need click: create group at (-1.0,2.5,2.5) with a small box and spring. Name click. Add. Need maybe not.

Need setting lever: group at (14,1.2,-2) with shape. Name setting_lever. Add.

Need crown: cylinder axis x. `new CylinderGeometry(1.5,1.5,2.2,32)` default y; rotateZ(Math.PI/2) -> axis x. Position (20.2,1.0,0). Add ridges? Could add torus? Maybe create 12 small boxes around? Not necessary. Add a `crown` mesh. Stem cylinder radius0.35 length6 along x at (15.5,1.0,0), rotateZ(π/2). Name stem. Add. Setting lever near.

Need main plate outer ring maybe. Add chapter ring? Could add a thin torus at radius18.0 y=0.1, steel. Name movement_ring. Not required but realism. Add.

Need screws positions. Create screw group:
function createScrew(name, x,y,z, scale=1) {
 group = new Group(); group.name=name; group.position.set(x,y,z);
 head = Mesh(CylinderGeometry(0.45*scale,0.45*scale,0.16*scale,20), bluedMat); head.position.y=0; // axis y
 slot = Mesh(BoxGeometry(0.62*scale,0.03*scale,0.08*scale), darkMat); slot.position.y=0.09*scale;
 group.add(head,slot); scene.add(group); register(group,...); return group;
}
Need head cylinder axis y. Good. Slot on top. Add 8 at bridge positions. Names screw_1...screw_8. Unique. Add to parts. For explode, group moves. Good.

Need jewels:
function addJewel(name, x,y,z, scale=1) {
 ruby = Mesh(CylinderGeometry(0.30*scale,0.30*scale,0.12*scale,20), rubyMat); ruby.name=name; ruby.position.set(x,y,z); scene.add; register.
 chaton = Mesh(CylinderGeometry(0.55*scale,0.55*scale,0.08*scale,24), goldMat); chaton.name=name.replace('jewel','chaton'); chaton.position.set(x,y-0.08*scale,z); scene.add; register.
}
Need 17. Use positions. Ensure y. For bottom jewels y=0.15? Plate top 0; bottom maybe -0.2. But visible from above? bottom hidden. Fine.
Need jewel names exactly jewel_1...jewel_17. Chatons unique chaton_1...17.

Need create `addLabel` after objects. Use object references. For group balance, etc.

Need `window.__watch.parts = parts` maybe after all. `window.__watch = { reset, step, state:getState, paused:false, explode, parts }`. But paused property needs mutable. If object literal paused false, render loop checks `watch.paused`. External can set `window.__watch.paused = true`. Good. Need define `const watch = {...}` then `(window as any).__watch = watch;`. In loop use `watch.paused`. `explode` method uses closure. `parts` array. `reset` sets t=0. Maybe also apply rotations immediately? Could call update? Not necessary. But "every angle to 0" maybe set t=0 and update. We can set `t=0;` and maybe `applyState(getState())` not accessible before? Function hoisted. Could call `updateScene(0)`? Simpler set t=0. The next frame updates. Fine.
Need `step(dt)` if dt not finite? Could ignore? Not required. Use `t += dt`.
Need state exact. Use constants. Need `pallet` even check for negative k. Use `const even = ((k % 2) + 2) % 2 === 0;`.
Need `barrel` uses centerPinion/barrelTeeth. Data. Good.
Need return object with t and angles. Type interface WatchState { t:number; balance:number; ... }.
Need `state()` returns angles not wrapped. Good.

Need apply rotations function:
function applyState(s: WatchState) {
  barrelWheel.rotation.y = s.barrel + PHASE.barrelWheel;
  centerWheel.rotation.y = s.center + PHASE.centerWheel;
  centerPinion.rotation.y = s.center + PHASE.centerPinion;
  thirdWheel.rotation.y = s.third + PHASE.thirdWheel;
  thirdPinion.rotation.y = s.third + PHASE.thirdPinion;
  fourthWheel.rotation.y = s.fourth + PHASE.fourthWheel;
  fourthPinion.rotation.y = s.fourth + PHASE.fourthPinion;
  escapeWheel.rotation.y = s.escape + PHASE.escapeWheel;
  escapePinion.rotation.y = s.escape + PHASE.escapePinion;
  palletFork.rotation.y = PALLET_BASE + s.pallet;
  balanceWheel.rotation.y = s.balance;
  mainspring.rotation.y = s.barrel; // if mesh at barrel axis
  cannonPinion.rotation.y = s.minute + phase...
  minuteWheel.rotation.y = -s.minute/3 + phase...
  hourWheel.rotation.y = s.hour + phase...
  minuteHand.rotation.y = -s.minute;
  hourHand.rotation.y = -s.hour;
  secondHand.rotation.y = -s.second;
  updateHairspring(s.balance);
}
Need if mainspring mesh position at barrel axis and rotation y, okay. But mainspring geometry is centered at origin; position at barrel. Good.
Need `barrelWheel` variable etc. Declare `let` and assign. Strict property initialization? Top-level variables with `let barrelWheel: THREE.Mesh;` then assigned in init. TS strict may complain "used before assigned" if used in functions? If functions defined before assignment but called after, TS may still flag variable used before assigned? For `let x: number;` used in function, TS doesn't flag? It might with strictProperty? Top-level `let` used in function is okay? It may say variable used before being assigned if direct. To avoid, initialize with `let barrelWheel: THREE.Mesh = new THREE.Mesh();` or use `const train = create...` and store in object. Better create all in an `init` function and assign to `const refs: {...} = {} as ...`? Strict. Simpler declare with `let barrelWheel: THREE.Mesh;` and assign before any function call. TS control flow may not complain inside function declarations? It generally doesn't for captured variables. But to be safe, initialize `let barrelWheel: THREE.Mesh = new THREE.Mesh();` etc. That creates dummy. Or use `const refs = { barrelWheel: null as unknown as THREE.Mesh, ... }`. Hmm.
Could structure all creation at top-level sequentially, with `const barrelWheel = createWheel(...)` etc. Then functions after. That is easiest. Need create materials and scene first. Then create parts sequentially with const. Functions for geometry defined before. Then state/apply functions after. Good. Use const variables. Need watch object after. Great.

Need order:
1 imports
2 DOM/renderer/scene/camera/controls/lights/env
3 materials/textures
4 helper functions (geometry, register, labels, etc.)
5 create parts sequentially with const
6 create labels
7 define state/step/apply/explode
8 expose watch
9 event listeners
10 animation loop
Need helper functions can reference materials? Define materials before helpers that use? createGear doesn't need materials. createScrew uses bluedMat; define after materials. Fine.

Need create textures before materials. Canvas functions.

Need `registerPart` uses parts array defined before. `const parts: THREE.Object3D[] = [];`. It sets name, basePosition, explodeDir. Need if object already has name? We'll pass name. It should not add to scene? We'll add separately. Could have `registerPart(obj, name, dir?, dist?)` set name, add to parts, store. It doesn't add to scene. We'll call scene.add(obj) before/after. For groups, add. Need if obj is Mesh, add. Fine.
Need `explodeDir` compute from base position x,z. If length <0.001 use (0,1,0). For plate at y=-0.6, x,z=0 -> up, but we want down. Pass custom. For center wheel at 0 -> up. For main plate pass (0,-1,0). For screws etc radial.
Need distance default 7. For small parts maybe 5. For plate 3. For bridges 6. For screws 8. For jewels 5. Good.
Need if object is group with children, base position. Good.
Need applyExplode loops parts. But some parts like mainspring at barrel axis with base; moves. Fine.

Need `parts` array includes all top-level. Need unique names. `registerPart` could check duplicates and throw? Not necessary. But ensure.

Need label creation uses `document.createElement('div')`. Need CSS. Add event? no.

Need create text texture. `makeTextTexture(text)` canvas 1024x256, ctx.clearRect, font 'bold 64px Arial', fillStyle 'rgba(30,20,10,0.85)', textAlign center. Maybe add letterSpacing? Canvas no. Use. Texture colorSpace. Material MeshBasicMaterial transparent, depthWrite false. Plane. Need plane orientation. `plane.rotation.x = -Math.PI/2;` PlaneGeometry lies XY, normal +Z. RotateX(-90) normal +Y? Rotation X -90: z->? normal (0,0,1) -> (0,1,0)? yes. Good. Position y=3.06. Text plane may be mirrored? Plane local x right, y up; after rotateX(-90), local y -> z? local y maps to -? Rotation X -90: y' = y cos - z sin = 0 - z*(-1)? For point (0,1,0) -> (0,0,-1)? Actually cos=0,sin=-1: y'=0*0 -0*(-1)=0; z'= y sin + z cos =1*(-1)+0=-1. So local up maps to -z. Text top toward -z. Fine. Could be upside down depending camera. We can rotate z? Not critical.
Need engraving on bridge maybe plane at y=3.05, position (-8,3.06,-2), rotation.x=-π/2. Good.

Need Geneva texture mapping on extrude top. ExtrudeGeometry UVs for front/back use x,y coordinates (shape coords) not normalized. Texture repeat wrapping. Set wrapS/T RepeatWrapping, repeat maybe (0.15,0.15)? Since shape coords in mm up to 20, UVs equal coordinates, so texture repeats every 1 unit if repeat 1. Need stripes scale. Set repeat (0.12,0.12) maybe. Canvas texture 1024 with stripes. If UV = x,y in mm, repeat 0.15 means one texture per 6.67mm. Good. For perlage on cylinder top UV 0..1, repeat maybe 2. Use separate texture clone? Same texture with repeat? For perlage set repeat (2,2). For Geneva set repeat (0.18,0.18). Need texture.wrapS/T RepeatWrapping. Good.
Need anisotropy = renderer.capabilities.getMaxAnisotropy() maybe. Use.

Need `makeGenevaTexture` base gold. Draw diagonal stripes. Use canvas 1024. Fill base #b08a3e. For i from -1024 to 2048 step 64: gradient? Use ctx.save translate rotate? Simpler draw diagonal lines with lineWidth 32 and alternating rgba. Use `ctx.strokeStyle`. Add fine lines. Good.
Need perlage: fill #b9bcc0; for y grid step 48, x step 48 offset alternate; radial gradient circle radius30; draw ring. Use deterministic. Good.

Need materials with map. For bridge top material map geneva. Side material gold. For main plate top perlage. Need `MeshPhysicalMaterial` with map and metalness. For map colors, set color white. Good.

Need `MeshPhysicalMaterial` transmission for ruby. `transmission: 0.75, thickness: 0.5, ior: 1.76, roughness: 0.08, metalness: 0, clearcoat: 1, clearcoatRoughness:0.05, color:0x9e1028, transparent:true, opacity:0.95`. Transmission may require `transparent`? Three handles. Fine.

Need `renderer.toneMappingExposure = 1.1`.

Need maybe `scene.environmentIntensity`? r163? Avoid.

Need `THREE.ColorManagement.enabled` default true.

Need shadow on transparent? okay.

Need create gear geometry with `THREE.ExtrudeGeometry` and holes. Need ensure `shape.holes` path orientation. Let's implement carefully.

`createGearGeometry(teeth, module, thickness, opts)`:
const pitchR = module*teeth/2;
const addendum = module*0.9;
const dedendum = module*1.15;
const rTip = pitchR + addendum;
const rRoot = Math.max(module*0.6, pitchR - dedendum);
const step = Math.PI*2/teeth;
const shape = new THREE.Shape();
for (let i=0;i<teeth;i++){
 const a = i*step;
 const a0 = a - step*0.30;
 const a1 = a - step*0.15;
 const a2 = a + step*0.15;
 const a3 = a + step*0.30;
 const p0 = [Math.cos(a0)*rRoot, Math.sin(a0)*rRoot];
 ...
 if(i===0) shape.moveTo(p0[0],p0[1]); else shape.lineTo...
 shape.lineTo(p1...); shape.lineTo(p2...); shape.lineTo(p3...);
}
shape.closePath();
const holeR = Math.max(module*0.8, pitchR*0.10); // central
const centralHole = new THREE.Path(); centralHole.absarc(0,0,holeR,0,Math.PI*2,true); shape.holes.push(centralHole);
if (opts.spokes && opts.spokes>0 && pitchR>1.0) {
 const hubR = Math.max(holeR+module*2.0, pitchR*0.24);
 const rimInner = Math.max(hubR+module*1.5, rRoot - Math.max(module*2.0, pitchR*0.10));
 const gap = 0.18; // radians? Need sector half.
 const sector = Math.PI*2/opts.spokes;
 const half = sector*0.32; // hole width fraction
 for (let s=0;s<opts.spokes;s++){
   const center = s*sector + sector*0.5; // between spokes? If spokes at s*sector, holes centered between.
   const a0 = center - half;
   const a1 = center + half;
   const path = new THREE.Path();
   path.moveTo(Math.cos(a0)*hubR, Math.sin(a0)*hubR);
   path.lineTo(Math.cos(a0)*rimInner, Math.sin(a0)*rimInner);
   path.absarc(0,0,rimInner,a0,a1,false);
   path.lineTo(Math.cos(a1)*hubR, Math.sin(a1)*hubR);
   path.absarc(0,0,hubR,a1,a0,true);
   shape.holes.push(path);
 }
}
const bevel = Math.min(module*0.12, 0.025);
const geo = new THREE.ExtrudeGeometry(shape, {depth: thickness, bevelEnabled: true, bevelSegments: 2, steps:1, bevelSize: bevel, bevelThickness: bevel, curveSegments: 24});
geo.rotateX(Math.PI/2);
geo.translate(0, thickness/2, 0);
geo.computeVertexNormals();
return geo;
Need shape holes with central hole and sector holes may overlap? HubR > holeR, rimInner < rRoot. Good. For small pitchR <=1 no spokes. For escape radius0.75 no spokes? opts spokes maybe 0. Good.
Need for barrel with spokes 6, pitchR3.6, hubR=max(0.36+0.2=0.56,0.864)=0.864; rimInner=max(1.064,3.89-0.36=3.53)=3.53. Holes large. Good.
Need tooth shape root/tip. For module0.1, rTip = pitch+0.09, rRoot=pitch-0.115. Tooth height0.205. Good.

Need create pinion geometry with teeth leaves. For leaves 8, pitchR0.4, rRoot0.285, rTip0.49. central hole0.08. No spokes. Good.
Need bevel for pinion maybe 0.012. Fine.

Need create `createSpiralRibbon` and update. Implement with arrays. Need for mainspring static. Use `BufferGeometry` with position and index. For hairspring update, store `spiralParams`? We can just call update function with geometry and params. Need geometry.userData? Could store `geometry.userData.segments = segments` etc. But TS userData any. Fine.
Function `makeSpiralGeometry(innerR, outerR, turns, width, thickness, segments)`:
const positions = new Float32Array((segments+1)*4*3);
const indices: number[] = [];
for i 0..segments-1:
 const a=i*4, b=(i+1)*4;
 // top: a0,a1,b1, a0,b1,b0
 indices.push(a+0,a+1,b+1, a+0,b+1,b+0);
 // bottom: a+2,b+2,b+3, a+2,b+3,a+3? Need orientation.
 indices.push(a+2,b+2,b+3, a+2,b+3,a+3);
 // inner side: a+0,b+0,b+2, a+0,b+2,a+2
 indices.push(a+0,b+0,b+2, a+0,b+2,a+2);
 // outer side: a+1,a+3,b+3, a+1,b+3,b+1? Need.
 indices.push(a+1,a+3,b+3, a+1,b+3,b+1);
}
geometry.setIndex(indices); setAttribute position. computeVertexNormals.
Need update function sets positions. For each i:
t=i/segments; baseAngle=turns*2π*t; angle=baseAngle + angleOffset*(1-t); r=inner+(outer-inner)*t + breathe*Math.sin(Math.PI*t)*Math.sin(angleOffset*2.0); // maybe.
for edge -1,1:
 rr = r + edge*width/2;
 x=cos(angle)*rr; z=sin(angle)*rr;
 positions[(i*4+0)*3]=x; y=+th/2; z...
 index 0 inner top edge -1; 1 outer top edge +1; 2 inner bottom; 3 outer bottom.
Need set y. Then needsUpdate, computeVertexNormals. For static call update with angleOffset=0,breathe=0 once. For hairspring call each frame.
Need geometry bounding sphere maybe computeBoundingSphere each update? Not necessary but for culling maybe. Set `geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(0,0,0), outerR+width);` after creation. For hairspring position at balance, local. Good.

Need mainspring material maybe steel. Hairspring blued. Use `MeshPhysicalMaterial` side DoubleSide? For thin ribbon, side DoubleSide. `bluedMat` side DoubleSide? Could set. For mainspring steel side DoubleSide. Need not.

Need create hands geometry. Function `createHandGeometry(length, width, tail)`:
Shape in XY: moveTo(-tail, -width*0.5); lineTo(length*0.75, -width*0.5); lineTo(length,0); lineTo(length*0.75,width*0.5); lineTo(-tail,width*0.5); close. Maybe add circle? Extrude depth0.08, bevel. RotateX(π/2), translate y. Mesh at axis. Material blued/steel. For minute hand length8.5 width0.45 tail1.2. Hour length5.8 width0.65 tail1.0. Second length3.4 width0.18 tail0.8. Add counterweight circle? Could add small cylinder at tail. But separate mesh? We can add as child of hand mesh? If hand mesh rotates, child rotates. But hand mesh geometry origin at axis; add child cylinder at (-tail,0,0). Need name? Not necessary. But parts only hand. Fine.
Need hand mesh position y. For second at fourth axis (0,3.0,7). Minute at (0,3.2,0). Hour at (0,3.0,0). But hour and minute same axis different y. Good.
Need maybe center cap. Add small cylinder at center y=3.3. Name center_cap. Add.

Need motion works hour wheel at center y=2.2 radius1.2. It may be under hands. Add. Minute wheel at (1.5,2.4,0). Cannon pinion at (0,2.4,0). Need hour wheel geometry with 48 teeth module0.05 radius1.2, spokes 3? small. Use steel. Minute wheel 45 teeth radius1.125, spokes3. Cannon pinion 15 leaves radius0.375. Minute pinion 12 leaves radius0.3 at y=2.2. Add. Names cannon_pinion, minute_wheel, minute_pinion, hour_wheel. Need userData? Not train. Fine.
Need ratios in apply. Good.

Need create ratchet wheel: 60 teeth module0.1 radius3.0, thickness0.25, spokes5? At barrel axis y=2.3. Name ratchet_wheel. Add. Click near. Add screw at center.
Need click group: create a small extruded shape? Simpler group with box and cylinder. Name click. Position (-1.2,2.4,2.8). Add a spring as thin box. Good.
Need setting lever group: box/capsule. Name setting_lever. Position (14.5,1.2,-2.5). Add.
Need stem cylinder along x. `new CylinderGeometry(0.32,0.32,7,16)` rotateZ(π/2), position (15.5,1.0,0). Name stem. Add.
Need crown cylinder. Position (20.0,1.0,0). Add. Maybe add `crown` with ridges: create cylinder plus 16 small boxes around? Could create group named crown with cylinder and ridges. But parts array group. Fine. Simpler mesh cylinder with 32 segments and a torus? Use `CylinderGeometry(1.5,1.5,2.2,32)` rotateZ. Add a `TorusGeometry(1.5,0.12,8,32)` rotated Y? Torus around x axis? Default torus in XY plane axis Z; need axis X, rotateY(π/2). Position x=20.0. But group? Could add as child. Name crown group. Let's create group crownGroup with cylinder and two torus rings. Register group. Good. Child meshes not parts. At least mesh.
Need setting lever maybe.

Need main plate. Add outer ring torus at radius18.0 y=0.05. TorusGeometry(18.0,0.18,8,128) rotateX(π/2). Name movement_ring. Add. It might be at edge. Good.

Need balance cock shape. Use capsuleShape from (6.5,1.0) to (10,3.0) r=1.4. But this covers hairspring outer. Add a circular boss at balance center? Could add cylinder at (10,3.8,3) radius1.2 height0.3. Name balance_cock_boss? But balance_cock group? We can create group balance_cock with bridge mesh and boss. Register group. But requirement balance_cock part. Group named. Add stud separate. Good.
Need bridge shapes:
- barrel_bridge: capsule from (-12,-4) to (-4.2,0) r=1.8. y=2.9. But it may cover ratchet at y=2.3. Good.
- train_bridge: maybe two capsules: from (-1,-1) to (4.4,7) r=1.2; and from (0,0) to (2.6,3.65) r=1.0? Could create group train_bridge with two meshes. Register group. But parts unique? group name train_bridge. Child meshes names train_bridge_arm_1 etc not in parts. Fine. Add.
- balance_cock group.
Need bridges cast shadow.

Need labels for main parts. For group balance_cock? label balance. Use balanceWheel group. For pallet group. For barrel wheel. For center etc. For crown group. For ratchet wheel. For main plate maybe. Good.

Need update label positions. For object group, getWorldPosition. For mesh, position. Need offset y. Add label offset maybe 1.0. For small parts, label may overlap. Fine.

Need `window.__watch.parts` array. Need maybe `window.__watch` before first frame. Good.

Need `window.__ready` after first frame. Good.

Potential issue with `renderer.setAnimationLoop` and `clock.getDelta` first call large? Clamp. Good.

Need `explode` animation and `applyExplode` every frame? Only when changing. But initial apply? At start current=0; parts base positions already. Good. When explode called, apply. In loop if target != current, update. Need if paused, still. Good.
Need if user calls explode(f) while animation, set current/target. Good.
Need E key toggles target. If current not at target, pressing E toggles target based on target. Fine.

Need button text maybe update? Not necessary.

Need `onResize` also update label? next frame.

Need `controls.update()` each frame.

Need `renderer.render(scene,camera)` each frame.

Need `__ready` after first render. Good.

Need no external assets. Canvas textures only. RoomEnvironment is procedural. Good.

Need compile strict. Let's think of TS types:
- `const envScene = new RoomEnvironment();` type maybe RoomEnvironment. `pmrem.fromScene(envScene, 0.04)` accepts Scene. Good.
- `renderer.capabilities.getMaxAnisotropy()` exists.
- `texture.colorSpace = THREE.SRGBColorSpace`.
- `MeshPhysicalMaterial` parameters include `transmission`, `thickness`, `ior`, `clearcoat`, etc. Good.
- `THREE.ExtrudeGeometry` options `bevelSegments`, `curveSegments`. Good.
- `THREE.Path.absarc` signature. Good.
- `geometry.setAttribute('position', new THREE.BufferAttribute(positions,3));` Good.
- `geometry.setIndex(indices);` accepts number[]. Good.
- `geometry.computeVertexNormals()`.
- `mesh.userData = data;` any.
- `const watch = { ... }` type inferred. `paused` boolean. `parts` array. `explode` function. `state` function. Good.
- `(window as any).__watch = watch;`.
- `window.addEventListener('keydown', (event: KeyboardEvent) => {...});` Good.
- `button.addEventListener('click', () => {...});`.
- `label.style.transform = ...` string.
- `const v = new THREE.Vector3();` reused.
- `object.getWorldPosition(v);` Good.
- `v.project(camera);` Good.
- `if (v.z > 1) ...` NDC z. Good.
- `label.el.style.display = ...`.
- `renderer.setAnimationLoop(() => { ... });` callback no args. Good.
- `const rawDelta = clock.getDelta();` Good.
- `if (!watch.paused) step(Math.min(rawDelta, 1/30));` Good.
- `const s = getState();` Good.
- `applyState(s);`.
- `updateHairspring(s.balance);`.
- `if (firstFrame) { (window as any).__ready = true; firstFrame=false; }`.
- `applyExplode` uses `part.userData.basePosition as THREE.Vector3`. Need if undefined skip. `const base = part.userData.basePosition as THREE.Vector3 | undefined;`. Good.
- `part.position.copy(base).addScaledVector(dir, explodeCurrent * dist);` dir as Vector3. Good.
- `registerPart` sets `obj.userData.basePosition = obj.position.clone();` But if obj is group with position. Good. `const dir = explodeDir ? explodeDir.clone() : new THREE.Vector3(obj.position.x,0,obj.position.z); if (dir.lengthSq()<1e-6) dir.set(0,1,0); else dir.normalize();` For plate custom. `obj.userData.explodeDir = dir; obj.userData.explodeDistance = distance;`.
- Need if obj already has userData? For wheel mesh we set userData data before register? If register overwrites? It sets basePosition etc, preserving data. Good. But if we set `mesh.userData = data` then register adds. Fine.
- For parts with custom name, `obj.name = name;`.
- Need `parts.push(obj);`.
- Need unique names. Good.

Potential issue: `MeshPhysicalMaterial` with `map` and `metalness` etc. Fine.
Potential issue: `CanvasTexture` from canvas. Need `const tex = new THREE.CanvasTexture(canvas);` Good.
Potential issue: `ctx.createRadialGradient` etc.
Potential issue: `ctx.roundRect` not supported? Avoid.
Potential issue: `ctx.ellipse` supported. Fine.

Need maybe use `THREE.SRGBColorSpace` for canvas textures. Good.

Need create `makeGenevaTexture` with deterministic stripes. Use `ctx.globalAlpha`. Fine.

Need `makePerlageTexture` with loops. Use `for (let y=-48; y<1024+48; y+=48) { const offset = (Math.floor(y/48)%2)*24; for (let x=-48; x<1024+48; x+=48) { ... } }`. Draw radial gradient. Good.

Need `makeTextTexture`. Use `ctx.font = '700 64px Arial, sans-serif';` Canvas font string. Good. `ctx.fillText(text, 512, 128);`. Texture. Material transparent. Need `depthWrite:false`, `polygonOffset`? Set `polygonOffset:true, polygonOffsetFactor:-1`. Good.

Need maybe `MeshBasicMaterial` with map and transparent. It won't receive light. Fine.

Need create `createBridgeMesh` helper:
function makeBridge(name, shape, y, materialTop, materialSide) {
 const geo = new THREE.ExtrudeGeometry(shape, {depth:0.35, bevelEnabled:true, bevelSegments:2, steps:1, bevelSize:0.12, bevelThickness:0.08, curveSegments:24});
 geo.rotateX(Math.PI/2); geo.translate(0,0.175,0); // centered? After rotate y 0..-0.35; translate +0.175 -> -0.175..0.175.
 const mesh = new THREE.Mesh(geo, [materialTop, materialSide]); mesh.position.y=y; ...
}
But material array for ExtrudeGeometry: group 0 front/back, 1 sides. Good.
Need shape coordinates x,z. After rotate, top at y=+0.175. Position y. Good.
Need for bridge group with multiple meshes, each mesh position y. Add to group at y=0? If group position at 0, child y. Register group at position 0? Explode direction from origin would be up, not radial. Better create each bridge mesh direct and register individually, or group with position at centroid. Simpler create each bridge mesh direct, name unique. For train bridge with two arms, create two meshes `train_bridge` and `train_bridge_arm`? Requirement bridges plural. Could create `barrel_bridge`, `train_bridge`, `balance_cock`. For train bridge use one capsule shape from (0,0) to (4.4,7) width1.2; it covers center to escape. Good. Add another small `third_bridge`? Not necessary. Use one.
Need balance_cock group? Could create mesh `balance_cock` capsule from (6.5,1) to (10,3) r1.4, plus boss cylinder separate `balance_cock_boss`. Register both. Requirement balance_cock. Good. Stud separate. Fine.
Need barrel_bridge capsule from (-12,-4) to (-4.2,0) r1.8. It may cover barrel. Good.
Need train_bridge capsule from (-0.5,-0.5) to (4.4,7) r1.2. It might cover center/third/fourth/escape. Good. But it will cover wheels from above. Maybe too much. Use r=0.9. Still. Could make it a curved arm with hole? Simpler narrow. r=0.8. It will be a bar. Good.
Need maybe add `train_bridge` from (0,0) to (4.4,7) r0.9. Fine.
Need balance_cock from (6.5,1) to (10,3) r1.3. Good.
Need add `barrel_bridge` y=2.9, `train_bridge` y=2.7, `balance_cock` y=3.7. But train bridge at y=2.7 may cover escape wheel y=2.4 and fourth y=2.0. Fine.

Need screws on bridges at y top. Positions:
screw_1 (-10,3.1,-3)
screw_2 (-5,3.1,0.5)
screw_3 (0.5,2.9,0.5)
screw_4 (3.8,2.9,6.5)
screw_5 (7.0,3.9,1.5)
screw_6 (9.8,3.9,3.2)
screw_7 (-1.5,2.6,2.5) click
screw_8 (14.5,1.4,-2.5) setting lever
Need screw y maybe top of bridge. Good.

Need jewels positions. Use top y. For bottom y=-0.1 maybe hidden. Fine.

Need `addJewel` chaton y-0.06. Ruby y. For top. Good.

Need main plate top y=0.0. Jewels bottom at y=0.12? Actually bottom jewels under plate not visible. Fine.

Need create balance staff cylinder at (10,2.8,3) height1.2 radius0.18. Name balance_staff. Add. It might be inside balance. Good.
Need pallet fork group at (7.2,2.4,5). Add staff cylinder? Group includes. Fine.
Need escape wheel pinion at y=2.0, escape wheel y=2.4. Pallet at y=2.4. Good.

Need hairspring at y=3.05. Balance wheel at y=2.8. Balance cock at y=3.7. Stud at (6.8,3.2,3). Good.
Need balance wheel group rotation. Hairspring outer end at (6.8,3.0,3) (x=6.8,z=3). Stud at y=3.2. Good.

Need labels offset. For balance label at group position + y1.5. Good.

Need maybe add a small seconds subdial ring at fourth axis y=2.9. `TorusGeometry(3.0,0.06,8,64)` rotateX(π/2), position (0,2.9,7). Name seconds_track. Add. It might be under bridge. Fine. Add 60 marks? Could add 12 small boxes? Not necessary. But realism. Maybe add 12 markers as small boxes around ring. That adds meshes. Could create group `seconds_track` with torus and 12 markers. Register group. But child markers. Fine. Let's add group at (0,2.9,7) with torus and 12 small boxes. Name seconds_track. It will rotate? no. Good. But group position at (0,2.9,7), explode radial. Fine.
Need maybe chapter ring? Not.

Need create `seconds_track` group. Add torus mesh rotated X, and 12 markers boxes at radius2.8, y=0.02, rotated. Names not in parts. Good.

Need mainspring barrel open. Good.

Need `crown` group with cylinder and torus. Need stem. Good.

Need `setting_lever` group maybe with box and cylinder. Good.

Need `click` group. Good.

Need `ratchet_wheel` mesh with 60 teeth. Add. It may cover barrel. Good.

Need `mainspring` mesh. Add. It rotates with barrel. But if barrel wheel has spokes, mainspring visible. Good.

Need `arbor` mesh. Add.

Need maybe `barrel_pinion` no.

Need `center_wheel` etc. Add.

Need create `barrelWheel` with no pinion. Function `createTrainWheel` optional pinion. We'll write separate for barrel and others. Could create generic `addTrainWheel(name, data, x,z,wheelY,pinionY,spokes,withPinion)` returns {wheel,pinion?}. Need TS type. Simpler manually create each with helper `makeWheelMesh` and `makePinionMesh`.
Define:
function makeWheelMesh(name:string, teeth:number, module:number, thickness:number, spokes:number, material:THREE.Material): THREE.Mesh {
 const geo=createGearGeometry(...); const mesh=new THREE.Mesh(geo,material); mesh.name=name; ...
 return mesh;
}
function makePinionMesh(name, leaves,module,thickness,material): THREE.Mesh.
Then create:
const barrelData = {...};
const barrelWheel = makeWheelMesh('mainspring_barrel',72,0.1,0.45,6,steelMat); barrelWheel.position.set(-4.2,0.8,0); barrelWheel.userData = {...barrelData}; scene.add; registerPart(barrelWheel,'mainspring_barrel', new Vector3(-1,0.2,0),8); But register sets name same. Good.
Need if registerPart sets name, okay.
Center:
const centerData...
const centerWheel = makeWheelMesh('center_wheel',80,0.1,0.35,5,steelMat); position (0,1.2,0); userData; add; register.
const centerPinion = makePinionMesh('center_pinion',12,0.1,0.35,polishedSteelMat); position (0,0.8,0); add; register.
Third etc.
Need `registerPart` after setting userData? It adds base. Good.
Need for pinion register with direction radial. For center pinion at origin, dir up. Fine.
Need `PHASE` constants computed after positions. Use `const PHASE = { barrelWheel: 0, centerPinion: ..., ... }`. Need compute α. Use Math.atan2. For barrel->center α=0. centerPinion phase = -Math.PI + Math.PI/12. centerWheel phase = -Math.atan2(3.652,2.628). thirdPinion = -(α+π)+π/10. etc.
Need positions constants:
const P = {
 barrel: new THREE.Vector2(-4.2,0),
 center: new THREE.Vector2(0,0),
 third: new THREE.Vector2(2.628,3.652),
 fourth: new THREE.Vector2(0,7),
 escape: new THREE.Vector2(4.4,7),
 pallet: new THREE.Vector2(7.2,5),
 balance: new THREE.Vector2(10,3)
};
Need exact third x,z from intersection. We computed z=3.6518, x=2.628. Let's calculate more precise:
d=7, r1=4.5, r2=4.25.
z = (d^2 + r1^2 - r2^2)/(2d) = (49+20.25-18.0625)/14 =51.1875/14=3.656964? Wait earlier 3.6518. Let's recalc: 49+20.25=69.25; -18.0625=51.1875; /14=3.656964. x=sqrt(20.25 - z^2). z^2=13.373? 3.65696^2=13.373; x^2=6.877; x=2.622. Earlier. Let's use exact computed in code? We can compute third position from center/fourth distances. But placement requirement exact. Use function compute intersection. Simpler set third = (2.622,3.657). Check distance to center sqrt(6.875+13.373)=4.500. To fourth sqrt(6.875+(3.343)^2=11.176)=4.25. Good.
Let's compute accurately: d=7, r1=4.5, r2=4.25.
a=(r1^2 - r2^2 + d^2)/(2d) = (20.25-18.0625+49)/14 =51.1875/14=3.656964285714286.
h=sqrt(r1^2 - a^2)=sqrt(20.25 - 13.373?).
a^2: 3.656964^2. 3.65^2=13.3225; plus. Compute 3.656964*3.656964:
3.656964*3 =10.970892
*0.656964 ≈2.402? Let's do precise: 3.656964^2 = (3.6+0.056964)^2=12.96+0.4101408+0.003245=13.373386. h^2=6.876614; h=2.62233. So third=(2.6223,3.6570). Good.
Use x=2.6223,z=3.6570.
Check center-third distance sqrt(6.876+13.373)=4.500. Good.
Third-fourth: dx=-2.6223,dz=3.3430; squares6.876+11.176=18.052 sqrt4.249. Good.
Use P.third = new Vector2(2.6223,3.6570).
Need barrel at (-4.2,0) distance center4.2. Good.
Escape at (4.4,7) distance fourth4.4. Good.

Need phase compute with P. Use `const angle = (a:THREE.Vector2,b:THREE.Vector2)=>Math.atan2(b.y-a.y,b.x-a.x);` Note Vector2 y is z. Good.
PHASE:
barrelWheel: 0 (or -angle barrel->center =0)
centerPinion: -(angle(P.barrel,P.center)+Math.PI)+Math.PI/12
centerWheel: -angle(P.center,P.third)
thirdPinion: -(angle(P.center,P.third)+Math.PI)+Math.PI/10
thirdWheel: -angle(P.third,P.fourth)
fourthPinion: -(angle(P.third,P.fourth)+Math.PI)+Math.PI/10
fourthWheel: -angle(P.fourth,P.escape) =0
escapePinion: -(angle(P.fourth,P.escape)+Math.PI)+Math.PI/8
escapeWheel: 0
Need check phase for center pinion from barrel: α=0, phase=-π+π/12. Good.
Need for third pinion: α center->third ~0.948, phase=-(4.09)+0.314=-3.776. Fine.
Need for fourth pinion: α third->fourth ~2.236, phase=-(5.378)+0.314=-5.064.
Need escape pinion: α=0, phase=-π+π/8=-3.534.
Need maybe phase for barrel wheel 0. Good.

Need apply rotations with phases. For wheel and pinion. Good.

Need create motion works phases maybe approximate. Could set 0. Not critical. But if teeth overlap, maybe. We can compute similarly:
cannon at center, minute wheel at (1.5,0). α=0. cannon wheel? cannon pinion drives minute wheel. Set cannonPinion phase =0? Minute wheel phase = -π+π/45? Wait minute wheel teeth45, pinion? The driven is minute wheel (45). For cannon pinion (15) to minute wheel (45): wheel i cannon pinion N=15, pinion j minute wheel? Actually minute wheel is a wheel with 45 teeth, driven by cannon pinion. So phase_minuteWheel = -(α+π)+π/45. Cannon pinion phase=0. Then minute wheel pinion (12) drives hour wheel (48) at center. Contact direction from minute wheel to center = π. Set minute pinion phase =? It is on same axis as minute wheel but can have relative offset. For mesh minute pinion (12) -> hour wheel (48), α=π. Need minute pinion phase = -α + 2πk/12 = -π. Hour wheel phase = -(α+π)+π/48 = -2π+π/48. But hour wheel at center. Set. However minute wheel phase for cannon mesh = -π+π/45. Minute pinion phase independent = -π. Good. Hour wheel phase = -2π+π/48. Fine. Apply:
cannonPinion.rotation.y = s.minute + 0.
minuteWheel.rotation.y = -s.minute/3 + phaseMinuteWheel.
minutePinion.rotation.y = -s.minute/3 + phaseMinutePinion.
hourWheel.rotation.y = s.hour + phaseHourWheel.
Need hour hand rotation = -s.hour? The hour wheel angle is s.hour + phase. Hand should be fixed to hour wheel, so hand rotation = s.hour + phaseHourWheel? But state hour = minute/12. If we set hand rotation = -s.hour, it's opposite direction. Need consistent. For visual, hands should rotate clockwise. Our wheel angles positive maybe CCW. We can set hand rotation = -s.hour. But then not exactly hour wheel. Requirement "Rotate every ... hands with angles from state()" not necessarily same sign. Could set hourHand.rotation.y = s.hour + phaseHourWheel? That would rotate CCW. To make clockwise, use negative. But then hour wheel and hand not aligned. Not critical. Maybe set all rotations with negative for hands. Fine.
Need minute hand = -s.minute. Second = -s.second. Good.
Need cannon pinion maybe -s.minute? If minute hand attached to cannon, should same. But cannon pinion rotation = s.minute. Hmm. We can set cannon pinion rotation = -s.minute, minute wheel = s.minute/3? Need ratios. Let's choose all clockwise negative to match hands. But state formulas positive. The requirement just says rotate with angles. Sign not specified. For visual, use negative for hands. For wheels, use state as given. Fine.

Need `state()` returns positive angles. Good.

Need create labels. Use `addLabel(text, object, offsetY)`. For object maybe group. Need label layer. Good.

Need create button. Style. Add event. Need maybe `button.textContent = 'Explode (E)'`. Good.

Need maybe instructions label? Not necessary.

Need final code only. Need ensure no markdown outside. Single ts code block.

Let's think about strict compile with `THREE.Material` array. `new THREE.Mesh(geo, [topMat, sideMat])` type accepts Material | Material[]. Good.
Need `mesh.material` maybe array. Fine.

Need `createGearGeometry` returns `THREE.ExtrudeGeometry`. Good.
Need `shape.holes.push(path)` path type Path. Good.
Need `new THREE.Path()` and `absarc`. Good.
Need `shape.absarc`? no.
Need `THREE.Shape` from points? We'll use moveTo/lineTo. Good.
Need `capsuleShape` returns Shape. Implement with points. Need `shape.moveTo(pts[0].x, pts[0].y)` etc. Use Vector2? Could use arrays. Simpler:
const pts: THREE.Vector2[] = [];
...
const shape = new THREE.Shape(pts); // Shape constructor accepts Vector2[]? Yes `new Shape(points?: Vector2[])`. Good. Use.
Need capsule points order. Let's implement:
function capsuleShape(x1:number,z1:number,x2:number,z2:number,r:number): THREE.Shape {
 const dx=x2-x1, dz=z2-z1; const a=Math.atan2(dz,dx); const len=Math.hypot(dx,dz); const N=18; const pts:THREE.Vector2[]=[];
 for(let i=0;i<=N;i++){ const ang=a+Math.PI/2 + (i/N)*Math.PI; pts.push(new THREE.Vector2(x2+Math.cos(ang)*r, z2+Math.sin(ang)*r)); }
 for(let i=0;i<=N;i++){ const ang=a-Math.PI/2 + (i/N)*Math.PI; pts.push(new THREE.Vector2(x1+Math.cos(ang)*r, z1+Math.sin(ang)*r)); }
 return new THREE.Shape(pts);
}
Check first loop from a+90 to a+270 (via a+180) around end2. At i=0 p2+normal; i=N p2-normal. Second from a-90 to a+90 around p1. At i=0 p1-normal; i=N p1+normal. Connect. Good. Shape orientation maybe clockwise? Fine.
Need for bridge shape maybe capsule. Good.

Need `makeBridge` uses shape. `const geo = new THREE.ExtrudeGeometry(shape, {...});` `geo.rotateX(Math.PI/2);` after rotate, shape y->z. Good. `geo.translate(0, 0.175, 0);` if depth0.35. But bevel adds? Extrude depth plus bevel extends? Bevel extends beyond z? Actually bevel extends in z? It may extend depth? The geometry z from -bevelThickness to depth+? After rotate, y. Translate approximate. Fine.
Need mesh position y. Good.

Need `makeHandGeometry` shape. Extrude. `geo.rotateX(Math.PI/2); geo.translate(0,0.04,0);` depth0.08. Good.
Need hand mesh position y. Good.

Need create screw group. Use `new THREE.CylinderGeometry(0.42,0.42,0.16,20)`. Head at y=0. Slot at y=0.09. Good. Group position. Register. Add to scene. Good.
Need screw material blued. Slot dark. Good.

Need create jewel. Ruby cylinder axis y. Chaton cylinder. Good.

Need `addJewel` uses `rubyMat` and `goldMat`. Need chaton name. `const chatonName = name.replace('jewel_', 'chaton_');` Good.

Need create `seconds_track` group. TorusGeometry default in XY plane; rotateX(Math.PI/2) to horizontal. Add markers: BoxGeometry(0.08,0.03,0.35) at radius2.8, y=0.02, rotation.y = -angle? Need position x=cos*2.8,z=sin*2.8. Box long along z? We can set rotation.y = -angle. Fine. Add. Group position (0,2.9,7). Register. Good.

Need create `crownGroup`. Cylinder rotateZ. Torus rings rotateY. Add. Group position (20,1,0). Register. Child meshes. Good.
Need stem cylinder rotateZ. Position (15.5,1,0). Register. Good.
Need setting lever group: maybe a box (2.5,0.25,0.8) and cylinder. Position (14.5,1.2,-2.5). Register. Good.
Need click group: box (1.8,0.2,0.5) and cylinder. Position (-1.2,2.5,2.8). Register. Good.

Need ratchet wheel mesh. Use makeWheelMesh('ratchet_wheel',60,0.1,0.25,5,steelMat); position (-4.2,2.3,0). Add. Register. It has central hole. Add screw at center maybe screw_? We already have screws. Could add ratchet screw. Fine.

Need mainspring barrel data. `barrelWheel.userData = { teeth:72, pinion:0, radius:3.6, pinionRadius:0 };` But requirement each train wheel data. Good.
Need center data etc. For pinion userData maybe not. But "Each train wheel stores its data" wheel meshes. Good.
Need maybe set `centerWheel.userData = centerData` where centerData includes pinion 12. Good.
Need `barrelData` maybe pinion 12? Hmm. Let's decide. Could set pinion: 12, pinionRadius:0.6 and add a `barrel_pinion`? No. Maybe set 0. The phrase "barrel.teeth / center.pinion between 4 and 10" no barrel pinion. I'll set 0. If tests expect number, 0 is number. Good.

Need state uses `centerData.pinion` etc. Good.

Need `applyState` uses variables. Need define `const PHASE = ...` after P. Need `const PALLET_BASE = -Math.atan2(P.escape.y-P.pallet.y, P.escape.x-P.pallet.x);` Wait vector from pallet to escape: dx=4.4-7.2=-2.8, dz=7-5=2. α=atan2(2,-2.8)=2.52. Local fork points +x. Rotation y = -α = -2.52. Good.
Need pallet group rotation = PALLET_BASE + s.pallet. Good.

Need hairspring update. Need `const hairspringGeo = makeSpiralGeometry(...);` Then `updateSpiralGeometry(hairspringGeo, ..., 0,0);` initial. Need function uses geometry.userData? We can pass params. Define:
function updateSpiralGeometry(geo: THREE.BufferGeometry, innerR:number, outerR:number, turns:number, width:number, thickness:number, segments:number, angleOffset:number, breathe:number): void { ... }
Need positions attribute. `const pos = geo.getAttribute('position') as THREE.BufferAttribute;` In three, getAttribute returns BufferAttribute | InterleavedBufferAttribute. Cast. `pos.setXYZ(index, x,y,z);` Then `pos.needsUpdate = true; geo.computeVertexNormals();` Good. But computeVertexNormals uses index. Fine. Need bounding sphere? no.
Need for mainspring static call update with angleOffset0 breathe0. Good.
Need hairspring update each frame. Good.

Need `makeSpiralGeometry` uses `geometry.setAttribute('position', new THREE.BufferAttribute(positions,3));` Then set index. Need compute normals. Good.
Need `geometry.userData.segments` not needed.

Need create mainspring mesh. `const mainspringGeo = makeSpiralGeometry(0.7,3.2,5,0.16,0.05,300); updateSpiralGeometry(...0,0);` Mesh material `springSteelMat` maybe steel. Position at barrel axis y=0.85. Add. Register. It rotates with barrel. Good.
Need hairspring mesh. `const hairspringGeo = makeSpiralGeometry(0.55,3.2,3.5,0.035,0.018,260);` Mesh bluedMat side DoubleSide. Position at balance axis y=3.05. Add. Register. Good.
Need hairspring outer end at angle 7π -> (-3.2,0). Stud at (6.8,3.2,3). Good.
Need balance wheel group. Create group at (10,2.8,3). Add torus. TorusGeometry(5.0,0.32,16,80) rotateX(π/2). Add 3 arms: BoxGeometry(4.8,0.12,0.22) positioned? A box along x length4.8 centered at 0? It would extend both sides. For 3 arms, create 3 boxes length4.8, rotate y angles 0, 2π/3,4π/3. But box centered at origin extends both directions, giving 6 arms. Could use length2.5 positioned at x=1.25 and rotate. Simpler create 3 boxes length4.8, gives 6 spokes. Fine. Add. Add 8 screws around rim: small cylinders axis radial. Use CylinderGeometry(0.16,0.16,0.45,12) default y; need orient radial horizontal. For each angle, position (cos*5.0,0,sin*5.0), rotation.z? To align cylinder axis radial in x-z plane, default y axis; rotateZ(π/2) makes axis x; then rotation.y = -angle? Need combine. Could use quaternion setFromUnitVectors(new Vector3(0,1,0), radialDir). Simpler create cylinder, set quaternion. But child mesh. Use `const screw = new THREE.Mesh(new THREE.CylinderGeometry(0.16,0.16,0.5,12), bluedMat); screw.position.set(cos*5.0,0,sin*5.0); screw.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), new THREE.Vector3(cos,0,sin));` Good. Add. Names balance_screw_i. Group rotates. Add group to scene. Register group. Good.
Need balance staff separate cylinder at (10,2.8,3) height1.4 radius0.18. Add. Register. It doesn't rotate? Staff rotates with balance? In real staff rotates. Could set rotation? Not necessary. But "balance" includes staff. Fine.

Need pallet group. Create group at (7.2,2.4,5). Add central cylinder radius0.25 height0.3. Add body box (0.3,0.18,2.4) along z? Need local fork points +x. Let's build along local +x:
- body: BoxGeometry(2.2,0.16,0.32) centered at x=0.6? Actually from hub to fork end. Use box length2.2 along x, position x=0.9.
- two arms at end: BoxGeometry(1.0,0.14,0.18) rotated y ±0.45, position x=1.8,z=±0.35.
- pallet stones: small boxes ruby at x=2.2,z=±0.55, y=0.02. Names pallet_jewel_1/2. Add.
- fork horns: two small boxes at x=2.4,z=±0.15. Maybe.
Group rotation base. Add. Register. Good.
Need pallet stones near escape. Local +x end at distance2.2 from pallet -> world (7.2+2.2*cos(-2.52)?). With base rotation -2.52, local +x maps to direction α=2.52 (toward escape). End at pallet +2.2*(cos2.52,sin2.52) = (7.2-1.79,5+1.28)=(5.41,6.28), near escape (4.4,7) distance1.2. Good. Pallet stones at x2.2,z±0.55. Good.

Need escape wheel at (4.4,2.4,7). Pallet fork y=2.4. Good.

Need balance cock. Mesh capsule from (6.5,1.0) to (10,3.0) r=1.3, y=3.7. Add. Boss cylinder at (10,3.85,3) radius1.0 height0.3. Name balance_cock_boss. Add. Stud at (6.8,3.25,3) small cylinder. Name stud. Add. Hairspring outer end at (6.8,3.05,3). Stud above. Good.
Need balance cock maybe covers hairspring. Fine.

Need main plate. Add. Add movement ring. Add seconds track. Add engraving. Add bridges. Add screws. Add jewels. Add motion works. Add hands. Add labels.

Need order of creation for variables used in applyState. We'll create all before functions. Good.

Need `const watch` after apply functions. But `explode` function uses `applyExplode`. Good.
Need event listeners after watch. Good.

Need `window.__watch.parts = parts` maybe watch includes parts. Good.

Need `window.__scene` etc after scene/camera/renderer created. Do early.

Need `window.__ready` after first frame. Good.

Potential issue: `RoomEnvironment` may create lights and meshes; PMREM fromScene. Need dispose envScene? not necessary. Could `envScene.dispose()`? RoomEnvironment has dispose? maybe. Avoid.

Need `pmrem.compileEquirectangularShader()`? no.

Need `scene.environment = envRT.texture;` Good.

Need `scene.background = new THREE.Color(0x050505);` Good.

Need `renderer.shadowMap.enabled = true;` Good.

Need `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` Good.

Need `document.body.style.margin = '0';` etc. Since no HTML. Set body overflow hidden, background. Good.

Need label layer. `labelLayer.style.cssText = 'position:fixed;inset:0;pointer-events:none;z-index:10;overflow:hidden;';` Good.
Need label style. `el.style.cssText = 'position:absolute;left:0;top:0;transform:translate(-50%,-50%);padding:2px 6px;border-radius:6px;background:rgba(10,10,10,0.55);color:#f5e6c8;font:11px/1.2 Arial,sans-serif;white-space:nowrap;border:1px solid rgba(212,175,55,0.35);text-shadow:0 1px 2px #000;'`. Good.
Need button style. `position:fixed;right:18px;bottom:18px;z-index:20;...`. Good.

Need update labels: `const projected = new THREE.Vector3();` outside loop. For each label:
label.object.getWorldPosition(projected); projected.y += label.offsetY; projected.project(camera);
const x = (projected.x*0.5+0.5)*window.innerWidth; const y=(-projected.y*0.5+0.5)*window.innerHeight;
if (projected.z > 1 || projected.z < -1) display none else block.
label.el.style.transform = `translate(-50%, -50%) translate(${x}px, ${y}px)`;
Need `translate` order: CSS transform functions applied right to left? `translate(-50%,-50%) translate(x,y)` means first translate x,y then -50? Actually transforms applied left to right? CSS transform list applied from right to left? It might be okay. Simpler set `left = x+'px'; top=y+'px'; transform='translate(-50%,-50%)'`. Use left/top. Good. `label.el.style.left = `${x}px`; label.el.style.top = `${y}px`;`. Good.
Need label offset y maybe 1.2. For small parts, label above. Good.

Need create labels after parts. Use `addLabel('Barrel', barrelWheel, 1.2);` etc. For balance group. For pallet group. For crown group. For ratchet. For main plate maybe. Good.
Need labels not too many. 10.

Need `explodeCurrent` and target. `let explodeCurrent=0; let explodeTarget=0;`.
`function applyExplode(f:number){ const clamped = Math.min(1,Math.max(0,f)); for (const part of parts) { const base = part.userData.basePosition as THREE.Vector3|undefined; const dir = ...; const dist = ...; if(base&&dir){ part.position.copy(base).addScaledVector(dir, clamped*dist); } } }`
Need if part is group with children and position. Good.
Need if part has basePosition but is also child? no.
Need `explode(f)` sets current/target and apply. Good.
Need in loop animate:
if (Math.abs(explodeTarget-explodeCurrent)>0.0005) {
 const dir = Math.sign(explodeTarget-explodeCurrent);
 const stepAmt = Math.min(Math.abs(explodeTarget-explodeCurrent), rawDelta*2.8);
 explodeCurrent += dir*stepAmt;
 applyExplode(explodeCurrent);
}
Need if rawDelta huge, clamp? Use Math.min(rawDelta,0.1) for animation maybe. `const animDelta = Math.min(rawDelta, 0.1);`. Good.
Need if paused, still animate. Good.

Need `reset()` maybe set t=0 and apply state? Could call `const s=getState(); applyState(s);` But functions defined. `reset` defined after apply. Good. Also maybe set explode? no. Set t=0. `applyState(getState());` This sets angles to state at 0 (pallet 0.2). Good.
Need `step(dt)` just t += dt. Could if dt large. Good.
Need `state: getState`.
Need `paused: false`.
Need `parts`.
Need `explode`.
Need maybe `get t()`? Not required. Could expose `time`? no.

Need `window.__watch` type any. Good.

Need initial `applyState(getState())` before loop? Loop first frame. Fine.

Need `renderer.setAnimationLoop` after all. Good.

Need `onResize` uses `camera.aspect = window.innerWidth/window.innerHeight; camera.updateProjectionMatrix(); renderer.setSize(...);` Good.

Need `controls` update. Good.

Need maybe `renderer.domElement.style.display='block';`. Good.

Need check camera near/far. 0.1, 200. Good.

Need shadow camera. `key.shadow.camera.left = -25;` etc. `key.shadow.camera.near=1; far=80;` `key.shadow.mapSize.set(2048,2048);` `key.shadow.bias=-0.0004;` `key.shadow.normalBias=0.02;` Good.
Need `key.target.position.set(0,0,0);` add target to scene? DirectionalLight target default at origin, but if not added? It is Object3D; need scene.add(key.target) maybe. Do.
Need fill/rim no shadows. Good.
Need `const hemi = new THREE.HemisphereLight(0xffffff,0x111111,0.25);` Add.

Need maybe `scene.add(new THREE.AmbientLight(0xffffff,0.1));` Not necessary.

Need ground plane material. `new THREE.MeshStandardMaterial({color:0x050505, roughness:0.9, metalness:0.1})`. Plane receiveShadow. Position y=-1.4. Good.

Need create `mainPlate` cylinder. `new THREE.CylinderGeometry(18.3,18.3,1.2,128,1,false)` materials. Position y=-0.6. Top at 0.0. Good. `mainPlate.castShadow=true; receiveShadow=true;`. Register with custom dir (0,-1,0), distance4. Good.
Need perlage texture on top. Cylinder top UV. Good.

Need movement ring torus at y=0.05. `new THREE.TorusGeometry(18.0,0.16,8,128)` rotateX(π/2). Material polished steel. Add. Register. It may be at edge. Good.

Need create `seconds_track` group. Torus at local 0. Add markers. Group position (0,2.9,7). But fourth wheel at y=2.0, second hand y=3.0. Track y=2.9. Good. It may cover. Fine.
Need markers boxes. Use `marker.rotation.y = -angle;` Box long along z? If box dimensions (0.08,0.03,0.35), long z. At angle, to point radial, rotate y = -angle? Local z direction world angle? Rotation y θ maps local z to? local +z (0,1) -> x'=sinθ, z'=cosθ, angle from x = atan2(cosθ,sinθ)=π/2-θ. To align radial angle α, need π/2-θ=α => θ=π/2-α. Simpler use small boxes not critical. Use `marker.rotation.y = -angle;` fine.
Need group register.

Need create `engraving` plane. Material map. PlaneGeometry(9,2.2). Position (-8.5,3.08,-2.0). Rotation.x=-π/2. Maybe rotation.z? To orient text along bridge. Fine. Add. Register. It is a mesh. Good.

Need create `barrel_bridge` mesh. `makeBridgeMesh('barrel_bridge', capsuleShape(-12,-4,-4.2,0,1.8), 2.9, bridgeTopMat, bridgeSideMat);` But function creates mesh and adds? We'll write helper `createBridgeMesh(name, shape, y, topMat, sideMat)` returns mesh, sets position, cast/receive, scene.add, register. Need register inside? Could. But register needs parts. Fine. It can call registerPart. Good. Need name. Good.
Need `train_bridge` shape capsule(-0.5,-0.5,4.4,7,0.9), y=2.7. Add.
Need `balance_cock` shape capsule(6.5,1.0,10,3.0,1.3), y=3.7. Add.
Need `balance_cock_boss` cylinder at (10,3.85,3) radius1.0 height0.3. Add. Register.
Need maybe `third_bridge`? no.

Need create screws after bridges. Positions. Good.

Need create jewels. Need positions. Use arrays. For each. Good.

Need create `cannon_pinion`, `minute_wheel`, `minute_pinion`, `hour_wheel`. Use makeWheelMesh/Pinion. Positions:
cannonPinion = makePinionMesh('cannon_pinion',15,0.05,0.25,polishedSteelMat); pos (0,2.4,0).
minuteWheel = makeWheelMesh('minute_wheel',45,0.05,0.22,3,steelMat); pos (1.5,2.4,0).
minutePinion = makePinionMesh('minute_pinion',12,0.05,0.22,polishedSteelMat); pos (1.5,2.2,0).
hourWheel = makeWheelMesh('hour_wheel',48,0.05,0.22,3,steelMat); pos (0,2.2,0).
Need hour wheel radius1.2, at center. It may overlap cannon pinion? y diff. Good.
Need register all. Add.
Need motion phases. Define `const MOTION_PHASE = { cannon:0, minuteWheel: -Math.PI + Math.PI/45, minutePinion: -Math.PI, hourWheel: -2*Math.PI + Math.PI/48 };` Wait for cannon->minute wheel: cannon pinion N=15, minute wheel N=45. α=0. Driven minute wheel phase = -(0+π)+π/45. Good. Minute pinion drives hour wheel: α from minute wheel to center = π. Driven hour wheel phase = -(π+π)+π/48 = -2π+π/48. Driving minute pinion phase = -α + 2πk/12 = -π. Good. Use.
Need apply:
cannonPinion.rotation.y = s.minute + MOTION_PHASE.cannon;
minuteWheel.rotation.y = -s.minute/3 + MOTION_PHASE.minuteWheel;
minutePinion.rotation.y = -s.minute/3 + MOTION_PHASE.minutePinion;
hourWheel.rotation.y = s.hour + MOTION_PHASE.hourWheel;
Need check minute wheel angle: cannon drives minute wheel, cannon angle s.minute, ratio 15/45=1/3 opposite -> -s.minute/3. Good. Minute pinion same. Hour wheel driven by minute pinion 12/48=1/4 opposite -> -(-s.minute/3)/4 = s.minute/12 = s.hour. Good.
Need hands: minuteHand rotation = -s.minute; hourHand = -s.hour; secondHand = -s.second. Good.

Need create hands. `const minuteHand = new THREE.Mesh(createHandGeometry(8.5,0.42,1.2), bluedMat); minuteHand.position.set(0,3.25,0);` But geometry extends +x. Rotation around y. Add. Register. Hour at y=3.05. Second at (0,3.05,7). Add. Need maybe center cap cylinder at (0,3.35,0). Add. Register. Good.
Need second hand at fourth axis. Good.

Need create `crownGroup`, `stem`, `setting_lever`, `click`, `ratchet_wheel`. Good.
Need ratchet wheel at (-4.2,2.3,0). It may cover barrel bridge? barrel bridge y=2.9. Good.
Need click at (-1.2,2.5,2.8). Good.
Need setting lever at (14.5,1.2,-2.5). Good.
Need crown at (20.0,1.0,0). Stem from 18.3 to 12? `CylinderGeometry(0.32,0.32,6.5,16)` rotateZ, position (15.0,1.0,0) extends x 11.75..18.25. Good.
Need crown group position (20.0,1.0,0). Cylinder length2.2 along x extends 18.9..21.1. Good.
Need setting lever near stem. Good.

Need maybe `mainspring_barrel` label. Good.

Need create `arbor` at barrel axis. Cylinder height2.4 y=1.2. Add. Register. It may intersect ratchet. Fine.
Need `mainspring` at y=0.85. Add. Register. It rotates with barrel. Good.
Need `barrelWheel` at y=0.8. Mainspring y=0.85 inside. Good.

Need `barrelWheel` gear with spokes. Mainspring visible through holes. Good.

Need `centerWheel` etc. Add.

Need `escapeWheel` at y=2.4. `escapePinion` at y=2.0. Good.
Need `palletFork` at y=2.4. Good.
Need `balanceWheel` group at y=2.8. Hairspring y=3.05. Balance cock y=3.7. Good.

Need labels. Add after all. Use object refs. For `mainspring_barrel` label object barrelWheel. For `center_wheel` etc. For `pallet_fork` group. For `balance_wheel` group. For `crown` group. For `ratchet_wheel`. For `main_plate`. Good.
Need label offset. For small escape, 0.8. For balance 1.5. Good.

Need maybe `window.__watch.parts` includes labels? no.

Need potential issue: `parts` array includes `main_plate` with base position y=-0.6. Explode moves down. Good.
Need if `applyExplode` called with f=0, sets positions base. Good.
Need initial parts positions already base. Good.

Need `explode` function name conflicts with variable? no.

Need `const watch = { reset, step, state: getState, paused:false, explode, parts };` Type inference: `paused` boolean, but if we later set `watch.paused = true` from window any, okay. In loop `if (!watch.paused)`. Good.
Need `step` function name maybe conflicts with animation step variable. Use `advance`. But watch property step. Define `function advance(dt:number){...}`. Watch `step: advance`. Good.
Need `reset` function. Good.
Need `getState` function. Good.
Need `explode` function. Good.

Need `window.__watch = watch;` and maybe `window.__watch.parts = parts` already. Good.

Need `window.__scene = scene;` etc. Do after creation. Good.

Need `window.__ready` after first frame. Good.

Need `renderer.setAnimationLoop` callback. Need `const clock = new THREE.Clock();` before. Good.

Need `controls.update()` each frame. Good.

Need `renderer.render(scene,camera);` Good.

Need maybe `renderer.info.autoReset` no.

Need final code length maybe 1000 lines. Fine. Need ensure no syntax errors. Let's draft carefully.

Let's write code in final. But before final, let's mentally compile.

Top:
```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const body = document.body;
body.style.margin = '0';
...
```
Need `document.body` maybe null? In browser script body exists. TS `document.body` type HTMLElement. Good.

Renderer:
```ts
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);
```
Need `powerPreference` type maybe string literal accepted. Good.

Scene:
```ts
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050505);
const camera = new THREE.PerspectiveCamera(38, window.innerWidth/window.innerHeight, 0.1, 200);
camera.position.set(0, 36, 30);
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0,0,2);
...
```
Need `controls.maxPolarAngle = Math.PI * 0.49;` Good.

Expose:
```ts
(window as any).__scene = scene;
...
```
Good.

Environment:
```ts
const pmrem = new THREE.PMREMGenerator(renderer);
pmrem.compileCubemapShader();
const envScene = new RoomEnvironment();
const envRT = pmrem.fromScene(envScene, 0.04);
scene.environment = envRT.texture;
```
`compileCubemapShader` exists? PMREMGenerator has compileCubemapShader. Yes. Could omit. Use only fromScene. Good.
Need `envScene` maybe type RoomEnvironment extends Scene. Good.

Lights. Good.

Textures functions. Need define before materials. Good.

Potential TS issue: `CanvasRenderingContext2D` `ctx.filter` not. Avoid.
`ctx.createLinearGradient` etc.

`makeGenevaTexture`:
```ts
function makeGenevaTexture(): THREE.CanvasTexture {
 const c = document.createElement('canvas'); c.width=1024; c.height=1024;
 const ctx = c.getContext('2d')!;
 ctx.fillStyle = '#b58a3c'; ctx.fillRect(0,0,1024,1024);
 for (let i=-1024;i<2048;i+=72) {
   const g = ctx.createLinearGradient(i,0,i+72,1024);
   g.addColorStop(0,'rgba(255,230,170,0.20)');
   g.addColorStop(0.45,'rgba(120,80,20,0.12)');
   g.addColorStop(1,'rgba(255,240,200,0.16)');
   ctx.strokeStyle = g; ctx.lineWidth=38; ctx.beginPath(); ctx.moveTo(i,-100); ctx.lineTo(i+1124,1124); ctx.stroke();
 }
 // fine lines
 ctx.globalAlpha=0.18; ctx.strokeStyle='#fff2c0'; ctx.lineWidth=1;
 for (let i=-1024;i<2048;i+=18){...}
 ctx.globalAlpha=1;
 const tex = new THREE.CanvasTexture(c);
 tex.wrapS=tex.wrapT=THREE.RepeatWrapping;
 tex.repeat.set(0.18,0.18);
 tex.colorSpace=THREE.SRGBColorSpace;
 tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
 return tex;
}
```
Need gradient as strokeStyle accepts CanvasGradient. Good.
Perlage:
```ts
function makePerlageTexture(): THREE.CanvasTexture {
 const c=...; ctx.fillStyle='#b9bcc0'; fillRect;
 for (let y=-48; y<1072; y+=48) {
  const off = (Math.round(y/48)%2)*24;
  for (let x=-48; x<1072; x+=48) {
    const cx=x+off, cy=y;
    const g=ctx.createRadialGradient(cx-8,cy-8,2,cx,cy,30);
    g.addColorStop(0,'rgba(255,255,255,0.35)');
    g.addColorStop(0.55,'rgba(150,155,160,0.18)');
    g.addColorStop(0.82,'rgba(70,75,80,0.22)');
    g.addColorStop(1,'rgba(210,215,220,0.05)');
    ctx.fillStyle=g; ctx.beginPath(); ctx.arc(cx,cy,30,0,Math.PI*2); ctx.fill();
    ctx.strokeStyle='rgba(80,85,90,0.18)'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.arc(cx,cy,25,0,Math.PI*2); ctx.stroke();
  }
 }
 const tex=...; wrap repeat; repeat.set(2.2,2.2); colorSpace; anisotropy.
 return tex;
}
```
Need `ctx.arc` etc.

Text texture:
```ts
function makeTextTexture(text:string): THREE.CanvasTexture {
 const c=document.createElement('canvas'); c.width=1024;c.height=256;
 const ctx=c.getContext('2d')!;
 ctx.clearRect(0,0,1024,256);
 ctx.font='700 62px Arial, sans-serif';
 ctx.textAlign='center'; ctx.textBaseline='middle';
 ctx.fillStyle='rgba(35,22,8,0.88)';
 ctx.fillText(text,512,128);
 const tex=...; tex.colorSpace=THREE.SRGBColorSpace; tex.anisotropy=...
 return tex;
}
```
Need maybe letter spacing not.

Materials:
```ts
const genevaTex = makeGenevaTexture();
const perlageTex = makePerlageTexture();
const steelMat = new THREE.MeshPhysicalMaterial({color:0xbfc4c9, metalness:1.0, roughness:0.24, clearcoat:0.25, clearcoatRoughness:0.2, envMapIntensity:1.25});
...
```
Need `MeshPhysicalMaterial` `envMapIntensity` accepted. Good.
`polishedSteelMat` roughness0.12.
`brassMat` color0xc9a24a metalness1 roughness0.3.
`goldMat` color0xd4af37 metalness1 roughness0.22.
`bluedMat` color0x17356f metalness0.95 roughness0.22, side DoubleSide? For screws maybe not. Could set side DoubleSide only for hairspring separate material. Use `bluedMat` side FrontSide. `hairspringMat = bluedMat.clone(); hairspringMat.side=THREE.DoubleSide;` But clone type MeshPhysicalMaterial. Good.
`rubyMat` physical.
`darkMat` standard.
`plateTopMat` physical map perlage.
`plateSideMat` physical color0x9aa0a6 metalness1 roughness0.3.
`bridgeTopMat` physical map geneva.
`bridgeSideMat` physical color0xd4af37 metalness1 roughness0.16.
`mainspringMat` steel maybe.
Need `springSteelMat` maybe steelMat.
Need `engravingMat` MeshBasicMaterial map text, transparent, depthWrite false, polygonOffset.
Need `groundMat`.

Potential issue: `MeshPhysicalMaterial` with `map` and `metalness` color. Good.

Helper functions:
`registerPart`.
`makeGearGeometry`.
`makeSpiralGeometry`.
`updateSpiralGeometry`.
`capsuleShape`.
`createBridgeMesh`.
`makeWheelMesh`, `makePinionMesh`.
`createScrew`.
`addJewel`.
`createHandGeometry`.
`addLabel`.
Need `addLabel` uses labelLayer defined before. Define labelLayer before helper? We can create labelLayer early after body. Good.
Need `parts` array before register. Define early.

Let's order:
- renderer/scene/camera/controls/env/lights
- textures/materials
- parts array, labelLayer, labels array
- helper functions
- create parts
- labels
- state/functions
- watch/events/loop

Need `registerPart` uses parts. Good.

Need `makeGearGeometry` uses THREE only. Good.

Need `createBridgeMesh` uses registerPart and materials passed. Good.

Need `makeWheelMesh` uses createGearGeometry. Good.

Need `createScrew` uses bluedMat/darkMat defined. Good.

Need `addJewel` uses rubyMat/goldMat. Good.

Need `createHandGeometry` uses THREE. Good.

Need `addLabel` uses labelLayer. Good.

Need create parts sequentially. Let's list variables needed in applyState:
barrelWheel, centerWheel, centerPinion, thirdWheel, thirdPinion, fourthWheel, fourthPinion, escapeWheel, escapePinion, palletFork, balanceWheel, mainspring, cannonPinion, minuteWheel, minutePinion, hourWheel, minuteHand, hourHand, secondHand.
Also hairspringGeo for update.
Need `balanceWheel` group. Good.
Need `palletFork` group.
Need `mainspring` mesh.
Need `hairspringGeo` const.
Need `PHASE`, `MOTION_PHASE`, `PALLET_BASE`.
Need `P` positions.
Need `TRAIN` data.
Need `getState` uses TRAIN. Good.

Let's define constants before create:
```ts
const MODULE = 0.1;
const TRAIN = {
 barrel: { teeth:72, pinion:0, radius:3.6, pinionRadius:0 },
 center: { teeth:80, pinion:12, radius:4.0, pinionRadius:0.6 },
 third: { teeth:75, pinion:10, radius:3.75, pinionRadius:0.5 },
 fourth: { teeth:80, pinion:10, radius:4.0, pinionRadius:0.5 },
 escape: { teeth:15, pinion:8, radius:0.75, pinionRadius:0.4 }
};
const P = {
 barrel: new THREE.Vector2(-4.2,0),
 center: new THREE.Vector2(0,0),
 third: new THREE.Vector2(2.6223,3.6570),
 fourth: new THREE.Vector2(0,7),
 escape: new THREE.Vector2(4.4,7),
 pallet: new THREE.Vector2(7.2,5),
 balance: new THREE.Vector2(10,3)
};
```
Need type of TRAIN inferred. Good.
Need `const angleBetween = (a:THREE.Vector2,b:THREE.Vector2)=>Math.atan2(b.y-a.y,b.x-a.x);` Define before PHASE. Good.
PHASE:
```ts
const PHASE = {
 barrelWheel: 0,
 centerPinion: -(angleBetween(P.barrel,P.center)+Math.PI)+Math.PI/12,
 centerWheel: -angleBetween(P.center,P.third),
 thirdPinion: -(angleBetween(P.center,P.third)+Math.PI)+Math.PI/10,
 thirdWheel: -angleBetween(P.third,P.fourth),
 fourthPinion: -(angleBetween(P.third,P.fourth)+Math.PI)+Math.PI/10,
 fourthWheel: -angleBetween(P.fourth,P.escape),
 escapePinion: -(angleBetween(P.fourth,P.escape)+Math.PI)+Math.PI/8,
 escapeWheel: 0
};
```
Need `angleBetween` returns number. Good.
`const PALLET_BASE = -angleBetween(P.pallet,P.escape);` Wait angleBetween(pallet,escape)=α. Rotation base = -α. Good.
`const MOTION_PHASE = {...}` after positions. Good.

Need create barrel:
```ts
const barrelWheel = makeWheelMesh('mainspring_barrel', TRAIN.barrel.teeth, MODULE, 0.45, 6, steelMat);
barrelWheel.position.set(P.barrel.x, 0.8, P.barrel.y);
barrelWheel.userData = { ...TRAIN.barrel };
scene.add(barrelWheel); registerPart(barrelWheel,'mainspring_barrel', new THREE.Vector3(-1,0.15,0), 8);
```
But `registerPart` sets name same. Good. Need `barrelWheel.userData` before register; register adds base. Good.
Need `barrelWheel` type Mesh. `makeWheelMesh` returns THREE.Mesh<THREE.ExtrudeGeometry, THREE.Material>? If function returns `THREE.Mesh` generic default. Good.
Need `barrelWheel.userData = { ...TRAIN.barrel };` Type any. Good.

Mainspring:
```ts
const mainspringGeo = makeSpiralGeometry(0.7,3.2,5,0.16,0.05,300);
updateSpiralGeometry(mainspringGeo,0.7,3.2,5,0.16,0.05,300,0,0);
const mainspring = new THREE.Mesh(mainspringGeo, steelMat);
mainspring.name='mainspring'; mainspring.position.set(P.barrel.x,0.86,P.barrel.y); ...
```
Need steelMat side? For ribbon, FrontSide may show only top. Use `springMat = steelMat.clone(); springMat.side=THREE.DoubleSide;` Define. Good.
Need mainspring cast/receive. Register.
Arbor:
```ts
const arbor = new THREE.Mesh(new THREE.CylinderGeometry(0.34,0.34,2.4,20), polishedSteelMat);
arbor.position.set(P.barrel.x,1.2,P.barrel.y); ...
```
Register.

Center:
```ts
const centerWheel = makeWheelMesh('center_wheel',80,MODULE,0.35,5,steelMat);
centerWheel.position.set(P.center.x,1.2,P.center.y);
centerWheel.userData={...TRAIN.center};
...
const centerPinion = makePinionMesh('center_pinion',12,MODULE,0.35,polishedSteelMat);
centerPinion.position.set(P.center.x,0.8,P.center.y);
...
```
Need centerPinion at y=0.8. Good.
Third etc.
Need escape.
Need `escapeWheel` userData. Good.

Need maybe barrel wheel no pinion. Good.

Need motion works after train. Good.

Need `palletFork` group. Create with helper? We'll manually.
```ts
const palletFork = new THREE.Group();
palletFork.name='pallet_fork';
palletFork.position.set(P.pallet.x,2.4,P.pallet.y);
const palletBody = new THREE.Mesh(new THREE.BoxGeometry(2.2,0.16,0.32), steelMat);
palletBody.position.set(0.9,0,0); palletFork.add(palletBody);
...
scene.add(palletFork); registerPart(palletFork,'pallet_fork', new THREE.Vector3(P.pallet.x,0.2,P.pallet.y).normalize(), 7);
```
Need direction vector from origin to pallet. Use new Vector3(P.pallet.x,0.2,P.pallet.y).normalize. Good.
Need pallet stones ruby. Add. Names not parts. Good.
Need group rotation set in apply. Good.

Balance:
```ts
const balanceWheel = new THREE.Group();
balanceWheel.name='balance_wheel';
balanceWheel.position.set(P.balance.x,2.8,P.balance.y);
const rim = new THREE.Mesh(new THREE.TorusGeometry(5.0,0.32,16,80), polishedSteelMat);
rim.rotation.x = Math.PI/2; balanceWheel.add(rim);
for (let i=0;i<3;i++){ const arm = new THREE.Mesh(new THREE.BoxGeometry(4.8,0.12,0.22), steelMat); arm.rotation.y = i*Math.PI*2/3; balanceWheel.add(arm); }
for (let i=0;i<8;i++){ ... }
scene.add(balanceWheel); registerPart(...);
```
Need arms box length4.8 centered, extends both sides. Fine. Screws quaternion. Need `const radial = new THREE.Vector3(Math.cos(a),0,Math.sin(a));` `screw.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), radial);` Good. `screw.position.set(Math.cos(a)*5.0,0,Math.sin(a)*5.0);` Add. Names. Good.
Need balance staff separate. Add.
Hairspring:
```ts
const hairspringGeo = makeSpiralGeometry(0.55,3.2,3.5,0.035,0.018,260);
updateSpiralGeometry(...0,0);
const hairspringMat = bluedMat.clone(); hairspringMat.side=THREE.DoubleSide;
const hairspring = new THREE.Mesh(hairspringGeo, hairspringMat);
hairspring.position.set(P.balance.x,3.05,P.balance.y); ...
```
Register. Good.
Need `hairspringGeo` used in apply. Good.

Balance cock:
`const balanceCock = createBridgeMesh('balance_cock', capsuleShape(6.5,1.0,10,3.0,1.3), 3.7, bridgeTopMat, bridgeSideMat);` createBridgeMesh adds/registers. Good.
Boss:
```ts
const balanceCockBoss = new THREE.Mesh(new THREE.CylinderGeometry(1.0,1.0,0.3,32), bridgeSideMat);
balanceCockBoss.position.set(P.balance.x,3.85,P.balance.y); ...
```
Register.
Stud:
```ts
const stud = new THREE.Mesh(new THREE.CylinderGeometry(0.18,0.18,0.5,16), bluedMat);
stud.position.set(P.balance.x-3.2,3.25,P.balance.y); // 6.8
```
Register.

Need barrel bridge/train bridge. Create before screws. Good.

Need main plate. Create before? Doesn't matter. But labels. Good.

Need `seconds_track` group. Good.

Need crown etc.

Need screws. Use createScrew. Need names unique. Good.

Need jewels. Use addJewel. Need 17. Let's list with positions:
1 barrel top: (P.barrel.x,2.55,P.barrel.y)
2 center top: (0,2.75,0)
3 center bottom: (0,0.12,0)
4 third top: (P.third.x,2.75,P.third.y)
5 third bottom: (P.third.x,0.12,P.third.y)
6 fourth top: (0,2.95,7)
7 fourth bottom: (0,0.12,7)
8 escape top: (4.4,2.95,7)
9 escape bottom: (4.4,0.12,7)
10 pallet top: (7.2,2.95,5)
11 pallet bottom: (7.2,0.12,5)
12 balance top: (10,4.15,3)
13 balance bottom: (10,0.12,3)
14 minute wheel top: (1.5,2.75,0)
15 hour wheel top: (0,2.55,0) conflict with center top? center top y2.75, hour y2.55. Fine.
16 ratchet top: (-4.2,2.65,0)
17 click pivot: (-1.2,2.65,2.8)
Need names jewel_1...17. Good. Some top jewels may be under bridges. Fine.

Need create `main_plate` before jewels? no.

Need create `engraving` after barrel bridge. Good.

Need create labels after all. Use addLabel. Need label for `main_plate` maybe. Good.

Need state functions after all. Need `getState` uses TRAIN. Good.

Need applyState uses `hairspringGeo` and update. Good.

Need `updateHairspring` function:
```ts
function updateHairspring(angle:number){
 updateSpiralGeometry(hairspringGeo,0.55,3.2,3.5,0.035,0.018,260,angle,0.07*Math.sin(angle*2.0));
}
```
Wait breathe parameter passed. In update function r += breathe * sin(pi*t) * sin(angleOffset*2). If breathe already includes sin, double. Better pass `0.08` and function uses sin(angleOffset*2). Let's define updateSpiralGeometry breathe as amplitude, and inside `const radialBreathe = breathe * Math.sin(Math.PI*t) * Math.sin(angleOffset*2.0);`. Then call with 0.08. Good.
Need hairspring angle offset inner rotates. Good.
Need `updateSpiralGeometry` for mainspring with breathe0. Good.

Need applyState:
```ts
function applyState(s: WatchState): void {
 barrelWheel.rotation.y = s.barrel + PHASE.barrelWheel;
 ...
 mainspring.rotation.y = s.barrel;
 ...
 palletFork.rotation.y = PALLET_BASE + s.pallet;
 balanceWheel.rotation.y = s.balance;
 ...
 updateHairspring(s.balance);
}
```
Need `mainspring` rotation around y at its position. Good.
Need `hairspring` mesh rotation 0. Good.
Need `cannonPinion` etc.
Need `minuteHand.rotation.y = -s.minute;` etc.
Need maybe `secondHand.rotation.y = -s.second;`.
Need `hourHand.rotation.y = -s.hour;`.
Need `balanceWheel.rotation.y = s.balance;` group.
Need `palletFork.rotation.y = PALLET_BASE + s.pallet;`.
Need `escapeWheel.rotation.y = s.escape + PHASE.escapeWheel;` etc.
Need `barrelWheel` etc.
Need `centerPinion` etc.
Need `thirdWheel` etc.
Need `fourthWheel` etc.
Need `escapePinion`.
Need `cannonPinion` etc.
Need `minuteWheel`, `minutePinion`, `hourWheel`.
Need `mainspring` maybe if it is inside barrel and rotates. Good.
Need `hairspring` update.

Need `getState`:
```ts
interface WatchState { t:number; balance:number; pallet:number; escape:number; fourth:number; third:number; center:number; barrel:number; second:number; minute:number; hour:number; }
function getState(): WatchState {
 const k = Math.floor(5*t);
 const tau = k/5;
 const balance = 1.2*Math.PI*Math.sin(2*Math.PI*2.5*t);
 const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
 const escape = -k * 2*Math.PI/30;
 const fourth = 2*Math.PI*tau/60;
 const third = -fourth * TRAIN.fourth.pinion / TRAIN.third.teeth;
 const center = 2*Math.PI*tau/3600;
 const barrel = -center * TRAIN.center.pinion / TRAIN.barrel.teeth;
 return { t, balance, pallet, escape, fourth, third, center, barrel, second: fourth, minute: center, hour: center/12 };
}
```
Need `k % 2 === 0` for negative? t likely >=0. Could use `((k % 2)+2)%2===0`. Use robust:
`const even = ((k % 2) + 2) % 2 === 0;`
Good.
Need `t` variable `let t=0;`.
Need `advance(dt){ t += dt; }`.
Need `reset(){ t=0; applyState(getState()); }`.
Need `explode` function uses `applyExplode`.
Need watch object:
```ts
const watch = {
 reset,
 step: advance,
 state: getState,
 paused: false,
 explode,
 parts
};
(window as any).__watch = watch;
```
Need `explode` function name. Good.
Need `parts` array. Good.

Need event listeners:
```ts
function toggleExplode(){ explodeTarget = explodeTarget > 0.5 ? 0 : 1; }
window.addEventListener('keydown', (event: KeyboardEvent) => { if (event.key === 'e' || event.key === 'E') { toggleExplode(); } });
button.addEventListener('click', toggleExplode);
```
Need button created earlier. Good.

Need animation loop:
```ts
const clock = new THREE.Clock();
let firstFrame = true;
const projected = new THREE.Vector3();
renderer.setAnimationLoop(() => {
 const rawDelta = clock.getDelta();
 if (!watch.paused) advance(Math.min(rawDelta, 1/30));
 if (Math.abs(explodeTarget-explodeCurrent) > 0.0005) { ... }
 const s = getState();
 applyState(s);
 // labels
 for (const label of labels) { ... }
 controls.update();
 renderer.render(scene,camera);
 if (firstFrame) { (window as any).__ready = true; firstFrame=false; }
});
```
Need `watch.paused` property. Good.
Need `explodeCurrent` update before applyState? applyExplode sets positions. Good.
Need if explode animation changes, applyExplode. Good.
Need labels use `label.object.getWorldPosition(projected);` But if object is mesh with rotation, position. Good. Add offset. `projected.y += label.offsetY;`.
Need `projected.project(camera);` Then check `projected.z > 1` etc. Good.
Need `label.el.style.display = ...`. Good.
Need `label.el.style.left = `${x}px`;` etc.
Need `controls.update();`.
Need `renderer.render`.
Need first frame. Good.

Need onResize:
```ts
window.addEventListener('resize', () => {
 camera.aspect = window.innerWidth/window.innerHeight;
 camera.updateProjectionMatrix();
 renderer.setSize(window.innerWidth, window.innerHeight);
});
```
Good.

Need maybe `window.__ready` initial false? Not required. Could set `(window as any).__ready = false;` before loop. Fine.

Need potential issue: `label.el` type HTMLDivElement. Good.

Need `addLabel`:
```ts
interface LabelEntry { el: HTMLDivElement; object: THREE.Object3D; offsetY: number; }
const labels: LabelEntry[] = [];
function addLabel(text:string, object:THREE.Object3D, offsetY=1.0): void {
 const el=document.createElement('div'); el.textContent=text; el.style.cssText=...; labelLayer.appendChild(el); labels.push({el,object,offsetY});
}
```
Need labelLayer created. Good.

Need `button` created:
```ts
const button = document.createElement('button');
button.textContent='Explode (E)';
button.style.cssText='...';
document.body.appendChild(button);
```
Good.

Need `labelLayer` style. Good.

Need `body` style. Good.

Need create `ground` plane. Add. Good.

Need `scene.add(key.target)`. Good.

Need `pmrem` maybe dispose after? no.

Need `RoomEnvironment` import. Good.

Potential TS issue: `renderer.capabilities.getMaxAnisotropy()` returns number. Good.
Potential TS issue: `texture.anisotropy = renderer.capabilities.getMaxAnisotropy();` Good.
Potential TS issue: `ctx.createLinearGradient` returns CanvasGradient. `ctx.strokeStyle = g;` accepted. Good.
Potential TS issue: `ctx.fillStyle = g;` accepted.
Potential TS issue: `new THREE.Shape(pts)` constructor expects Vector2[]? In @types/three, Shape constructor `(points?: Vector2[])`. Good.
Potential TS issue: `shape.holes.push(path)` holes type Path[]. Good.
Potential TS issue: `new THREE.ExtrudeGeometry(shape, options)` options type `ExtrudeGeometryOptions`. `bevelSegments`, `curveSegments` accepted. Good.
Potential TS issue: `geometry.rotateX` returns this. Good.
Potential TS issue: `geometry.translate` returns this. Good.
Potential TS issue: `new THREE.BufferAttribute(positions,3)` positions Float32Array. Good.
Potential TS issue: `geometry.setIndex(indices)` indices number[]. Good.
Potential TS issue: `geometry.getAttribute('position') as THREE.BufferAttribute` okay.
Potential TS issue: `pos.setXYZ` exists. Good.
Potential TS issue: `mesh.quaternion.setFromUnitVectors` exists. Good.
Potential TS issue: `new THREE.CylinderGeometry` etc.
Potential TS issue: `new THREE.MeshPhysicalMaterial({ transmission: 0.7, thickness: 0.5, ior: 1.76, ...})` accepted.
Potential TS issue: `MeshPhysicalMaterial` `clearcoat` etc. Good.
Potential TS issue: `MeshStandardMaterial` `envMapIntensity`? MeshStandardMaterial has envMapIntensity. Good.
Potential TS issue: `scene.environment = envRT.texture;` Good.
Potential TS issue: `pmrem.fromScene(envScene, 0.04)` second param sigma. Good.
Potential TS issue: `new RoomEnvironment()` maybe requires renderer? If type constructor has optional renderer? If requires, TS error. Let's verify. In three examples, RoomEnvironment constructor signature `constructor( renderer = null )`? I recall older versions: `class RoomEnvironment extends Scene { constructor() { super(); ... } }`. In r152 maybe `constructor( renderer )`? Let's search memory: three.js examples/jsm/environments/RoomEnvironment.js:
```
class RoomEnvironment extends Scene {
 constructor() {
  super();
  const geometry = new BoxGeometry();
  geometry.deleteAttribute('uv');
  const roomMaterial = new MeshStandardMaterial({ side: BackSide });
  const boxMaterial = new MeshStandardMaterial();
  const mainLight = new PointLight(0xffffff, 5.0, 0, 2);
  ...
 }
}
```
No args. Good.
Potential TS issue: `OrbitControls` import. Good.

Need maybe `THREE.PMREMGenerator` `fromScene` returns WebGLRenderTarget. Good.

Need `renderer.outputColorSpace` property exists. Good.

Need `THREE.SRGBColorSpace` exists. Good.

Need `THREE.ACESFilmicToneMapping` exists. Good.

Need `THREE.PCFSoftShadowMap` exists. Good.

Need `THREE.DoubleSide` etc.

Need `MeshPhysicalMaterial` `side` property. Good.

Need `geometry.computeVertexNormals()` after setIndex. Good.

Need `updateSpiralGeometry` uses `geo.getAttribute('position')` returns BufferAttribute | InterleavedBufferAttribute. Cast. `pos.needsUpdate = true;` property exists on BufferAttribute. Good.
Need `geo.computeVertexNormals();` Good.

Need `makeSpiralGeometry` indices orientation. Fine.

Need `capsuleShape` uses `new THREE.Shape(pts)`. Good.

Need `createBridgeMesh`:
```ts
function createBridgeMesh(name:string, shape:THREE.Shape, y:number, topMat:THREE.Material, sideMat:THREE.Material): THREE.Mesh {
 const geo = new THREE.ExtrudeGeometry(shape, { depth:0.35, bevelEnabled:true, bevelSegments:2, steps:1, bevelSize:0.12, bevelThickness:0.08, curveSegments:24 });
 geo.rotateX(Math.PI/2);
 geo.translate(0,0.175,0);
 const mesh = new THREE.Mesh(geo, [topMat, sideMat]);
 mesh.name=name; mesh.position.y=y; mesh.castShadow=true; mesh.receiveShadow=true;
 scene.add(mesh); registerPart(mesh,name,new THREE.Vector3(mesh.position.x,0.2,mesh.position.z).normalize(),7);
 return mesh;
}
```
But mesh.position.x/z are 0 because shape coordinates are in geometry, not mesh position. Ah! Bridge shape coordinates are absolute x,z in geometry. Mesh position only y. So explode direction from mesh.position (0,y,0) would be up, not radial. Need compute centroid of shape? We can pass explode direction or use shape center. For bridge, we can set mesh.position.x/z = 0 and geometry has absolute coords. To explode radially, need direction based on shape centroid. Could compute bounding box center of geometry after creation. Use `geo.computeBoundingBox(); const center = new THREE.Vector3(); geo.boundingBox!.getCenter(center);` Then direction = new Vector3(center.x,0.2,center.z).normalize(). But geometry coordinates absolute. Good. Use. Need `geo.boundingBox` maybe null; compute. Use `geo.computeBoundingBox(); const bb=geo.boundingBox!; const center=new THREE.Vector3(); bb.getCenter(center);`. Then register with dir. Good. Mesh position y only. Base position (0,y,0). Explode moves mesh position by dir*dist, geometry stays absolute. That moves bridge radially. Good. But if geometry coordinates absolute and mesh position moves, okay.
Need for bridge name. Good.
Need for balanceCockBoss etc direct positions. Good.

Need `makeWheelMesh` geometry centered at origin. Mesh position axis. Good.
Need `makePinionMesh`. Good.

Need `createScrew` group position. Good.
Need `addJewel` direct. Good.

Need main plate geometry centered at origin. Mesh position y. Explode custom down. Good.

Need `movement_ring` torus centered. Position y. Explode radial? At origin, direction up if not custom. Could pass custom (0,0.2,1)? But ring at center. Not important. Maybe don't register? Requirement parts at least 40; can register with custom up. Fine.

Need `seconds_track` group position (0,2.9,7). Register radial. Good.

Need `engraving` plane position. Register radial. Good.

Need `barrel_bridge` geometry absolute. Good.
Need `train_bridge` geometry absolute. Good.
Need `balance_cock` geometry absolute. Good.

Need `mainspring` geometry centered at origin, mesh position barrel. Good.
Need `hairspring` geometry centered, mesh position balance. Good.

Need `palletFork` group position. Good.
Need `balanceWheel` group position. Good.

Need `crownGroup` group position. Good.
Need `stem` mesh position. Good.
Need `settingLever` group position. Good.
Need `click` group position. Good.
Need `ratchetWheel` mesh position. Good.

Need labels for `barrelWheel` etc. For bridge labels? no.

Need `parts` includes `mainspring_barrel` etc. Good.

Need `window.__watch.parts` array. Good.

Need `window.__watch` maybe before `parts` fully populated? We set after. Good.

Need `window.__ready` after first frame. Good.

Potential issue: `registerPart` called with `new THREE.Vector3(mesh.position.x,0.2,mesh.position.z).normalize()` for bridge where mesh.position.x=0,z=0 -> zero vector normalize -> (0,0,0). Need custom from geometry center. We'll implement in createBridgeMesh. For other direct at origin (center wheel) register with no dir -> helper computes from position x,z zero -> up. Good.

Need `registerPart` if dir passed zero? It normalizes? We'll handle:
```ts
function registerPart(obj: THREE.Object3D, name: string, explodeDir?: THREE.Vector3, distance=7): void {
 obj.name = name;
 const base = obj.position.clone();
 obj.userData.basePosition = base;
 let dir = explodeDir ? explodeDir.clone() : new THREE.Vector3(base.x, 0.15, base.z);
 if (dir.lengthSq() < 1e-8) dir.set(0,1,0); else dir.normalize();
 obj.userData.explodeDir = dir;
 obj.userData.explodeDistance = distance;
 parts.push(obj);
}
```
Need if explodeDir passed (0,-1,0) length1. Good.
Need if base.y? For direction radial ignore y. Good.

Need `applyExplode` uses `part.userData.explodeDistance as number`. Good.

Need `explode` function:
```ts
function explode(f: number): void {
 const clamped = Math.min(1, Math.max(0, f));
 explodeCurrent = clamped;
 explodeTarget = clamped;
 applyExplode(clamped);
}
```
Need `explodeCurrent` declared before function. Use `let explodeCurrent=0; let explodeTarget=0;` before. Good.

Need `toggleExplode` uses target. Good.

Need `reset` maybe also reset explode? No.

Need `state` returns angles not wrapped. Good.

Need `advance` if dt large. Good.

Need `paused` property in watch. Good.

Need `window.__watch` maybe type any. Good.

Need `window.__ready` after first frame. Good.

Need maybe `window.__watch.parts` array includes objects with unique names. Check duplicates:
- mainspring_barrel, mainspring, arbor, center_wheel, center_pinion, third_wheel, third_pinion, fourth_wheel, fourth_pinion, escape_wheel, escape_pinion, pallet_fork, balance_wheel, hairspring, balance_cock, balance_cock_boss, stud, crown, stem, setting_lever, click, ratchet_wheel, cannon_pinion, minute_wheel, minute_pinion, hour_wheel, minute_hand, hour_hand, second_hand, main_plate, movement_ring, seconds_track, barrel_bridge, train_bridge, engraving, screws 1-8, jewels 1-17, chatons 1-17, balance_staff, center_cap. Unique. Good.
Need `crown` group name. Good.
Need `mainspring_barrel` wheel name. Good.
Need `mainspring` mesh. Good.
Need `arbor`. Good.
Need `balance_cock` bridge. Good.
Need `stud`. Good.
Need `crown`. Good.
Need `stem`. Good.
Need `setting_lever`. Good.
Need `click`. Good.
Need `ratchet_wheel`. Good.
Need `cannon_pinion`, `hour_wheel`, `minute_wheel`. Good.
Need 17 jewels. Good.
Need main plate and bridges. Good.
Need screws. Good.
At least 40 meshes: yes.

Need maybe `parts` includes groups and meshes. Each unique. Good.

Need "mainspring_barrel, mainspring, arbor, center_wheel..." all in parts. Good.
Need "their pinions" center_pinion etc. Good.
Need "balance_wheel, hairspring, balance_cock, stud". Good.
Need "crown, stem, setting_lever, click, ratchet_wheel". Good.
Need "cannon_pinion, hour_wheel, minute_wheel". Good.
Need "17 jewels named jewel_1 ... jewel_17". Good.
Need "main plate and bridges, screws". Good.

Need "Metal parts in brass or steel (metalness with environment map)" yes.
Need "jewels red" yes.
Need "Geneva stripes on bridges" yes.
Need "perlage on main plate" yes.
Need "polished bevels" yes.
Need "gilded or rhodium-plated plates" yes.
Need "heat-blued screws with slotted heads" yes.
Need "steel wheels and pinions polished" yes.
Need "golden chatons" yes.
Need "translucent red jewels" yes.
Need "blued hairspring thin flat spiral" yes.
Need "engraved text" yes.
Need "wheels with spokes" yes.
Need "balance wheel with screws" yes.
Need "hairspring attached to stud" yes (outer end near stud).
Need "lighting studio macro key fill rim dark background" yes.
Need "shallow DOF welcome" optional not.
Need "camera frames from above/front close enough" yes.
Need "orbit controls" yes.
Need "text label near each main part" yes.
Need "no external assets" yes.

Need "explode(0) distance between axes equals radius+pinionRadius". Our positions exact. But note wheel/pinion y different. Distance in x-z exact. Good.
Need "Each wheel drives PINION of next; meshing wheels opposite." State formulas. Good.
Need "escape wheel turns once per 6s, 10/min" state escape -k*2π/30. k beats 5/s -> per second -5*2π/30=-π/3 rad/s -> full turn 6s. Good.
Need "whole train moves in small jumps 5/s" state uses tau. Good.
Need "balance passes 0 at each beat" yes.
Need "pallet flips each beat" yes.
Need "hairspring breathes" update.
Need "cannon pinion, minute wheel, hour wheel 12:1" yes.
Need "reset sets t=0 and every angle 0" t=0; pallet 0.2 per formula. Could maybe set a separate offset? No.
Need "step(dt) advances t by dt for any dt including large" yes.
Need "state returns exact formulas" yes.
Need "paused true render loop must not call step" yes.
Need "explode(f) applies at once (only E and button animate)" yes.
Need "movement starts assembled and running" yes.
Need "E and button animate" yes.
Need "render loop calls step(min(delta,1/30)) when not paused" yes.
Need "Rotate every wheel, pinion, fork, balance, hands with angles from state" yes.
Need "After first frame __ready true" yes.

Potential issue: `pallet(t) = 0.2 * (k even ? 1 : -1)` at t=0 k=0 even -> +0.2. Our apply uses base + s.pallet. Good.
Potential issue: `balance(t)` amplitude 1.2π = 216°. Good.
Potential issue: `escape(t) = -k * 2π/30`. Good.
Potential issue: `fourth(t) = 2π * tau /60`. Good.
Potential issue: `third(t) = -fourth * fourth.pinion / third.teeth`. Good.
Potential issue: `center(t)=2π*tau/3600`. Good.
Potential issue: `barrel(t)=-center * center.pinion / barrel.teeth`. Good.
Potential issue: `second=fourth, minute=center, hour=minute/12`. Good.

Need maybe `state()` returns t. Good.

Need maybe `reset()` should set every angle to 0 including pallet? But formula says pallet at t=0 0.2. If tests call reset then state().pallet maybe expect 0.2? They might expect formula. We follow formula. Could set t=0 and apply. Good.

Need maybe `explode(f)` should not animate. Our function sets current/target and apply. Good. But if called while animation, stops. Good.

Need maybe E key should animate between assembled and exploded. Our toggle target. Good.

Need maybe button text. Good.

Need `window.__watch.paused` can be set. Good.

Need maybe expose `__watch` before first frame. Good.

Need maybe `window.__ready` false initially. We can set `(window as any).__ready = false;` before loop. Good.

Need final answer only code block. Good.

Let's consider if `RoomEnvironment` import path and PMREM with no renderer. Good.

Potential issue: `PMREMGenerator.fromScene` with RoomEnvironment may need `envScene` not added to scene. Fine.

Potential issue: `renderer.setAnimationLoop` with `controls.update()` and labels. Good.

Potential issue: `shadowMap` with many meshes. Fine.

Potential issue: `MeshPhysicalMaterial` transmission with `transparent` and shadows. Fine.

Potential issue: `CanvasTexture` colorSpace. Good.

Potential issue: `texture.repeat.set` on CanvasTexture. Good.

Potential issue: `texture.wrapS` etc. Good.

Potential issue: `ctx.createLinearGradient` with coordinates beyond canvas. Fine.

Potential issue: `ctx.strokeStyle = g` where g CanvasGradient. Good.

Potential issue: `new THREE.Shape(pts)` with points maybe self-intersect? Capsule points order: first loop end2 from +normal to -normal via outside; second loop p1 from -normal to +normal via outside. This traces boundary. Good.

Potential issue: `createGearGeometry` shape holes sector path. Need hole path orientation. If wrong, triangulation may fail. Three's ShapeUtils uses holes regardless orientation? It removes holes. Usually holes should be opposite winding. Our outer shape points: for each tooth, angles increasing, so outer contour CCW. Holes: central path absarc true (clockwise). Sector path: move hub a0 -> rim a0 -> outer arc a0 to a1 CCW -> hub a1 -> inner arc a1 to a0 clockwise. This path orientation? It goes outward, CCW outer, inward, CW inner. That is CCW? For a hole, should be clockwise. Let's check: start at hub a0, go radially out, then CCW along outer to a1, then radially in, then CW along inner back. This encloses area on left? The path orientation maybe CCW? For a sector, outer arc CCW and inner arc CW yields CCW? Actually a ring sector with outer CCW and inner CW is CCW? Consider full annulus: outer CCW, inner CW -> positive area? The path goes outer CCW then inner CW, which is CCW overall? Holes in Three often use `absarc(..., true)` for clockwise. Our sector might be CCW. If outer shape is CCW, holes should be CW. Could reverse sector path. But ShapeUtils may handle either? It uses `isClockWise` and reverses if needed? In ExtrudeGeometry, it checks `ShapeUtils.isClockWise(vertices)` and holes. It may reverse holes automatically? I think `ExtrudeGeometry` does:
```
const reverse = !ShapeUtils.isClockWise(vertices);
if (reverse) { vertices = vertices.reverse(); for holes if (ShapeUtils.isClockWise(ahole)) holes[h] = ahole.reverse(); }
```
It ensures. So okay.

Potential issue: `createGearGeometry` central hole path `absarc(0,0,holeR,0,2π,true)` with true clockwise. Good.

Potential issue: `makeSpiralGeometry` indices top face orientation. Material DoubleSide for hairspring/mainspring. Good.

Potential issue: `updateSpiralGeometry` computeVertexNormals each frame may be okay. Need `geo.computeBoundingSphere()`? Not necessary. But if geometry bounding sphere computed at creation, after update maybe still okay. Hairspring radius changes slightly. Fine.

Potential issue: `mainspring` rotates with barrel but its geometry is centered at barrel axis. Good.

Potential issue: `barrelWheel` has central hole and mainspring visible. Good.

Potential issue: `barrelWheel` userData pinion 0. If tests expect `pinion` maybe 0. Fine.

Potential issue: `barrel` ratio: barrel 72 / center pinion12 =6, within 4-10. Good.
Potential issue: center/third ratio: 80/10=8; third/fourth 75/10=7.5; product60. Good.
Potential issue: fourth/escape 80/8=10. Good.
Potential issue: escape 15. Good.

Potential issue: `PHASE` uses `TRAIN`? no.
Potential issue: `MOTION_PHASE` minute wheel phase uses π/45. Good.

Potential issue: `palletFork` group rotation base plus state. Good.

Potential issue: `balanceWheel` group rotation. Good.

Potential issue: `hairspring` outer end at angle 7π. With update angleOffset, outer t=1 angle=base+0 =7π. Position (-3.2,0). Stud at x=6.8. Good. Inner t=0 angle=angleOffset. Inner end rotates with balance. Good. Breathe radial. Good.

Potential issue: `hairspring` mesh position y=3.05. Balance cock y=3.7. Stud y=3.25. Good.

Potential issue: `balanceWheel` group at y=2.8, rim torus rotated X. Torus radius5.0, tube0.32. Good.
Potential issue: balance screws quaternion. Good.

Potential issue: `palletFork` group body boxes. Good.

Potential issue: `escapeWheel` at y=2.4, pallet at y=2.4. Good.

Potential issue: `fourthWheel` at y=2.0, escape pinion y=2.0. Good.
Potential issue: `thirdWheel` y=1.6, fourth pinion y=1.6. Good.
Potential issue: `centerWheel` y=1.2, third pinion y=1.2. Good.
Potential issue: `barrelWheel` y=0.8, center pinion y=0.8. Good.

Potential issue: `centerWheel` at y=1.2, cannon pinion y=2.4. Good.
Potential issue: `hourWheel` y=2.2, minute pinion y=2.2. Good.
Potential issue: `minuteWheel` y=2.4, cannon pinion y=2.4. Good.
Potential issue: minute wheel at x=1.5, radius1.125, center cannon radius0.375. Distance1.5 exact. Good.
Potential issue: hour wheel at center radius1.2, minute pinion at x=1.5 radius0.3. Distance1.5 exact. Good.
Potential issue: hour wheel at center overlaps center wheel but y diff. Good.

Potential issue: `main_plate` top y=0.0. Wheels above. Good.
Potential issue: `seconds_track` at y=2.9, second hand y=3.05. Good.

Potential issue: labels may be behind camera. Fine.

Potential issue: `controls.maxPolarAngle` prevents going below. Good.

Potential issue: `camera` near 0.1, far 200. Good.

Potential issue: `renderer.setSize` on resize. Good.

Potential issue: no external assets. Good.

Need final code. Let's write carefully. Ensure no comments? Comments okay. Single code block.

Let's compose final. 