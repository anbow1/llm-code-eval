```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

// -----------------------------------------------------------------------------
// Basic scene / renderer
// -----------------------------------------------------------------------------

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#050607';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050607);
scene.fog = new THREE.FogExp2(0x050607, 0.006);

const camera = new THREE.PerspectiveCamera(35, window.innerWidth / window.innerHeight, 0.1, 400);
camera.position.set(0, 34, 44);
camera.lookAt(0, 2.0, 0);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2.0, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.075;
controls.minDistance = 12;
controls.maxDistance = 150;
controls.maxPolarAngle = Math.PI * 0.58;
controls.update();

// Environment map for realistic metal reflections.
const pmrem = new THREE.PMREMGenerator(renderer);
const roomEnv = new RoomEnvironment();
const envRT = pmrem.fromScene(roomEnv, 0.035);
scene.environment = envRT.texture;
(roomEnv as any).dispose?.();
pmrem.dispose();

// -----------------------------------------------------------------------------
// Procedural textures (no external assets)
// -----------------------------------------------------------------------------

function makeCanvas(size: number): { canvas: HTMLCanvasElement; ctx: CanvasRenderingContext2D } {
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');
  return { canvas, ctx };
}

const maxAniso = renderer.capabilities.getMaxAnisotropy();

function makePerlageTexture(): THREE.CanvasTexture {
  const S = 1024;
  const { canvas, ctx } = makeCanvas(S);
  ctx.fillStyle = '#b9b9b9';
  ctx.fillRect(0, 0, S, S);

  const step = 64;
  for (let row = -2; row < S / step + 2; row++) {
    for (let col = -2; col < S / step + 2; col++) {
      const x = col * step + (row % 2 === 0 ? 0 : step * 0.5);
      const y = row * step;
      const r = step * 0.78;
      const g = ctx.createRadialGradient(x - r * 0.22, y - r * 0.22, 1, x, y, r);
      g.addColorStop(0, 'rgba(255,255,255,0.95)');
      g.addColorStop(0.18, 'rgba(225,225,225,0.82)');
      g.addColorStop(0.58, 'rgba(150,150,150,0.30)');
      g.addColorStop(0.88, 'rgba(70,70,70,0.65)');
      g.addColorStop(1, 'rgba(30,30,30,0.25)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();

      ctx.strokeStyle = 'rgba(255,255,255,0.18)';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.arc(x, y, r * 0.88, 0.2, Math.PI * 1.45);
      ctx.stroke();
    }
  }

  // Subtle grain
  for (let i = 0; i < 5000; i++) {
    const x = Math.random() * S;
    const y = Math.random() * S;
    ctx.fillStyle = `rgba(255,255,255,${Math.random() * 0.045})`;
    ctx.fillRect(x, y, 1, 1);
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2.0, 2.0);
  tex.anisotropy = maxAniso;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeGenevaTexture(): THREE.CanvasTexture {
  const S = 1024;
  const { canvas, ctx } = makeCanvas(S);
  ctx.fillStyle = '#9b9b9b';
  ctx.fillRect(0, 0, S, S);

  const stripeCount = 10;
  const stripeW = S / stripeCount;
  ctx.save();
  ctx.translate(S / 2, S / 2);
  ctx.rotate(-Math.PI / 4);
  ctx.translate(-S * 1.5, -S * 1.5);

  for (let i = 0; i < stripeCount * 5; i++) {
    const x = i * stripeW;
    const g = ctx.createLinearGradient(x, 0, x + stripeW, 0);
    g.addColorStop(0.0, 'rgba(80,80,80,0.70)');
    g.addColorStop(0.10, 'rgba(248,248,248,0.95)');
    g.addColorStop(0.23, 'rgba(205,205,205,0.78)');
    g.addColorStop(0.48, 'rgba(120,120,120,0.65)');
    g.addColorStop(0.76, 'rgba(225,225,225,0.82)');
    g.addColorStop(0.92, 'rgba(250,250,250,0.96)');
    g.addColorStop(1.0, 'rgba(70,70,70,0.70)');
    ctx.fillStyle = g;
    ctx.fillRect(x, 0, stripeW * 0.94, S * 3);
  }
  ctx.restore();

  // Fine polishing lines
  ctx.save();
  ctx.globalAlpha = 0.09;
  ctx.strokeStyle = '#ffffff';
  ctx.lineWidth = 1;
  for (let i = 0; i < 160; i++) {
    ctx.beginPath();
    ctx.moveTo(-S, i * 17 - S);
    ctx.lineTo(S * 2, i * 17 - S + S * 0.6);
    ctx.stroke();
  }
  ctx.restore();

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(0.18, 0.18);
  tex.anisotropy = maxAniso;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeEngravingTexture(): THREE.CanvasTexture {
  const W = 2048;
  const H = 256;
  const canvas = document.createElement('canvas');
  canvas.width = W;
  canvas.height = H;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');
  ctx.clearRect(0, 0, W, H);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = 'bold 86px Arial, Helvetica, sans-serif';

  // Dark cut with a slight light lower edge to suggest engraving.
  ctx.fillStyle = 'rgba(30,20,8,0.92)';
  ctx.fillText('UNITAS 6497  17 JEWELS  SWISS MADE', W / 2 + 2, H / 2 + 3);
  ctx.fillStyle = 'rgba(255,240,190,0.42)';
  ctx.fillText('UNITAS 6497  17 JEWELS  SWISS MADE', W / 2, H / 2);

  const tex = new THREE.CanvasTexture(canvas);
  tex.anisotropy = maxAniso;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

const perlageTex = makePerlageTexture();
const genevaTex = makeGenevaTexture();
const engravingTex = makeEngravingTexture();

// -----------------------------------------------------------------------------
// Materials
// -----------------------------------------------------------------------------

const rhodiumMat = new THREE.MeshPhysicalMaterial({
  color: 0xd4d6d8,
  map: genevaTex,
  bumpMap: genevaTex,
  bumpScale: 0.022,
  metalness: 0.98,
  roughness: 0.24,
  clearcoat: 0.24,
  clearcoatRoughness: 0.16,
  envMapIntensity: 1.35,
});

const giltBridgeMat = new THREE.MeshPhysicalMaterial({
  color: 0xd6b26a,
  map: genevaTex,
  bumpMap: genevaTex,
  bumpScale: 0.022,
  metalness: 0.98,
  roughness: 0.25,
  clearcoat: 0.25,
  clearcoatRoughness: 0.15,
  envMapIntensity: 1.35,
});

const polishedEdgeMat = new THREE.MeshPhysicalMaterial({
  color: 0xf0e4c8,
  metalness: 1.0,
  roughness: 0.08,
  clearcoat: 0.5,
  clearcoatRoughness: 0.05,
  envMapIntensity: 1.5,
});

const plateMat = new THREE.MeshPhysicalMaterial({
  color: 0xc8a765,
  map: perlageTex,
  bumpMap: perlageTex,
  bumpScale: 0.035,
  metalness: 0.98,
  roughness: 0.30,
  clearcoat: 0.16,
  clearcoatRoughness: 0.22,
  envMapIntensity: 1.22,
});

const steelMat = new THREE.MeshPhysicalMaterial({
  color: 0xdfe3e6,
  metalness: 1.0,
  roughness: 0.14,
  clearcoat: 0.35,
  clearcoatRoughness: 0.08,
  envMapIntensity: 1.55,
});

const darkSteelMat = new THREE.MeshPhysicalMaterial({
  color: 0x9aa0a5,
  metalness: 1.0,
  roughness: 0.24,
  clearcoat: 0.2,
  envMapIntensity: 1.35,
});

const bluedSteelMat = new THREE.MeshPhysicalMaterial({
  color: 0x1b4f9d,
  metalness: 1.0,
  roughness: 0.16,
  clearcoat: 0.55,
  clearcoatRoughness: 0.08,
  envMapIntensity: 1.65,
});

const darkBluedMat = new THREE.MeshPhysicalMaterial({
  color: 0x142b55,
  metalness: 1.0,
  roughness: 0.22,
  clearcoat: 0.45,
  clearcoatRoughness: 0.10,
  envMapIntensity: 1.35,
});

const goldMat = new THREE.MeshPhysicalMaterial({
  color: 0xdca94e,
  metalness: 1.0,
  roughness: 0.12,
  clearcoat: 0.35,
  clearcoatRoughness: 0.06,
  envMapIntensity: 1.6,
});

const rubyMat = new THREE.MeshPhysicalMaterial({
  color: 0xd20d2e,
  metalness: 0.0,
  roughness: 0.035,
  transmission: 0.35,
  thickness: 1.2,
  ior: 1.76,
  transparent: true,
  opacity: 0.94,
  clearcoat: 1.0,
  clearcoatRoughness: 0.02,
  envMapIntensity: 1.9,
});

const mainspringMat = new THREE.MeshPhysicalMaterial({
  color: 0x173f85,
  metalness: 1.0,
  roughness: 0.20,
  clearcoat: 0.4,
  clearcoatRoughness: 0.1,
  envMapIntensity: 1.45,
});

const slotMat = new THREE.MeshStandardMaterial({
  color: 0x050608,
  metalness: 0.35,
  roughness: 0.44,
});

// -----------------------------------------------------------------------------
// Geometry helpers
// -----------------------------------------------------------------------------

const MODULE = 0.1;

function polar(v: THREE.Vector2, r: number, angleDeg: number): THREE.Vector2 {
  const a = THREE.MathUtils.degToRad(angleDeg);
  return new THREE.Vector2(v.x + Math.cos(a) * r, v.y + Math.sin(a) * r);
}

function gearShape(teeth: number, pitchRadius: number, moduleSize: number, spokes: number, spokeInner?: number): THREE.Shape {
  const rootR = Math.max(0.05, pitchRadius - 1.22 * moduleSize);
  const tipR = pitchRadius + moduleSize;
  const step = (Math.PI * 2) / teeth;
  const shape = new THREE.Shape();

  const toothHalfTip = 0.115;
  const toothHalfBase = 0.26;
  const rootHalf = 0.5;

  const pts: THREE.Vector2[] = [];
  for (let i = 0; i < teeth; i++) {
    const c = i * step;
    const push = (ang: number, r: number) => {
      pts.push(new THREE.Vector2(Math.cos(ang) * r, Math.sin(ang) * r));
    };
    push(c - rootHalf * step, rootR);
    push(c - toothHalfBase * step, rootR + moduleSize * 0.18);
    push(c - toothHalfTip * step, tipR);
    push(c + toothHalfTip * step, tipR);
    push(c + toothHalfBase * step, rootR + moduleSize * 0.18);
    push(c + rootHalf * step, rootR);
  }

  shape.moveTo(pts[0].x, pts[0].y);
  for (let i = 1; i < pts.length; i++) shape.lineTo(pts[i].x, pts[i].y);
  shape.closePath();

  if (spokes > 0 && pitchRadius > 1.2) {
    const hubR = spokeInner ?? Math.max(moduleSize * 5.0, pitchRadius * 0.17);
    const holeOuter = rootR - moduleSize * 0.8;
    if (holeOuter > hubR + 0.08) {
      const spokeStep = (Math.PI * 2) / spokes;
      for (let i = 0; i < spokes; i++) {
        const a0 = i * spokeStep + spokeStep * 0.16;
        const a1 = (i + 1) * spokeStep - spokeStep * 0.16;
        const path = new THREE.Path();
        const N = 5;
        path.moveTo(Math.cos(a0) * hubR, Math.sin(a0) * hubR);
        for (let j = 1; j <= N; j++) {
          const a = a0 + ((a1 - a0) * j) / N;
          path.lineTo(Math.cos(a) * hubR, Math.sin(a) * hubR);
        }
        for (let j = N; j >= 0; j--) {
          const a = a0 + ((a1 - a0) * j) / N;
          path.lineTo(Math.cos(a) * holeOuter, Math.sin(a) * holeOuter);
        }
        path.closePath();
        shape.holes.push(path);
      }
    }
  }
  return shape;
}

function pinionShape(leaves: number, pitchRadius: number, moduleSize: number): THREE.Shape {
  const rootR = Math.max(0.035, pitchRadius - 1.3 * moduleSize);
  const tipR = pitchRadius + moduleSize * 0.95;
  const step = (Math.PI * 2) / leaves;
  const shape = new THREE.Shape();
  const pts: THREE.Vector2[] = [];
  for (let i = 0; i < leaves; i++) {
    const c = i * step;
    const push = (ang: number, r: number) => pts.push(new THREE.Vector2(Math.cos(ang) * r, Math.sin(ang) * r));
    push(c - 0.50 * step, rootR);
    push(c - 0.24 * step, rootR + (tipR - rootR) * 0.20);
    push(c - 0.115 * step, tipR);
    push(c + 0.115 * step, tipR);
    push(c + 0.24 * step, rootR + (tipR - rootR) * 0.20);
    push(c + 0.50 * step, rootR);
  }
  shape.moveTo(pts[0].x, pts[0].y);
  for (let i = 1; i < pts.length; i++) shape.lineTo(pts[i].x, pts[i].y);
  shape.closePath();
  return shape;
}

function extrudeFlat(shape: THREE.Shape | THREE.Shape[], depth: number, bevelSize = 0.03, bevelThickness = 0.03, curveSegments = 16): THREE.ExtrudeGeometry {
  const geom = new THREE.ExtrudeGeometry(shape as any, {
    depth,
    bevelEnabled: true,
    bevelThickness,
    bevelSize,
    bevelSegments: 2,
    curveSegments,
    steps: 1,
  });
  geom.rotateX(-Math.PI / 2);
  geom.computeVertexNormals();
  return geom;
}

function cylinderFlat(radius: number, height: number, segments = 32): THREE.CylinderGeometry {
  return new THREE.CylinderGeometry(radius, radius, height, segments);
}

function ringShape(outerR: number, innerR: number): THREE.Shape {
  const s = new THREE.Shape();
  s.absarc(0, 0, outerR, 0, Math.PI * 2, false);
  const hole = new THREE.Path();
  hole.absarc(0, 0, innerR, 0, Math.PI * 2, true);
  s.holes.push(hole);
  return s;
}

function capsuleShape(length: number, radius: number): THREE.Shape {
  const s = new THREE.Shape();
  const hl = length * 0.5;
  s.absarc(-hl, 0, radius, Math.PI * 0.5, Math.PI * 1.5, false);
  s.absarc(hl, 0, radius, -Math.PI * 0.5, Math.PI * 0.5, false);
  s.closePath();
  return s;
}

function spiralRibbonShape(innerR: number, outerR: number, turns: number, ribbonWidth: number, clockwise = false): THREE.Shape {
  const N = Math.max(180, Math.floor(turns * 56));
  const ptsOuter: THREE.Vector2[] = [];
  const ptsInner: THREE.Vector2[] = [];

  for (let i = 0; i <= N; i++) {
    const u = i / N;
    const ang = (clockwise ? -1 : 1) * u * turns * Math.PI * 2;
    const r = innerR + (outerR - innerR) * Math.pow(u, 0.92);
    const tangent = ang + Math.PI * 0.5;
    const off = ribbonWidth * 0.5;
    const nx = Math.cos(tangent);
    const ny = Math.sin(tangent);
    const x = Math.cos(ang) * r;
    const y = Math.sin(ang) * r;
    ptsOuter.push(new THREE.Vector2(x + nx * off, y + ny * off));
    ptsInner.push(new THREE.Vector2(x - nx * off, y - ny * off));
  }

  const shape = new THREE.Shape();
  shape.moveTo(ptsOuter[0].x, ptsOuter[0].y);
  for (let i = 1; i < ptsOuter.length; i++) shape.lineTo(ptsOuter[i].x, ptsOuter[i].y);
  for (let i = ptsInner.length - 1; i >= 0; i--) shape.lineTo(ptsInner[i].x, ptsInner[i].y);
  shape.closePath();
  return shape;
}

// Local (s,t) to shape points in x,z coordinates aligned to a direction.
function makeOrientedPolygon(pivot: THREE.Vector2, dir: THREE.Vector2, ptsST: Array<[number, number]>): THREE.Shape {
  const dx = dir.x;
  const dz = dir.y;
  const len = Math.hypot(dx, dz) || 1;
  const ux = dx / len;
  const uz = dz / len;
  const px = -uz;
  const pz = ux;
  const s = new THREE.Shape();
  for (let i = 0; i < ptsST.length; i++) {
    const [a, b] = ptsST[i];
    const x = a * ux + b * px;
    const z = a * uz + b * pz;
    if (i === 0) s.moveTo(x, z);
    else s.lineTo(x, z);
  }
  s.closePath();
  return s;
}

function localToWorldXZ(pivot: THREE.Vector2, dir: THREE.Vector2, s: number, t: number): [number, number] {
  const len = Math.hypot(dir.x, dir.y) || 1;
  const ux = dir.x / len;
  const uz = dir.y / len;
  const px = -uz;
  const pz = ux;
  return [pivot.x + s * ux + t * px, pivot.y + s * uz + t * pz];
}

// -----------------------------------------------------------------------------
// Layout and gear data
// -----------------------------------------------------------------------------

// All coordinates are x,z in mm. y is vertical. 1 unit = 1 mm.
const C = new THREE.Vector2(0, 0);
const barrelTeeth = 72;
const centerTeeth = 80;
const centerPinionLeaves = 12;
const thirdTeeth = 75;
const thirdPinionLeaves = 10;
const fourthTeeth = 80;
const fourthPinionLeaves = 10;
const escapeTeeth = 15;
const escapePinionLeaves = 8;

const barrelR = MODULE * barrelTeeth * 0.5;       // 3.6
const centerR = MODULE * centerTeeth * 0.5;       // 4.0
const centerPinionR = MODULE * centerPinionLeaves * 0.5; // 0.6
const thirdR = MODULE * thirdTeeth * 0.5;         // 3.75
const thirdPinionR = MODULE * thirdPinionLeaves * 0.5;   // 0.5
const fourthR = MODULE * fourthTeeth * 0.5;       // 4.0
const fourthPinionR = MODULE * fourthPinionLeaves * 0.5; // 0.5
const escapeR = MODULE * escapeTeeth * 0.5;       // 0.75
const escapePinionR = MODULE * escapePinionLeaves * 0.5; // 0.4

const B = polar(C, barrelR + centerPinionR, 225);       // barrel
const T = polar(C, centerR + thirdPinionR, -15);        // third wheel
const F = polar(T, thirdR + fourthPinionR, -60);        // fourth wheel
const E = polar(F, fourthR + escapePinionR, 70);        // escape wheel
const BAL = new THREE.Vector2(4.5, 3.2);                // balance
const P = E.clone().add(BAL.clone().sub(E).multiplyScalar(1.8 / E.distanceTo(BAL))); // pallet fork pivot
const M = polar(C, 2.0, 55);                            // motion-works minute wheel axis

// Motion works proportions (12:1 total):
// cannon 8 -> minute wheel 32 (4:1), minute pinion 10 -> hour wheel 30 (3:1).
const cannonTeeth = 8;
const minuteWheelTeeth = 32;
const minutePinionLeaves = 10;
const hourWheelTeeth = 30;
const motionModule = 0.1;
const cannonR = motionModule * cannonTeeth * 0.5;       // 0.4
const minuteWheelR = motionModule * minuteWheelTeeth * 0.5; // 1.6
const minutePinionR = motionModule * minutePinionLeaves * 0.5; // 0.5
const hourWheelR = motionModule * hourWheelTeeth * 0.5; // 1.5

// Vertical stack (mm), deliberately separated in y for overlapping wheels.
const Y_PLATE_TOP = 1.0;
const Y_MOTION_LOW = 1.08;
const Y_MOTION_HIGH = 1.38;
const Y_BARREL_TEETH = 1.78;
const Y_CENTER_PINION = 1.78;
const Y_FOURTH_WHEEL = 2.02;
const Y_ESCAPE = 2.02;
const Y_FORK = 2.02;
const Y_BARREL_RING_BOTTOM = 1.38;
const Y_BARREL_RING_TOP = 2.25;
const Y_CENTER_WHEEL = 2.68;
const Y_THIRD_PINION = 2.68;
const Y_THIRD_WHEEL = 3.28;
const Y_FOURTH_PINION = 3.28;
const Y_BALANCE = 4.50;
const Y_HAIRSPRING = 5.05;
const Y_COCK = 5.62;
const Y_RATCHET = 4.28;
const Y_BRIDGE = 3.78;

const DEPTH_WHEEL = 0.26;
const DEPTH_PINION = 0.32;
const DEPTH_BRIDGE = 0.40;

// -----------------------------------------------------------------------------
// Watch parts registry and helpers
// -----------------------------------------------------------------------------

const parts: THREE.Object3D[] = [];
const partByObject = new Map<THREE.Object3D, { base: THREE.Vector3; dir: THREE.Vector3; dist: number }>();
let partIndexCounter = 0;

function registerPart(obj: THREE.Object3D, name: string, explosionDir?: THREE.Vector3): void {
  obj.name = name;
  scene.add(obj);
  parts.push(obj);

  const base = obj.position.clone();
  let dir = explosionDir ? explosionDir.clone() : new THREE.Vector3(base.x, base.y * 0.25 + 0.15, base.z);
  if (dir.lengthSq() < 0.0001) {
    const a = (partIndexCounter * 2.399963) % (Math.PI * 2);
    dir.set(Math.cos(a) * 0.6, 0.7, Math.sin(a) * 0.6);
  }
  const radial = new THREE.Vector3(base.x, 0, base.z);
  if (radial.length() > 0.4) dir.add(radial.clone().normalize().multiplyScalar(0.7));
  dir.y += 0.35 + (partIndexCounter % 5) * 0.12;
  if (dir.lengthSq() < 1e-4) dir.set(0, 1, 0);
  dir.normalize();

  const dist = 7.0 + (partIndexCounter % 6) * 1.15 + Math.min(4.0, Math.abs(base.y) * 0.42);
  partByObject.set(obj, { base, dir, dist });
  partIndexCounter++;
}

function finalizeMesh(mesh: THREE.Mesh, name: string, castShadow = true): THREE.Mesh {
  mesh.name = name;
  mesh.castShadow = castShadow;
  mesh.receiveShadow = true;
  return mesh;
}

function addMesh(geom: THREE.BufferGeometry, mat: THREE.Material | THREE.Material[], name: string, x: number, y: number, z: number, register = true): THREE.Mesh {
  const m = new THREE.Mesh(geom, mat);
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  m.name = name;
  if (register) registerPart(m, name);
  return m;
}

// -----------------------------------------------------------------------------
// Main plate
// -----------------------------------------------------------------------------

const plateGeom = new THREE.CylinderGeometry(18, 18, 0.72, 128, 1, false);
// The plate top is at y=1.0, so cylinder center is 0.64.
const mainPlate = new THREE.Mesh(plateGeom, plateMat);
mainPlate.position.set(0, 0.64, 0);
mainPlate.castShadow = false;
mainPlate.receiveShadow = true;
mainPlate.name = 'main_plate';
registerPart(mainPlate, 'main_plate', new THREE.Vector3(0, -1, 0));

// Recessed rim / chapter ring for a more macro-mechanical appearance.
const rimGeom = new THREE.TorusGeometry(17.8, 0.35, 16, 160);
rimGeom.rotateX(Math.PI / 2);
const rim = addMesh(rimGeom, goldMat, 'plate_rim', 0, Y_PLATE_TOP + 0.02, 0);
rim.castShadow = false;

// Decorative plate screws around the perimeter.
function createScrew(name: string, x: number, y: number, z: number, radius = 0.34, rotY = 0): THREE.Mesh {
  const headGeom = new THREE.CylinderGeometry(radius, radius * 1.05, 0.20, 24);
  const head = new THREE.Mesh(headGeom, bluedSteelMat);
  head.position.set(x, y, z);
  head.rotation.y = rotY;
  head.castShadow = true;
  head.receiveShadow = true;
  head.name = name;

  const slotGeom = new THREE.BoxGeometry(radius * 1.55, 0.035, radius * 0.26);
  const slot = new THREE.Mesh(slotGeom, slotMat);
  slot.position.set(0, 0.12, 0);
  slot.castShadow = false;
  slot.receiveShadow = false;
  slot.name = `${name}_slot`;
  head.add(slot);

  registerPart(head, name);
  return head;
}

const screwPositions: Array<[number, number, number, number]> = [
  [14.6, 0.4, 0.38, 0.3],
  [-14.2, 4.0, 0.36, 1.1],
  [-8.6, 14.6, 0.35, 2.0],
  [4.8, 15.6, 0.36, 0.8],
  [13.8, -7.8, 0.38, 1.7],
  [2.5, -15.9, 0.34, 2.3],
  [-10.8, -11.8, 0.37, 0.4],
  [-16.0, -4.0, 0.36, 2.1],
  [10.2, 10.7, 0.34, 1.2],
  [-4.4, 9.6, 0.32, 0.7],
  [15.8, 3.6, 0.36, 1.7],
  [6.6, -11.4, 0.34, 0.1],
];
for (let i = 0; i < screwPositions.length; i++) {
  const [x, z, r, rot] = screwPositions[i];
  createScrew(`screw_${i + 1}`, x, Y_PLATE_TOP + 0.12, z, r, rot);
}

// -----------------------------------------------------------------------------
// Wheels and pinions
// -----------------------------------------------------------------------------

interface WheelRefs {
  wheel: THREE.Mesh;
  pinion: THREE.Mesh;
  teeth: number;
  pinionLeaves: number;
  radius: number;
  pinionRadius: number;
}

function createTrainWheel(
  wheelName: string,
  pinionName: string,
  teeth: number,
  pinionLeaves: number,
  wheelR: number,
  pinionR: number,
  wheelY: number,
  pinionY: number,
  pos: THREE.Vector2,
  spokes: number,
  wheelMat: THREE.Material,
  pinionMat: THREE.Material,
  storeOnWheel = true
): WheelRefs {
  const wShape = gearShape(teeth, wheelR, MODULE, spokes);
  const wGeom = extrudeFlat(wShape, DEPTH_WHEEL, 0.025, 0.025, 22);
  const wheel = new THREE.Mesh(wGeom, [wheelMat, polishedEdgeMat]);
  wheel.position.set(pos.x, wheelY, pos.y);
  wheel.castShadow = true;
  wheel.receiveShadow = true;
  wheel.name = wheelName;
  registerPart(wheel, wheelName);
  if (storeOnWheel) {
    wheel.userData = {
      teeth,
      pinion: pinionLeaves,
      radius: wheelR,
      pinionRadius: pinionR,
    };
  }

  const pShape = pinionShape(pinionLeaves, pinionR, MODULE);
  const pGeom = extrudeFlat(pShape, DEPTH_PINION, 0.015, 0.015, 12);
  const pinion = new THREE.Mesh(pGeom, [pinionMat, polishedEdgeMat]);
  pinion.position.set(pos.x, pinionY, pos.y);
  pinion.castShadow = true;
  pinion.receiveShadow = true;
  pinion.name = pinionName;
  registerPart(pinion, pinionName);

  return { wheel, pinion, teeth, pinionLeaves, radius: wheelR, pinionRadius: pinionR };
}

// Barrel: toothed ring/drum, open top, with visible mainspring.
const barrelRingShape = new THREE.Shape();
{
  const teeth = barrelTeeth;
  const pitch = barrelR;
  const rootR = pitch - 1.25 * MODULE;
  const tipR = pitch + MODULE;
  const step = (Math.PI * 2) / teeth;
  const pts: THREE.Vector2[] = [];
  for (let i = 0; i < teeth; i++) {
    const c = i * step;
    const push = (ang: number, r: number) => pts.push(new THREE.Vector2(Math.cos(ang) * r, Math.sin(ang) * r));
    push(c - 0.5 * step, rootR);
    push(c - 0.26 * step, rootR + MODULE * 0.2);
    push(c - 0.115 * step, tipR);
    push(c + 0.115 * step, tipR);
    push(c + 0.26 * step, rootR + MODULE * 0.2);
    push(c + 0.5 * step, rootR);
  }
  barrelRingShape.moveTo(pts[0].x, pts[0].y);
  for (let i = 1; i < pts.length; i++) barrelRingShape.lineTo(pts[i].x, pts[i].y);
  barrelRingShape.closePath();
  const hole = new THREE.Path();
  hole.absarc(0, 0, 2.82, 0, Math.PI * 2, true);
  barrelRingShape.holes.push(hole);
}
const barrelRingGeom = extrudeFlat(barrelRingShape, 0.86, 0.035, 0.035, 24);
const barrelRing = new THREE.Mesh(barrelRingGeom, [steelMat, polishedEdgeMat]);
barrelRing.position.set(B.x, Y_BARREL_RING_BOTTOM, B.y);
barrelRing.castShadow = true;
barrelRing.receiveShadow = true;
barrelRing.name = 'mainspring_barrel';
barrelRing.userData = { teeth: barrelTeeth, pinion: 0, radius: barrelR, pinionRadius: 0 };
registerPart(barrelRing, 'mainspring_barrel');

// Barrel bottom plate (part of the drum, visible under the spring).
const barrelBottomGeom = new THREE.CylinderGeometry(2.83, 2.83, 0.12, 64);
const barrelBottom = addMesh(barrelBottomGeom, darkSteelMat, 'barrel_drum_bottom', B.x, Y_BARREL_RING_BOTTOM - 0.08, B.y);

// Mainspring: spiral ribbon inside barrel.
const mainspringShape = spiralRibbonShape(0.74, 2.62, 8.2, 0.095, false);
const mainspringGeom = extrudeFlat(mainspringShape, 0.72, 0.012, 0.012, 15);
const mainspring = new THREE.Mesh(mainspringGeom, [mainspringMat, bluedSteelMat]);
mainspring.position.set(B.x, Y_BARREL_RING_BOTTOM + 0.10, B.y);
mainspring.castShadow = true;
mainspring.receiveShadow = true;
mainspring.name = 'mainspring';
registerPart(mainspring, 'mainspring');

// Barrel arbor: central shaft.
const arborGeom = new THREE.CylinderGeometry(0.42, 0.42, 3.15, 28);
const arbor = addMesh(arborGeom, steelMat, 'arbor', B.x, 2.72, B.y);
arbor.userData = { isArbor: true };

// Barrel ratchet wheel on top of barrel arbor.
const ratchetShape = gearShape(30, 1.55, MODULE, 5, 0.38);
const ratchetGeom = extrudeFlat(ratchetShape, 0.20, 0.02, 0.02, 20);
const ratchetWheel = new THREE.Mesh(ratchetGeom, [bluedSteelMat, polishedEdgeMat]);
ratchetWheel.position.set(B.x, Y_RATCHET, B.y);
ratchetWheel.castShadow = true;
ratchetWheel.receiveShadow = true;
ratchetWheel.name = 'ratchet_wheel';
ratchetWheel.userData = { teeth: 30, pinion: 0, radius: 1.55, pinionRadius: 0 };
registerPart(ratchetWheel, 'ratchet_wheel');

// Ratchet wheel axle top (winding square).
const ratchetAxleGeom = new THREE.CylinderGeometry(0.28, 0.28, 0.55, 16);
addMesh(ratchetAxleGeom, steelMat, 'ratchet_axle', B.x, Y_RATCHET + 0.38, B.y);

// Train wheels and pinions.
const center = createTrainWheel(
  'center_wheel', 'center_pinion',
  centerTeeth, centerPinionLeaves, centerR, centerPinionR,
  Y_CENTER_WHEEL, Y_CENTER_PINION, C, 5, steelMat, goldMat, true
);

const third = createTrainWheel(
  'third_wheel', 'third_pinion',
  thirdTeeth, thirdPinionLeaves, thirdR, thirdPinionR,
  Y_THIRD_WHEEL, Y_THIRD_PINION, T, 5, steelMat, goldMat, true
);

const fourth = createTrainWheel(
  'fourth_wheel', 'fourth_pinion',
  fourthTeeth, fourthPinionLeaves, fourthR, fourthPinionR,
  Y_FOURTH_WHEEL, Y_FOURTH_PINION, F, 5, steelMat, goldMat, true
);

const escape = createTrainWheel(
  'escape_wheel', 'escape_pinion',
  escapeTeeth, escapePinionLeaves, escapeR, escapePinionR,
  Y_ESCAPE, Y_ESCAPE, E, 0, goldMat, steelMat, true
);

// Axles / staffs for train wheels.
const centerStaffGeom = new THREE.CylinderGeometry(0.16, 0.16, 2.4, 16);
addMesh(centerStaffGeom, steelMat, 'center_axle', C.x, 2.0, C.y);

const thirdStaffGeom = new THREE.CylinderGeometry(0.14, 0.14, 2.0, 16);
addMesh(thirdStaffGeom, steelMat, 'third_axle', T.x, 2.35, T.y);

const fourthStaffGeom = new THREE.CylinderGeometry(0.16, 0.16, 2.5, 16);
addMesh(fourthStaffGeom, steelMat, 'fourth_axle', F.x, 2.55, F.y);

const escapeStaffGeom = new THREE.CylinderGeometry(0.11, 0.11, 2.15, 14);
addMesh(escapeStaffGeom, steelMat, 'escape_axle', E.x, 2.75, E.y);

// -----------------------------------------------------------------------------
// Motion works: cannon pinion, minute wheel, minute pinion, hour wheel
// -----------------------------------------------------------------------------

function createSimpleWheel(name: string, teeth: number, radius: number, y: number, pos: THREE.Vector2, mat: THREE.Material, spokes: number, inner?: number): THREE.Mesh {
  const shape = gearShape(teeth, radius, motionModule, spokes, inner);
  const geom = extrudeFlat(shape, 0.18, 0.018, 0.018, 16);
  const m = new THREE.Mesh(geom, [mat, polishedEdgeMat]);
  m.position.set(pos.x, y, pos.y);
  m.castShadow = true;
  m.receiveShadow = true;
  m.name = name;
  m.userData = { teeth, pinion: 0, radius, pinionRadius: 0 };
  registerPart(m, name);
  return m;
}

const cannonPinionShape = pinionShape(cannonTeeth, cannonR, motionModule);
const cannonPinionGeom = extrudeFlat(cannonPinionShape, 0.22, 0.014, 0.014, 12);
const cannonPinion = new THREE.Mesh(cannonPinionGeom, [steelMat, polishedEdgeMat]);
cannonPinion.position.set(C.x, Y_MOTION_HIGH, C.y);
cannonPinion.castShadow = true;
cannonPinion.receiveShadow = true;
cannonPinion.name = 'cannon_pinion';
cannonPinion.userData = { teeth: cannonTeeth, pinion: 0, radius: cannonR, pinionRadius: 0 };
registerPart(cannonPinion, 'cannon_pinion');

const minuteWheel = createSimpleWheel('minute_wheel', minuteWheelTeeth, minuteWheelR, Y_MOTION_HIGH, M, steelMat, 4, 0.30);

const minutePinionShape = pinionShape(minutePinionLeaves, minutePinionR, motionModule);
const minutePinionGeom = extrudeFlat(minutePinionShape, 0.22, 0.014, 0.014, 12);
const minutePinion = new THREE.Mesh(minutePinionGeom, [goldMat, polishedEdgeMat]);
minutePinion.position.set(M.x, Y_MOTION_LOW, M.y);
minutePinion.castShadow = true;
minutePinion.receiveShadow = true;
minutePinion.name = 'minute_pinion';
minutePinion.userData = { teeth: minutePinionLeaves, pinion: 0, radius: minutePinionR, pinionRadius: 0 };
registerPart(minutePinion, 'minute_pinion');

const hourWheel = createSimpleWheel('hour_wheel', hourWheelTeeth, hourWheelR, Y_MOTION_LOW, C, goldMat, 5, 0.35);

const motionAxleGeom = new THREE.CylinderGeometry(0.11, 0.11, 1.05, 12);
addMesh(motionAxleGeom, steelMat, 'minute_wheel_axle', M.x, 1.62, M.y);

// -----------------------------------------------------------------------------
// Escapement: pallet fork and balance
// -----------------------------------------------------------------------------

const forkDir = E.clone().sub(P);
const forkLen = forkDir.length();
const forkShape = makeOrientedPolygon(P, forkDir, [
  [-2.58, -0.12],
  [-2.46, -0.22],
  [-2.34, -0.12],
  [0.58, -0.15],
  [0.78, -0.24],
  [0.92, 0.0],
  [0.78, 0.24],
  [0.58, 0.15],
  [-2.34, 0.12],
  [-2.46, 0.22],
  [-2.58, 0.12],
]);
const forkGeom = extrudeFlat(forkShape, 0.16, 0.018, 0.018, 14);
const palletFork = new THREE.Mesh(forkGeom, [steelMat, polishedEdgeMat]);
palletFork.position.set(P.x, Y_FORK, P.y);
palletFork.castShadow = true;
palletFork.receiveShadow = true;
palletFork.name = 'pallet_fork';
registerPart(palletFork, 'pallet_fork');

// Pallet arms and stones as children of the fork.
function addForkChild(geom: THREE.BufferGeometry, mat: THREE.Material, name: string, lx: number, ly: number, lz: number): THREE.Mesh {
  const m = new THREE.Mesh(geom, mat);
  m.position.set(lx, ly, lz);
  m.castShadow = true;
  m.receiveShadow = true;
  m.name = name;
  palletFork.add(m);
  return m;
}

for (const side of [-1, 1]) {
  const armShape = makeOrientedPolygon(P, forkDir, [
    [0.40, side * 0.34 - 0.075],
    [0.90, side * 0.56 - 0.075],
    [1.16, side * 0.68 - 0.06],
    [1.20, side * 0.68 + 0.06],
    [0.94, side * 0.57 + 0.075],
    [0.44, side * 0.35 + 0.075],
  ]);
  const armGeom = extrudeFlat(armShape, 0.14, 0.012, 0.012, 10);
  const armMesh = addForkChild(armGeom, steelMat, side < 0 ? 'pallet_arm_left' : 'pallet_arm_right', 0, 0, 0);
  armMesh.castShadow = true;

  const tip = localToWorldXZ(P, forkDir, 1.14, side * 0.66);
  const stoneGeom = new THREE.BoxGeometry(0.16, 0.18, 0.34);
  const stone = new THREE.Mesh(stoneGeom, rubyMat);
  stone.position.set(tip[0], Y_FORK, tip[1]);
  stone.castShadow = true;
  stone.name = side < 0 ? 'pallet_stone_left' : 'pallet_stone_right';
  // Child positions are in parent local coordinates.
  palletFork.add(stone);
  stone.position.set(tip[0] - P.x, 0, tip[1] - P.y);
  stone.rotation.y = -Math.atan2(forkDir.y, forkDir.x) - side * 0.35;
}

// Fork horn (at balance side), a small fork-like pair of prongs.
for (const side of [-1, 1]) {
  const hornShape = makeOrientedPolygon(P, forkDir, [
    [-2.38, side * 0.10 - 0.045],
    [-2.70, side * 0.16 - 0.035],
    [-2.76, side * 0.16 + 0.035],
    [-2.41, side * 0.10 + 0.045],
  ]);
  const hornGeom = extrudeFlat(hornShape, 0.13, 0.01, 0.01, 8);
  const horn = addForkChild(hornGeom, steelMat, side < 0 ? 'fork_horn_left' : 'fork_horn_right', 0, 0, 0);
  horn.castShadow = true;
}

// Pallet fork pivot.
const palletPivotGeom = new THREE.CylinderGeometry(0.14, 0.14, 1.4, 14);
addMesh(palletPivotGeom, steelMat, 'pallet_fork_pivot', P.x, 2.6, P.y);

// Balance wheel: smooth rim with crossings and rim screws.
const BAL_RADIUS = 4.3;
const balShape = new THREE.Shape();
balShape.absarc(0, 0, BAL_RADIUS, 0, Math.PI * 2, false);
{
  const hub = 0.64;
  const rimInner = BAL_RADIUS - 0.64;
  const spokes = 3;
  const step = (Math.PI * 2) / spokes;
  for (let i = 0; i < spokes; i++) {
    const a0 = i * step + step * 0.12;
    const a1 = (i + 1) * step - step * 0.12;
    const p = new THREE.Path();
    const N = 8;
    p.moveTo(Math.cos(a0) * hub, Math.sin(a0) * hub);
    for (let j = 1; j <= N; j++) {
      const a = a0 + ((a1 - a0) * j) / N;
      p.lineTo(Math.cos(a) * hub, Math.sin(a) * hub);
    }
    for (let j = N; j >= 0; j--) {
      const a = a0 + ((a1 - a0) * j) / N;
      p.lineTo(Math.cos(a) * rimInner, Math.sin(a) * rimInner);
    }
    p.closePath();
    balShape.holes.push(p);
  }
}
const balGeom = extrudeFlat(balShape, 0.34, 0.04, 0.04, 44);
const balanceWheel = new THREE.Mesh(balGeom, [steelMat, polishedEdgeMat]);
balanceWheel.position.set(BAL.x, Y_BALANCE, BAL.y);
balanceWheel.castShadow = true;
balanceWheel.receiveShadow = true;
balanceWheel.name = 'balance_wheel';
registerPart(balanceWheel, 'balance_wheel');

// Rim screws on the balance.
for (let i = 0; i < 8; i++) {
  const a = (i / 8) * Math.PI * 2 + 0.22;
  const r = BAL_RADIUS - 0.25;
  const screwGeom = new THREE.CylinderGeometry(0.11, 0.13, 0.40, 16);
  const screw = new THREE.Mesh(screwGeom, goldMat);
  screw.position.set(Math.cos(a) * r, 0.15, Math.sin(a) * r);
  screw.castShadow = true;
  screw.name = `balance_screw_${i + 1}`;
  balanceWheel.add(screw);
  const slot = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.025, 0.045), slotMat);
  slot.position.set(0, 0.215, 0);
  slot.name = `balance_screw_slot_${i + 1}`;
  screw.add(slot);
}

// Balance staff.
const balanceStaffGeom = new THREE.CylinderGeometry(0.17, 0.17, 2.2, 18);
addMesh(balanceStaffGeom, steelMat, 'balance_staff', BAL.x, 3.7, BAL.y);

// Roller table and impulse pin (child of balance so it turns with it).
const rollerGeom = new THREE.CylinderGeometry(0.78, 0.78, 0.16, 28);
const roller = new THREE.Mesh(rollerGeom, steelMat);
roller.position.set(BAL.x, 2.50, BAL.y);
roller.castShadow = true;
roller.receiveShadow = true;
roller.name = 'roller_table';
registerPart(roller, 'roller_table');

// Impulse pin near roller edge, on a child so it moves with the balance.
const impulsePinGeom = new THREE.CylinderGeometry(0.11, 0.11, 0.62, 14);
const impulsePin = new THREE.Mesh(impulsePinGeom, rubyMat);
{
  const v = new THREE.Vector2(BAL.x - P.x, BAL.y - P.y).normalize();
  // A little offset to engage the fork horn at rest.
  impulsePin.position.set(BAL.x + v.x * 0.55 + v.y * 0.62, 2.10, BAL.y + v.y * 0.55 - v.x * 0.62);
  impulsePin.rotation.y = 0.6;
}
impulsePin.castShadow = true;
impulsePin.name = 'impulse_pin';
// Make it rotate with the balance despite being at a lower height.
balanceWheel.add(impulsePin);
impulsePin.position.set(0.62, -2.40, -0.58);

// Hairspring: blued flat spiral, inner end at balance staff.
const hairspringShape = spiralRibbonShape(0.64, 2.72, 8.0, 0.058, false);
const hairspringGeom = extrudeFlat(hairspringShape, 0.085, 0.006, 0.006, 12);
const hairspring = new THREE.Mesh(hairspringGeom, [bluedSteelMat, bluedSteelMat]);
hairspring.position.set(BAL.x, Y_HAIRSPRING, BAL.y);
hairspring.castShadow = true;
hairspring.receiveShadow = true;
hairspring.name = 'hairspring';
registerPart(hairspring, 'hairspring');

// Stud: outer hairspring attachment on the balance cock.
const studAngle = -0.72;
const studPos = new THREE.Vector2(BAL.x + Math.cos(studAngle) * 2.70, BAL.y + Math.sin(studAngle) * 2.70);
const studGeom = new THREE.CylinderGeometry(0.20, 0.26, 0.60, 18);
const stud = addMesh(studGeom, steelMat, 'stud', studPos.x, Y_HAIRSPRING + 0.25, studPos.y);
stud.castShadow = true;

// -----------------------------------------------------------------------------
// Bridges and balance cock
// -----------------------------------------------------------------------------

function makeBridge(name: string, ax: THREE.Vector2, bx: THREE.Vector2, width: number, y: number, mat: THREE.Material): THREE.Mesh {
  const dir = bx.clone().sub(ax);
  const len = dir.length();
  const shape = capsuleShape(len, width * 0.5);
  const geom = extrudeFlat(shape, DEPTH_BRIDGE, 0.045, 0.045, 24);
  const m = new THREE.Mesh(geom, [mat, polishedEdgeMat]);
  const mid = ax.clone().add(bx).multiplyScalar(0.5);
  m.position.set(mid.x, y, mid.y);
  m.rotation.y = -Math.atan2(dir.y, dir.x);
  m.castShadow = true;
  m.receiveShadow = true;
  m.name = name;
  registerPart(m, name);
  return m;
}

const barrelBridge = makeBridge('barrel_bridge', B, C, 2.1, Y_BRIDGE, giltBridgeMat);
const trainBridge = makeBridge('train_bridge', T, F, 1.8, Y_BRIDGE, rhodiumMat);
const palletBridge = makeBridge('pallet_bridge', P, PAL, 1.45, Y_BRIDGE, rhodiumMat);

// Balance cock: arm from the right to the balance, with a round lobe at the balance.
const cockDir = new THREE.Vector2(BAL.x - 10.0, BAL.y - 5.4);
const cockShape = capsuleShape(cockDir.length(), 1.35);
const cockGeom = extrudeFlat(cockShape, 0.42, 0.05, 0.05, 26);
const balanceCock = new THREE.Mesh(cockGeom, [rhodiumMat, polishedEdgeMat]);
{
  const mid = new THREE.Vector2(BAL.x, BAL.y).add(new THREE.Vector2(10.0, 5.4)).multiplyScalar(0.5);
  balanceCock.position.set(mid.x, Y_COCK, mid.y);
  balanceCock.rotation.y = -Math.atan2(cockDir.y, cockDir.x);
}
balanceCock.castShadow = true;
balanceCock.receiveShadow = true;
balanceCock.name = 'balance_cock';
registerPart(balanceCock, 'balance_cock');

// Bridge pillars (small visible supports).
function addPillar(name: string, pos: THREE.Vector2, height: number): THREE.Mesh {
  const g = new THREE.CylinderGeometry(0.16, 0.22, height, 18);
  return addMesh(g, steelMat, name, pos.x, Y_PLATE_TOP + height * 0.5, pos.y);
}
addPillar('pillar_1', new THREE.Vector2(B.x + 1.0, B.y + 1.0), 2.72);
addPillar('pillar_2', new THREE.Vector2(T.x + 1.4, T.y - 0.6), 2.72);
addPillar('pillar_3', new THREE.Vector2(F.x - 1.2, F.y + 1.0), 2.72);
addPillar('pillar_4', new THREE.Vector2(10.0, 5.4), 4.55);

// Engraved plate on the long barrel bridge.
const engravingGeom = new THREE.PlaneGeometry(7.4, 0.58);
const engravingMat = new THREE.MeshPhysicalMaterial({
  map: engravingTex,
  transparent: true,
  metalness: 0.3,
  roughness: 0.32,
  depthWrite: false,
  envMapIntensity: 1.0,
});
const engraving = new THREE.Mesh(engravingGeom, engravingMat);
{
  const mid = B.clone().add(C).multiplyScalar(0.5);
  const dir = C.clone().sub(B);
  engraving.position.set(mid.x, Y_BRIDGE + DEPTH_BRIDGE + 0.052, mid.y + 0.12);
  engraving.rotation.x = -Math.PI / 2;
  engraving.rotation.z = -Math.atan2(dir.y, dir.x) + 0.02;
  engraving.renderOrder = 4;
}
engraving.name = 'bridge_engraving';
registerPart(engraving, 'bridge_engraving');

// -----------------------------------------------------------------------------
// Crown, stem, setting lever, click
// -----------------------------------------------------------------------------

const stemY = 1.65;
const stemGeom = new THREE.CylinderGeometry(0.20, 0.20, 6.4, 18);
stemGeom.rotateZ(Math.PI / 2);
const stem = addMesh(stemGeom, steelMat, 'stem', 15.4, stemY, 0.0);
stem.rotation.y = 0;

// Winding/setting area near stem
const crownGeom = new THREE.CylinderGeometry(1.22, 1.32, 1.55, 32);
crownGeom.rotateZ(Math.PI / 2);
const crownBase = new THREE.Mesh(crownGeom, steelMat);
crownBase.position.set(19.3, stemY, 0.0);
crownBase.castShadow = true;
crownBase.receiveShadow = true;
crownBase.name = 'crown';
// Knurling ridges on the crown.
for (let i = 0; i < 18; i++) {
  const a = (i / 18) * Math.PI * 2;
  const ridge = new THREE.Mesh(new THREE.BoxGeometry(1.16, 0.10, 0.18), darkSteelMat);
  ridge.position.set(0, Math.cos(a) * 1.27, Math.sin(a) * 1.27);
  ridge.rotation.x = a;
  ridge.castShadow = true;
  ridge.name = `crown_ridge_${i + 1}`;
  crownBase.add(ridge);
}
registerPart(crownBase, 'crown');

// Crown cap / end.
const crownCapGeom = new THREE.CylinderGeometry(0.95, 1.07, 0.22, 32);
crownCapGeom.rotateZ(Math.PI / 2);
addMesh(crownCapGeom, steelMat, 'crown_cap', 20.12, stemY, 0.0);

// Setting lever near the stem.
const settingLeverShape = capsuleShape(2.6, 0.25);
const settingLeverGeom = extrudeFlat(settingLeverShape, 0.14, 0.012, 0.012, 12);
const settingLever = new THREE.Mesh(settingLeverGeom, [steelMat, polishedEdgeMat]);
settingLever.position.set(13.2, 2.0, -1.35);
settingLever.rotation.y = -0.52;
settingLever.castShadow = true;
settingLever.receiveShadow = true;
settingLever.name = 'setting_lever';
registerPart(settingLever, 'setting_lever');

// Click: pawl engaging the ratchet wheel.
const clickShape = makeOrientedPolygon(B.clone(), new THREE.Vector2(1.0, 0.7), [
  [-0.55, -0.18],
  [1.25, -0.15],
  [1.62, 0.0],
  [1.25, 0.15],
  [-0.55, 0.18],
]);
const clickGeom = extrudeFlat(clickShape, 0.18, 0.02, 0.02, 12);
const click = new THREE.Mesh(clickGeom, [bluedSteelMat, polishedEdgeMat]);
click.position.set(B.x + 0.1, Y_RATCHET + 0.20, B.y + 0.15);
click.rotation.y = -0.58;
click.castShadow = true;
click.receiveShadow = true;
click.name = 'click';
registerPart(click, 'click');

// Click screw.
createScrew('click_screw', B.x + 0.55, Y_RATCHET + 0.40, B.y - 0.40, 0.22, 0.4);

// -----------------------------------------------------------------------------
// Jewels and chatons (17)
// -----------------------------------------------------------------------------

interface JewelSite {
  pos: THREE.Vector2;
  y: number;
  chaton: boolean;
  scale?: number;
}

const jewelSites: JewelSite[] = [
  { pos: C, y: Y_PLATE_TOP + 0.025, chaton: true },
  { pos: C, y: Y_BRIDGE + DEPTH_BRIDGE + 0.03, chaton: true },
  { pos: T, y: Y_PLATE_TOP + 0.025, chaton: true },
  { pos: T, y: Y_BRIDGE + DEPTH_BRIDGE + 0.03, chaton: true },
  { pos: F, y: Y_PLATE_TOP + 0.025, chaton: true },
  { pos: F, y: Y_BRIDGE + DEPTH_BRIDGE + 0.03, chaton: true },
  { pos: E, y: Y_PLATE_TOP + 0.025, chaton: true },
  { pos: E, y: Y_BRIDGE + DEPTH_BRIDGE + 0.03, chaton: false },
  { pos: B, y: Y_PLATE_TOP + 0.025, chaton: true },
  { pos: B, y: Y_BRIDGE + DEPTH_BRIDGE + 0.03, chaton: true },
  { pos: BAL, y: Y_PLATE_TOP + 0.025, chaton: true },
  { pos: BAL, y: Y_COCK + 0.48, chaton: true },
  { pos: P, y: Y_PLATE_TOP + 0.025, chaton: true },
  { pos: P, y: Y_BRIDGE + DEPTH_BRIDGE + 0.03, chaton: false },
  { pos: M, y: Y_PLATE_TOP + 0.025, chaton: true },
  { pos: new THREE.Vector2(B.x + 0.2, B.y - 0.2), y: Y_BRIDGE + DEPTH_BRIDGE + 0.03, chaton: false },
  { pos: new THREE.Vector2(BAL.x + 0.8, BAL.y - 0.4), y: Y_PLATE_TOP + 0.025, chaton: true },
];

for (let i = 0; i < jewelSites.length; i++) {
  const site = jewelSites[i];
  const jr = site.scale ?? 0.34;
  const jewelGeom = new THREE.CylinderGeometry(jr * 0.86, jr, 0.13, 24);
  const jewel = new THREE.Mesh(jewelGeom, rubyMat);
  jewel.position.set(site.pos.x, site.y, site.pos.y);
  jewel.castShadow = true;
  jewel.receiveShadow = true;
  jewel.name = `jewel_${i + 1}`;

  if (site.chaton) {
    const chatonGeom = new THREE.TorusGeometry(jr * 1.22, jr * 0.23, 10, 28);
    chatonGeom.rotateX(Math.PI / 2);
    const chaton = new THREE.Mesh(chatonGeom, goldMat);
    chaton.position.set(0, -0.02, 0);
    chaton.castShadow = true;
    chaton.name = `chaton_${i + 1}`;
    jewel.add(chaton);
  }
  registerPart(jewel, `jewel_${i + 1}`);
}

// -----------------------------------------------------------------------------
// Hands
// -----------------------------------------------------------------------------

function makeHandShape(length: number, tail: number, width: number): THREE.Shape {
  const s = new THREE.Shape();
  s.moveTo(-tail, -width * 0.35);
  s.lineTo(-tail, width * 0.35);
  s.lineTo(length * 0.72, width * 0.22);
  s.lineTo(length, 0);
  s.lineTo(length * 0.72, -width * 0.22);
  s.closePath();
  return s;
}

function makeHand(name: string, length: number, width: number, y: number, pos: THREE.Vector2, mat: THREE.Material): THREE.Mesh {
  const shape = makeHandShape(length, 0.55, width);
  const geom = extrudeFlat(shape, 0.055, 0.008, 0.008, 12);
  const hand = new THREE.Mesh(geom, [mat, polishedEdgeMat]);
  hand.position.set(pos.x, y, pos.y);
  hand.castShadow = true;
  hand.receiveShadow = true;
  hand.name = name;
  // The hand shape points along +X; set initial orientation.
  hand.rotation.y = 0;
  registerPart(hand, name);
  return hand;
}

const hourHand = makeHand('hour_hand', 8.2, 0.52, 6.02, C, bluedSteelMat);
const minuteHand = makeHand('minute_hand', 12.4, 0.42, 6.20, C, bluedSteelMat);
const secondHand = makeHand('second_hand', 5.2, 0.22, 6.10, F, bluedSteelMat);

// Small hand hubs/jewels.
const hourHubGeom = new THREE.CylinderGeometry(0.40, 0.48, 0.16, 24);
addMesh(hourHubGeom, goldMat, 'hour_hand_hub', C.x, 6.02, C.y);
const minuteHubGeom = new THREE.CylinderGeometry(0.28, 0.34, 0.15, 24);
addMesh(minuteHubGeom, goldMat, 'minute_hand_hub', C.x, 6.20, C.y);
const secondHubGeom = new THREE.CylinderGeometry(0.22, 0.28, 0.14, 24);
addMesh(secondHubGeom, goldMat, 'second_hand_hub', F.x, 6.10, F.y);

// Small seconds subdial ring around fourth wheel.
const subdialGeom = new THREE.TorusGeometry(2.25, 0.055, 10, 96);
subdialGeom.rotateX(Math.PI / 2);
const subdial = addMesh(subdialGeom, goldMat, 'seconds_subdial_ring', F.x, 6.02, F.y);
subdial.castShadow = false;

// -----------------------------------------------------------------------------
// Labels
// -----------------------------------------------------------------------------

function makeLabel(text: string, parent: THREE.Object3D, offsetY: number): THREE.Sprite {
  const canvas = document.createElement('canvas');
  canvas.width = 640;
  canvas.height = 120;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.font = '600 42px Arial, Helvetica, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = 'rgba(0,0,0,0.58)';
  ctx.fillText(text, 323, 63);
  ctx.fillStyle = 'rgba(248,242,225,0.94)';
  ctx.fillText(text, 320, 60);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = maxAniso;
  const mat = new THREE.SpriteMaterial({
    map: tex,
    transparent: true,
    depthTest: false,
    depthWrite: false,
    opacity: 0.88,
  });
  const sprite = new THREE.Sprite(mat);
  sprite.scale.set(3.8, 0.71, 1);
  sprite.position.set(0, offsetY, 0);
  sprite.renderOrder = 12;
  sprite.name = `label_${text.replace(/[^a-zA-Z0-9]+/g, '_').toLowerCase()}`;
  parent.add(sprite);
  return sprite;
}

makeLabel('mainspring barrel', barrelRing, 2.6);
makeLabel('center wheel', center.wheel, 1.9);
makeLabel('third wheel', third.wheel, 1.9);
makeLabel('fourth wheel', fourth.wheel, 1.9);
makeLabel('escape wheel', escape.wheel, 1.8);
makeLabel('pallet fork', palletFork, 1.5);
makeLabel('balance wheel', balanceWheel, 1.8);
makeLabel('hairspring', hairspring, 1.4);
makeLabel('barrel bridge', barrelBridge, 1.55);
makeLabel('train bridge', trainBridge, 1.45);
makeLabel('balance cock', balanceCock, 1.5);
makeLabel('crown', crownBase, 2.2);
makeLabel('motion works', minuteWheel, 1.4);

// -----------------------------------------------------------------------------
// Lighting: studio macro arrangement
// -----------------------------------------------------------------------------

scene.add(new THREE.HemisphereLight(0xbfd4ff, 0x0b0d10, 0.45));

const keyLight = new THREE.DirectionalLight(0xfff1d6, 4.2);
keyLight.position.set(-18, 32, 16);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 4;
keyLight.shadow.camera.far = 90;
keyLight.shadow.camera.left = -28;
keyLight.shadow.camera.right = 28;
keyLight.shadow.camera.top = 28;
keyLight.shadow.camera.bottom = -28;
keyLight.shadow.bias = -0.00012;
keyLight.shadow.normalBias = 0.02;
keyLight.target.position.set(0, 1.5, 0);
scene.add(keyLight);
scene.add(keyLight.target);

const fillLight = new THREE.DirectionalLight(0x9fc4ff, 1.15);
fillLight.position.set(16, 18, -14);
fillLight.target.position.set(0, 2, 0);
scene.add(fillLight);
scene.add(fillLight.target);

const rimLight = new THREE.DirectionalLight(0xffdca8, 1.7);
rimLight.position.set(-8, 12, -34);
rimLight.target.position.set(0, 2, 0);
scene.add(rimLight);
scene.add(rimLight.target);

const topSpot = new THREE.SpotLight(0xfff6e6, 8.0, 80, Math.PI * 0.20, 0.62, 1.4);
topSpot.position.set(6, 32, 9);
topSpot.target.position.set(0, 1, 0);
topSpot.castShadow = true;
topSpot.shadow.mapSize.set(1024, 1024);
topSpot.shadow.bias = -0.00015;
scene.add(topSpot);
scene.add(topSpot.target);

// Soft local glints around the escapement.
const escapementGlow = new THREE.PointLight(0xffe7c8, 1.15, 14, 2.0);
escapementGlow.position.set(E.x + 1.5, 5.0, E.y + 1.8);
scene.add(escapementGlow);

// -----------------------------------------------------------------------------
// Post-processing
// -----------------------------------------------------------------------------

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));

let bokehPass: any = null;
try {
  bokehPass = new (BokehPass as any)(scene, camera, {
    focus: 55.0,
    aperture: 0.000055,
    maxblur: 0.0045,
  });
  composer.addPass(bokehPass);
} catch {
  bokehPass = null;
}
composer.addPass(new OutputPass());

composer.setSize(window.innerWidth, window.innerHeight);

// -----------------------------------------------------------------------------
// Simulation / state
// -----------------------------------------------------------------------------

let simTime = 0;
let explodeValue = 0;
let explodeTarget = 0;
let explodeAnimating = false;
let paused = false;

const watch: any = {
  parts,
  paused: false,
  reset: () => {
    simTime = 0;
    resetVisualAngles();
  },
  step: (dt: number) => {
    if (!Number.isFinite(dt)) return;
    simTime += dt;
    applyState(simTime);
  },
  state: () => computeState(simTime),
  explode: (f: number) => {
    const v = Math.max(0, Math.min(1, Number(f) || 0));
    explodeValue = v;
    explodeTarget = v;
    explodeAnimating = false;
    applyExplosion(explodeValue);
  },
  toggleExplode: () => {
    explodeTarget = explodeTarget > 0.5 ? 0 : 1;
    explodeAnimating = true;
    explodeValue = explodeValue;
  },
  isExploded: () => explodeTarget > 0.5,
};

Object.defineProperty(watch, 'paused', {
  get: () => paused,
  set: (v: boolean) => {
    paused = !!v;
  },
  enumerable: true,
  configurable: true,
});

function computeState(t: number): any {
  const k = Math.floor(5 * t);
  const tau = k / 5;

  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escapeAngle = -k * (2 * Math.PI) / 30;
  const fourthAngle = (2 * Math.PI * tau) / 60;
  const thirdAngle = -fourthAngle * (fourth.wheel.userData.pinion as number) / (third.wheel.userData.teeth as number);
  const centerAngle = (2 * Math.PI * tau) / 3600;
  const barrelAngle = -centerAngle * (center.wheel.userData.pinion as number) / (barrelRing.userData.teeth as number);
  const secondAngle = fourthAngle;
  const minuteAngle = centerAngle;
  const hourAngle = minuteAngle / 12;

  return {
    t,
    balance,
    pallet,
    escape: escapeAngle,
    fourth: fourthAngle,
    third: thirdAngle,
    center: centerAngle,
    barrel: barrelAngle,
    second: secondAngle,
    minute: minuteAngle,
    hour: hourAngle,
  };
}

const movingRefs: THREE.Object3D[] = [
  center.wheel, center.pinion,
  third.wheel, third.pinion,
  fourth.wheel, fourth.pinion,
  escape.wheel, escape.pinion,
  barrelRing, mainspring, arbor, ratchetWheel,
  palletFork, balanceWheel, hairspring,
  cannonPinion, minuteWheel, minutePinion, hourWheel,
  hourHand, minuteHand, secondHand,
];

function resetVisualAngles(): void {
  for (const o of movingRefs) o.rotation.y = 0;
  hairspring.scale.set(1, 1, 1);
  applyExplosion(explodeValue);
}

function applyState(t: number): void {
  const s = computeState(t);

  // Train wheels and their pinions.
  center.wheel.rotation.y = s.center;
  center.pinion.rotation.y = s.center;

  third.wheel.rotation.y = s.third;
  third.pinion.rotation.y = s.third;

  fourth.wheel.rotation.y = s.fourth;
  fourth.pinion.rotation.y = s.fourth;

  escape.wheel.rotation.y = s.escape;
  escape.pinion.rotation.y = s.escape;

  barrelRing.rotation.y = s.barrel;
  mainspring.rotation.y = s.barrel * 0.55;
  arbor.rotation.y = s.barrel;
  ratchetWheel.rotation.y = s.barrel;

  // Escapement.
  palletFork.rotation.y = s.pallet;
  balanceWheel.rotation.y = s.balance;

  // Hairspring breathing: subtle radial change plus a small rotation.
  const normalized = Math.sin(2 * Math.PI * 2.5 * t);
  const breath = 1.0 + 0.018 * normalized;
  hairspring.scale.set(breath, 1.0, breath);
  hairspring.rotation.y = s.balance * 0.14;

  // Motion works: cannon pinion turns with the center wheel.
  const minuteAngle = s.minute;
  cannonPinion.rotation.y = minuteAngle;
  minuteWheel.rotation.y = -minuteAngle * (cannonTeeth / minuteWheelTeeth);
  minutePinion.rotation.y = minuteWheel.rotation.y;
  hourWheel.rotation.y = s.hour;

  // Hands.
  minuteHand.rotation.y = s.minute;
  hourHand.rotation.y = s.hour;
  secondHand.rotation.y = s.second;

  // Keep the impulse pin's child rotation aligned with the balance automatically.
  // (It is a child of balanceWheel, so no separate rotation is needed.)
}

function applyExplosion(f: number): void {
  for (const part of parts) {
    const data = partByObject.get(part);
    if (!data) continue;
    part.position.set(
      data.base.x + data.dir.x * data.dist * f,
      data.base.y + data.dir.y * data.dist * f,
      data.base.z + data.dir.z * data.dist * f
    );
  }
}

// Initial state.
applyState(0);
explodeValue = 0;
explodeTarget = 0;
applyExplosion(0);

// -----------------------------------------------------------------------------
// UI: button and keyboard
// -----------------------------------------------------------------------------

const button = document.createElement('button');
button.textContent = 'Explode view (E)';
button.style.position = 'fixed';
button.style.left = '18px';
button.style.bottom = '18px';
button.style.padding = '9px 14px';
button.style.background = 'rgba(18,22,28,0.78)';
button.style.color = '#e9e3d3';
button.style.border = '1px solid rgba(220,200,150,0.45)';
button.style.borderRadius = '5px';
button.style.font = '600 13px Arial, Helvetica, sans-serif';
button.style.letterSpacing = '0.04em';
button.style.cursor = 'pointer';
button.style.zIndex = '10';
button.style.backdropFilter = 'blur(5px)';
button.addEventListener('click', () => {
  watch.toggleExplode();
});
document.body.appendChild(button);

const status = document.createElement('div');
status.textContent = 'ETA/Unitas 6497-1 · 18 000 vph · 2.5 Hz · 5 beats/s';
status.style.position = 'fixed';
status.style.right = '18px';
status.style.bottom = '18px';
status.style.color = 'rgba(235,228,210,0.72)';
status.style.font = '12px Arial, Helvetica, sans-serif';
status.style.letterSpacing = '0.03em';
status.style.pointerEvents = 'none';
status.style.zIndex = '10';
document.body.appendChild(status);

window.addEventListener('keydown', (ev: KeyboardEvent) => {
  if (ev.key === 'e' || ev.key === 'E') {
    watch.toggleExplode();
  }
});

// -----------------------------------------------------------------------------
// Resize
// -----------------------------------------------------------------------------

window.addEventListener('resize', () => {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
});

// -----------------------------------------------------------------------------
// Render loop
// -----------------------------------------------------------------------------

const clock = new THREE.Clock();
let firstFrame = true;

function animate(): void {
  const delta = Math.min(clock.getDelta(), 1 / 30);

  if (!paused) {
    watch.step(delta);
  }

  if (explodeAnimating) {
    const speed = 1.25;
    const stepAmt = speed * delta * Math.sign(explodeTarget - explodeValue);
    if (Math.abs(explodeTarget - explodeValue) <= Math.abs(stepAmt) || Math.abs(explodeTarget - explodeValue) < 0.0005) {
      explodeValue = explodeTarget;
      explodeAnimating = false;
    } else {
      explodeValue += stepAmt;
    }
    explodeValue = Math.max(0, Math.min(1, explodeValue));
    applyExplosion(explodeValue);
  }

  controls.update();

  const focusDist = camera.position.distanceTo(controls.target);
  if (bokehPass && bokehPass.uniforms && bokehPass.uniforms['focus']) {
    bokehPass.uniforms['focus'].value = focusDist;
  }

  composer.render(delta);

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
}

renderer.setAnimationLoop(animate);

// Expose for testing.
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__watch = watch;
(window as any).__controls = controls;
```