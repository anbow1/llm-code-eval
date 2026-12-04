```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

interface WatchState {
  t: number;
  balance: number;
  pallet: number;
  escape: number;
  fourth: number;
  third: number;
  center: number;
  barrel: number;
  second: number;
  minute: number;
  hour: number;
}

interface PartOpts {
  cast?: boolean;
  receive?: boolean;
  phase?: number;
}

let simTime = 0;
const parts: THREE.Object3D[] = [];
const refs: Record<string, THREE.Mesh> = {};

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.outputColorSpace = (THREE as any).SRGBColorSpace || 'srgb';
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#050507';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050507);

const camera = new THREE.PerspectiveCamera(34, window.innerWidth / window.innerHeight, 0.1, 800);
camera.position.set(34, 40, -30);

let controls: OrbitControls | null = null;

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
pmrem.dispose();

// ---------- procedural textures ----------

function makeCanvas(w: number, h: number): HTMLCanvasElement {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return c;
}

function makeTexture(canvas: HTMLCanvasElement, srgb = false): THREE.CanvasTexture {
  const t = new THREE.CanvasTexture(canvas);
  t.wrapS = THREE.RepeatWrapping;
  t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8;
  if (srgb) t.colorSpace = (THREE as any).SRGBColorSpace || 'srgb';
  return t;
}

function makeGenevaTexture(): THREE.CanvasTexture {
  const c = makeCanvas(1024, 1024);
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = '#a7a7a7';
  ctx.fillRect(0, 0, 1024, 1024);

  for (let i = 0; i < 20; i++) {
    const x = i * 54;
    const g = ctx.createLinearGradient(x, 0, x + 54, 0);
    g.addColorStop(0.0, '#5f5f5f');
    g.addColorStop(0.35, '#e6e6e6');
    g.addColorStop(0.55, '#f8f8f8');
    g.addColorStop(1.0, '#696969');
    ctx.fillStyle = g;
    ctx.fillRect(x, 0, 54, 1024);

    ctx.strokeStyle = 'rgba(35,35,35,0.16)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(x + 27, 0);
    ctx.lineTo(x + 27, 1024);
    ctx.stroke();
  }

  ctx.globalAlpha = 0.12;
  for (let i = 0; i < 2200; i++) {
    const x = (i * 97) % 1024;
    const y = (i * 211) % 1024;
    const l = 4 + (i % 11);
    ctx.fillStyle = i % 3 === 0 ? '#fff' : '#000';
    ctx.fillRect(x, y, l, 1);
  }
  ctx.globalAlpha = 1;
  return makeTexture(c, true);
}

function makePerlageTexture(): THREE.CanvasTexture {
  const c = makeCanvas(1024, 1024);
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = '#8d8f93';
  ctx.fillRect(0, 0, 1024, 1024);

  ctx.globalAlpha = 0.28;
  for (let y = -40; y < 1080; y += 64) {
    for (let x = -40; x < 1080; x += 64) {
      ctx.beginPath();
      ctx.arc(x + ((Math.floor(y / 64) % 2) * 32), y, 40, 0, Math.PI * 2);
      ctx.strokeStyle = '#3f3f44';
      ctx.lineWidth = 2.2;
      ctx.stroke();
    }
  }

  ctx.globalAlpha = 0.07;
  for (let i = 0; i < 3000; i++) {
    const x = (i * 167) % 1024;
    const y = (i * 239) % 1024;
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(x, y, 2, 1);
  }
  ctx.globalAlpha = 1;
  return makeTexture(c, true);
}

function makeTextTexture(text: string): THREE.CanvasTexture {
  const c = makeCanvas(2048, 256);
  const ctx = c.getContext('2d')!;
  ctx.clearRect(0, 0, 2048, 256);
  ctx.font = 'bold 76px Arial, Helvetica, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';

  ctx.fillStyle = 'rgba(18,18,18,0.90)';
  ctx.fillText(text, 1024, 138);

  ctx.fillStyle = 'rgba(255,255,255,0.16)';
  ctx.fillText(text, 1024, 133);
  return makeTexture(c, true);
}

const stripeMap = makeGenevaTexture();
stripeMap.repeat.set(0.09, 0.09);

const perlageMap = makePerlageTexture();
perlageMap.repeat.set(6, 6);

// ---------- materials ----------

const brass = new THREE.MeshPhysicalMaterial({
  color: 0xd6bb6e,
  metalness: 1.0,
  roughness: 0.22,
  clearcoat: 0.25,
  clearcoatRoughness: 0.18,
  envMapIntensity: 1.25
});

const polishedBrass = new THREE.MeshPhysicalMaterial({
  color: 0xe2c983,
  metalness: 1.0,
  roughness: 0.11,
  clearcoat: 0.35,
  clearcoatRoughness: 0.10,
  envMapIntensity: 1.4
});

const steel = new THREE.MeshPhysicalMaterial({
  color: 0xd9dde3,
  metalness: 1.0,
  roughness: 0.16,
  clearcoat: 0.25,
  clearcoatRoughness: 0.12,
  envMapIntensity: 1.35
});

const polishedSteel = new THREE.MeshPhysicalMaterial({
  color: 0xeef2f7,
  metalness: 1.0,
  roughness: 0.06,
  clearcoat: 0.45,
  clearcoatRoughness: 0.06,
  envMapIntensity: 1.55
});

const bluedSteel = new THREE.MeshPhysicalMaterial({
  color: 0x243b88,
  metalness: 0.85,
  roughness: 0.18,
  clearcoat: 0.45,
  clearcoatRoughness: 0.10,
  envMapIntensity: 1.2
});

const gold = new THREE.MeshPhysicalMaterial({
  color: 0xf0c56d,
  metalness: 1.0,
  roughness: 0.19,
  clearcoat: 0.22,
  envMapIntensity: 1.35
});

const bridgeMaterial = new THREE.MeshPhysicalMaterial({
  color: 0xc8ccd4,
  metalness: 1.0,
  roughness: 0.29,
  map: stripeMap,
  bumpMap: stripeMap,
  bumpScale: 0.006,
  clearcoat: 0.18,
  clearcoatRoughness: 0.22,
  envMapIntensity: 1.15
});

const cockMaterial = new THREE.MeshPhysicalMaterial({
  color: 0xd8b878,
  metalness: 1.0,
  roughness: 0.23,
  map: stripeMap,
  bumpMap: stripeMap,
  bumpScale: 0.005,
  clearcoat: 0.25,
  clearcoatRoughness: 0.16,
  envMapIntensity: 1.25
});

const plateMaterial = new THREE.MeshPhysicalMaterial({
  color: 0xbfc4cc,
  metalness: 1.0,
  roughness: 0.40,
  map: perlageMap,
  bumpMap: perlageMap,
  bumpScale: 0.009,
  clearcoat: 0.10,
  clearcoatRoughness: 0.35,
  envMapIntensity: 1.05
});

const jewelMaterial = new THREE.MeshPhysicalMaterial({
  color: 0x9d0018,
  metalness: 0.0,
  roughness: 0.05,
  clearcoat: 1.0,
  clearcoatRoughness: 0.03,
  transmission: 0.55,
  thickness: 0.45,
  ior: 1.76,
  transparent: true,
  opacity: 0.96,
  envMapIntensity: 1.4
});

const engravingMaterial = new THREE.MeshBasicMaterial({
  map: makeTextTexture('UNITAS 6497 17 JEWELS SWISS MADE'),
  transparent: true,
  opacity: 0.82,
  color: 0x101010,
  depthWrite: false,
  side: THREE.FrontSide
});

// ---------- helpers ----------

function layFlat(geo: THREE.BufferGeometry): void {
  geo.rotateX(-Math.PI / 2);
}

function nonIndexed(g: THREE.BufferGeometry): THREE.BufferGeometry {
  return g.index ? g.toNonIndexed() : g;
}

function mergeGeos(geos: THREE.BufferGeometry[]): THREE.BufferGeometry {
  const arr = geos.map(nonIndexed);
  let total = 0;
  for (const g of arr) total += g.attributes.position.count;

  const pos = new Float32Array(total * 3);
  const nor = new Float32Array(total * 3);
  const uv = new Float32Array(total * 2);

  let offset = 0;
  for (const g of arr) {
    const pc = g.getAttribute('position') as THREE.BufferAttribute;
    const nc = g.getAttribute('normal') as THREE.BufferAttribute | null;
    const uc = g.getAttribute('uv') as THREE.BufferAttribute | null;
    const count = pc.count;

    const pArr = pc.array as Float32Array;
    pos.set(pArr.subarray(0, count * 3), offset * 3);

    if (nc) {
      const nArr = nc.array as Float32Array;
      nor.set(nArr.subarray(0, count * 3), offset * 3);
    }
    if (uc) {
      const uArr = uc.array as Float32Array;
      uv.set(uArr.subarray(0, count * 2), offset * 2);
    }
    offset += count;
  }

  const out = new THREE.BufferGeometry();
  out.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  out.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  out.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  out.computeBoundingSphere();
  return out;
}

function addPart(
  name: string,
  geometry: THREE.BufferGeometry,
  material: THREE.Material,
  position: THREE.Vector3,
  opts: PartOpts = {}
): THREE.Mesh {
  const mesh = new THREE.Mesh(geometry, material);
  mesh.name = name;
  mesh.position.copy(position);
  mesh.castShadow = opts.cast !== undefined ? opts.cast : true;
  mesh.receiveShadow = opts.receive !== undefined ? opts.receive : true;
  mesh.userData.phase = opts.phase !== undefined ? opts.phase : 0;
  scene.add(mesh);
  parts.push(mesh);
  refs[name] = mesh;
  return mesh;
}

function setWheelUserData(mesh: THREE.Mesh, teeth: number, pinion: number, radius: number, pinionRadius: number): void {
  mesh.userData.teeth = teeth;
  mesh.userData.pinion = pinion;
  mesh.userData.radius = radius;
  mesh.userData.pinionRadius = pinionRadius;
}

function contactAngle(a: THREE.Vector3, b: THREE.Vector3): number {
  return Math.atan2(b.z - a.z, b.x - a.x);
}

function driverPhase(a: THREE.Vector3, b: THREE.Vector3): number {
  return -contactAngle(a, b);
}

function drivenPhase(a: THREE.Vector3, b: THREE.Vector3, teeth: number): number {
  return -(contactAngle(a, b) + Math.PI) - Math.PI / teeth;
}

function roundedRectShape(w: number, h: number, r: number): THREE.Shape {
  const s = new THREE.Shape();
  s.moveTo(-w / 2 + r, -h / 2);
  s.lineTo(w / 2 - r, -h / 2);
  s.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r);
  s.lineTo(w / 2, h / 2 - r);
  s.quadraticCurveTo(w / 2, h / 2, w / 2 - r, h / 2);
  s.lineTo(-w / 2 + r, h / 2);
  s.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - r);
  s.lineTo(-w / 2, -h / 2 + r);
  s.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2);
  return s;
}

function addCircleHole(shape: THREE.Shape, x: number, y: number, r: number): void {
  const p = new THREE.Path();
  p.absarc(x, y, r, 0, Math.PI * 2, true);
  shape.holes.push(p);
}

function createGearShape(
  teeth: number,
  pitchR: number,
  module: number,
  tipFrac: number,
  rootFrac: number
): THREE.Shape {
  const shape = new THREE.Shape();
  const tipR = pitchR + module * 0.48;
  const rootR = pitchR - module * 0.62;
  const pitch = (Math.PI * 2) / teeth;

  const rootHalf = pitch * THREE.MathUtils.clamp(rootFrac, 0.12, 0.44);
  const tipHalf = pitch * THREE.MathUtils.clamp(Math.min(tipFrac, rootHalf / pitch - 0.02), 0.04, 0.40);

  for (let i = 0; i < teeth; i++) {
    const a = i * pitch;

    const x0 = Math.cos(a - rootHalf) * rootR;
    const y0 = Math.sin(a - rootHalf) * rootR;

    if (i === 0) shape.moveTo(x0, y0);
    else shape.lineTo(x0, y0);

    shape.lineTo(Math.cos(a - tipHalf) * tipR, Math.sin(a - tipHalf) * tipR);
    shape.lineTo(Math.cos(a + tipHalf) * tipR, Math.sin(a + tipHalf) * tipR);
    shape.lineTo(Math.cos(a + rootHalf) * rootR, Math.sin(a + rootHalf) * rootR);
  }
  shape.closePath();
  return shape;
}

function createGearGeometry(
  teeth: number,
  pitchR: number,
  module: number,
  thickness: number,
  tipFrac: number,
  rootFrac: number,
  centralHole = 0,
  hubR = 1.2,
  holes = 0
): THREE.ExtrudeGeometry {
  const shape = createGearShape(teeth, pitchR, module, tipFrac, rootFrac);
  const rootR = pitchR - module * 0.62;

  if (centralHole > 0) addCircleHole(shape, 0, 0, centralHole);

  const inner = Math.max(centralHole, hubR);
  if (holes > 0 && rootR - inner > 1.25) {
    const midR = (rootR + inner) * 0.5;
    const r = (rootR - inner) * 0.33;
    for (let i = 0; i < holes; i++) {
      const a = (i / holes) * Math.PI * 2 + Math.PI / holes;
      addCircleHole(shape, Math.cos(a) * midR, Math.sin(a) * midR, r);
    }
  }

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: false,
    steps: 1,
    curveSegments: Math.max(3, Math.floor(teeth / 3))
  });
  geo.translate(0, 0, -thickness / 2);
  layFlat(geo);
  return geo;
}

function createTrainWheelGeometry(teeth: number, pitchR: number, module: number, thickness: number): THREE.ExtrudeGeometry {
  const hubR = Math.max(1.15, pitchR * 0.12);
  const holes = pitchR > 4.0 ? 4 : 0;
  return createGearGeometry(teeth, pitchR, module, thickness, 0.24, 0.36, 0, hubR, holes);
}

function createPinionGeometry(teeth: number, pitchR: number, module: number, thickness: number): THREE.ExtrudeGeometry {
  return createGearGeometry(teeth, pitchR, module, thickness, 0.10, 0.45, 0, 0.0, 0);
}

function createSpiralGeometry(innerR: number, outerR: number, turns: number, width: number, points: number): THREE.ShapeGeometry {
  const shape = new THREE.Shape();

  for (let i = 0; i <= points; i++) {
    const t = i / points;
    const angle = t * turns * Math.PI * 2;
    const r = innerR + (outerR - innerR) * t + width * 0.5;
    const x = Math.cos(angle) * r;
    const y = Math.sin(angle) * r;
    if (i === 0) shape.moveTo(x, y);
    else shape.lineTo(x, y);
  }

  for (let i = points; i >= 0; i--) {
    const t = i / points;
    const angle = t * turns * Math.PI * 2;
    const r = innerR + (outerR - innerR) * t - width * 0.5;
    shape.lineTo(Math.cos(angle) * r, Math.sin(angle) * r);
  }
  shape.closePath();

  const geo = new THREE.ShapeGeometry(shape, 1);
  layFlat(geo);
  return geo;
}

function createHandGeometry(length: number, width: number, tail: number): THREE.ExtrudeGeometry {
  const s = new THREE.Shape();
  s.moveTo(-tail, -width * 0.28);
  s.lineTo(-tail, width * 0.28);
  s.lineTo(0, width * 0.85);
  s.lineTo(length, width * 0.08);
  s.lineTo(length, -width * 0.08);
  s.lineTo(0, -width * 0.85);
  s.closePath();

  const geo = new THREE.ExtrudeGeometry(s, { depth: 0.08, bevelEnabled: false, curveSegments: 2 });
  geo.translate(0, 0, -0.04);
  layFlat(geo);
  return geo;
}

function createForkGeometry(): THREE.BufferGeometry {
  const geos: THREE.BufferGeometry[] = [];

  const hub = new THREE.CylinderGeometry(0.48, 0.48, 0.58, 20);
  geos.push(hub);

  const tail = new THREE.BoxGeometry(3.6, 0.34, 0.75);
  tail.translate(-2.15, 0, 0);
  geos.push(tail);

  const armL = new THREE.BoxGeometry(3.25, 0.34, 0.56);
  armL.translate(1.95, 0, 0.76);
  geos.push(armL);

  const armR = new THREE.BoxGeometry(3.25, 0.34, 0.56);
  armR.translate(1.95, 0, -0.76);
  geos.push(armR);

  const stoneL = new THREE.BoxGeometry(0.55, 0.36, 0.95);
  stoneL.translate(3.45, 0, 1.15);
  geos.push(stoneL);

  const stoneR = new THREE.BoxGeometry(0.55, 0.36, 0.95);
  stoneR.translate(3.45, 0, -1.15);
  geos.push(stoneR);

  return mergeGeos(geos);
}

function createClickGeometry(): THREE.BufferGeometry {
  const geos: THREE.BufferGeometry[] = [];
  const arm = new THREE.BoxGeometry(2.15, 0.22, 0.38);
  arm.translate(1.0, 0, 0);
  geos.push(arm);
  const pivot = new THREE.CylinderGeometry(0.25, 0.25, 0.34, 14);
  geos.push(pivot);
  return mergeGeos(geos);
}

function createSettingLeverGeometry(): THREE.BufferGeometry {
  const geos: THREE.BufferGeometry[] = [];
  const arm = new THREE.BoxGeometry(7.2, 0.24, 0.95);
  arm.translate(3.3, 0, 0);
  geos.push(arm);
  const pivot = new THREE.CylinderGeometry(0.36, 0.36, 0.42, 16);
  geos.push(pivot);
  return mergeGeos(geos);
}

function createScrewGeometry(
  headR: number,
  headH: number,
  slotW: number,
  slotL: number,
  stemR: number,
  stemH: number
): THREE.BufferGeometry {
  const headShape = new THREE.Shape();
  headShape.absarc(0, 0, headR, 0, Math.PI * 2, false);

  const hole = new THREE.Path();
  hole.moveTo(-slotL / 2, -slotW / 2);
  hole.lineTo(slotL / 2, -slotW / 2);
  hole.lineTo(slotL / 2, slotW / 2);
  hole.lineTo(-slotL / 2, slotW / 2);
  hole.closePath();
  headShape.holes.push(hole);

  const head = new THREE.ExtrudeGeometry(headShape, { depth: headH, bevelEnabled: false });
  head.translate(0, 0, -headH / 2);
  layFlat(head);

  const stem = new THREE.CylinderGeometry(stemR, stemR, stemH, 12);
  stem.translate(0, -headH / 2 - stemH / 2, 0);

  return mergeGeos([head, stem]);
}

function createBridgeGeometry(
  cx: number,
  cz: number,
  w: number,
  h: number,
  holes: { x: number; z: number; r: number }[],
  thickness: number
): THREE.ExtrudeGeometry {
  const shape = roundedRectShape(w, h, Math.min(w, h) * 0.17);

  for (const hole of holes) {
    addCircleHole(shape, hole.x - cx, -(hole.z - cz), hole.r);
  }

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelThickness: 0.08,
    bevelSize: 0.055,
    bevelSegments: 2,
    steps: 1,
    curveSegments: 10
  });
  geo.translate(0, 0, -thickness / 2);
  layFlat(geo);
  return geo;
}

function createCrownGeometry(): THREE.BufferGeometry {
  const geo = createGearGeometry(36, 2.45, 0.12, 1.45, 0.18, 0.30, 0.42, 0, 0);
  geo.rotateZ(Math.PI / 2);
  return geo;
}

// ---------- train geometry / layout ----------

const moduleTrain = 0.25;

const train = {
  barrel: { teeth: 72, pinion: 0, radius: (moduleTrain * 72) / 2, pinionRadius: 0 },
  center: { teeth: 80, pinion: 12, radius: (moduleTrain * 80) / 2, pinionRadius: (moduleTrain * 12) / 2 },
  third: { teeth: 75, pinion: 10, radius: (moduleTrain * 75) / 2, pinionRadius: (moduleTrain * 10) / 2 },
  fourth: { teeth: 80, pinion: 10, radius: (moduleTrain * 80) / 2, pinionRadius: (moduleTrain * 10) / 2 },
  escape: { teeth: 15, pinion: 8, radius: (moduleTrain * 15) / 2, pinionRadius: (moduleTrain * 8) / 2 }
};

function offsetByAngle(base: THREE.Vector3, angle: number, dist: number, y = 0): THREE.Vector3 {
  return new THREE.Vector3(base.x + Math.cos(angle) * dist, y, base.z + Math.sin(angle) * dist);
}

const centerPos = new THREE.Vector3(0, 0, 0);
const barrelPos = new THREE.Vector3(-(train.barrel.radius + train.center.pinionRadius), 0, 0);

const c2tAngle = Math.PI * 0.25;
const t2fAngle = 0.0;
const f2eAngle = -Math.PI * 0.45;

const thirdPos = offsetByAngle(centerPos, c2tAngle, train.center.radius + train.third.pinionRadius);
const fourthPos = offsetByAngle(thirdPos, t2fAngle, train.third.radius + train.fourth.pinionRadius);
const escapePos = offsetByAngle(fourthPos, f2eAngle, train.fourth.radius + train.escape.pinionRadius);

const palletPos = new THREE.Vector3(escapePos.x, 0, escapePos.z - 4.65);
const balancePos = new THREE.Vector3(palletPos.x, 0, palletPos.z - 5.65);

// motion works: 12:1, concentric hour wheel
const motionD = 2.1;
const motionModule1 = (2 * motionD) / 35; // cannon 10 + minute wheel 25
const motionModule2 = (2 * motionD) / 29; // minute pinion 5 + hour wheel 24

const cannonTeeth = 10;
const minuteWheelTeeth = 25;
const minutePinionTeeth = 5;
const hourWheelTeeth = 24;

const cannonRadius = motionModule1 * cannonTeeth / 2;
const minuteWheelRadius = motionD - cannonRadius;
const minutePinionRadius = motionModule2 * minutePinionTeeth / 2;
const hourWheelRadius = motionD - minutePinionRadius;

const minuteAxisAngle = Math.PI * 5 / 6;
const minuteWheelPos = offsetByAngle(centerPos, minuteAxisAngle, motionD, 1.6);
const cannonPos = new THREE.Vector3(centerPos.x, 1.6, centerPos.z);
const hourWheelPos = new THREE.Vector3(centerPos.x, 1.6, centerPos.z);
const settingPivot = new THREE.Vector3(barrelPos.x + 1.6, -0.05, -3.1);

const movementCenter = new THREE.Vector3(4, 0, -1.2);

// ---------- lights ----------

const ambient = new THREE.AmbientLight(0x1f2228, 0.85);
scene.add(ambient);

const key = new THREE.DirectionalLight(0xffffff, 3.0);
key.position.set(18, 48, 16);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.near = 1;
key.shadow.camera.far = 130;
key.shadow.camera.left = -42;
key.shadow.camera.right = 42;
key.shadow.camera.top = 36;
key.shadow.camera.bottom = -30;
key.shadow.bias = -0.00035;
key.shadow.normalBias = 0.015;
scene.add(key);

const fill = new THREE.DirectionalLight(0xdbe8ff, 0.55);
fill.position.set(-24, 20, -14);
scene.add(fill);

const rim = new THREE.SpotLight(0xfff1dc, 3.4, 120, Math.PI / 5.0, 0.45, 0.0);
rim.position.set(-16, 18, -44);
rim.target.position.set(5, 0, -1);
scene.add(rim);
scene.add(rim.target);

// ---------- plates / bridges ----------

const mainPlateGeo = new THREE.CylinderGeometry(23, 23.2, 0.85, 112);
mainPlateGeo.translate(0, -0.425, 0);
const mainPlate = addPart('main_plate', mainPlateGeo, plateMaterial, new THREE.Vector3(4, -0.35, -1.2));
mainPlate.receiveShadow = true;
mainPlate.castShadow = false;

const trainBridgeCenter = new THREE.Vector3(17.2, 0.78, 0.15);
const trainBridgeGeo = createBridgeGeometry(
  trainBridgeCenter.x,
  trainBridgeCenter.z,
  19,
  19.6,
  [
    { x: thirdPos.x, z: thirdPos.z, r: 0.78 },
    { x: fourthPos.x, z: fourthPos.z, r: 0.78 },
    { x: escapePos.x, z: escapePos.z, r: 0.78 },
    { x: palletPos.x, z: palletPos.z, r: 0.78 }
  ],
  0.36
);
const trainBridge = addPart('train_bridge', trainBridgeGeo, bridgeMaterial, trainBridgeCenter);

const engravingGeo = new THREE.PlaneGeometry(15.5, 2.0);
const engraving = new THREE.Mesh(engravingGeo, engravingMaterial);
engraving.name = 'bridge_text';
engraving.rotation.x = -Math.PI / 2;
engraving.position.set(0, 0.24, -4.4);
engraving.renderOrder = 3;
trainBridge.add(engraving);

const cockCenter = new THREE.Vector3(balancePos.x + 1.2, 1.36, balancePos.z + 0.6);
const balanceCockGeo = createBridgeGeometry(
  cockCenter.x,
  cockCenter.z,
  17,
  16,
  [
    { x: balancePos.x, z: balancePos.z, r: 0.78 },
    { x: balancePos.x + 3.25, z: balancePos.z, r: 0.35 }
  ],
  0.36
);
const balanceCock = addPart('balance_cock', balanceCockGeo, cockMaterial, cockCenter);

// ---------- barrel / winding ----------

const barrelGeo = createGearGeometry(
  train.barrel.teeth,
  train.barrel.radius,
  moduleTrain,
  1.25,
  0.20,
  0.34,
  7.15,
  7.15,
  0
);
const mainspringBarrel = addPart('mainspring_barrel', barrelGeo, brass, barrelPos);
setWheelUserData(mainspringBarrel, train.barrel.teeth, 0, train.barrel.radius, 0);

const mainspringGeo = createSpiralGeometry(0.8, 6.7, 7, 0.15, 520);
const mainspringMat = new THREE.MeshPhysicalMaterial({
  color: 0xb8bfca,
  metalness: 1.0,
  roughness: 0.25,
  clearcoat: 0.25,
  side: THREE.DoubleSide,
  envMapIntensity: 1.2
});
const mainspring = addPart('mainspring', mainspringGeo, mainspringMat, new THREE.Vector3(barrelPos.x, 0.0, barrelPos.z), { cast: false });

const barrelArborGeo = new THREE.CylinderGeometry(0.58, 0.58, 1.75, 22);
const barrelArbor = addPart('barrel_arbor', barrelArborGeo, polishedSteel, new THREE.Vector3(barrelPos.x, 0.0, barrelPos.z));

const ratchetGeo = createGearGeometry(30, 3.9, 0.25, 0.28, 0.18, 0.34, 0, 1.1, 3);
const ratchet = addPart('ratchet_wheel', ratchetGeo, polishedBrass, new THREE.Vector3(barrelPos.x, 0.78, barrelPos.z));

const clickGeo = createClickGeometry();
const click = addPart('click', clickGeo, polishedSteel, new THREE.Vector3(barrelPos.x + 3.05, 1.06, barrelPos.z + 2.55));
click.rotation.y = -0.55;

const crownGeo = createCrownGeometry();
const crownX = barrelPos.x - 3.05;
const crown = addPart('crown', crownGeo, polishedSteel, new THREE.Vector3(crownX, 0.0, 0.0));

const stemLen = 3.55;
const stemGeo = new THREE.CylinderGeometry(0.36, 0.36, stemLen, 22);
stemGeo.rotateZ(Math.PI / 2);
const stem = addPart('stem', stemGeo, polishedSteel, new THREE.Vector3((crownX + barrelPos.x) / 2, 0.0, 0.0));

const settingGeo = createSettingLeverGeometry();
const settingLever = addPart('setting_lever', settingGeo, polishedSteel, settingPivot);
settingLever.rotation.y = 0.38;
settingLever.rotation.z = 0.05;

// ---------- train wheels / pinions ----------

const centerWheelGeo = createTrainWheelGeometry(train.center.teeth, train.center.radius, moduleTrain, 0.34);
const centerWheel = addPart('center_wheel', centerWheelGeo, polishedBrass, centerPos);
setWheelUserData(centerWheel, train.center.teeth, train.center.pinion, train.center.radius, train.center.pinionRadius);

const centerPinionGeo = createPinionGeometry(train.center.pinion, train.center.pinionRadius, moduleTrain, 0.42);
const centerPinion = addPart('center_pinion', centerPinionGeo, polishedSteel, centerPos);
setWheelUserData(centerPinion, train.center.pinion, 0, train.center.pinionRadius, 0);

const centerArborGeo = new THREE.CylinderGeometry(0.43, 0.43, 3.35, 24);
const centerArbor = addPart('center_arbor', centerArborGeo, polishedSteel, new THREE.Vector3(centerPos.x, 0.95, centerPos.z));

const thirdWheelGeo = createTrainWheelGeometry(train.third.teeth, train.third.radius, moduleTrain, 0.30);
const thirdWheel = addPart('third_wheel', thirdWheelGeo, polishedBrass, thirdPos);
setWheelUserData(thirdWheel, train.third.teeth, train.third.pinion, train.third.radius, train.third.pinionRadius);

const thirdPinionGeo = createPinionGeometry(train.third.pinion, train.third.pinionRadius, moduleTrain, 0.38);
const thirdPinion = addPart('third_pinion', thirdPinionGeo, polishedSteel, thirdPos);

const fourthWheelGeo = createTrainWheelGeometry(train.fourth.teeth, train.fourth.radius, moduleTrain, 0.30);
const fourthWheel = addPart('fourth_wheel', fourthWheelGeo, polishedBrass, fourthPos);
setWheelUserData(fourthWheel, train.fourth.teeth, train.fourth.pinion, train.fourth.radius, train.fourth.pinionRadius);

const fourthPinionGeo = createPinionGeometry(train.fourth.pinion, train.fourth.pinionRadius, moduleTrain, 0.38);
const fourthPinion = addPart('fourth_pinion', fourthPinionGeo, polishedSteel, fourthPos);

const escapeWheelGeo = createGearGeometry(
  train.escape.teeth,
  train.escape.radius,
  moduleTrain,
  0.26,
  0.10,
  0.38,
  0.42,
  0,
  0
);
const escapeWheel = addPart('escape_wheel', escapeWheelGeo, polishedSteel, escapePos);
setWheelUserData(escapeWheel, train.escape.teeth, train.escape.pinion, train.escape.radius, train.escape.pinionRadius);

const escapePinionGeo = createPinionGeometry(train.escape.pinion, train.escape.pinionRadius, moduleTrain, 0.34);
const escapePinion = addPart('escape_pinion', escapePinionGeo, polishedSteel, escapePos);

const escapeStaffGeo = new THREE.CylinderGeometry(0.28, 0.28, 1.35, 18);
const escapeStaff = addPart('escape_staff', escapeStaffGeo, polishedSteel, new THREE.Vector3(escapePos.x, 0.36, escapePos.z));

const palletGeo = createForkGeometry();
const palletFork = addPart('pallet_fork', palletGeo, polishedSteel, palletPos);

const palletStaffGeo = new THREE.CylinderGeometry(0.24, 0.24, 1.15, 18);
const palletStaff = addPart('pallet_staff', palletStaffGeo, polishedSteel, new THREE.Vector3(palletPos.x, 0.3, palletPos.z));

// ---------- motion works / hands ----------

const cannonPinionGeo = createPinionGeometry(cannonTeeth, cannonRadius, motionModule1, 0.30);
const cannonPinion = addPart('cannon_pinion', cannonPinionGeo, polishedSteel, cannonPos);

const minuteWheelGeo = createGearGeometry(
  minuteWheelTeeth,
  minuteWheelRadius,
  motionModule1,
  0.24,
  0.22,
  0.35,
  0.42,
  0,
  0
);
const minuteWheel = addPart('minute_wheel', minuteWheelGeo, polishedBrass, minuteWheelPos);

const minutePinionGeo = createPinionGeometry(
  minutePinionTeeth,
  minutePinionRadius,
  motionModule2,
  0.26
);
const minutePinion = addPart('minute_pinion', minutePinionGeo, polishedSteel, minuteWheelPos);

const minuteStaffGeo = new THREE.CylinderGeometry(0.26, 0.26, 2.55, 18);
const minuteStaff = addPart('minute_staff', minuteStaffGeo, polishedSteel, new THREE.Vector3(minuteWheelPos.x, 0.95, minuteWheelPos.z));

const hourWheelGeo = createGearGeometry(
  hourWheelTeeth,
  hourWheelRadius,
  motionModule2,
  0.20,
  0.24,
  0.36,
  0.52,
  0,
  0
);
const hourWheel = addPart('hour_wheel', hourWheelGeo, polishedBrass, hourWheelPos);

const minuteHandGeo = createHandGeometry(17.5, 1.25, 2.2);
const minuteHand = addPart('minute_hand', minuteHandGeo, bluedSteel, new THREE.Vector3(centerPos.x, 2.08, centerPos.z));

const hourHandGeo = createHandGeometry(10.2, 1.45, 2.0);
const hourHand = addPart('hour_hand', hourHandGeo, polishedBrass, new THREE.Vector3(centerPos.x, 2.18, centerPos.z));

const secondHandGeo = createHandGeometry(9.6, 0.55, 1.8);
const secondHand = addPart('second_hand', secondHandGeo, polishedSteel, new THREE.Vector3(fourthPos.x, 2.02, fourthPos.z));

// ---------- balance / escapement ----------

const balanceWheelGeo = new THREE.TorusGeometry(5.85, 0.52, 26, 96);
balanceWheelGeo.rotateX(Math.PI / 2);
const balanceWheel = addPart('balance_wheel', balanceWheelGeo, polishedSteel, new THREE.Vector3(balancePos.x, 0.76, balancePos.z));

const balanceStaffGeo = new THREE.CylinderGeometry(0.26, 0.26, 2.3, 20);
const balanceStaff = addPart('balance_staff', balanceStaffGeo, polishedSteel, new THREE.Vector3(balancePos.x, 0.72, balancePos.z));

const hairspringGeo = createSpiralGeometry(0.52, 3.15, 5, 0.055, 560);
const hairspringMat = new THREE.MeshPhysicalMaterial({
  color: 0x1f3993,
  metalness: 0.55,
  roughness: 0.22,
  clearcoat: 0.35,
  side: THREE.DoubleSide,
  envMapIntensity: 1.3
});
const hairspring = addPart('hairspring', hairspringGeo, hairspringMat, new THREE.Vector3(balancePos.x, 0.96, balancePos.z), { cast: false });

const studGeo = new THREE.CylinderGeometry(0.22, 0.26, 0.72, 16);
const stud = addPart('stud', studGeo, polishedSteel, new THREE.Vector3(balancePos.x + 3.18, 1.02, balancePos.z), { cast: false });

// ---------- phases for meshing ----------

centerWheel.userData.phase = driverPhase(centerPos, thirdPos);
centerPinion.userData.phase = drivenPhase(barrelPos, centerPos, train.center.pinion);

thirdPinion.userData.phase = drivenPhase(centerPos, thirdPos, train.third.pinion);
thirdWheel.userData.phase = driverPhase(thirdPos, fourthPos);

fourthPinion.userData.phase = drivenPhase(thirdPos, fourthPos, train.fourth.pinion);
fourthWheel.userData.phase = driverPhase(fourthPos, escapePos);

escapePinion.userData.phase = drivenPhase(fourthPos, escapePos, train.escape.pinion);
mainspringBarrel.userData.phase = driverPhase(barrelPos, centerPos);

cannonPinion.userData.phase = driverPhase(cannonPos, minuteWheelPos);
minuteWheel.userData.phase = drivenPhase(cannonPos, minuteWheelPos, minuteWheelTeeth);
minutePinion.userData.phase = driverPhase(minuteWheelPos, hourWheelPos);
hourWheel.userData.phase = drivenPhase(minuteWheelPos, hourWheelPos, hourWheelTeeth);

palletFork.userData.phase = driverPhase(palletPos, escapePos);
palletStaff.userData.phase = driverPhase(palletPos, escapePos);

const handPhase = -Math.PI / 2;
minuteHand.userData.phase = handPhase;
hourHand.userData.phase = handPhase;
secondHand.userData.phase = handPhase;

// ---------- jewels / chatons / screws ----------

interface JewelDef {
  pos: THREE.Vector3;
  r: number;
}
const jewelDefs: JewelDef[] = [];

function jd(x: number, z: number, y: number, r = 0.32): void {
  jewelDefs.push({ pos: new THREE.Vector3(x, y, z), r });
}

jd(barrelPos.x, barrelPos.z, -0.30);
jd(barrelPos.x, barrelPos.z, 1.02);

jd(centerPos.x, centerPos.z, -0.30);
jd(centerPos.x, centerPos.z, 0.95);

jd(thirdPos.x, thirdPos.z, -0.30);
jd(thirdPos.x, thirdPos.z, 0.82);

jd(fourthPos.x, fourthPos.z, -0.30);
jd(fourthPos.x, fourthPos.z, 0.82);

jd(escapePos.x, escapePos.z, -0.30);
jd(escapePos.x, escapePos.z, 0.82);

jd(palletPos.x, palletPos.z, -0.30);
jd(palletPos.x, palletPos.z, 0.82);

jd(balancePos.x, balancePos.z, -0.30);
jd(balancePos.x, balancePos.z, 1.13);

jd(minuteWheelPos.x, minuteWheelPos.z, -0.30);
jd(minuteWheelPos.x, minuteWheelPos.z, 1.22);

jd(settingPivot.x, settingPivot.z, -0.22);

const jewelGeo = new THREE.CylinderGeometry(0.32, 0.32, 0.14, 24);
const chatonGeo = new THREE.CylinderGeometry(0.56, 0.56, 0.08, 28);

for (let i = 0; i < jewelDefs.length; i++) {
  const d = jewelDefs[i];
  addPart(`jewel_${i + 1}`, jewelGeo, jewelMaterial, d.pos, { cast: false });
  addPart(
    `chaton_${i + 1}`,
    chatonGeo,
    gold,
    new THREE.Vector3(d.pos.x, d.pos.y - 0.025, d.pos.z),
    { cast: false }
  );
}

let screwIndex = 1;
function addScrew(x: number, z: number, y: number): void {
  const g = createScrewGeometry(0.42, 0.19, 0.12, 0.60, 0.16, 0.48);
  addPart(`screw_${screwIndex++}`, g, bluedSteel, new THREE.Vector3(x, y, z), { cast: false });
}

const trainBridgeTop = trainBridgeCenter.y + 0.18;
addScrew(trainBridgeCenter.x - 8.2, trainBridgeCenter.z - 8.3, trainBridgeTop);
addScrew(trainBridgeCenter.x + 8.2, trainBridgeCenter.z - 8.3, trainBridgeTop);
addScrew(trainBridgeCenter.x - 8.2, trainBridgeCenter.z + 8.3, trainBridgeTop);
addScrew(trainBridgeCenter.x + 8.2, trainBridgeCenter.z + 8.3, trainBridgeTop);

const cockTop = cockCenter.y + 0.18;
addScrew(cockCenter.x - 7.3, cockCenter.z - 6.8, cockTop);
addScrew(cockCenter.x + 7.3, cockCenter.z - 6.8, cockTop);
addScrew(cockCenter.x - 7.3, cockCenter.z + 6.8, cockTop);
addScrew(cockCenter.x + 7.3, cockCenter.z + 6.8, cockTop);

addScrew(barrelPos.x + 3.1, barrelPos.z + 2.8, 1.30);
addScrew(settingPivot.x + 1.1, settingPivot.z - 0.2, 0.25);

// ---------- labels ----------

const labelHolder = new THREE.Group();
scene.add(labelHolder);

const labelDefs: { text: string; target: string; offset: THREE.Vector3 }[] = [];

function label(text: string, target: string, offset: THREE.Vector3): void {
  labelDefs.push({ text, target, offset });
}

label('Main plate', 'main_plate', new THREE.Vector3(0, 1.2, 0));
label('Train bridge', 'train_bridge', new THREE.Vector3(0, 2.1, 0));
label('Balance cock', 'balance_cock', new THREE.Vector3(0, 2.1, 0));
label('Mainspring barrel', 'mainspring_barrel', new THREE.Vector3(0, 2.4, 0));
label('Center wheel', 'center_wheel', new THREE.Vector3(0, 2.6, 0));
label('Third wheel', 'third_wheel', new THREE.Vector3(0, 2.2, 0));
label('Fourth wheel', 'fourth_wheel', new THREE.Vector3(0, 2.2, 0));
label('Escape wheel', 'escape_wheel', new THREE.Vector3(0, 1.8, 0));
label('Pallet fork', 'pallet_fork', new THREE.Vector3(0, 1.6, 0));
label('Balance wheel', 'balance_wheel', new THREE.Vector3(0, 2.0, 0));
label('Hairspring', 'hairspring', new THREE.Vector3(0, 1.3, 0));
label('Cannon pinion', 'cannon_pinion', new THREE.Vector3(0, 0.9, 0));
label('Minute wheel', 'minute_wheel', new THREE.Vector3(0, 1.0, 0));
label('Hour wheel', 'hour_wheel', new THREE.Vector3(0, 1.0, 0));
label('Crown', 'crown', new THREE.Vector3(0, 1.8, 0));

function makeLabelSprite(text: string): THREE.Sprite {
  const c = makeCanvas(512, 128);
  const ctx = c.getContext('2d')!;

  ctx.clearRect(0, 0, 512, 128);
  ctx.fillStyle = 'rgba(8,8,10,0.38)';
  ctx.fillRect(12, 18, 488, 92);

  ctx.font = 'bold 46px Arial, Helvetica, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';

  ctx.strokeStyle = 'rgba(0,0,0,0.65)';
  ctx.lineWidth = 6;
  ctx.strokeText(text, 256, 64);

  ctx.fillStyle = '#ffffff';
  ctx.fillText(text, 256, 64);

  const tex = makeTexture(c, true);
  const mat = new THREE.SpriteMaterial({
    map: tex,
    transparent: true,
    depthTest: false,
    depthWrite: false
  });
  const sprite = new THREE.Sprite(mat);
  sprite.scale.set(9.0, 2.25, 1);
  sprite.renderOrder = 999;
  return sprite;
}

interface LabelItem {
  sprite: THREE.Sprite;
  target: THREE.Object3D;
  offset: THREE.Vector3;
}
const labels: LabelItem[] = [];

for (const d of labelDefs) {
  const t = refs[d.target];
  if (!t) continue;
  const sp = makeLabelSprite(d.text);
  labelHolder.add(sp);
  labels.push({ sprite: sp, target: t, offset: d.offset.clone() });
}

const labelTmp = new THREE.Vector3();
function updateLabels(): void {
  for (const l of labels) {
    l.target.getWorldPosition(labelTmp);
    l.sprite.position.copy(labelTmp).add(l.offset);
  }
}

// ---------- explode ----------

let explodeCurrent = 0;
let explodeTarget = 0;

function clamp01(v: number): number {
  if (!Number.isFinite(v)) return 0;
  return Math.max(0, Math.min(1, v));
}

function finalizeExplode(): void {
  const groups = new Map<string, THREE.Object3D[]>();

  for (const p of parts) {
    const base = p.position.clone();
    p.userData.basePosition = base;
    const key = `${base.x.toFixed(2)}|${base.z.toFixed(2)}`;
    const list = groups.get(key);
    if (list) list.push(p);
    else groups.set(key, [p]);
  }

  for (const list of groups.values()) {
    const n = list.length;
    for (let i = 0; i < n; i++) {
      const p = list[i];
      const base = p.userData.basePosition as THREE.Vector3;

      const hx = base.x - movementCenter.x;
      const hz = base.z - movementCenter.z;
      let horiz = new THREE.Vector3(hx, 0, hz);
      const hlen = horiz.length();
      if (hlen < 0.6) horiz.set(0, 0, -1);
      else horiz.normalize();

      const dist = 18 + hlen * 0.38;
      horiz.multiplyScalar(dist);
      horiz.y += (i - (n - 1) / 2) * 3.1 + base.y * 3.0;

      p.userData.explodeOffset = horiz;
    }
  }

  const overrides: Record<string, THREE.Vector3> = {
    main_plate: new THREE.Vector3(0, -30, 0),
    train_bridge: new THREE.Vector3(7, 31, 6),
    balance_cock: new THREE.Vector3(7, 36, -8),
    hairspring: new THREE.Vector3(7, 25, -12),
    balance_wheel: new THREE.Vector3(10, 20, -16),
    balance_staff: new THREE.Vector3(3, 26, -18),
    stud: new THREE.Vector3(5, 30, -10)
  };

  for (const name of Object.keys(overrides)) {
    const p = refs[name];
    if (p) p.userData.explodeOffset = overrides[name];
  }

  for (const p of parts) {
    if (!p.userData.explodeOffset) p.userData.explodeOffset = new THREE.Vector3();
  }
}

function applyExplode(fRaw: number): void {
  const f = clamp01(fRaw);
  for (const p of parts) {
    const base = p.userData.basePosition as THREE.Vector3 | undefined;
    const off = p.userData.explodeOffset as THREE.Vector3 | undefined;
    if (base && off) p.position.copy(base).addScaledVector(off, f);
  }
}

finalizeExplode();
applyExplode(0);

// ---------- timing ----------

function step(dt: number): void {
  if (!Number.isFinite(dt) || dt <= 0) return;
  simTime += dt;
}

function state(): WatchState {
  const t = simTime;
  const k = Math.floor(5 * t);
  const tau = k / 5;

  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = -k * (2 * Math.PI / 30);
  const fourth = (2 * Math.PI * tau) / 60;
  const third = -fourth * (train.fourth.pinion / train.third.teeth);
  const center = (2 * Math.PI * tau) / 3600;
  const barrel = -center * (train.center.pinion / train.barrel.teeth);
  const second = fourth;
  const minute = center;
  const hour = minute / 12;

  return { t, balance, pallet, escape, fourth, third, center, barrel, second, minute, hour };
}

const angleMap: Record<string, (s: WatchState) => number> = {
  mainspring_barrel: (s) => s.barrel,
  mainspring: (s) => s.barrel,
  barrel_arbor: (s) => s.barrel,
  ratchet_wheel: (s) => s.barrel,

  center_wheel: (s) => s.center,
  center_pinion: (s) => s.center,
  center_arbor: (s) => s.center,

  third_wheel: (s) => s.third,
  third_pinion: (s) => s.third,

  fourth_wheel: (s) => s.fourth,
  fourth_pinion: (s) => s.fourth,

  escape_wheel: (s) => s.escape,
  escape_pinion: (s) => s.escape,
  escape_staff: (s) => s.escape,

  cannon_pinion: (s) => s.center,
  minute_wheel: (s) => -s.center * (cannonTeeth / minuteWheelTeeth),
  minute_pinion: (s) => -s.center * (cannonTeeth / minuteWheelTeeth),
  minute_staff: (s) => -s.center * (cannonTeeth / minuteWheelTeeth),
  hour_wheel: (s) => s.hour,

  minute_hand: (s) => s.minute,
  hour_hand: (s) => s.hour,
  second_hand: (s) => s.second,

  pallet_fork: (s) => s.pallet,
  pallet_staff: (s) => s.pallet,

  balance_wheel: (s) => s.balance,
  balance_staff: (s) => s.balance,
  hairspring: (s) => s.balance * 0.55
};

function setAngle(name: string, angle: number): void {
  const p = refs[name];
  if (!p) return;
  const phase = Number(p.userData.phase || 0);
  const a = angle + phase;
  p.rotation.y = a;
}

function updateMechanism(): void {
  const s = state();

  for (const name of Object.keys(angleMap)) {
    setAngle(name, angleMap[name](s));
  }

  const hair = refs['hairspring'];
  if (hair) {
    const breath = 1 + 0.038 * Math.sin(2 * Math.PI * 2.5 * s.t);
    hair.scale.set(breath, 1, breath);
  }
}

const watch: any = {
  parts,
  paused: false,
  reset: () => {
    simTime = 0;
    updateMechanism();
  },
  step,
  state,
  explode: (f: number) => {
    const v = clamp01(f);
    explodeCurrent = v;
    explodeTarget = v;
    applyExplode(v);
  }
};

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__watch = watch;

// ---------- UI ----------

function toggleExplode(): void {
  explodeTarget = explodeTarget > 0.5 ? 0 : 1;
}

const ui = document.createElement('div');
ui.style.position = 'fixed';
ui.style.left = '14px';
ui.style.bottom = '14px';
ui.style.display = 'flex';
ui.style.gap = '8px';
ui.style.zIndex = '10';
ui.style.fontFamily = 'Arial, Helvetica, sans-serif';

function makeButton(text: string, onClick: () => void): void {
  const b = document.createElement('button');
  b.textContent = text;
  b.style.padding = '8px 12px';
  b.style.borderRadius = '8px';
  b.style.border = '1px solid #444';
  b.style.background = 'rgba(18,18,22,0.75)';
  b.style.color = '#fff';
  b.style.cursor = 'pointer';
  b.addEventListener('click', onClick);
  ui.appendChild(b);
}

makeButton('Explode (E)', toggleExplode);
makeButton('Pause (P)', () => {
  watch.paused = !watch.paused;
});
document.body.appendChild(ui);

window.addEventListener('keydown', (e: KeyboardEvent) => {
  const k = e.key.toLowerCase();
  if (k === 'e') toggleExplode();
  if (k === 'p') watch.paused = !watch.paused;
});

// ---------- controls / resize / render ----------

controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(4, 0.2, -1.1);
controls.enableDamping = true;
controls.dampingFactor = 0.055;
controls.minDistance = 12;
controls.maxDistance = 160;
controls.maxPolarAngle = Math.PI * 0.49;
controls.update();

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  if (controls) controls.update();
});

let firstFrame = true;
let lastTime = performance.now();

renderer.setAnimationLoop((now: number) => {
  const rawDt = (now - lastTime) / 1000;
  lastTime = now;

  const dt = Math.max(0, Math.min(rawDt, 1 / 30));

  if (!watch.paused) step(dt);

  if (Math.abs(explodeTarget - explodeCurrent) > 0.0008) {
    explodeCurrent += (explodeTarget - explodeCurrent) * Math.min(1, dt * 4.2 + 0.012);
    if (Math.abs(explodeTarget - explodeCurrent) < 0.0008) explodeCurrent = explodeTarget;
    applyExplode(explodeCurrent);
  } else if (explodeCurrent !== explodeTarget) {
    explodeCurrent = explodeTarget;
    applyExplode(explodeCurrent);
  }

  updateMechanism();
  updateLabels();

  if (controls) controls.update();

  renderer.render(scene, camera);

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});
```