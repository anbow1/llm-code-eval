```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

/* ============================================================
   ETA / Unitas 6497-1  —  hand-wound, 17 jewels, 18000 vph
   1 unit = 1 mm.  Movement in x-z plane, wheel axes = y.
   ============================================================ */

const TAU = Math.PI * 2;
const D2R = Math.PI / 180;
const MODULE = 0.1;              // mm, one tooth size for every gear mesh
const PLATE_R = 10.6;

interface WheelData { teeth: number; pinion: number; radius: number; pinionRadius: number; }

const GEAR: Record<'barrel' | 'center' | 'third' | 'fourth' | 'escape', WheelData> = {
  barrel: { teeth: 72, pinion: 0,  radius: 3.60, pinionRadius: 0   },
  center: { teeth: 80, pinion: 12, radius: 4.00, pinionRadius: 0.6 },
  third:  { teeth: 75, pinion: 10, radius: 3.75, pinionRadius: 0.5 },
  fourth: { teeth: 80, pinion: 10, radius: 4.00, pinionRadius: 0.5 },
  escape: { teeth: 15, pinion: 8,  radius: 0.75, pinionRadius: 0.4 }
};
// (center.teeth/third.pinion)*(third.teeth/fourth.pinion) = 8*7.5 = 60
// fourth.teeth/escape.pinion = 10 ;  barrel.teeth/center.pinion = 6  (barrel: 1 turn / 6 h)

function polar(cx: number, cz: number, d: number, angDeg: number): { x: number; z: number } {
  return { x: cx + d * Math.cos(angDeg * D2R), z: cz + d * Math.sin(angDeg * D2R) };
}

/* ---------------- layout (all meshing distances = r_wheel + r_pinion) ------------- */
const P: Record<string, { x: number; z: number }> = {
  center: { x: 0, z: 0 },
  barrel: { x: 0, z: 0 },
  third:  { x: 0, z: 0 },
  fourth: { x: 0, z: 0 },
  escape: { x: 0, z: 0 },
  pallet: { x: 0, z: 0 },
  balance:{ x: 0, z: 0 }
};
P.barrel = polar(0, 0, GEAR.barrel.radius + GEAR.center.pinionRadius, -20);
P.third  = polar(0, 0, GEAR.center.radius + GEAR.third.pinionRadius, 160);
P.fourth = polar(P.third.x, P.third.z, GEAR.third.radius + GEAR.fourth.pinionRadius, -75);
P.escape = polar(P.fourth.x, P.fourth.z, GEAR.fourth.radius + GEAR.escape.pinionRadius, 340);
P.balance = polar(0, 0, 6.5, 250);
{
  const dx = P.balance.x - P.escape.x, dz = P.balance.z - P.escape.z;
  const L = Math.hypot(dx, dz);
  P.pallet = { x: P.escape.x + (dx / L) * 1.9, z: P.escape.z + (dz / L) * 1.9 };
}
const FORK_DIR = Math.atan2(P.balance.z - P.escape.z, P.balance.x - P.escape.x); // escape->balance
const FORK_BASE = -(FORK_DIR + Math.PI); // group rotation so local +x points at escape wheel
const SLOT_FROM_PALLET = 1.36;           // |slot-balance staff| = 1.917-1.36 ~= 0.55 (roller radius)
const IMPULSE_R = 0.55;
const MINUTE_WHEEL_POS = { x: 0, z: 2.0 };

/* ============================== renderer / scene ============================== */
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x07080a);

const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.1, 250);
camera.position.set(7.5, 13.5, 12.5);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(-0.5, 1.2, -1.5);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 5;
controls.maxDistance = 70;
controls.maxPolarAngle = 1.5;
controls.update();

/* environment (reflections, so metals are not black) */
{
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environment = envTex;
  pmrem.dispose();
}

/* studio macro lighting */
const key = new THREE.DirectionalLight(0xfff1dd, 2.6);
key.position.set(10, 16, 7);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -14; key.shadow.camera.right = 14;
key.shadow.camera.top = 14; key.shadow.camera.bottom = -14;
key.shadow.camera.near = 2; key.shadow.camera.far = 50;
key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02;
scene.add(key); scene.add(key.target);
const fill = new THREE.DirectionalLight(0xbfd4ff, 0.7);
fill.position.set(-12, 9, -4);
scene.add(fill);
const rim = new THREE.DirectionalLight(0xffffff, 1.5);
rim.position.set(-6, 7, -14);
scene.add(rim);
scene.add(new THREE.HemisphereLight(0x323a46, 0x0a0a0c, 0.35));

/* dark studio ground */
{
  const g = new THREE.CircleGeometry(70, 48);
  g.rotateX(-Math.PI / 2);
  const ground = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0x0b0c0e, roughness: 0.9, metalness: 0 }));
  ground.position.y = -2.2;
  ground.receiveShadow = true;
  ground.name = 'ground';
  scene.add(ground);
}

/* post-processing: subtle macro DoF + tone-mapped output */
const rt = new THREE.WebGLRenderTarget(window.innerWidth, window.innerHeight, { samples: 4, type: THREE.HalfFloatType });
const composer = new EffectComposer(renderer, rt);
composer.addPass(new RenderPass(scene, camera));
const bokehPass = new BokehPass(scene, camera, { focus: 19, aperture: 0.0016, maxblur: 0.0075 });
composer.addPass(bokehPass);
composer.addPass(new OutputPass());
const bokehFocus = (bokehPass as unknown as { uniforms: Record<string, { value: number }> }).uniforms['focus'];

/* ============================== procedural textures ============================== */
function perlageTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d')!;
  g.fillStyle = '#8f8f8f'; g.fillRect(0, 0, 512, 512);
  const step = 42, rad = 30;
  for (let row = -1; row < 15; row++) {
    for (let col = -1; col < 15; col++) {
      const x = col * step + (row % 2 ? step / 2 : 0), y = row * step * 0.87;
      const grad = g.createRadialGradient(x - rad * 0.3, y - rad * 0.3, rad * 0.1, x, y, rad);
      grad.addColorStop(0, '#cfcfcf'); grad.addColorStop(0.75, '#9a9a9a'); grad.addColorStop(1, '#6f6f6f');
      g.fillStyle = grad;
      g.beginPath(); g.arc(x, y, rad, 0, TAU); g.fill();
      g.strokeStyle = 'rgba(60,60,60,0.35)'; g.lineWidth = 1.5;
      g.beginPath(); g.arc(x, y, rad - 1, 0, TAU); g.stroke();
    }
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(0.22, 0.22);
  t.anisotropy = 4;
  return t;
}
function genevaTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d')!;
  const bw = 128;
  for (let i = 0; i < 4; i++) {
    const x = i * bw;
    const grad = g.createLinearGradient(x, 0, x + bw, 0);
    grad.addColorStop(0, '#e8e8e8'); grad.addColorStop(0.5, '#bdbdbd'); grad.addColorStop(1, '#8f8f8f');
    g.fillStyle = grad; g.fillRect(x, 0, bw, 512);
    g.strokeStyle = 'rgba(255,255,255,0.10)'; g.lineWidth = 1;
    for (let lx = x + 3; lx < x + bw; lx += 5) { g.beginPath(); g.moveTo(lx, 0); g.lineTo(lx, 512); g.stroke(); }
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}
function engravingTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 256;
  const g = c.getContext('2d')!;
  g.clearRect(0, 0, 1024, 256);
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.font = '600 54px Georgia, "Times New Roman", serif';
  g.fillStyle = 'rgba(255,255,255,0.30)';
  g.fillText('UNITAS 6497 17 JEWELS SWISS MADE', 514, 130);
  g.fillStyle = 'rgba(28,24,16,0.9)';
  g.fillText('UNITAS 6497 17 JEWELS SWISS MADE', 512, 128);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}
function labelTexture(text: string): THREE.CanvasTexture {
  const c = document.createElement('canvas'); c.width = 512; c.height = 128;
  const g = c.getContext('2d')!;
  g.clearRect(0, 0, 512, 128);
  g.font = '600 44px "Segoe UI", Arial, sans-serif';
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.shadowColor = 'rgba(0,0,0,0.9)'; g.shadowBlur = 10;
  g.fillStyle = 'rgba(235,240,248,0.95)';
  g.fillText(text, 256, 66);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/* ============================== materials ============================== */
const matGiltPlate = new THREE.MeshPhysicalMaterial({ color: 0xcfa845, metalness: 1, roughness: 0.42, bumpMap: perlageTexture(), bumpScale: 0.6, envMapIntensity: 1.0 });
const matGiltBridge = new THREE.MeshPhysicalMaterial({ color: 0xd9b452, metalness: 1, roughness: 0.34, map: genevaTexture(), envMapIntensity: 1.15 });
const matBrass = new THREE.MeshPhysicalMaterial({ color: 0xd2a63e, metalness: 1, roughness: 0.26, envMapIntensity: 1.1 });
const matBrassDark = new THREE.MeshPhysicalMaterial({ color: 0x9a7a2e, metalness: 1, roughness: 0.4, envMapIntensity: 0.9 });
const matSteel = new THREE.MeshPhysicalMaterial({ color: 0xc9ced6, metalness: 1, roughness: 0.22, envMapIntensity: 1.2 });
const matSteelPolished = new THREE.MeshPhysicalMaterial({ color: 0xdde2e8, metalness: 1, roughness: 0.08, envMapIntensity: 1.4 });
const matSteelDark = new THREE.MeshPhysicalMaterial({ color: 0x6a707a, metalness: 1, roughness: 0.45, envMapIntensity: 0.8 });
const matBlued = new THREE.MeshPhysicalMaterial({ color: 0x1c3fa8, metalness: 0.95, roughness: 0.3, clearcoat: 0.6, clearcoatRoughness: 0.25, envMapIntensity: 1.2 });
const matRuby = new THREE.MeshPhysicalMaterial({ color: 0xc01030, metalness: 0, roughness: 0.06, transmission: 0.55, thickness: 0.4, ior: 1.76, clearcoat: 1, clearcoatRoughness: 0.05, transparent: true, opacity: 0.95, envMapIntensity: 1.3 });
const matSlot = new THREE.MeshStandardMaterial({ color: 0x10131a, metalness: 0.6, roughness: 0.6 });

/* ============================== geometry helpers ============================== */
function flatExtrude(shape: THREE.Shape, depth: number, bevel = 0.012): THREE.ExtrudeGeometry {
  const g = new THREE.ExtrudeGeometry(shape, {
    depth, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 1, curveSegments: 12, steps: 1
  });
  g.rotateX(-Math.PI / 2);
  g.translate(0, -depth / 2, 0);
  g.computeVertexNormals();
  return g;
}
interface GearOpts { add?: number; ded?: number; tipW?: number; rootW?: number; hole?: number; spokes?: number; spokeInner?: number; spokeOuter?: number; }
function gearShape(z: number, m: number, o: GearOpts = {}): THREE.Shape {
  const r = (m * z) / 2;
  const rTip = r + (o.add ?? 0.85) * m;
  const rRoot = Math.max(0.05, r - (o.ded ?? 1.0) * m);
  const tipW = o.tipW ?? 0.36, rootW = o.rootW ?? 0.62;
  const hp = Math.PI / z;
  const pts: THREE.Vector2[] = [];
  const push = (rr: number, a: number): void => { pts.push(new THREE.Vector2(Math.cos(a) * rr, Math.sin(a) * rr)); };
  for (let i = 0; i < z; i++) {
    const c = (i * TAU) / z;
    push(rRoot, c - hp * rootW);
    push(rTip, c - hp * tipW);
    push(rTip, c + hp * tipW);
    push(rRoot, c + hp * rootW);
    push(rRoot, c + hp);
  }
  const shape = new THREE.Shape(pts);
  if (o.hole !== undefined) {
    const h = new THREE.Path();
    h.absarc(0, 0, o.hole, 0, TAU, true);
    shape.holes.push(h);
  }
  if (o.spokes !== undefined && o.spokes > 0) {
    const ri = o.spokeInner ?? Math.max(0.18, r * 0.26);
    const ro = o.spokeOuter ?? rRoot - Math.max(0.22, 2.0 * m);
    if (ro > ri + 0.08) {
      const gap = 0.30 * (TAU / o.spokes);
      for (let k = 0; k < o.spokes; k++) {
        const a0 = (k * TAU) / o.spokes + gap / 2, a1 = ((k + 1) * TAU) / o.spokes - gap / 2;
        const hole = new THREE.Path();
        hole.absarc(0, 0, ri, a0, a1, false);
        hole.absarc(0, 0, ro, a1, a0, true);
        hole.closePath();
        shape.holes.push(hole);
      }
    }
  }
  return shape;
}
function gearMesh(z: number, m: number, depth: number, mat: THREE.Material, o: GearOpts = {}): THREE.Mesh {
  const mesh = new THREE.Mesh(flatExtrude(gearShape(z, m, o), depth, Math.min(0.012, depth * 0.25)), mat);
  mesh.castShadow = true; mesh.receiveShadow = true;
  return mesh;
}
function pinionMesh(z: number, m: number, depth: number, mat: THREE.Material): THREE.Mesh {
  return gearMesh(z, m, depth, mat, { add: 1.1, ded: 0.9, tipW: 0.42, rootW: 0.5 });
}
function ringShape(rOuter: number, rInner: number): THREE.Shape {
  const s = new THREE.Shape();
  s.absarc(0, 0, rOuter, 0, TAU, false);
  const h = new THREE.Path();
  h.absarc(0, 0, rInner, 0, TAU, true);
  s.holes.push(h);
  return s;
}
function capsuleShape(ax: number, az: number, bx: number, bz: number, w: number): THREE.Shape {
  const dx = bx - ax, dz = bz - az;
  const L = Math.hypot(dx, dz) || 0.001;
  const ux = dx / L, uz = dz / L;
  const nx = -uz, nz = ux, hw = w / 2;
  const s = new THREE.Shape();
  // shape plane: (x, y) maps to world (x, -z)
  const A = { x: ax, y: -az }, B = { x: bx, y: -bz };
  const n = { x: nx, y: -nz };
  s.moveTo(A.x + n.x * hw, A.y + n.y * hw);
  s.lineTo(B.x + n.x * hw, B.y + n.y * hw);
  const aB = Math.atan2(n.y, n.x);
  s.absarc(B.x, B.y, hw, aB, aB - Math.PI, true);
  s.lineTo(A.x - n.x * hw, A.y - n.y * hw);
  const aA = Math.atan2(-n.y, -n.x);
  s.absarc(A.x, A.y, hw, aA, aA - Math.PI, true);
  s.closePath();
  return s;
}
function cyl(r: number, h: number, mat: THREE.Material, seg = 20): THREE.Mesh {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, seg), mat);
  m.castShadow = true; m.receiveShadow = true;
  return m;
}
function box(sx: number, sy: number, sz: number, mat: THREE.Material): THREE.Mesh {
  const m = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), mat);
  m.castShadow = true; m.receiveShadow = true;
  return m;
}

/* mesh phasing: tooth of A on the line of centres, gap of B facing A */
function phasePair(aMesh: THREE.Mesh, aZ: number, bMesh: THREE.Mesh, bZ: number, ax: number, az: number, bx: number, bz: number): void {
  const al = Math.atan2(bz - az, bx - ax);
  aMesh.rotation.y = -al;
  bMesh.rotation.y = -(al + Math.PI) - Math.PI / bZ;
}

/* ============================== watch object ============================== */
interface WatchState {
  t: number; balance: number; pallet: number; escape: number; fourth: number; third: number;
  center: number; barrel: number; second: number; minute: number; hour: number;
}
const parts: THREE.Object3D[] = [];
const nameSet = new Set<string>();
function reg(o: THREE.Object3D, name: string): void {
  o.name = name;
  if (nameSet.has(name)) console.warn('duplicate part name', name);
  nameSet.add(name);
  parts.push(o);
}

let simT = 0;
let explodeFactor = 0;

const watch = {
  parts,
  paused: false,
  reset(): void { simT = 0; },
  step(dt: number): void { simT += dt; },
  state(): WatchState {
    const k = Math.floor(5 * simT);
    const tau = k / 5;
    const fourth = (TAU * tau) / 60;
    const third = -fourth * (GEAR.fourth.pinion / GEAR.third.teeth);
    const center = (TAU * tau) / 3600;
    const barrel = -center * (GEAR.center.pinion / GEAR.barrel.teeth);
    return {
      t: simT,
      balance: 1.2 * Math.PI * Math.sin(TAU * 2.5 * simT),
      pallet: 0.2 * (k % 2 === 0 ? 1 : -1),
      escape: -k * (TAU / 30),
      fourth, third, center, barrel,
      second: fourth,
      minute: center,
      hour: center / 12
    };
  },
  explode(f: number): void {
    explodeFactor = Math.max(0, Math.min(1, f));
    explodeTarget = explodeFactor;
    applyExplode(explodeFactor);
  }
};
(window as any).__watch = watch;

/* ============================== explode bookkeeping ============================== */
interface ExplodeEntry { obj: THREE.Object3D; base: THREE.Vector3; dir: THREE.Vector3; dist: number; }
const explodeList: ExplodeEntry[] = [];
let explodeTarget = 0;
function addExplode(obj: THREE.Object3D, dir?: THREE.Vector3, dist = 7): void {
  const d = (dir ?? new THREE.Vector3(obj.position.x, 0, obj.position.z)).clone();
  if (d.lengthSq() < 1e-6) d.set(0, 1, 0);
  d.normalize();
  explodeList.push({ obj, base: obj.position.clone(), dir: d, dist });
}
function applyExplode(f: number): void {
  for (const e of explodeList) {
    e.obj.position.set(
      e.base.x + e.dir.x * e.dist * f,
      e.base.y + e.dir.y * e.dist * f,
      e.base.z + e.dir.z * e.dist * f
    );
  }
}

/* ============================== build: plate ============================== */
const plate = new THREE.Mesh(flatExtrude(new THREE.Shape().absarc(0, 0, PLATE_R, 0, TAU, false), 0.9, 0.03), matGiltPlate);
plate.position.y = -0.45;
plate.castShadow = true; plate.receiveShadow = true;
scene.add(plate);
reg(plate, 'main_plate');
addExplode(plate, new THREE.Vector3(0, -1, 0), 5);

/* ============================== build: barrel ============================== */
const barrelGroup = new THREE.Group();
barrelGroup.position.set(P.barrel.x, 0, P.barrel.z);
scene.add(barrelGroup);
reg(barrelGroup, 'mainspring_barrel');
Object.assign(barrelGroup.userData, GEAR.barrel);
{
  const drum = gearMesh(GEAR.barrel.teeth, MODULE, 1.1, matBrass, { hole: 3.3, add: 0.8, ded: 0.7 });
  drum.position.y = 0.6;
  barrelGroup.add(drum);
  const bottom = cyl(3.45, 0.12, matBrassDark, 48);
  bottom.position.y = 0.11;
  barrelGroup.add(bottom);
}
addExplode(barrelGroup, undefined, 7);

const mainspring = (() => {
  const N = 320, rIn = 0.95, rOut = 3.05, turns = 5, h = 0.4;
  const pos = new Float32Array(N * 2 * 3);
  const idx: number[] = [];
  for (let i = 0; i < N - 1; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  for (let i = 0; i < N; i++) {
    const t = i / (N - 1);
    const ang = t * turns * TAU;
    const r = rIn + (rOut - rIn) * t;
    const x = Math.cos(ang) * r, z = Math.sin(ang) * r;
    const j = i * 6;
    pos[j] = x; pos[j + 1] = -h; pos[j + 2] = z;
    pos[j + 3] = x; pos[j + 4] = h; pos[j + 5] = z;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0x8a9099, metalness: 1, roughness: 0.38, side: THREE.DoubleSide, envMapIntensity: 1.0 }));
  m.castShadow = true;
  m.position.set(P.barrel.x, 0.62, P.barrel.z);
  scene.add(m);
  reg(m, 'mainspring');
  return m;
})();
addExplode(mainspring, new THREE.Vector3(0, 1, 0), 5.5);

const arbor = new THREE.Group();
arbor.position.set(P.barrel.x, 0, P.barrel.z);
{
  const shaft = cyl(0.3, 1.75, matSteelPolished, 16);
  shaft.position.y = 0.875;
  arbor.add(shaft);
  const squareTop = box(0.42, 0.2, 0.42, matSteelPolished);
  squareTop.position.y = 1.72;
  arbor.add(squareTop);
}
scene.add(arbor);
reg(arbor, 'arbor');
addExplode(arbor, new THREE.Vector3(0, 1, 0), 9.5);

const ratchetWheel = new THREE.Group();
ratchetWheel.position.set(P.barrel.x, 0, P.barrel.z);
{
  const rw = gearMesh(40, 0.13, 0.18, matSteel, { add: 0.9, ded: 0.9, tipW: 0.08, rootW: 0.7, hole: 0.32 });
  rw.position.y = 1.54;
  ratchetWheel.add(rw);
}
scene.add(ratchetWheel);
reg(ratchetWheel, 'ratchet_wheel');
addExplode(ratchetWheel, undefined, 8.5);

/* ============================== build: going train ============================== */
function makeWheelPart(name: string, pos: { x: number; z: number }, data: WheelData, wheelZ: number, wheelDepth: number, wheelY: number, mat: THREE.Material, spokes: number): { group: THREE.Group; wheel: THREE.Mesh } {
  const group = new THREE.Group();
  group.position.set(pos.x, 0, pos.z);
  const wheel = gearMesh(wheelZ, MODULE, wheelDepth, mat, { spokes, hole: 0.2 });
  wheel.position.y = wheelY;
  group.add(wheel);
  const ar = cyl(0.14, 0.5, matSteelPolished, 12);
  ar.position.y = wheelY - 0.3;
  group.add(ar);
  scene.add(group);
  reg(group, name);
  Object.assign(group.userData, data);
  Object.assign(wheel.userData, data);
  return { group, wheel };
}
function makePinionPart(name: string, pos: { x: number; z: number }, z: number, y: number, depth: number): { group: THREE.Group; pinion: THREE.Mesh } {
  const group = new THREE.Group();
  group.position.set(pos.x, 0, pos.z);
  const pinion = pinionMesh(z, MODULE, depth, matSteelPolished);
  pinion.position.y = y;
  group.add(pinion);
  scene.add(group);
  reg(group, name);
  return { group, pinion };
}

const centerW = makeWheelPart('center_wheel', P.center, GEAR.center, 80, 0.18, 1.29, matBrass, 4);
const centerPin = makePinionPart('center_pinion', P.center, 12, 0.72, 0.55);
const thirdW = makeWheelPart('third_wheel', P.third, GEAR.third, 75, 0.18, 1.84, matBrass, 3);
const thirdPin = makePinionPart('third_pinion', P.third, 10, 1.32, 0.55);
const fourthW = makeWheelPart('fourth_wheel', P.fourth, GEAR.fourth, 80, 0.18, 2.34, matBrass, 4);
const fourthPin = makePinionPart('fourth_pinion', P.fourth, 10, 1.87, 0.55);
const escapeW = makeWheelPart('escape_wheel', P.escape, GEAR.escape, 15, 0.12, 2.66, matSteel, 3);
const escapePin = makePinionPart('escape_pinion', P.escape, 8, 2.37, 0.55);
{
  const es = cyl(0.1, 0.45, matSteelPolished, 10);
  es.position.y = 2.72;
  escapeW.group.add(es);
  const fs = cyl(0.1, 1.9, matSteelPolished, 10);
  fs.position.y = 2.45;
  fourthW.group.add(fs);
}
phasePair(centerW.wheel, 80, thirdPin.pinion, 10, P.center.x, P.center.z, P.third.x, P.third.z);
phasePair(thirdW.wheel, 75, fourthPin.pinion, 10, P.third.x, P.third.z, P.fourth.x, P.fourth.z);
phasePair(fourthW.wheel, 80, escapePin.pinion, 8, P.fourth.x, P.fourth.z, P.escape.x, P.escape.z);
/* barrel -> center pinion : barrel drum is the driver */
{
  const al = Math.atan2(P.center.z - P.barrel.z, P.center.x - P.barrel.x);
  (barrelGroup.children[0] as THREE.Mesh).rotation.y = -al;
  centerPin.pinion.rotation.y = -(al + Math.PI) - Math.PI / 12;
}
for (const w of [centerW, thirdW, fourthW, escapeW]) addExplode(w.group, undefined, 7);
for (const p of [centerPin, thirdPin, fourthPin, escapePin]) addExplode(p.group, undefined, 7);
addExplode(centerW.group, new THREE.Vector3(0, -0.3, 0.95), 6.5);
addExplode(centerPin.group, new THREE.Vector3(0, -1, 0), 3.5);

/* ============================== build: motion works ============================== */
const cannonPinion = new THREE.Group();
{
  const gear = gearMesh(10, MODULE, 0.35, matSteel, { add: 1.0, ded: 0.9, tipW: 0.4, rootW: 0.55, hole: 0.2 });
  gear.position.y = 2.12;
  cannonPinion.add(gear);
  const tube = cyl(0.3, 2.06, matSteel, 16);
  tube.position.y = 2.48;
  cannonPinion.add(tube);
}
scene.add(cannonPinion);
reg(cannonPinion, 'cannon_pinion');
addExplode(cannonPinion, new THREE.Vector3(0, 1, 0), 4);

const minuteWheel = new THREE.Group();
minuteWheel.position.set(MINUTE_WHEEL_POS.x, 0, MINUTE_WHEEL_POS.z);
{
  const gear = gearMesh(30, MODULE, 0.16, matSteel, { hole: 0.14 });
  gear.position.y = 2.08;
  minuteWheel.add(gear);
  const pin = pinionMesh(8, MODULE, 0.4, matSteelPolished);
  pin.position.y = 2.45;
  minuteWheel.add(pin);
  const st = cyl(0.11, 0.85, matSteelPolished, 10);
  st.position.y = 2.3;
  minuteWheel.add(st);
}
scene.add(minuteWheel);
reg(minuteWheel, 'minute_wheel');
addExplode(minuteWheel, new THREE.Vector3(0, 0.5, 0.87), 5.5);

const hourWheel = new THREE.Group();
{
  const ring = gearMesh(32, MODULE, 0.16, matBrass, { hole: 0.62 });
  ring.position.y = 2.53;
  hourWheel.add(ring);
  const tube = cyl(0.7, 0.54, matBrass, 24);
  tube.position.y = 2.88;
  hourWheel.add(tube);
}
scene.add(hourWheel);
reg(hourWheel, 'hour_wheel');
addExplode(hourWheel, new THREE.Vector3(0, 1, 0), 7);

/* cannon -> minute -> hour phasing (cosmetic) */
{
  const cannonGear = cannonPinion.children[0] as THREE.Mesh;
  const minGear = minuteWheel.children[0] as THREE.Mesh;
  const minPin = minuteWheel.children[1] as THREE.Mesh;
  const hourRing = hourWheel.children[0] as THREE.Mesh;
  cannonGear.rotation.y = -Math.PI / 2;
  minGear.rotation.y = -(Math.PI / 2 + Math.PI) - Math.PI / 30;
  minPin.rotation.y = Math.PI / 2;
  hourRing.rotation.y = -(-Math.PI / 2 + Math.PI) - Math.PI / 32;
}

/* ============================== hands ============================== */
function makeHand(name: string, pos: { x: number; z: number }, y: number, len: number, tail: number, w: number, mat: THREE.Material): THREE.Group {
  const g = new THREE.Group();
  g.position.set(pos.x, 0, pos.z);
  const main = box(len + tail, 0.06, w, mat);
  main.position.set((len - tail) / 2, y, 0);
  g.add(main);
  const boss = cyl(w * 1.4, 0.1, mat, 14);
  boss.position.y = y;
  g.add(boss);
  scene.add(g);
  reg(g, name);
  return g;
}
const minuteHand = makeHand('minute_hand', P.center, 3.48, 3.85, 0.55, 0.17, matBlued);
const hourHand = makeHand('hour_hand', P.center, 3.18, 2.35, 0.5, 0.21, matBlued);
const secondHand = makeHand('second_hand', P.fourth, 3.39, 2.9, 0.8, 0.1, matBlued);
addExplode(minuteHand, new THREE.Vector3(0, 1, 0), 10);
addExplode(hourHand, new THREE.Vector3(0, 1, 0), 8.5);
addExplode(secondHand, undefined, 7);

/* ============================== build: escapement ============================== */
const palletFork = new THREE.Group();
palletFork.position.set(P.pallet.x, 2.65, P.pallet.z);
{
  const body = box(1.3, 0.12, 0.22, matSteel);
  body.position.set(0.5, 0, 0);
  palletFork.add(body);
  const a25 = 25 * D2R;
  for (const s of [1, -1]) {
    const arm = box(0.95, 0.1, 0.14, matSteel);
    arm.position.set(0.55 * Math.cos(a25), 0, s * 0.55 * Math.sin(a25));
    arm.rotation.y = -s * a25;
    palletFork.add(arm);
    const stone = box(0.24, 0.14, 0.1, matRuby);
    stone.position.set(1.05 * Math.cos(a25), 0, s * 1.05 * Math.sin(a25));
    stone.rotation.y = -s * a25;
    palletFork.add(stone);
  }
  const tail = box(1.5, 0.1, 0.16, matSteel);
  tail.position.set(-0.75, 0, 0);
  palletFork.add(tail);
  for (const s of [1, -1]) {
    const horn = box(0.26, 0.1, 0.07, matSteel);
    horn.position.set(-SLOT_FROM_PALLET, 0, s * 0.105);
    palletFork.add(horn);
  }
  const staff = cyl(0.07, 0.59, matSteelPolished, 10);
  staff.position.y = 0.195;
  palletFork.add(staff);
}
scene.add(palletFork);
reg(palletFork, 'pallet_fork');
addExplode(palletFork, undefined, 6);

const balanceWheel = new THREE.Group();
balanceWheel.position.set(P.balance.x, 0, P.balance.z);
{
  const rim = new THREE.Mesh(flatExtrude(ringShape(4.0, 3.55), 0.16, 0.02), matSteel);
  rim.position.y = 3.62;
  rim.castShadow = true; rim.receiveShadow = true;
  balanceWheel.add(rim);
  const arms = box(7.3, 0.14, 0.5, matSteel);
  arms.position.y = 3.62;
  balanceWheel.add(arms);
  for (let i = 0; i < 8; i++) {
    const a = (i * TAU) / 8 + 0.2;
    const sc = cyl(0.14, 0.3, matBrass, 10);
    sc.position.set(Math.cos(a) * 3.78, 3.62, Math.sin(a) * 3.78);
    sc.rotation.set(0, a, -Math.PI / 2);
    balanceWheel.add(sc);
  }
  const staff = cyl(0.09, 1.77, matSteelPolished, 12);
  staff.position.y = 3.465;
  balanceWheel.add(staff);
  const roller = cyl(0.45, 0.12, matSteelPolished, 18);
  roller.position.y = 2.84;
  balanceWheel.add(roller);
  const jewel = cyl(0.045, 0.2, matRuby, 10);
  jewel.position.set(0.465, 2.71, 0.294);
  balanceWheel.add(jewel);
}
scene.add(balanceWheel);
reg(balanceWheel, 'balance_wheel');
addExplode(balanceWheel, undefined, 8);

/* hairspring : breathing flat spiral, inner end on staff, outer end at stud */
const HS_N = 260;
const hsGeo = new THREE.BufferGeometry();
const hsPos = new Float32Array(HS_N * 2 * 3);
hsGeo.setAttribute('position', new THREE.BufferAttribute(hsPos, 3));
{
  const idx: number[] = [];
  for (let i = 0; i < HS_N - 1; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  hsGeo.setIndex(idx);
}
const cockFoot = polar(0, 0, 9.6, 250);
const toFoot = { x: cockFoot.x - P.balance.x, z: cockFoot.z - P.balance.z };
{
  const L = Math.hypot(toFoot.x, toFoot.z);
  toFoot.x /= L; toFoot.z /= L;
}
const studPos = { x: P.balance.x + toFoot.x * 1.85, z: P.balance.z + toFoot.z * 1.85 };
const HS_A0 = Math.atan2(studPos.z - P.balance.z, studPos.x - P.balance.x);
const hairspring = new THREE.Mesh(hsGeo, new THREE.MeshStandardMaterial({ color: 0x2a52c8, metalness: 0.95, roughness: 0.32, side: THREE.DoubleSide, envMapIntensity: 1.2 }));
hairspring.position.set(P.balance.x, 3.95, P.balance.z);
hairspring.frustumCulled = false;
hairspring.castShadow = true;
scene.add(hairspring);
reg(hairspring, 'hairspring');
addExplode(hairspring, new THREE.Vector3(0, 1, 0), 9);
function updateHairspring(phi: number): void {
  const rIn = 0.42, rOut = 1.85, turns = 4.5, h = 0.07;
  const thetaTotal = turns * TAU;
  const breathe = 1 + 0.06 * (phi / (1.2 * Math.PI));
  for (let i = 0; i < HS_N; i++) {
    const t = i / (HS_N - 1);
    const ang = HS_A0 + (phi + thetaTotal) * (1 - t);
    const r = (rOut - (rOut - rIn) * t) * (1 + (breathe - 1) * (1 - t));
    const x = Math.cos(ang) * r, z = Math.sin(ang) * r;
    const j = i * 6;
    hsPos[j] = x; hsPos[j + 1] = -h; hsPos[j + 2] = z;
    hsPos[j + 3] = x; hsPos[j + 4] = h; hsPos[j + 5] = z;
  }
  (hsGeo.getAttribute('position') as THREE.BufferAttribute).needsUpdate = true;
  hsGeo.computeVertexNormals();
}
updateHairspring(0);

/* ============================== bridges / cock ============================== */
const barrelBridge = new THREE.Group();
scene.add(barrelBridge);
reg(barrelBridge, 'barrel_bridge');
{
  const discShape = new THREE.Shape().absarc(P.barrel.x, -P.barrel.z, 3.6, 0, TAU, false);
  const hole = new THREE.Path();
  hole.absarc(P.barrel.x, -P.barrel.z, 0.45, 0, TAU, true);
  discShape.holes.push(hole);
  const disc = new THREE.Mesh(flatExtrude(discShape, 0.3, 0.05), matGiltBridge);
  disc.position.y = 2.05;
  disc.castShadow = true; disc.receiveShadow = true;
  barrelBridge.add(disc);
  const s1 = new THREE.Mesh(flatExtrude(capsuleShape(P.barrel.x, P.barrel.z, 7.6, 0.6, 1.5), 0.3, 0.05), matGiltBridge);
  s1.position.y = 2.05; s1.castShadow = true;
  barrelBridge.add(s1);
  const s2 = new THREE.Mesh(flatExtrude(capsuleShape(7.6, 0.6, 9.7, -0.4, 1.4), 0.3, 0.05), matGiltBridge);
  s2.position.y = 2.05; s2.castShadow = true;
  barrelBridge.add(s2);
  const engr = new THREE.Mesh(
    new THREE.PlaneGeometry(5.6, 1.4),
    new THREE.MeshBasicMaterial({ map: engravingTexture(), transparent: true, depthWrite: false })
  );
  engr.rotation.x = -Math.PI / 2;
  engr.position.set(5.3, 2.215, -0.9);
  engr.renderOrder = 2;
  barrelBridge.add(engr);
}
addExplode(barrelBridge, undefined, 9);

const trainBridge = new THREE.Group();
scene.add(trainBridge);
reg(trainBridge, 'train_bridge');
{
  const foot = polar(0, 0, 10.2, 185);
  const segs: Array<[number, number, number, number, number]> = [
    [foot.x, foot.z, P.third.x, P.third.z, 1.5],
    [P.third.x, P.third.z, P.fourth.x, P.fourth.z, 1.5],
    [P.fourth.x, P.fourth.z, P.escape.x, P.escape.z, 1.4],
    [P.escape.x, P.escape.z, P.pallet.x, P.pallet.z, 1.0]
  ];
  for (const s of segs) {
    const m = new THREE.Mesh(flatExtrude(capsuleShape(s[0], s[1], s[2], s[3], s[4]), 0.25, 0.04), matGiltBridge);
    m.position.y = 2.975;
    m.castShadow = true; m.receiveShadow = true;
    trainBridge.add(m);
  }
}
addExplode(trainBridge, undefined, 9);

const balanceCock = new THREE.Group();
scene.add(balanceCock);
reg(balanceCock, 'balance_cock');
{
  const arm = new THREE.Mesh(flatExtrude(capsuleShape(cockFoot.x, cockFoot.z, P.balance.x, P.balance.z, 1.5), 0.3, 0.05), matGiltBridge);
  arm.position.y = 4.3;
  arm.castShadow = true; arm.receiveShadow = true;
  balanceCock.add(arm);
  const bossShape = new THREE.Shape().absarc(P.balance.x, -P.balance.z, 1.1, 0, TAU, false);
  const bh = new THREE.Path();
  bh.absarc(P.balance.x, -P.balance.z, 0.2, 0, TAU, true);
  bossShape.holes.push(bh);
  const boss = new THREE.Mesh(flatExtrude(bossShape, 0.3, 0.05), matGiltBridge);
  boss.position.y = 4.3;
  boss.castShadow = true;
  balanceCock.add(boss);
  const stud = cyl(0.12, 0.5, matBlued, 10);
  stud.position.set(studPos.x, 4.1, studPos.z);
  balanceCock.add(stud);
  reg(stud, 'stud');
}
addExplode(balanceCock, undefined, 9);

/* ============================== winding works ============================== */
const crownWheel = new THREE.Group();
{
  const cw = gearMesh(19, 0.1, 0.16, matSteel, { hole: 0.15 });
  cw.position.set(6.823, 1.53, 0.647);
  crownWheel.add(cw);
}
scene.add(crownWheel);
reg(crownWheel, 'crown_wheel');
addExplode(crownWheel, undefined, 8);

const stemGroup = new THREE.Group();
{
  const st = cyl(0.14, 3.6, matSteelPolished, 12);
  st.position.set(9.45, 1.5, 0.32);
  st.rotation.set(0, 0.114, Math.PI / 2);
  stemGroup.add(st);
}
scene.add(stemGroup);
reg(stemGroup, 'stem');
addExplode(stemGroup, undefined, 9);

const crown = new THREE.Group();
{
  const c = cyl(1.05, 0.75, matSteel, 28);
  c.position.set(11.55, 1.5, 0.1);
  c.rotation.set(0, 0.114, Math.PI / 2);
  crown.add(c);
  const ribs = box(0.78, 2.2, 0.16, matSteelDark);
  ribs.position.set(11.55, 1.5, 0.1);
  ribs.rotation.set(0, 0.114, Math.PI / 2);
  crown.add(ribs);
}
scene.add(crown);
reg(crown, 'crown');
addExplode(crown, undefined, 10);

const settingWheel = new THREE.Group();
{
  const sw = gearMesh(12, 0.1, 0.14, matSteel, { hole: 0.12 });
  sw.position.set(7.85, 1.36, 0.62);
  settingWheel.add(sw);
}
scene.add(settingWheel);
reg(settingWheel, 'setting_wheel');
addExplode(settingWheel, undefined, 8);

const settingLever = new THREE.Group();
{
  const lv = box(1.6, 0.08, 0.25, matSteel);
  lv.position.set(8.3, 1.62, 1.15);
  lv.rotation.y = -0.5;
  settingLever.add(lv);
  const finger = box(0.5, 0.08, 0.12, matSteel);
  finger.position.set(7.7, 1.62, 0.85);
  finger.rotation.y = -0.5;
  settingLever.add(finger);
}
scene.add(settingLever);
reg(settingLever, 'setting_lever');
addExplode(settingLever, undefined, 8);

const click = new THREE.Group();
{
  const pawl = box(1.2, 0.12, 0.28, matSteel);
  pawl.position.set(2.35, 1.54, -3.55);
  pawl.rotation.y = 0.6;
  click.add(pawl);
}
scene.add(click);
reg(click, 'click');
addExplode(click, undefined, 7);

/* ============================== jewels (17) with chatons ============================== */
function makeJewel(i: number, x: number, y: number, z: number, parent: THREE.Object3D): void {
  const chaton = cyl(0.42, 0.14, matBrass, 20);
  chaton.position.set(x, y + 0.07, z);
  parent.add(chaton);
  const ruby = cyl(0.26, 0.12, matRuby, 18);
  ruby.position.set(x, y + 0.14, z);
  parent.add(ruby);
  reg(ruby, 'jewel_' + i);
}
/* plate side (children of plate -> travel with it) */
const plateJewels: Array<[number, number, number]> = [
  [2, P.balance.x, P.balance.z],
  [4, P.pallet.x, P.pallet.z],
  [6, P.escape.x, P.escape.z],
  [8, P.fourth.x, P.fourth.z],
  [10, P.third.x, P.third.z],
  [11, 0, 0],
  [13, MINUTE_WHEEL_POS.x, MINUTE_WHEEL_POS.z],
  [14, 6.823, 0.647],
  [15, 7.85, 0.62],
  [16, 2.9, -3.9],
  [17, P.barrel.x, P.barrel.z]
];
for (const [i, x, z] of plateJewels) makeJewel(i, x, 0.02, z, plate);
/* bridge side */
makeJewel(1, P.balance.x, 4.45, P.balance.z, balanceCock);
makeJewel(3, P.pallet.x, 3.1, P.pallet.z, trainBridge);
makeJewel(5, P.escape.x, 3.1, P.escape.z, trainBridge);
makeJewel(7, P.fourth.x, 3.1, P.fourth.z, trainBridge);
makeJewel(9, P.third.x, 3.1, P.third.z, trainBridge);
makeJewel(12, P.barrel.x, 2.2, P.barrel.z, barrelBridge);

/* ============================== screws (blued, slotted) ============================== */
function makeScrew(i: number, x: number, y: number, z: number, parent: THREE.Object3D): void {
  const head = cyl(0.3, 0.14, matBlued, 16);
  head.position.set(x, y + 0.07, z);
  parent.add(head);
  const slot = box(0.44, 0.03, 0.09, matSlot);
  slot.position.set(x, y + 0.12, z);
  slot.rotation.y = (i * 0.7) % Math.PI;
  parent.add(slot);
  reg(head, 'screw_' + i);
}
makeScrew(1, P.barrel.x + 2.9 * Math.cos(200 * D2R), 2.2, P.barrel.z + 2.9 * Math.sin(200 * D2R), barrelBridge);
makeScrew(2, 9.35, 2.2, -0.55, barrelBridge);
makeScrew(3, -9.5, 3.1, -0.75, trainBridge);
makeScrew(4, -3.7, 3.1, -0.5, trainBridge);
makeScrew(5, 0.2, 3.1, -4.6, trainBridge);
makeScrew(6, cockFoot.x, 4.45, cockFoot.z, balanceCock);
makeScrew(7, 7.8, 0.02, 6.6, plate);
makeScrew(8, -7.5, 0.02, 6.8, plate);

/* ============================== labels ============================== */
const labelSprites: THREE.Sprite[] = [];
function makeLabel(text: string, x: number, y: number, z: number): void {
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: labelTexture(text), transparent: true, depthTest: false }));
  sp.position.set(x, y, z);
  sp.scale.set(2.7, 0.68, 1);
  sp.renderOrder = 999;
  scene.add(sp);
  labelSprites.push(sp);
}
makeLabel('Barrel · 72 t', P.barrel.x, 5.3, P.barrel.z);
makeLabel('Mainspring', P.barrel.x + 2.4, 4.8, P.barrel.z - 2.4);
makeLabel('Ratchet wheel', P.barrel.x - 2.6, 4.7, P.barrel.z + 2.4);
makeLabel('Center wheel · 80 t', 0, 5.0, 0);
makeLabel('Cannon pinion', 1.9, 4.5, 1.5);
makeLabel('Hour wheel', -2.1, 4.4, 1.3);
makeLabel('Minute wheel', 0.4, 4.6, 3.6);
makeLabel('Third wheel · 75 t', P.third.x, 5.0, P.third.z);
makeLabel('Fourth wheel · 80 t', P.fourth.x - 1.2, 5.0, P.fourth.z - 1.2);
makeLabel('Escape wheel · 15 t', P.escape.x + 1.4, 5.2, P.escape.z + 1.0);
makeLabel('Pallet fork', P.pallet.x - 1.6, 4.9, P.pallet.z - 1.2);
makeLabel('Balance · 2.5 Hz', P.balance.x, 5.6, P.balance.z);
makeLabel('Hairspring', P.balance.x + 2.8, 4.9, P.balance.z - 1.4);
makeLabel('Balance cock', cockFoot.x, 5.3, cockFoot.z);
makeLabel('Crown', 11.6, 3.4, 0.1);
makeLabel('Main plate · perlage', 8.2, 2.6, 6.8);
makeLabel('Barrel bridge · côtes de Genève', 5.3, 3.6, -3.4);

/* ============================== UI ============================== */
{
  const style = document.createElement('style');
  style.textContent = `
    body { margin:0; overflow:hidden; background:#07080a; }
    #ui { position:fixed; left:12px; bottom:12px; display:flex; gap:8px; z-index:10; }
    #ui button { background:rgba(20,22,26,.82); color:#cfd6e0; border:1px solid #3a4150; border-radius:6px;
      padding:6px 12px; font:12px "Segoe UI",Arial,sans-serif; cursor:pointer; }
    #ui button:hover { background:rgba(46,52,64,.9); }
    #title { position:fixed; left:12px; top:10px; color:#aeb6c2; font:12px "Segoe UI",Arial,sans-serif; z-index:10;
      text-shadow:0 1px 2px #000; }
  `;
  document.head.appendChild(style);
  const title = document.createElement('div');
  title.id = 'title';
  title.textContent = 'ETA/Unitas 6497-1 · hand-wound · 17 jewels · 18 000 vph (2.5 Hz) · keys: E explode, P pause, L labels, R reset';
  document.body.appendChild(title);
  const ui = document.createElement('div');
  ui.id = 'ui';
  document.body.appendChild(ui);
  const mk = (txt: string, fn: () => void): void => {
    const b = document.createElement('button');
    b.textContent = txt;
    b.addEventListener('click', fn);
    ui.appendChild(b);
  };
  mk('Explode (E)', () => { explodeTarget = explodeTarget > 0.5 ? 0 : 1; });
  mk('Pause (P)', () => { watch.paused = !watch.paused; });
  mk('Labels (L)', () => { const v = !labelSprites[0].visible; for (const s of labelSprites) s.visible = v; });
  mk('Reset (R)', () => { watch.reset(); });
  window.addEventListener('keydown', (ev: KeyboardEvent) => {
    const k = ev.key.toLowerCase();
    if (k === 'e') explodeTarget = explodeTarget > 0.5 ? 0 : 1;
    else if (k === 'p') watch.paused = !watch.paused;
    else if (k === 'l') { const v = !labelSprites[0].visible; for (const s of labelSprites) s.visible = v; }
    else if (k === 'r') watch.reset();
  });
}

/* ============================== resize ============================== */
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);
});

/* ============================== animation loop ============================== */
const clock = new THREE.Clock();
let firstFrame = false;

function applyAngles(s: WatchState): void {
  barrelGroup.rotation.y = s.barrel;
  centerW.group.rotation.y = s.center;
  centerPin.group.rotation.y = s.center;
  cannonPinion.rotation.y = s.center;
  thirdW.group.rotation.y = s.third;
  thirdPin.group.rotation.y = s.third;
  fourthW.group.rotation.y = s.fourth;
  fourthPin.group.rotation.y = s.fourth;
  escapeW.group.rotation.y = s.escape;
  escapePin.group.rotation.y = s.escape;
  palletFork.rotation.y = FORK_BASE + s.pallet;
  balanceWheel.rotation.y = s.balance;
  minuteWheel.rotation.y = -s.center * (10 / 30);
  hourWheel.rotation.y = s.hour;
  minuteHand.rotation.y = s.minute;
  hourHand.rotation.y = s.hour;
  secondHand.rotation.y = s.second;
}

function loop(): void {
  const delta = Math.min(clock.getDelta(), 0.1);
  if (!watch.paused) watch.step(Math.min(delta, 1 / 30));
  const diff = explodeTarget - explodeFactor;
  if (Math.abs(diff) > 0.0005) {
    explodeFactor += Math.sign(diff) * Math.min(delta / 1.1, Math.abs(diff));
    applyExplode(explodeFactor);
  }
  controls.update();
  const s = watch.state();
  applyAngles(s);
  updateHairspring(s.balance);
  bokehFocus.value = camera.position.distanceTo(controls.target);
  composer.render();
  if (!firstFrame) {
    firstFrame = true;
    (window as any).__ready = true;
  }
}
renderer.setAnimationLoop(loop);

/* expose for testing */
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
```