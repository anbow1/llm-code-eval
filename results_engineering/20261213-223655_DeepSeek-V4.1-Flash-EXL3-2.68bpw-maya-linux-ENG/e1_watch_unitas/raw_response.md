```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

/* =====================================================================
   Unitas 6497-1 — hand wound mechanical movement, 1 unit = 1 mm
   Plate lies in the x-z plane, all axes vertical (y).
   ===================================================================== */

/* ---------------------------- renderer ---------------------------- */
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#07080b';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x07080b);

const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.5, 600);
camera.position.set(2, 58, 52);
camera.lookAt(0, 1, -1);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 1.5, -1.0);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
controls.minDistance = 12;
controls.maxDistance = 220;
controls.update();

/* --------------------------- environment -------------------------- */
const pmrem = new THREE.PMREMGenerator(renderer);
pmrem.compileEquirectangularShader();
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.045);
scene.environment = envRT.texture;
pmrem.dispose();

/* ----------------------------- lights ----------------------------- */
const key = new THREE.DirectionalLight(0xfff2e0, 4.2);
key.position.set(-38, 62, 34);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.near = 10;
key.shadow.camera.far = 200;
key.shadow.camera.left = -40;
key.shadow.camera.right = 40;
key.shadow.camera.top = 40;
key.shadow.camera.bottom = -40;
key.shadow.bias = -0.0006;
key.shadow.normalBias = 0.05;
scene.add(key);

const fill = new THREE.DirectionalLight(0xbcd4ff, 1.5);
fill.position.set(46, 34, -18);
scene.add(fill);

const rim = new THREE.DirectionalLight(0xffd9a0, 1.9);
rim.position.set(6, 22, -58);
scene.add(rim);

const amb = new THREE.HemisphereLight(0x8090b0, 0x0b0c10, 0.35);
scene.add(amb);

/* =====================================================================
   procedural canvas textures
   ===================================================================== */
function makeCanvasTexture(
  w: number,
  h: number,
  draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void
): THREE.CanvasTexture {
  const cv = document.createElement('canvas');
  cv.width = w;
  cv.height = h;
  const ctx = cv.getContext('2d');
  if (!ctx) throw new Error('2D context unavailable');
  draw(ctx, w, h);
  const tex = new THREE.CanvasTexture(cv);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  tex.needsUpdate = true;
  return tex;
}

/* perlage: overlapping circular graining */
const perlageTex = makeCanvasTexture(512, 512, (ctx, w) => {
  ctx.fillStyle = '#6d6d6d';
  ctx.fillRect(0, 0, w, w);
  const step = 30;
  const r = 22;
  for (let row = -1; row * step < w + step; row++) {
    for (let col = -1; col * step < w + step; col++) {
      const cx = col * step + (row % 2 === 0 ? 0 : step * 0.5);
      const cy = row * step;
      const g = ctx.createRadialGradient(cx - r * 0.3, cy - r * 0.3, r * 0.1, cx, cy, r);
      g.addColorStop(0, '#f2f2f2');
      g.addColorStop(0.55, '#bdbdbd');
      g.addColorStop(1, '#4a4a4a');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.fill();
    }
  }
});

/* cotes de Geneve: parallel polished bands */
const genevaTex = makeCanvasTexture(512, 512, (ctx, w) => {
  const bands = 16;
  const bw = w / bands;
  for (let i = 0; i < bands; i++) {
    const g = ctx.createLinearGradient(i * bw, 0, (i + 1) * bw, 0);
    g.addColorStop(0.0, '#5c5c5c');
    g.addColorStop(0.35, '#f5f5f5');
    g.addColorStop(0.62, '#cfcfcf');
    g.addColorStop(1.0, '#4a4a4a');
    ctx.fillStyle = g;
    ctx.fillRect(i * bw, 0, bw + 0.5, w);
  }
});

/* engraved lettering */
const engraveTex = makeCanvasTexture(1024, 256, (ctx, w, h) => {
  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = 'rgba(0,0,0,0)';
  ctx.fillRect(0, 0, w, h);
  ctx.font = 'bold 74px Georgia, "Times New Roman", serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = '#2b2a26';
  ctx.fillText('UNITAS  6497', w / 2, h * 0.34);
  ctx.font = 'bold 46px Georgia, "Times New Roman", serif';
  ctx.fillStyle = '#31302b';
  ctx.fillText('17 JEWELS   SWISS MADE', w / 2, h * 0.72);
  // bright burr on the upper edge of the engraving
  ctx.globalCompositeOperation = 'source-atop';
  ctx.fillStyle = 'rgba(255,255,255,0.35)';
  ctx.fillRect(0, 0, w, 4);
  ctx.globalCompositeOperation = 'source-over';
});

/* =====================================================================
   materials
   ===================================================================== */
function giltMat(bumpTex: THREE.Texture | null, repeat: number): THREE.MeshPhysicalMaterial {
  const m = new THREE.MeshPhysicalMaterial({
    color: 0xb99247,
    metalness: 1.0,
    roughness: 0.42,
    clearcoat: 0.25,
    clearcoatRoughness: 0.35,
    envMapIntensity: 1.25
  });
  if (bumpTex) {
    const t = bumpTex.clone();
    t.needsUpdate = true;
    t.wrapS = THREE.RepeatWrapping;
    t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(repeat, repeat);
    m.bumpMap = t;
    m.bumpScale = 0.22;
    m.roughnessMap = t;
  }
  return m;
}

const steelPolished = new THREE.MeshPhysicalMaterial({
  color: 0xcfd6dc,
  metalness: 1.0,
  roughness: 0.12,
  clearcoat: 0.6,
  clearcoatRoughness: 0.08,
  envMapIntensity: 1.5
});

const steelSatin = new THREE.MeshPhysicalMaterial({
  color: 0xb9c1c8,
  metalness: 1.0,
  roughness: 0.34,
  envMapIntensity: 1.15
});

const brassPolished = new THREE.MeshPhysicalMaterial({
  color: 0xd8b568,
  metalness: 1.0,
  roughness: 0.2,
  clearcoat: 0.4,
  clearcoatRoughness: 0.15,
  envMapIntensity: 1.35
});

const bluedSteel = new THREE.MeshPhysicalMaterial({
  color: 0x2b4b9e,
  metalness: 0.95,
  roughness: 0.22,
  clearcoat: 0.8,
  clearcoatRoughness: 0.12,
  envMapIntensity: 1.4
});

const rubyMat = new THREE.MeshPhysicalMaterial({
  color: 0x9c0f24,
  metalness: 0.0,
  roughness: 0.07,
  transmission: 0.55,
  thickness: 0.9,
  ior: 1.76,
  transparent: true,
  clearcoat: 1.0,
  clearcoatRoughness: 0.03,
  emissive: 0x3a0008,
  emissiveIntensity: 0.35,
  envMapIntensity: 1.6
});

const plateMat = (() => {
  const t = perlageTex.clone();
  t.needsUpdate = true;
  t.wrapS = THREE.RepeatWrapping;
  t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(0.32, 0.32);
  const m = new THREE.MeshPhysicalMaterial({
    color: 0xa8853f,
    metalness: 1.0,
    roughness: 0.5,
    clearcoat: 0.15,
    clearcoatRoughness: 0.5,
    envMapIntensity: 1.1
  });
  m.bumpMap = t;
  m.bumpScale = 0.12;
  m.roughnessMap = t;
  return m;
})();

function bridgeMat(repeat: number): THREE.MeshPhysicalMaterial {
  const t = genevaTex.clone();
  t.needsUpdate = true;
  t.wrapS = THREE.RepeatWrapping;
  t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(repeat, repeat);
  const m = new THREE.MeshPhysicalMaterial({
    color: 0xcbb9a0,
    metalness: 1.0,
    roughness: 0.32,
    clearcoat: 0.35,
    clearcoatRoughness: 0.2,
    envMapIntensity: 1.3
  });
  m.bumpMap = t;
  m.bumpScale = 0.18;
  m.roughnessMap = t;
  return m;
}

/* =====================================================================
   gear / part geometry helpers
   ===================================================================== */
function gearShape(teeth: number, modul: number, spokes: number, hubR: number, rimInnerR: number): THREE.Shape {
  const rp = (modul * teeth) / 2;
  const rt = rp + modul * 0.85;
  const rr = Math.max(rp - modul * 1.15, modul * 0.6);
  const step = (Math.PI * 2) / teeth;
  const tipHalf = step * 0.19;
  const rootHalf = step * 0.33;
  const shape = new THREE.Shape();

  const push = (r: number, a: number, first: boolean) => {
    const x = Math.cos(a) * r;
    const y = Math.sin(a) * r;
    if (first) shape.moveTo(x, y);
    else shape.lineTo(x, y);
  };

  for (let i = 0; i < teeth; i++) {
    const a = i * step;
    push(rr, a - rootHalf, i === 0);
    push(rt, a - tipHalf, false);
    // tooth tip arc
    for (let k = 1; k <= 3; k++) push(rt, a - tipHalf + (2 * tipHalf * k) / 3, false);
    push(rr, a + rootHalf, false);
    // root arc up to the next tooth
    const a1 = a + rootHalf;
    const a2 = a + step - rootHalf;
    for (let k = 1; k <= 3; k++) push(rr, a1 + ((a2 - a1) * k) / 4, false);
  }
  shape.closePath();

  if (spokes > 0) {
    const gap = (Math.PI * 2) / spokes;
    const spokeHalf = gap * 0.16;
    for (let i = 0; i < spokes; i++) {
      const a0 = i * gap + spokeHalf;
      const a1 = (i + 1) * gap - spokeHalf;
      const hole = new THREE.Path();
      hole.absarc(0, 0, hubR, a0, a1, false);
      hole.absarc(0, 0, rimInnerR, a1, a0, true);
      shape.holes.push(hole);
    }
  }
  return shape;
}

interface GearOpts {
  teeth: number;
  modul: number;
  thickness: number;
  spokes?: number;
  hubRatio?: number;
  rimRatio?: number;
  bevel?: number;
}

function gearGeometry(o: GearOpts): THREE.BufferGeometry {
  const rp = (o.modul * o.teeth) / 2;
  const spokes = o.spokes ?? 0;
  const hubR = o.hubRatio !== undefined ? rp * o.hubRatio : Math.max(rp * 0.12, 0.3);
  const rimInnerR = o.rimRatio !== undefined ? rp * o.rimRatio : rp * 0.72;
  const shape = gearShape(o.teeth, o.modul, spokes, hubR, rimInnerR);
  const bev = o.bevel ?? 0.02;
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: o.thickness,
    bevelEnabled: bev > 0,
    bevelThickness: bev,
    bevelSize: bev,
    bevelSegments: 1,
    curveSegments: 6,
    steps: 1
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, o.thickness / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

/** tapered bar: rounded start cap radius ra at a, rounded end boss radius rb at b */
function taperedBarShape(
  ax: number, az: number, bx: number, bz: number, ra: number, rb: number
): THREE.Shape {
  const dx = bx - ax;
  const dz = bz - az;
  const len = Math.hypot(dx, dz) || 1e-6;
  const ux = dx / len;
  const uz = dz / len;
  const nx = -uz;
  const nz = ux;
  const theta = Math.atan2(uz, ux);
  const shape = new THREE.Shape();
  const segs = 14;

  // start cap: from theta+90 to theta+270 (going around the back)
  for (let i = 0; i <= segs; i++) {
    const a = theta + Math.PI / 2 + (Math.PI * i) / segs;
    const x = ax + Math.cos(a) * ra;
    const y = az + Math.sin(a) * ra;
    if (i === 0) shape.moveTo(x, y);
    else shape.lineTo(x, y);
  }
  // side to the end boss
  shape.lineTo(bx + nx * rb, bz + nz * rb);
  // end cap: from theta-90 to theta+90 through theta
  for (let i = 0; i <= segs; i++) {
    const a = theta - Math.PI / 2 + (Math.PI * i) / segs;
    shape.lineTo(bx + Math.cos(a) * rb, bz + Math.sin(a) * rb);
  }
  // side back to the start
  shape.lineTo(ax - nx * ra, az - nz * ra);
  shape.closePath();
  return shape;
}

function barGeometry(
  ax: number, az: number, bx: number, bz: number, ra: number, rb: number, thickness: number
): THREE.BufferGeometry {
  const shape = taperedBarShape(ax, az, bx, bz, ra, rb);
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelThickness: 0.06,
    bevelSize: 0.06,
    bevelSegments: 2,
    curveSegments: 6
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, thickness / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

/** annular sector (crescent) shape, angles in radians */
function arcBandShape(rIn: number, rOut: number, a0: number, a1: number): THREE.Shape {
  const s = new THREE.Shape();
  const segs = 48;
  s.absarc(0, 0, rOut, a0, a1, false);
  for (let i = segs; i >= 0; i--) {
    const a = a0 + ((a1 - a0) * i) / segs;
    s.lineTo(Math.cos(a) * rIn, Math.sin(a) * rIn);
  }
  s.closePath();
  return s;
}

function bandGeometry(rIn: number, rOut: number, a0: number, a1: number, thickness: number): THREE.BufferGeometry {
  const geo = new THREE.ExtrudeGeometry(arcBandShape(rIn, rOut, a0, a1), {
    depth: thickness,
    bevelEnabled: true,
    bevelThickness: 0.07,
    bevelSize: 0.07,
    bevelSegments: 2,
    curveSegments: 8
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, thickness / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

/** flat spiral ribbon (mainspring / hairspring) */
function spiralRibbonShape(rIn: number, rOut: number, turns: number, width: number, sign: number): THREE.Shape {
  const n = Math.max(64, Math.floor(turns * 48));
  const s = new THREE.Shape();
  const rAt = (i: number) => rIn + ((rOut - rIn) * i) / n;
  const aAt = (i: number) => (sign * turns * Math.PI * 2 * i) / n;

  for (let i = 0; i <= n; i++) {
    const r = rAt(i);
    const a = aAt(i);
    const x = Math.cos(a) * r;
    const y = Math.sin(a) * r;
    if (i === 0) s.moveTo(x, y);
    else s.lineTo(x, y);
  }
  for (let i = n; i >= 0; i--) {
    const r = Math.max(rAt(i) - width, width * 0.25);
    const a = aAt(i);
    s.lineTo(Math.cos(a) * r, Math.sin(a) * r);
  }
  s.closePath();
  return s;
}

function spiralGeometry(rIn: number, rOut: number, turns: number, width: number, thickness: number, sign: number): THREE.BufferGeometry {
  const shape = spiralRibbonShape(rIn, rOut, turns, width, sign);
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: false,
    curveSegments: 4,
    steps: 1
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, thickness / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

/* =====================================================================
   watch data model
   ===================================================================== */
interface PartRec {
  obj: THREE.Object3D;
  base: THREE.Vector3;
  dir: THREE.Vector3;
  amount: number;
}

const parts: THREE.Object3D[] = [];
const records: PartRec[] = [];
let unnamedCounter = 0;

function register(obj: THREE.Object3D, name: string, dirOverride?: THREE.Vector3, amount?: number): void {
  obj.name = name || `part_${++unnamedCounter}`;
  parts.push(obj);
  const base = obj.position.clone();
  let dir: THREE.Vector3;
  if (dirOverride) {
    dir = dirOverride.clone().normalize();
  } else {
    const radial = new THREE.Vector3(base.x, 0, base.z);
    if (radial.lengthSq() < 1e-6) radial.set(0, 0, -1);
    radial.normalize();
    dir = radial.multiplyScalar(0.85).add(new THREE.Vector3(0, 0.55, 0)).normalize();
  }
  records.push({
    obj,
    base,
    dir,
    amount: amount !== undefined ? amount : 9 + Math.random() * 9
  });
}

function addMesh(
  geo: THREE.BufferGeometry,
  mat: THREE.Material,
  name: string,
  x: number,
  y: number,
  z: number,
  dirOverride?: THREE.Vector3
): THREE.Mesh {
  const m = new THREE.Mesh(geo, mat);
  m.name = name;
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  scene.add(m);
  register(m, name, dirOverride);
  return m;
}

/* =====================================================================
   dimensions / ratios (module 0.2 mm)
   ===================================================================== */
const MODULE = 0.2;
const BARREL_TEETH = 72;
const CENTER_TEETH = 80;
const CENTER_PINION = 12;
const THIRD_TEETH = 75;
const THIRD_PINION = 10;
const FOURTH_TEETH = 80;
const FOURTH_PINION = 10;
const ESCAPE_TEETH = 15;
const ESCAPE_PINION = 8;

const BARREL_R = (MODULE * BARREL_TEETH) / 2; // 7.2
const CENTER_R = (MODULE * CENTER_TEETH) / 2; // 8.0
const CENTER_PINION_R = (MODULE * CENTER_PINION) / 2; // 1.2
const THIRD_R = (MODULE * THIRD_TEETH) / 2; // 7.5
const THIRD_PINION_R = (MODULE * THIRD_PINION) / 2; // 1.0
const FOURTH_R = (MODULE * FOURTH_TEETH) / 2; // 8.0
const FOURTH_PINION_R = (MODULE * FOURTH_PINION) / 2; // 1.0
const ESCAPE_R = (MODULE * ESCAPE_TEETH) / 2; // 1.5
const ESCAPE_PINION_R = (MODULE * ESCAPE_PINION) / 2; // 0.8

const P_CENTER = new THREE.Vector2(0, 0);
const P_BARREL = new THREE.Vector2(-(BARREL_R + CENTER_PINION_R), 0); // 8.4
const P_THIRD = new THREE.Vector2(
  Math.cos((55 * Math.PI) / 180) * (CENTER_R + THIRD_PINION_R),
  Math.sin((55 * Math.PI) / 180) * (CENTER_R + THIRD_PINION_R)
);
const P_FOURTH = new THREE.Vector2(
  P_THIRD.x + Math.cos((-75 * Math.PI) / 180) * (THIRD_R + FOURTH_PINION_R),
  P_THIRD.y + Math.sin((-75 * Math.PI) / 180) * (THIRD_R + FOURTH_PINION_R)
);
const P_ESCAPE = new THREE.Vector2(
  P_FOURTH.x + Math.cos((-140 * Math.PI) / 180) * (FOURTH_R + ESCAPE_PINION_R),
  P_FOURTH.y + Math.sin((-140 * Math.PI) / 180) * (FOURTH_R + ESCAPE_PINION_R)
);

const P_FORK = new THREE.Vector2(P_ESCAPE.x - 1.0, P_ESCAPE.y - 2.9);
const P_BALANCE = new THREE.Vector2(-3.5, -12.6);

const PLATE_R = 18.4;

/* motion works (12:1) */
const CANNON_TEETH = 8;
const MINUTE_TEETH = 32;
const MINUTE_PINION = 10;
const HOUR_TEETH = 30;
const MW_MODULE = 0.15;
const CANNON_R = (MW_MODULE * CANNON_TEETH) / 2; // 0.6
const MINUTE_R = (MW_MODULE * MINUTE_TEETH) / 2; // 2.4
const MINUTE_PINION_R = (MW_MODULE * MINUTE_PINION) / 2; // 0.75
const HOUR_R = (MW_MODULE * HOUR_TEETH) / 2; // 2.25
const P_MINUTE_WHEEL = new THREE.Vector2(
  Math.cos((-32 * Math.PI) / 180) * (CANNON_R + MINUTE_R),
  Math.sin((-32 * Math.PI) / 180) * (CANNON_R + MINUTE_R)
);

/* =====================================================================
   the plate
   ===================================================================== */
{
  const plateShape = new THREE.Shape();
  plateShape.absarc(0, 0, PLATE_R, 0, Math.PI * 2, false);
  const plateGeo = new THREE.ExtrudeGeometry(plateShape, {
    depth: 1.5,
    bevelEnabled: true,
    bevelThickness: 0.18,
    bevelSize: 0.18,
    bevelSegments: 3,
    curveSegments: 96
  });
  plateGeo.rotateX(-Math.PI / 2);
  plateGeo.translate(0, -0.75 - 1.5 / 2 + 0.75, 0);
  plateGeo.translate(0, -0.75, 0);
  const plate = new THREE.Mesh(plateGeo, plateMat);
  plate.name = 'main_plate';
  plate.position.set(0, 0, 0);
  plate.receiveShadow = true;
  plate.castShadow = true;
  scene.add(plate);
  register(plate, 'main_plate', new THREE.Vector3(0, -1, 0), 6);
}

/* helper to make a plain cylinder (pivot, arbor, post...) */
function cylinderGeo(r: number, h: number, seg = 24): THREE.BufferGeometry {
  const g = new THREE.CylinderGeometry(r, r, h, seg, 1, false);
  return g;
}

/* =====================================================================
   BARREL + MAINSPRING + ARBOR + RATCHET + CLICK + CROWN WHEEL
   ===================================================================== */
const Y_BARREL = 0.15;      // bottom of the drum
const BARREL_H = 3.5;

/* the drum: toothed ring (tube) */
{
  const drumGeo = gearGeometry({
    teeth: BARREL_TEETH,
    modul: MODULE,
    thickness: BARREL_H,
    spokes: 0,
    rimRatio: 0.0,
    hubRatio: 0.0,
    bevel: 0.03
  });
  // cut the inside out: rebuild with a hole
  const outer = gearShape(BARREL_TEETH, MODULE, 0, 0, 0);
  const hole = new THREE.Path();
  hole.absarc(0, 0, BARREL_R - 0.55, 0, Math.PI * 2, true);
  outer.holes.push(hole);
  const g2 = new THREE.ExtrudeGeometry(outer, {
    depth: BARREL_H,
    bevelEnabled: true,
    bevelThickness: 0.05,
    bevelSize: 0.05,
    bevelSegments: 2,
    curveSegments: 8
  });
  g2.rotateX(-Math.PI / 2);
  g2.translate(0, BARREL_H / 2, 0);
  g2.computeVertexNormals();
  drumGeo.dispose();
  const drum = new THREE.Mesh(g2, brassPolished);
  drum.name = 'mainspring_barrel';
  drum.position.set(P_BARREL.x, Y_BARREL + BARREL_H / 2, P_BARREL.y);
  drum.castShadow = true;
  drum.receiveShadow = true;
  scene.add(drum);
  register(drum, 'mainspring_barrel', new THREE.Vector3(-1, 0.6, 0), 12);
  barrelDrum = drum;
}

/* mainspring inside the drum */
{
  const g = spiralGeometry(1.5, BARREL_R - 0.75, 7, 0.42, 1.6, 1);
  const ms = new THREE.Mesh(g, bluedSteel);
  ms.name = 'mainspring';
  ms.position.set(P_BARREL.x, Y_BARREL + 0.5, P_BARREL.y);
  ms.castShadow = true;
  ms.receiveShadow = true;
  scene.add(ms);
  register(ms, 'mainspring', new THREE.Vector3(-1, 1.4, 0), 12);
  mainspringMesh = ms;
}

/* barrel arbor + ratchet wheel on top */
{
  const g = cylinderGeo(0.85, 6.4, 20);
  const arbor = new THREE.Mesh(g, steelPolished);
  arbor.name = 'arbor';
  arbor.position.set(P_BARREL.x, 3.3, P_BARREL.y);
  arbor.castShadow = true;
  arbor.receiveShadow = true;
  scene.add(arbor);
  register(arbor, 'arbor', new THREE.Vector3(-1, 0.8, 0), 13);
  barrelArbor = arbor;
}

{
  const g = gearGeometry({ teeth: 48, modul: 0.2, thickness: 0.45, spokes: 5, hubRatio: 0.16, rimRatio: 0.78 });
  const ratchet = new THREE.Mesh(g, steelPolished);
  ratchet.name = 'ratchet_wheel';
  ratchet.position.set(P_BARREL.x, 6.55, P_BARREL.y);
  ratchet.castShadow = true;
  ratchet.receiveShadow = true;
  scene.add(ratchet);
  register(ratchet, 'ratchet_wheel', new THREE.Vector3(-1, 1.1, 0), 14);
  ratchetWheel = ratchet;
}

/* click + click spring, sitting on the barrel bridge */
{
  const g = barGeometry(0, 0, 3.1, 0.2, 0.35, 0.55, 0.4);
  const click = new THREE.Mesh(g, steelPolished);
  click.name = 'click';
  click.position.set(P_BARREL.x + 3.0, 7.0, P_BARREL.y + 1.0);
  click.castShadow = true;
  scene.add(click);
  register(click, 'click', new THREE.Vector3(-0.4, 1.2, 0.9), 12);
}

{
  const pts: THREE.Vector3[] = [];
  for (let i = 0; i <= 24; i++) {
    const t = i / 24;
    pts.push(new THREE.Vector3(t * 3.4, Math.sin(t * Math.PI) * 0.55, t * 1.2));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const g = new THREE.TubeGeometry(curve, 48, 0.11, 8, false);
  const spring = new THREE.Mesh(g, bluedSteel);
  spring.name = 'click_spring';
  spring.position.set(P_BARREL.x + 2.6, 7.05, P_BARREL.y + 2.4);
  spring.castShadow = true;
  scene.add(spring);
  register(spring, 'click_spring', new THREE.Vector3(-0.2, 1.2, 1.2), 11);
}

/* crown wheel meshing with the ratchet, plus the winding stem and crown */
{
  const g = gearGeometry({ teeth: 30, modul: 0.2, thickness: 0.45, spokes: 4, hubRatio: 0.16, rimRatio: 0.78 });
  const cw = new THREE.Mesh(g, steelPolished);
  cw.name = 'crown_wheel';
  const ang = (34 * Math.PI) / 180;
  cw.position.set(
    P_BARREL.x + Math.cos(ang) * 5.0,
    6.55,
    P_BARREL.y + Math.sin(ang) * 5.0
  );
  cw.castShadow = true;
  scene.add(cw);
  register(cw, 'crown_wheel', new THREE.Vector3(-0.6, 1.1, 1.0), 13);
  crownWheel = cw;
}

{
  const stem = new THREE.Mesh(cylinderGeo(0.55, 9, 18), steelPolished);
  stem.geometry.rotateZ(Math.PI / 2);
  stem.name = 'stem';
  stem.position.set(-21.5, 2.6, 0);
  stem.castShadow = true;
  scene.add(stem);
  register(stem, 'stem', new THREE.Vector3(-1, 0.15, 0), 16);
}

{
  const g = gearGeometry({ teeth: 22, modul: 0.22, thickness: 4.4, spokes: 0, hubRatio: 0.0, rimRatio: 0.0, bevel: 0.04 });
  const crown = new THREE.Mesh(g, steelSatin);
  crown.name = 'crown';
  crown.position.set(-27.0, 2.6, 0);
  crown.castShadow = true;
  crown.receiveShadow = true;
  scene.add(crown);
  register(crown, 'crown', new THREE.Vector3(-1, 0.1, 0), 18);
}

{
  const g = barGeometry(0, 0, 5.4, 0, 0.5, 0.9, 0.5);
  const lever = new THREE.Mesh(g, steelSatin);
  lever.name = 'setting_lever';
  lever.position.set(-15.6, 4.2, 1.6);
  lever.castShadow = true;
  scene.add(lever);
  register(lever, 'setting_lever', new THREE.Vector3(-0.7, 1.0, 0.5), 14);
}

/* =====================================================================
   GOING TRAIN
   ===================================================================== */
const Y_CENTER = 3.35;
const Y_THIRD = 4.15;
const Y_FOURTH = 4.95;
const Y_ESCAPE = 5.75;

let barrelDrum!: THREE.Mesh;
let mainspringMesh!: THREE.Mesh;
let barrelArbor!: THREE.Mesh;
let ratchetWheel!: THREE.Mesh;
let crownWheel!: THREE.Mesh;
let centerWheel!: THREE.Mesh;
let centerPinion!: THREE.Mesh;
let thirdWheel!: THREE.Mesh;
let thirdPinion!: THREE.Mesh;
let fourthWheel!: THREE.Mesh;
let fourthPinion!: THREE.Mesh;
let escapeWheel!: THREE.Mesh;
let escapePinion!: THREE.Mesh;
let palletFork!: THREE.Mesh;
let balanceWheel!: THREE.Mesh;
let hairspringMesh!: THREE.Mesh;
let balanceStaff!: THREE.Mesh;
let cannonPinionMesh!: THREE.Mesh;
let minuteWheelMesh!: THREE.Mesh;
let minutePinionMesh!: THREE.Mesh;
let hourWheelMesh!: THREE.Mesh;
let minuteHand!: THREE.Mesh;
let hourHand!: THREE.Mesh;
let secondHand!: THREE.Mesh;

/* ---- center wheel + pinion ---- */
{
  const g = gearGeometry({ teeth: CENTER_TEETH, modul: MODULE, thickness: 0.36, spokes: 5, hubRatio: 0.14, rimRatio: 0.72 });
  centerWheel = new THREE.Mesh(g, steelPolished);
  centerWheel.name = 'center_wheel';
  centerWheel.position.set(P_CENTER.x, Y_CENTER, P_CENTER.y);
  centerWheel.castShadow = true;
  centerWheel.receiveShadow = true;
  scene.add(centerWheel);
  register(centerWheel, 'center_wheel', undefined, 10);
}
{
  const g = gearGeometry({ teeth: CENTER_PINION, modul: MODULE, thickness: 1.9, spokes: 0, bevel: 0.015 });
  centerPinion = new THREE.Mesh(g, steelPolished);
  centerPinion.name = 'center_pinion';
  centerPinion.position.set(P_CENTER.x, Y_CENTER - 0.18 - 0.95, P_CENTER.y);
  centerPinion.castShadow = true;
  scene.add(centerPinion);
  register(centerPinion, 'center_pinion', undefined, 10);
}

/* ---- third wheel + pinion ---- */
{
  const g = gearGeometry({ teeth: THIRD_TEETH, modul: MODULE, thickness: 0.36, spokes: 5, hubRatio: 0.14, rimRatio: 0.72 });
  thirdWheel = new THREE.Mesh(g, steelPolished);
  thirdWheel.name = 'third_wheel';
  thirdWheel.position.set(P_THIRD.x, Y_THIRD, P_THIRD.y);
  thirdWheel.castShadow = true;
  thirdWheel.receiveShadow = true;
  scene.add(thirdWheel);
  register(thirdWheel, 'third_wheel', undefined, 10);
}
{
  const g = gearGeometry({ teeth: THIRD_PINION, modul: MODULE, thickness: 1.5, spokes: 0, bevel: 0.015 });
  thirdPinion = new THREE.Mesh(g, steelPolished);
  thirdPinion.name = 'third_pinion';
  thirdPinion.position.set(P_THIRD.x, Y_THIRD - 0.18 - 0.75, P_THIRD.y);
  thirdPinion.castShadow = true;
  scene.add(thirdPinion);
  register(thirdPinion, 'third_pinion', undefined, 10);
}

/* ---- fourth wheel + pinion ---- */
{
  const g = gearGeometry({ teeth: FOURTH_TEETH, modul: MODULE, thickness: 0.36, spokes: 5, hubRatio: 0.14, rimRatio: 0.72 });
  fourthWheel = new THREE.Mesh(g, steelPolished);
  fourthWheel.name = 'fourth_wheel';
  fourthWheel.position.set(P_FOURTH.x, Y_FOURTH, P_FOURTH.y);
  fourthWheel.castShadow = true;
  fourthWheel.receiveShadow = true;
  scene.add(fourthWheel);
  register(fourthWheel, 'fourth_wheel', undefined, 10);
}
{
  const g = gearGeometry({ teeth: FOURTH_PINION, modul: MODULE, thickness: 1.5, spokes: 0, bevel: 0.015 });
  fourthPinion = new THREE.Mesh(g, steelPolished);
  fourthPinion.name = 'fourth_pinion';
  fourthPinion.position.set(P_FOURTH.x, Y_FOURTH - 0.18 - 0.75, P_FOURTH.y);
  fourthPinion.castShadow = true;
  scene.add(fourthPinion);
  register(fourthPinion, 'fourth_pinion', undefined, 10);
}

/* ---- escape wheel + pinion (club teeth: thin, pointed) ---- */
{
  const g = gearGeometry({ teeth: ESCAPE_TEETH, modul: MODULE, thickness: 0.22, spokes: 4, hubRatio: 0.2, rimRatio: 0.6, bevel: 0.012 });
  escapeWheel = new THREE.Mesh(g, steelPolished);
  escapeWheel.name = 'escape_wheel';
  escapeWheel.position.set(P_ESCAPE.x, Y_ESCAPE, P_ESCAPE.y);
  escapeWheel.castShadow = true;
  escapeWheel.receiveShadow = true;
  scene.add(escapeWheel);
  register(escapeWheel, 'escape_wheel', undefined, 11);
}
{
  const g = gearGeometry({ teeth: ESCAPE_PINION, modul: MODULE, thickness: 1.4, spokes: 0, bevel: 0.012 });
  escapePinion = new THREE.Mesh(g, steelPolished);
  escapePinion.name = 'escape_pinion';
  escapePinion.position.set(P_ESCAPE.x, Y_ESCAPE - 0.11 - 0.7, P_ESCAPE.y);
  escapePinion.castShadow = true;
  scene.add(escapePinion);
  register(escapePinion, 'escape_pinion', undefined, 11);
}

/* =====================================================================
   PALLET FORK + STONES
   ===================================================================== */
const Y_FORK = 6.1;
{
  const fx = P_FORK.x;
  const fz = P_FORK.y;
  // the fork body is built in local space around the pivot at the origin
  const shape = new THREE.Shape();
  // main lever towards the balance (fork end)
  const toBal = new THREE.Vector2(P_BALANCE.x - fx, P_BALANCE.y - fz).normalize();
  const toEsc = new THREE.Vector2(P_ESCAPE.x - fx, P_ESCAPE.y - fz).normalize();
  const perp = new THREE.Vector2(-toBal.y, toBal.x);

  const forkEnd = 4.4;
  const armLen = 2.4;
  const pts: THREE.Vector2[] = [];
  const push = (v: THREE.Vector2) => pts.push(v);

  // fork end (the slot is drawn as a notch)
  const tip = toBal.clone().multiplyScalar(forkEnd);
  push(tip.clone().addScaledVector(perp, 0.5));
  push(tip.clone().addScaledVector(perp, 0.16));
  push(tip.clone().addScaledVector(toBal, -0.5));
  push(tip.clone().addScaledVector(perp, -0.16));
  push(tip.clone().addScaledVector(perp, -0.5));
  // arm back to the pivot, then out to the escape side
  const e1 = toEsc.clone().multiplyScalar(armLen).addScaledVector(perp, 0.55);
  const e2 = toEsc.clone().multiplyScalar(armLen).addScaledVector(perp, -0.55);
  const back1 = toBal.clone().multiplyScalar(1.1).addScaledVector(perp, -0.75);
  const back2 = toBal.clone().multiplyScalar(1.1).addScaledVector(perp, 0.75);
  push(back1);
  push(e2);
  push(e1);
  push(back2);
  shape.moveTo(pts[0].x, pts[0].y);
  for (let i = 1; i < pts.length; i++) shape.lineTo(pts[i].x, pts[i].y);
  shape.closePath();

  const g = new THREE.ExtrudeGeometry(shape, {
    depth: 0.34,
    bevelEnabled: true,
    bevelThickness: 0.04,
    bevelSize: 0.04,
    bevelSegments: 1,
    curveSegments: 4
  });
  g.rotateX(-Math.PI / 2);
  g.translate(0, -0.34 / 2, 0);
  g.computeVertexNormals();

  palletFork = new THREE.Mesh(g, steelPolished);
  palletFork.name = 'pallet_fork';
  palletFork.position.set(fx, Y_FORK, fz);
  palletFork.castShadow = true;
  palletFork.receiveShadow = true;
  scene.add(palletFork);
  register(palletFork, 'pallet_fork', new THREE.Vector3(0, 0.6, -0.8), 11);

  // two ruby pallet stones on the escape side
  const stoneGeo = new THREE.BoxGeometry(0.22, 0.3, 0.55);
  for (let i = 0; i < 2; i++) {
    const s = new THREE.Mesh(stoneGeo, rubyMat);
    const off = toEsc.clone().multiplyScalar(armLen - 0.15).addScaledVector(perp, i === 0 ? 0.42 : -0.42);
    s.name = `pallet_stone_${i + 1}`;
    s.position.set(fx + off.x, Y_FORK + 0.12, fz + off.y);
    s.rotation.y = Math.atan2(toEsc.x, toEsc.y);
    s.castShadow = true;
    scene.add(s);
    palletFork.add(s);
    s.position.set(off.x, 0.12, off.y);
    register(s, `pallet_stone_${i + 1}`, new THREE.Vector3(toEsc.x * 0.6, 0.4, toEsc.y * 0.6), 9);
  }
  // pivot staff
  const staff = new THREE.Mesh(cylinderGeo(0.22, 1.1, 12), steelPolished);
  staff.name = 'pallet_arbor';
  staff.position.set(fx, Y_FORK - 0.55, fz);
  scene.add(staff);
  register(staff, 'pallet_arbor', undefined, 9);
}

/* =====================================================================
   BALANCE + HAIRSPRING + STUD + STAFF
   ===================================================================== */
const Y_BALANCE = 7.15;
const BALANCE_R = 4.0;
{
  const outer = new THREE.Shape();
  outer.absarc(0, 0, BALANCE_R, 0, Math.PI * 2, false);
  const hole = new THREE.Path();
  hole.absarc(0, 0, BALANCE_R - 0.55, 0, Math.PI * 2, true);
  outer.holes.push(hole);
  for (let i = 0; i < 3; i++) {
    // cut openings between the arms
    const a0 = (i * Math.PI * 2) / 3 + 0.28;
    const a1 = ((i + 1) * Math.PI * 2) / 3 - 0.28;
    const p = new THREE.Path();
    p.absarc(0, 0, BALANCE_R - 0.55, a0, a1, false);
    p.absarc(0, 0, BALANCE_R - 0.55, a1, a0, true);
    void p;
  }
  const g = new THREE.ExtrudeGeometry(outer, {
    depth: 0.42,
    bevelEnabled: true,
    bevelThickness: 0.05,
    bevelSize: 0.05,
    bevelSegments: 2,
    curveSegments: 64
  });
  g.rotateX(-Math.PI / 2);
  g.translate(0, 0.21, 0);
  g.computeVertexNormals();

  balanceWheel = new THREE.Mesh(g, brassPolished);
  balanceWheel.name = 'balance_wheel';
  balanceWheel.position.set(P_BALANCE.x, Y_BALANCE, P_BALANCE.y);
  balanceWheel.castShadow = true;
  balanceWheel.receiveShadow = true;
  scene.add(balanceWheel);
  register(balanceWheel, 'balance_wheel', undefined, 12);

  // spokes (arms) joining rim to staff: three arms
  const armMat = brassPolished;
  for (let i = 0; i < 3; i++) {
    const a = (i * Math.PI * 2) / 3;
    const geo = barGeometry(0, 0, Math.cos(a) * (BALANCE_R - 0.3), Math.sin(a) * (BALANCE_R - 0.3), 0.28, 0.22, 0.32);
    const arm = new THREE.Mesh(geo, armMat);
    arm.name = `balance_arm_${i + 1}`;
    arm.position.set(0, -0.03, 0);
    arm.castShadow = true;
    balanceWheel.add(arm);
    register(arm, `balance_arm_${i + 1}`, new THREE.Vector3(Math.cos(a) * 0.5, 0.9, Math.sin(a) * 0.5), 8);
  }

  // timing screws around the rim
  const screwGeo = cylinderGeo(0.19, 0.72, 10);
  for (let i = 0; i < 6; i++) {
    const a = (i * Math.PI * 2) / 6 + 0.2;
    const s = new THREE.Mesh(screwGeo, brassPolished);
    s.name = `balance_screw_${i + 1}`;
    s.position.set(Math.cos(a) * (BALANCE_R - 0.3), 0.0, Math.sin(a) * (BALANCE_R - 0.3));
    s.rotation.z = 0;
    s.castShadow = true;
    balanceWheel.add(s);
    register(s, `balance_screw_${i + 1}`, new THREE.Vector3(Math.cos(a), 0.8, Math.sin(a)), 8);
  }

  // balance staff
  const staffGeo = cylinderGeo(0.28, 5.2, 14);
  balanceStaff = new THREE.Mesh(staffGeo, steelPolished);
  balanceStaff.name = 'balance_staff';
  balanceStaff.position.set(0, -2.6, 0);
  balanceStaff.castShadow = true;
  balanceWheel.add(balanceStaff);
  register(balanceStaff, 'balance_staff', new THREE.Vector3(0, 0.4, 0), 8);

  // roller + impulse jewel
  const roller = new THREE.Mesh(cylinderGeo(0.85, 0.35, 20), steelPolished);
  roller.name = 'roller';
  roller.position.set(0, -0.34, 0);
  roller.castShadow = true;
  balanceWheel.add(roller);
  register(roller, 'roller', new THREE.Vector3(0, -0.4, 0), 8);
}

/* hairspring: flat blued spiral attached to the stud */
{
  const g = spiralGeometry(0.75, 3.2, 7.5, 0.13, 0.09, -1);
  hairspringMesh = new THREE.Mesh(g, bluedSteel);
  hairspringMesh.name = 'hairspring';
  hairspringMesh.position.set(P_BALANCE.x, Y_BALANCE + 0.5, P_BALANCE.y);
  hairspringMesh.castShadow = true;
  scene.add(hairspringMesh);
  register(hairspringMesh, 'hairspring', new THREE.Vector3(0, 1.0, 0), 11);
}

/* stud holding the outer end of the hairspring (on the balance cock) */
{
  const g = cylinderGeo(0.34, 1.1, 14);
  const stud = new THREE.Mesh(g, steelPolished);
  stud.name = 'stud';
  const a = 0.9;
  stud.position.set(
    P_BALANCE.x + Math.cos(a) * 3.3,
    Y_BALANCE + 0.75,
    P_BALANCE.y + Math.sin(a) * 3.3
  );
  stud.castShadow = true;
  scene.add(stud);
  register(stud, 'stud', new THREE.Vector3(Math.cos(a), 1.0, Math.sin(a)), 9);
}

/* =====================================================================
   MOTION WORKS (cannon pinion, minute wheel + pinion, hour wheel)
   ===================================================================== */
const Y_MOTION = 5.35;
{
  const g = gearGeometry({ teeth: CANNON_TEETH, modul: MW_MODULE, thickness: 0.9, spokes: 0, bevel: 0.012 });
  cannonPinionMesh = new THREE.Mesh(g, steelPolished);
  cannonPinionMesh.name = 'cannon_pinion';
  cannonPinionMesh.position.set(P_CENTER.x, Y_MOTION, P_CENTER.y);
  cannonPinionMesh.castShadow = true;
  scene.add(cannonPinionMesh);
  register(cannonPinionMesh, 'cannon_pinion', undefined, 9);
}
{
  // tall tube up to the hands
  const g = cylinderGeo(0.42, 4.4, 18);
  const tube = new THREE.Mesh(g, steelPolished);
  tube.name = 'cannon_pinion_tube';
  tube.position.set(P_CENTER.x, 7.5, P_CENTER.y);
  tube.castShadow = true;
  scene.add(tube);
  register(tube, 'cannon_pinion_tube', undefined, 9);
}
{
  const g = gearGeometry({ teeth: MINUTE_TEETH, modul: MW_MODULE, thickness: 0.4, spokes: 4, hubRatio: 0.18, rimRatio: 0.72 });
  minuteWheelMesh = new THREE.Mesh(g, brassPolished);
  minuteWheelMesh.name = 'minute_wheel';
  minuteWheelMesh.position.set(P_MINUTE_WHEEL.x, Y_MOTION, P_MINUTE_WHEEL.y);
  minuteWheelMesh.castShadow = true;
  scene.add(minuteWheelMesh);
  register(minuteWheelMesh, 'minute_wheel', undefined, 9);
}
{
  const g = gearGeometry({ teeth: MINUTE_PINION, modul: MW_MODULE, thickness: 0.85, spokes: 0, bevel: 0.012 });
  minutePinionMesh = new THREE.Mesh(g, steelPolished);
  minutePinionMesh.name = 'minute_pinion';
  minutePinionMesh.position.set(P_MINUTE_WHEEL.x, Y_MOTION + 0.6, P_MINUTE_WHEEL.y);
  minutePinionMesh.castShadow = true;
  scene.add(minutePinionMesh);
  register(minutePinionMesh, 'minute_pinion', undefined, 9);
}
{
  const g = gearGeometry({ teeth: HOUR_TEETH, modul: MW_MODULE, thickness: 0.45, spokes: 4, hubRatio: 0.18, rimRatio: 0.72 });
  hourWheelMesh = new THREE.Mesh(g, brassPolished);
  hourWheelMesh.name = 'hour_wheel';
  hourWheelMesh.position.set(P_CENTER.x, Y_MOTION + 1.05, P_CENTER.y);
  hourWheelMesh.castShadow = true;
  scene.add(hourWheelMesh);
  register(hourWheelMesh, 'hour_wheel', undefined, 9);
}
{
  const g = cylinderGeo(0.55, 2.4, 18);
  const pipe = new THREE.Mesh(g, brassPolished);
  pipe.name = 'hour_wheel_pipe';
  pipe.position.set(P_CENTER.x, 7.6, P_CENTER.y);
  pipe.castShadow = true;
  scene.add(pipe);
  register(pipe, 'hour_wheel_pipe', undefined, 9);
}

/* =====================================================================
   HANDS
   ===================================================================== */
function handGeometry(length: number, width: number, tail: number): THREE.BufferGeometry {
  const s = new THREE.Shape();
  s.moveTo(-tail, -width * 0.5);
  s.lineTo(0, -width * 1.1);
  s.lineTo(length * 0.72, -width * 0.35);
  s.lineTo(length, 0);
  s.lineTo(length * 0.72, width * 0.35);
  s.lineTo(0, width * 1.1);
  s.lineTo(-tail, width * 0.5);
  s.closePath();
  const g = new THREE.ExtrudeGeometry(s, {
    depth: 0.22,
    bevelEnabled: true,
    bevelThickness: 0.03,
    bevelSize: 0.03,
    bevelSegments: 1
  });
  g.rotateX(-Math.PI / 2);
  g.translate(0, 0.11, 0);
  g.computeVertexNormals();
  return g;
}

{
  minuteHand = new THREE.Mesh(handGeometry(14.5, 1.15, 1.4), bluedSteel);
  minuteHand.name = 'minute_hand';
  minuteHand.position.set(0, 9.6, 0);
  minuteHand.castShadow = true;
  scene.add(minuteHand);
  register(minuteHand, 'minute_hand', new THREE.Vector3(0, 1.6, 0), 12);
}
{
  hourHand = new THREE.Mesh(handGeometry(10.0, 1.5, 1.3), bluedSteel);
  hourHand.name = 'hour_hand';
  hourHand.position.set(0, 9.25, 0);
  hourHand.castShadow = true;
  scene.add(hourHand);
  register(hourHand, 'hour_hand', new THREE.Vector3(0, 1.6, 0), 12);
}
{
  const s = new THREE.Shape();
  s.moveTo(-0.7, -0.11);
  s.lineTo(7.6, -0.05);
  s.lineTo(7.6, 0.05);
  s.lineTo(-0.7, 0.11);
  s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.14, bevelEnabled: false });
  g.rotateX(-Math.PI / 2);
  g.translate(0, 0.07, 0);
  secondHand = new THREE.Mesh(g, bluedSteel);
  secondHand.name = 'second_hand';
  secondHand.position.set(P_FOURTH.x, 9.0, P_FOURTH.y);
  secondHand.castShadow = true;
  scene.add(secondHand);
  register(secondHand, 'second_hand', new THREE.Vector3(0, 1.6, 0), 12);

  const pipe = new THREE.Mesh(cylinderGeo(0.18, 4.0, 10), steelPolished);
  pipe.name = 'second_hand_pipe';
  pipe.position.set(P_FOURTH.x, 6.9, P_FOURTH.y);
  pipe.castShadow = true;
  scene.add(pipe);
  register(pipe, 'second_hand_pipe', undefined, 9);
}

/* =====================================================================
   BRIDGES
   ===================================================================== */
const Y_BRIDGE = 6.45;
const BRIDGE_T = 0.55;
const bMat = bridgeMat(0.16);

/* barrel bridge : crescent hugging the rim + arm to the barrel arbor */
{
  const g = bandGeometry(14.6, PLATE_R - 0.25, Math.PI * 0.62, Math.PI * 1.42, BRIDGE_T);
  const b = new THREE.Mesh(g, bMat);
  b.name = 'barrel_bridge';
  b.position.set(0, Y_BRIDGE, 0);
  b.castShadow = true;
  b.receiveShadow = true;
  scene.add(b);
  register(b, 'barrel_bridge', new THREE.Vector3(-0.4, 1.2, -0.2), 14);
}
{
  const g = barGeometry(-14.5, 0, P_BARREL.x, P_BARREL.y, 1.6, 2.1, BRIDGE_T);
  const b = new THREE.Mesh(g, bMat);
  b.name = 'barrel_bridge_arm';
  b.position.set(0, Y_BRIDGE, 0);
  b.castShadow = true;
  b.receiveShadow = true;
  scene.add(b);
  register(b, 'barrel_bridge_arm', new THREE.Vector3(-0.7, 1.2, 0), 13);
}

/* train bridge: crescent on the right + three arms to third / fourth / escape */
{
  const g = bandGeometry(15.4, PLATE_R - 0.25, -Math.PI * 0.42, Math.PI * 0.42, BRIDGE_T);
  const b = new THREE.Mesh(g, bMat);
  b.name = 'train_bridge';
  b.position.set(0, Y_BRIDGE, 0);
  b.castShadow = true;
  b.receiveShadow = true;
  scene.add(b);
  register(b, 'train_bridge', new THREE.Vector3(0.8, 1.2, 0), 14);
}
function trainArm(
  name: string,
  fromX: number, fromZ: number,
  toX: number, toZ: number,
  rEnd: number
): void {
  const g = barGeometry(fromX, fromZ, toX, toZ, 1.5, rEnd, BRIDGE_T);
  const b = new THREE.Mesh(g, bMat);
  b.name = name;
  b.position.set(0, Y_BRIDGE, 0);
  b.castShadow = true;
  b.receiveShadow = true;
  scene.add(b);
  const cx = (fromX + toX) * 0.5;
  const cz = (fromZ + toZ) * 0.5;
  register(b, name, new THREE.Vector3(cx * 0.08, 1.2, cz * 0.08), 13);
}
trainArm('train_bridge_third', 14.6, 7.2, P_THIRD.x, P_THIRD.y, 1.9);
trainArm('train_bridge_fourth', 17.3, 0.6, P_FOURTH.x, P_FOURTH.y, 1.9);
trainArm('train_bridge_escape', 15.6, -6.4, P_ESCAPE.x, P_ESCAPE.y, 1.5);

/* pallet cock */
{
  const g = barGeometry(16.2, -9.0, P_FORK.x, P_FORK.y, 1.2, 1.3, BRIDGE_T);
  const b = new THREE.Mesh(g, bMat);
  b.name = 'pallet_cock';
  b.position.set(0, Y_BRIDGE, 0);
  b.castShadow = true;
  b.receiveShadow = true;
  scene.add(b);
  register(b, 'pallet_cock', new THREE.Vector3(0.4, 1.2, -0.4), 13);
}

/* balance cock */
const Y_COCK = 8.55;
{
  const g = barGeometry(-14.4, -13.4, P_BALANCE.x, P_BALANCE.y, 2.0, 2.6, 0.7);
  const b = new THREE.Mesh(g, bMat);
  b.name = 'balance_cock';
  b.position.set(0, Y_COCK, 0);
  b.castShadow = true;
  b.receiveShadow = true;
  scene.add(b);
  register(b, 'balance_cock', new THREE.Vector3(-0.6, 1.2, -0.2), 15);
}
/* cock screw */
{
  const g = cylinderGeo(0.5, 0.45, 16);
  const s = new THREE.Mesh(g, bluedSteel);
  s.name = 'cock_screw';
  s.position.set(P_BALANCE.x - 0.9, Y_COCK + 0.6, P_BALANCE.y - 1.1);
  s.castShadow = true;
  scene.add(s);
  register(s, 'cock_screw', new THREE.Vector3(-0.5, 1.3, -0.4), 10);
}

/* engraved name plate lying on the barrel bridge crescent */
{
  const planeGeo = new THREE.PlaneGeometry(11.0, 2.75);
  const mat = new THREE.MeshPhysicalMaterial({
    map: engraveTex,
    transparent: true,
    metalness: 0.9,
    roughness: 0.75,
    color: 0xffffff,
    depthWrite: false,
    envMapIntensity: 0.6
  });
  const txt = new THREE.Mesh(planeGeo, mat);
  txt.name = 'bridge_engraving';
  txt.rotation.x = -Math.PI / 2;
  txt.rotation.z = Math.PI * 0.5;
  const rad = 16.55;
  const ang = Math.PI * 1.02;
  txt.position.set(Math.cos(ang) * rad, Y_BRIDGE + BRIDGE_T + 0.035, Math.sin(ang) * rad);
  scene.add(txt);
  register(txt, 'bridge_engraving', new THREE.Vector3(Math.cos(ang), 1.4, Math.sin(ang)), 14);
}

/* =====================================================================
   JEWELS  (17) + golden chatons
   ===================================================================== */
const jewelGeo = cylinderGeo(0.32, 0.26, 16);
const chatonGeo = (() => {
  const s = new THREE.Shape();
  s.absarc(0, 0, 0.72, 0, Math.PI * 2, false);
  const h = new THREE.Path();
  h.absarc(0, 0, 0.42, 0, Math.PI * 2, true);
  s.holes.push(h);
  const g = new THREE.ExtrudeGeometry(s, {
    depth: 0.22,
    bevelEnabled: true,
    bevelThickness: 0.03,
    bevelSize: 0.03,
    bevelSegments: 1,
    curveSegments: 20
  });
  g.rotateX(-Math.PI / 2);
  g.translate(0, 0.11, 0);
  return g;
})();

const jewelSpots: { x: number; z: number; y: number }[] = [
  { x: P_BARREL.x, z: P_BARREL.y, y: 0.16 },        // 1 barrel lower
  { x: P_BARREL.x, z: P_BARREL.y, y: Y_BRIDGE + 0.6 }, // 2 barrel upper (in bridge)
  { x: P_CENTER.x, z: P_CENTER.y, y: 0.16 },        // 3 centre lower
  { x: P_CENTER.x, z: P_CENTER.y, y: Y_BRIDGE + 0.6 }, // 4 centre upper
  { x: P_THIRD.x, z: P_THIRD.y, y: 0.16 },          // 5 third lower
  { x: P_THIRD.x, z: P_THIRD.y, y: Y_BRIDGE + 0.6 },// 6 third upper
  { x: P_FOURTH.x, z: P_FOURTH.y, y: 0.16 },        // 7 fourth lower
  { x: P_FOURTH.x, z: P_FOURTH.y, y: Y_BRIDGE + 0.6 },// 8 fourth upper
  { x: P_ESCAPE.x, z: P_ESCAPE.y, y: 0.16 },        // 9 escape lower
  { x: P_ESCAPE.x, z: P_ESCAPE.y, y: Y_BRIDGE + 0.6 },// 10 escape upper
  { x: P_FORK.x, z: P_FORK.y, y: 0.16 },            // 11 fork lower
  { x: P_FORK.x, z: P_FORK.y, y: Y_BRIDGE + 0.6 },  // 12 fork upper
  { x: P_BALANCE.x, z: P_BALANCE.y, y: 0.16 },      // 13 balance lower
  { x: P_BALANCE.x, z: P_BALANCE.y, y: Y_COCK + 0.45 }, // 14 balance upper
  { x: P_MINUTE_WHEEL.x, z: P_MINUTE_WHEEL.y, y: 0.16 }, // 15 minute wheel
  { x: P_CENTER.x, z: P_CENTER.y, y: 0.16 + 0.3 },  // 16 cannon (lower)
  { x: P_MINUTE_WHEEL.x, z: P_MINUTE_WHEEL.y, y: Y_BRIDGE + 0.6 } // 17 minute wheel upper
];

jewelSpots.forEach((spot, i) => {
  const j = new THREE.Mesh(jewelGeo, rubyMat);
  j.name = `jewel_${i + 1}`;
  j.position.set(spot.x, spot.y, spot.z);
  j.castShadow = false;
  j.receiveShadow = false;
  scene.add(j);
  register(j, `jewel_${i + 1}`, new THREE.Vector3(spot.x * 0.1, 1.3, spot.z * 0.1), 10 + (i % 4));

  const c = new THREE.Mesh(chatonGeo, brassPolished);
  c.name = `chaton_${i + 1}`;
  c.position.set(spot.x, spot.y - 0.12, spot.z);
  c.castShadow = true;
  scene.add(c);
  register(c, `chaton_${i + 1}`, new THREE.Vector3(spot.x * 0.1, 1.25, spot.z * 0.1), 10 + (i % 4));
});

/* =====================================================================
   SCREWS  (heat blued, slotted heads)
   ===================================================================== */
const screwHeadGeo = (() => {
  const g = new THREE.CylinderGeometry(0.62, 0.55, 0.34, 20, 1, false);
  return g;
})();
const screwSlotGeo = new THREE.BoxGeometry(1.05, 0.13, 0.17);

function makeScrew(name: string, x: number, y: number, z: number, ang: number): void {
  const grp = new THREE.Mesh(screwHeadGeo, bluedSteel);
  grp.name = name;
  grp.position.set(x, y, z);
  grp.rotation.y = ang;
  grp.castShadow = true;
  scene.add(grp);
  register(grp, name, new THREE.Vector3(x * 0.1, 1.3, z * 0.1), 11);
  const slot = new THREE.Mesh(screwSlotGeo, new THREE.MeshPhysicalMaterial({
    color: 0x121a2c,
    metalness: 0.9,
    roughness: 0.5
  }));
  slot.name = `${name}_slot`;
  slot.position.set(0, 0.18, 0);
  grp.add(slot);
  register(slot, `${name}_slot`, new THREE.Vector3(0, 1.2, 0), 8);
}

makeScrew('screw_1', -15.6, Y_BRIDGE + BRIDGE_T + 0.16, -4.6, 0.4);
makeScrew('screw_2', -15.4, Y_BRIDGE + BRIDGE_T + 0.16, 4.4, 1.1);
makeScrew('screw_3', 15.9, Y_BRIDGE + BRIDGE_T + 0.16, 5.2, 0.2);
makeScrew('screw_4', 16.4, Y_BRIDGE + BRIDGE_T + 0.16, -3.8, 0.9);
makeScrew('screw_5', 15.2, Y_BRIDGE + BRIDGE_T + 0.16, -8.6, 0.0);
makeScrew('screw_6', -8.4, Y_BRIDGE + BRIDGE_T + 0.16, 1.8, 0.7);

/* =====================================================================
   LABELS  (canvas sprites)
   ===================================================================== */
function makeLabel(text: string, x: number, y: number, z: number, scale = 3.4): THREE.Sprite {
  const cv = document.createElement('canvas');
  cv.width = 512;
  cv.height = 128;
  const ctx = cv.getContext('2d');
  if (!ctx) throw new Error('2D context unavailable');
  ctx.clearRect(0, 0, 512, 128);
  ctx.font = 'bold 62px Helvetica, Arial, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = 'rgba(0,0,0,0.55)';
  ctx.fillText(text, 258, 66);
  ctx.fillStyle = '#e9dcc2';
  ctx.fillText(text, 256, 64);
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  const mat = new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: false, depthWrite: false });
  const sp = new THREE.Sprite(mat);
  sp.position.set(x, y, z);
  sp.scale.set(scale * 4, scale, 1);
  sp.renderOrder = 999;
  scene.add(sp);
  return sp;
}

makeLabel('BARREL', P_BARREL.x, 6.4, P_BARREL.y - 8.0, 3.0);
makeLabel('CENTRE', P_CENTER.x, 11.2, P_CENTER.y + 4.0, 3.0);
makeLabel('THIRD', P_THIRD.x + 1.0, 7.6, P_THIRD.y + 3.2, 3.0);
makeLabel('FOURTH / SECONDS', P_FOURTH.x + 3.0, 7.6, P_FOURTH.y + 4.2, 3.0);
makeLabel('ESCAPEMENT', P_ESCAPE.x + 3.6, 8.2, P_ESCAPE.y - 1.6, 3.0);
makeLabel('BALANCE', P_BALANCE.x - 1.0, 10.4, P_BALANCE.y - 2.4, 3.0);
makeLabel('CROWN', -27.0, 6.8, 0, 2.6);
makeLabel('MOTION WORKS', P_MINUTE_WHEEL.x + 4.0, 9.4, P_MINUTE_WHEEL.y - 0.5, 2.8);

/* =====================================================================
   simulation state
   ===================================================================== */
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

function computeState(t: number): WatchState {
  const k = Math.floor(5 * t);
  const tau = k / 5;
  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = (-k * 2 * Math.PI) / 30;
  const fourth = (2 * Math.PI * tau) / 60;
  const third = (-fourth * FOURTH_PINION) / THIRD_TEETH;
  const center = (2 * Math.PI * tau) / 3600;
  const barrel = (-center * CENTER_PINION) / BARREL_TEETH;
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

let simTime = 0;
let explodeCurrent = 0;
let explodeTarget = 0;
let explodeAnimating = false;

function applyExplode(f: number): void {
  for (const r of records) {
    r.obj.position.copy(r.base).addScaledVector(r.dir, r.amount * f);
  }
}

function applyPose(s: WatchState): void {
  barrelDrum.rotation.y = s.barrel;
  mainspringMesh.rotation.y = s.barrel * 0.35;
  ratchetWheel.rotation.y = 0;
  crownWheel.rotation.y = 0;

  centerWheel.rotation.y = s.center;
  centerPinion.rotation.y = s.center;
  thirdWheel.rotation.y = s.third;
  thirdPinion.rotation.y = s.third;
  fourthWheel.rotation.y = s.fourth;
  fourthPinion.rotation.y = s.fourth;
  escapeWheel.rotation.y = s.escape;
  escapePinion.rotation.y = s.escape;

  palletFork.rotation.y = s.pallet;
  balanceWheel.rotation.y = s.balance;

  const breathe = 1 + 0.055 * (s.balance / (1.2 * Math.PI));
  hairspringMesh.scale.set(breathe, 1, breathe);
  hairspringMesh.rotation.y = s.balance * 0.04;

  cannonPinionMesh.rotation.y = s.minute;
  minuteWheelMesh.rotation.y = (-s.minute * CANNON_TEETH) / MINUTE_TEETH;
  minutePinionMesh.rotation.y = (-s.minute * CANNON_TEETH) / MINUTE_TEETH;
  hourWheelMesh.rotation.y = s.hour;

  minuteHand.rotation.y = s.minute;
  hourHand.rotation.y = s.hour;
  secondHand.rotation.y = s.second;
}

/* =====================================================================
   window.__watch API
   ===================================================================== */
const watch = {
  parts,
  paused: false,
  reset(): void {
    simTime = 0;
    applyPose(computeState(simTime));
  },
  step(dt: number): void {
    simTime += dt;
  },
  state(): WatchState {
    return computeState(simTime);
  },
  explode(f: number): void {
    const clamped = Math.max(0, Math.min(1, f));
    explodeAnimating = false;
    explodeTarget = clamped;
    explodeCurrent = clamped;
    applyExplode(explodeCurrent);
  },
  setExplodeAnimated(f: number): void {
    explodeTarget = Math.max(0, Math.min(1, f));
    explodeAnimating = true;
  },
  get exploded(): number {
    return explodeCurrent;
  },
  get time(): number {
    return simTime;
  }
};

(window as any).__watch = watch;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

/* =====================================================================
   post processing (shallow depth of field)
   ===================================================================== */
const composer = new EffectComposer(renderer);
composer.setSize(window.innerWidth, window.innerHeight);
composer.addPass(new RenderPass(scene, camera));

const bokeh = new BokehPass(scene, camera, {
  focus: 62.0,
  aperture: 0.00012,
  maxblur: 0.008
});
composer.addPass(bokeh);
composer.addPass(new OutputPass());

/* =====================================================================
   resize
   ===================================================================== */
function onResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
}
window.addEventListener('resize', onResize);

/* =====================================================================
   UI : explode button + E key
   ===================================================================== */
const btn = document.createElement('button');
btn.textContent = 'EXPLODE (E)';
btn.style.position = 'fixed';
btn.style.left = '18px';
btn.style.bottom = '18px';
btn.style.padding = '10px 16px';
btn.style.font = 'bold 13px Helvetica, Arial, sans-serif';
btn.style.letterSpacing = '1.5px';
btn.style.color = '#e9dcc2';
btn.style.background = 'rgba(30,26,20,0.85)';
btn.style.border = '1px solid rgba(210,180,120,0.6)';
btn.style.borderRadius = '4px';
btn.style.cursor = 'pointer';
btn.style.zIndex = '10';
document.body.appendChild(btn);

function toggleExplode(): void {
  explodeTarget = explodeTarget > 0.5 ? 0 : 1;
  explodeAnimating = true;
}
btn.addEventListener('click', toggleExplode);
window.addEventListener('keydown', (e: KeyboardEvent) => {
  if (e.key === 'e' || e.key === 'E') toggleExplode();
});

/* initial pose */
applyExplode(0);
applyPose(computeState(0));

/* =====================================================================
   render loop
   ===================================================================== */
const clock = new THREE.Clock();
let ready = false;

renderer.setAnimationLoop(() => {
  const delta = clock.getDelta();

  if (!watch.paused) {
    watch.step(Math.min(delta, 1 / 30));
  }

  if (explodeAnimating) {
    const speed = 1 / 1.1;
    const diff = explodeTarget - explodeCurrent;
    const stepAmount = Math.sign(diff) * Math.min(Math.abs(diff), speed * Math.min(delta, 1 / 30));
    explodeCurrent += stepAmount;
    if (Math.abs(explodeTarget - explodeCurrent) < 1e-3) {
      explodeCurrent = explodeTarget;
      explodeAnimating = false;
    }
  }
  applyExplode(explodeCurrent);

  applyPose(computeState(simTime));

  controls.update();
  composer.render();

  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
});
```