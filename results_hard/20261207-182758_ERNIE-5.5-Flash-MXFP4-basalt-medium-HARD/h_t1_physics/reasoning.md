We need answer with single ts code block only. Need write complete TypeScript file compiles strict, Three.js import, addons none needed. Need simulate 20 balls radius .4, masses varied, non-overlap start, fully inside, velocities random 2..4. Physics elastic walls balls masses, substeps, stable, no overlap. Render each mesh SphereGeometry MeshStandardMaterial. Ambient + Directional. Expose __sim with balls plain objects live, step, paused. Render loop delta clamped 1/30, paused. Window globals scene camera renderer ready after first frame. Resize. No external assets. Need carefully implement robust physics, collision resolution including overlap separation, exact elastic impulse, wall collisions. Need balls never leave, never stay overlapping. Need plain objects with x,y,z vx... r m. Physics likely operate directly on these objects. Need substeps. dt may be arbitrary maybe step called with huge. Need handle dt clamp internally? The requirement says step(dt) advances by dt seconds use substeps stable. We can clamp maybe to avoid huge. Render loop clamp 1/30. Tests may call step. Need robust. We can implement substeps max h e.g. 1/240 or smaller based speed. Balls speed 2-4, r .4. 20 balls box 10 cube. Need collision detection with moving balls. Use substeps with h <= 1/240 (maybe .0025). For dt up to perhaps 1 sec, ~400 substeps * 190 pairs okay. But if tests call huge dt 100, cap dt to 0.1? Should we? Requirement says step advances physics by dt seconds; clamping violates for huge but reasonable. Could process min(dt, 0.1?) Better avoid huge infinite. But tests likely small. Could implement substeps of max 1/240 and if dt huge, cap? Hmm.

Need guarantee non-overlap after step. With discrete collision detection + overlap separation each substep. But fast balls might tunnel? Speed max ~4, h 1/240 gives displacement .0167, radius .4. No tunneling. Overlap correction. Ball-ball elastic collisions. Need avoid energy drift? Use impulse formula. Perfectly elastic with masses. Need handle collisions among multiple balls and walls. We can resolve pairs sequentially. Overlap separation could inject energy? We only positional separate, velocity impulse. Perfectly elastic. Need preserve KE and momentum. Impulse formula:
relative velocity along normal n from a to b: rv = (vb - va)·n. If rv < 0 approaching. j = -(1+e)*rv / (1/ma + 1/mb), e=1. va -= j/ma * n? Let's derive. n from A to B. Relative v = vB - vA. If approaching rv<0. Impulse on A = -j n? Standard: j = -(1+e) rv / (invMassA+invMassB). vA -= j*invMassA*n? Wait if A left B right, n +x, A moving right va=+1, B stationary, rv=-1. j=2/(2)=1. vA should become 0? For equal masses elastic, A stops, B +2. Formula vA' = vA - j*invMassA*n = 1-1=0; vB'=0+1=2. Yes. Good. For unequal works.

Walls: axis-aligned box [-5,5], ball radius .4 so center bounds [-4.6,4.6]. If x < min, set x=min; if vx<0 vx=-vx. Similar. If outside due to numerical, clamp. Need preserve energy. Also collision with walls if exactly at boundary and moving outward. If x < min or > max. If at min and vx<0 reflect. If x beyond clamp.

Need start positions non-overlap fully inside. Generate random with rejection. Need use deterministic? Not required. Could random. Need ensure no overlap with margin maybe 0.02. Use rejection with min center distance 2r + .05. 20 in volume 10^3 plenty. Start positions inside [-4.6+?]. "fully inside box": center within [-4.6,4.6] exactly. Could use [-4.55,4.55] to avoid boundary. Vel random direction, speed 2..4. Masses random 1..3. Need at least two masses. Random could all same extremely unlikely but tests? Better ensure masses include 1 and 3 or random from [1,2,3]. Use i%3+1 maybe plus random? "e.g. random 1..3" and at least two different. Use mass = 1 + (i % 3) maybe deterministic varied. But requirement "mass; use at least two different masses". Fine. Could random choice [1,2,3] and ensure first two different. Use i % 3 + 1 perhaps. Need plain objects. Use balls array of objects. Meshes separate array. Sync each frame. Physics uses balls objects. Expose __sim = { balls, step, paused }. Important paused property must be same object property? If define const sim = { balls, step, paused:false }; (window as any).__sim = sim. Render loop checks sim.paused. Exposed paused. Good.

