```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

/* =========================================================
   UNITAS 6497-1 style hand-wound movement (simplified shapes,
   real mechanics: 2.5 Hz beat, half-tooth escape, 5 beats/s)
   Units: 1 unit = 1 mm. Movement lies in the x-z plane, y up.
   ========================================================= */

// ---------- renderer / scene / camera ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x07080b);
scene.fog = new THREE.Fog(0x07080b, 42, 100);

const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.1, 220);
camera.position.set(15.5, 15.5, 20.5);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0.4, 1.4, 0.8);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 8;
controls.maxDistance = 60;
controls.maxPolarAngle = Math.PI * 0.52;

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

// ---------- lights : studio macro setup ----------
const key = new THREE.DirectionalLight(0xfff1dd, 2.3);
key.position.set(10, 19, 12);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -17; key.shadow.camera.right = 17;
key.shadow.camera.top = 17; key.shadow.camera.bottom = -17;
key.shadow.camera.near = 3; key.shadow.camera.far = 55;
key.shadow.bias = -0.00025;
key.shadow.normalBias = 0.03;
scene.add(key);

const fill = new THREE.DirectionalLight(0xbdd0ff, 0.55);
fill.position.set(-16, 10, -4);
scene.add(fill);

const rim = new THREE.DirectionalLight(0xffe8c8, 1.35);
rim.position.set(-7, 14, -17);
scene.add(rim);

const hemi = new THREE.HemisphereLight(0x93a9c9, 0x14100c, 0.45);
scene.add(hemi);

// ---------- canvas textures (all procedural, no external assets) ----------
function makeCanvas(w: number, h: number, draw: (g: CanvasRenderingContext2D) => void): HTMLCanvasElement {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d')!;
  draw(g);
  return c;
}
function canvasTexture(c: HTMLCanvasElement, srgb = true): THREE.CanvasTexture {
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}

// Geneva stripes (cotes de Geneve) for the bridges
const genevaTex = canvasTexture(makeCanvas(512, 512, (g) => {
  for (let x = 0; x < 512; x++) {
    const t = (x % 92) / 92;
    const v = Math.pow(Math.sin(Math.PI * t), 1.35);
    const r = Math.round(112 + v * 128);
    const gg = Math.round(86 + v * 108);
    const b = Math.round(38 + v * 78);
    g.fillStyle = `rgb(${r},${gg},${b})`;
    g.fillRect(x, 0, 1, 512);
  }
  g.globalAlpha = 0.09;
  for (let i = 0; i < 1200; i++) {
    g.fillStyle = i % 2 ? '#ffffff' : '#1a1208';
    g.fillRect(Math.random() * 512, Math.random() * 512, 2, 2);
  }
  g.globalAlpha = 1;
}));
genevaTex.wrapS = genevaTex.wrapT = THREE.RepeatWrapping;
genevaTex.repeat.set(0.22, 0.22);

// Perlage (overlapping circular grain) for the main plate
const perlageTex = canvasTexture(makeCanvas(512, 512, (g) => {
  g.fillStyle = '#75797f';
  g.fillRect(0, 0, 512, 512);
  const cell = 52, r = 45;
  for (let row = 0; row < 12; row++) {
    for (let col = 0; col < 12; col++) {
      const cx = col * cell + (row % 2 ? cell / 2 : 0);
      const cy = row * cell;
      const grad = g.createRadialGradient(cx - 9, cy - 9, 4, cx, cy, r);
      grad.addColorStop(0, 'rgba(255,255,255,0.36)');
      grad.addColorStop(0.5, 'rgba(255,255,255,0.07)');
      grad.addColorStop(1, 'rgba(0,0,0,0.32)');
      g.fillStyle = grad;
      g.beginPath(); g.arc(cx, cy, r, 0, Math.PI * 2); g.fill();
    }
  }
}));
perlageTex.wrapS = perlageTex.wrapT = THREE.RepeatWrapping;
perlageTex.repeat.set(4, 4);

// Engraved text for the bridge
const engraveTex = canvasTexture(makeCanvas(2048, 192, (g) => {
  g.clearRect(0, 0, 2048, 192);
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.font = '600 92px Georgia, "Times New Roman", serif';
  g.fillStyle = 'rgba(255,238,190,0.45)';
  g.fillText('UNITAS 6497 17 JEWELS SWISS MADE', 1024, 102);
  g.fillStyle = 'rgba(34,20,6,0.92)';
  g.fillText('UNITAS 6497 17 JEWELS SWISS MADE', 1024, 96);
}));

// ---------- materials ----------
const matBrass = new THREE.MeshPhysicalMaterial({ color: 0xd2a558, metalness: 1.0, roughness: 0.3, clearcoat: 0.35, clearcoatRoughness: 0.25, envMapIntensity: 1.05 });
const matBrassWheel = new THREE.MeshPhysicalMaterial({ color: 0xd8b365, metalness: 1.0, roughness: 0.22, clearcoat: 0.4, clearcoatRoughness: 0.2, envMapIntensity: 1.1 });
const matSteel = new THREE.MeshPhysicalMaterial({ color: 0xd7dae0, metalness: 1.0, roughness: 0.18, clearcoat: 0.45, clearcoatRoughness: 0.15, envMapIntensity: 1.15 });
const matSteelDark = new THREE.MeshPhysicalMaterial({ color: 0x9ea3ac, metalness: 1.0, roughness: 0.28, envMapIntensity: 1.0 });
const matArbor = new THREE.MeshPhysicalMaterial({ color: 0xc6c9cf, metalness: 1.0, roughness: 0.16, clearcoat: 0.5, envMapIntensity: 1.15 });
const matBridge = new THREE.MeshPhysicalMaterial({ map: genevaTex, color: 0xffffff, metalness: 1.0, roughness: 0.36, clearcoat: 0.55, clearcoatRoughness: 0.28, envMapIntensity: 1.15 });
const matPlateSide = new THREE.MeshPhysicalMaterial({ color: 0x8b9097, metalness: 1.0, roughness: 0.42, envMapIntensity: 0.9 });
const matPlateTop = new THREE.MeshPhysicalMaterial({ map: perlageTex, color: 0xffffff, metalness: 1.0, roughness: 0.36, envMapIntensity: 1.0 });
const matBlued = new THREE.MeshPhysicalMaterial({ color: 0x1e2c55, metalness: 0.92, roughness: 0.26, clearcoat: 0.7, clearcoatRoughness: 0.18, envMapIntensity: 1.1 });
const matHairspring = new THREE.MeshPhysicalMaterial({ color: 0x2c4070, metalness: 0.9, roughness: 0.3, clearcoat: 0.5, envMapIntensity: 1.1 });
const matJewel = new THREE.MeshPhysicalMaterial({ color: 0xc8152f, metalness: 0.1, roughness: 0.06, transmission: 0.6, thickness: 1.1, ior: 1.77, clearcoat: 1.0, clearcoatRoughness: 0.05, emissive: 0x2b000a, envMapIntensity: 1.4 });
const matGold = new THREE.MeshPhysicalMaterial({ color: 0xd8b457, metalness: 1.0, roughness: 0.18, clearcoat: 0.6, envMapIntensity: 1.2 });
const matSpring = new THREE.MeshPhysicalMaterial({ color: 0x373a41, metalness: 0.95, roughness: 0.42, envMapIntensity: 0.8 });
const matPalletStone = new THREE.MeshPhysicalMaterial({ color: 0x4b2a63, metalness: 0.2, roughness: 0.08, clearcoat: 1.0, envMapIntensity: 1.2 });
const matSlot = new THREE.MeshStandardMaterial({ color: 0x101018, roughness: 0.6, metalness: 0.4 });
const matGround = new THREE.MeshStandardMaterial({ color: 0x11131a, roughness: 0.5, metalness: 0.35 });

// ---------- gear / shape helpers ----------
const MODULE = 0.1;

function gearGeometry(teeth: number, module_: number, thickness: number, opts: { pointy?: boolean; holeRadius?: number } = {}): THREE.ExtrudeGeometry {
  const rp = (module_ * teeth) / 2;
  const rt = rp + module_ * (opts.pointy ? 1.02 : 0.8);
  const rd = rp - module_ * 0.85;
  const step = (Math.PI * 2) / teeth;
  const tipHalf = step * (opts.pointy ? 0.05 : 0.15);
  const shape = new THREE.Shape();
  const P = (r: number, a: number) => [Math.cos(a) * r, Math.sin(a) * r] as const;
  const start = P(rd, -step * 0.4);
  shape.moveTo(start[0], start[1]);
  for (let i = 0; i < teeth; i++) {
    const c = i * step;
    const pA = P(rd, c - step * 0.4);
    const pB = P(rt, c - tipHalf);
    const pC = P(rt, c + tipHalf);
    const pD = P(rd, c + step * 0.4);
    shape.lineTo(pA[0], pA[1]);
    shape.lineTo(pB[0], pB[1]);
    shape.lineTo(pC[0], pC[1]);
    shape.lineTo(pD[0], pD[1]);
  }
  shape.closePath();
  if (opts.holeRadius && opts.holeRadius > 0) {
    const hole = new THREE.Path();
    hole.absarc(0, 0, opts.holeRadius, 0, Math.PI * 2, true);
    shape.holes.push(hole);
  }
  const bevel = Math.min(0.05, thickness * 0.18);
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness - 2 * bevel,
    steps: 1,
    bevelEnabled: true,
    bevelThickness: bevel,
    bevelSize: bevel * 0.9,
    bevelSegments: 2,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, bevel - thickness / 2, 0);
  return geo;
}

function stadiumShape(span: number, width: number): THREE.Shape {
  const r = width / 2;
  const hl = span / 2;
  const s = new THREE.Shape();
  s.moveTo(-hl, -r);
  s.lineTo(hl, -r);
  s.absarc(hl, 0, r, -Math.PI / 2, Math.PI / 2, false);
  s.lineTo(-hl, r);
  s.absarc(-hl, 0, r, Math.PI / 2, Math.PI * 1.5, false);
  s.closePath();
  return s;
}

function extrudeFlat(shape: THREE.Shape, thickness: number, bevel = 0.06): THREE.ExtrudeGeometry {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness - 2 * bevel,
    steps: 1,
    bevelEnabled: true,
    bevelThickness: bevel,
    bevelSize: bevel * 0.9,
    bevelSegments: 2,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, bevel - thickness / 2, 0);
  return geo;
}

function addSpokes(group: THREE.Group, count: number, innerR: number, outerR: number, width: number, height: number, material: THREE.Material): void {
  const inner = innerR - 0.25;
  const outer = outerR + 0.22;
  const len = outer - inner;
  for (let i = 0; i < count; i++) {
    const geo = new THREE.BoxGeometry(len, height, width);
    geo.translate(inner + len / 2, 0, 0);
    const m = new THREE.Mesh(geo, material);
    m.rotation.y = (i * Math.PI * 2) / count + (count === 4 ? Math.PI / 4 : 0);
    m.castShadow = true;
    group.add(m);
  }
}

function cylinder(r: number, h: number, material: THREE.Material, segments = 40): THREE.Mesh {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, segments), material);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

// parts registry for explode()
interface PartEntry { obj: THREE.Object3D; base: THREE.Vector3; vec: THREE.Vector3; }
const parts: PartEntry[] = [];
function registerPart(obj: THREE.Object3D, name: string, lift: number, radial: number): THREE.Object3D {
  obj.name = name;
  const p = obj.position;
  const dir = new THREE.Vector3(p.x, 0, p.z);
  const len = dir.length();
  if (len > 0.5) dir.normalize(); else dir.set(0, 0, 0);
  parts.push({ obj, base: p.clone(), vec: new THREE.Vector3(dir.x * radial, lift, dir.z * radial) });
  scene.add(obj);
  return obj;
}

// ---------- layout (x, z), y = height ----------
const BARREL = { x: -3.95, z: 1.44 };
const CENTER = { x: 0, z: 0 };
const THIRD = { x: 0.78, z: 4.43 };
const FOURTH = { x: 4.63, z: 6.22 };
const ESCAPE = { x: 8.23, z: 3.7 };
const PALLET = { x: 7.41, z: 5.22 };
const BALANCE = { x: 6.6, z: 6.7 };

// ---------- main plate ----------
const plate = new THREE.Mesh(
  new THREE.CylinderGeometry(12.0, 12.0, 2.4, 96, 1, false),
  [matPlateSide, matPlateTop, matPlateSide]
);
plate.position.set(0, -1.2, 0);
plate.receiveShadow = true;
plate.castShadow = true;
const plateRim = new THREE.Mesh(new THREE.TorusGeometry(11.96, 0.16, 12, 96), matSteelDark);
plateRim.rotation.x = Math.PI / 2;
plateRim.position.y = 0.02;
plateRim.castShadow = true;
const plateGroup = new THREE.Group();
plateGroup.add(plate, plateRim);
registerPart(plateGroup, 'main_plate', 0, 0);

// ground (studio sweep, not a watch part)
const ground = new THREE.Mesh(new THREE.CircleGeometry(70, 48), matGround);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -2.45;
ground.receiveShadow = true;
scene.add(ground);

// ---------- barrel / mainspring ----------
const barrelGroup = new THREE.Group();
{
  const ring = new THREE.Mesh(gearGeometry(72, MODULE, 1.6, { holeRadius: 2.28 }), matBrass);
  ring.castShadow = true; ring.receiveShadow = true;
  barrelGroup.add(ring);
  const disc = cylinder(3.42, 0.14, matBrass, 72);
  disc.position.y = -0.73;
  barrelGroup.add(disc);
  addSpokes(barrelGroup, 6, 1.15, 2.28, 0.55, 1.0, matBrass);
  const hub = cylinder(1.15, 1.66, matBrass, 48);
  barrelGroup.add(hub);
}
barrelGroup.position.set(BARREL.x, 1.15, BARREL.z);
barrelGroup.userData = { teeth: 72, pinion: 0, radius: 3.6, pinionRadius: 0 };
registerPart(barrelGroup, 'mainspring_barrel', 1.6, 6.5);

// mainspring (flat spiral)
const springPts: THREE.Vector3[] = [];
{
  const total = 5.5 * Math.PI * 2;
  for (let i = 0; i <= 260; i++) {
    const t = i / 260;
    const a = t * total;
    const r = 0.62 + (3.15 - 0.62) * t;
    springPts.push(new THREE.Vector3(Math.cos(a) * r, 0, Math.sin(a) * r));
  }
}
const mainspring = new THREE.Mesh(
  new THREE.TubeGeometry(new THREE.CatmullRomCurve3(springPts), 320, 0.15, 6, false),
  matSpring
);
mainspring.castShadow = true;
mainspring.position.set(BARREL.x, 1.0, BARREL.z);
registerPart(mainspring, 'mainspring', 5.2, 6.5);

// barrel arbor (with winding square on top)
const arbor = new THREE.Group();
{
  const shaft = cylinder(0.3, 4.3, matArbor, 24);
  arbor.add(shaft);
  const square = new THREE.Mesh(new THREE.BoxGeometry(0.44, 0.34, 0.44), matBlued);
  square.position.y = 2.28;
  square.castShadow = true;
  arbor.add(square);
}
arbor.position.set(BARREL.x, 2.3, BARREL.z);
registerPart(arbor, 'arbor', 9.0, 3.0);

// ratchet wheel
const ratchet = new THREE.Group();
{
  const ring = new THREE.Mesh(gearGeometry(46, MODULE, 0.42, { holeRadius: 0.32 }), matSteel);
  ring.castShadow = true;
  ratchet.add(ring);
  const boss = cylinder(0.62, 0.5, matSteel, 32);
  ratchet.add(boss);
  addSpokes(ratchet, 4, 0.62, 2.05, 0.42, 0.3, matSteel);
}
ratchet.position.set(BARREL.x, 3.75, BARREL.z);
registerPart(ratchet, 'ratchet_wheel', 6.6, 6.5);

// click
const click = new THREE.Group();
{
  const body = new THREE.Mesh(new THREE.BoxGeometry(1.05, 0.18, 0.42), matBlued);
  body.position.x = -0.35;
  body.castShadow = true;
  click.add(body);
  const tip = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.16, 0.3), matBlued);
  tip.position.set(0.42, 0, -0.16);
  tip.rotation.y = 0.5;
  tip.castShadow = true;
  click.add(tip);
  const pivot = cylinder(0.16, 0.34, matSteel, 20);
  click.add(pivot);
}
click.position.set(BARREL.x + 2.5, 3.72, BARREL.z + 0.9);
click.rotation.y = -0.7;
registerPart(click, 'click', 6.2, 7.5);

// ---------- going train ----------
function makeWheel(name: string, teeth: number, thickness: number, mat: THREE.Material, holeR: number, hubR: number, spokes: number, opts: { pointy?: boolean } = {}): THREE.Group {
  const g = new THREE.Group();
  const ring = new THREE.Mesh(gearGeometry(teeth, MODULE, thickness, { pointy: !!opts.pointy, holeRadius: holeR }), mat);
  ring.castShadow = true; ring.receiveShadow = true;
  g.add(ring);
  const hub = cylinder(hubR, thickness + 0.34, mat, 40);
  g.add(hub);
  addSpokes(g, spokes, hubR, holeR, 0.46, thickness * 0.62, mat);
  g.name = name;
  return g;
}
function makePinion(name: string, leaves: number, thickness: number): THREE.Group {
  const g = new THREE.Group();
  const gear = new THREE.Mesh(gearGeometry(leaves, MODULE, thickness, { holeRadius: 0.17 }), matSteel);
  gear.castShadow = true;
  g.add(gear);
  g.name = name;
  return g;
}

const center_wheel = makeWheel('center_wheel', 80, 0.72, matBrassWheel, 2.2, 1.05, 5);
center_wheel.userData = { teeth: 80, pinion: 12, radius: 4.0, pinionRadius: 0.6 };
center_wheel.position.set(CENTER.x, 2.3, CENTER.z);
registerPart(center_wheel, 'center_wheel', 5.0, 2.0);

const center_pinion = makePinion('center_pinion', 12, 1.1);
center_pinion.position.set(CENTER.x, 1.15, CENTER.z);
registerPart(center_pinion, 'center_pinion', 2.6, 2.0);

const third_wheel = makeWheel('third_wheel', 75, 0.72, matBrassWheel, 2.05, 0.95, 5);
third_wheel.userData = { teeth: 75, pinion: 10, radius: 3.75, pinionRadius: 0.5 };
third_wheel.position.set(THIRD.x, 1.15, THIRD.z);
registerPart(third_wheel, 'third_wheel', 2.6, 6.5);

const third_pinion = makePinion('third_pinion', 10, 1.0);
third_pinion.position.set(THIRD.x, 2.3, THIRD.z);
registerPart(third_pinion, 'third_pinion', 5.6, 6.5);

const fourth_wheel = makeWheel('fourth_wheel', 80, 0.72, matBrassWheel, 2.2, 1.05, 5);
fourth_wheel.userData = { teeth: 80, pinion: 10, radius: 4.0, pinionRadius: 0.5 };
fourth_wheel.position.set(FOURTH.x, 2.3, FOURTH.z);
registerPart(fourth_wheel, 'fourth_wheel', 5.0, 5.5);

const fourth_pinion = makePinion('fourth_pinion', 10, 1.0);
fourth_pinion.position.set(FOURTH.x, 1.15, FOURTH.z);
registerPart(fourth_pinion, 'fourth_pinion', 3.0, 5.5);

const escape_wheel = makeWheel('escape_wheel', 15, 0.52, matSteel, 0.3, 0.42, 5, { pointy: true });
escape_wheel.userData = { teeth: 15, pinion: 8, radius: 0.75, pinionRadius: 0.4 };
escape_wheel.position.set(ESCAPE.x, 1.15, ESCAPE.z);
registerPart(escape_wheel, 'escape_wheel', 3.4, 6.0);

const escape_pinion = makePinion('escape_pinion', 8, 1.0);
escape_pinion.position.set(ESCAPE.x, 2.3, ESCAPE.z);
registerPart(escape_pinion, 'escape_pinion', 6.0, 6.0);

// ---------- pallet fork ----------
const palletFork = new THREE.Group();
{
  const pivot = cylinder(0.24, 0.8, matSteel, 24);
  palletFork.add(pivot);
  const body = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.34, 0.3), matSteel);
  body.position.set(-0.32, 0, 0);
  body.castShadow = true;
  palletFork.add(body);
  const heel = cylinder(0.38, 0.32, matSteelDark, 24);
  heel.position.set(-0.88, 0, 0);
  palletFork.add(heel);
  for (const side of [-1, 1]) {
    const arm = new THREE.Mesh(new THREE.BoxGeometry(0.98, 0.26, 0.22), matSteel);
    arm.position.set(0.55, 0, side * 0.3);
    arm.rotation.y = -side * 0.38;
    arm.castShadow = true;
    palletFork.add(arm);
    const stone = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.34, 0.3), matPalletStone);
    stone.position.set(1.04, 0, side * 0.5);
    stone.rotation.y = -side * 0.35;
    stone.castShadow = true;
    palletFork.add(stone);
  }
}
const palletDir = { x: ESCAPE.x - PALLET.x, z: ESCAPE.z - PALLET.z };
const palletBase = -Math.atan2(palletDir.z, palletDir.x);
palletFork.position.set(PALLET.x, 1.15, PALLET.z);
palletFork.rotation.y = palletBase;
registerPart(palletFork, 'pallet_fork', 4.2, 7.0);

// ---------- balance wheel & hairspring ----------
const balanceWheel = new THREE.Group();
{
  const rim = new THREE.Mesh(new THREE.TorusGeometry(2.3, 0.27, 20, 72), matSteel);
  rim.rotation.x = Math.PI / 2;
  rim.castShadow = true;
  balanceWheel.add(rim);
  const s1 = new THREE.Mesh(new THREE.BoxGeometry(4.05, 0.2, 0.5), matSteel);
  s1.castShadow = true;
  balanceWheel.add(s1);
  const s2 = s1.clone();
  s2.rotation.y = Math.PI / 2;
  balanceWheel.add(s2);
  const hub = cylinder(0.5, 0.55, matSteel, 32);
  balanceWheel.add(hub);
  const staff = cylinder(0.19, 3.6, matArbor, 20);
  staff.position.y = -0.2;
  balanceWheel.add(staff);
  const collet = cylinder(0.3, 0.22, matBlued, 20);
  collet.position.y = 0.78;
  balanceWheel.add(collet);
  for (let i = 0; i < 8; i++) {
    const a = (i * Math.PI * 2) / 8;
    const scr = cylinder(0.13, 0.2, matGold, 12);
    scr.position.set(Math.cos(a) * 2.3, 0.28, Math.sin(a) * 2.3);
    balanceWheel.add(scr);
  }
}
balanceWheel.position.set(BALANCE.x, 3.6, BALANCE.z);
registerPart(balanceWheel, 'balance_wheel', 7.0, 6.0);

const hairspringPts: THREE.Vector3[] = [];
{
  const turns = 5;
  const total = turns * Math.PI * 2;
  for (let i = 0; i <= 300; i++) {
    const t = i / 300;
    const a = t * total;
    const r = 0.38 + (1.8 - 0.38) * t;
    hairspringPts.push(new THREE.Vector3(Math.cos(a) * r, 0, Math.sin(a) * r));
  }
}
const hairspring = new THREE.Mesh(
  new THREE.TubeGeometry(new THREE.CatmullRomCurve3(hairspringPts), 340, 0.048, 6, false),
  matHairspring
);
hairspring.castShadow = true;
const hairspringBase = -Math.atan2(BALANCE.z, BALANCE.x);
hairspring.position.set(BALANCE.x, 4.4, BALANCE.z);
hairspring.rotation.y = hairspringBase;
registerPart(hairspring, 'hairspring', 9.3, 6.0);

// stud (hairspring outer terminal, fixed to the balance cock)
const studDir = { x: Math.cos(0.7954), z: Math.sin(0.7954) };
const stud = new THREE.Group();
{
  const post = cylinder(0.09, 1.0, matBlued, 12);
  post.position.y = 0;
  stud.add(post);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.16, 16, 12), matBlued);
  knob.position.y = -0.5;
  stud.add(knob);
}
stud.position.set(BALANCE.x + studDir.x * 1.78, 4.45, BALANCE.z + studDir.z * 1.78);
registerPart(stud, 'stud', 10.2, 6.5);

// ---------- bridges ----------
function makeBridge(name: string, span: number, width: number, thickness: number, cx: number, cz: number, angle: number, y: number, lift: number, radial: number, withEngrave = false): THREE.Group {
  const group = new THREE.Group();
  const mesh = new THREE.Mesh(extrudeFlat(stadiumShape(span, width), thickness, 0.06), matBridge);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  group.add(mesh);
  if (withEngrave) {
    const plane = new THREE.Mesh(
      new THREE.PlaneGeometry(span * 0.92, 0.62),
      new THREE.MeshBasicMaterial({ map: engraveTex, transparent: true, opacity: 0.95, depthWrite: false })
    );
    plane.rotation.x = -Math.PI / 2;
    plane.position.y = thickness / 2 + 0.035;
    plane.renderOrder = 2;
    group.add(plane);
  }
  group.position.set(cx, y, cz);
  group.rotation.y = angle;
  registerPart(group, name, lift, radial);
  return group;
}
const bridgeBarrelDir = { x: BARREL.x, z: BARREL.z };
{
  const L = Math.hypot(bridgeBarrelDir.x, bridgeBarrelDir.z);
  bridgeBarrelDir.x /= L; bridgeBarrelDir.z /= L;
}
const bridgeCenterDir = { x: THIRD.x - CENTER.x, z: THIRD.z - CENTER.z };
{
  const L = Math.hypot(bridgeCenterDir.x, bridgeCenterDir.z);
  bridgeCenterDir.x /= L; bridgeCenterDir.z /= L;
}
const bridge2Dir = { x: ESCAPE.x - FOURTH.x, z: ESCAPE.z - FOURTH.z };
{
  const L = Math.hypot(bridge2Dir.x, bridge2Dir.z);
  bridge2Dir.x /= L; bridge2Dir.z /= L;
}
makeBridge('bridge_barrel', 3.4, 2.5, 0.5, BARREL.x + bridgeBarrelDir.x * 1.55, BARREL.z + bridgeBarrelDir.z * 1.55,
  -Math.atan2(bridgeBarrelDir.z, bridgeBarrelDir.x), 3.1, 7.8, 6.5);
makeBridge('bridge_center', Math.hypot(THIRD.x - CENTER.x, THIRD.z - CENTER.z), 2.1, 0.5,
  (CENTER.x + THIRD.x) / 2, (CENTER.z + THIRD.z) / 2,
  -Math.atan2(THIRD.z - CENTER.z, THIRD.x - CENTER.x), 3.1, 7.0, 4.0, true);
makeBridge('bridge_fourth_escape', Math.hypot(ESCAPE.x - FOURTH.x, ESCAPE.z - FOURTH.z), 2.0, 0.5,
  (FOURTH.x + ESCAPE.x) / 2, (FOURTH.z + ESCAPE.z) / 2,
  -Math.atan2(ESCAPE.z - FOURTH.z, ESCAPE.x - FOURTH.x), 3.1, 7.4, 5.0);
// balance cock
{
  const dirX = BALANCE.x, dirZ = BALANCE.z;
  const L = Math.hypot(dirX, dirZ);
  const ux = dirX / L, uz = dirZ / L;
  const tipX = BALANCE.x + ux * 2.0, tipZ = BALANCE.z + uz * 2.0;
  makeBridge('balance_cock', 2.4, 2.3, 0.5, (BALANCE.x + tipX) / 2, (BALANCE.z + tipZ) / 2, -Math.atan2(uz, ux), 5.0, 11.6, 6.5);
}

// ---------- screws ----------
function makeScrew(name: string, x: number, y: number, z: number, lift: number, radial: number): void {
  const g = new THREE.Group();
  const head = cylinder(0.4, 0.3, matBlued, 28);
  g.add(head);
  const slot = new THREE.Mesh(new THREE.BoxGeometry(0.58, 0.07, 0.13), matSlot);
  slot.position.y = 0.15;
  slot.rotation.y = Math.random() * Math.PI;
  g.add(slot);
  g.position.set(x, y, z);
  registerPart(g, name, lift, radial);
}
makeScrew('screw_1', BARREL.x + bridgeBarrelDir.x * 3.0, 3.45, BARREL.z + bridgeBarrelDir.z * 3.0, 9, 7);
makeScrew('screw_2', -0.99, 3.45, 0.17, 9, 7);
makeScrew('screw_3', 1.77, 3.45, 4.26, 9, 7);
makeScrew('screw_4', 5.2, 3.45, 7.04, 9, 7);
makeScrew('screw_5', 7.66, 3.45, 2.88, 9, 7);
{
  const L = Math.hypot(BALANCE.x, BALANCE.z);
  const ux = BALANCE.x / L, uz = BALANCE.z / L;
  makeScrew('screw_6', BALANCE.x + ux * 2.0, 5.35, BALANCE.z + uz * 2.0, 11.5, 7);
  makeScrew('screw_7', BARREL.x + bridgeBarrelDir.x * 3.0 - bridgeBarrelDir.z * 1.0, 3.45, BARREL.z + bridgeBarrelDir.z * 3.0 + bridgeBarrelDir.x * 1.0, 9, 7.4);
  makeScrew('screw_8', BALANCE.x + ux * 2.0 + uz * 0.9, 5.35, BALANCE.z + uz * 2.0 - ux * 0.9, 11.5, 7.4);
}

// ---------- jewels (17) ----------
function makeJewel(name: string, x: number, y: number, z: number, lift: number, radial: number): void {
  const g = new THREE.Group();
  const cup = cylinder(0.34, 0.15, matGold, 28);
  g.add(cup);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.075, 10, 28), matGold);
  rim.rotation.x = Math.PI / 2;
  rim.position.y = 0.07;
  rim.castShadow = true;
  g.add(rim);
  const ruby = cylinder(0.21, 0.3, matJewel, 24);
  ruby.position.y = 0.05;
  g.add(ruby);
  g.position.set(x, y, z);
  registerPart(g, name, lift, radial);
}
makeJewel('jewel_1', BARREL.x, 3.44, BARREL.z, 8.4, 7);
makeJewel('jewel_2', CENTER.x, 3.44, CENTER.z, 8.4, 7);
makeJewel('jewel_3', THIRD.x, 3.44, THIRD.z, 8.4, 7);
makeJewel('jewel_4', FOURTH.x, 3.44, FOURTH.z, 8.4, 7);
makeJewel('jewel_5', ESCAPE.x, 3.44, ESCAPE.z, 8.4, 7);
makeJewel('jewel_6', BALANCE.x, 5.32, BALANCE.z, 12.4, 6.5);
makeJewel('jewel_7', BARREL.x, 0.14, BARREL.z, 7.6, 7);
makeJewel('jewel_8', CENTER.x, 0.14, CENTER.z, 7.6, 7);
makeJewel('jewel_9', THIRD.x, 0.14, THIRD.z, 7.6, 7);
makeJewel('jewel_10', FOURTH.x, 0.14, FOURTH.z, 7.6, 7);
makeJewel('jewel_11', ESCAPE.x, 0.14, ESCAPE.z, 7.6, 7);
makeJewel('jewel_12', PALLET.x, 0.14, PALLET.z, 7.6, 7.2);
makeJewel('jewel_13', BALANCE.x, 0.14, BALANCE.z, 7.6, 7);
makeJewel('jewel_14', 0, 4.3, 0, 8.6, 2);
makeJewel('jewel_15', 0, 4.9, 0, 9.2, 2);
makeJewel('jewel_16', 0, 3.84, 0, 8.2, 2);
makeJewel('jewel_17', PALLET.x + 0.38, 0.14, PALLET.z + 0.34, 7.6, 7.4);

// ---------- motion works (cannon pinion, minute wheel, hour wheel) ----------
const hour_wheel = new THREE.Group();
{
  const ring = new THREE.Mesh(gearGeometry(48, MODULE, 0.34, { holeRadius: 0.6 }), matBrassWheel);
  ring.castShadow = true;
  hour_wheel.add(ring);
  addSpokes(hour_wheel, 4, 0.55, 1.9, 0.34, 0.22, matBrassWheel);
  const hub = cylinder(0.6, 0.4, matBrassWheel, 28);
  hour_wheel.add(hub);
}
hour_wheel.position.set(0, 3.62, 0);
hour_wheel.userData = { teeth: 48, pinion: 0, radius: 2.4, pinionRadius: 0 };
registerPart(hour_wheel, 'hour_wheel', 5.6, 2);

const minute_wheel = new THREE.Group();
{
  const ring = new THREE.Mesh(gearGeometry(36, MODULE, 0.3, { holeRadius: 0.32 }), matSteel);
  ring.castShadow = true;
  minute_wheel.add(ring);
  const hub = cylinder(0.42, 0.36, matSteel, 24);
  minute_wheel.add(hub);
  addSpokes(minute_wheel, 4, 0.4, 1.45, 0.26, 0.2, matSteel);
}
minute_wheel.position.set(0, 4.05, 0);
minute_wheel.userData = { teeth: 36, pinion: 0, radius: 1.8, pinionRadius: 0 };
registerPart(minute_wheel, 'minute_wheel', 6.8, 2);

const cannon_pinion = makePinion('cannon_pinion', 12, 0.72);
cannon_pinion.position.set(0, 4.45, 0);
registerPart(cannon_pinion, 'cannon_pinion', 7.6, 2);

// ---------- hands (with posts) ----------
function handShape(len: number, wTip: number, wBase: number): THREE.Shape {
  const s = new THREE.Shape();
  s.moveTo(0, len);
  s.lineTo(wTip, len * 0.28);
  s.lineTo(wBase, -len * 0.32);
  s.lineTo(-wBase, -len * 0.32);
  s.lineTo(-wTip, len * 0.28);
  s.closePath();
  return s;
}
const matHand = new THREE.MeshPhysicalMaterial({ color: 0x232c4e, metalness: 0.95, roughness: 0.22, clearcoat: 0.7, clearcoatRoughness: 0.2, envMapIntensity: 1.15 });

const hour_hand = new THREE.Group();
{
  const geo = new THREE.ExtrudeGeometry(handShape(2.5, 0.16, 0.26), { depth: 0.12, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 1 });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, 0.06, 0);
  const hand = new THREE.Mesh(geo, matHand);
  hand.castShadow = true;
  hour_hand.add(hand);
  const post = cylinder(0.15, 1.9, matHand, 16);
  post.position.y = -1.05;
  hour_hand.add(post);
}
hour_hand.position.set(0, 5.5, 0);
registerPart(hour_hand, 'hour_hand', 9.0, 2);

const minute_hand = new THREE.Group();
{
  const geo = new THREE.ExtrudeGeometry(handShape(3.85, 0.11, 0.2), { depth: 0.11, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 1 });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, 0.06, 0);
  const hand = new THREE.Mesh(geo, matHand);
  hand.castShadow = true;
  minute_hand.add(hand);
  const post = cylinder(0.12, 1.75, matHand, 16);
  post.position.y = -1.05;
  minute_hand.add(post);
}
minute_hand.position.set(0, 5.85, 0);
registerPart(minute_hand, 'minute_hand', 10.2, 2);

const second_hand = new THREE.Group();
{
  const geo = new THREE.ExtrudeGeometry(handShape(4.15, 0.055, 0.11), { depth: 0.08, bevelEnabled: false });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, 0.04, 0);
  const hand = new THREE.Mesh(geo, matBlued);
  hand.castShadow = true;
  second_hand.add(hand);
  const tail = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.06, 8, 24), matBlued);
  tail.rotation.x = Math.PI / 2;
  tail.position.set(0, 0.06, 1.32);
  second_hand.add(tail);
  const post = cylinder(0.09, 3.7, matArbor, 12);
  post.position.y = -1.95;
  second_hand.add(post);
}
second_hand.position.set(FOURTH.x, 6.12, FOURTH.z);
registerPart(second_hand, 'second_hand', 10.8, 5.0);

// ---------- crown / stem / setting lever ----------
const crown = new THREE.Group();
{
  const body = new THREE.Mesh(new THREE.CylinderGeometry(1.32, 1.32, 1.45, 22, 1), matSteel);
  body.rotation.z = Math.PI / 2;
  body.castShadow = true;
  crown.add(body);
  for (const dx of [-0.62, 0.62]) {
    const groove = new THREE.Mesh(new THREE.TorusGeometry(1.32, 0.1, 8, 40), matSteelDark);
    groove.rotation.y = Math.PI / 2;
    groove.position.x = dx;
    crown.add(groove);
  }
  const cap = cylinder(0.95, 0.24, matGold, 24);
  cap.rotation.z = Math.PI / 2;
  cap.position.x = 0.83;
  crown.add(cap);
}
crown.position.set(14.4, 0.9, -3.0);
registerPart(crown, 'crown', 1.5, 5.5);

const stem = cylinder(0.3, 4.4, matArbor, 20);
stem.rotation.z = Math.PI / 2;
stem.position.set(11.9, 0.9, -3.0);
registerPart(stem, 'stem', 1.2, 5.0);

const setting_lever = new THREE.Group();
{
  const arm = new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.16, 0.42), matSteel);
  arm.castShadow = true;
  setting_lever.add(arm);
  const elbow = cylinder(0.2, 0.2, matSteelDark, 16);
  elbow.position.x = -0.78;
  setting_lever.add(elbow);
  const tip = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.55, 16), matSteel);
  tip.rotation.z = -Math.PI / 2;
  tip.position.x = 0.95;
  setting_lever.add(tip);
}
setting_lever.position.set(10.1, 1.05, -2.15);
setting_lever.rotation.y = -0.55;
registerPart(setting_lever, 'setting_lever', 2.2, 6.0);

// ---------- labels ----------
const labelCache: THREE.SpriteMaterial[] = [];
function makeLabel(text: string): THREE.Sprite {
  const c = document.createElement('canvas');
  c.width = 384; c.height = 88;
  const g = c.getContext('2d')!;
  g.fillStyle = 'rgba(9,11,15,0.62)';
  const r = 14;
  g.beginPath();
  g.moveTo(r, 6); g.lineTo(384 - r, 6); g.arcTo(384, 6, 384, 6 + r, r);
  g.lineTo(384, 88 - r); g.arcTo(384, 88, 384 - r, 88, r);
  g.lineTo(r, 88); g.arcTo(0, 88, 0, 88 - r, r);
  g.lineTo(0, 6 + r); g.arcTo(0, 6, r, 6, r);
  g.closePath(); g.fill();
  g.fillStyle = '#ece6d4';
  g.font = '600 31px Georgia, serif';
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText(text, 192, 46);
  const tex = canvasTexture(c);
  const mat = new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false });
  labelCache.push(mat);
  const sprite = new THREE.Sprite(mat);
  sprite.scale.set(3.4, 0.78, 1);
  return sprite;
}
function addLabel(parent: THREE.Object3D, text: string, y: number): void {
  const s = makeLabel(text);
  s.position.set(0, y, 0);
  parent.add(s);
}
addLabel(barrelGroup, 'MAINSPRING BARREL', 2.15);
addLabel(center_wheel, 'CENTER WHEEL', 1.6);
addLabel(third_wheel, 'THIRD WHEEL', 1.6);
addLabel(fourth_wheel, 'FOURTH WHEEL', 1.6);
addLabel(escape_wheel, 'ESCAPE WHEEL', 1.6);
addLabel(balanceWheel, 'BALANCE', 2.35);
addLabel(palletFork, 'PALLET FORK', 1.25);
addLabel(crown, 'CROWN', 1.7);
addLabel(hour_wheel, 'HOUR', 1.3);

// ---------- explode machinery ----------
function applyExplode(f: number): void {
  for (const p of parts) {
    p.obj.position.copy(p.base).addScaledVector(p.vec, f);
  }
}
applyExplode(0);
let explodeCurrent = 0;
let explodeTarget = 0;

// ---------- watch simulation ----------
interface WatchState {
  t: number;
  balance: number; pallet: number; escape: number;
  fourth: number; third: number; center: number; barrel: number;
  second: number; minute: number; hour: number;
}
const watch = {
  paused: false,
  t: 0,
  parts: parts.map((p) => p.obj),
  reset(): void { this.t = 0; },
  step(dt: number): void { this.t += dt; },
  state(): WatchState {
    const t = this.t;
    const k = Math.floor(5 * t);
    const tau = k / 5;
    const fourth = (2 * Math.PI * tau) / 60;
    const third = -fourth * (10 / 75);
    const center = (2 * Math.PI * tau) / 3600;
    const barrel = -center * (12 / 72);
    const minute = center;
    return {
      t,
      balance: 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t),
      pallet: 0.2 * (k % 2 === 0 ? 1 : -1),
      escape: (-k * 2 * Math.PI) / 30,
      fourth,
      third,
      center,
      barrel,
      second: fourth,
      minute,
      hour: minute / 12,
    };
  },
  explode(f: number): void {
    const v = Math.min(1, Math.max(0, f));
    explodeCurrent = v;
    explodeTarget = v;
    applyExplode(v);
  },
};
applyExplode(0);

(window as any).__watch = watch;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

// ---------- UI: explode button + E key ----------
const ui = document.createElement('div');
ui.style.cssText = 'position:fixed;top:14px;left:14px;z-index:10;font-family:Georgia,serif;color:#e8e2ce;';
const btnStyle = 'background:rgba(14,16,22,0.72);border:1px solid rgba(216,180,87,0.55);color:#e8e2ce;' +
  'padding:8px 14px;border-radius:6px;cursor:pointer;font-family:Georgia,serif;font-size:13px;letter-spacing:0.08em;margin-right:8px;';
const explodeBtn = document.createElement('button');
explodeBtn.textContent = 'Explode view (E)';
explodeBtn.style.cssText = btnStyle;
const pauseBtn = document.createElement('button');
pauseBtn.textContent = 'Pause';
pauseBtn.style.cssText = btnStyle;
const hint = document.createElement('div');
hint.textContent = 'ETA / Unitas 6497-1 · 17 jewels · 18 000 vph · drag to orbit';
hint.style.cssText = 'margin-top:8px;font-size:11px;opacity:0.72;letter-spacing:0.08em;';
ui.appendChild(explodeBtn);
ui.appendChild(pauseBtn);
ui.appendChild(hint);
document.body.appendChild(ui);

function toggleExplode(): void {
  explodeTarget = explodeTarget > 0.5 ? 0 : 1;
  explodeBtn.textContent = explodeTarget > 0.5 ? 'Assemble (E)' : 'Explode view (E)';
}
explodeBtn.addEventListener('click', toggleExplode);
pauseBtn.addEventListener('click', () => {
  watch.paused = !watch.paused;
  pauseBtn.textContent = watch.paused ? 'Resume' : 'Pause';
});
window.addEventListener('keydown', (e: KeyboardEvent) => {
  if (e.code === 'KeyE') toggleExplode();
  if (e.code === 'KeyP') { watch.paused = !watch.paused; pauseBtn.textContent = watch.paused ? 'Resume' : 'Pause'; }
});

// ---------- resize ----------
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// ---------- animation loop ----------
const clock = new THREE.Clock();
let firstFrame = true;

renderer.setAnimationLoop(() => {
  const delta = Math.min(clock.getDelta(), 1 / 30);
  if (!watch.paused) watch.step(delta);

  // animate explode
  if (explodeCurrent !== explodeTarget) {
    const dir = Math.sign(explodeTarget - explodeCurrent);
    const next = explodeCurrent + dir * delta * 0.85;
    explodeCurrent = dir > 0 ? Math.min(next, explodeTarget) : Math.max(next, explodeTarget);
    applyExplode(explodeCurrent);
  }

  const s = watch.state();

  center_wheel.rotation.y = s.center;
  center_pinion.rotation.y = s.center;
  cannon_pinion.rotation.y = s.center;
  minute_wheel.rotation.y = s.center;
  hour_wheel.rotation.y = s.hour;

  third_wheel.rotation.y = s.third;
  third_pinion.rotation.y = s.third;

  fourth_wheel.rotation.y = s.fourth;
  fourth_pinion.rotation.y = s.fourth;

  escape_wheel.rotation.y = s.escape;
  escape_pinion.rotation.y = s.escape;

  barrelGroup.rotation.y = s.barrel;
  arbor.rotation.y = s.barrel;
  ratchet.rotation.y = s.barrel;
  mainspring.rotation.y = s.barrel;

  palletFork.rotation.y = palletBase + s.pallet;
  balanceWheel.rotation.y = s.balance;

  const breathe = 1 + 0.06 * (s.balance / (1.2 * Math.PI));
  hairspring.rotation.y = hairspringBase + s.balance;
  hairspring.scale.set(breathe, 1, breathe);

  hour_hand.rotation.y = -s.hour;
  minute_hand.rotation.y = -s.minute;
  second_hand.rotation.y = -s.second;

  controls.update();
  renderer.render(scene, camera);

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});
```