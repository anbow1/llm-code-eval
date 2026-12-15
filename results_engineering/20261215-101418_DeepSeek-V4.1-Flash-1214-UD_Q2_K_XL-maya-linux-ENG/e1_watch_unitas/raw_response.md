```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

// -----------------------------------------------------------------------------
// Page / renderer
// -----------------------------------------------------------------------------
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#050607';
document.body.style.fontFamily = 'system-ui, -apple-system, Segoe UI, sans-serif';

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050607);
(scene as any).environmentIntensity = 0.82;

const camera = new THREE.PerspectiveCamera(32, window.innerWidth / window.innerHeight, 0.1, 500);
camera.position.set(3.0, 57.0, 45.0);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 22;
controls.maxDistance = 155;
controls.maxPolarAngle = Math.PI * 0.49;
controls.target.set(0, 2.0, 0.5);
controls.update();

// Environment map (procedural room, no external assets)
const pmrem = new THREE.PMREMGenerator(renderer);
const envScene = new RoomEnvironment();
const envRT = pmrem.fromScene(envScene, 0.04);
scene.environment = envRT.texture;
pmrem.dispose();

// Lighting: studio macro setup
const keyLight = new THREE.DirectionalLight(0xfff3df, 2.75);
keyLight.position.set(24, 52, 34);
keyLight.target.position.set(0, 2, 0);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 150;
keyLight.shadow.camera.left = -34;
keyLight.shadow.camera.right = 34;
keyLight.shadow.camera.top = 34;
keyLight.shadow.camera.bottom = -34;
keyLight.shadow.bias = -0.0006;
keyLight.shadow.normalBias = 0.03;
keyLight.shadow.radius = 3;
scene.add(keyLight);
scene.add(keyLight.target);

const fillLight = new THREE.DirectionalLight(0xbcd4ff, 1.05);
fillLight.position.set(-30, 28, 20);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffe9ff, 2.1);
rimLight.position.set(-12, 18, -42);
scene.add(rimLight);

const glintLight = new THREE.PointLight(0xffffff, 18, 80, 2);
glintLight.position.set(7, 16, 17);
scene.add(glintLight);

// -----------------------------------------------------------------------------
// Procedural textures
// -----------------------------------------------------------------------------
function canvasPair(size: number): { canvas: HTMLCanvasElement; ctx: CanvasRenderingContext2D } {
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D context unavailable');
  return { canvas, ctx };
}

function makeGenevaTexture(): THREE.CanvasTexture {
  const { canvas, ctx } = canvasPair(512);
  ctx.fillStyle = '#808080';
  ctx.fillRect(0, 0, 512, 512);
  ctx.save();
  ctx.translate(256, 256);
  ctx.rotate(-Math.PI / 4);
  for (let x = -760; x < 760; x += 64) {
    const g = ctx.createLinearGradient(x, 0, x + 64, 0);
    g.addColorStop(0.0, '#3f3f3f');
    g.addColorStop(0.16, '#cfcfcf');
    g.addColorStop(0.48, '#f0f0f0');
    g.addColorStop(0.82, '#9b9b9b');
    g.addColorStop(1.0, '#454545');
    ctx.fillStyle = g;
    ctx.fillRect(x, -780, 64, 1560);
  }
  ctx.restore();
  // fine polishing grain
  ctx.globalAlpha = 0.08;
  for (let i = 0; i < 1400; i++) {
    const y = Math.random() * 512;
    ctx.strokeStyle = Math.random() > 0.5 ? '#ffffff' : '#000000';
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(512, y + (Math.random() - 0.5) * 1.5);
    ctx.stroke();
  }
  ctx.globalAlpha = 1;
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(0.062, 0.062);
  tex.anisotropy = 8;
  tex.colorSpace = THREE.NoColorSpace;
  return tex;
}

function makePerlageTexture(): THREE.CanvasTexture {
  const { canvas, ctx } = canvasPair(512);
  ctx.fillStyle = '#777777';
  ctx.fillRect(0, 0, 512, 512);
  const spacing = 46;
  for (let row = -1; row < 14; row++) {
    for (let col = -1; col < 14; col++) {
      const x = col * spacing + (row % 2 === 0 ? 0 : spacing * 0.5);
      const y = row * spacing * 0.82;
      const grad = ctx.createRadialGradient(x - 7, y - 7, 1, x, y, 37);
      grad.addColorStop(0.0, '#dedede');
      grad.addColorStop(0.22, '#b8b8b8');
      grad.addColorStop(0.55, '#8f8f8f');
      grad.addColorStop(0.82, '#565656');
      grad.addColorStop(1.0, '#868686');
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(x, y, 36, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = 'rgba(25,25,25,0.24)';
      ctx.lineWidth = 1.3;
      ctx.beginPath();
      ctx.arc(x, y, 32, 0, Math.PI * 2);
      ctx.stroke();
      ctx.strokeStyle = 'rgba(255,255,255,0.12)';
      ctx.beginPath();
      ctx.arc(x, y, 20, 0, Math.PI * 2);
      ctx.stroke();
    }
  }
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(0.13, 0.13);
  tex.anisotropy = 8;
  tex.colorSpace = THREE.NoColorSpace;
  return tex;
}

function makeScrewTopTexture(): THREE.CanvasTexture {
  const { canvas, ctx } = canvasPair(256);
  ctx.fillStyle = '#26356c';
  ctx.fillRect(0, 0, 256, 256);
  const rad = ctx.createRadialGradient(88, 80, 6, 128, 128, 150);
  rad.addColorStop(0.0, '#5068ad');
  rad.addColorStop(0.35, '#2c3d79');
  rad.addColorStop(0.8, '#15214c');
  rad.addColorStop(1.0, '#0c1330');
  ctx.fillStyle = rad;
  ctx.fillRect(0, 0, 256, 256);
  // slotted head
  const slotGrad = ctx.createLinearGradient(0, 108, 0, 148);
  slotGrad.addColorStop(0.0, '#05070f');
  slotGrad.addColorStop(0.5, '#010206');
  slotGrad.addColorStop(0.82, '#1b2440');
  slotGrad.addColorStop(1.0, '#060912');
  ctx.fillStyle = slotGrad;
  ctx.fillRect(12, 111, 232, 34);
  ctx.fillStyle = 'rgba(160,190,255,0.32)';
  ctx.fillRect(18, 110, 220, 2);
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping;
  tex.anisotropy = 8;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeEngravingTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 256;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D context unavailable');
  ctx.clearRect(0, 0, 1024, 256);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = 'rgba(255,226,156,0.95)';
  ctx.font = '600 78px Georgia, serif';
  ctx.fillText('UNITAS 6497', 512, 78);
  ctx.font = '600 50px Georgia, serif';
  ctx.fillStyle = 'rgba(255,224,150,0.88)';
  ctx.fillText('17 JEWELS · SWISS MADE', 512, 186);
  const tex = new THREE.CanvasTexture(canvas);
  tex.anisotropy = 8;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

const genevaTex = makeGenevaTexture();
const perlageTex = makePerlageTexture();
const screwTopTex = makeScrewTopTexture();
const engravingTex = makeEngravingTexture();

// -----------------------------------------------------------------------------
// Materials
// -----------------------------------------------------------------------------
const bridgeMat = new THREE.MeshPhysicalMaterial({
  color: 0xd1d4d8,
  metalness: 1.0,
  roughness: 0.58,
  roughnessMap: genevaTex,
  bumpMap: genevaTex,
  bumpScale: 0.018,
  clearcoat: 0.16,
  clearcoatRoughness: 0.22,
  envMapIntensity: 1.28
});

const plateMat = new THREE.MeshPhysicalMaterial({
  color: 0xb69148,
  metalness: 1.0,
  roughness: 0.58,
  roughnessMap: perlageTex,
  bumpMap: perlageTex,
  bumpScale: 0.024,
  clearcoat: 0.18,
  clearcoatRoughness: 0.25,
  envMapIntensity: 1.05
});

const barrelMat = new THREE.MeshPhysicalMaterial({
  color: 0xc79b45,
  metalness: 1.0,
  roughness: 0.24,
  clearcoat: 0.28,
  clearcoatRoughness: 0.12,
  envMapIntensity: 1.25
});

const steelWheelMat = new THREE.MeshPhysicalMaterial({
  color: 0xdfe3e8,
  metalness: 1.0,
  roughness: 0.14,
  clearcoat: 0.45,
  clearcoatRoughness: 0.08,
  envMapIntensity: 1.36
});

const pinionMat = new THREE.MeshPhysicalMaterial({
  color: 0xd0d5db,
  metalness: 1.0,
  roughness: 0.19,
  clearcoat: 0.32,
  clearcoatRoughness: 0.1,
  envMapIntensity: 1.28
});

const polishedSteelMat = new THREE.MeshPhysicalMaterial({
  color: 0xe7eaee,
  metalness: 1.0,
  roughness: 0.11,
  clearcoat: 0.55,
  clearcoatRoughness: 0.06,
  envMapIntensity: 1.45
});

const goldMat = new THREE.MeshPhysicalMaterial({
  color: 0xe1b44d,
  metalness: 1.0,
  roughness: 0.13,
  clearcoat: 0.48,
  clearcoatRoughness: 0.08,
  envMapIntensity: 1.35
});

const balanceMat = new THREE.MeshPhysicalMaterial({
  color: 0xd0a64a,
  metalness: 1.0,
  roughness: 0.18,
  clearcoat: 0.34,
  clearcoatRoughness: 0.1,
  envMapIntensity: 1.25
});

const bluedMat = new THREE.MeshPhysicalMaterial({
  color: 0x1d2d66,
  metalness: 1.0,
  roughness: 0.2,
  clearcoat: 0.55,
  clearcoatRoughness: 0.1,
  envMapIntensity: 1.35
});

const handMat = new THREE.MeshPhysicalMaterial({
  color: 0x1b2b62,
  metalness: 1.0,
  roughness: 0.14,
  clearcoat: 0.7,
  clearcoatRoughness: 0.08,
  envMapIntensity: 1.5
});

const rubyMat = new THREE.MeshPhysicalMaterial({
  color: 0xa2112a,
  metalness: 0.0,
  roughness: 0.05,
  transmission: 0.5,
  thickness: 0.7,
  ior: 1.76,
  clearcoat: 1.0,
  clearcoatRoughness: 0.03,
  envMapIntensity: 1.15,
  emissive: 0x1a0003,
  emissiveIntensity: 0.55
});

const screwTopMat = new THREE.MeshPhysicalMaterial({
  map: screwTopTex,
  color: 0xffffff,
  metalness: 1.0,
  roughness: 0.2,
  clearcoat: 0.5,
  clearcoatRoughness: 0.12,
  envMapIntensity: 1.25
});

const engravingMat = new THREE.MeshBasicMaterial({
  map: engravingTex,
  transparent: true,
  depthWrite: false,
  toneMapped: true,
  side: THREE.DoubleSide
});

// -----------------------------------------------------------------------------
// Geometry helpers
// -----------------------------------------------------------------------------
function flatExtrude(shape: THREE.Shape, depth: number, bevel: number, centered = true): THREE.BufferGeometry {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth,
    bevelEnabled: bevel > 0,
    bevelThickness: bevel,
    bevelSize: bevel,
    bevelSegments: 1,
    curveSegments: 12,
    steps: 1
  });
  if (centered) geo.translate(0, 0, -depth / 2);
  geo.rotateX(-Math.PI / 2);
  geo.computeVertexNormals();
  return geo;
}

function addCircleHole(shape: THREE.Shape, radius: number): void {
  const p = new THREE.Path();
  const n = 42;
  for (let i = 0; i <= n; i++) {
    const a = -(i / n) * Math.PI * 2;
    const x = Math.cos(a) * radius;
    const y = Math.sin(a) * radius;
    if (i === 0) p.moveTo(x, y);
    else p.lineTo(x, y);
  }
  p.lineTo(radius, 0);
  shape.holes.push(p);
}

function addSectorWindows(
  shape: THREE.Shape,
  count: number,
  rOut: number,
  rIn: number,
  spokeW: number
): void {
  const sec = (Math.PI * 2) / count;
  const gapOut = Math.max(0.0001, spokeW / rOut);
  const gapIn = Math.max(0.0001, spokeW / rIn);
  const seg = 14;
  for (let i = 0; i < count; i++) {
    const ao = i * sec + gapOut * 0.5;
    const bo = (i + 1) * sec - gapOut * 0.5;
    const ai = i * sec + gapIn * 0.5;
    const bi = (i + 1) * sec - gapIn * 0.5;
    if (bo - ao < 0.04 || bi - ai < 0.04) continue;
    const p = new THREE.Path();
    let first = true;
    const add = (x: number, y: number): void => {
      if (first) {
        p.moveTo(x, y);
        first = false;
      } else {
        p.lineTo(x, y);
      }
    };
    for (let k = 0; k <= seg; k++) {
      const a = ao + ((bo - ao) * k) / seg;
      add(Math.cos(a) * rOut, Math.sin(a) * rOut);
    }
    for (let k = 0; k <= seg; k++) {
      const a = bi + ((ai - bi) * k) / seg;
      add(Math.cos(a) * rIn, Math.sin(a) * rIn);
    }
    add(Math.cos(ao) * rOut, Math.sin(ao) * rOut);
    shape.holes.push(p);
  }
}

interface GearOpts {
  centerHole?: number;
  windows?: number;
  rimInner?: number;
  hubR?: number;
  spokeW?: number;
  addendum?: number;
  dedendum?: number;
  toothTipFrac?: number;
  toothRootFrac?: number;
}

function gearShape(teeth: number, module: number, opts: GearOpts = {}): THREE.Shape {
  const pitch = (module * teeth) / 2;
  const addendum = opts.addendum ?? module * 0.9;
  const dedendum = opts.dedendum ?? module * 1.1;
  const outer = pitch + addendum;
  const root = Math.max(0.08, pitch - dedendum);
  const step = (Math.PI * 2) / teeth;
  const tipFrac = opts.toothTipFrac ?? 0.3;
  const rootFrac = opts.toothRootFrac ?? 0.72;
  const shape = new THREE.Shape();
  let firstX = 0;
  let firstY = 0;
  let first = true;
  for (let i = 0; i < teeth; i++) {
    const th = i * step;
    const pts: Array<[number, number]> = [
      [root, th - rootFrac * step],
      [outer, th - tipFrac * step],
      [outer, th + tipFrac * step],
      [root, th + rootFrac * step]
    ];
    for (const [r, a] of pts) {
      const x = Math.cos(a) * r;
      const y = Math.sin(a) * r;
      if (first) {
        shape.moveTo(x, y);
        firstX = x;
        firstY = y;
        first = false;
      } else {
        shape.lineTo(x, y);
      }
    }
  }
  shape.lineTo(firstX, firstY);

  if (opts.centerHole && opts.centerHole > 0) {
    addCircleHole(shape, opts.centerHole);
  }

  const win = opts.windows ?? 0;
  if (win > 0) {
    const rimInner = opts.rimInner ?? Math.max(0.12, root - Math.max(0.3, pitch * 0.11));
    const hubR = opts.hubR ?? Math.max(0.4, Math.min(pitch * 0.24, rimInner - 0.12));
    const spokeW = opts.spokeW ?? Math.max(0.12, pitch * 0.1);
    if (rimInner - hubR > 0.12) {
      addSectorWindows(shape, win, rimInner, hubR, spokeW);
    }
  }
  return shape;
}

function circleShape(radius: number, holeRadius = 0): THREE.Shape {
  const s = new THREE.Shape();
  const n = 80;
  for (let i = 0; i <= n; i++) {
    const a = (i / n) * Math.PI * 2;
    const x = Math.cos(a) * radius;
    const y = Math.sin(a) * radius;
    if (i === 0) s.moveTo(x, y);
    else s.lineTo(x, y);
  }
  s.lineTo(radius, 0);
  if (holeRadius > 0) addCircleHole(s, holeRadius);
  return s;
}

interface RibbonPoint {
  x: number;
  z: number;
  r: number;
}

function ribbonShape(points: RibbonPoint[]): THREE.Shape {
  // Shape local y maps to world -z after rotateX(-PI/2).
  const pts = points.map((p) => ({ x: p.x, y: -p.z, r: p.r }));
  const n = pts.length;
  const left: Array<{ x: number; y: number }> = [];
  const right: Array<{ x: number; y: number }> = [];
  const normalAngles: number[] = [];
  for (let i = 0; i < n; i++) {
    let tx: number;
    let ty: number;
    if (i === 0) {
      tx = pts[1].x - pts[0].x;
      ty = pts[1].y - pts[0].y;
    } else if (i === n - 1) {
      tx = pts[n - 1].x - pts[n - 2].x;
      ty = pts[n - 1].y - pts[n - 2].y;
    } else {
      tx = pts[i + 1].x - pts[i - 1].x;
      ty = pts[i + 1].y - pts[i - 1].y;
    }
    const len = Math.hypot(tx, ty) || 1;
    tx /= len;
    ty /= len;
    const nx = -ty;
    const ny = tx;
    normalAngles.push(Math.atan2(ny, nx));
    left.push({ x: pts[i].x + nx * pts[i].r, y: pts[i].y + ny * pts[i].r });
    right.push({ x: pts[i].x - nx * pts[i].r, y: pts[i].y - ny * pts[i].r });
  }

  const shape = new THREE.Shape();
  shape.moveTo(right[0].x, right[0].y);
  for (let i = 1; i < n; i++) shape.lineTo(right[i].x, right[i].y);

  const capSeg = 10;
  const ae = normalAngles[n - 1];
  for (let k = 1; k <= capSeg; k++) {
    const a = ae + Math.PI + (k / capSeg) * Math.PI;
    shape.lineTo(pts[n - 1].x + Math.cos(a) * pts[n - 1].r, pts[n - 1].y + Math.sin(a) * pts[n - 1].r);
  }
  for (let i = n - 2; i >= 0; i--) shape.lineTo(left[i].x, left[i].y);

  const a0 = normalAngles[0];
  for (let k = 1; k <= capSeg; k++) {
    const a = a0 + (k / capSeg) * Math.PI;
    shape.lineTo(pts[0].x + Math.cos(a) * pts[0].r, pts[0].y + Math.sin(a) * pts[0].r);
  }
  shape.lineTo(right[0].x, right[0].y);
  return shape;
}

function spiralShape(rInner: number, rOuter: number, turns: number, width: number): THREE.Shape {
  const steps = Math.max(120, Math.floor(turns * 64));
  const outer: Array<{ x: number; y: number }> = [];
  const inner: Array<{ x: number; y: number }> = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const a = t * turns * Math.PI * 2;
    const r = rInner + (rOuter - rInner) * t;
    outer.push({ x: Math.cos(a) * (r + width * 0.5), y: Math.sin(a) * (r + width * 0.5) });
    inner.push({ x: Math.cos(a) * (r - width * 0.5), y: Math.sin(a) * (r - width * 0.5) });
  }
  const s = new THREE.Shape();
  s.moveTo(outer[0].x, outer[0].y);
  for (let i = 1; i < outer.length; i++) s.lineTo(outer[i].x, outer[i].y);
  for (let i = inner.length - 1; i >= 0; i--) s.lineTo(inner[i].x, inner[i].y);
  s.lineTo(outer[0].x, outer[0].y);
  return s;
}

function handShape(length: number, tail: number, width: number): THREE.Shape {
  const s = new THREE.Shape();
  s.moveTo(-width * 0.5, -tail);
  s.lineTo(width * 0.5, -tail);
  s.lineTo(width * 0.56, -tail * 0.35);
  s.lineTo(width * 0.44, 0);
  s.lineTo(width * 0.23, length * 0.7);
  s.lineTo(0.075, length);
  s.lineTo(-0.075, length);
  s.lineTo(-width * 0.23, length * 0.7);
  s.lineTo(-width * 0.44, 0);
  s.lineTo(-width * 0.56, -tail * 0.35);
  s.lineTo(-width * 0.5, -tail);
  addCircleHole(s, 0.32);
  return s;
}

// -----------------------------------------------------------------------------
// Movement layout (mm)
// -----------------------------------------------------------------------------
const MODULE = 0.2;

const TEETH = {
  barrel: 72,
  center: 80,
  centerPinion: 12,
  third: 75,
  thirdPinion: 10,
  fourth: 80,
  fourthPinion: 10,
  escape: 15,
  escapePinion: 8,
  ratchet: 30,
  crownWheel: 24,
  cannon: 12,
  minuteWheel: 32,
  minutePinion: 8,
  hourWheel: 36
};

const RAD = {
  barrel: (MODULE * TEETH.barrel) / 2,
  center: (MODULE * TEETH.center) / 2,
  centerPinion: (MODULE * TEETH.centerPinion) / 2,
  third: (MODULE * TEETH.third) / 2,
  thirdPinion: (MODULE * TEETH.thirdPinion) / 2,
  fourth: (MODULE * TEETH.fourth) / 2,
  fourthPinion: (MODULE * TEETH.fourthPinion) / 2,
  escape: (MODULE * TEETH.escape) / 2,
  escapePinion: (MODULE * TEETH.escapePinion) / 2,
  ratchet: (MODULE * TEETH.ratchet) / 2,
  crownWheel: (MODULE * TEETH.crownWheel) / 2,
  cannon: (MODULE * TEETH.cannon) / 2,
  minuteWheel: (MODULE * TEETH.minuteWheel) / 2,
  minutePinion: (MODULE * TEETH.minutePinion) / 2,
  hourWheel: (MODULE * TEETH.hourWheel) / 2
};

const centerPos = new THREE.Vector2(0, 0);
const barrelPos = new THREE.Vector2(-(RAD.barrel + RAD.centerPinion), 0);

const angCT = THREE.MathUtils.degToRad(35);
const thirdPos = new THREE.Vector2(
  centerPos.x + (RAD.center + RAD.thirdPinion) * Math.cos(angCT),
  centerPos.y + (RAD.center + RAD.thirdPinion) * Math.sin(angCT)
);

const angTF = THREE.MathUtils.degToRad(-75);
const fourthPos = new THREE.Vector2(
  thirdPos.x + (RAD.third + RAD.fourthPinion) * Math.cos(angTF),
  thirdPos.y + (RAD.third + RAD.fourthPinion) * Math.sin(angTF)
);

const angFE = THREE.MathUtils.degToRad(170);
const escapePos = new THREE.Vector2(
  fourthPos.x + (RAD.fourth + RAD.escapePinion) * Math.cos(angFE),
  fourthPos.y + (RAD.fourth + RAD.escapePinion) * Math.sin(angFE)
);

const balancePos = new THREE.Vector2(7.5, 6.2);
const forkPivot = new THREE.Vector2(
  escapePos.x + (balancePos.x - escapePos.x) * 0.5,
  escapePos.y + (balancePos.y - escapePos.y) * 0.5
);

const minuteWheelAngle = THREE.MathUtils.degToRad(140);
const minuteWheelPos = new THREE.Vector2(
  (RAD.cannon + RAD.minuteWheel) * Math.cos(minuteWheelAngle),
  (RAD.cannon + RAD.minuteWheel) * Math.sin(minuteWheelAngle)
);

const crownWheelAngle = THREE.MathUtils.degToRad(-55);
const crownWheelPos = new THREE.Vector2(
  barrelPos.x + (RAD.ratchet + RAD.crownWheel) * Math.cos(crownWheelAngle),
  barrelPos.y + (RAD.ratchet + RAD.crownWheel) * Math.sin(crownWheelAngle)
);

const Y = {
  barrelCenter: 1.3,
  centerPinion: 1.3,
  centerWheel: 2.55,
  thirdPinion: 2.55,
  thirdWheel: 1.95,
  fourthPinion: 1.95,
  fourthWheel: 2.95,
  escapePinion: 2.95,
  escapeWheel: 2.4,
  fork: 2.4,
  bridgeTop: 4.3,
  motionBridgeTop: 4.9,
  cannon: 5.35,
  minuteWheel: 5.35,
  minutePinion: 6.15,
  hourWheel: 6.15,
  balanceRing: 5.2,
  hairspring: 6.2,
  cockTop: 7.65,
  hourHand: 8.0,
  minuteHand: 8.6,
  secondHand: 4.75,
  ratchet: 4.75,
  crownWheel: 4.75,
  click: 4.6
};

const phiBC = Math.atan2(centerPos.y - barrelPos.y, centerPos.x - barrelPos.x);
const phiCT = Math.atan2(thirdPos.y - centerPos.y, thirdPos.x - centerPos.x);
const phiTF = Math.atan2(fourthPos.y - thirdPos.y, fourthPos.x - thirdPos.x);
const phiFE = Math.atan2(escapePos.y - fourthPos.y, escapePos.x - fourthPos.x);
const phiM = Math.atan2(minuteWheelPos.y - centerPos.y, minuteWheelPos.x - centerPos.x);
const phiMH = Math.atan2(centerPos.y - minuteWheelPos.y, centerPos.x - minuteWheelPos.x);

function phaseA(phi: number): number {
  return -phi;
}
function phaseB(phi: number, teethOfDrivenGear: number): number {
  return -phi - Math.PI + Math.PI / teethOfDrivenGear;
}

const forkBaseRot = Math.atan2(-(balancePos.y - forkPivot.y), balancePos.x - forkPivot.x);

// -----------------------------------------------------------------------------
// Movement root and part bookkeeping
// -----------------------------------------------------------------------------
const movementRoot = new THREE.Group();
movementRoot.name = 'movement_root';
scene.add(movementRoot);

const parts: THREE.Object3D[] = [];
const usedNames = new Set<string>();

interface PartMeta {
  obj: THREE.Mesh;
  base: THREE.Vector3;
  dir: THREE.Vector3;
  anchor: THREE.Vector3;
}

const partMetas: PartMeta[] = [];
const metaByName = new Map<string, PartMeta>();

function unique(name: string): string {
  let n = name;
  let i = 1;
  while (usedNames.has(n)) {
    n = `${name}_${i++}`;
  }
  usedNames.add(n);
  return n;
}

interface AddPartOpts {
  anchor?: THREE.Vector3;
  dir?: [number, number, number];
  noShadow?: boolean;
}

function addPart(obj: THREE.Mesh, name: string, opts: AddPartOpts = {}): THREE.Mesh {
  obj.name = unique(name);
  movementRoot.add(obj);
  obj.traverse((o) => {
    const m = o as THREE.Mesh;
    if (m.isMesh) {
      m.castShadow = !opts.noShadow;
      m.receiveShadow = true;
    }
  });
  const base = obj.position.clone();
  const anchor = opts.anchor ? opts.anchor.clone() : base.clone();
  let dir: THREE.Vector3;
  if (opts.dir) {
    dir = new THREE.Vector3(opts.dir[0], opts.dir[1], opts.dir[2]);
  } else {
    const rlen = Math.hypot(anchor.x, anchor.z);
    let dx = 0;
    let dz = 0;
    if (rlen > 0.6) {
      dx = anchor.x / rlen;
      dz = anchor.z / rlen;
    } else {
      const ang = base.y * 1.7 + base.x * 0.3 + base.z * 0.2;
      dx = Math.cos(ang) * 0.55;
      dz = Math.sin(ang) * 0.55;
    }
    const vert = (base.y - 1.6) * 0.55 + 1.1;
    dir = new THREE.Vector3(dx, vert, dz);
  }
  if (dir.lengthSq() < 1e-5) dir.set(0, 1, 0);
  dir.normalize();
  const meta: PartMeta = { obj, base, dir, anchor };
  partMetas.push(meta);
  metaByName.set(obj.name, meta);
  parts.push(obj);
  return obj;
}

function childMesh(
  parent: THREE.Object3D,
  name: string,
  geo: THREE.BufferGeometry,
  mat: THREE.Material | THREE.Material[],
  x = 0,
  y = 0,
  z = 0
): THREE.Mesh {
  const m = new THREE.Mesh(geo, mat);
  m.name = unique(name);
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}

function createGearGeometry(
  teeth: number,
  module: number,
  thickness: number,
  opts: GearOpts,
  phase = 0,
  bevel = 0.03
): THREE.BufferGeometry {
  const shape = gearShape(teeth, module, opts);
  const geo = flatExtrude(shape, thickness, bevel, true);
  if (phase !== 0) geo.rotateY(phase);
  return geo;
}

function addGear(
  name: string,
  teeth: number,
  module: number,
  y: number,
  pos: THREE.Vector2,
  thickness: number,
  opts: GearOpts,
  mat: THREE.Material,
  phase: number,
  dir?: [number, number, number],
  bevel = 0.03
): THREE.Mesh {
  const geo = createGearGeometry(teeth, module, thickness, opts, phase, bevel);
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.set(pos.x, y, pos.y);
  addPart(mesh, name, { dir });
  return mesh;
}

// -----------------------------------------------------------------------------
// Build: main plate
// -----------------------------------------------------------------------------
const plateGeo = flatExtrude(circleShape(18.6), 1.5, 0.14, true);
plateGeo.computeBoundingBox();
const plateMaxY = plateGeo.boundingBox ? plateGeo.boundingBox.max.y : 0.8;
const mainPlate = new THREE.Mesh(plateGeo, plateMat);
mainPlate.position.set(0, -plateMaxY, 0);
addPart(mainPlate, 'main_plate', {
  anchor: new THREE.Vector3(0, 0, 0),
  dir: [0, -1, 0]
});

// -----------------------------------------------------------------------------
// Build: bridges (absolute-shape ribbon extrusions)
// -----------------------------------------------------------------------------
function makeBridge(
  name: string,
  pts: RibbonPoint[],
  topY: number,
  anchorXZ: { x: number; z: number },
  dir: [number, number, number]
): THREE.Mesh {
  const shape = ribbonShape(pts);
  const geo = flatExtrude(shape, 0.6, 0.1, true);
  geo.computeBoundingBox();
  const maxY = geo.boundingBox ? geo.boundingBox.max.y : 0.4;
  const mesh = new THREE.Mesh(geo, bridgeMat);
  mesh.position.set(0, topY - maxY, 0);
  addPart(mesh, name, {
    anchor: new THREE.Vector3(anchorXZ.x, topY, anchorXZ.z),
    dir
  });
  return mesh;
}

const barrelBridge = makeBridge(
  'barrel_bridge',
  [
    { x: -13.5, z: 0, r: 2.5 },
    { x: -11.0, z: 0, r: 2.2 },
    { x: barrelPos.x, z: barrelPos.y, r: 2.6 },
    { x: -7.0, z: -2.0, r: 2.0 },
    { x: crownWheelPos.x, z: crownWheelPos.y, r: 2.2 }
  ],
  Y.bridgeTop,
  { x: -9.2, z: -1.2 },
  [-1, 0.8, 0.5]
);

const trainBridge = makeBridge(
  'train_bridge',
  [
    { x: centerPos.x, z: centerPos.y, r: 2.2 },
    { x: 3.0, z: 3.6, r: 1.35 },
    { x: thirdPos.x, z: thirdPos.y, r: 2.1 },
    { x: 9.78, z: 1.41, r: 1.35 },
    { x: fourthPos.x, z: fourthPos.y, r: 2.0 }
  ],
  Y.bridgeTop,
  { x: 5.7, z: 1.5 },
  [0.3, 0.8, 0.8]
);

const palletBridge = makeBridge(
  'pallet_bridge',
  [
    { x: escapePos.x, z: escapePos.y, r: 1.8 },
    { x: 1.79, z: 1.06, r: 1.0 },
    { x: forkPivot.x, z: forkPivot.y, r: 1.9 }
  ],
  Y.bridgeTop,
  { x: 2.5, z: 0.7 },
  [0.6, 0.8, -0.6]
);

const motionBridge = makeBridge(
  'motion_bridge',
  [
    { x: 0, z: 0, r: 1.5 },
    { x: -1.7, z: 1.0, r: 0.9 },
    { x: minuteWheelPos.x, z: minuteWheelPos.y, r: 1.35 }
  ],
  Y.motionBridgeTop,
  { x: -1.6, z: 1.4 },
  [-0.4, 1.0, 0.6]
);

const balanceCock = makeBridge(
  'balance_cock',
  [
    { x: 15.3, z: 4.0, r: 1.8 },
    { x: 13.2, z: 5.2, r: 1.25 },
    { x: 10.8, z: 6.0, r: 1.5 },
    { x: balancePos.x, z: balancePos.y, r: 2.7 }
  ],
  Y.cockTop,
  { x: 12.5, z: 5.4 },
  [1, 0.7, 0.5]
);

// Engraved text on the barrel bridge
const engravingPlane = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 0.9), engravingMat);
engravingPlane.name = unique('engraved_text');
engravingPlane.position.set(-13.8, Y.bridgeTop + 0.025 - barrelBridge.position.y, 0);
engravingPlane.rotation.x = -Math.PI / 2;
engravingPlane.castShadow = false;
engravingPlane.receiveShadow = false;
engravingPlane.renderOrder = 12;
barrelBridge.add(engravingPlane);

// -----------------------------------------------------------------------------
// Build: barrel, mainspring and winding parts
// -----------------------------------------------------------------------------
const barrelShape = gearShape(TEETH.barrel, MODULE, {
  centerHole: 5.55,
  addendum: 0.18,
  dedendum: 0.22
});
const barrelGeo = flatExtrude(barrelShape, 2.2, 0.05, true);
const barrelMesh = new THREE.Mesh(barrelGeo, barrelMat);
barrelMesh.position.set(barrelPos.x, Y.barrelCenter, barrelPos.y);
barrelMesh.userData = {
  teeth: TEETH.barrel,
  pinion: 0,
  radius: RAD.barrel,
  pinionRadius: 0
};
childMesh(
  barrelMesh,
  'barrel_bottom',
  flatExtrude(circleShape(5.55, 0.62), 0.3, 0.03, true),
  barrelMat,
  0,
  0.35 - Y.barrelCenter,
  0
);
childMesh(
  barrelMesh,
  'barrel_lip',
  flatExtrude(circleShape(6.85, 5.55), 0.18, 0.03, true),
  barrelMat,
  0,
  2.32 - Y.barrelCenter,
  0
);
addPart(barrelMesh, 'mainspring_barrel', {
  anchor: new THREE.Vector3(barrelPos.x, Y.barrelCenter, barrelPos.y),
  dir: [-1, 0.1, 0.5]
});

const mainspringGeo = flatExtrude(spiralShape(1.12, 5.28, 6, 0.18), 0.42, 0.02, true);
const mainspring = new THREE.Mesh(mainspringGeo, bluedMat);
mainspring.position.set(barrelPos.x, 0.86, barrelPos.y);
addPart(mainspring, 'mainspring', { dir: [0, 1, 0.9] });

const barrelArbor = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 5.4, 20), polishedSteelMat);
barrelArbor.position.set(barrelPos.x, 2.2, barrelPos.y);
addPart(barrelArbor, 'arbor', { dir: [-0.7, -0.7, 0.2] });

const ratchetWheel = addGear(
  'ratchet_wheel',
  TEETH.ratchet,
  MODULE,
  Y.ratchet,
  barrelPos,
  0.35,
  { windows: 5, centerHole: 0.5, hubR: 0.72, spokeW: 0.3, addendum: 0.18, dedendum: 0.22 },
  steelWheelMat,
  0,
  [-1, 1.2, -0.5],
  0.03
);
ratchetWheel.userData = { teeth: TEETH.ratchet, pinion: 0, radius: RAD.ratchet, pinionRadius: 0 };

const crownWheel = addGear(
  'crown_wheel',
  TEETH.crownWheel,
  MODULE,
  Y.crownWheel,
  crownWheelPos,
  0.35,
  { windows: 5, centerHole: 0.34, hubR: 0.58, spokeW: 0.24, addendum: 0.18, dedendum: 0.22 },
  steelWheelMat,
  0,
  [-0.6, 0.9, -1],
  0.03
);
crownWheel.userData = { teeth: TEETH.crownWheel, pinion: 0, radius: RAD.crownWheel, pinionRadius: 0 };

const crownWheelPost = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.55, 14), polishedSteelMat);
crownWheelPost.position.set(crownWheelPos.x, 4.55, crownWheelPos.y);
addPart(crownWheelPost, 'crown_wheel_post', { dir: [-0.5, -0.4, -0.8] });

const clickShape = ribbonShape([
  { x: -12.6, z: -1.8, r: 0.5 },
  { x: -11.7, z: -1.4, r: 0.38 },
  { x: -10.8, z: -1.0, r: 0.2 }
]);
const click = new THREE.Mesh(flatExtrude(clickShape, 0.3, 0.03, true), polishedSteelMat);
click.position.set(0, Y.click, 0);
addPart(click, 'click', {
  anchor: new THREE.Vector3(-11.6, Y.click, -1.4),
  dir: [-0.9, -0.2, -0.7]
});

const clickSpringShape = ribbonShape([
  { x: -13.25, z: -0.35, r: 0.14 },
  { x: -13.05, z: -1.1, r: 0.12 },
  { x: -12.62, z: -1.8, r: 0.12 }
]);
const clickSpring = new THREE.Mesh(flatExtrude(clickSpringShape, 0.12, 0.02, true), bluedMat);
clickSpring.position.set(0, 4.52, 0);
addPart(clickSpring, 'click_spring', {
  anchor: new THREE.Vector3(-13.0, 4.52, -1.1),
  dir: [-1, -0.4, -0.4]
});

// Crown, stem, setting lever
const stemGeo = new THREE.CylinderGeometry(0.5, 0.5, 8.0, 20);
stemGeo.rotateZ(Math.PI / 2);
const stem = new THREE.Mesh(stemGeo, polishedSteelMat);
stem.position.set(17.4, 2.0, 0);
addPart(stem, 'stem', { dir: [1, -0.1, 0.2] });

const crownShape = gearShape(40, 0.11, {
  centerHole: 0.7,
  addendum: 0.12,
  dedendum: 0.15,
  toothTipFrac: 0.36,
  toothRootFrac: 0.62
});
const crownGeo = new THREE.ExtrudeGeometry(crownShape, {
  depth: 1.9,
  bevelEnabled: true,
  bevelThickness: 0.06,
  bevelSize: 0.06,
  bevelSegments: 1,
  curveSegments: 12,
  steps: 1
});
crownGeo.translate(0, 0, -0.95);
crownGeo.rotateY(Math.PI / 2);
crownGeo.computeVertexNormals();
const crown = new THREE.Mesh(crownGeo, polishedSteelMat);
crown.position.set(22.0, 2.0, 0);
addPart(crown, 'crown', { dir: [1, 0.2, 0.1] });

const settingLeverShape = ribbonShape([
  { x: 14.8, z: 1.4, r: 0.35 },
  { x: 16.0, z: 1.9, r: 0.28 },
  { x: 17.0, z: 2.2, r: 0.18 }
]);
const settingLever = new THREE.Mesh(flatExtrude(settingLeverShape, 0.3, 0.03, true), steelWheelMat);
settingLever.position.set(0, 2.35, 0);
addPart(settingLever, 'setting_lever', {
  anchor: new THREE.Vector3(16.0, 2.35, 1.9),
  dir: [1, 0.4, 0.6]
});

// -----------------------------------------------------------------------------
// Build: arbors / staffs
// -----------------------------------------------------------------------------
const centerArbor = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 8.8, 18), polishedSteelMat);
centerArbor.position.set(0, 4.2, 0);
addPart(centerArbor, 'center_arbor', { dir: [0.6, -0.4, -0.6] });

const thirdArbor = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 4.6, 16), polishedSteelMat);
thirdArbor.position.set(thirdPos.x, 1.9, thirdPos.y);
addPart(thirdArbor, 'third_arbor', { dir: [0.9, -0.3, 0.2] });

const fourthArbor = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 4.8, 16), polishedSteelMat);
fourthArbor.position.set(fourthPos.x, 2.0, fourthPos.y);
addPart(fourthArbor, 'fourth_arbor', { dir: [1, -0.3, 0.2] });

const escapeArbor = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 4.4, 16), polishedSteelMat);
escapeArbor.position.set(escapePos.x, 1.85, escapePos.y);
addPart(escapeArbor, 'escape_arbor', { dir: [0.8, -0.2, -0.5] });

const minuteArbor = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 5.2, 16), polishedSteelMat);
minuteArbor.position.set(minuteWheelPos.x, 2.6, minuteWheelPos.y);
addPart(minuteArbor, 'minute_arbor', { dir: [-0.7, -0.2, 0.6] });

// -----------------------------------------------------------------------------
// Build: going train wheels and pinions
// -----------------------------------------------------------------------------
const wheelCommon: GearOpts = {
  addendum: 0.18,
  dedendum: 0.22
};
const pinionCommon: GearOpts = {
  centerHole: 0.34,
  addendum: 0.14,
  dedendum: 0.2,
  toothTipFrac: 0.28,
  toothRootFrac: 0.7
};

const centerWheel = addGear(
  'center_wheel',
  TEETH.center,
  MODULE,
  Y.centerWheel,
  centerPos,
  0.32,
  { ...wheelCommon, windows: 5, centerHole: 0.36, hubR: 1.9, spokeW: 0.85 },
  steelWheelMat,
  phaseA(phiCT),
  [0.1, 1, 0.4],
  0.035
);
centerWheel.userData = {
  teeth: TEETH.center,
  pinion: TEETH.centerPinion,
  radius: RAD.center,
  pinionRadius: RAD.centerPinion
};

const centerPinion = addGear(
  'center_pinion',
  TEETH.centerPinion,
  MODULE,
  Y.centerPinion,
  centerPos,
  0.8,
  pinionCommon,
  pinionMat,
  phaseB(phiBC, TEETH.centerPinion),
  [-0.3, -0.7, 0.6],
  0.025
);

const thirdWheel = addGear(
  'third_wheel',
  TEETH.third,
  MODULE,
  Y.thirdWheel,
  thirdPos,
  0.32,
  { ...wheelCommon, windows: 5, centerHole: 0.36, hubR: 1.8, spokeW: 0.8 },
  steelWheelMat,
  phaseA(phiTF),
  [0.6, 1, 0.6],
  0.035
);
thirdWheel.userData = {
  teeth: TEETH.third,
  pinion: TEETH.thirdPinion,
  radius: RAD.third,
  pinionRadius: RAD.thirdPinion
};

const thirdPinion = addGear(
  'third_pinion',
  TEETH.thirdPinion,
  MODULE,
  Y.thirdPinion,
  thirdPos,
  0.8,
  pinionCommon,
  pinionMat,
  phaseB(phiCT, TEETH.thirdPinion),
  [0.2, -0.8, 0.8],
  0.025
);

const fourthWheel = addGear(
  'fourth_wheel',
  TEETH.fourth,
  MODULE,
  Y.fourthWheel,
  fourthPos,
  0.32,
  { ...wheelCommon, windows: 5, centerHole: 0.36, hubR: 1.9, spokeW: 0.85 },
  steelWheelMat,
  phaseA(phiFE),
  [0.9, 0.8, -0.4],
  0.035
);
fourthWheel.userData = {
  teeth: TEETH.fourth,
  pinion: TEETH.fourthPinion,
  radius: RAD.fourth,
  pinionRadius: RAD.fourthPinion
};

const fourthPinion = addGear(
  'fourth_pinion',
  TEETH.fourthPinion,
  MODULE,
  Y.fourthPinion,
  fourthPos,
  0.75,
  pinionCommon,
  pinionMat,
  phaseB(phiTF, TEETH.fourthPinion),
  [0.6, -0.7, -0.3],
  0.025
);

const escapeWheel = addGear(
  'escape_wheel',
  TEETH.escape,
  MODULE,
  Y.escapeWheel,
  escapePos,
  0.28,
  { ...wheelCommon, windows: 4, centerHole: 0.28, hubR: 0.42, rimInner: 0.96, spokeW: 0.14 },
  steelWheelMat,
  0,
  [0.4, 1, -0.7],
  0.025
);
escapeWheel.userData = {
  teeth: TEETH.escape,
  pinion: TEETH.escapePinion,
  radius: RAD.escape,
  pinionRadius: RAD.escapePinion
};

const escapePinion = addGear(
  'escape_pinion',
  TEETH.escapePinion,
  MODULE,
  Y.escapePinion,
  escapePos,
  0.65,
  { ...pinionCommon, centerHole: 0.3 },
  pinionMat,
  phaseB(phiFE, TEETH.escapePinion),
  [0.3, -0.6, -0.8],
  0.025
);

// -----------------------------------------------------------------------------
// Build: motion works
// -----------------------------------------------------------------------------
const cannonPinion = addGear(
  'cannon_pinion',
  TEETH.cannon,
  MODULE,
  Y.cannon,
  centerPos,
  0.7,
  { centerHole: 0.42, addendum: 0.15, dedendum: 0.2, toothTipFrac: 0.3, toothRootFrac: 0.7 },
  pinionMat,
  phaseA(phiM),
  [-0.2, 0.8, 0.5],
  0.025
);
cannonPinion.userData = {
  teeth: TEETH.cannon,
  pinion: TEETH.minutePinion,
  radius: RAD.cannon,
  pinionRadius: RAD.minutePinion
};
const cannonTube = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.38, 2.3, 18), polishedSteelMat);
cannonTube.name = unique('cannon_tube');
cannonTube.position.set(0, 0.9, 0);
cannonTube.castShadow = true;
cannonTube.receiveShadow = true;
cannonPinion.add(cannonTube);

const minuteWheel = addGear(
  'minute_wheel',
  TEETH.minuteWheel,
  MODULE,
  Y.minuteWheel,
  minuteWheelPos,
  0.32,
  { ...wheelCommon, windows: 4, centerHole: 0.34, hubR: 0.78, spokeW: 0.34 },
  steelWheelMat,
  phaseB(phiM, TEETH.minuteWheel),
  [-0.8, 0.7, 0.6],
  0.03
);
minuteWheel.userData = {
  teeth: TEETH.minuteWheel,
  pinion: TEETH.minutePinion,
  radius: RAD.minuteWheel,
  pinionRadius: RAD.minutePinion
};

const minutePinion = addGear(
  'minute_pinion',
  TEETH.minutePinion,
  MODULE,
  Y.minutePinion,
  minuteWheelPos,
  0.6,
  { centerHole: 0.3, addendum: 0.14, dedendum: 0.2, toothTipFrac: 0.28, toothRootFrac: 0.7 },
  pinionMat,
  phaseA(phiMH),
  [-0.6, 1.0, 0.3],
  0.025
);

const hourWheel = addGear(
  'hour_wheel',
  TEETH.hourWheel,
  MODULE,
  Y.hourWheel,
  centerPos,
  0.32,
  { ...wheelCommon, windows: 5, centerHole: 0.5, hubR: 0.88, spokeW: 0.38 },
  steelWheelMat,
  phaseB(phiMH, TEETH.hourWheel),
  [0.2, 1.1, 0.1],
  0.03
);
hourWheel.userData = {
  teeth: TEETH.hourWheel,
  pinion: TEETH.minutePinion,
  radius: RAD.hourWheel,
  pinionRadius: RAD.minutePinion
};

// -----------------------------------------------------------------------------
// Build: pallet fork
// -----------------------------------------------------------------------------
const forkBodyShape = ribbonShape([
  { x: -4.0, z: 0, r: 0.2 },
  { x: -2.8, z: 0, r: 0.28 },
  { x: 0, z: 0, r: 0.62 },
  { x: 2.8, z: 0, r: 0.28 },
  { x: 4.15, z: 0, r: 0.2 }
]);
const forkBodyGeo = flatExtrude(forkBodyShape, 0.42, 0.035, true);
const palletFork = new THREE.Mesh(forkBodyGeo, steelWheelMat);
palletFork.position.set(forkPivot.x, Y.fork, forkPivot.y);

const palletFrame = new THREE.Mesh(new THREE.BoxGeometry(0.35, 0.28, 2.1), steelWheelMat);
palletFrame.position.set(-3.9, 0, 0);
palletFork.add(palletFrame);
palletFrame.name = unique('pallet_frame');
palletFrame.castShadow = true;
palletFrame.receiveShadow = true;

const palletStoneA = new THREE.Mesh(new THREE.BoxGeometry(0.44, 0.36, 0.32), rubyMat);
palletStoneA.position.set(-3.92, 0, 0.85);
palletStoneA.name = unique('pallet_stone_a');
palletFork.add(palletStoneA);
palletStoneA.castShadow = false;

const palletStoneB = new THREE.Mesh(new THREE.BoxGeometry(0.44, 0.36, 0.32), rubyMat);
palletStoneB.position.set(-3.92, 0, -0.85);
palletStoneB.name = unique('pallet_stone_b');
palletFork.add(palletStoneB);
palletStoneB.castShadow = false;

const hornA = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.26, 0.2), steelWheelMat);
hornA.position.set(4.05, 0, 0.36);
hornA.rotation.y = 0.45;
hornA.name = unique('fork_horn_a');
palletFork.add(hornA);
hornA.castShadow = true;

const hornB = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.26, 0.2), steelWheelMat);
hornB.position.set(4.05, 0, -0.36);
hornB.rotation.y = -0.45;
hornB.name = unique('fork_horn_b');
palletFork.add(hornB);
hornB.castShadow = true;

addPart(palletFork, 'pallet_fork', {
  anchor: new THREE.Vector3(forkPivot.x, Y.fork, forkPivot.y),
  dir: [0.5, 0.8, -0.6]
});

// -----------------------------------------------------------------------------
// Build: balance wheel, hairspring, stud
// -----------------------------------------------------------------------------
const balanceRimShape = circleShape(5.15, 4.62);
const balanceRimGeo = flatExtrude(balanceRimShape, 0.85, 0.06, true);
const balanceWheel = new THREE.Mesh(balanceRimGeo, balanceMat);
balanceWheel.position.set(balancePos.x, Y.balanceRing, balancePos.y);

for (let i = 0; i < 3; i++) {
  const spokeGeo = new THREE.BoxGeometry(4.0, 0.62, 0.58);
  spokeGeo.translate(2.6, 0, 0);
  const spoke = childMesh(balanceWheel, `balance_spoke_${i + 1}`, spokeGeo, balanceMat);
  spoke.rotation.y = (i * Math.PI * 2) / 3;
}

const balanceHub = childMesh(
  balanceWheel,
  'balance_hub',
  new THREE.CylinderGeometry(0.8, 0.8, 0.95, 24),
  balanceMat
);

const balanceStaff = childMesh(
  balanceWheel,
  'balance_staff',
  new THREE.CylinderGeometry(0.3, 0.3, 7.0, 16),
  polishedSteelMat,
  0,
  -1.2,
  0
);

const balanceRoller = childMesh(
  balanceWheel,
  'balance_roller',
  new THREE.CylinderGeometry(0.95, 0.95, 0.22, 24),
  polishedSteelMat,
  0,
  -2.8,
  0
);

const bToP = new THREE.Vector2(forkPivot.x - balancePos.x, forkPivot.y - balancePos.y);
bToP.normalize();
const impulsePin = childMesh(
  balanceWheel,
  'impulse_pin',
  new THREE.CylinderGeometry(0.16, 0.16, 0.5, 10),
  rubyMat,
  bToP.x * 0.82,
  -2.8,
  bToP.y * 0.82
);
impulsePin.castShadow = false;

for (let i = 0; i < 12; i++) {
  const a = (i / 12) * Math.PI * 2;
  const screwGeo = new THREE.CylinderGeometry(0.15, 0.15, 0.55, 10);
  screwGeo.rotateZ(Math.PI / 2);
  const s = childMesh(
    balanceWheel,
    `balance_screw_${i + 1}`,
    screwGeo,
    bluedMat,
    Math.cos(a) * 5.02,
    0,
    Math.sin(a) * 5.02
  );
  s.rotation.y = -a;
}

addPart(balanceWheel, 'balance_wheel', {
  anchor: new THREE.Vector3(balancePos.x, Y.balanceRing, balancePos.y),
  dir: [1, 0.9, 0.6]
});

const hairspringGeo = flatExtrude(spiralShape(0.62, 4.12, 6, 0.09), 0.12, 0, true);
const hairspring = new THREE.Mesh(hairspringGeo, bluedMat);
hairspring.position.set(balancePos.x, Y.hairspring, balancePos.y);
addPart(hairspring, 'hairspring', {
  anchor: new THREE.Vector3(balancePos.x, Y.hairspring, balancePos.y),
  dir: [0.7, 1.2, 0.8],
  noShadow: true
});

const stud = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 1.2, 16), bluedMat);
stud.position.set(balancePos.x + 4.1, 6.85, balancePos.y);
addPart(stud, 'stud', { dir: [1.1, 0.3, 0.7] });

// -----------------------------------------------------------------------------
// Build: hands
// -----------------------------------------------------------------------------
const hourHandGeo = flatExtrude(handShape(7.6, 1.5, 1.0), 0.16, 0.02, true);
const hourHand = new THREE.Mesh(hourHandGeo, handMat);
hourHand.position.set(0, Y.hourHand, 0);
addPart(hourHand, 'hour_hand', { dir: [-0.4, 1, 0.5] });

const minuteHandGeo = flatExtrude(handShape(11.2, 1.6, 0.85), 0.16, 0.02, true);
const minuteHand = new THREE.Mesh(minuteHandGeo, handMat);
minuteHand.position.set(0, Y.minuteHand, 0);
addPart(minuteHand, 'minute_hand', { dir: [0.4, 1, -0.5] });

const secondHandGeo = flatExtrude(handShape(9.0, 2.0, 0.3), 0.14, 0.018, true);
const secondHand = new THREE.Mesh(secondHandGeo, goldMat);
secondHand.position.set(fourthPos.x, Y.secondHand, fourthPos.y);
addPart(secondHand, 'second_hand', { dir: [0.8, 0.7, -0.3] });

// -----------------------------------------------------------------------------
// Build: jewels 1..17 with golden chatons
// -----------------------------------------------------------------------------
const jewelGeo = new THREE.CylinderGeometry(0.52, 0.52, 0.36, 24, 1);
const chatonGeo = new THREE.TorusGeometry(0.72, 0.14, 12, 32);

interface JewelSpec {
  x: number;
  y: number;
  z: number;
}

const jewelSpecs: JewelSpec[] = [
  { x: barrelPos.x, y: 0.18, z: barrelPos.y },
  { x: barrelPos.x, y: Y.bridgeTop + 0.18, z: barrelPos.y },
  { x: centerPos.x, y: 0.18, z: centerPos.y },
  { x: centerPos.x, y: Y.bridgeTop + 0.18, z: centerPos.y },
  { x: thirdPos.x, y: 0.18, z: thirdPos.y },
  { x: thirdPos.x, y: Y.bridgeTop + 0.18, z: thirdPos.y },
  { x: fourthPos.x, y: 0.18, z: fourthPos.y },
  { x: fourthPos.x, y: Y.bridgeTop + 0.18, z: fourthPos.y },
  { x: escapePos.x, y: 0.18, z: escapePos.y },
  { x: escapePos.x, y: Y.bridgeTop + 0.18, z: escapePos.y },
  { x: balancePos.x, y: 0.18, z: balancePos.y },
  { x: balancePos.x, y: Y.cockTop + 0.18, z: balancePos.y },
  { x: forkPivot.x, y: 0.18, z: forkPivot.y },
  { x: forkPivot.x, y: Y.bridgeTop + 0.18, z: forkPivot.y },
  { x: minuteWheelPos.x, y: 0.18, z: minuteWheelPos.y },
  { x: minuteWheelPos.x, y: Y.motionBridgeTop + 0.18, z: minuteWheelPos.y },
  { x: crownWheelPos.x, y: Y.bridgeTop + 0.18, z: crownWheelPos.y }
];

for (let i = 0; i < jewelSpecs.length; i++) {
  const j = jewelSpecs[i];
  const jewel = new THREE.Mesh(jewelGeo, rubyMat);
  jewel.position.set(j.x, j.y, j.z);
  const chaton = new THREE.Mesh(chatonGeo, goldMat);
  chaton.name = unique(`chaton_${i + 1}`);
  chaton.rotation.x = Math.PI / 2;
  chaton.position.y = -0.12;
  jewel.add(chaton);
  addPart(jewel, `jewel_${i + 1}`, {});
  jewel.castShadow = false;
  jewel.receiveShadow = false;
  chaton.castShadow = true;
  chaton.receiveShadow = true;
}

// -----------------------------------------------------------------------------
// Build: screws and pillars
// -----------------------------------------------------------------------------
const screwGeo = new THREE.CylinderGeometry(0.55, 0.55, 0.28, 24, 1);

function addScrew(index: number, x: number, surfaceY: number, z: number): void {
  const screw = new THREE.Mesh(screwGeo, [bluedMat, screwTopMat, bluedMat]);
  screw.position.set(x, surfaceY + 0.14, z);
  screw.rotation.y = index * 1.137;
  addPart(screw, `screw_${index}`, {
    anchor: new THREE.Vector3(x, surfaceY, z)
  });
}

function addPillar(index: number, x: number, z: number, height: number, radius: number): void {
  const pillar = new THREE.Mesh(new THREE.CylinderGeometry(radius, radius, height, 20), barrelMat);
  pillar.position.set(x, height * 0.5, z);
  addPart(pillar, `pillar_${index}`, {
    anchor: new THREE.Vector3(x, height * 0.5, z)
  });
}

interface ScrewSpec {
  x: number;
  z: number;
  surface: number;
  pillarHeight?: number;
  pillarRadius?: number;
}

const screwSpecs: ScrewSpec[] = [
  { x: -14.2, z: 1.2, surface: Y.bridgeTop, pillarHeight: 3.55, pillarRadius: 0.9 },
  { x: -11.5, z: -1.7, surface: Y.bridgeTop, pillarHeight: 3.55, pillarRadius: 0.9 },
  { x: 3.0, z: 3.4, surface: Y.bridgeTop, pillarHeight: 3.55, pillarRadius: 0.9 },
  { x: 9.8, z: 1.2, surface: Y.bridgeTop, pillarHeight: 3.55, pillarRadius: 0.9 },
  { x: 0.2, z: -2.7, surface: Y.bridgeTop, pillarHeight: 3.55, pillarRadius: 0.9 },
  { x: 5.0, z: 3.3, surface: Y.bridgeTop, pillarHeight: 3.55, pillarRadius: 0.9 },
  { x: 15.3, z: 4.0, surface: Y.cockTop, pillarHeight: 6.85, pillarRadius: 1.05 },
  { x: -3.9, z: 3.5, surface: Y.motionBridgeTop },
  { x: 15.8, z: -7.0, surface: 0 },
  { x: -7.0, z: 15.5, surface: 0 },
  { x: -16.8, z: 5.0, surface: 0 },
  { x: 10.5, z: 14.5, surface: 0 },
  { x: 2.0, z: 17.0, surface: 0 }
];

let pillarCounter = 0;
for (let i = 0; i < screwSpecs.length; i++) {
  const s = screwSpecs[i];
  addScrew(i + 1, s.x, s.surface, s.z);
  if (s.pillarHeight !== undefined) {
    pillarCounter++;
    addPillar(pillarCounter, s.x, s.z, s.pillarHeight, s.pillarRadius ?? 0.9);
  }
}

// -----------------------------------------------------------------------------
// Simulation / animation
// -----------------------------------------------------------------------------
let simTime = 0;
let explodeCurrent = 0;
let explodeTarget = 0;
const EXPLODE_SCALE = 12.5;

function computeState(t: number): {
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
} {
  const k = Math.floor(5 * t);
  const tau = k / 5;
  const fourth = (2 * Math.PI * tau) / 60;
  const third = (-fourth * TEETH.fourthPinion) / TEETH.third;
  const center = (2 * Math.PI * tau) / 3600;
  const barrel = (-center * TEETH.centerPinion) / TEETH.barrel;
  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = (-k * 2 * Math.PI) / 30;
  return {
    t,
    balance,
    pallet,
    escape,
    fourth,
    third,
    center,
    barrel,
    second: fourth,
    minute: center,
    hour: center / 12
  };
}

function applyPose(): void {
  const st = computeState(simTime);

  barrelMesh.rotation.y = st.barrel;
  mainspring.rotation.y = st.barrel;

  centerWheel.rotation.y = st.center;
  centerPinion.rotation.y = st.center;

  thirdWheel.rotation.y = st.third;
  thirdPinion.rotation.y = st.third;

  fourthWheel.rotation.y = st.fourth;
  fourthPinion.rotation.y = st.fourth;

  escapeWheel.rotation.y = st.escape;
  escapePinion.rotation.y = st.escape;

  cannonPinion.rotation.y = st.center;
  const minuteWheelAngleNow = (-st.center * TEETH.cannon) / TEETH.minuteWheel;
  minuteWheel.rotation.y = minuteWheelAngleNow;
  minutePinion.rotation.y = minuteWheelAngleNow;
  hourWheel.rotation.y = st.hour;

  palletFork.rotation.y = forkBaseRot + st.pallet;
  balanceWheel.rotation.y = st.balance;

  secondHand.rotation.y = -st.second;
  minuteHand.rotation.y = -st.minute;
  hourHand.rotation.y = -st.hour;

  const breath = Math.sin(2 * Math.PI * 2.5 * simTime);
  const s = 1 + 0.034 * breath;
  hairspring.scale.set(s, 1, s);
}

function applyExplosion(): void {
  for (const meta of partMetas) {
    meta.obj.position.copy(meta.base).addScaledVector(meta.dir, explodeCurrent * EXPLODE_SCALE);
  }
}

function explodeTo(f: number): void {
  const v = Math.max(0, Math.min(1, f));
  explodeCurrent = v;
  explodeTarget = v;
  applyExplosion();
}

function toggleExplode(): void {
  explodeTarget = explodeTarget > 0.5 ? 0 : 1;
}

applyPose();
applyExplosion();

const watch: any = {
  parts,
  paused: false,
  reset: (): void => {
    simTime = 0;
    applyPose();
  },
  step: (dt: number): void => {
    simTime += dt;
    applyPose();
  },
  state: () => computeState(simTime),
  explode: explodeTo
};

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__watch = watch;
(window as any).__ready = false;

// -----------------------------------------------------------------------------
// DOM labels + UI button
// -----------------------------------------------------------------------------
const labelContainer = document.createElement('div');
labelContainer.style.position = 'fixed';
labelContainer.style.left = '0';
labelContainer.style.top = '0';
labelContainer.style.width = '100%';
labelContainer.style.height = '100%';
labelContainer.style.pointerEvents = 'none';
labelContainer.style.zIndex = '10';
document.body.appendChild(labelContainer);

interface LabelDef {
  part: string;
  text: string;
  offset: [number, number, number];
}

const labelDefs: LabelDef[] = [
  { part: 'mainspring_barrel', text: 'mainspring barrel', offset: [-1.0, 2.6, 2.0] },
  { part: 'ratchet_wheel', text: 'ratchet wheel', offset: [-2.0, 1.5, 0.0] },
  { part: 'center_wheel', text: 'center wheel', offset: [-1.0, 1.25, 0.0] },
  { part: 'third_wheel', text: 'third wheel', offset: [2.0, 1.25, 1.5] },
  { part: 'fourth_wheel', text: 'fourth wheel', offset: [2.0, 1.25, -1.0] },
  { part: 'escape_wheel', text: 'escape wheel', offset: [0.0, 1.4, -1.2] },
  { part: 'pallet_fork', text: 'pallet fork', offset: [1.5, 1.5, -1.5] },
  { part: 'balance_wheel', text: 'balance wheel', offset: [0.0, 2.3, 1.0] },
  { part: 'hairspring', text: 'hairspring', offset: [-1.0, 0.8, 1.0] },
  { part: 'crown_wheel', text: 'crown wheel', offset: [-2.0, 1.2, -1.0] },
  { part: 'minute_wheel', text: 'motion works', offset: [-3.0, 1.2, 1.0] },
  { part: 'hour_hand', text: 'hour hand', offset: [2.0, 0.8, 0.0] },
  { part: 'minute_hand', text: 'minute hand', offset: [-2.0, 0.8, 0.0] },
  { part: 'second_hand', text: 'seconds', offset: [1.5, 0.9, 0.0] },
  { part: 'main_plate', text: 'main plate · perlage', offset: [0.0, -0.6, 16.0] },
  { part: 'crown', text: 'crown', offset: [1.0, 1.2, 0.0] },
  { part: 'train_bridge', text: 'Geneva-striped bridge', offset: [3.0, 1.2, 3.0] }
];

interface LabelRuntime {
  meta: PartMeta;
  div: HTMLDivElement;
  offset: THREE.Vector3;
}

const labels: LabelRuntime[] = [];
const labelVec = new THREE.Vector3();

for (const def of labelDefs) {
  const meta = metaByName.get(def.part);
  if (!meta) continue;
  const div = document.createElement('div');
  div.textContent = def.text;
  div.style.position = 'absolute';
  div.style.transform = 'translate(-50%, -50%)';
  div.style.padding = '1px 5px';
  div.style.borderRadius = '3px';
  div.style.background = 'rgba(4,5,7,0.46)';
  div.style.border = '1px solid rgba(255,235,190,0.12)';
  div.style.color = 'rgba(255,242,210,0.9)';
  div.style.fontSize = '9.5px';
  div.style.letterSpacing = '0.045em';
  div.style.textTransform = 'uppercase';
  div.style.whiteSpace = 'nowrap';
  div.style.pointerEvents = 'none';
  div.style.userSelect = 'none';
  div.style.textShadow = '0 1px 2px rgba(0,0,0,0.8)';
  labelContainer.appendChild(div);
  labels.push({
    meta,
    div,
    offset: new THREE.Vector3(def.offset[0], def.offset[1], def.offset[2])
  });
}

function updateLabels(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  for (const l of labels) {
    labelVec.copy(l.meta.anchor).add(l.offset);
    labelVec.x += l.meta.obj.position.x - l.meta.base.x;
    labelVec.y += l.meta.obj.position.y - l.meta.base.y;
    labelVec.z += l.meta.obj.position.z - l.meta.base.z;
    labelVec.project(camera);
    if (labelVec.z < -1 || labelVec.z > 1) {
      l.div.style.display = 'none';
      continue;
    }
    const sx = (labelVec.x * 0.5 + 0.5) * w;
    const sy = (-labelVec.y * 0.5 + 0.5) * h;
    if (sx < -80 || sx > w + 80 || sy < -40 || sy > h + 40) {
      l.div.style.display = 'none';
      continue;
    }
    l.div.style.display = 'block';
    l.div.style.left = `${sx.toFixed(1)}px`;
    l.div.style.top = `${sy.toFixed(1)}px`;
  }
}

const explodeBtn = document.createElement('button');
explodeBtn.textContent = 'Explode (E)';
explodeBtn.style.position = 'fixed';
explodeBtn.style.right = '18px';
explodeBtn.style.bottom = '18px';
explodeBtn.style.zIndex = '30';
explodeBtn.style.padding = '9px 14px';
explodeBtn.style.borderRadius = '7px';
explodeBtn.style.border = '1px solid rgba(255,235,190,0.24)';
explodeBtn.style.background = 'rgba(16,18,24,0.8)';
explodeBtn.style.color = 'rgba(255,240,208,0.92)';
explodeBtn.style.fontSize = '12px';
explodeBtn.style.letterSpacing = '0.08em';
explodeBtn.style.textTransform = 'uppercase';
explodeBtn.style.cursor = 'pointer';
explodeBtn.style.backdropFilter = 'blur(4px)';
explodeBtn.addEventListener('click', () => {
  toggleExplode();
});
document.body.appendChild(explodeBtn);

window.addEventListener('keydown', (ev: KeyboardEvent) => {
  if (ev.repeat) return;
  if (ev.key === 'e' || ev.key === 'E') {
    toggleExplode();
  }
});

// -----------------------------------------------------------------------------
// Post-processing: soft macro depth of field
// -----------------------------------------------------------------------------
const composer = new EffectComposer(renderer);
composer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
composer.setSize(window.innerWidth, window.innerHeight);
composer.addPass(new RenderPass(scene, camera));

const bokehPass = new BokehPass(scene, camera, {
  focus: camera.position.distanceTo(controls.target),
  aperture: 0.00014,
  maxblur: 0.006
});
composer.addPass(bokehPass);
composer.addPass(new OutputPass());

function updateBokeh(): void {
  const bAny: any = bokehPass;
  const uniforms = bAny.uniforms ?? (bAny.material && bAny.material.uniforms);
  if (!uniforms) return;
  if (uniforms.focus) uniforms.focus.value = camera.position.distanceTo(controls.target);
  if (uniforms.aspect) uniforms.aspect.value = camera.aspect;
  if (uniforms.nearClip) uniforms.nearClip.value = camera.near;
  if (uniforms.farClip) uniforms.farClip.value = camera.far;
}

// -----------------------------------------------------------------------------
// Resize
// -----------------------------------------------------------------------------
function onResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  renderer.setPixelRatio(dpr);
  renderer.setSize(w, h);
  composer.setPixelRatio(dpr);
  composer.setSize(w, h);
  updateBokeh();
}
window.addEventListener('resize', onResize);
onResize();

// -----------------------------------------------------------------------------
// Render loop
// -----------------------------------------------------------------------------
const clock = new THREE.Clock();
let firstFrame = true;

renderer.setAnimationLoop(() => {
  const rawDelta = clock.getDelta();
  if (!watch.paused) {
    watch.step(Math.min(rawDelta, 1 / 30));
  }

  const animDelta = Math.min(rawDelta, 0.1);
  const diff = explodeTarget - explodeCurrent;
  if (Math.abs(diff) > 1e-4) {
    explodeCurrent += diff * Math.min(1, animDelta * 3.4);
    if (Math.abs(explodeTarget - explodeCurrent) < 1e-4) {
      explodeCurrent = explodeTarget;
    }
    applyExplosion();
  }

  explodeBtn.textContent = explodeTarget > 0.5 ? 'Assemble (E)' : 'Explode (E)';

  controls.update();
  updateBokeh();
  updateLabels();
  composer.render();

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});
```