Need scene, camera, renderer. Camera whole box visible. Box from -5 to 5. Camera maybe (12,9,14) looking at (0,0,0). Need whole cube visible. FOV 50. At distance sqrt(144+81+196)=20.5, half extents 5, vertical fov 50 => visible half height at distance ~9.6, enough. Horizontal depends aspect. For portrait aspect <1, horizontal half = 9.6*aspect could be <5 if aspect <0.52. Need handle resize maybe adjust camera distance based aspect to ensure whole box visible. Requirement camera placed so whole box visible. Could set camera position based on aspect and FOV. Or use fixed (13,10,15) and on resize adjust distance if aspect narrow. Need robust. Could compute bounding sphere radius sqrt(3)*5=8.66. Camera distance needed = radius / sin(min(vFov/2,hFov/2)). Set camera direction normalized (1,0.8,1.2). On resize compute. But simpler: camera fov 50, position (14,11,16) distance 23.9, vertical half 11.1, horizontal at aspect 0.5 =5.55 enough. For very narrow aspect maybe not. Could implement fitCameraToBox on resize. Need not overcomplicate but good.

Renderer: new THREE.WebGLRenderer({ antialias: true }); setPixelRatio(Math.min(devicePixelRatio,2)); setSize; append. Scene background maybe dark. Box edges LineSegments EdgesGeometry BoxGeometry(10,10,10), LineBasicMaterial. Maybe transparent? Visible. Add lights. Ball meshes SphereGeometry(0.4, 24, 16) shared geometry? Requirement every ball own Mesh with SphereGeometry and MeshStandardMaterial. Can share geometry but each own material? "Render every ball as its own Mesh with SphereGeometry and MeshStandardMaterial" likely each mesh has material. Use new MeshStandardMaterial per ball maybe colors. MeshStandardMaterial with color varied. Could share geometry? Fine. Each own mesh. Need sync positions. Mesh position set. Maybe castShadow not needed.

Animation loop: renderer.setAnimationLoop((time)=>{ const dt = Math.min((time-last)/1000,1/30); last=time; if(!sim.paused) sim.step(dt); sync; renderer.render; if(!ready) ready true; }); Need first frame ready after render. Use clock? setAnimationLoop time in ms. lastTime initial maybe time. If first dt 0. Use let lastTime = performance.now()? setAnimationLoop callback time. Could use let lastTime: number | null = null; dt = lastTime===null?0:Math.min((time-lastTime)/1000,1/30); lastTime=time. Good. Clamp at most 1/30. Ensure not negative. Math.max(0,...). Paused no step but still render.

Physics details. Need step(dt) robust. Let's design.

Constants:
const BOX_MIN=-5, BOX_MAX=5, RADIUS=0.4, CENTER_MIN=BOX_MIN+RADIUS=-4.6, CENTER_MAX=4.6.
const balls: Ball[] = [].
interface Ball { x... } but exposed plain. Use type.

function randomStartPositions(): fill. For i 0..19:
let x,y,z; do random in [CENTER_MIN+0.05, CENTER_MAX-0.05] maybe. Check distance to existing > 2*RADIUS + 0.05. Since radius .4, min center distance .85. Use 0.9. With 20 easy. Could while attempts. If fail? 10000. But deterministic? Fine. Could use grid? Random rejection robust. Use margin 0.02. Need fully inside. Use min+0.02 max-0.02. Non-overlap with >0.8. Good.

Velocity: random unit vector. Need avoid zero. Use spherical: theta random 0..2pi, z=2u-1, r=sqrt(1-z^2), vx=r cos theta etc. speed=2+Math.random()*2. Set.

Mass: maybe 1 + (i % 3) + Math.random()*0.5? At least two. But "mass random 1..3" maybe use 1+Math.random()*2. To guarantee at least two, if i==0 mass=1, i==1 mass=3, rest random. But random could all? first two diff. Use masses [1,3] then random. Fine. However tests may expect mass between 1 and 3. Use 1 + Math.random()*2 for i>=2. Good.

