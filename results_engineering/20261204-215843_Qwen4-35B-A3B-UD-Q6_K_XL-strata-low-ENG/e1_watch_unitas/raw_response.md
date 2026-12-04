```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

/* ============================ renderer / scene ============================ */
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0a0a0c);

const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 0.1, 600);
camera.position.set(-2, 44, 26);

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(-10, 1, -5);
controls.enableDamping = true;
controls.maxPolarAngle = Math.PI * 0.49;
controls.update();

/* ============================ lights (studio macro) ============================ */
const key = new THREE.DirectionalLight(0xffffff, 2.6);
key.position.set(18, 46, 16);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -38; key.shadow.camera.right = 38;
key.shadow.camera.top = 38; key.shadow.camera.bottom = -38;
key.shadow.camera.near = 5; key.shadow.camera.far = 120;
key.shadow.bias = -0.0004;
key.target.position.set(-9, 0, -5);
scene.add(key, key.target);

const fill = new THREE.DirectionalLight(0xbfd0ff, 0.65);
fill.position.set(-30, 22, 24);
scene.add(fill);

const rim = new THREE.DirectionalLight(0xffdcae, 1.5);
rim.position.set(-8, 12, -44);
scene.add(rim);

scene.add(new THREE.HemisphereLight(0x8a97b5, 0x11131a, 0.35));

/* ============================ procedural textures ============================ */
function canvasTexture(w: number, h: number, draw: (c: CanvasRenderingContext2D) => void): THREE.CanvasTexture {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
  const c = cv.getContext('2d')!;
  draw(c);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8;
  return t;
}

const perlageTex = canvasTexture(1024, 1024, (c) => {
  c.fillStyle = '#b6bbc2'; c.fillRect(0, 0, 1024, 1024);
  for (let row = 0; row < 34; row++) {
    for (let col = 0; col < 34; col++) {
      const x = col * 32 + (row % 2 ? 16 : 0), y = row * 32;
      const g = c.createRadialGradient(x, y, 3, x, y, 24);
      g.addColorStop(0, 'rgba(255,255,255,0.55)');
      g.addColorStop(0.65, 'rgba(125,130,138,0.35)');
      g.addColorStop(1, 'rgba(150,155,162,0)');
      c.fillStyle = g; c.beginPath(); c.arc(x, y, 24, 0, Math.PI * 2); c.fill();
    }
  }
});
perlageTex.repeat.set(0.22, 0.22);

const genevaTex = canvasTexture(1024, 1024, (c) => {
  c.fillStyle = '#c9a95e'; c.fillRect(0, 0, 1024, 1024);
  c.save(); c.translate(512, 512); c.rotate(-0.32); c.translate(-700, -700);
  for (let x = 0; x < 1500; x += 108) {
    const g = c.createLinearGradient(x, 0, x + 108, 0);
    g.addColorStop(0, '#ecd594'); g.addColorStop(0.45, '#cda95c');
    g.addColorStop(0.85, '#a5813a'); g.addColorStop(1, '#8f6d2e');
    c.fillStyle = g; c.fillRect(x, 0, 108, 1500);
    c.fillStyle = 'rgba(255,255,255,0.35)'; c.fillRect(x + 105, 0, 3, 1500);
  }
  c.restore();
});
genevaTex.repeat.set(0.14, 0.14);

const textTex = canvasTexture(2048, 512, (c) => {
  c.clearRect(0, 0, 2048, 512);
  c.fillStyle = 'rgba(60,42,12,0.95)';
  c.textAlign = 'center'; c.textBaseline = 'middle';
  c.font = '600 130px "Times New Roman", Georgia, serif';
  c.fillText('UNITAS 6497  ·  17 JEWELS', 1024, 190);
  c.font = '600 95px "Times New Roman", Georgia, serif';
  c.fillText('S W I S S   M A D E', 1024, 380);
});
textTex.wrapS = textTex.wrapT = THREE.ClampToEdgeWrapping;

/* ============================ materials ============================ */
const matBrass = new THREE.MeshStandardMaterial({ color: 0xc9a24b, metalness: 1, roughness: 0.32 });
const matSteel = new THREE.MeshStandardMaterial({ color: 0xd7dbdf, metalness: 1, roughness: 0.22 });
const matSteelDark = new THREE.MeshStandardMaterial({ color: 0x8d939a, metalness: 1, roughness: 0.35 });
const matBlued = new THREE.MeshPhysicalMaterial({ color: 0x27439e, metalness: 0.95, roughness: 0.28, clearcoat: 0.6 });
const matGold = new THREE.MeshStandardMaterial({ color: 0xe4bf63, metalness: 1, roughness: 0.25 });
const matGilded = new THREE.MeshStandardMaterial({ color: 0xffffff, metalness: 1, roughness: 0.42, map: genevaTex });
const matPlate = new THREE.MeshStandardMaterial({ color: 0xffffff, metalness: 1, roughness: 0.5, map: perlageTex });
const matJewel = new THREE.MeshPhysicalMaterial({
  color: 0xd41f3f, metalness: 0, roughness: 0.06, transmission: 0.55, thickness: 0.6,
  ior: 1.76, clearcoat: 1, clearcoatRoughness: 0.05
});

/* ============================ movement root ============================ */
const movement = new THREE.Group();
scene.add(movement);

const parts: THREE.Object3D[] = [];
function reg(name: string, o: THREE.Object3D): THREE.Object3D {
  o.name = name;
  o.traverse((c) => { if ((c as THREE.Mesh).isMesh) { c.castShadow = true; c.receiveShadow = true; } });
  parts.push(o);
  return o;
}

/* ============================ explode registry ============================ */
const explodables: { obj: THREE.Object3D; base: THREE.Vector3; dir: THREE.Vector3 }[] = [];
function explodable(obj: THREE.Object3D, dx: number, dy: number, dz: number): void {
  explodables.push({ obj, base: obj.position.clone(), dir: new THREE.Vector3(dx, dy, dz) });
}
function applyExplode(amt: number): void {
  for (const e of explodables) e.obj.position.copy(e.base).addScaledVector(e.dir, amt);
}

/* ============================ gear geometry ============================ */
type GearKind = 'wheel' | 'pinion' | 'escape';
function gearGeometry(teeth: number, rPitch: number, m: number, thick: number, holeR: number, kind: GearKind = 'wheel'): THREE.BufferGeometry {
  const shape = new THREE.Shape();
  const p = (Math.PI * 2) / teeth;
  let rOut = rPitch + m * 0.45, rRoot = rPitch - m * 0.55;
  if (kind === 'pinion') { rOut = rPitch + m * 0.75; rRoot = rPitch - m * 0.75; }
  if (kind === 'escape') { rOut = rPitch + m * 0.6; rRoot = rPitch - m * 1.0; }
  let started = false;
  const add = (a: number, r: number): void => {
    const x = Math.cos(a) * r, y = Math.sin(a) * r;
    if (!started) { shape.moveTo(x, y); started = true; } else shape.lineTo(x, y);
  };
  for (let i = 0; i < teeth; i++) {
    const a = i * p;
    if (kind === 'escape') {
      add(a - 0.5 * p, rRoot); add(a - 0.4 * p, rRoot); add(a - 0.06 * p, rOut);
      add(a + 0.04 * p, rOut * 0.9); add(a + 0.14 * p, rRoot);
    } else if (kind === 'pinion') {
      add(a - 0.5 * p, rRoot); add(a - 0.2 * p, rRoot); add(a - 0.05 * p, rOut);
      add(a + 0.05 * p, rOut); add(a + 0.2 * p, rRoot);
    } else {
      add(a - 0.5 * p, rRoot); add(a - 0.24 * p, rRoot); add(a - 0.1 * p, rOut);
      add(a + 0.1 * p, rOut); add(a + 0.24 * p, rRoot);
    }
  }
  if (holeR > 0) {
    const h = new THREE.Path();
    h.absarc(0, 0, holeR, 0, Math.PI * 2, true);
    shape.holes.push(h);
  }
  const g = new THREE.ExtrudeGeometry(shape, { depth: thick, bevelEnabled: false, steps: 1, curveSegments: 8 });
  g.rotateX(-Math.PI / 2);
  g.translate(0, -thick / 2, 0);
  return g;
}

function capsuleShape(x1: number, x2: number, r: number): THREE.Shape {
  const s = new THREE.Shape();
  s.moveTo(x1, -r); s.lineTo(x2, -r);
  s.absarc(x2, 0, r, -Math.PI / 2, Math.PI / 2, false);
  s.lineTo(x1, r);
  s.absarc(x1, 0, r, Math.PI / 2, Math.PI * 1.5, false);
  return s;
}
function bridgeExtrude(shape: THREE.Shape, thick: number): THREE.BufferGeometry {
  const g = new THREE.ExtrudeGeometry(shape, {
    depth: thick, bevelEnabled: true, bevelThickness: 0.09, bevelSize: 0.09, bevelSegments: 2, curveSegments: 24
  });
  g.rotateX(-Math.PI / 2);
  return g;
}

/* ============================ train data (module 0.2, mm) ============================ */
const M = 0.2;
interface WheelData { teeth: number; pinion: number; radius: number; pinionRadius: number; }
const TRAIN = {
  barrel: { teeth: 72, pinion: 0, radius: 7.2, pinionRadius: 0 } as WheelData,
  center: { teeth: 80, pinion: 12, radius: 8.0, pinionRadius: 1.2 } as WheelData,
  third: { teeth: 75, pinion: 10, radius: 7.5, pinionRadius: 1.0 } as WheelData,
  fourth: { teeth: 80, pinion: 10, radius: 8.0, pinionRadius: 1.0 } as WheelData,
  escape: { teeth: 15, pinion: 8, radius: 1.5, pinionRadius: 0.8 } as WheelData
};
const Mm = 0.1; // module of the motion works

/* ============================ helpers ============================ */
function station(name: string, x: number, z: number): THREE.Group {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  g.name = name;
  movement.add(g);
  return g;
}
function makeWheel(name: string, d: WheelData, y: number, opts: { mat: THREE.Material; kind?: GearKind; solid?: boolean; spokes?: number; thick?: number }): THREE.Group {
  const grp = new THREE.Group();
  grp.userData = { teeth: d.teeth, pinion: d.pinion, radius: d.radius, pinionRadius: d.pinionRadius };
  const thick = opts.thick ?? 0.3;
  const holeR = opts.solid ? 0 : Math.max(0.25, d.radius - M * 0.55 - 1.15);
  const ring = new THREE.Mesh(gearGeometry(d.teeth, d.radius, M, thick, holeR, opts.kind ?? 'wheel'), opts.mat);
  reg(name, ring);
  grp.add(ring);
  if (holeR > 0.5) {
    const nSpokes = opts.spokes ?? 4;
    const hubR = Math.min(1.1, Math.max(0.45, d.radius * 0.16));
    const len = holeR - hubR + 0.5;
    for (let i = 0; i < nSpokes; i++) {
      const a = (i / nSpokes) * Math.PI * 2 + 0.4;
      const sp = new THREE.Mesh(new THREE.BoxGeometry(len, thick * 0.8, 0.55), opts.mat);
      sp.position.set(Math.cos(a) * (hubR + len / 2 - 0.25), 0, -Math.sin(a) * (hubR + len / 2 - 0.25));
      sp.rotation.y = a;
      reg(name + '_spoke_' + (i + 1), sp);
      grp.add(sp);
    }
  }
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(Math.min(1.0, Math.max(0.4, d.radius * 0.15)), Math.min(1.0, Math.max(0.4, d.radius * 0.15)), thick + 0.35, 20), opts.mat);
  reg(name + '_hub', hub);
  grp.add(hub);
  grp.position.y = y;
  return grp;
}
function makePinion(name: string, leaves: number, rPitch: number, len: number, y: number, mat: THREE.Material): THREE.Mesh {
  const m = new THREE.Mesh(gearGeometry(leaves, rPitch, M, len, 0, 'pinion'), mat);
  reg(name, m);
  m.position.y = y;
  return m;
}
function addJewel(n: number, parent: THREE.Object3D, x: number, y: number, z: number): void {
  const chaton = new THREE.Mesh(new THREE.TorusGeometry(0.52, 0.16, 10, 28), matGold);
  chaton.rotation.x = Math.PI / 2;
  chaton.position.set(x, y - 0.05, z);
  reg('chaton_' + n, chaton);
  parent.add(chaton);
  const j = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.32, 0.24, 24), matJewel);
  j.position.set(x, y, z);
  reg('jewel_' + n, j);
  parent.add(j);
}
function addScrew(n: number, parent: THREE.Object3D, x: number, y: number, z: number, rotY = 0): void {
  const g = new THREE.Group();
  g.position.set(x, y, z);
  g.rotation.y = rotY;
  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.58, 0.34, 20), matBlued);
  reg('screw_' + n, head);
  g.add(head);
  const slot = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.1, 0.18), new THREE.MeshStandardMaterial({ color: 0x14161c, metalness: 0.6, roughness: 0.5 }));
  slot.position.y = 0.14;
  slot.name = 'screw_slot_' + n;
  g.add(slot);
  parent.add(g);
}
function makeSpiralTube(turns: number, r0: number, r1: number, tubeR: number, y: number, mat: THREE.Material, name: string): THREE.Mesh {
  const pts: THREE.Vector3[] = [];
  const N = 300;
  for (let i = 0; i <= N; i++) {
    const f = i / N, a = f * Math.PI * 2 * turns, r = r0 + (r1 - r0) * f;
    pts.push(new THREE.Vector3(Math.cos(a) * r, 0, Math.sin(a) * r));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const mesh = new THREE.Mesh(new THREE.TubeGeometry(curve, 500, tubeR, 6, false), mat);
  reg(name, mesh);
  mesh.position.y = y;
  return mesh;
}
function makeLabel(text: string, x: number, y: number, z: number): void {
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 128;
  const c = cv.getContext('2d')!;
  c.font = 'bold 46px Arial';
  c.textAlign = 'center'; c.textBaseline = 'middle';
  c.lineWidth = 8; c.strokeStyle = 'rgba(0,0,0,0.75)';
  c.strokeText(text, 256, 64);
  c.fillStyle = '#f2f4f8';
  c.fillText(text, 256, 64);
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: false }));
  sp.scale.set(9, 2.25, 1);
  sp.position.set(x, y, z);
  sp.renderOrder = 10;
  movement.add(sp);
}

/* ============================ main plate ============================ */
const plate = new THREE.Mesh(
  new THREE.CylinderGeometry(27, 27, 1.4, 96),
  [matSteelDark, matPlate, matSteelDark]
);
plate.position.set(-9, -0.7, -5);
reg('main_plate', plate);
movement.add(plate);
explodable(plate, 0, -13, 0);
addJewel(6, plate, -26.3 + 9, 0.85, -13 + 5);   // balance lower (world -26.3,0.5,-13)
addJewel(8, plate, -26.3 + 9, 0.85, 0 + 5);     // escape lower
addJewel(9, plate, 15.0 + 9, 0.85, 0 + 5);      // stem pivot
addJewel(10, plate, 11.0 + 9, 0.85, 5.0 + 5);   // setting lever pivot
addJewel(16, plate, -9 + 9, 0.85, 0 + 5);       // third lower
addJewel(17, plate, -17.5 + 9, 0.85, 0 + 5);    // fourth lower

/* ============================ stations ============================ */
const stBarrel = station('st_barrel', 8.4, 0);
const stCenter = station('st_center', 0, 0);
const stThird = station('st_third', -9, 0);
const stFourth = station('st_fourth', -17.5, 0);
const stEscape = station('st_escape', -26.3, 0);
const stPallet = station('st_pallet', -26.3, -6.2);
const stBalance = station('st_balance', -26.3, -13);

/* ---- barrel ---- */
const spBarrel = new THREE.Group(); stBarrel.add(spBarrel);
const barrelDrum = new THREE.Mesh(new THREE.CylinderGeometry(6.6, 6.6, 2.8, 64, 1, true),
  new THREE.MeshStandardMaterial({ color: 0xbfc4c9, metalness: 1, roughness: 0.3, side: THREE.DoubleSide }));
barrelDrum.position.y = 2.6;
reg('mainspring_barrel', barrelDrum);
spBarrel.add(barrelDrum);
const barrelBottom = new THREE.Mesh(new THREE.CylinderGeometry(6.6, 6.6, 0.25, 64), matSteel);
barrelBottom.position.y = 1.35;
reg('barrel_bottom', barrelBottom);
spBarrel.add(barrelBottom);
const barrelGear = new THREE.Mesh(gearGeometry(TRAIN.barrel.teeth, TRAIN.barrel.radius, M, 0.6, 5.9), matBrass);
barrelGear.position.y = 1.2;
barrelGear.userData = { teeth: TRAIN.barrel.teeth, pinion: 0, radius: TRAIN.barrel.radius, pinionRadius: 0 };
reg('barrel_gear', barrelGear);
spBarrel.add(barrelGear);
const arbor = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.8, 5.2, 24), matSteel);
arbor.position.y = 2.8;
reg('arbor', arbor);
spBarrel.add(arbor);
spBarrel.add(makeSpiralTube(5.5, 1.5, 5.6, 0.15, 2.6, matBlued, 'mainspring'));
const ratchet = new THREE.Mesh(gearGeometry(36, 4.2, M, 0.4, 0.8, 'pinion'), matBrass);
ratchet.position.y = 4.85;
reg('ratchet_wheel', ratchet);
stBarrel.add(ratchet);
explodable(ratchet, 13, 15, 5);
const click = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.35, 0.85), matSteel);
click.position.set(4.4, 4.85, -2.6);
click.rotation.y = 0.7;
reg('click', click);
stBarrel.add(click);
explodable(click, 15, 13, -6);

/* ---- center wheel ---- */
const spCenter = new THREE.Group(); stCenter.add(spCenter);
const centerWheel = makeWheel('center_wheel', TRAIN.center, 2.2, { mat: matBrass, spokes: 4 });
spCenter.add(centerWheel);
const centerPinion = makePinion('center_pinion', TRAIN.center.pinion, TRAIN.center.pinionRadius, 2.0, 1.2, matSteel);
spCenter.add(centerPinion);
const centerStaff = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, 5.0, 16), matSteel);
centerStaff.position.y = 2.7;
reg('center_arbor', centerStaff);
spCenter.add(centerStaff);
// cannon pinion + minute hand on the center axis
const cannon = new THREE.Mesh(gearGeometry(10, 0.5, Mm, 1.0, 0, 'pinion'), matBrass);
cannon.position.y = 4.15;
reg('cannon_pinion', cannon);
spCenter.add(cannon);
addJewel(13, stCenter, 0, 4.75, 0);
const minuteHandGrp = new THREE.Group();
minuteHandGrp.position.y = 5.05;
const minuteHand = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.09, 10.5), matBlued);
minuteHand.position.z = -3.6;
reg('minute_hand', minuteHand);
minuteHandGrp.add(minuteHand);
spCenter.add(minuteHandGrp);

/* ---- third wheel ---- */
const spThird = new THREE.Group(); stThird.add(spThird);
spThird.add(makeWheel('third_wheel', TRAIN.third, 1.2, { mat: matBrass, spokes: 4 }));
spThird.add(makePinion('third_pinion', TRAIN.third.pinion, TRAIN.third.pinionRadius, 1.7, 2.2, matSteel));
const thirdStaff = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 3.6, 16), matSteel);
thirdStaff.position.y = 2.0; reg('third_arbor', thirdStaff); spThird.add(thirdStaff);

/* ---- fourth wheel ---- */
const spFourth = new THREE.Group(); stFourth.add(spFourth);
spFourth.add(makeWheel('fourth_wheel', TRAIN.fourth, 2.2, { mat: matBrass, spokes: 4 }));
spFourth.add(makePinion('fourth_pinion', TRAIN.fourth.pinion, TRAIN.fourth.pinionRadius, 1.7, 1.2, matSteel));
const fourthStaff = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 4.8, 16), matSteel);
fourthStaff.position.y = 2.6; reg('fourth_arbor', fourthStaff); spFourth.add(fourthStaff);
const secondHand = new THREE.Mesh(new THREE.BoxGeometry(0.17, 0.07, 13.5), matBlued);
secondHand.position.set(0, 4.7, -4.8);
reg('second_hand', secondHand);
spFourth.add(secondHand);
const secondCounter = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.09, 16), matBlued);
secondCounter.position.set(0, 4.7, 1.4);
reg('second_counterweight', secondCounter);
spFourth.add(secondCounter);

/* ---- escape wheel ---- */
const spEscape = new THREE.Group(); stEscape.add(spEscape);
const escapeWheel = makeWheel('escape_wheel', TRAIN.escape, 1.2, { mat: matSteel, kind: 'escape', solid: true, thick: 0.28 });
escapeWheel.userData = { teeth: 15, pinion: 8, radius: 1.5, pinionRadius: 0.8 };
spEscape.add(escapeWheel);
spEscape.add(makePinion('escape_pinion', TRAIN.escape.pinion, TRAIN.escape.pinionRadius, 1.5, 2.2, matSteel));
const escapeStaff = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 3.4, 12), matSteel);
escapeStaff.position.y = 1.9; reg('escape_arbor', escapeStaff); spEscape.add(escapeStaff);

/* ---- motion works ---- */
const spHour = new THREE.Group(); stCenter.add(spHour);
const hourWheel = new THREE.Mesh(gearGeometry(40, 2.0, Mm, 0.25, 1.0), matBrass);
hourWheel.position.y = 4.5;
reg('hour_wheel', hourWheel);
spHour.add(hourWheel);
addJewel(12, stCenter, 0, 4.85, 0);
const hourHand = new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.09, 7.5), matBlued);
hourHand.position.set(0, 4.85, -2.6);
reg('hour_hand', hourHand);
spHour.add(hourHand);

const mwGrp = new THREE.Group();
mwGrp.position.set(0, 0, 2.0);
stCenter.add(mwGrp);
const spinMW = new THREE.Group();
mwGrp.add(spinMW);
const minuteWheel = new THREE.Mesh(gearGeometry(30, 1.5, Mm, 0.25, 0), matBrass);
minuteWheel.position.y = 4.15;
reg('minute_wheel', minuteWheel);
spinMW.add(minuteWheel);
const minutePinion = new THREE.Mesh(gearGeometry(10, 0.5, Mm, 0.9, 0, 'pinion'), matSteel);
minutePinion.position.y = 4.5;
reg('minute_pinion', minutePinion);
spinMW.add(minutePinion);
addJewel(11, stCenter, 0, 5.05, 2.0);

/* ---- pallet fork ---- */
const spPallet = new THREE.Group();
spPallet.position.y = 1.2;
stPallet.add(spPallet);
const palletLever = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.3, 3.4), matSteel);
palletLever.position.z = -2.0;
reg('pallet_fork', palletLever);
spPallet.add(palletLever);
for (const s of [-1, 1]) {
  const a = s * 0.33;
  const arm = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.26, 4.7), matSteel);
  arm.rotation.y = a;
  arm.position.set(Math.sin(a) * 2.35, 0, Math.cos(a) * 2.35);
  reg(s < 0 ? 'pallet_arm_entry' : 'pallet_arm_exit', arm);
  spPallet.add(arm);
  const stone = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.28, 0.95), matJewel);
  stone.rotation.y = a;
  stone.position.set(Math.sin(a) * 4.7, 0, Math.cos(a) * 4.7);
  reg(s < 0 ? 'pallet_stone_entry' : 'pallet_stone_exit', stone);
  spPallet.add(stone);
  const horn = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.28, 0.9), matSteel);
  horn.position.set(s * 0.38, 0, -3.9);
  reg(s < 0 ? 'fork_horn_left' : 'fork_horn_right', horn);
  spPallet.add(horn);
}
const palletStaff = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 1.6, 12), matSteel);
reg('pallet_arbor', palletStaff);
spPallet.add(palletStaff);
const palletBridge = new THREE.Mesh(new THREE.CylinderGeometry(1.3, 1.5, 0.6, 24), matSteelDark);
palletBridge.position.y = 0.0;
reg('pallet_bridge', palletBridge);
palletBridge.position.y = -0.9;
stPallet.add(palletBridge);
addJewel(5, stPallet, 0, 0.75, 0);

/* ---- balance wheel ---- */
const spBalance = new THREE.Group();
stBalance.add(spBalance);
const balanceRim = new THREE.Mesh(new THREE.TorusGeometry(4.2, 0.42, 14, 72), matBrass);
balanceRim.rotation.x = Math.PI / 2;
balanceRim.position.y = 2.8;
reg('balance_wheel', balanceRim);
spBalance.add(balanceRim);
const balanceBar = new THREE.Mesh(new THREE.BoxGeometry(8.1, 0.3, 0.75), matBrass);
balanceBar.position.y = 2.8;
reg('balance_bar', balanceBar);
spBalance.add(balanceBar);
const balanceHub = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.6, 20), matSteel);
balanceHub.position.y = 2.8;
reg('balance_hub', balanceHub);
spBalance.add(balanceHub);
const balanceStaff = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 4.4, 14), matSteel);
balanceStaff.position.y = 2.3;
reg('balance_staff', balanceStaff);
spBalance.add(balanceStaff);
const roller = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.75, 0.35, 20), matSteel);
roller.position.y = 1.35;
reg('roller', roller);
spBalance.add(roller);
const impulsePin = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.55, 10), matJewel);
impulsePin.position.set(0.55, 1.55, 0.2);
reg('impulse_pin', impulsePin);
spBalance.add(impulsePin);
for (let i = 0; i < 4; i++) {
  const a = Math.PI / 4 + i * Math.PI / 2;
  const bs = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.42, 12), matGold);
  bs.position.set(Math.cos(a) * 4.55, 2.8, Math.sin(a) * 4.55);
  bs.rotation.z = Math.PI / 2;
  bs.rotation.y = -a;
  reg('balance_screw_' + (i + 1), bs);
  spBalance.add(bs);
}
const hairspring = makeSpiralTube(5.5, 0.5, 2.7, 0.055, 3.7, matBlued, 'hairspring');
stBalance.add(hairspring);
const stud = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.7, 0.5), matBlued);
stud.position.set(2.7, 3.85, 0);
reg('stud', stud);
stBalance.add(stud);

/* ---- balance cock ---- */
const cockGrp = new THREE.Group();
cockGrp.position.set(-26.3, 0, -13);
movement.add(cockGrp);
const cockBoss = new THREE.Mesh(new THREE.CylinderGeometry(2.7, 2.9, 0.85, 40), matGilded);
cockBoss.position.y = 4.45;
reg('balance_cock', cockBoss);
cockGrp.add(cockBoss);
const cockTail = new THREE.Mesh(new THREE.BoxGeometry(2.3, 0.85, 5.2), matGilded);
cockTail.position.set(0, 4.45, -4.4);
reg('balance_cock_tail', cockTail);
cockGrp.add(cockTail);
const cockFoot = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.4, 4.0, 24), matGilded);
cockFoot.position.set(0, 2.1, -6.6);
reg('balance_cock_foot', cockFoot);
cockGrp.add(cockFoot);
addJewel(7, cockGrp, 0, 4.95, 0);
addScrew(8, cockGrp, 0, 4.95, -6.6, 0.5);
explodable(cockGrp, -2, 19, -9);

/* ---- bridges ---- */
const trainBridgeGrp = new THREE.Group();
trainBridgeGrp.position.set(0, 2.9, 0);
movement.add(trainBridgeGrp);
reg('train_bridge', trainBridgeGrp as unknown as THREE.Mesh);
const tbMain = new THREE.Mesh(bridgeExtrude(capsuleShape(2.5, -20, 3.4), 0.9), matGilded);
reg('train_bridge_main', tbMain);
trainBridgeGrp.add(tbMain);
const tbArm = new THREE.Mesh(bridgeExtrude(capsuleShape(-20, -27.2, 1.8), 0.9), matGilded);
reg('train_bridge_arm', tbArm);
trainBridgeGrp.add(tbArm);
addJewel(1, trainBridgeGrp, 0, 1.0, 0);
addJewel(2, trainBridgeGrp, -9, 1.0, 0);
addJewel(3, trainBridgeGrp, -17.5, 1.0, 0);
addJewel(4, trainBridgeGrp, -26.3, 1.0, 0);
addScrew(1, trainBridgeGrp, 2.2, 1.0, 0, 0.3);
addScrew(2, trainBridgeGrp, -4.8, 1.0, 2.7, 1.1);
addScrew(3, trainBridgeGrp, -14.5, 1.0, 2.9, 2.0);
addScrew(4, trainBridgeGrp, -21.5, 1.0, -1.8, 0.8);
const engraving = new THREE.Mesh(
  new THREE.PlaneGeometry(11.5, 2.9),
  new THREE.MeshBasicMaterial({ map: textTex, transparent: true, depthWrite: false })
);
engraving.rotation.x = -Math.PI / 2;
engraving.position.set(-9, 1.02, 0);
engraving.name = 'bridge_engraving';
trainBridgeGrp.add(engraving);
explodable(trainBridgeGrp, 0, 17, 8);

const barrelBridgeGrp = new THREE.Group();
barrelBridgeGrp.position.set(8.4, 0, 0);
movement.add(barrelBridgeGrp);
const bbMesh = new THREE.Mesh(new THREE.CylinderGeometry(8.3, 8.5, 0.9, 64), matGilded);
bbMesh.position.y = 4.0;
reg('barrel_bridge', bbMesh);
barrelBridgeGrp.add(bbMesh);
addJewel(14, barrelBridgeGrp, 5.9, 4.55, 0);
addScrew(5, barrelBridgeGrp, -5.6, 4.55, 4.6, 1.4);
addScrew(6, barrelBridgeGrp, -4.6, 4.55, -5.6, 2.6);
addJewel(15, barrelBridgeGrp, 4.4, 5.35, -2.6);
explodable(barrelBridgeGrp, 15, 16, 2);

/* ---- crown, stem, setting lever ---- */
const crownGrp = new THREE.Group();
crownGrp.position.set(0, 0, 0);
movement.add(crownGrp);
const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 7.0, 16), matSteel);
stem.rotation.z = Math.PI / 2;
stem.position.set(16.5, 2.2, 0);
reg('stem', stem);
crownGrp.add(stem);
const crown = new THREE.Mesh(new THREE.CylinderGeometry(2.3, 2.3, 1.7, 28), matSteel);
crown.rotation.z = Math.PI / 2;
crown.position.set(21.0, 2.2, 0);
reg('crown', crown);
crownGrp.add(crown);
const crownCap = new THREE.Mesh(new THREE.SphereGeometry(2.0, 24, 16), matSteel);
crownCap.scale.set(0.35, 1, 1);
crownCap.position.set(21.9, 2.2, 0);
reg('crown_cap', crownCap);
crownGrp.add(crownCap);
const settingLever = new THREE.Mesh(new THREE.BoxGeometry(4.2, 0.25, 0.85), matSteelDark);
settingLever.position.set(11.5, 4.6, 4.8);
settingLever.rotation.y = -0.55;
reg('setting_lever', settingLever);
crownGrp.add(settingLever);
explodable(crownGrp, 15, 5, 3);

/* ---- plate screws ---- */
addScrew(7, plate, 0 - (-9), 0.85, 12 - (-5), 0.9);
addScrew(9, plate, 8.4 - (-9), 0.85, -10 - (-5), 2.2);
addScrew(10, plate, -24 - (-9), 0.85, 8 - (-5), 0.4);

/* ============================ explode stations ============================ */
explodable(stBarrel, 10, 4, 4);
explodable(stCenter, 0, 5, 10);
explodable(stThird, -4, 6, 9);
explodable(stFourth, -9, 7, 5);
explodable(stEscape, -12, 8, -2);
explodable(stPallet, -12, 9, -8);
explodable(stBalance, -13, 10, -13);

/* ============================ labels ============================ */
makeLabel('mainspring barrel', 8.4, 8.5, 0);
makeLabel('center wheel', 1.5, 7.5, 5.5);
makeLabel('third wheel', -9, 7.5, 5.5);
makeLabel('fourth wheel', -17.5, 7.8, 5.5);
makeLabel('escape wheel', -30.5, 5.5, 3.5);
makeLabel('pallet fork', -31.5, 4.5, -6.2);
makeLabel('balance wheel', -33, 6.5, -13);
makeLabel('hairspring', -22, 6.5, -13);
makeLabel('crown & stem', 21, 6.5, 0);
makeLabel('motion works', -3.5, 7.0, 2.5);
makeLabel('ratchet wheel & click', 13.5, 7.5, -4);

/* ============================ simulated clock ============================ */
const watch = {
  t: 0,
  paused: false,
  parts,
  reset(): void {
    this.t = 0;
  },
  step(dt: number): void {
    this.t += dt;
  },
  state(): {
    t: number; balance: number; pallet: number; escape: number; fourth: number;
    third: number; center: number; barrel: number; second: number; minute: number; hour: number;
  } {
    const t = this.t;
    const k = Math.floor(5 * t);
    const tau = k / 5;
    const fourth = 2 * Math.PI * tau / 60;
    const third = -fourth * (TRAIN.fourth.pinion / TRAIN.third.teeth);
    const center = 2 * Math.PI * tau / 3600;
    const barrel = -center * (TRAIN.center.pinion / TRAIN.barrel.teeth);
    return {
      t,
      balance: 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t),
      pallet: (k % 2 === 0 ? 1 : -1) * 0.2,
      escape: -k * 2 * Math.PI / 30,
      fourth, third, center, barrel,
      second: fourth,
      minute: center,
      hour: center / 12
    };
  },
  explode(f: number): void {
    const c = Math.max(0, Math.min(1, f));
    explodeTarget = c;
    explodeAmt = c;
    applyExplode(explodeAmt);
  }
};
(window as any).__watch = watch;

/* ============================ UI ============================ */
let explodeTarget = 0;
let explodeAmt = 0;

const btn = document.createElement('button');
btn.textContent = 'Explode / Assemble (E)';
btn.style.cssText = 'position:fixed;top:12px;left:12px;z-index:5;padding:8px 14px;background:#1b1e26;color:#e8ecf4;border:1px solid #444c60;border-radius:6px;font:13px Arial;cursor:pointer;';
document.body.appendChild(btn);
btn.addEventListener('click', () => { explodeTarget = explodeTarget > 0.5 ? 0 : 1; });

const hint = document.createElement('div');
hint.textContent = 'E: explode · P: pause · drag: orbit · scroll: zoom';
hint.style.cssText = 'position:fixed;top:52px;left:12px;z-index:5;color:#9aa3b5;font:12px Arial;';
document.body.appendChild(hint);

window.addEventListener('keydown', (e) => {
  if (e.key === 'e' || e.key === 'E') explodeTarget = explodeTarget > 0.5 ? 0 : 1;
  if (e.key === 'p' || e.key === 'P') watch.paused = !watch.paused;
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

/* ============================ exposes ============================ */
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

/* ============================ render loop ============================ */
const clock = new THREE.Clock();
let ready = false;

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.1);
  if (!watch.paused) watch.step(Math.min(dt, 1 / 30));

  if (explodeAmt !== explodeTarget) {
    const stepAmt = dt / 1.2;
    const diff = explodeTarget - explodeAmt;
    explodeAmt += Math.sign(diff) * Math.min(stepAmt, Math.abs(diff));
    applyExplode(explodeAmt);
  }

  const s = watch.state();
  spBarrel.rotation.y = s.barrel;
  spCenter.rotation.y = s.center;
  spThird.rotation.y = s.third;
  spFourth.rotation.y = s.fourth;
  spEscape.rotation.y = s.escape;
  spPallet.rotation.y = s.pallet;
  spBalance.rotation.y = s.balance;
  spHour.rotation.y = s.hour;
  spinMW.rotation.y = -s.center / 3;

  const breath = 1 + 0.06 * (s.balance / (1.2 * Math.PI));
  hairspring.scale.set(breath, 1, breath);

  controls.update();
  renderer.render(scene, camera);

  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
});
```