```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const W = window as any;
const TAU = Math.PI * 2;
const D2R = Math.PI / 180;
const MOD = 0.1; // gear module in mm

/* ============================ renderer / scene / camera ============================ */

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x07080b);

const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.05, 500);
camera.position.set(7.5, 12.5, 10.5);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#07080b';
document.body.appendChild(renderer.domElement);

W.__scene = scene;
W.__camera = camera;
W.__renderer = renderer;

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
pmrem.dispose();

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(3.2, 1.4, 0.6);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 3;
controls.maxDistance = 90;
controls.maxPolarAngle = 1.52;
controls.update();

/* ============================ lights + ground ============================ */

const keyLight = new THREE.DirectionalLight(0xffeeda, 2.6);
keyLight.position.set(14, 22, 9);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.left = -18;
keyLight.shadow.camera.right = 18;
keyLight.shadow.camera.top = 18;
keyLight.shadow.camera.bottom = -18;
keyLight.shadow.camera.near = 2;
keyLight.shadow.camera.far = 60;
keyLight.shadow.bias = -0.0004;
keyLight.shadow.normalBias = 0.02;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xbcc9ff, 0.65);
fillLight.position.set(-15, 9, -5);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffffff, 1.3);
rimLight.position.set(-5, 7, -16);
scene.add(rimLight);

const ground = new THREE.Mesh(
  new THREE.CircleGeometry(80, 48),
  new THREE.MeshStandardMaterial({ color: 0x0a0b0e, roughness: 0.95, metalness: 0 })
);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -3.05;
ground.receiveShadow = true;
scene.add(ground);

/* ============================ procedural textures ============================ */

function canvasTexture(w: number, h: number, draw: (g: CanvasRenderingContext2D, w: number, h: number) => void): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d')!;
  draw(g, w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = THREE.RepeatWrapping;
  t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8;
  return t;
}

const perlageTex = canvasTexture(1024, 1024, (g, s, s2) => {
  g.fillStyle = '#b8964a';
  g.fillRect(0, 0, s, s2);
  const stepX = 74, stepY = 60;
  for (let row = -1; row * stepY < s + stepY; row++) {
    for (let col = -1; col * stepX < s + stepX; col++) {
      const x = col * stepX + (row % 2 ? stepX / 2 : 0);
      const y = row * stepY;
      const grad = g.createRadialGradient(x - 9, y - 9, 4, x, y, 52);
      grad.addColorStop(0, '#e6ca85');
      grad.addColorStop(0.65, '#c8a55a');
      grad.addColorStop(1, '#a2813c');
      g.fillStyle = grad;
      g.beginPath(); g.arc(x, y, 50, 0, TAU); g.fill();
      g.strokeStyle = 'rgba(255,241,204,0.4)';
      g.lineWidth = 2;
      g.beginPath(); g.arc(x, y, 47, 0, TAU); g.stroke();
    }
  }
});

const genevaTex = canvasTexture(512, 512, (g, s, s2) => {
  g.fillStyle = '#c9a75e';
  g.fillRect(0, 0, s, s2);
  const bands = 4, bw = s / bands;
  for (let b = 0; b < bands; b++) {
    const x0 = b * bw;
    const grad = g.createLinearGradient(x0, 0, x0 + bw, 0);
    grad.addColorStop(0, '#c5a257');
    grad.addColorStop(0.45, '#eed89a');
    grad.addColorStop(1, '#b3914a');
    g.fillStyle = grad;
    g.fillRect(x0, 0, bw, s);
    for (let x = x0 + 2; x < x0 + bw; x += 3) {
      g.fillStyle = (((x / 3) | 0) % 2) ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.06)';
      g.fillRect(x, 0, 1, s);
    }
    g.fillStyle = 'rgba(70,48,12,0.6)';
    g.fillRect(x0 - 1, 0, 2, s);
  }
});
genevaTex.repeat.set(0.1, 0.1);

const engraveTex = (() => {
  const c = document.createElement('canvas');
  c.width = 1024; c.height = 256;
  const g = c.getContext('2d')!;
  g.clearRect(0, 0, 1024, 256);
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  const line = (txt: string, x: number, y: number, font: string, fill: string): void => {
    g.font = font; g.fillStyle = fill; g.fillText(txt, x, y);
  };
  line('UNITAS 6497', 515, 97, '700 86px Georgia, serif', 'rgba(255,241,205,0.9)');
  line('UNITAS 6497', 512, 93, '700 86px Georgia, serif', 'rgba(43,32,10,0.95)');
  line('17 JEWELS  -  SWISS MADE', 514, 195, '600 46px Georgia, serif', 'rgba(255,241,205,0.85)');
  line('17 JEWELS  -  SWISS MADE', 512, 191, '600 46px Georgia, serif', 'rgba(43,32,10,0.9)');
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
})();

/* ============================ materials ============================ */

const matBrass = new THREE.MeshStandardMaterial({ color: 0xcfa14b, metalness: 1.0, roughness: 0.3 });
const matSteel = new THREE.MeshStandardMaterial({ color: 0xc7ccd4, metalness: 1.0, roughness: 0.24 });
const matSteelPolish = new THREE.MeshStandardMaterial({ color: 0xdfe4ea, metalness: 1.0, roughness: 0.1 });
const matBlue = new THREE.MeshStandardMaterial({ color: 0x1d3f9c, metalness: 0.95, roughness: 0.3 });
const matBlueSpring = new THREE.MeshStandardMaterial({ color: 0x2b55d4, metalness: 0.9, roughness: 0.35 });
const matSpring = new THREE.MeshStandardMaterial({ color: 0x4a5058, metalness: 1.0, roughness: 0.42 });
const matRuby = new THREE.MeshPhysicalMaterial({
  color: 0xc9102e, metalness: 0.0, roughness: 0.06, transmission: 0.55, thickness: 0.5,
  ior: 1.76, clearcoat: 1.0, clearcoatRoughness: 0.08
});
const matChaton = new THREE.MeshStandardMaterial({ color: 0xe4bc55, metalness: 1.0, roughness: 0.15 });
const matPlate = new THREE.MeshStandardMaterial({ color: 0xd9ba6e, metalness: 0.95, roughness: 0.4, map: perlageTex, bumpMap: perlageTex, bumpScale: 0.02 });
const matBridge = new THREE.MeshStandardMaterial({ color: 0xd8bd76, metalness: 0.95, roughness: 0.32, map: genevaTex });
const matDark = new THREE.MeshStandardMaterial({ color: 0x11141b, metalness: 0.5, roughness: 0.6 });

/* ============================ geometry helpers ============================ */

function dirXZ(aDeg: number): [number, number] {
  return [Math.cos(aDeg * D2R), Math.sin(aDeg * D2R)];
}
function alignY(ux: number, uz: number): number {
  return Math.atan2(-uz, ux);
}

function gearShape(teeth: number, mod: number): THREE.Shape {
  const r = (mod * teeth) / 2;
  const rTip = r + mod * 0.6;
  const rRoot = Math.max(r - mod * 0.9, 0.04);
  const step = TAU / teeth;
  const s = new THREE.Shape();
  let first = true;
  for (let i = 0; i < teeth; i++) {
    const a = i * step;
    const pts: Array<[number, number]> = [
      [rRoot, a],
      [rRoot, a + step * 0.3],
      [rTip, a + step * 0.4],
      [rTip, a + step * 0.6],
      [rRoot, a + step * 0.7],
    ];
    for (const pr of pts) {
      const x = Math.cos(pr[1]) * pr[0];
      const y = -Math.sin(pr[1]) * pr[0];
      if (first) { s.moveTo(x, y); first = false; } else s.lineTo(x, y);
    }
  }
  s.closePath();
  return s;
}

function circleHole(cx: number, cz: number, r: number): THREE.Path {
  const p = new THREE.Path();
  p.absarc(cx, -cz, r, 0, TAU, true);
  return p;
}
function circleShapeW(x: number, z: number, r: number): THREE.Shape {
  const s = new THREE.Shape();
  s.absarc(x, -z, r, 0, TAU, false);
  return s;
}
function capsuleShapeW(x1: number, z1: number, x2: number, z2: number, w: number): THREE.Shape {
  const r = w / 2;
  const ax = x1, ay = -z1, bx = x2, by = -z2;
  const alpha = Math.atan2(by - ay, bx - ax);
  const s = new THREE.Shape();
  s.absarc(ax, ay, r, alpha + Math.PI / 2, alpha + Math.PI * 1.5, false);
  s.absarc(bx, by, r, alpha - Math.PI / 2, alpha + Math.PI / 2, false);
  s.closePath();
  return s;
}

function addCrossings(shape: THREE.Shape, hubR: number, rimR: number, spokes: number): void {
  const seg = 7;
  const halfSpoke = (TAU / spokes) * 0.24;
  for (let i = 0; i < spokes; i++) {
    const a0 = (i * TAU) / spokes + halfSpoke;
    const a1 = ((i + 1) * TAU) / spokes - halfSpoke;
    const p = new THREE.Path();
    for (let k = 0; k <= seg; k++) {
      const a = a0 + ((a1 - a0) * k) / seg;
      const x = Math.cos(a) * rimR, y = -Math.sin(a) * rimR;
      if (k === 0) p.moveTo(x, y); else p.lineTo(x, y);
    }
    for (let k = seg; k >= 0; k--) {
      const a = a0 + ((a1 - a0) * k) / seg;
      p.lineTo(Math.cos(a) * hubR, -Math.sin(a) * hubR);
    }
    p.closePath();
    shape.holes.push(p);
  }
}

function extrudeCentered(shape: THREE.Shape, depth: number, bevel = 0): THREE.ExtrudeGeometry {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth,
    bevelEnabled: bevel > 0,
    bevelThickness: bevel,
    bevelSize: bevel,
    bevelSegments: bevel > 0 ? 2 : 0,
    curveSegments: 24,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -depth / 2, 0);
  return geo;
}

/* ============================ layout ============================ */

const P: Record<string, [number, number]> = {};
P.center = [0, 0];
P.barrel = [-4.2, 0];
P.third = [4.5 * Math.cos(55 * D2R), 4.5 * Math.sin(55 * D2R)];
P.fourth = [P.third[0] + 4.25 * Math.cos(15 * D2R), P.third[1] + 4.25 * Math.sin(15 * D2R)];
P.escape = [P.fourth[0] + 4.4 * Math.cos(-75 * D2R), P.fourth[1] + 4.4 * Math.sin(-75 * D2R)];
P.fork = [P.escape[0] + 1.5 * Math.cos(-75 * D2R), P.escape[1] + 1.5 * Math.sin(-75 * D2R)];
P.balance = [P.escape[0] + 3.7 * Math.cos(-75 * D2R), P.escape[1] + 3.7 * Math.sin(-75 * D2R)];
P.mw = [0, -2.0];

/* ============================ parts registry ============================ */

const parts: THREE.Object3D[] = [];
const partRecs: Array<{ obj: THREE.Object3D; base: THREE.Vector3; dir: THREE.Vector3; dist: number }> = [];
const spinners: Array<{ obj: THREE.Object3D; key: string }> = [];

function spin(obj: THREE.Object3D, key: string): void {
  spinners.push({ obj, key });
}

interface PartOpts { dir?: THREE.Vector3; dist?: number }
function registerPart(obj: THREE.Object3D, opts?: PartOpts): void {
  parts.push(obj);
  const base = obj.position.clone();
  let dir: THREE.Vector3;
  let dist: number;
  const rl = Math.hypot(base.x, base.z);
  if (rl < 1.0) {
    dir = new THREE.Vector3(base.x * 0.4, 1, base.z * 0.4 + 0.02).normalize();
    dist = 7 + Math.max(0, base.y) * 0.9;
  } else {
    dir = new THREE.Vector3(base.x, 0.55 + Math.max(0, base.y) * 0.28, base.z).normalize();
    dist = 4.5 + rl * 0.5 + Math.max(0, base.y) * 0.55;
  }
  if (opts && opts.dir) dir = opts.dir.clone().normalize();
  if (opts && opts.dist !== undefined) dist = opts.dist;
  partRecs.push({ obj, base, dir, dist });
}

let explodeF = 0;
let explodeTarget = 0;
function applyExplode(f: number): void {
  for (const r of partRecs) r.obj.position.copy(r.base).addScaledVector(r.dir, r.dist * f);
}

function addGear(name: string, teeth: number, mod: number, thickness: number, holeR: number, spokes: number, x: number, y: number, z: number, mat: THREE.Material): THREE.Mesh {
  const shape = gearShape(teeth, mod);
  if (holeR > 0) shape.holes.push(circleHole(0, 0, holeR));
  if (spokes > 0) {
    const r = (mod * teeth) / 2;
    const rimR = r - mod * 0.9 - 0.3;
    const hubR = Math.max(holeR + 0.36, 0.72);
    if (rimR - hubR > 0.22) addCrossings(shape, hubR, rimR, spokes);
  }
  const mesh = new THREE.Mesh(extrudeCentered(shape, thickness), mat);
  mesh.name = name;
  mesh.position.set(x, y, z);
  scene.add(mesh);
  return mesh;
}

function ribbonSpiral(name: string, r0: number, r1: number, turns: number, halfW: number, height: number, mat: THREE.Material, x: number, y: number, z: number): THREE.Mesh {
  const thMax = turns * TAU;
  const slope = (r1 - r0) / thMax;
  const outer: Array<[number, number]> = [];
  const inner: Array<[number, number]> = [];
  const N = Math.max(64, Math.floor(thMax / 0.12));
  for (let i = 0; i <= N; i++) {
    const th = (i / N) * thMax;
    const r = r0 + slope * th;
    outer.push([Math.cos(th) * (r + halfW), -Math.sin(th) * (r + halfW)]);
    inner.push([Math.cos(th) * (r - halfW), -Math.sin(th) * (r - halfW)]);
  }
  const shape = new THREE.Shape();
  shape.moveTo(outer[0][0], outer[0][1]);
  for (let i = 1; i < outer.length; i++) shape.lineTo(outer[i][0], outer[i][1]);
  for (let i = inner.length - 1; i >= 0; i--) shape.lineTo(inner[i][0], inner[i][1]);
  shape.closePath();
  const geo = new THREE.ExtrudeGeometry(shape, { depth: height, bevelEnabled: false, curveSegments: 4 });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -height / 2, 0);
  const mesh = new THREE.Mesh(geo, mat);
  mesh.name = name;
  mesh.position.set(x, y, z);
  scene.add(mesh);
  return mesh;
}

function addBox(name: string, w: number, h: number, d: number, mat: THREE.Material, x: number, y: number, z: number, parent: THREE.Object3D, rotY = 0): THREE.Mesh {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.name = name;
  m.position.set(x, y, z);
  m.rotation.y = rotY;
  parent.add(m);
  return m;
}

function addCyl(name: string, rt: number, rb: number, h: number, mat: THREE.Material, x: number, y: number, z: number, parent: THREE.Object3D): THREE.Mesh {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, 24), mat);
  m.name = name;
  m.position.set(x, y, z);
  parent.add(m);
  return m;
}

/* ============================ main plate ============================ */

const mainPlate = new THREE.Mesh(new THREE.CylinderGeometry(12.4, 12.6, 1.5, 96), matPlate);
mainPlate.name = 'main_plate';
mainPlate.position.set(0, -0.75, 0);
scene.add(mainPlate);

/* ============================ barrel (mainspring barrel) ============================ */

const drum = new THREE.Mesh(new THREE.CylinderGeometry(3.45, 3.45, 2.6, 64), matSteel);
drum.name = 'mainspring_barrel';
drum.position.set(P.barrel[0], 1.9, P.barrel[1]);
scene.add(drum);
spin(drum, 'barrel');

const barrelTeeth = addGear('barrel_teeth', 72, MOD, 0.4, 3.2, 0, P.barrel[0], 3.2, P.barrel[1], matSteel);
spin(barrelTeeth, 'barrel');

const mainspring = ribbonSpiral('mainspring', 0.95, 3.02, 5, 0.06, 1.9, matSpring, P.barrel[0], 1.9, P.barrel[1]);

const barrelArbor = addCyl('arbor', 0.45, 0.45, 5.05, matSteelPolish, P.barrel[0], 2.825, P.barrel[1], scene);

const ratchetWheel = addGear('ratchet_wheel', 46, MOD, 0.3, 0.44, 0, P.barrel[0], 5.1, P.barrel[1], matSteelPolish);

/* ============================ going train ============================ */

const centerWheel = addGear('center_wheel', 80, MOD, 0.3, 0.33, 5, 0, 1.55, 0, matBrass);
centerWheel.userData = { teeth: 80, pinion: 12, radius: 4.0, pinionRadius: 0.6 };
spin(centerWheel, 'center');

const centerPinion = addGear('center_pinion', 12, MOD, 0.7, 0, 0, 0, 3.2, 0, matSteel);
spin(centerPinion, 'center');

const centerArbor = addCyl('center_arbor', 0.35, 0.35, 6.7, matSteelPolish, 0, 2.95, 0, scene);
spin(centerArbor, 'center');

const thirdWheel = addGear('third_wheel', 75, MOD, 0.3, 0.28, 4, P.third[0], 2.55, P.third[1], matBrass);
thirdWheel.userData = { teeth: 75, pinion: 10, radius: 3.75, pinionRadius: 0.5 };
spin(thirdWheel, 'third');

const thirdPinion = addGear('third_pinion', 10, MOD, 0.55, 0, 0, P.third[0], 1.575, P.third[1], matSteel);
spin(thirdPinion, 'third');

const thirdArbor = addCyl('third_arbor', 0.3, 0.3, 4.7, matSteelPolish, P.third[0], 2.65, P.third[1], scene);
spin(thirdArbor, 'third');

const fourthWheel = addGear('fourth_wheel', 80, MOD, 0.3, 0.28, 4, P.fourth[0], 3.45, P.fourth[1], matBrass);
fourthWheel.userData = { teeth: 80, pinion: 10, radius: 4.0, pinionRadius: 0.5 };
spin(fourthWheel, 'fourth');

const fourthPinion = addGear('fourth_pinion', 10, MOD, 0.55, 0, 0, P.fourth[0], 2.625, P.fourth[1], matSteel);
spin(fourthPinion, 'fourth');

const fourthArbor = addCyl('fourth_arbor', 0.3, 0.3, 5.25, matSteelPolish, P.fourth[0], 2.925, P.fourth[1], scene);
spin(fourthArbor, 'fourth');

const escapeWheel = addGear('escape_wheel', 15, MOD, 0.25, 0.15, 0, P.escape[0], 2.025, P.escape[1], matSteelPolish);
escapeWheel.userData = { teeth: 15, pinion: 8, radius: 0.75, pinionRadius: 0.4 };
spin(escapeWheel, 'escape');

const escapePinion = addGear('escape_pinion', 8, MOD, 0.5, 0, 0, P.escape[0], 3.5, P.escape[1], matSteel);
spin(escapePinion, 'escape');

const escapeArbor = addCyl('escape_arbor', 0.3, 0.3, 3.5, matSteelPolish, P.escape[0], 3.25, P.escape[1], scene);
spin(escapeArbor, 'escape');

/* ============================ pallet fork ============================ */

const uf = dirXZ(105);
const perpX = uf[1], perpZ = -uf[0];
const rotU = alignY(uf[0], uf[1]);
const rotT = alignY(-uf[0], -uf[1]);

const forkGroup = new THREE.Group();
forkGroup.name = 'pallet_fork';
forkGroup.position.set(P.fork[0], 0, P.fork[1]);
scene.add(forkGroup);
spin(forkGroup, 'pallet');

addCyl('fork_boss', 0.3, 0.3, 0.22, matSteel, 0, 2.0, 0, forkGroup);
addBox('fork_arm', 1.0, 0.15, 0.24, matSteel, uf[0] * 0.52, 2.0, uf[1] * 0.52, forkGroup, rotU);

const j1x = uf[0] * 0.74 + perpX * 0.3, j1z = uf[1] * 0.74 + perpZ * 0.3;
const j2x = uf[0] * 0.74 - perpX * 0.3, j2z = uf[1] * 0.74 - perpZ * 0.3;
addBox('fork_pallet_arm_1', 0.8, 0.14, 0.16, matSteel, j1x * 0.55, 2.0, j1z * 0.55, forkGroup, alignY(j1x, j1z));
addBox('fork_pallet_arm_2', 0.8, 0.14, 0.16, matSteel, j2x * 0.55, 2.0, j2z * 0.55, forkGroup, alignY(j2x, j2z));
const palletJewel1 = addBox('pallet_stone_1', 0.3, 0.17, 0.13, matRuby, j1x, 2.0, j1z, forkGroup, rotU);
const palletJewel2 = addBox('pallet_stone_2', 0.3, 0.17, 0.13, matRuby, j2x, 2.0, j2z, forkGroup, rotU);
palletJewel1.name = 'pallet_stone_1';
addBox('fork_horn_1', 3.2, 0.13, 0.09, matSteel, -uf[0] * 1.6 + perpX * 0.17, 2.0, -uf[1] * 1.6 + perpZ * 0.17, forkGroup, rotT);
addBox('fork_horn_2', 3.2, 0.13, 0.09, matSteel, -uf[0] * 1.6 - perpX * 0.17, 2.0, -uf[1] * 1.6 - perpZ * 0.17, forkGroup, rotT);
addBox('fork_tail_base', 0.45, 0.15, 0.42, matSteel, -uf[0] * 0.3, 2.0, -uf[1] * 0.3, forkGroup, rotT);
addCyl('fork_arbor', 0.15, 0.15, 2.4, matSteelPolish, 0, 1.7, 0, forkGroup);

/* ============================ balance wheel + hairspring ============================ */

const balanceGroup = new THREE.Group();
balanceGroup.name = 'balance_wheel';
balanceGroup.position.set(P.balance[0], 0, P.balance[1]);
scene.add(balanceGroup);
spin(balanceGroup, 'balance');

const rimGeo = new THREE.TorusGeometry(2.62, 0.26, 14, 72);
rimGeo.rotateX(Math.PI / 2);
const rimMesh = new THREE.Mesh(rimGeo, matBrass);
rimMesh.name = 'balance_rim';
rimMesh.position.y = 4.5;
balanceGroup.add(rimMesh);

addBox('balance_crossing_1', 5.24, 0.2, 0.32, matBrass, 0, 4.5, 0, balanceGroup, 0);
addBox('balance_crossing_2', 5.24, 0.2, 0.32, matBrass, 0, 4.5, 0, balanceGroup, Math.PI / 2);
addCyl('balance_hub', 0.42, 0.42, 0.32, matBrass, 0, 4.5, 0, balanceGroup);
for (let i = 0; i < 8; i++) {
  const a = (i / 8) * TAU;
  addCyl('balance_screw_' + (i + 1), 0.11, 0.11, 0.3, matChaton, Math.cos(a) * 2.62, 4.74, Math.sin(a) * 2.62, balanceGroup);
}
addCyl('balance_staff', 0.2, 0.2, 5.75, matSteelPolish, 0, 3.075, 0, balanceGroup);
addCyl('balance_roller', 0.5, 0.5, 0.14, matSteel, 0, 2.0, 0, balanceGroup);
addCyl('impulse_jewel', 0.08, 0.08, 0.26, matRuby, uf[0] * 0.7, 2.0, uf[1] * 0.7, balanceGroup);

const hsTurns = 3.6;
const hairspring = ribbonSpiral('hairspring', 0.34, 1.58, hsTurns, 0.028, 0.13, matBlueSpring, P.balance[0], 5.08, P.balance[1]);

const thM = hsTurns * TAU;
const studLocal: [number, number] = [Math.cos(thM) * 1.58, Math.sin(thM) * 1.58];
const stud = addCyl('stud', 0.13, 0.16, 0.8, matBlue, P.balance[0] + studLocal[0], 5.7, P.balance[1] + studLocal[1], scene);

/* ============================ bridges ============================ */

function bridgeGroup(name: string, pieces: Array<{ shape: THREE.Shape; depth: number; bevel: number; y: number }>): THREE.Group {
  const g = new THREE.Group();
  g.name = name;
  for (let i = 0; i < pieces.length; i++) {
    const pc = pieces[i];
    const m = new THREE.Mesh(extrudeCentered(pc.shape, pc.depth, pc.bevel), matBridge);
    m.name = name + '_lobe_' + (i + 1);
    m.position.y = pc.y;
    g.add(m);
  }
  scene.add(g);
  return g;
}

const barrelBridgeLobeA = circleShapeW(P.barrel[0], P.barrel[1], 4.35);
barrelBridgeLobeA.holes.push(circleHole(P.barrel[0], P.barrel[1], 0.5));
const barrelBridgeLobeB = circleShapeW(0, 0, 2.2);
barrelBridgeLobeB.holes.push(circleHole(0, 0, 0.42));
const barrelBridge = bridgeGroup('barrel_bridge', [
  { shape: barrelBridgeLobeA, depth: 0.8, bevel: 0.1, y: 4.4 },
  { shape: capsuleShapeW(P.barrel[0], P.barrel[1], 0, 0, 3.1), depth: 0.8, bevel: 0.1, y: 4.4 },
  { shape: barrelBridgeLobeB, depth: 0.8, bevel: 0.1, y: 4.4 },
]);

const trainLobeT = circleShapeW(P.third[0], P.third[1], 1.5);
trainLobeT.holes.push(circleHole(P.third[0], P.third[1], 0.37));
const trainLobeF = circleShapeW(P.fourth[0], P.fourth[1], 1.5);
trainLobeF.holes.push(circleHole(P.fourth[0], P.fourth[1], 0.37));
const trainLobeE = circleShapeW(P.escape[0], P.escape[1], 1.15);
trainLobeE.holes.push(circleHole(P.escape[0], P.escape[1], 0.37));
const trainBridge = bridgeGroup('train_bridge', [
  { shape: trainLobeT, depth: 0.8, bevel: 0.1, y: 4.5 },
  { shape: capsuleShapeW(P.third[0], P.third[1], P.fourth[0], P.fourth[1], 1.5), depth: 0.8, bevel: 0.1, y: 4.5 },
  { shape: trainLobeF, depth: 0.8, bevel: 0.1, y: 4.5 },
  { shape: capsuleShapeW(P.fourth[0], P.fourth[1], P.escape[0], P.escape[1], 1.5), depth: 0.8, bevel: 0.1, y: 4.5 },
  { shape: trainLobeE, depth: 0.8, bevel: 0.1, y: 4.5 },
]);

const palletFoot: [number, number] = [8.73, -2.84];
const palletLobe = circleShapeW(P.fork[0], P.fork[1], 0.78);
palletLobe.holes.push(circleHole(P.fork[0], P.fork[1], 0.22));
const palletBridge = bridgeGroup('pallet_bridge', [
  { shape: palletLobe, depth: 0.5, bevel: 0.08, y: 2.7 },
  { shape: capsuleShapeW(P.fork[0], P.fork[1], palletFoot[0], palletFoot[1], 0.6), depth: 0.5, bevel: 0.08, y: 2.7 },
  { shape: circleShapeW(palletFoot[0], palletFoot[1], 0.85), depth: 0.5, bevel: 0.08, y: 2.7 },
]);

const bl = Math.hypot(P.balance[0], P.balance[1]);
const cockEnd: [number, number] = [P.balance[0] + 3.0 * (P.balance[0] / bl), P.balance[1] + 3.0 * (P.balance[1] / bl)];
const cockRing = circleShapeW(P.balance[0], P.balance[1], 1.35);
cockRing.holes.push(circleHole(P.balance[0], P.balance[1], 0.78));
const balanceCock = bridgeGroup('balance_cock', [
  { shape: cockRing, depth: 0.55, bevel: 0.09, y: 5.8 },
  { shape: capsuleShapeW(P.balance[0], P.balance[1], cockEnd[0], cockEnd[1], 1.25), depth: 0.55, bevel: 0.09, y: 5.8 },
  { shape: capsuleShapeW(P.balance[0] + studLocal[0] * 0.487, P.balance[1] + studLocal[1] * 0.487, P.balance[0] + studLocal[0], P.balance[1] + studLocal[1], 0.45), depth: 0.4, bevel: 0.06, y: 5.85 },
]);

const motionLobe = capsuleShapeW(0, 0, P.mw[0], P.mw[1], 1.15);
motionLobe.holes.push(circleHole(0, 0, 0.62));
motionLobe.holes.push(circleHole(P.mw[0], P.mw[1], 0.18));
const motionBridge = bridgeGroup('motion_works_bridge', [
  { shape: motionLobe, depth: 0.2, bevel: 0.05, y: 6.6 },
]);

/* ============================ motion works + hands ============================ */

const cannonPinion = addGear('cannon_pinion', 10, MOD, 0.6, 0.33, 0, 0, 5.95, 0, matBrass);
spin(cannonPinion, 'center');

const minuteWheel = new THREE.Group();
minuteWheel.name = 'minute_wheel';
minuteWheel.position.set(P.mw[0], 0, P.mw[1]);
scene.add(minuteWheel);
spin(minuteWheel, 'minuteWheel');
addCyl('minute_arbor', 0.15, 0.15, 1.8, matSteelPolish, 0, 5.9, 0, minuteWheel);
const minuteUpper = addGear('minute_wheel_upper', 30, MOD, 0.28, 0.14, 0, 0, 5.9, 0, matSteel);
minuteUpper.position.set(0, 5.9, 0);
minuteWheel.add(minuteUpper);
const minuteLower = addGear('minute_wheel_lower', 8, MOD, 0.25, 0.14, 0, 0, 5.325, 0, matSteel);
minuteLower.position.set(0, 5.325, 0);
minuteWheel.add(minuteLower);

const hourWheel = new THREE.Group();
hourWheel.name = 'hour_wheel';
hourWheel.position.set(0, 0, 0);
scene.add(hourWheel);
spin(hourWheel, 'hour');
const hourGearShape = gearShape(32, MOD);
hourGearShape.holes.push(circleHole(0, 0, 0.56));
for (let i = 0; i < 3; i++) {
  const a = (i / 3) * TAU + 0.5;
  hourGearShape.holes.push(circleHole(Math.cos(a) * 1.02, Math.sin(a) * 1.02, 0.3));
}
const hourGearMesh = new THREE.Mesh(extrudeCentered(hourGearShape, 0.25), matBrass);
hourGearMesh.name = 'hour_wheel_gear';
hourGearMesh.position.y = 5.325;
hourWheel.add(hourGearMesh);
addCyl('hour_pipe', 0.55, 0.55, 1.3, matBrass, 0, 6.1, 0, hourWheel);

const minuteHand = new THREE.Group();
minuteHand.name = 'minute_hand';
minuteHand.position.set(0, 6.33, 0);
scene.add(minuteHand);
spin(minuteHand, 'center');
addCyl('minute_hand_hub', 0.45, 0.45, 0.09, matBlue, 0, 0, 0, minuteHand);
addBox('minute_hand_needle', 9.6, 0.07, 0.38, matBlue, 3.9, 0, 0, minuteHand);
addBox('minute_hand_tail', 1.4, 0.07, 0.55, matBlue, -1.5, 0, 0, minuteHand);
addCyl('minute_hand_weight', 0.5, 0.5, 0.09, matBlue, -2.2, 0, 0, minuteHand);

const hourHand = new THREE.Group();
hourHand.name = 'hour_hand';
hourHand.position.set(0, 6.85, 0);
scene.add(hourHand);
spin(hourHand, 'hour');
addCyl('hour_hand_hub', 0.5, 0.5, 0.1, matBlue, 0, 0, 0, hourHand);
addBox('hour_hand_needle', 5.6, 0.08, 0.48, matBlue, 2.2, 0, 0, hourHand);
addBox('hour_hand_tail', 1.0, 0.08, 0.6, matBlue, -1.1, 0, 0, hourHand);

const secondHand = new THREE.Group();
secondHand.name = 'second_hand';
secondHand.position.set(P.fourth[0], 5.49, P.fourth[1]);
scene.add(secondHand);
spin(secondHand, 'fourth');
addCyl('second_hand_hub', 0.28, 0.28, 0.08, matBlue, 0, 0, 0, secondHand);
addBox('second_hand_needle', 2.5, 0.06, 0.2, matBlue, 0.85, 0, 0, secondHand);
addBox('second_hand_tail', 0.7, 0.06, 0.3, matBlue, -0.6, 0, 0, secondHand);

/* ============================ winding works ============================ */

const crownGroup = new THREE.Group();
crownGroup.name = 'crown';
crownGroup.position.set(-13.1, 2.0, 0);
scene.add(crownGroup);
const crownBodyGeo = new THREE.CylinderGeometry(1.4, 1.4, 0.8, 32);
crownBodyGeo.rotateZ(Math.PI / 2);
const crownBody = new THREE.Mesh(crownBodyGeo, matSteel);
crownBody.name = 'crown_body';
crownGroup.add(crownBody);
for (let i = 0; i < 14; i++) {
  const a = (i / 14) * TAU;
  const ridge = new THREE.Mesh(new THREE.BoxGeometry(0.82, 0.13, 0.13), matSteel);
  ridge.name = 'crown_ridge_' + (i + 1);
  ridge.position.set(0, Math.cos(a) * 1.42, Math.sin(a) * 1.42);
  ridge.rotation.x = a;
  crownGroup.add(ridge);
}
const crownRimGeo = new THREE.TorusGeometry(1.4, 0.14, 10, 40);
crownRimGeo.rotateY(Math.PI / 2);
const crownRim = new THREE.Mesh(crownRimGeo, matSteelPolish);
crownRim.name = 'crown_rim';
crownGroup.add(crownRim);

const stemGeo = new THREE.CylinderGeometry(0.3, 0.3, 8.5, 16);
stemGeo.rotateZ(Math.PI / 2);
const stem = new THREE.Mesh(stemGeo, matSteelPolish);
stem.name = 'stem';
stem.position.set(-8.65, 2.0, 0);
scene.add(stem);

const wpGeo = extrudeCentered(gearShape(10, MOD), 0.5);
wpGeo.rotateZ(Math.PI / 2);
const windingPinion = new THREE.Mesh(wpGeo, matSteel);
windingPinion.name = 'winding_pinion';
windingPinion.position.set(-4.75, 2.0, 0);
scene.add(windingPinion);

const settingLever = new THREE.Group();
settingLever.name = 'setting_lever';
settingLever.position.set(-7.0, 0, 0.9);
scene.add(settingLever);
addBox('setting_lever_bar', 0.22, 2.3, 0.1, matSteel, 0, 1.65, 0, settingLever);
addBox('setting_lever_arm', 1.3, 0.1, 0.2, matSteel, 0.45, 2.7, 0, settingLever);
addCyl('setting_lever_pivot', 0.11, 0.11, 3.0, matSteelPolish, 0, 1.5, 0, settingLever);

const clickDir = (() => {
  const dx = P.barrel[0] - (-1.415), dz = P.barrel[1] - 1.95;
  const l = Math.hypot(dx, dz);
  return [dx / l, dz / l] as [number, number];
})();
const clickGroup = new THREE.Group();
clickGroup.name = 'click';
clickGroup.position.set(-1.415, 0, 1.95);
scene.add(clickGroup);
addBox('click_pawl', 2.0, 0.28, 0.42, matSteel, clickDir[0] * 1.05, 5.05, clickDir[1] * 1.05, clickGroup, alignY(clickDir[0], clickDir[1]));
addBox('click_spring', 1.4, 0.06, 0.14, matSteelPolish, 0.75, 4.97, 0.55, clickGroup, 0.6);
addCyl('click_pivot', 0.12, 0.12, 0.5, matSteelPolish, 0, 4.95, 0, clickGroup);

/* ============================ jewels + chatons ============================ */

const jewelPoses: Array<[number, number, number]> = [
  [0, 0.07, 0],
  [0, 4.97, 0],
  [P.third[0], 0.07, P.third[1]],
  [P.third[0], 4.97, P.third[1]],
  [P.fourth[0], 0.07, P.fourth[1]],
  [P.fourth[0], 4.97, P.fourth[1]],
  [P.escape[0], 0.07, P.escape[1]],
  [P.escape[0], 4.97, P.escape[1]],
  [P.fork[0], 0.07, P.fork[1]],
  [P.fork[0], 3.1, P.fork[1]],
  [P.balance[0], 0.07, P.balance[1]],
  [P.balance[0], 5.55, P.balance[1]],
  [P.barrel[0], 0.07, P.barrel[1]],
  [P.barrel[0], 4.97, P.barrel[1]],
  [P.mw[0], 6.82, P.mw[1]],
  [-7.0, 0.07, 0.9],
  [-1.415, 4.97, 1.95],
];
for (let i = 0; i < 17; i++) {
  const p = jewelPoses[i];
  const jewel = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.14, 20), matRuby);
  jewel.name = 'jewel_' + (i + 1);
  jewel.position.set(p[0], p[1], p[2]);
  scene.add(jewel);
  parts.push(jewel);
  const chatonGeo = new THREE.TorusGeometry(0.42, 0.1, 10, 24);
  chatonGeo.rotateX(Math.PI / 2);
  const chaton = new THREE.Mesh(chatonGeo, matChaton);
  chaton.name = 'chaton_' + (i + 1);
  chaton.position.set(p[0], p[1] - 0.03, p[2]);
  scene.add(chaton);
}

/* ============================ screws ============================ */

const screwPoses: Array<[number, number, number]> = [
  [-7.4, 4.9, -1.6],
  [-7.0, 4.9, 2.2],
  [-1.6, 4.9, -1.3],
  [0.9, 4.9, 1.5],
  [3.4, 4.9, 4.3],
  [7.6, 4.9, 5.6],
  [8.6, 4.9, 1.2],
  [cockEnd[0], 6.16, cockEnd[1]],
  [0, 6.75, -1.05],
  [-10.6, 0.0, 3.4],
  [2.6, 0.0, -10.8],
  [11.2, 0.0, 1.8],
];
for (let i = 0; i < screwPoses.length; i++) {
  const p = screwPoses[i];
  const g = new THREE.Group();
  g.name = 'screw_' + (i + 1);
  g.position.set(p[0], p[1], p[2]);
  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.22, 20), matBlue);
  head.name = 'screw_' + (i + 1) + '_head';
  head.position.y = 0.11;
  g.add(head);
  const slot = new THREE.Mesh(new THREE.BoxGeometry(0.78, 0.06, 0.1), matDark);
  slot.name = 'screw_' + (i + 1) + '_slot';
  slot.position.y = 0.2;
  slot.rotation.y = i * 0.7;
  g.add(slot);
  scene.add(g);
  parts.push(g);
}

/* ============================ engraving ============================ */

const engraving = new THREE.Mesh(
  new THREE.PlaneGeometry(6.8, 1.7),
  new THREE.MeshStandardMaterial({ map: engraveTex, transparent: true, metalness: 0.4, roughness: 0.5, polygonOffset: true, polygonOffsetFactor: -2 })
);
engraving.name = 'engraving';
{
  const g = engraving.geometry as THREE.PlaneGeometry;
  g.rotateX(-Math.PI / 2);
}
engraving.position.set(4.63, 4.97, 4.24);
engraving.rotation.y = -15 * D2R;
scene.add(engraving);

/* ============================ shadows + anonymous names ============================ */

let anon = 0;
scene.traverse((o) => {
  const m = o as THREE.Mesh;
  if (m.isMesh) {
    m.castShadow = true;
    m.receiveShadow = true;
  }
  if (!o.name) o.name = 'part_' + (anon++);
});
engraving.castShadow = false;
ground.castShadow = false;

/* ============================ register parts for explode ============================ */

const OV: Record<string, PartOpts> = {
  main_plate: { dir: new THREE.Vector3(0, -1, 0), dist: 7 },
  barrel_teeth: { dir: new THREE.Vector3(-0.85, 0.6, 0), dist: 10 },
  mainspring: { dir: new THREE.Vector3(-1, 0.35, 0), dist: 6.5 },
  arbor: { dir: new THREE.Vector3(-0.6, 1, 0), dist: 9 },
  ratchet_wheel: { dir: new THREE.Vector3(-0.5, 1, 0.1), dist: 11 },
  click: { dir: new THREE.Vector3(-0.35, 1, 0.7), dist: 9 },
  center_arbor: { dist: 11.5 },
  center_pinion: { dir: new THREE.Vector3(0.1, 1, 0.06), dist: 10.2 },
  cannon_pinion: { dir: new THREE.Vector3(0, 1, 0.15), dist: 12.8 },
  minute_hand: { dir: new THREE.Vector3(0, 1, 0.05), dist: 14 },
  hour_hand: { dir: new THREE.Vector3(0.06, 1, 0), dist: 15.5 },
  hour_wheel: { dir: new THREE.Vector3(0, 1, -0.12), dist: 9 },
  minute_wheel: { dir: new THREE.Vector3(0, 0.5, -1), dist: 7 },
  motion_works_bridge: { dir: new THREE.Vector3(0, 1, 0), dist: 17 },
  third_pinion: { dist: 6.8 },
  third_arbor: { dist: 10.5 },
  fourth_pinion: { dist: 8.5 },
  fourth_arbor: { dist: 11 },
  escape_pinion: { dist: 8.0 },
  escape_arbor: { dist: 10.8 },
  pallet_bridge: { dir: new THREE.Vector3(0.75, 1, -0.5), dist: 10 },
  balance_wheel: { dir: new THREE.Vector3(P.balance[0], 1.0, P.balance[1]), dist: 9 },
  hairspring: { dir: new THREE.Vector3(0.7, 1, -0.3), dist: 12 },
  balance_cock: { dir: new THREE.Vector3(0.8, 1, -0.35), dist: 10.5 },
  stud: { dir: new THREE.Vector3(0.7, 1, -0.25), dist: 13 },
  barrel_bridge: { dir: new THREE.Vector3(-0.55, 1, -0.1), dist: 10.5 },
  train_bridge: { dir: new THREE.Vector3(0.45, 1, 0.2), dist: 10.5 },
};

const topLevel: THREE.Object3D[] = [
  mainPlate, drum, barrelTeeth, mainspring, barrelArbor, ratchetWheel,
  centerWheel, centerPinion, centerArbor, cannonPinion, minuteHand,
  thirdWheel, thirdPinion, thirdArbor,
  fourthWheel, fourthPinion, fourthArbor, secondHand,
  escapeWheel, escapePinion, escapeArbor,
  forkGroup, palletBridge, balanceGroup, hairspring, balanceCock, stud,
  barrelBridge, trainBridge, motionBridge, minuteWheel, hourWheel, hourHand,
  crownGroup, stem, windingPinion, settingLever, clickGroup, engraving,
];
for (const t of topLevel) registerPart(t, OV[t.name]);
for (const p of parts) if (!partRecs.some((r) => r.obj === p)) registerPart(p);

/* ============================ simulated clock ============================ */

const BARREL_TEETH = 72, CENTER_TEETH = 80, CENTER_PINION = 12;
const THIRD_TEETH = 75, THIRD_PINION = 10, FOURTH_TEETH = 80, FOURTH_PINION = 10;

interface WatchState {
  t: number; balance: number; pallet: number; escape: number;
  fourth: number; third: number; center: number; barrel: number;
  second: number; minute: number; hour: number;
}

let simT = 0;

const watch = {
  parts,
  paused: false,
  reset(): void { simT = 0; },
  step(dt: number): void { simT += dt; },
  state(): WatchState {
    const t = simT;
    const k = Math.floor(5 * t);
    const tau = k / 5;
    const fourth = (2 * Math.PI * tau) / 60;
    const third = -fourth * (FOURTH_PINION / THIRD_TEETH);
    const center = (2 * Math.PI * tau) / 3600;
    const barrel = -center * (CENTER_PINION / BARREL_TEETH);
    const minute = center;
    const hour = minute / 12;
    const second = fourth;
    const escape = (-k * 2 * Math.PI) / 30;
    const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
    const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
    return { t, balance, pallet, escape, fourth, third, center, barrel, second, minute, hour };
  },
  explode(f: number): void {
    explodeF = THREE.MathUtils.clamp(f, 0, 1);
    explodeTarget = explodeF;
    applyExplode(explodeF);
  },
};
W.__watch = watch;

/* ============================ labels ============================ */

function findPart(n: string): THREE.Object3D {
  const p = parts.find((q) => q.name === n);
  if (!p) throw new Error('missing part ' + n);
  return p;
}

interface LabelDef { obj: THREE.Object3D; dx: number; dy: number; dz: number }
const labelDefs: LabelDef[] = [
  { obj: findPart('mainspring_barrel'), dx: 0, dy: 3.4, dz: 0 },
  { obj: findPart('center_wheel'), dx: 0, dy: 1.2, dz: 0 },
  { obj: findPart('third_wheel'), dx: 0, dy: 1.0, dz: 0 },
  { obj: findPart('fourth_wheel'), dx: 0, dy: 0.9, dz: 0 },
  { obj: findPart('escape_wheel'), dx: 0, dy: 1.2, dz: 0 },
  { obj: findPart('pallet_fork'), dx: 0, dy: 2.8, dz: 0 },
  { obj: findPart('balance_wheel'), dx: 0, dy: 5.2, dz: 0 },
  { obj: findPart('hairspring'), dx: 0, dy: 0.9, dz: 0 },
  { obj: findPart('balance_cock'), dx: 10.8, dy: 6.7, dz: -3.8 },
  { obj: findPart('barrel_bridge'), dx: -4.2, dy: 5.4, dz: -2.5 },
  { obj: findPart('train_bridge'), dx: 4.6, dy: 5.5, dz: 4.2 },
  { obj: findPart('main_plate'), dx: -9, dy: 1.3, dz: 6 },
  { obj: findPart('crown'), dx: 0, dy: 2.6, dz: 0 },
  { obj: findPart('ratchet_wheel'), dx: 0, dy: 0.9, dz: 0 },
  { obj: findPart('click'), dx: 0, dy: 5.6, dz: 0 },
  { obj: findPart('cannon_pinion'), dx: 0, dy: 0.9, dz: 0 },
  { obj: findPart('minute_wheel'), dx: 0, dy: 6.9, dz: 0 },
  { obj: findPart('hour_wheel'), dx: 1.8, dy: 5.9, dz: 1.0 },
];

let labelsVisible = true;
const labelEls: HTMLDivElement[] = [];
for (const def of labelDefs) {
  const el = document.createElement('div');
  el.textContent = def.obj.name.replace(/_/g, ' ');
  el.style.cssText = 'position:fixed;transform:translate(-50%,-140%);padding:2px 6px;background:rgba(8,10,14,0.72);border:1px solid rgba(160,180,210,0.35);border-radius:4px;color:#d7deea;font:11px/1.2 system-ui,sans-serif;pointer-events:none;white-space:nowrap;z-index:5;';
  document.body.appendChild(el);
  labelEls.push(el);
}

const projV = new THREE.Vector3();
function updateLabels(): void {
  for (let i = 0; i < labelDefs.length; i++) {
    const def = labelDefs[i];
    const el = labelEls[i];
    if (!labelsVisible) { el.style.display = 'none'; continue; }
    projV.set(def.obj.position.x + def.dx, def.obj.position.y + def.dy, def.obj.position.z + def.dz);
    projV.project(camera);
    if (projV.z > 1 || projV.z < -1) { el.style.display = 'none'; continue; }
    el.style.display = 'block';
    el.style.left = ((projV.x * 0.5 + 0.5) * window.innerWidth) + 'px';
    el.style.top = ((-projV.y * 0.5 + 0.5) * window.innerHeight) + 'px';
  }
}

/* ============================ UI ============================ */

const ui = document.createElement('div');
ui.style.cssText = 'position:fixed;top:10px;left:10px;z-index:10;display:flex;gap:6px;';
document.body.appendChild(ui);

function mkButton(text: string, fn: () => void): HTMLButtonElement {
  const b = document.createElement('button');
  b.textContent = text;
  b.style.cssText = 'padding:6px 10px;background:rgba(16,20,28,0.85);color:#dbe3f0;border:1px solid rgba(130,150,180,0.4);border-radius:6px;font:12px system-ui,sans-serif;cursor:pointer;';
  b.addEventListener('click', fn);
  ui.appendChild(b);
  return b;
}

function toggleExplode(): void { explodeTarget = explodeTarget > 0.5 ? 0 : 1; }
function togglePause(): void {
  watch.paused = !watch.paused;
  pauseBtn.textContent = watch.paused ? 'Resume [P]' : 'Pause [P]';
}
function toggleLabels(): void { labelsVisible = !labelsVisible; }

mkButton('Explode [E]', toggleExplode);
const pauseBtn = mkButton('Pause [P]', togglePause);
mkButton('Reset [R]', () => watch.reset());
mkButton('Labels [L]', toggleLabels);

window.addEventListener('keydown', (e: KeyboardEvent) => {
  const k = e.key.toLowerCase();
  if (k === 'e') toggleExplode();
  else if (k === 'p') togglePause();
  else if (k === 'r') watch.reset();
  else if (k === 'l') toggleLabels();
});

/* ============================ resize ============================ */

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

/* ============================ render loop ============================ */

const clock = new THREE.Clock();
let firstFrame = false;

renderer.setAnimationLoop(() => {
  const delta = clock.getDelta();

  if (!watch.paused) watch.step(Math.min(delta, 1 / 30));
  const S = watch.state();

  const angles: Record<string, number> = {
    barrel: S.barrel,
    center: S.center,
    third: S.third,
    fourth: S.fourth,
    escape: S.escape,
    balance: S.balance,
    pallet: S.pallet,
    minuteWheel: -S.center / 3,
    hour: S.hour,
  };
  for (const sp of spinners) sp.obj.rotation.y = angles[sp.key];

  const breath = 1 + 0.06 * (S.balance / (1.2 * Math.PI));
  hairspring.scale.set(breath, 1, breath);
  hairspring.rotation.y = S.balance * 0.12;

  if (explodeF !== explodeTarget) {
    const d = explodeTarget - explodeF;
    const inc = Math.sign(d) * Math.min(Math.abs(d), delta * 0.85);
    explodeF += inc;
    if (Math.abs(explodeTarget - explodeF) < 0.001) explodeF = explodeTarget;
    applyExplode(explodeF);
  }

  controls.update();
  renderer.render(scene, camera);
  updateLabels();

  if (!firstFrame) {
    firstFrame = true;
    W.__ready = true;
  }
});
```