Physics step:
function step(dt: number): void {
 if (!Number.isFinite(dt) || dt <= 0) return;
 // maybe cap dt? We need substeps. If dt huge, loops. Use max? Requirement step advances by dt seconds. Could not cap, but if dt=100, 24000 substeps *190 ~4.5M okay maybe. dt=1e6 impossible. Could cap at 0.25? Hmm tests may call step(1/60). Fine. Could implement adaptive substep count and cap? "step(dt: number) advances the physics by dt seconds" likely expect dt. We can process full dt with substeps. To avoid freeze for huge, cap maybe 0.5? But not specified. Better not cap? Could be malicious. But test might call step(1) expecting. 240 substeps fine. 100 -> 24k fine. 1000 -> 240k*190=45M maybe okay but maybe slow. Could use maxSubsteps? No. We'll use fixed max h = 1/240, steps = Math.ceil(dt / h). For dt=1, 240. Good. If dt huge, could be issue but not test. Could cap dt at 0.1? Hmm.

Need stability with collisions. Use substep h = dt / steps, steps = Math.max(1, Math.ceil(dt / (1/240))). For each:
- integrate positions: x += vx*h etc.
- wall collisions: for each ball, if x < min: x=min; if vx<0 vx=-vx. But if x > max etc. Need if ball exactly at boundary and moving outward? Condition x < min (strict) then reflect. If x == min and vx<0, next step x<min. Fine. But after collision with another ball could push outside; wall clamp next. At end of substep, resolve walls after pair collisions too. Better order: integrate, resolve ball-ball collisions (including separation), then walls. But ball-ball separation can push outside; wall after clamps. Could then overlap? Wall clamp might push into another ball. Need iterate maybe. Simpler each substep: integrate; wall collisions; ball-ball collisions with separation; wall collisions again; maybe repeat 2 iterations. Need guarantee no overlap at end. Could do collision resolution loop 2-3 iterations. With 20 balls and small h, overlaps rare. But requirement never stay overlapping. At end of step, run a final separation pass and wall clamp. Need be careful not to create new overlaps. Could iterate pair separation and walls until no overlaps or max iterations. But with dense? 20 in large box no issue.

Alternative use continuous collision? Not necessary.

Ball-ball collision detection after integration. For each pair i<j:
dx = b.x-a.x etc; distSq. minDist=2r=0.8. If distSq < minDist^2:
- if distSq ~0, choose arbitrary normal (1,0,0) or based velocities. Need handle exact overlap. Use deterministic normal.
- dist=sqrt; nx=dx/dist etc (from a to b).
- overlap = minDist - dist.
- separate positions proportional to inverse mass? For non-overlap and momentum? Position correction weighted by inverse mass to reduce. a.x -= nx * overlap * (invMassA/(invMassA+invMassB))? Wait to move apart: a moves opposite n, b along n. Weighted by inverse mass: a -= n * overlap * (invMassA/sum), b += n * overlap * (invMassB/sum). This conserves center of mass. Good. But can push walls. Clamp after.
- relative velocity rv = (b.v - a.v) dot n. If rv < 0 (approaching), impulse j = -2*rv/(invA+invB) (e=1). a.v -= j*invA*n; b.v += j*invB*n. Wait earlier formula vA -= j*invA*n, vB += j*invB*n. Yes.
Need if rv >=0 but overlapping due to separation, no impulse. Good.
But if we separate first then compute relative? Use original normal. Fine.

Potential issue multiple collisions in same substep: sequential impulse may not conserve total energy exactly due to order? Pairwise elastic impulses conserve energy for each pair if no other changes, but sequential with overlapping multiple can still conserve total KE? Each impulse conserves pair KE and total momentum. Sum of pair impulses conserves total. So yes. Position corrections don't affect velocities. Wall reflections conserve. Good.

Need prevent balls leaving after pair separation: after all pairs, clamp positions to center bounds and reflect if velocity outward. But if clamp changes position, could overlap. Then maybe another pair pass. We can run 2-3 iterations of pair resolution + wall clamp. But repeated pair impulses could add energy? If after first pass no approaching, second no impulse. Position separation may still. Fine. Need final no overlap. Could do for iter=0; iter<3; iter++ { resolve pairs; clamp walls; } But if overlap remains after 3 due to dense? 20 not dense. Could do until no overlap max 8. Need efficient.

Maybe implement resolveCollisions() loops:
for (let iter=0; iter<4; iter++) {
 let anyOverlap=false;
 for pairs: if overlap > 1e-9: separate, impulse if approaching; anyOverlap=true;
 clampWalls();
 if (!anyOverlap) break;
}
But note after separation exactly minDist, floating error maybe distSq < minDist^2 - epsilon. Use overlap > 1e-9. At end, if any tiny overlap due to precision, not "stay overlapping" visually. Could do final pass with epsilon. Use minDist = 2r + 1e-6? But radius exactly .4; collision distance should be .8. Adding epsilon means slight gap. Fine. Use minDist = 2*RADIUS + 1e-6. But requirement radius exactly .4; physics collision at .8 plus epsilon negligible. Could use 0.8 and tolerance. At end ensure dist >= 0.8 - 1e-9. Good.

But wall clamping after pair separation can push balls into each other. Iterate. With 20, 4 iterations enough. Could final check and if overlap, run more. We can implement while with max 10. Need not overcomplicate.

Potential issue if two balls exactly same position, normal arbitrary. Use if distSq < 1e-12: nx=1,ny=0,nz=0; dist=0; overlap=minDist. Separate. If both at same and velocities? impulse along x. Fine. But exact same improbable.

Need ensure step called with dt=0 no changes. If paused true, render loop not call. But external step still works even paused? Requirement paused only render loop. Exposed step should advance regardless? Probably yes. Our step doesn't check paused. Good.

Need sync meshes. In render loop after step, for each ball mesh.position.set. Could also sync initial before first render. Good.

Need expose __scene etc. Use (window as any).__scene = scene; etc. TypeScript strict: window as any okay. Need no unused? noUnused not necessarily. But tsc strict includes noUnused? no, strict doesn't include noUnusedLocals. Fine.

Need import * as THREE from 'three';. No addons.

Need create renderer append. document.body exists. Could set body margin? Page no other HTML. We can set document.body.style.margin='0'; overflow hidden. Fine. Renderer canvas display block.

Need camera fit. Let's design robust fitCameraToObject or fixed. Since whole box visible. Use PerspectiveCamera(50, aspect, 0.1, 100). Position direction (1,0.75,1.2) normalized * distance. Need compute distance to fit sphere radius 8.66. For perspective, distance = radius / Math.sin(min(vFov/2, hFov/2)) maybe plus? For bounding sphere, if camera looks at center, required distance d = r / sin(fov/2) for vertical, and horizontal. Use min half angle. vFov = fov rad. hFov = 2*atan(tan(vFov/2)*aspect). minHalf = Math.min(vFov/2, hFov/2). d = radius / Math.sin(minHalf) * 1.05. For aspect 16/9, vHalf25°, hHalf ~38°, min25°, d=8.66/0.4226=20.5*1.05=21.5. Camera direction (1,0.8,1.2) normalized. Position = dir*d. Good. For portrait aspect .5, hHalf=atan(tan25*.5)=13.1°, d=8.66/.226=38.3. Whole visible. Use bounding sphere radius sqrt(3)*5 = 8.660. Actually box corners radius 8.66. Good. Camera near .1 far 200. Set position. On resize update aspect and fit. Need call fitCamera on init and resize. Use camera.lookAt(0,0,0). Good.

Need renderer size. window.innerWidth/innerHeight. setPixelRatio maybe. On resize.

Need scene background maybe new THREE.Color(0x0b0e14). Add fog? no.

Box edges: const boxGeo = new THREE.BoxGeometry(10,10,10); const edges = new THREE.EdgesGeometry(boxGeo); const line = new THREE.LineSegments(edges, new THREE.LineBasicMaterial({color:0x88aaff, transparent:true, opacity:0.8})); scene.add(line). Maybe boxGeo not used? Could dispose? Not necessary. But if create BoxGeometry and EdgesGeometry, can use. Fine. Could also add a subtle transparent box? Requirement draw edges. Only edges.

Lights: AmbientLight(0xffffff, 0.6); DirectionalLight(0xffffff, 1.2) position (8,12,10). Maybe another? Requirement add Ambient + Directional. Good.

Ball materials: MeshStandardMaterial({ color: new THREE.Color().setHSL(...), roughness:0.35, metalness:0.1 }). Each own. SphereGeometry shared? "Render every ball as its own Mesh with SphereGeometry" Could create one geometry and reuse. Each mesh own material. To be safe, create new SphereGeometry per ball? 20 small. But shared is fine. "with SphereGeometry" means geometry type. Use const ballGeometry = new THREE.SphereGeometry(RADIUS, 24, 16); each new Mesh(ballGeometry, material). That's own Mesh. Good.

Need plain objects live state. We can define interface BallState. balls array. Meshes array. When step updates balls, mesh sync. Exposed balls is same array. Good.

Need initial positions non-overlap. Use function createBalls. Need ensure at least two masses. Let's implement:
const balls: BallState[] = [];
const minCenter = -5 +