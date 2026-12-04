```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

/* ------------------------------------------------------------------------- */
/* renderer / camera / scene                                                  */
/* ------------------------------------------------------------------------- */
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#06070a';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x07080c);

const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.4, 600);
camera.position.set(3, 52, 47);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 1.5, -3.5);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
controls.minDistance = 15;
controls.maxDistance = 260;
controls.maxPolarAngle = Math.PI * 0.495;
controls.update();

/* ------------------------------------------------------------------------- */
/* environment + lights                                                      */
/* ------------------------------------------------------------------------- */
const pmrem = new THREE.PMREMGenerator(renderer);
pmrem.compileEquirectangularShader();
const roomEnv = new RoomEnvironment();
const envRT = pmrem.fromScene(roomEnv, 0.035);
scene.environment = envRT.texture;
pmrem.dispose();

const keyLight = new THREE.DirectionalLight(0xfff1df, 4.2);
keyLight.position.set(28, 62, 26);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 220;
keyLight.shadow.camera.left = -34;
keyLight.shadow.camera.right = 34;
keyLight.shadow.camera.top = 34;
keyLight.shadow.camera.bottom = -34;
keyLight.shadow.bias = -0.0006;
keyLight.shadow.radius = 3;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xbcd2ff, 1.9);
fillLight.position.set(-46, 22, 34);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0x93b6ff, 2.6);
rimLight.position.set(-18, 16, -58);
scene.add(rimLight);

const bounce = new THREE.PointLight(0xffd9a8, 12, 90, 2);
bounce.position.set(6, 8, 16);
scene.add(bounce);

const hemi = new THREE.HemisphereLight(0x8ea4c8, 0x0b0c10, 0.35);
scene.add(hemi);

/* ------------------------------------------------------------------------- */
/* procedural textures                                                       */
/* ------------------------------------------------------------------------- */
function makeCanvas(w: number, h: number): { c: HTMLCanvasElement; ctx: CanvasRenderingContext2D } {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  const ctx = c.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');
  return { c, ctx };
}

function genevaCanvas(size: number): HTMLCanvasElement {
  const { c, ctx } = makeCanvas(size, size);
  ctx.fillStyle = '#9a9a9a';
  ctx.fillRect(0, 0, size, size);
  const bands = 16;
  const step = size / bands;
  const amp = step * 0.45;
  const freq = 0.011;
  for (let i = -1; i <= bands; i++) {
    const x0 = i * step;
    const g = ctx.createLinearGradient(x0, 0, x0 + step, 0);
    g.addColorStop(0.0, 'rgba(120,120,120,1)');
    g.addColorStop(0.28, 'rgba(215,215,215,1)');
    g.addColorStop(0.5, 'rgba(255,255,255,1)');
    g.addColorStop(0.68, 'rgba(190,190,190,1)');
    g.addColorStop(1.0, 'rgba(105,105,105,1)');
    ctx.fillStyle = g;
    ctx.beginPath();
    for (let y = 0; y <= size; y += 3) {
      const x = x0 + amp * Math.sin(y * freq + i * 0.8);
      if (y === 0) ctx.moveTo(x, 0);
      else ctx.lineTo(x, y);
    }
    for (let y = size; y >= 0; y -= 3) {
      const x = x0 + step + amp * Math.sin(y * freq + (i + 1) * 0.8);
      ctx.lineTo(x, y);
    }
    ctx.closePath();
    ctx.fill();
  }
  return c;
}

function perlageCanvas(size: number): HTMLCanvasElement {
  const { c, ctx } = makeCanvas(size, size);
  ctx.fillStyle = '#b4b4b4';
  ctx.fillRect(0, 0, size, size);
  let seed = 12345;
  const rnd = (): number => {
    seed = (seed * 1103515245 + 12345) & 0x7fffffff;
    return seed / 0x7fffffff;
  };
  const R = size / 15;
  for (let row = 0; row < 22; row++) {
    for (let col = 0; col < 22; col++) {
      const x = col * R * 1.06 + (row % 2) * R * 0.53 + rnd() * 3;
      const y = row * R * 1.06 + rnd() * 3;
      const g = ctx.createRadialGradient(x, y, 0, x, y, R);
      g.addColorStop(0.0, 'rgba(255,255,255,0.85)');
      g.addColorStop(0.45, 'rgba(205,205,205,0.55)');
      g.addColorStop(0.8, 'rgba(120,120,120,0.35)');
      g.addColorStop(1.0, 'rgba(150,150,150,0.0)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(x, y, R, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  return c;
}

function textCanvas(text: string, w: number, h: number): HTMLCanvasElement {
  const { c, ctx } = makeCanvas(w, h);
  ctx.clearRect(0, 0, w, h);
  ctx.font = '700 62px Helvetica, Arial, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = 'rgba(255,255,255,0.55)';
  ctx.fillText(text, w / 2 + 2, h / 2 + 3);
  ctx.fillStyle = 'rgba(16,17,22,0.95)';
  ctx.fillText(text, w / 2, h / 2);
  return c;
}

const genevaEl = genevaCanvas(1024);
const texGeneva = new THREE.CanvasTexture(genevaEl);
texGeneva.colorSpace = THREE.SRGBColorSpace;
texGeneva.wrapS = texGeneva.wrapT = THREE.RepeatWrapping;
texGeneva.repeat.set(2, 2);
texGeneva.anisotropy = 8;

const texGenevaBump = new THREE.CanvasTexture(genevaEl);
texGenevaBump.wrapS = texGenevaBump.wrapT = THREE.RepeatWrapping;
texGenevaBump.repeat.set(2, 2);
texGenevaBump.anisotropy = 8;

const perlageEl = perlageCanvas(1024);
const texPerlage = new THREE.CanvasTexture(perlageEl);
texPerlage.colorSpace = THREE.SRGBColorSpace;
texPerlage.wrapS = texPerlage.wrapT = THREE.RepeatWrapping;
texPerlage.anisotropy = 8;

const texPerlageBump = new THREE.CanvasTexture(perlageEl);
texPerlageBump.wrapS = texPerlageBump.wrapT = THREE.RepeatWrapping;
texPerlageBump.anisotropy = 8;

/* ------------------------------------------------------------------------- */
/* materials                                                                 */
/* ------------------------------------------------------------------------- */
const steelMat = new THREE.MeshPhysicalMaterial({
  color: 0xd9dee6,
  metalness: 1.0,
  roughness: 0.16,
  envMapIntensity: 1.35,
  clearcoat: 0.25,
  clearcoatRoughness: 0.12,
});

const steelRoughMat = new THREE.MeshPhysicalMaterial({
  color: 0xb9c0c8,
  metalness: 1.0,
  roughness: 0.34,
  envMapIntensity: 1.1,
});

const blueMat = new THREE.MeshPhysicalMaterial({
  color: 0x24408f,
  metalness: 1.0,
  roughness: 0.2,
  envMapIntensity: 1.25,
  clearcoat: 0.4,
  clearcoatRoughness: 0.1,
});

const goldMat = new THREE.MeshPhysicalMaterial({
  color: 0xe3b455,
  metalness: 1.0,
  roughness: 0.2,
  envMapIntensity: 1.25,
  clearcoat: 0.3,
  clearcoatRoughness: 0.15,
});

const bridgeMat = new THREE.MeshPhysicalMaterial({
  color: 0xe2e9f1,
  metalness: 1.0,
  roughness: 0.3,
  map: texGeneva,
  bumpMap: texGenevaBump,
  bumpScale: 0.12,
  clearcoat: 0.55,
  clearcoatRoughness: 0.22,
  envMapIntensity: 1.15,
});

const plateMat = new THREE.MeshPhysicalMaterial({
  color: 0xd9b268,
  metalness: 1.0,
  roughness: 0.26,
  map: texPerlage,
  bumpMap: texPerlageBump,
  bumpScale: 0.1,
  clearcoat: 0.45,
  clearcoatRoughness: 0.25,
  envMapIntensity: 1.1,
});

const rubyMat = new THREE.MeshPhysicalMaterial({
  color: 0xa8102c,
  metalness: 0.0,
  roughness: 0.06,
  transmission: 0.82,
  thickness: 0.3,
  ior: 1.76,
  clearcoat: 1.0,
  clearcoatRoughness: 0.03,
  attenuationColor: new THREE.Color(0x7c0020),
  attenuationDistance: 0.7,
  envMapIntensity: 1.6,
});

const darkMat = new THREE.MeshStandardMaterial({
  color: 0x0d0f14,
  metalness: 0.7,
  roughness: 0.45,
});

const textMat = new THREE.MeshStandardMaterial({
  map: new THREE.CanvasTexture(textCanvas('UNITAS 6497  17 JEWELS  SWISS MADE', 1024, 128)),
  transparent: true,
  metalness: 0.85,
  roughness: 0.4,
  color: 0xffffff,
  depthWrite: false,
  polygonOffset: true,
  polygonOffsetFactor: -2,
  polygonOffsetUnits: -2,
});
(textMat.map as THREE.CanvasTexture).colorSpace = THREE.SRGBColorSpace;
(textMat.map as THREE.CanvasTexture).anisotropy = 8;

/* ------------------------------------------------------------------------- */
/* geometry helpers                                                          */
/* ------------------------------------------------------------------------- */
function gearShape(teeth: number, mod: number): THREE.Shape {
  const rp = (mod * teeth) / 2;
  const ra = rp + mod * 0.85;
  const rd = rp - mod * 1.05;
  const step = (Math.PI * 2) / teeth;
  const ht = step * 0.17;
  const hr = step * 0.32;
  const s = new THREE.Shape();
  for (let i = 0; i < teeth; i++) {
    const a = i * step;
    const a0 = a - hr;
    const a1 = a - ht;
    const a2 = a + ht;
    const a3 = a + hr;
    const p0x = Math.cos(a0) * rd;
    const p0y = Math.sin(a0) * rd;
    if (i === 0) s.moveTo(p0x, p0y);
    else s.lineTo(p0x, p0y);
    s.lineTo(Math.cos(a1) * ra, Math.sin(a1) * ra);
    s.lineTo(Math.cos(a2) * ra, Math.sin(a2) * ra);
    s.lineTo(Math.cos(a3) * rd, Math.sin(a3) * rd);
    const na = a + step - hr;
    for (let k = 1; k <= 4; k++) {
      const t = a3 + (na - a3) * (k / 4);
      s.lineTo(Math.cos(t) * rd, Math.sin(t) * rd);
    }
  }
  s.closePath();
  return s;
}

function annularSector(rin: number, rout: number, a0: number, a1: number): THREE.Path {
  const p = new THREE.Path();
  const N = 14;
  p.moveTo(Math.cos(a0) * rin, Math.sin(a0) * rin);
  p.lineTo(Math.cos(a0) * rout, Math.sin(a0) * rout);
  for (let i = 1; i <= N; i++) {
    const a = a0 + (a1 - a0) * (i / N);
    p.lineTo(Math.cos(a) * rout, Math.sin(a) * rout);
  }
  p.lineTo(Math.cos(a1) * rin, Math.sin(a1) * rin);
  for (let i = N - 1; i >= 0; i--) {
    const a = a0 + (a1 - a0) * (i / N);
    p.lineTo(Math.cos(a) * rin, Math.sin(a) * rin);
  }
  p.closePath();
  return p;
}

function extrudeFlat(
  shape: THREE.Shape,
  depth: number,
  bevel: number,
  curveSegments = 10
): THREE.BufferGeometry {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth,
    bevelEnabled: bevel > 0,
    bevelThickness: bevel,
    bevelSize: bevel * 0.85,
    bevelOffset: 0,
    bevelSegments: 1,
    steps: 1,
    curveSegments,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -depth / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

function wheelGeometry(teeth: number, mod: number, depth: number, spokes: number): THREE.BufferGeometry {
  const shape = gearShape(teeth, mod);
  const rp = (mod * teeth) / 2;
  const rd = rp - mod * 1.05;
  if (rp > 1.2 && spokes > 0) {
    const rimInner = Math.max(rd - 0.26, rp * 0.32);
    const hub = Math.max(Math.min(rp * 0.26, rimInner * 0.6), 0.18);
    const step = (Math.PI * 2) / spokes;
    const gap = step * 0.22;
    for (let i = 0; i < spokes; i++) {
      shape.holes.push(annularSector(hub, rimInner, i * step + gap, (i + 1) * step - gap));
    }
  }
  return extrudeFlat(shape, depth, 0.022, 8);
}

function balanceGeometry(radius: number, depth: number): THREE.BufferGeometry {
  const s = new THREE.Shape();
  s.absarc(0, 0, radius, 0, Math.PI * 2, false);
  const rimInner = radius - 0.55;
  const hub = 0.95;
  const spokes = 3;
  const step = (Math.PI * 2) / spokes;
  const gap = step * 0.15;
  for (let i = 0; i < spokes; i++) {
    s.holes.push(annularSector(hub, rimInner, i * step + gap, (i + 1) * step - gap));
  }
  return extrudeFlat(s, depth, 0.03, 40);
}

function spiralShape(r0: number, r1: number, turns: number, thickness: number): THREE.Shape {
  const pts: THREE.Vector2[] = [];
  const N = Math.max(64, Math.floor(turns * 48));
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    const a = t * turns * Math.PI * 2;
    const r = r0 + (r1 - r0) * t;
    pts.push(new THREE.Vector2(Math.cos(a) * r, Math.sin(a) * r));
  }
  for (let i = N; i >= 0; i--) {
    const t = i / N;
    const a = t * turns * Math.PI * 2;
    const r = r0 + (r1 - r0) * t - thickness;
    pts.push(new THREE.Vector2(Math.cos(a) * r, Math.sin(a) * r));
  }
  return new THREE.Shape(pts);
}

function capsuleShape(ax: number, az: number, bx: number, bz: number, width: number): THREE.Shape {
  const ay = -az;
  const by = -bz;
  const r = width / 2;
  const dx = bx - ax;
  const dy = by - ay;
  const ang = Math.atan2(dy, dx);
  const nx = -Math.sin(ang);
  const ny = Math.cos(ang);
  const s = new THREE.Shape();
  s.moveTo(ax + nx * r, ay + ny * r);
  s.absarc(ax, ay, r, ang + Math.PI / 2, ang + Math.PI * 1.5, false);
  s.lineTo(bx - nx * r, by - ny * r);
  s.absarc(bx, by, r, ang + Math.PI * 1.5, ang + Math.PI * 2.5, false);
  s.closePath();
  return s;
}

function barrelGeometry(): THREE.BufferGeometry {
  const s = gearShape(72, 0.1);
  const hole = new THREE.Path();
  hole.absarc(0, 0, 3.06, 0, Math.PI * 2, false);
  s.holes.push(hole);
  return extrudeFlat(s, 1.5, 0.03, 24);
}

function forkShape(): THREE.Shape {
  const pts: THREE.Vector2[] = [
    new THREE.Vector2(-1.16, -0.17),
    new THREE.Vector2(-0.45, -0.13),
    new THREE.Vector2(1.2, -0.11),
    new THREE.Vector2(2.45, -0.31),
    new THREE.Vector2(2.78, -0.2),
    new THREE.Vector2(2.36, 0.0),
    new THREE.Vector2(2.78, 0.2),
    new THREE.Vector2(2.45, 0.31),
    new THREE.Vector2(1.2, 0.11),
    new THREE.Vector2(-0.45, 0.13),
    new THREE.Vector2(-1.16, 0.17),
  ];
  return new THREE.Shape(pts);
}

function handShape(len: number, w: number): THREE.Shape {
  const s = new THREE.Shape();
  s.moveTo(-0.45, -w * 0.55);
  s.lineTo(0.6, -w * 0.5);
  s.lineTo(len * 0.78, -w * 0.22);
  s.lineTo(len, 0);
  s.lineTo(len * 0.78, w * 0.22);
  s.lineTo(0.6, w * 0.5);
  s.lineTo(-0.45, w * 0.55);
  s.closePath();
  return s;
}

/* ------------------------------------------------------------------------- */
/* part registry                                                             */
/* ------------------------------------------------------------------------- */
const parts: THREE.Object3D[] = [];
const usedNames = new Set<string>();

function addPart(obj: THREE.Object3D, name: string): THREE.Object3D {
  if (usedNames.has(name)) throw new Error('duplicate part name: ' + name);
  usedNames.add(name);
  obj.name = name;
  scene.add(obj);
  parts.push(obj);
  obj.userData.basePos = obj.position.clone();
  obj.userData.explodeDir = new THREE.Vector3();
  return obj;
}

/* ------------------------------------------------------------------------- */
/* dimensions & layout                                                       */
/* ------------------------------------------------------------------------- */
const MODULE = 0.1;
const TEETH = {
  barrel: 72,
  center: 80,
  centerP: 12,
  third: 75,
  thirdP: 10,
  fourth: 80,
  fourthP: 10,
  escape: 15,
  escapeP: 8,
};
const RAD = {
  barrel: (MODULE * TEETH.barrel) / 2,
  center: (MODULE * TEETH.center) / 2,
  centerP: (MODULE * TEETH.centerP) / 2,
  third: (MODULE * TEETH.third) / 2,
  thirdP: (MODULE * TEETH.thirdP) / 2,
  fourth: (MODULE * TEETH.fourth) / 2,
  fourthP: (MODULE * TEETH.fourthP) / 2,
  escape: (MODULE * TEETH.escape) / 2,
  escapeP: (MODULE * TEETH.escapeP) / 2,
};

const POS_CENTER = new THREE.Vector2(0, 0);
const POS_THIRD = new THREE.Vector2(0, -(RAD.center + RAD.thirdP));
const POS_FOURTH = new THREE.Vector2(0, POS_THIRD.y - (RAD.third + RAD.fourthP));
const ESC_DIST = RAD.fourth + RAD.escapeP;
const POS_ESCAPE = new THREE.Vector2(
  POS_FOURTH.x + ESC_DIST * Math.sin((50 * Math.PI) / 180),
  POS_FOURTH.y - ESC_DIST * Math.cos((50 * Math.PI) / 180)
);
const POS_BARREL = new THREE.Vector2(
  -(RAD.barrel + RAD.centerP) / Math.SQRT2,
  (RAD.barrel + RAD.centerP) / Math.SQRT2
);
const POS_BALANCE = new THREE.Vector2(6.0, -6.0);
const DIR_ESC_TO_BAL = POS_BALANCE.clone().sub(POS_ESCAPE).normalize();
const POS_FORK = POS_ESCAPE.clone().addScaledVector(DIR_ESC_TO_BAL, 1.9);

const Y_WHEEL = 1.3;
const Y_PINION = 1.35;
const PINION_H = 1.1;
const BRIDGE_Y = 2.6;
const BRIDGE_H = 0.7;
const PLATE_R = 18.5;

/* ------------------------------------------------------------------------- */
/* main plate                                                                */
/* ------------------------------------------------------------------------- */
const plateGeo = new THREE.CylinderGeometry(PLATE_R, PLATE_R, 2.4, 96, 1, false);
const plate = new THREE.Mesh(plateGeo, plateMat);
plate.position.set(0, -1.2, 0);
addPart(plate, 'main_plate');
plate.userData.explodeDir.set(0, -2.5, 0);

/* small raised rim on the plate */
const plateRimGeo = new THREE.TorusGeometry(PLATE_R - 0.25, 0.22, 10, 90);
plateRimGeo.rotateX(Math.PI / 2);
const plateRim = new THREE.Mesh(plateRimGeo, goldMat);
plateRim.position.set(0, 0.02, 0);
plate.add(plateRim);

/* ------------------------------------------------------------------------- */
/* bridges                                                                   */
/* ------------------------------------------------------------------------- */
function addBridge(name: string, ax: number, az: number, bx: number, bz: number, width: number): THREE.Mesh {
  const shape = capsuleShape(ax, az, bx, bz, width);
  const geo = extrudeFlat(shape, BRIDGE_H, 0.11, 24);
  const m = new THREE.Mesh(geo, bridgeMat);
  m.position.set(0, BRIDGE_Y, 0);
  addPart(m, name);
  return m;
}

addBridge('barrel_bridge', POS_BARREL.x, POS_BARREL.y, -11.6, 11.6, 4.6);
addBridge('train_bridge', POS_THIRD.x, POS_THIRD.y + 0.6, POS_FOURTH.x, -15.6, 2.9);
addBridge('escape_bridge', POS_ESCAPE.x, POS_ESCAPE.y, 9.6, -15.4, 2.6);
addBridge('balance_cock', POS_BALANCE.x, POS_BALANCE.y, 14.4, -3.2, 4.4);

/* engraved text on the barrel bridge */
const txtGeo = new THREE.PlaneGeometry(11.5, 1.45);
txtGeo.rotateX(-Math.PI / 2);
const engraving = new THREE.Mesh(txtGeo, textMat);
const brA = new THREE.Vector2(POS_BARREL.x, POS_BARREL.y);
const brB = new THREE.Vector2(-11.6, 11.6);
const brDir = brB.clone().sub(brA);
const brMid = brA.clone().addScaledVector(brDir, 0.52);
engraving.position.set(brMid.x, BRIDGE_Y + BRIDGE_H / 2 + 0.03, brMid.y);
engraving.rotation.y = -Math.atan2(brDir.y, brDir.x);
engraving.renderOrder = 2;
scene.add(engraving);

/* ------------------------------------------------------------------------- */
/* screws                                                                    */
/* ------------------------------------------------------------------------- */
function addScrew(name: string, x: number, y: number, z: number, size: number): THREE.Mesh {
  const headGeo = new THREE.CylinderGeometry(0.78 * size, 0.68 * size, 0.32 * size, 24);
  const head = new THREE.Mesh(headGeo, blueMat);
  head.position.set(x, y, z);
  const slot = new THREE.Mesh(new THREE.BoxGeometry(1.25 * size, 0.18 * size, 0.17 * size), darkMat);
  slot.position.y = 0.13 * size;
  head.add(slot);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.72 * size, 0.07 * size, 6, 24), blueMat);
  rim.rotation.x = Math.PI / 2;
  rim.position.y = 0.16 * size;
  head.add(rim);
  addPart(head, name);
  return head;
}

addScrew('screw_barrel_bridge', POS_BARREL.x + 0.6, BRIDGE_Y + BRIDGE_H / 2, POS_BARREL.y - 0.6, 1.15);
addScrew('screw_train_bridge', POS_FOURTH.x + 0.1, BRIDGE_Y + BRIDGE_H / 2, -15.2, 1.0);
addScrew('screw_escape_bridge', 9.4, BRIDGE_Y + BRIDGE_H / 2, -15.1, 1.0);
addScrew('screw_balance_cock', 13.9, BRIDGE_Y + BRIDGE_H / 2, -3.4, 1.15);
addScrew('screw_click', POS_BARREL.x + 2.9, 3.35, POS_BARREL.y + 1.1, 1.0);

/* ------------------------------------------------------------------------- */
/* barrel, mainspring, arbor, ratchet, click                                 */
/* ------------------------------------------------------------------------- */
const barrelMesh = new THREE.Mesh(barrelGeometry(), steelMat);
barrelMesh.position.set(POS_BARREL.x, 1.1, POS_BARREL.y);
barrelMesh.userData = { teeth: TEETH.barrel, pinion: 0, radius: RAD.barrel, pinionRadius: 0 };
addPart(barrelMesh, 'mainspring_barrel');

const barrelFloor = new THREE.Mesh(new THREE.CylinderGeometry(3.35, 3.35, 0.16, 48), steelRoughMat);
barrelFloor.position.set(POS_BARREL.x, 0.36, POS_BARREL.y);
addPart(barrelFloor, 'barrel_floor');

const springGeo = extrudeFlat(spiralShape(0.72, 2.86, 7, 0.075), 1.2, 0, 6);
const mainspring = new THREE.Mesh(springGeo, blueMat);
mainspring.position.set(POS_BARREL.x, 1.1, POS_BARREL.y);
addPart(mainspring, 'mainspring');

const arbor = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 3.1, 20), steelMat);
arbor.position.set(POS_BARREL.x, 1.78, POS_BARREL.y);
addPart(arbor, 'arbor');
const arborSquare = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.5, 0.55), steelMat);
arborSquare.position.y = 1.2;
arbor.add(arborSquare);

const ratchet = new THREE.Mesh(wheelGeometry(24, 0.17, 0.35, 0), steelMat);
ratchet.position.set(POS_BARREL.x, 3.15, POS_BARREL.y);
addPart(ratchet, 'ratchet_wheel');

const clickGeo = extrudeFlat(
  (() => {
    const s = new THREE.Shape();
    s.moveTo(-0.9, -0.35);
    s.lineTo(1.5, -0.22);
    s.lineTo(1.9, 0);
    s.lineTo(1.5, 0.22);
    s.lineTo(-0.9, 0.35);
    s.closePath();
    return s;
  })(),
  0.3,
  0.04,
  8
);
const click = new THREE.Mesh(clickGeo, blueMat);
click.position.set(POS_BARREL.x + 3.05, 3.2, POS_BARREL.y + 1.05);
click.rotation.y = -Math.atan2(POS_BARREL.y - (POS_BARREL.y + 1.05), POS_BARREL.x - (POS_BARREL.x + 3.05));
addPart(click, 'click');

/* ------------------------------------------------------------------------- */
/* going train                                                               */
/* ------------------------------------------------------------------------- */
function addWheel(
  name: string,
  px: number,
  pz: number,
  teeth: number,
  spokes: number,
  depth: number,
  data: { teeth: number; pinion: number; radius: number; pinionRadius: number }
): THREE.Mesh {
  const m = new THREE.Mesh(wheelGeometry(teeth, MODULE, depth, spokes), steelMat);
  m.position.set(px, Y_WHEEL, pz);
  m.userData = { ...data };
  addPart(m, name);
  return m;
}

function addPinion(name: string, px: number, pz: number, leaves: number, height: number): THREE.Mesh {
  const m = new THREE.Mesh(wheelGeometry(leaves, MODULE, height, 0), steelRoughMat);
  m.position.set(px, Y_PINION, pz);
  addPart(m, name);
  return m;
}

const centerWheel = addWheel('center_wheel', POS_CENTER.x, POS_CENTER.y, TEETH.center, 5, 0.3, {
  teeth: TEETH.center,
  pinion: TEETH.centerP,
  radius: RAD.center,
  pinionRadius: RAD.centerP,
});
const centerPinion = addPinion('center_pinion', POS_CENTER.x, POS_CENTER.y, TEETH.centerP, PINION_H);

const thirdWheel = addWheel('third_wheel', POS_THIRD.x, POS_THIRD.y, TEETH.third, 5, 0.28, {
  teeth: TEETH.third,
  pinion: TEETH.thirdP,
  radius: RAD.third,
  pinionRadius: RAD.thirdP,
});
const thirdPinion = addPinion('third_pinion', POS_THIRD.x, POS_THIRD.y, TEETH.thirdP, PINION_H);

const fourthWheel = addWheel('fourth_wheel', POS_FOURTH.x, POS_FOURTH.y, TEETH.fourth, 5, 0.26, {
  teeth: TEETH.fourth,
  pinion: TEETH.fourthP,
  radius: RAD.fourth,
  pinionRadius: RAD.fourthP,
});
const fourthPinion = addPinion('fourth_pinion', POS_FOURTH.x, POS_FOURTH.y, TEETH.fourthP, PINION_H);

const escapeWheel = addWheel('escape_wheel', POS_ESCAPE.x, POS_ESCAPE.y, TEETH.escape, 0, 0.24, {
  teeth: TEETH.escape,
  pinion: TEETH.escapeP,
  radius: RAD.escape,
  pinionRadius: RAD.escapeP,
});
const escapePinion = addPinion('escape_pinion', POS_ESCAPE.x, POS_ESCAPE.y, TEETH.escapeP, PINION_H);

/* ------------------------------------------------------------------------- */
/* escapement: pallet fork + balance + hairspring + stud                     */
/* ------------------------------------------------------------------------- */
const forkGeo = extrudeFlat(forkShape(), 0.26, 0.03, 10);
const fork = new THREE.Mesh(forkGeo, steelMat);
const forkBase = Math.atan2(-(POS_BALANCE.y - POS_FORK.y), POS_BALANCE.x - POS_FORK.x);
fork.position.set(POS_FORK.x, Y_WHEEL, POS_FORK.y);
fork.rotation.y = forkBase;
addPart(fork, 'pallet_fork');

const stoneGeo = new THREE.BoxGeometry(0.24, 0.3, 0.24);
for (const zs of [-0.14, 0.14]) {
  const stone = new THREE.Mesh(stoneGeo, rubyMat);
  stone.position.set(-1.08, 0, zs);
  stone.rotation.y = Math.PI / 4;
  fork.add(stone);
}
const forkPivot = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.5, 12), steelMat);
fork.add(forkPivot);

const balance = new THREE.Mesh(balanceGeometry(4.0, 0.5), steelMat);
balance.position.set(POS_BALANCE.x, Y_WHEEL, POS_BALANCE.y);
addPart(balance, 'balance_wheel');

for (let i = 0; i < 4; i++) {
  const a = (i / 4) * Math.PI * 2 + Math.PI / 8;
  const sc = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.55, 12), goldMat);
  sc.position.set(Math.cos(a) * 3.72, 0, Math.sin(a) * 3.72);
  balance.add(sc);
  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.12, 12), goldMat);
  head.position.set(Math.cos(a) * 3.72, 0.3, Math.sin(a) * 3.72);
  balance.add(head);
}

const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.85, 20), steelMat);
balance.add(hub);

const roller = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.5, 0.1, 32), steelRoughMat);
roller.position.y = -0.28;
balance.add(roller);
const impulsePin = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.62, 12), rubyMat);
impulsePin.position.set(1.35, -0.1, 0);
balance.add(impulsePin);

const hairspringGeo = extrudeFlat(spiralShape(0.34, 2.52, 11, 0.032), 0.05, 0, 4);
const hairspring = new THREE.Mesh(hairspringGeo, blueMat);
hairspring.position.set(POS_BALANCE.x, 1.66, POS_BALANCE.y);
addPart(hairspring, 'hairspring');

const stud = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.85, 12), steelMat);
stud.position.set(POS_BALANCE.x + 2.55, 1.95, POS_BALANCE.y);
addPart(stud, 'stud');

/* ------------------------------------------------------------------------- */
/* motion works                                                              */
/* ------------------------------------------------------------------------- */
const CANNON_T = 10;
const MINUTE_T = 30;
const MINUTE_P = 8;
const HOUR_T = 32;
const MW_MOD = 0.12;

const cannonPinion = new THREE.Mesh(wheelGeometry(CANNON_T, MW_MOD, 0.8, 0), goldMat);
cannonPinion.position.set(POS_CENTER.x, 2.05, POS_CENTER.y);
addPart(cannonPinion, 'cannon_pinion');

const mwAngle = Math.PI / 4;
const mwDist = (MW_MOD * CANNON_T) / 2 + (MW_MOD * MINUTE_T) / 2;
const MW_POS = new THREE.Vector2(Math.cos(mwAngle) * mwDist, Math.sin(mwAngle) * mwDist);

const minuteWheel = new THREE.Mesh(wheelGeometry(MINUTE_T, MW_MOD, 0.3, 5), goldMat);
minuteWheel.position.set(MW_POS.x, 2.05, MW_POS.y);
addPart(minuteWheel, 'minute_wheel');

const minutePinion = new THREE.Mesh(wheelGeometry(MINUTE_P, MW_MOD, 0.55, 0), steelMat);
minutePinion.position.set(MW_POS.x, 2.62, MW_POS.y);
addPart(minutePinion, 'minute_wheel_pinion');

const hourWheel = new THREE.Mesh(wheelGeometry(HOUR_T, MW_MOD, 0.3, 5), goldMat);
hourWheel.position.set(POS_CENTER.x, 2.62, POS_CENTER.y);
addPart(hourWheel, 'hour_wheel');

/* ------------------------------------------------------------------------- */
/* hands                                                                     */
/* ------------------------------------------------------------------------- */
const hourHandGeo = extrudeFlat(handShape(8.6, 1.15), 0.16, 0.02, 6);
const hourHand = new THREE.Mesh(hourHandGeo, steelMat);
hourHand.position.set(POS_CENTER.x, 3.4, POS_CENTER.y);
addPart(hourHand, 'hour_hand');

const minuteHandGeo = extrudeFlat(handShape(12.6, 0.85), 0.16, 0.02, 6);
const minuteHand = new THREE.Mesh(minuteHandGeo, steelMat);
minuteHand.position.set(POS_CENTER.x, 3.66, POS_CENTER.y);
addPart(minuteHand, 'minute_hand');

const secondHandGeo = extrudeFlat(handShape(8.2, 0.42), 0.12, 0.02, 6);
const secondHand = new THREE.Mesh(secondHandGeo, blueMat);
secondHand.position.set(POS_FOURTH.x, 3.9, POS_FOURTH.y);
addPart(secondHand, 'second_hand');
const secondTail = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.14, 16), blueMat);
secondTail.position.set(-1.1, 0, 0);
secondHand.add(secondTail);

/* ------------------------------------------------------------------------- */
/* crown, stem, setting lever                                                */
/* ------------------------------------------------------------------------- */
const crownGeo = new THREE.CylinderGeometry(2.05, 1.85, 1.7, 30);
crownGeo.rotateZ(Math.PI / 2);
const crown = new THREE.Mesh(crownGeo, goldMat);
crown.position.set(PLATE_R + 2.4, 2.0, 0);
addPart(crown, 'crown');
for (let i = 0; i < 14; i++) {
  const a = (i / 14) * Math.PI * 2;
  const ridge = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.16, 0.16), goldMat);
  ridge.position.set(0, Math.cos(a) * 2.0, Math.sin(a) * 2.0);
  ridge.rotation.x = -a;
  crown.add(ridge);
}

const stemGeo = new THREE.CylinderGeometry(0.5, 0.5, 11, 18);
stemGeo.rotateZ(Math.PI / 2);
const stem = new THREE.Mesh(stemGeo, steelMat);
stem.position.set(PLATE_R - 3.5, 2.0, 0);
addPart(stem, 'stem');

const leverGeo = new THREE.BoxGeometry(3.2, 0.35, 0.7);
const settingLever = new THREE.Mesh(leverGeo, steelMat);
settingLever.position.set(PLATE_R - 7.5, 2.0, 1.6);
settingLever.rotation.y = -0.5;
addPart(settingLever, 'setting_lever');

/* ------------------------------------------------------------------------- */
/* jewels (17)                                                               */
/* ------------------------------------------------------------------------- */
const jewelGeo = new THREE.TorusGeometry(0.3, 0.12, 10, 22);
jewelGeo.rotateX(Math.PI / 2);
const chatonGeo = new THREE.TorusGeometry(0.44, 0.1, 8, 22);
chatonGeo.rotateX(Math.PI / 2);
const jewelCapGeo = new THREE.CylinderGeometry(0.26, 0.26, 0.1, 16);

function addJewel(n: number, x: number, y: number, z: number, scale: number): void {
  const j = new THREE.Mesh(jewelGeo, rubyMat);
  j.position.set(x, y, z);
  j.scale.setScalar(scale);
  const chaton = new THREE.Mesh(chatonGeo, goldMat);
  j.add(chaton);
  const cap = new THREE.Mesh(jewelCapGeo, goldMat);
  cap.position.y = 0.12;
  j.add(cap);
  addPart(j, 'jewel_' + n);
}

const jewelSpots: [number, number, number][] = [
  [POS_BARREL.x, 0.12, POS_BARREL.y],
  [POS_BARREL.x, 3.02, POS_BARREL.y],
  [POS_CENTER.x, 0.12, POS_CENTER.y],
  [POS_CENTER.x, 2.98, POS_CENTER.y],
  [POS_THIRD.x, 0.12, POS_THIRD.y],
  [POS_THIRD.x, 2.98, POS_THIRD.y],
  [POS_FOURTH.x, 0.12, POS_FOURTH.y],
  [POS_FOURTH.x, 2.98, POS_FOURTH.y],
  [POS_ESCAPE.x, 0.12, POS_ESCAPE.y],
  [POS_ESCAPE.x, 2.98, POS_ESCAPE.y],
  [POS_FORK.x, 0.12, POS_FORK.y],
  [POS_FORK.x, 2.98, POS_FORK.y],
  [POS_BALANCE.x, 1.05, POS_BALANCE.y],
  [POS_BALANCE.x, 3.02, POS_BALANCE.y],
  [MW_POS.x, 2.98, MW_POS.y],
  [PLATE_R - 8.4, 2.98, 3.2],
  [3.0, 2.98, -15.0],
];
for (let i = 0; i < jewelSpots.length; i++) {
  const s = jewelSpots[i];
  addJewel(i + 1, s[0], s[1], s[2], i < 14 ? 1.0 : 0.9);
}

/* ------------------------------------------------------------------------- */
/* explode directions                                                        */
/* ------------------------------------------------------------------------- */
parts.forEach((p, i) => {
  const base = p.userData.basePos as THREE.Vector3;
  if (p.name === 'main_plate') {
    (p.userData.explodeDir as THREE.Vector3).set(0, -2.5, 0);
    return;
  }
  const dir = new THREE.Vector3(base.x, 0, base.z);
  if (dir.lengthSq() < 1.0) {
    dir.set(Math.cos(i * 2.399), 0, Math.sin(i * 2.399));
  }
  dir.normalize();
  dir.x += Math.cos(i * 1.73) * 0.5;
  dir.z += Math.sin(i * 2.31) * 0.5;
  dir.y = 0.92;
  dir.normalize().multiplyScalar(13.5);
  (p.userData.explodeDir as THREE.Vector3).copy(dir);
});

/* ------------------------------------------------------------------------- */
/* labels                                                                    */
/* ------------------------------------------------------------------------- */
interface LabelEntry {
  sprite: THREE.Sprite;
  part: THREE.Object3D;
  off: THREE.Vector3;
}
const labelEntries: LabelEntry[] = [];

function makeLabel(text: string): THREE.Sprite {
  const { c, ctx } = makeCanvas(300, 72);
  ctx.clearRect(0, 0, 300, 72);
  ctx.font = '600 30px Helvetica, Arial, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = 'rgba(0,0,0,0.65)';
  ctx.fillText(text, 152, 38);
  ctx.fillStyle = 'rgba(238,244,255,0.96)';
  ctx.fillText(text, 150, 36);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  const mat = new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: false, depthWrite: false });
  const sp = new THREE.Sprite(mat);
  sp.scale.set(6.2, 1.5, 1);
  sp.renderOrder = 999;
  return sp;
}

function addLabel(text: string, part: THREE.Object3D, ox: number, oy: number, oz: number): void {
  const sp = makeLabel(text);
  scene.add(sp);
  labelEntries.push({ sprite: sp, part, off: new THREE.Vector3(ox, oy, oz) });
}

function updateLabels(): void {
  for (const l of labelEntries) {
    l.sprite.position.copy(l.part.position).add(l.off);
  }
}

addLabel('BARREL', barrelMesh, 0, 3.6, 0);
addLabel('CENTER WHEEL', centerWheel, 0, 2.9, 0);
addLabel('THIRD WHEEL', thirdWheel, 2.6, 2.9, -0.6);
addLabel('FOURTH / SECONDS', fourthWheel, 0.4, 2.9, 0);
addLabel('ESCAPE WHEEL', escapeWheel, 0, 2.6, 0);
addLabel('PALLET FORK', fork, -0.6, 2.5, 0);
addLabel('BALANCE', balance, 0, 3.0, 0);
addLabel('MOTION WORKS', minuteWheel, 0, 2.4, 0);
addLabel('CROWN / STEM', crown, 0, 2.6, 0);

/* ------------------------------------------------------------------------- */
/* simulation state                                                          */
/* ------------------------------------------------------------------------- */
type AngleKey = 'balance' | 'pallet' | 'escape' | 'fourth' | 'third' | 'center' | 'barrel' | 'second' | 'minute' | 'hour';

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

let simTime = 0;

function computeState(t: number): WatchState {
  const k = Math.floor(5 * t);
  const tau = k / 5;
  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = (-k * 2 * Math.PI) / 30;
  const fourth = (2 * Math.PI * tau) / 60;
  const third = (-fourth * TEETH.fourthP) / TEETH.third;
  const center = (2 * Math.PI * tau) / 3600;
  const barrel = (-center * TEETH.centerP) / TEETH.barrel;
  const second = fourth;
  const minute = center;
  const hour = minute / 12;
  return { t, balance, pallet, escape, fourth, third, center, barrel, second, minute, hour };
}

interface SpinEntry {
  obj: THREE.Object3D;
  key: AngleKey;
  offset: number;
}

const spins: SpinEntry[] = [];
function spin(obj: THREE.Object3D, key: AngleKey, offset = 0): void {
  spins.push({ obj, key, offset });
}

spin(barrelMesh, 'barrel');
spin(mainspring, 'barrel');
spin(centerWheel, 'center');
spin(centerPinion, 'center');
spin(thirdWheel, 'third');
spin(thirdPinion, 'third');
spin(fourthWheel, 'fourth');
spin(fourthPinion, 'fourth');
spin(escapeWheel, 'escape');
spin(escapePinion, 'escape');
spin(fork, 'pallet', forkBase);
spin(balance, 'balance');
spin(minuteHand, 'minute');
spin(hourHand, 'hour');
spin(secondHand, 'second');

/* ------------------------------------------------------------------------- */
/* explode                                                                   */
/* ------------------------------------------------------------------------- */
let explodeValue = 0;
let explodeTarget = 0;

function applyExplode(): void {
  for (const p of parts) {
    const base = p.userData.basePos as THREE.Vector3;
    const dir = p.userData.explodeDir as THREE.Vector3;
    p.position.set(
      base.x + dir.x * explodeValue,
      base.y + dir.y * explodeValue,
      base.z + dir.z * explodeValue
    );
  }
  updateLabels();
}

/* ------------------------------------------------------------------------- */
/* state application                                                         */
/* ------------------------------------------------------------------------- */
function applyState(): void {
  const s = computeState(simTime);
  for (const sp of spins) {
    sp.obj.rotation.y = sp.offset + s[sp.key];
  }
  const breathe = 1 + 0.055 * Math.sin(2 * Math.PI * 2.5 * simTime + 0.55);
  hairspring.rotation.y = 0.14 * s.balance;
  hairspring.scale.set(breathe, 1, breathe);
}

/* ------------------------------------------------------------------------- */
/* public API                                                                */
/* ------------------------------------------------------------------------- */
const watch = {
  paused: false,
  reset(): void {
    simTime = 0;
    for (const sp of spins) sp.obj.rotation.y = 0;
    hairspring.rotation.y = 0;
    hairspring.scale.set(1, 1, 1);
    applyExplode();
  },
  step(dt: number): void {
    simTime += dt;
    applyState();
  },
  state(): WatchState {
    return computeState(simTime);
  },
  explode(f: number): void {
    explodeValue = Math.max(0, Math.min(1, f));
    explodeTarget = explodeValue;
    applyExplode();
  },
};
(window as any).__watch = watch;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

/* ------------------------------------------------------------------------- */
/* UI                                                                        */
/* ------------------------------------------------------------------------- */
const button = document.createElement('button');
button.textContent = 'EXPLODE  (E)';
button.style.cssText =
  'position:fixed;left:18px;bottom:18px;z-index:20;padding:10px 16px;border-radius:8px;' +
  'border:1px solid rgba(160,190,255,0.45);background:rgba(14,18,28,0.85);color:#dbe7ff;' +
  'font:600 13px Helvetica,Arial,sans-serif;letter-spacing:0.08em;cursor:pointer;backdrop-filter:blur(6px);';
document.body.appendChild(button);

function toggleExplode(): void {
  explodeTarget = explodeTarget > 0.5 ? 0 : 1;
}

button.addEventListener('click', () => {
  toggleExplode();
});

window.addEventListener('keydown', (ev: KeyboardEvent) => {
  if (ev.key === 'e' || ev.key === 'E') toggleExplode();
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

/* ------------------------------------------------------------------------- */
/* shadows + init                                                            */
/* ------------------------------------------------------------------------- */
scene.traverse((o: THREE.Object3D) => {
  const m = o as THREE.Mesh;
  if (m.isMesh) {
    m.castShadow = true;
    m.receiveShadow = true;
  }
});

applyExplode();
applyState();

/* ------------------------------------------------------------------------- */
/* render loop                                                               */
/* ------------------------------------------------------------------------- */
const clock = new THREE.Clock();
let readySet = false;

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.1);
  if (!watch.paused) {
    simTime += Math.min(dt, 1 / 30);
  }
  applyState();

  if (explodeValue !== explodeTarget) {
    const stepSize = dt * 1.7;
    if (explodeValue < explodeTarget) explodeValue = Math.min(explodeTarget, explodeValue + stepSize);
    else explodeValue = Math.max(explodeTarget, explodeValue - stepSize);
    applyExplode();
  }

  controls.update();
  renderer.render(scene, camera);

  if (!readySet) {
    readySet = true;
    (window as any).__ready = true;
  }
});
```