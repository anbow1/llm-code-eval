```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

/* =====================================================================
   ETA / Unitas 6497-1 style hand-wound movement, 1 unit = 1 mm.
   Plate lies in x-z, all wheel axes are vertical (y).
   ===================================================================== */

// ---------------- gear constants (module 0.1 mm) ----------------
const MOD = 0.1;
const T = {
  barrel: 72,
  center: 80, centerPinion: 12,
  third: 75, thirdPinion: 10,
  fourth: 80, fourthPinion: 10,
  escape: 15, escapePinion: 8,
};
const pitchR = (teeth: number): number => (MOD * teeth) / 2;

const deg = (d: number): number => (d * Math.PI) / 180;
const pol = (d: number, aDeg: number): THREE.Vector2 =>
  new THREE.Vector2(d * Math.cos(deg(aDeg)), d * Math.sin(deg(aDeg)));
const pv = (r: number, a: number): THREE.Vector2 =>
  new THREE.Vector2(r * Math.cos(a), r * Math.sin(a));

// ---------------- axis positions (x, z-as-y) ----------------
const centerPos  = new THREE.Vector2(0, 0);
const barrelPos  = pol(pitchR(T.barrel) + pitchR(T.centerPinion), 170);            // 4.2
const thirdPos   = centerPos.clone().add(pol(pitchR(T.center) + pitchR(T.thirdPinion), -60));   // 4.5
const fourthPos  = thirdPos.clone().add(pol(pitchR(T.third) + pitchR(T.fourthPinion), 0));      // 4.25
const escapePos  = fourthPos.clone().add(pol(pitchR(T.fourth) + pitchR(T.escapePinion), 60));   // 4.4
const palletPos  = escapePos.clone().add(pol(2.6, 120));
const balancePos = escapePos.clone().add(pol(8.5, 120));
const cockAnchor = balancePos.clone().add(pol(3.2, 30));
const PALLET_BASE = -deg(120);

// heights (y)
const Y = {
  barrel: -1.6, barrelBridge: -2.5, ratchet: 0.95,
  centerWheel: 1.2, thirdWheel: 1.9, fourthWheel: 2.6, escapeWheel: 3.3,
  pallet: 3.3, trainBridge: 3.9, seconds: 4.35,
  balance: 4.3, hairspring: 4.9, cock: 5.5,
  cannon: 4.5, minuteWheel: 4.5, hourWheel: 4.8,
  minuteHand: 6.1, hourHand: 5.85,
};

// ---------------- renderer / scene ----------------
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0a0a0d);

const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.1, 300);
camera.position.set(1.5, 17.5, 17.5);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0.5, 1.2, 1.5);
controls.enableDamping = true;
controls.maxDistance = 120;
controls.minDistance = 4;

// environment (reflections for the metals)
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

// ---------------- studio macro lighting ----------------
const key = new THREE.DirectionalLight(0xffffff, 2.4);
key.position.set(14, 26, 12);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -18; key.shadow.camera.right = 18;
key.shadow.camera.top = 18; key.shadow.camera.bottom = -18;
key.shadow.camera.near = 1; key.shadow.camera.far = 70;
key.shadow.bias = -0.0004;
scene.add(key);
const fill = new THREE.DirectionalLight(0xbfd4ff, 0.55);
fill.position.set(-16, 10, -8);
scene.add(fill);
const rim = new THREE.DirectionalLight(0xfff0dd, 1.5);
rim.position.set(-4, 8, -22);
scene.add(rim);
scene.add(new THREE.AmbientLight(0x404050, 0.35));

// ---------------- procedural textures ----------------
function makeStripesTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d')!;
  g.fillStyle = '#c9a04f'; g.fillRect(0, 0, 512, 512);
  const w = 86;
  for (let i = -1; i < 7; i++) {
    const x = i * w;
    const gr = g.createLinearGradient(x, 0, x + w, 0);
    gr.addColorStop(0, 'rgba(255,238,190,0.55)');
    gr.addColorStop(0.5, 'rgba(140,100,40,0.05)');
    gr.addColorStop(1, 'rgba(85,58,15,0.5)');
    g.fillStyle = gr; g.fillRect(x, 0, w, 512);
    g.strokeStyle = 'rgba(70,48,12,0.65)';
    g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 512); g.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  t.repeat.set(0.22, 0.22);
  return t;
}
function makePerlageTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d')!;
  g.fillStyle = '#c39c50'; g.fillRect(0, 0, 512, 512);
  for (let row = 0; row < 24; row++) {
    for (let col = 0; col < 24; col++) {
      const x = col * 22 + (row % 2) * 11, y = row * 22;
      const gr = g.createRadialGradient(x - 4, y - 4, 1, x, y, 17);
      gr.addColorStop(0, 'rgba(255,242,205,0.55)');
      gr.addColorStop(0.7, 'rgba(150,110,45,0.12)');
      gr.addColorStop(1, 'rgba(60,40,10,0.30)');
      g.fillStyle = gr;
      g.beginPath(); g.arc(x, y, 17, 0, Math.PI * 2); g.fill();
    }
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  t.repeat.set(0.5, 0.5);
  return t;
}
function makeTextTexture(text: string): THREE.CanvasTexture {
  const c = document.createElement('canvas'); c.width = 2048; c.height = 160;
  const g = c.getContext('2d')!;
  g.clearRect(0, 0, 2048, 160);
  g.font = '700 88px Georgia, "Times New Roman", serif';
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = 'rgba(40,28,8,0.95)';
  g.fillText(text, 1024, 84);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

const stripesTex = makeStripesTexture();
const perlageTex = makePerlageTexture();

// ---------------- materials ----------------
const matBrass = new THREE.MeshPhysicalMaterial({ color: 0xd8b25e, metalness: 0.9, roughness: 0.34, envMapIntensity: 1.2 });
const matStripes = new THREE.MeshPhysicalMaterial({ color: 0xdcb765, metalness: 0.88, roughness: 0.32, map: stripesTex, clearcoat: 0.5, clearcoatRoughness: 0.25, envMapIntensity: 1.25 });
const matPlate = new THREE.MeshPhysicalMaterial({ color: 0xcfa855, metalness: 0.88, roughness: 0.38, map: perlageTex, envMapIntensity: 1.1 });
const matSteel = new THREE.MeshPhysicalMaterial({ color: 0xd8dde2, metalness: 1.0, roughness: 0.22, envMapIntensity: 1.3 });
const matSteelDark = new THREE.MeshPhysicalMaterial({ color: 0x9aa1a8, metalness: 1.0, roughness: 0.3, envMapIntensity: 1.1 });
const matBlue = new THREE.MeshPhysicalMaterial({ color: 0x24418c, metalness: 0.95, roughness: 0.28, envMapIntensity: 1.2 });
const matGold = new THREE.MeshPhysicalMaterial({ color: 0xe0b95c, metalness: 1.0, roughness: 0.22, envMapIntensity: 1.3 });
const matRuby = new THREE.MeshPhysicalMaterial({ color: 0xcf1440, metalness: 0.0, roughness: 0.06, transmission: 0.55, thickness: 0.5, ior: 1.76, clearcoat: 1.0, clearcoatRoughness: 0.05, envMapIntensity: 1.4 });

// ---------------- geometry helpers ----------------
function gearGeometry(teeth: number, mod: number, thickness: number, hub: number, crossings: number): THREE.BufferGeometry {
  const r = (mod * teeth) / 2;
  const rTip = r + mod * 0.85;
  const rRoot = Math.max(r - mod * 1.05, hub + 0.15);
  const ap = (Math.PI * 2) / teeth;
  const pts: THREE.Vector2[] = [];
  for (let i = 0; i < teeth; i++) {
    const c = i * ap;
    pts.push(pv(rRoot, c - ap * 0.5), pv(rRoot, c - ap * 0.22),
             pv(rTip, c - ap * 0.10), pv(rTip, c + ap * 0.10),
             pv(rRoot, c + ap * 0.22));
  }
  const shape = new THREE.Shape();
  shape.setFromPoints(pts);
  const hole = new THREE.Path();
  hole.absarc(0, 0, hub, 0, Math.PI * 2, true);
  shape.holes.push(hole);
  if (crossings > 0) {
    const r1 = hub + 0.25, r2 = rRoot - 0.3;
    if (r2 > r1 + 0.2) {
      const step = (Math.PI * 2) / crossings, sw = 0.16;
      for (let i = 0; i < crossings; i++) {
        const a0 = i * step + sw, a1 = (i + 1) * step - sw;
        const p = new THREE.Path();
        p.absarc(0, 0, r2, a0, a1, false);
        p.absarc(0, 0, r1, a1, a0, true);
        p.closePath();
        shape.holes.push(p);
      }
    }
  }
  const geo = new THREE.ExtrudeGeometry(shape, { depth: thickness, bevelEnabled: false, curveSegments: 10 });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  return geo;
}

function convexHull(points: THREE.Vector2[]): THREE.Vector2[] {
  const p = points.slice().sort((a, b) => (a.x === b.x ? a.y - b.y : a.x - b.x));
  const cross = (o: THREE.Vector2, a: THREE.Vector2, b: THREE.Vector2): number =>
    (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
  const lower: THREE.Vector2[] = [];
  for (const q of p) {
    while (lower.length >= 2 && cross(lower[lower.length - 2], lower[lower.length - 1], q) <= 0) lower.pop();
    lower.push(q);
  }
  const upper: THREE.Vector2[] = [];
  for (let i = p.length - 1; i >= 0; i--) {
    const q = p[i];
    while (upper.length >= 2 && cross(upper[upper.length - 2], upper[upper.length - 1], q) <= 0) upper.pop();
    upper.push(q);
  }
  upper.pop(); lower.pop();
  return lower.concat(upper);
}

function bridgeMesh(name: string, pivots: THREE.Vector2[], radius: number, y: number,
                    thickness: number, mat: THREE.Material, holes: { p: THREE.Vector2; r: number }[]): THREE.Mesh {
  const pts: THREE.Vector2[] = [];
  for (const p of pivots) {
    for (let i = 0; i < 24; i++) {
      const a = (i / 24) * Math.PI * 2;
      pts.push(new THREE.Vector2(p.x + radius * Math.cos(a), -(p.y + radius * Math.sin(a))));
    }
  }
  const h = convexHull(pts);
  const shape = new THREE.Shape();
  shape.moveTo(h[0].x, h[0].y);
  for (let i = 1; i < h.length; i++) shape.lineTo(h[i].x, h[i].y);
  shape.closePath();
  for (const hs of holes) {
    const p = new THREE.Path();
    p.absarc(hs.p.x, -hs.p.y, hs.r, 0, Math.PI * 2, true);
    shape.holes.push(p);
  }
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.05, bevelSegments: 2, curveSegments: 12,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  const m = new THREE.Mesh(geo, mat);
  m.name = name;
  m.position.y = y;
  m.castShadow = true; m.receiveShadow = true;
  return m;
}

function verticalSpiralRibbon(r0: number, r1: number, turns: number, y0: number, y1: number, seg: number): THREE.BufferGeometry {
  const pos: number[] = [], idx: number[] = [];
  for (let i = 0; i <= seg; i++) {
    const t = i / seg, a = t * turns * Math.PI * 2, r = r0 + (r1 - r0) * t;
    const x = r * Math.cos(a), z = r * Math.sin(a);
    pos.push(x, y0, z, x, y1, z);
  }
  for (let i = 0; i < seg; i++) {
    const a = i * 2;
    idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}
function flatSpiralRibbon(r0: number, r1: number, turns: number, width: number, seg: number): THREE.BufferGeometry {
  const pos: number[] = [], idx: number[] = [];
  const w2 = width / 2;
  for (let i = 0; i <= seg; i++) {
    const t = i / seg, a = t * turns * Math.PI * 2, r = r0 + (r1 - r0) * t;
    pos.push((r - w2) * Math.cos(a), 0, (r - w2) * Math.sin(a),
             (r + w2) * Math.cos(a), 0, (r + w2) * Math.sin(a));
  }
  for (let i = 0; i < seg; i++) {
    const a = i * 2;
    idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

// ---------------- part registry / explode ----------------
const parts: THREE.Object3D[] = [];
const explodeParts: { obj: THREE.Object3D; base: THREE.Vector3; disp: THREE.Vector3 }[] = [];
const movementCenter = new THREE.Vector2(
  (centerPos.x + barrelPos.x + thirdPos.x + fourthPos.x + escapePos.x + palletPos.x + balancePos.x) / 7,
  (centerPos.y + barrelPos.y + thirdPos.y + fourthPos.y + escapePos.y + palletPos.y + balancePos.y) / 7,
);
function registerExplode(obj: THREE.Object3D): void {
  const base = obj.position.clone();
  const v = new THREE.Vector3(base.x - movementCenter.x, 0, base.y? 0 : base.z - movementCenter.y);
  if (v.lengthSq() < 1e-4) v.set(0.7, 0, 0.7);
  v.normalize().multiplyScalar(9);
  v.y = 1.2 + Math.max(0, base.y) * 0.55;
  explodeParts.push({ obj, base, disp: v });
}
let explodeCur = 0;
function applyExplode(f: number): void {
  for (const e of explodeParts) e.obj.position.copy(e.base).addScaledVector(e.disp, f);
}
function addPart(mesh: THREE.Mesh, x: number, y: number, z: number): THREE.Mesh {
  mesh.position.set(x, y, z);
  mesh.castShadow = true; mesh.receiveShadow = true;
  scene.add(mesh);
  parts.push(mesh);
  registerExplode(mesh);
  return mesh;
}
function axisGroup(name: string, x: number, z: number): THREE.Group {
  const g = new THREE.Group();
  g.name = name;
  g.position.set(x, 0, z);
  scene.add(g);
  registerExplode(g);
  return g;
}

// ---------------- main plate and bridges ----------------
const platePivots = [centerPos, barrelPos, thirdPos, fourthPos, escapePos, palletPos, balancePos, new THREE.Vector2(-9.5, 0.5)];
const plateHoles = platePivots.slice(0, 7).map((p) => ({ p, r: 0.22 }));
addPart(bridgeMesh('main_plate', platePivots, 2.1, 0, 1.0, matPlate, plateHoles), 0, 0, 0);

addPart(bridgeMesh('barrel_bridge', [barrelPos], 4.6, Y.barrelBridge, 0.5, matStripes, [{ p: barrelPos, r: 0.35 }]), 0, 0, 0);

const trainBridge = bridgeMesh('train_bridge', [thirdPos, fourthPos, escapePos, palletPos], 1.5, Y.trainBridge, 0.45, matStripes,
  [thirdPos, fourthPos, escapePos, palletPos].map((p) => ({ p, r: 0.4 })));
scene.add(trainBridge); parts.push(trainBridge); registerExplode(trainBridge);

const cock = bridgeMesh('balance_cock', [balancePos, cockAnchor], 1.7, Y.cock, 0.5, matStripes,
  [{ p: balancePos, r: 0.45 }, { p: cockAnchor, r: 0.3 }]);
scene.add(cock); parts.push(cock); registerExplode(cock);

// engraved text on the train bridge
{
  const theta = Math.atan2(escapePos.y - thirdPos.y, escapePos.x - thirdPos.x);
  const tex = makeTextTexture('UNITAS 6497  17 JEWELS  SWISS MADE');
  const mat = new THREE.MeshStandardMaterial({ map: tex, transparent: true, metalness: 0.4, roughness: 0.6, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(10.5, 0.9), mat);
  plane.name = 'bridge_engraving';
  plane.rotation.order = 'YXZ';
  plane.rotation.y = -theta;
  plane.rotation.x = -Math.PI / 2;
  plane.position.set((thirdPos.x + escapePos.x) / 2, Y.trainBridge + 0.29, (thirdPos.y + escapePos.y) / 2);
  scene.add(plane); parts.push(plane); registerExplode(plane);
}

// ---------------- barrel group (below the plate) ----------------
const barrelGroup = axisGroup('barrel_group', barrelPos.x, barrelPos.y);
{
  const pts = [new THREE.Vector2(0.3, -0.65), new THREE.Vector2(3.5, -0.65), new THREE.Vector2(3.5, 0.65), new THREE.Vector2(0.35, 0.65)];
  const drum = new THREE.Mesh(new THREE.LatheGeometry(pts, 48), new THREE.MeshPhysicalMaterial({ color: 0xd8b25e, metalness: 0.9, roughness: 0.35, side: THREE.DoubleSide, envMapIntensity: 1.2 }));
  drum.name = 'mainspring_barrel';
  drum.position.y = Y.barrel;
  drum.castShadow = true; drum.receiveShadow = true;
  barrelGroup.add(drum); parts.push(drum);

  const teeth = new THREE.Mesh(gearGeometry(T.barrel, MOD, 0.35, 3.35, 0), matBrass);
  teeth.name = 'barrel_teeth';
  teeth.position.y = Y.barrel;
  teeth.castShadow = true;
  barrelGroup.add(teeth); parts.push(teeth);

  const spring = new THREE.Mesh(verticalSpiralRibbon(0.8, 3.1, 7, Y.barrel - 0.45, Y.barrel + 0.45, 420), matSteelDark);
  spring.name = 'mainspring';
  barrelGroup.add(spring); parts.push(spring);

  const arbor = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 3.55, 16), matSteel);
  arbor.name = 'arbor';
  arbor.position.y = -0.725;
  arbor.castShadow = true;
  barrelGroup.add(arbor); parts.push(arbor);

  const ratchet = new THREE.Mesh(gearGeometry(48, MOD, 0.22, 0.3, 0), matSteel);
  ratchet.name = 'ratchet_wheel';
  ratchet.position.y = Y.ratchet;
  ratchet.castShadow = true;
  barrelGroup.add(ratchet); parts.push(ratchet);
}

// ---------------- going train ----------------
const centerGroup = axisGroup('center_group', centerPos.x, centerPos.y);
let centerWheelMesh!: THREE.Mesh;
{
  const pinion = new THREE.Mesh(gearGeometry(T.centerPinion, MOD, 0.6, 0.12, 0), matSteel);
  pinion.name = 'center_pinion';
  pinion.position.y = Y.barrel;
  pinion.castShadow = true;
  centerGroup.add(pinion); parts.push(pinion);

  const arbor = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 6.65, 12), matSteel);
  arbor.name = 'center_arbor';
  arbor.position.y = 1.425;
  centerGroup.add(arbor); parts.push(arbor);

  centerWheelMesh = new THREE.Mesh(gearGeometry(T.center, MOD, 0.12, 0.35, 4), matSteel);
  centerWheelMesh.name = 'center_wheel';
  centerWheelMesh.position.y = Y.centerWheel;
  centerWheelMesh.castShadow = true;
  centerGroup.add(centerWheelMesh); parts.push(centerWheelMesh);

  const cannon = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.7, 20), matSteel);
  cannon.name = 'cannon_pinion';
  cannon.position.y = Y.cannon;
  cannon.castShadow = true;
  centerGroup.add(cannon); parts.push(cannon);

  const minuteHand = new THREE.Mesh(new THREE.BoxGeometry(6.8, 0.08, 0.24), matBlue);
  minuteHand.name = 'minute_hand';
  minuteHand.position.set(2.2, Y.minuteHand, 0);
  minuteHand.castShadow = true;
  centerGroup.add(minuteHand); parts.push(minuteHand);
}
const centerWheelData = { teeth: T.center, pinion: T.centerPinion, radius: pitchR(T.center), pinionRadius: pitchR(T.centerPinion) };
centerWheelMesh.userData = { ...centerWheelData };
centerGroup.userData = { ...centerWheelData };

const thirdGroup = axisGroup('third_group', thirdPos.x, thirdPos.y);
let thirdWheelMesh!: THREE.Mesh;
{
  const pinion = new THREE.Mesh(gearGeometry(T.thirdPinion, MOD, 0.35, 0.1, 0), matSteel);
  pinion.name = 'third_pinion'; pinion.position.y = Y.centerWheel; pinion.castShadow = true;
  thirdGroup.add(pinion); parts.push(pinion);
  const arbor = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 3.6, 12), matSteel);
  arbor.name = 'third_arbor'; arbor.position.y = 2.35;
  thirdGroup.add(arbor); parts.push(arbor);
  thirdWheelMesh = new THREE.Mesh(gearGeometry(T.third, MOD, 0.12, 0.3, 4), matSteel);
  thirdWheelMesh.name = 'third_wheel'; thirdWheelMesh.position.y = Y.thirdWheel; thirdWheelMesh.castShadow = true;
  thirdGroup.add(thirdWheelMesh); parts.push(thirdWheelMesh);
}
const thirdWheelData = { teeth: T.third, pinion: T.thirdPinion, radius: pitchR(T.third), pinionRadius: pitchR(T.thirdPinion) };
thirdWheelMesh.userData = { ...thirdWheelData };
thirdGroup.userData = { ...thirdWheelData };

const fourthGroup = axisGroup('fourth_group', fourthPos.x, fourthPos.y);
let fourthWheelMesh!: THREE.Mesh;
{
  const pinion = new THREE.Mesh(gearGeometry(T.fourthPinion, MOD, 0.35, 0.1, 0), matSteel);
  pinion.name = 'fourth_pinion'; pinion.position.y = Y.thirdWheel; pinion.castShadow = true;
  fourthGroup.add(pinion); parts.push(pinion);
  const arbor = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 3.6, 12), matSteel);
  arbor.name = 'fourth_arbor'; arbor.position.y = 2.35;
  fourthGroup.add(arbor); parts.push(arbor);
  fourthWheelMesh = new THREE.Mesh(gearGeometry(T.fourth, MOD, 0.12, 0.3, 4), matSteel);
  fourthWheelMesh.name = 'fourth_wheel'; fourthWheelMesh.position.y = Y.fourthWheel; fourthWheelMesh.castShadow = true;
  fourthGroup.add(fourthWheelMesh); parts.push(fourthWheelMesh);
  const sec = new THREE.Mesh(new THREE.BoxGeometry(4.6, 0.06, 0.14), matBlue);
  sec.name = 'seconds_hand'; sec.position.set(1.6, Y.seconds, 0); sec.castShadow = true;
  fourthGroup.add(sec); parts.push(sec);
}
const fourthWheelData = { teeth: T.fourth, pinion: T.fourthPinion, radius: pitchR(T.fourth), pinionRadius: pitchR(T.fourthPinion) };
fourthWheelMesh.userData = { ...fourthWheelData };
fourthGroup.userData = { ...fourthWheelData };

const escapeGroup = axisGroup('escape_group', escapePos.x, escapePos.y);
let escapeWheelMesh!: THREE.Mesh;
{
  const pinion = new THREE.Mesh(gearGeometry(T.escapePinion, MOD, 0.4, 0.08, 0), matSteel);
  pinion.name = 'escape_pinion'; pinion.position.y = Y.fourthWheel; pinion.castShadow = true;
  escapeGroup.add(pinion); parts.push(pinion);
  const arbor = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 3.6, 10), matSteel);
  arbor.name = 'escape_arbor'; arbor.position.y = 2.35;
  escapeGroup.add(arbor); parts.push(arbor);
  escapeWheelMesh = new THREE.Mesh(gearGeometry(T.escape, MOD, 0.08, 0.08, 0), matSteel);
  escapeWheelMesh.name = 'escape_wheel'; escapeWheelMesh.position.y = Y.escapeWheel; escapeWheelMesh.castShadow = true;
  escapeGroup.add(escapeWheelMesh); parts.push(escapeWheelMesh);
}
const escapeWheelData = { teeth: T.escape, pinion: T.escapePinion, radius: pitchR(T.escape), pinionRadius: pitchR(T.escapePinion) };
escapeWheelMesh.userData = { ...escapeWheelData };
escapeGroup.userData = { ...escapeWheelData };

// ---------------- motion works ----------------
const hourGroup = axisGroup('hour_group', centerPos.x, centerPos.y);
{
  const hourWheel = new THREE.Mesh(gearGeometry(36, MOD, 0.14, 0.8, 0), matBrass);
  hourWheel.name = 'hour_wheel'; hourWheel.position.y = Y.hourWheel; hourWheel.castShadow = true;
  hourGroup.add(hourWheel); parts.push(hourWheel);
  const hourHand = new THREE.Mesh(new THREE.BoxGeometry(4.2, 0.08, 0.3), matBlue);
  hourHand.name = 'hour_hand'; hourHand.position.set(1.4, Y.hourHand, 0); hourHand.castShadow = true;
  hourGroup.add(hourHand); parts.push(hourHand);
}
const minuteGroup = axisGroup('minute_group', 1.7, 0.9);
{
  const mw = new THREE.Mesh(gearGeometry(20, MOD, 0.12, 0.15, 0), matBrass);
  mw.name = 'minute_wheel'; mw.position.y = Y.minuteWheel; mw.castShadow = true;
  minuteGroup.add(mw); parts.push(mw);
  const mp = new THREE.Mesh(gearGeometry(10, MOD, 0.5, 0.1, 0), matSteel);
  mp.name = 'minute_pinion'; mp.position.y = 4.05;
  minuteGroup.add(mp); parts.push(mp);
}

// ---------------- escapement: pallet fork ----------------
const palletGroup = axisGroup('pallet_group', palletPos.x, palletPos.y);
palletGroup.rotation.y = PALLET_BASE;
{
  const fork = new THREE.Mesh(new THREE.BoxGeometry(5.0, 0.16, 0.45), matSteel);
  fork.name = 'pallet_fork'; fork.position.set(1.9, Y.pallet, 0); fork.castShadow = true;
  palletGroup.add(fork); parts.push(fork);
  const staff = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 1.2, 10), matSteel);
  staff.name = 'pallet_staff'; staff.position.y = Y.pallet;
  palletGroup.add(staff); parts.push(staff);
  const stoneGeo = new THREE.BoxGeometry(0.55, 0.22, 0.3);
  const s1 = new THREE.Mesh(stoneGeo, matRuby);
  s1.name = 'pallet_stone_entry';
  s1.position.set(-0.5, Y.pallet, 0.75);
  s1.rotation.y = 0.5;
  palletGroup.add(s1); parts.push(s1);
  const s2 = new THREE.Mesh(stoneGeo, matRuby);
  s2.name = 'pallet_stone_exit';
  s2.position.set(-0.5, Y.pallet, -0.75);
  s2.rotation.y = -0.5;
  palletGroup.add(s2); parts.push(s2);
}

// ---------------- balance wheel, hairspring, stud ----------------
const balanceGroup = axisGroup('balance_group', balancePos.x, balancePos.y);
{
  const rimGeo = new THREE.TorusGeometry(3.3, 0.22, 14, 56);
  rimGeo.rotateX(Math.PI / 2);
  const rim = new THREE.Mesh(rimGeo, matBrass);
  rim.name = 'balance_wheel'; rim.position.y = Y.balance; rim.castShadow = true;
  balanceGroup.add(rim); parts.push(rim);

  const armGeo = new THREE.BoxGeometry(6.4, 0.14, 0.3);
  const arm1 = new THREE.Mesh(armGeo, matBrass);
  arm1.name = 'balance_arm_1'; arm1.position.y = Y.balance;
  balanceGroup.add(arm1); parts.push(arm1);
  const arm2 = new THREE.Mesh(armGeo, matBrass);
  arm2.name = 'balance_arm_2'; arm2.position.y = Y.balance; arm2.rotation.y = Math.PI / 2;
  balanceGroup.add(arm2); parts.push(arm2);

  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.35, 16), matSteel);
  hub.name = 'balance_hub'; hub.position.y = Y.balance;
  balanceGroup.add(hub); parts.push(hub);

  const staff = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 1.55, 10), matSteel);
  staff.name = 'balance_staff'; staff.position.y = 3.78;
  balanceGroup.add(staff); parts.push(staff);

  const roller = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.12, 16), matSteel);
  roller.name = 'roller_table'; roller.position.y = 3.45;
  balanceGroup.add(roller); parts.push(roller);
  const jewel = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.25, 10), matRuby);
  jewel.name = 'roller_jewel';
  jewel.position.set(0.7 * Math.cos(deg(-60)), 3.45, 0.7 * Math.sin(deg(-60)));
  balanceGroup.add(jewel); parts.push(jewel);

  const up = new THREE.Vector3(0, 1, 0);
  for (let i = 0; i < 4; i++) {
    const a = deg(45 + i * 90);
    const dir = new THREE.Vector3(Math.cos(a), 0, Math.sin(a));
    const screw = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.34, 12), matGold);
    screw.name = 'balance_screw_' + (i + 1);
    screw.position.set(3.3 * Math.cos(a), Y.balance, 3.3 * Math.sin(a));
    screw.quaternion.setFromUnitVectors(up, dir);
    screw.castShadow = true;
    balanceGroup.add(screw); parts.push(screw);
  }
}
const hairspring = new THREE.Mesh(flatSpiralRibbon(0.4, 2.5, 6, 0.09, 360),
  new THREE.MeshPhysicalMaterial({ color: 0x2a4bb0, metalness: 0.95, roughness: 0.25, side: THREE.DoubleSide, envMapIntensity: 1.3 }));
hairspring.name = 'hairspring';
addPart(hairspring, balancePos.x, Y.hairspring, balancePos.y);
{
  const collet = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 0.16, 14), matSteel);
  collet.name = 'hairspring_collet';
  addPart(collet, balancePos.x, Y.hairspring, balancePos.y);
}
{
  const stud = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.7, 12), matSteel);
  stud.name = 'stud';
  const sp = balancePos.clone().add(pol(2.5, 210));
  addPart(stud, sp.x, 5.15, sp.y);
}

// ---------------- winding parts ----------------
{
  const up = new THREE.Vector3(0, 1, 0);
  const xAxis = new THREE.Vector3(1, 0, 0);
  const crown = new THREE.Mesh(new THREE.CylinderGeometry(1.7, 1.7, 1.4, 24), matSteel);
  crown.name = 'crown';
  crown.position.set(-12.2, 0, 0.7);
  crown.quaternion.setFromUnitVectors(up, xAxis);
  crown.castShadow = true;
  addPart(crown, -12.2, 0, 0.7);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 4.5, 12), matSteel);
  stem.name = 'stem';
  stem.quaternion.setFromUnitVectors(up, xAxis);
  stem.castShadow = true;
  addPart(stem, -9.25, 0, 0.7);
  const lever = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.16, 0.5), matSteel);
  lever.name = 'setting_lever';
  lever.rotation.y = 0.5;
  addPart(lever, -7.0, 0.62, 1.9);
  const click = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.2, 0.5), matSteel);
  click.name = 'click';
  click.rotation.y = -0.8;
  addPart(click, -2.5, 0.95, 2.6);
}

// ---------------- 17 jewels + chatons ----------------
{
  const jewelGeo = new THREE.CylinderGeometry(0.32, 0.32, 0.14, 20);
  const spots: [number, number, number][] = [
    [centerPos.x, 0.62, centerPos.y],
    [thirdPos.x, 0.62, thirdPos.y],
    [fourthPos.x, 0.62, fourthPos.y],
    [escapePos.x, 0.62, escapePos.y],
    [barrelPos.x, 0.62, barrelPos.y],
    [1.7, 0.62, 0.9],
    [palletPos.x, 4.245, palletPos.y],
    [thirdPos.x, 4.245, thirdPos.y],
    [fourthPos.x, 4.245, fourthPos.y],
    [escapePos.x, 4.245, escapePos.y],
    [centerPos.x, 4.245, centerPos.y],
    [balancePos.x, 5.87, balancePos.y],
    [balancePos.x, 3.05, balancePos.y],
    [0, 4.92, 0],
    [barrelPos.x, -2.13, barrelPos.y],
    [-2.5, 0.62, 2.6],
    [-7.0, 0.62, 1.9],
  ];
  const chatonGeo = new THREE.TorusGeometry(0.45, 0.09, 10, 24);
  chatonGeo.rotateX(Math.PI / 2);
  spots.forEach((p, i) => {
    const j = new THREE.Mesh(jewelGeo, matRuby);
    j.name = 'jewel_' + (i + 1);
    addPart(j, p[0], p[1], p[2]);
    if (i < 6) {
      const ch = new THREE.Mesh(chatonGeo, matGold);
      ch.name = 'chaton_' + (i + 1);
      addPart(ch, p[0], p[1] - 0.02, p[2]);
    }
  });
}

// ---------------- blued screws ----------------
{
  const headGeo = new THREE.CylinderGeometry(0.42, 0.42, 0.22, 18);
  const slotGeo = new THREE.BoxGeometry(0.7, 0.05, 0.1);
  const spots: [number, number, number][] = [
    [1.4, 4.29, -3.4],
    [9.6, 4.29, 0.6],
    [6.6, 4.29, 3.0],
    [7.22, 5.91, 8.87],
    [-6.5, -2.09, 2.5],
    [-1.8, -2.09, -1.8],
    [-9.5, 0.66, 0.5],
    [2.25, 0.66, -5.4],
  ];
  spots.forEach((p, i) => {
    const head = new THREE.Mesh(headGeo, matBlue);
    head.name = 'screw_' + (i + 1);
    head.castShadow = true;
    const slot = new THREE.Mesh(slotGeo, matBlue);
    slot.name = 'screw_slot_' + (i + 1);
    slot.position.y = 0.11;
    head.add(slot);
    addPart(head, p[0], p[1], p[2]);
    parts.push(slot);
  });
}

// ---------------- labels ----------------
function makeLabel(text: string): THREE.Sprite {
  const c = document.createElement('canvas'); c.width = 512; c.height = 128;
  const g = c.getContext('2d')!;
  g.clearRect(0, 0, 512, 128);
  g.font = 'bold 54px sans-serif';
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.shadowColor = 'rgba(0,0,0,0.9)'; g.shadowBlur = 10;
  g.fillStyle = '#ffffff';
  g.fillText(text, 256, 64);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: false }));
  sp.scale.set(4.6, 1.15, 1);
  return sp;
}
const labelSpots: [string, number, number, number][] = [
  ['main_plate', -9, 1.8, 3.2],
  ['mainspring_barrel', -6.6, 2.0, 2.6],
  ['ratchet_wheel', -4.14, 2.2, 0.73],
  ['center_wheel', 0, 2.7, 0],
  ['third_wheel', 2.25, 3.0, -3.9],
  ['fourth_wheel', 6.5, 3.0, -3.9],
  ['escape_wheel', 8.7, 4.8, -0.09],
  ['pallet_fork', 7.4, 4.9, 2.17],
  ['balance_wheel', 4.45, 5.2, 7.27],
  ['hairspring', 2.3, 5.7, 6.0],
  ['balance_cock', 7.2, 6.6, 8.9],
  ['cannon_pinion', 0, 5.5, 0],
  ['minute_wheel', 1.7, 5.3, 0.9],
  ['crown', -12.2, 2.2, 0.7],
  ['train_bridge', 5.5, 5.0, -2.0],
];
for (const [text, x, y, z] of labelSpots) {
  const sp = makeLabel(text);
  sp.position.set(x, y, z);
  scene.add(sp);
}

// ---------------- simulated clock (window.__watch) ----------------
interface WatchState {
  t: number; balance: number; pallet: number; escape: number;
  fourth: number; third: number; center: number; barrel: number;
  second: number; minute: number; hour: number;
}
let explodeTarget = 0;
const watch = {
  t: 0,
  paused: false,
  parts,
  reset(): void { this.t = 0; },
  step(dt: number): void { this.t += dt; },
  state(): WatchState {
    const t = this.t;
    const k = Math.floor(5 * t);
    const tau = k / 5;
    const fourth = (2 * Math.PI * tau) / 60;
    const third = -fourth * T.fourthPinion / T.third;
    const center = (2 * Math.PI * tau) / 3600;
    const barrel = -center * T.centerPinion / T.barrel;
    const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
    const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
    const escape = -k * (2 * Math.PI) / 30;
    const minute = center;
    return { t, balance, pallet, escape, fourth, third, center, barrel, second: fourth, minute, hour: minute / 12 };
  },
  explode(f: number): void {
    explodeCur = Math.min(1, Math.max(0, f));
    explodeTarget = explodeCur;
    applyExplode(explodeCur);
  },
};
(window as any).__watch = watch;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

// ---------------- UI ----------------
const btn = document.createElement('button');
btn.textContent = 'Explode / Assemble (E)';
btn.style.position = 'fixed';
btn.style.left = '12px';
btn.style.bottom = '12px';
btn.style.padding = '8px 14px';
btn.style.background = 'rgba(20,20,26,0.8)';
btn.style.color = '#fff';
btn.style.border = '1px solid #555';
btn.style.borderRadius = '6px';
btn.style.cursor = 'pointer';
document.body.appendChild(btn);
btn.addEventListener('click', () => { explodeTarget = explodeTarget > 0.5 ? 0 : 1; });
window.addEventListener('keydown', (e: KeyboardEvent) => {
  if (e.key === 'e' || e.key === 'E') explodeTarget = explodeTarget > 0.5 ? 0 : 1;
  if (e.key === 'p' || e.key === 'P') watch.paused = !watch.paused;
});
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// ---------------- render loop ----------------
const clock = new THREE.Clock();
let ready = false;
renderer.setAnimationLoop(() => {
  const dt = clock.getDelta();
  if (!watch.paused) watch.step(Math.min(dt, 1 / 30));

  if (explodeCur !== explodeTarget) {
    const dir = Math.sign(explodeTarget - explodeCur);
    explodeCur += dir * dt * 1.5;
    if ((dir > 0 && explodeCur > explodeTarget) || (dir < 0 && explodeCur < explodeTarget)) explodeCur = explodeTarget;
    applyExplode(explodeCur);
  }

  const s = watch.state();
  barrelGroup.rotation.y = s.barrel;
  centerGroup.rotation.y = s.center;
  hourGroup.rotation.y = s.hour;
  minuteGroup.rotation.y = -s.center * 6;
  thirdGroup.rotation.y = s.third;
  fourthGroup.rotation.y = s.fourth;
  escapeGroup.rotation.y = s.escape;
  palletGroup.rotation.y = PALLET_BASE + s.pallet;
  balanceGroup.rotation.y = s.balance;
  hairspring.rotation.y = s.balance * 0.12;
  const breathe = 1 + 0.05 * Math.sin(2 * Math.PI * 2.5 * s.t);
  hairspring.scale.set(breathe, 1, breathe);

  controls.update();
  renderer.render(scene, camera);

  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
});
```