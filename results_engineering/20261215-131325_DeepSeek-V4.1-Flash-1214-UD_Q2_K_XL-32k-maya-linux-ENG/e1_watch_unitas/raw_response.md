```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import * as BufferGeometryUtils from 'three/addons/utils/BufferGeometryUtils.js';

/* ------------------------------------------------------------------ */
/*  ETA / Unitas 6497-1  –  simplified but mechanically correct model  */
/*  1 unit = 1 mm, movement in x-z plane, axes vertical (y)            */
/* ------------------------------------------------------------------ */

const MODULE = 0.15; // tooth module in mm

/* ------------------------- train definition ------------------------ */
interface TrainDef {
  name: string;
  teeth: number;
  pinion: number;
  pos: THREE.Vector2; // (x, z)
}

const barrelTeeth = 72;
const centerTeeth = 80, centerPinionLeaves = 12;
const thirdTeeth = 75, thirdPinionLeaves = 10;
const fourthTeeth = 80, fourthPinionLeaves = 10;
const escapeTeeth = 15, escapePinionLeaves = 8;

const pitchR = (t: number) => (MODULE * t) / 2;

const BARREL_POS = new THREE.Vector2(-6.3, 1.0);
const CENTER_POS = new THREE.Vector2(0.0, 1.0);

// third: center + 6.75 mm at -95°
const THIRD_POS = new THREE.Vector2(
  CENTER_POS.x + 6.75 * Math.cos((-95 * Math.PI) / 180),
  CENTER_POS.y + 6.75 * Math.sin((-95 * Math.PI) / 180)
);
// fourth: third + 6.375 mm at +10°
const FOURTH_POS = new THREE.Vector2(
  THIRD_POS.x + 6.375 * Math.cos((10 * Math.PI) / 180),
  THIRD_POS.y + 6.375 * Math.sin((10 * Math.PI) / 180)
);
// escape: fourth + 6.6 mm at +70°
const ESCAPE_POS = new THREE.Vector2(
  FOURTH_POS.x + 6.6 * Math.cos((70 * Math.PI) / 180),
  FOURTH_POS.y + 6.6 * Math.sin((70 * Math.PI) / 180)
);

const BALANCE_POS = new THREE.Vector2(7.0, 8.6);
const FORK_POS = new THREE.Vector2(7.4, 5.0);

const PLATE_RADIUS = 18.3;

/* ---------------------------- helpers ------------------------------ */

function angle2(a: THREE.Vector2, b: THREE.Vector2): number {
  return Math.atan2(b.y - a.y, b.x - a.x);
}

function mergeGeos(geos: THREE.BufferGeometry[]): THREE.BufferGeometry {
  const nonIndexed: THREE.BufferGeometry[] = [];
  for (const g of geos) {
    const gg = g.index ? g.toNonIndexed() : g;
    // keep only position / normal / uv to be safe
    const keep = new THREE.BufferGeometry();
    const pos = gg.getAttribute('position');
    keep.setAttribute('position', pos as THREE.BufferAttribute);
    const nrm = gg.getAttribute('normal');
    if (nrm) keep.setAttribute('normal', nrm as THREE.BufferAttribute);
    else keep.computeVertexNormals();
    const uv = gg.getAttribute('uv');
    if (uv) keep.setAttribute('uv', uv as THREE.BufferAttribute);
    else {
      const n = keep.getAttribute('position').count;
      keep.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(n * 2), 2));
    }
    nonIndexed.push(keep);
  }
  const merged = BufferGeometryUtils.mergeGeometries(nonIndexed, false);
  if (merged) return merged;
  // fallback: first geometry
  return nonIndexed[0];
}

/* ------------------------- gear shape ------------------------------ */

/**
 * Toothed gear outline in the shape plane (x,y).  Teeth are centred at
 * shape angles  phase + j*2*PI/teeth.   A 2-D angle psi becomes the
 * world (x,z) polar angle -psi after rotateX(-PI/2).
 */
function gearShape(teeth: number, module: number, phase: number, kind: 'wheel' | 'pinion'): THREE.Shape {
  const r = (module * teeth) / 2;
  const m = module;
  const p = (Math.PI * 2) / teeth;
  const tipR = r + (kind === 'wheel' ? 0.85 : 0.95) * m;
  const rootR = r - (kind === 'wheel' ? 1.25 : 1.15) * m;
  const gapR = r - (kind === 'wheel' ? 1.32 : 1.25) * m;

  const toothHalfRoot = kind === 'wheel' ? 0.30 : 0.34;
  const toothHalfFlank = kind === 'wheel' ? 0.22 : 0.26;
  const toothHalfTip = kind === 'wheel' ? 0.14 : 0.16;

  const shape = new THREE.Shape();
  let first = true;
  for (let i = 0; i < teeth; i++) {
    const a = phase + i * p;
    const pts: Array<[number, number]> = [
      [-toothHalfRoot, gapR],
      [-toothHalfFlank, rootR + 0.35 * m],
      [-toothHalfTip, tipR],
      [toothHalfTip, tipR],
      [toothHalfFlank, rootR + 0.35 * m],
      [toothHalfRoot, gapR],
    ];
    for (const [da, rr] of pts) {
      const ang = a + da * p;
      const x = rr * Math.cos(ang);
      const y = rr * Math.sin(ang);
      if (first) {
        shape.moveTo(x, y);
        first = false;
      } else {
        shape.lineTo(x, y);
      }
    }
  }
  shape.closePath();
  return shape;
}

/** spoked wheel shape with crossings (holes) */
function spokedWheelShape(
  teeth: number,
  module: number,
  phase: number,
  rimThickness: number,
  hubRadius: number,
  spokeCount: number,
  spokeHalfHub: number,
  spokeHalfRim: number
): THREE.Shape {
  const outer = gearShape(teeth, module, phase, 'wheel');
  const pitch = (module * teeth) / 2;
  const rRoot = pitch - 1.25 * module;
  const rimInner = rRoot - rimThickness;
  if (rimInner <= hubRadius * 1.4) return outer;

  // holes between spokes
  const step = (Math.PI * 2) / spokeCount;
  const deltaHub = spokeHalfHub / hubRadius;
  const deltaRim = spokeHalfRim / rimInner;
  for (let k = 0; k < spokeCount; k++) {
    const a0 = phase + k * step;
    const a1 = a0 + step;
    const hole = new THREE.Path();
    const hA = a0 + deltaHub;
    const hB = a1 - deltaHub;
    const rA = a0 + deltaRim;
    const rB = a1 - deltaRim;
    hole.moveTo(hubRadius * Math.cos(hA), hubRadius * Math.sin(hA));
    hole.lineTo(rimInner * Math.cos(rA), rimInner * Math.sin(rA));
    hole.absarc(0, 0, rimInner, rA, deltaRim < step / 2 ? rB : a1, false);
    hole.lineTo(hubRadius * Math.cos(hB), hubRadius * Math.sin(hB));
    hole.absarc(0, 0, hubRadius, hB, hA, true);
    outer.holes.push(hole);
  }
  return outer;
}

/** extrude a 2-D shape and lay it flat into the x-z plane, thickness h */
function extrudeFlat(shape: THREE.Shape, h: number, bevel = 0.02): THREE.BufferGeometry {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: h,
    bevelEnabled: bevel > 0,
    bevelThickness: bevel,
    bevelSize: bevel,
    bevelSegments: 1,
    curveSegments: 12,
  });
  // shape plane (x,y) -> world (x,-y), extrusion z -> world y
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, h, 0); // extrusion went to -y; lift so bottom sits at 0
  geo.computeVertexNormals();
  return geo;
}

/* --------------------------- materials ----------------------------- */

function makeStripeTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 1024;
  c.height = 1024;
  const g = c.getContext('2d')!;
  g.fillStyle = '#c8c4bb';
  g.fillRect(0, 0, 1024, 1024);
  // Geneva stripes (côtes de Genève): bands with a bright gradient
  const band = 128;
  for (let y = 0; y < 1024; y += band) {
    const grd = g.createLinearGradient(0, y, 1024, y + band);
    grd.addColorStop(0.0, '#9d9a92');
    grd.addColorStop(0.35, '#e9e6df');
    grd.addColorStop(0.55, '#f4f2ec');
    grd.addColorStop(0.8, '#b6b2a8');
    grd.addColorStop(1.0, '#8c8982');
    g.fillStyle = grd;
    g.fillRect(0, y, 1024, band);
    g.strokeStyle = 'rgba(60,58,54,0.55)';
    g.lineWidth = 2;
    g.beginPath();
    g.moveTo(0, y);
    g.lineTo(1024, y);
    g.stroke();
  }
  // fine scratches
  for (let i = 0; i < 1600; i++) {
    g.strokeStyle = `rgba(255,255,255,${Math.random() * 0.06})`;
    g.lineWidth = 1;
    const x = Math.random() * 1024;
    const y = Math.random() * 1024;
    g.beginPath();
    g.moveTo(x, y);
    g.lineTo(x + Math.random() * 40 - 20, y + Math.random() * 6 - 3);
    g.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(0.12, 0.12);
  t.anisotropy = 8;
  return t;
}

function makePerlageTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 1024;
  c.height = 1024;
  const g = c.getContext('2d')!;
  g.fillStyle = '#b7b3aa';
  g.fillRect(0, 0, 1024, 1024);
  const R = 28;
  for (let row = -1; row < 1024 / (R * 0.92) + 1; row++) {
    for (let col = -1; col < 1024 / (R * 2) + 1; col++) {
      const cx = col * R * 2 + (row % 2 ? R : 0);
      const cy = row * R * 0.92;
      const grd = g.createRadialGradient(cx - R * 0.25, cy - R * 0.25, 1, cx, cy, R);
      grd.addColorStop(0.0, '#f6f4ef');
      grd.addColorStop(0.45, '#d7d3ca');
      grd.addColorStop(0.8, '#a9a59c');
      grd.addColorStop(1.0, 'rgba(150,146,138,0.15)');
      g.fillStyle = grd;
      g.beginPath();
      g.arc(cx, cy, R, 0, Math.PI * 2);
      g.fill();
      // faint circular grain
      g.strokeStyle = 'rgba(255,255,255,0.10)';
      g.lineWidth = 1;
      g.beginPath();
      g.arc(cx, cy, R * 0.72, 0, Math.PI * 2);
      g.stroke();
    }
  }
  // radial grain lines
  for (let i = 0; i < 900; i++) {
    const cx = Math.random() * 1024;
    const cy = Math.random() * 1024;
    g.strokeStyle = `rgba(255,255,255,${Math.random() * 0.05})`;
    g.beginPath();
    g.moveTo(cx, cy);
    g.lineTo(cx + Math.random() * 8 - 4, cy + Math.random() * 8 - 4);
    g.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(0.11, 0.11);
  t.anisotropy = 8;
  return t;
}

function makeEngravedTexture(text: string): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 2048;
  c.height = 256;
  const g = c.getContext('2d')!;
  g.clearRect(0, 0, 2048, 256);
  g.font = 'bold 104px Georgia, "Times New Roman", serif';
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.fillStyle = 'rgba(40,36,30,0.9)';
  g.fillText(text, 1024, 118);
  g.fillStyle = 'rgba(255,255,255,0.65)';
  g.fillText(text, 1026, 122);
  const t = new THREE.CanvasTexture(c);
  t.anisotropy = 8;
  return t;
}

function makeLabelTexture(text: string): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  const pad = 16;
  const font = 'bold 44px Helvetica, Arial, sans-serif';
  let ctx = c.getContext('2d')!;
  ctx.font = font;
  const w = Math.ceil(ctx.measureText(text).width) + pad * 2;
  c.width = Math.max(64, w);
  c.height = 72;
  ctx = c.getContext('2d')!;
  ctx.clearRect(0, 0, c.width, c.height);
  ctx.font = font;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = 'rgba(10,11,13,0.55)';
  ctx.beginPath();
  const rr = 12;
  const W = c.width, H = c.height;
  ctx.moveTo(rr, 4);
  ctx.lineTo(W - rr, 4);
  ctx.quadraticCurveTo(W - 4, 4, W - 4, rr + 4);
  ctx.lineTo(W - 4, H - rr - 4);
  ctx.quadraticCurveTo(W - 4, H - 4, W - rr, H - 4);
  ctx.lineTo(rr, H - 4);
  ctx.quadraticCurveTo(4, H - 4, 4, H - rr - 4);
  ctx.lineTo(4, rr + 4);
  ctx.quadraticCurveTo(4, 4, rr, 4);
  ctx.fill();
  ctx.strokeStyle = 'rgba(200,180,140,0.75)';
  ctx.lineWidth = 2;
  ctx.stroke();
  ctx.fillStyle = '#f3ead6';
  ctx.fillText(text, W / 2, H / 2 + 2);
  const t = new THREE.CanvasTexture(c);
  t.anisotropy = 8;
  return t;
}

/* ------------------------------ scene ------------------------------ */

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x07080a);
scene.fog = null;

const camera = new THREE.PerspectiveCamera(
  38,
  window.innerWidth / window.innerHeight,
  1,
  400
);
camera.position.set(26, 34, 40);
camera.lookAt(0, 1.5, 2);

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.style.margin = '0';
document.body.style.background = '#000';
document.body.appendChild(renderer.domElement);

const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
scene.environment = envRT.texture;

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.target.set(0, 1.5, 2);
controls.minDistance = 12;
controls.maxDistance = 140;
controls.maxPolarAngle = Math.PI * 0.49;

/* ------------------------------ lights ----------------------------- */

const key = new THREE.DirectionalLight(0xfff3e0, 3.2);
key.position.set(28, 44, 20);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -30;
key.shadow.camera.right = 30;
key.shadow.camera.top = 30;
key.shadow.camera.bottom = -30;
key.shadow.camera.near = 5;
key.shadow.camera.far = 120;
key.shadow.bias = -0.0006;
key.shadow.radius = 3;
scene.add(key);

const fill = new THREE.DirectionalLight(0xbfd4ff, 1.0);
fill.position.set(-30, 24, -18);
scene.add(fill);

const rim = new THREE.DirectionalLight(0xffe6c0, 1.6);
rim.position.set(-14, 16, 34);
scene.add(rim);

scene.add(new THREE.AmbientLight(0x404654, 0.55));

/* --------------------------- materials ----------------------------- */

const stripeTex = makeStripeTexture();
const perlageTex = makePerlageTexture();
const engraveTex = makeEngravedTexture('UNITAS 6497  17 JEWELS  SWISS MADE');

const matPlate = new THREE.MeshPhysicalMaterial({
  color: 0xd8cfae, // gilded plate
  map: perlageTex,
  metalness: 1.0,
  roughness: 0.34,
  clearcoat: 0.5,
  clearcoatRoughness: 0.25,
  envMapIntensity: 1.15,
});

const matBridge = new THREE.MeshPhysicalMaterial({
  color: 0xdcd8ce, // rhodium plated bridge
  map: stripeTex,
  metalness: 1.0,
  roughness: 0.22,
  clearcoat: 0.7,
  clearcoatRoughness: 0.15,
  envMapIntensity: 1.35,
});

const matSteelPolish = new THREE.MeshPhysicalMaterial({
  color: 0xf0f2f4,
  metalness: 1.0,
  roughness: 0.09,
  clearcoat: 1.0,
  clearcoatRoughness: 0.04,
  envMapIntensity: 1.5,
});

const matSteelSatin = new THREE.MeshPhysicalMaterial({
  color: 0xd7dade,
  metalness: 1.0,
  roughness: 0.28,
  envMapIntensity: 1.15,
});

const matBrass = new THREE.MeshPhysicalMaterial({
  color: 0xd9b25c,
  metalness: 1.0,
  roughness: 0.18,
  clearcoat: 0.6,
  clearcoatRoughness: 0.12,
  envMapIntensity: 1.3,
});

const matGold = new THREE.MeshPhysicalMaterial({
  color: 0xe8c168,
  metalness: 1.0,
  roughness: 0.14,
  clearcoat: 0.8,
  clearcoatRoughness: 0.1,
  envMapIntensity: 1.45,
});

const matBlued = new THREE.MeshPhysicalMaterial({
  color: 0x1b2f6b,
  metalness: 1.0,
  roughness: 0.16,
  clearcoat: 1.0,
  clearcoatRoughness: 0.08,
  envMapIntensity: 1.6,
});

const matJewel = new THREE.MeshPhysicalMaterial({
  color: 0xd2143a,
  metalness: 0.0,
  roughness: 0.06,
  transmission: 0.72,
  thickness: 0.7,
  ior: 1.76,
  clearcoat: 1.0,
  clearcoatRoughness: 0.03,
  envMapIntensity: 1.5,
  transparent: true,
  opacity: 0.95,
});

const matHair = new THREE.MeshPhysicalMaterial({
  color: 0x2f4f9a,
  metalness: 1.0,
  roughness: 0.12,
  clearcoat: 1.0,
  clearcoatRoughness: 0.05,
  envMapIntensity: 1.6,
  side: THREE.DoubleSide,
});

/* ------------------------ part registry ---------------------------- */

interface Watch {
  parts: THREE.Object3D[];
  reset(): void;
  step(dt: number): void;
  state(): {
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
  };
  paused: boolean;
  explode(f: number): void;
}

const parts: THREE.Object3D[] = [];
const usedNames = new Set<string>();

function register(obj: THREE.Object3D, name: string, explodeDir: THREE.Vector3, explodeDist: number): THREE.Object3D {
  let n = name;
  let i = 1;
  while (usedNames.has(n)) n = `${name}_${i++}`;
  usedNames.add(n);
  obj.name = n;
  obj.userData.explodeDir = explodeDir.clone().normalize();
  obj.userData.explodeDist = explodeDist;
  obj.userData.basePos = obj.position.clone();
  parts.push(obj);
  return obj;
}

const root = new THREE.Group();
root.name = 'movement_root';
scene.add(root);

/* --------------------------- main plate ---------------------------- */

function buildPlate(): THREE.Mesh {
  const shape = new THREE.Shape();
  shape.absarc(0, 0, PLATE_RADIUS, 0, Math.PI * 2, false);
  const geo = extrudeFlat(shape, 1.4, 0.06);
  geo.translate(0, -1.4, 0);
  const mesh = new THREE.Mesh(geo, matPlate);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  // perlage only on top face: we use the map on all faces (acceptable)
  root.add(mesh);
  register(mesh, 'main_plate', new THREE.Vector3(0, -1, 0), 6);
  return mesh;
}

const plate = buildPlate();

/* -------------------------- gear builders -------------------------- */

interface GearOpts {
  teeth: number;
  module: number;
  phaseWorld: number;
  height: number;
  y: number;
  material: THREE.Material;
  kind: 'wheel' | 'pinion';
  spokes?: number;
  rimThickness?: number;
  hubRadius?: number;
  spokeHalfHub?: number;
  spokeHalfRim?: number;
  hubHeight?: number;
  holeRadius?: number; // drum ring inner hole
}

function gearGeometryFromOpts(o: GearOpts): THREE.BufferGeometry {
  // world phase -> shape phase = -world phase
  const shapePhase = -o.phaseWorld;
  let shape: THREE.Shape;
  if (o.kind === 'wheel' && o.spokes) {
    shape = spokedWheelShape(
      o.teeth,
      o.module,
      shapePhase,
      o.rimThickness ?? 0.38,
      o.hubRadius ?? 0.62,
      o.spokes,
      o.spokeHalfHub ?? 0.2,
      o.spokeHalfRim ?? 0.15
    );
  } else {
    shape = gearShape(o.teeth, o.module, shapePhase, o.kind);
  }
  if (o.holeRadius && o.holeRadius > 0) {
    const hole = new THREE.Path();
    hole.absarc(0, 0, o.holeRadius, 0, Math.PI * 2, true);
    shape.holes.push(hole);
  }

  const bevel = o.kind === 'pinion' ? 0.012 : 0.02;
  const body = extrudeFlat(shape, o.height, bevel);

  const geos: THREE.BufferGeometry[] = [body];

  // hub (solid boss) for spoked wheels
  if (o.kind === 'wheel' && o.spokes) {
    const hubR = o.hubRadius ?? 0.62;
    const hubH = o.hubHeight ?? o.height * 1.35;
    const hub = new THREE.CylinderGeometry(hubR, hubR, hubH, 32, 1, false);
    hub.translate(0, hubH / 2, 0);
    geos.push(hub);
    // small chamfer ring on top
    const ring = new THREE.TorusGeometry(hubR * 0.92, 0.05, 8, 32);
    ring.rotateX(Math.PI / 2);
    ring.translate(0, hubH - 0.04, 0);
    geos.push(ring);
  }
  // pinion shaft
  if (o.kind === 'pinion') {
    const shaftR = 0.26;
    const shaftH = Math.max(0.9, o.height * 2.1);
    const shaft = new THREE.CylinderGeometry(shaftR, shaftR, shaftH, 20, 1, false);
    shaft.translate(0, -o.height * 0.45, 0);
    geos.push(shaft);
  }
  return mergeGeos(geos);
}

function makeGear(o: GearOpts, name: string, pos: THREE.Vector2): THREE.Mesh {
  const geo = gearGeometryFromOpts(o);
  const mesh = new THREE.Mesh(geo, o.material);
  mesh.position.set(pos.x, o.y, pos.y);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  root.add(mesh);
  const dir = new THREE.Vector3(pos.x, 0, pos.y).normalize();
  if (dir.lengthSq() < 0.0001) dir.set(0, 1, 0);
  register(mesh, name, dir, 14);
  return mesh;
}

/* ------------------------- bridge builder -------------------------- */

function bridgeShapeFromPolygons(polys: THREE.Vector2[][]): THREE.Shape[] {
  const shapes: THREE.Shape[] = [];
  for (const poly of polys) {
    const s = new THREE.Shape();
    s.moveTo(poly[0].x, poly[0].y);
    for (let i = 1; i < poly.length; i++) s.lineTo(poly[i].x, poly[i].y);
    s.closePath();
    shapes.push(s);
  }
  return shapes;
}

/** stroked arm (rectangle) between two 2-D points */
function armPoly(a: THREE.Vector2, b: THREE.Vector2, halfW: number): THREE.Vector2[] {
  const d = new THREE.Vector2().subVectors(b, a).normalize();
  const n = new THREE.Vector2(-d.y, d.x).multiplyScalar(halfW);
  return [
    new THREE.Vector2(a.x + n.x, a.y + n.y),
    new THREE.Vector2(b.x + n.x, b.y + n.y),
    new THREE.Vector2(b.x - n.x, b.y - n.y),
    new THREE.Vector2(a.x - n.x, a.y - n.y),
  ];
}

function circlePoly(c: THREE.Vector2, r: number, seg = 32): THREE.Vector2[] {
  const out: THREE.Vector2[] = [];
  for (let i = 0; i < seg; i++) {
    const a = (i / seg) * Math.PI * 2;
    out.push(new THREE.Vector2(c.x + r * Math.cos(a), c.y + r * Math.sin(a)));
  }
  return out;
}

interface BridgePart {
  shapes: THREE.Shape[];
  height: number;
  y: number;
  material: THREE.Material;
  name: string;
  explodeDist: number;
}

function makeBridge(b: BridgePart): THREE.Mesh {
  const geos: THREE.BufferGeometry[] = [];
  for (const s of b.shapes) {
    const g = extrudeFlat(s, b.height, 0.07); // polished bevel
    geos.push(g);
  }
  const geo = mergeGeos(geos);
  const mesh = new THREE.Mesh(geo, b.material);
  mesh.position.y = b.y;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  root.add(mesh);
  register(mesh, b.name, new THREE.Vector3(0, 1, 0), b.explodeDist);
  return mesh;
}

/* ---------------------------- BRIDGES ------------------------------ */

// Barrel bridge: lobe around the barrel arbor + arm to the plate rim
const barrelBridgeShapes = bridgeShapeFromPolygons([
  circlePoly(BARREL_POS, 2.35),
  armPoly(BARREL_POS, new THREE.Vector2(-16.6, 4.4), 1.35),
]);
makeBridge({ shapes: barrelBridgeShapes, height: 0.55, y: 2.2, material: matBridge, name: 'barrel_bridge', explodeDist: 11 });

// Train bridge: lobes at center, third, fourth + arms + foot to rim
const trainBridgeShapes = bridgeShapeFromPolygons([
  circlePoly(CENTER_POS, 1.45),
  circlePoly(THIRD_POS, 1.35),
  circlePoly(FOURTH_POS, 1.35),
  armPoly(CENTER_POS, THIRD_POS, 0.62),
  armPoly(THIRD_POS, FOURTH_POS, 0.58),
  armPoly(FOURTH_POS, new THREE.Vector2(17.1, -6.3), 0.9),
]);
const trainBridge = makeBridge({ shapes: trainBridgeShapes, height: 0.55, y: 2.2, material: matBridge, name: 'train_bridge', explodeDist: 11 });

// Pallet bridge: lobe over fork pivot + arm to rim
const palletBridgeShapes = bridgeShapeFromPolygons([
  circlePoly(FORK_POS, 1.12),
  armPoly(FORK_POS, new THREE.Vector2(15.0, 10.4), 0.5),
]);
makeBridge({ shapes: palletBridgeShapes, height: 0.5, y: 2.2, material: matBridge, name: 'pallet_bridge', explodeDist: 11 });

// Balance cock: lobe at balance pivot + arm to rim
const balanceCockShapes = bridgeShapeFromPolygons([
  circlePoly(BALANCE_POS, 1.35),
  armPoly(BALANCE_POS, new THREE.Vector2(11.5, 14.2), 0.72),
  // stud support foot
  circlePoly(new THREE.Vector2(9.02, 11.09), 0.5),
  armPoly(BALANCE_POS, new THREE.Vector2(9.02, 11.09), 0.45),
]);
const balanceCock = makeBridge({ shapes: balanceCockShapes, height: 0.5, y: 3.85, material: matBridge, name: 'balance_cock', explodeDist: 16 });

// engraved text on the balance cock arm (plane slightly above it)
{
  const geo = new THREE.PlaneGeometry(7.6, 0.95);
  const mat = new THREE.MeshBasicMaterial({
    map: engraveTex,
    transparent: true,
    depthWrite: false,
    opacity: 0.85,
  });
  const txt = new THREE.Mesh(geo, mat);
  const dir = new THREE.Vector2(11.5 - BALANCE_POS.x, 14.2 - BALANCE_POS.y).normalize();
  txt.position.set(
    BALANCE_POS.x + dir.x * 2.9,
    3.86 + 0.5,
    BALANCE_POS.y + dir.y * 2.9
  );
  txt.rotation.x = -Math.PI / 2;
  txt.rotation.z = -Math.atan2(dir.y, dir.x) - Math.PI / 2;
  txt.name = 'engraving_text';
  root.add(txt);
}

/* ----------------------------- WHEELS ------------------------------ */

// phase angles (world polar angle at which a tooth is centred at t = 0)
const alphaBC = angle2(BARREL_POS, CENTER_POS);
const alphaCT = angle2(CENTER_POS, THIRD_POS);
const alphaTF = angle2(THIRD_POS, FOURTH_POS);
const alphaFE = angle2(FOURTH_POS, ESCAPE_POS);

// --- barrel (toothed drum) ---
const barrelMesh = makeGear(
  {
    teeth: barrelTeeth,
    module: MODULE,
    phaseWorld: alphaBC,
    height: 0.45,
    y: 0.1,
    material: matBrass,
    kind: 'wheel',
    holeRadius: pitchR(barrelTeeth) - 1.32 * MODULE - 0.36,
  },
  'mainspring_barrel',
  BARREL_POS
);
// drum wall + bottom of the barrel (merged into the same part so the barrel is one mesh)
{
  const wallR = pitchR(barrelTeeth) - 1.32 * MODULE - 0.3;
  const wall = new THREE.CylinderGeometry(wallR, wallR, 1.35, 64, 1, true);
  wall.translate(0, 0.675 - 0.1, 0);
  const bottom = new THREE.CylinderGeometry(wallR, wallR, 0.14, 64, 1, false);
  bottom.translate(0, 0.07, 0);
  const lid = new THREE.TorusGeometry(wallR, 0.07, 10, 64);
  lid.rotateX(Math.PI / 2);
  lid.translate(0, 1.25, 0);
  const merged = mergeGeos([barrelMesh.geometry, wall, bottom, lid]);
  barrelMesh.geometry.dispose();
  barrelMesh.geometry = merged;
  barrelMesh.userData.teeth = barrelTeeth;
  barrelMesh.userData.pinion = 0;
  barrelMesh.userData.radius = pitchR(barrelTeeth);
  barrelMesh.userData.pinionRadius = 0;
}

// --- barrel arbor ---
{
  const geos: THREE.BufferGeometry[] = [];
  const r = 0.5;
  const body = new THREE.CylinderGeometry(r, r, 2.6, 28);
  body.translate(0, 1.3, 0);
  geos.push(body);
  const hook = new THREE.BoxGeometry(0.9, 0.3, 0.3);
  hook.translate(0.55, 1.6, 0);
  geos.push(hook);
  const cap = new THREE.CylinderGeometry(0.62, 0.62, 0.18, 24);
  cap.translate(0, 2.66, 0);
  geos.push(cap);
  const geo = mergeGeos(geos);
  const m = new THREE.Mesh(geo, matSteelSatin);
  m.position.set(BARREL_POS.x, 0, BARREL_POS.y);
  m.castShadow = true;
  m.receiveShadow = true;
  root.add(m);
  register(m, 'arbor', new THREE.Vector3(BARREL_POS.x, 0, BARREL_POS.y).normalize(), 20);
}

// --- mainspring (flat spiral ribbon inside the barrel) ---
{
  const coils = 7.5;
  const rIn = 0.72;
  const rOut = pitchR(barrelTeeth) - 1.32 * MODULE - 0.55;
  const height = 1.05;
  const thick = 0.05;
  const N = 520;
  const positions: number[] = [];
  const indices: number[] = [];
  const normals: number[] = [];
  for (let i = 0; i <= N; i++) {
    const u = i / N;
    const ang = u * coils * Math.PI * 2;
    const rr = rIn + (rOut - rIn) * u;
    const cx = Math.cos(ang) * rr;
    const cz = Math.sin(ang) * rr;
    const nx = Math.cos(ang);
    const nz = Math.sin(ang);
    // 4 vertices per sample (rectangular cross-section)
    const ox = nx * thick * 0.5;
    const oz = nz * thick * 0.5;
    positions.push(cx - ox, 0, cz - oz);
    positions.push(cx - ox, height, cz - oz);
    positions.push(cx + ox, 0, cz + oz);
    positions.push(cx + ox, height, cz + oz);
    normals.push(-nx, 0, -nz, -nx, 0, -nz, nx, 0, nz, nx, 0, nz);
  }
  for (let i = 0; i < N; i++) {
    const a = i * 4;
    const b = (i + 1) * 4;
    // inner face
    indices.push(a, b, a + 1, b, b + 1, a + 1);
    // outer face
    indices.push(a + 2, a + 3, b + 2, b + 2, a + 3, b + 3);
    // top
    indices.push(a + 1, b + 1, a + 3, b + 1, b + 3, a + 3);
    // bottom
    indices.push(a, a + 2, b, b, a + 2, b + 2);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(normals, 3));
  geo.setIndex(indices);
  const m = new THREE.Mesh(geo, matBlued);
  m.position.set(BARREL_POS.x, 0.2, BARREL_POS.y);
  m.castShadow = true;
  root.add(m);
  register(m, 'mainspring', new THREE.Vector3(BARREL_POS.x, 0, BARREL_POS.y).normalize(), 8);
}

// --- train wheels + pinions ---
const wheelMat = matSteelPolish;
const pinionMat = matSteelPolish;

// center wheel (80) & center pinion (12)
const centerWheel = makeGear(
  {
    teeth: centerTeeth,
    module: MODULE,
    phaseWorld: alphaCT,
    height: 0.36,
    y: 0.6,
    material: wheelMat,
    kind: 'wheel',
    spokes: 4,
    hubRadius: 0.68,
    spokeHalfHub: 0.17,
    spokeHalfRim: 0.16,
  },
  'center_wheel',
  CENTER_POS
);
centerWheel.userData = {
  teeth: centerTeeth,
  pinion: centerPinionLeaves,
  radius: pitchR(centerTeeth),
  pinionRadius: pitchR(centerPinionLeaves),
  explodeDir: new THREE.Vector3(CENTER_POS.x, 0, CENTER_POS.y).normalize(),
  explodeDist: 14,
  basePos: centerWheel.position.clone(),
};

const centerPinion = makeGear(
  {
    teeth: centerPinionLeaves,
    module: MODULE,
    phaseWorld: alphaBC + Math.PI + Math.PI / centerPinionLeaves,
    height: 0.45,
    y: 0.1,
    material: pinionMat,
    kind: 'pinion',
  },
  'center_pinion',
  CENTER_POS
);

// third wheel (75) & third pinion (10)
const thirdWheel = makeGear(
  {
    teeth: thirdTeeth,
    module: MODULE,
    phaseWorld: alphaTF,
    height: 0.36,
    y: 1.0,
    material: wheelMat,
    kind: 'wheel',
    spokes: 3,
    hubRadius: 0.66,
    spokeHalfHub: 0.16,
    spokeHalfRim: 0.15,
  },
  'third_wheel',
  THIRD_POS
);
thirdWheel.userData = {
  teeth: thirdTeeth,
  pinion: thirdPinionLeaves,
  radius: pitchR(thirdTeeth),
  pinionRadius: pitchR(thirdPinionLeaves),
  explodeDir: new THREE.Vector3(THIRD_POS.x, 0, THIRD_POS.y).normalize(),
  explodeDist: 15,
  basePos: thirdWheel.position.clone(),
};

const thirdPinion = makeGear(
  {
    teeth: thirdPinionLeaves,
    module: MODULE,
    phaseWorld: alphaCT + Math.PI + Math.PI / thirdPinionLeaves,
    height: 0.45,
    y: 0.6,
    material: pinionMat,
    kind: 'pinion',
  },
  'third_pinion',
  THIRD_POS
);

// fourth wheel (80) & fourth pinion (10)
const fourthWheel = makeGear(
  {
    teeth: fourthTeeth,
    module: MODULE,
    phaseWorld: alphaFE,
    height: 0.36,
    y: 1.4,
    material: wheelMat,
    kind: 'wheel',
    spokes: 4,
    hubRadius: 0.68,
    spokeHalfHub: 0.17,
    spokeHalfRim: 0.16,
  },
  'fourth_wheel',
  FOURTH_POS
);
fourthWheel.userData = {
  teeth: fourthTeeth,
  pinion: fourthPinionLeaves,
  radius: pitchR(fourthTeeth),
  pinionRadius: pitchR(fourthPinionLeaves),
  explodeDir: new THREE.Vector3(FOURTH_POS.x, 0, FOURTH_POS.y).normalize(),
  explodeDist: 15,
  basePos: fourthWheel.position.clone(),
};

const fourthPinion = makeGear(
  {
    teeth: fourthPinionLeaves,
    module: MODULE,
    phaseWorld: alphaTF + Math.PI + Math.PI / fourthPinionLeaves,
    height: 0.45,
    y: 1.0,
    material: pinionMat,
    kind: 'pinion',
  },
  'fourth_pinion',
  FOURTH_POS
);

// escape wheel (15, club teeth) & escape pinion (8)
const escapeWheel = makeGear(
  {
    teeth: escapeTeeth,
    module: MODULE,
    phaseWorld: 0,
    height: 0.28,
    y: 1.8,
    material: matBrass,
    kind: 'wheel',
    hubRadius: 0.55,
    hubHeight: 0.45,
  },
  'escape_wheel',
  ESCAPE_POS
);
escapeWheel.userData = {
  teeth: escapeTeeth,
  pinion: escapePinionLeaves,
  radius: pitchR(escapeTeeth),
  pinionRadius: pitchR(escapePinionLeaves),
  explodeDir: new THREE.Vector3(ESCAPE_POS.x, 0, ESCAPE_POS.y).normalize(),
  explodeDist: 15,
  basePos: escapeWheel.position.clone(),
};
// spokes for escape wheel (add crossing holes via a second thin spoked disc on top)
{
  const sp = spokedWheelShape(escapeTeeth, MODULE, 0, 0.16, 0.42, 3, 0.12, 0.07);
  const g = extrudeFlat(sp, 0.05, 0.008);
  g.translate(0, 0.29, 0);
  const merged = mergeGeos([escapeWheel.geometry, g]);
  escapeWheel.geometry.dispose();
  escapeWheel.geometry = merged;
}

const escapePinion = makeGear(
  {
    teeth: escapePinionLeaves,
    module: MODULE,
    phaseWorld: alphaFE + Math.PI + Math.PI / escapePinionLeaves,
    height: 0.45,
    y: 1.4,
    material: pinionMat,
    kind: 'pinion',
  },
  'escape_pinion',
  ESCAPE_POS
);

/* --------------------------- ESCAPEMENT ---------------------------- */

// Direction from fork pivot to escape wheel centre and to balance centre
const dirForkToEsc = new THREE.Vector2().subVectors(ESCAPE_POS, FORK_POS);
const dirForkToBal = new THREE.Vector2().subVectors(BALANCE_POS, FORK_POS);
const forkLenEsc = dirForkToEsc.length();
const forkLenBal = dirForkToBal.length();
const uEsc = dirForkToEsc.clone().normalize();
const uBal = dirForkToBal.clone().normalize();

/** box between two 2-D points, lying flat, from y0 to y0+h */
function boxBar(a: THREE.Vector2, b: THREE.Vector2, w: number, h: number, y0: number): THREE.BufferGeometry {
  const d = new THREE.Vector2().subVectors(b, a);
  const len = d.length();
  const g = new THREE.BoxGeometry(len, h, w);
  const ang = Math.atan2(d.y, d.x);
  g.rotateZ(ang);
  const mid = new THREE.Vector2().addVectors(a, b).multiplyScalar(0.5);
  g.rotateX(-Math.PI / 2); // lay flat: shape x stays, shape y -> -z
  // after rotateX(-PI/2): geometry x-axis is along world x, box length along x, width along world -z
  const geo2 = new THREE.BoxGeometry(len, h, w);
  geo2.rotateY(-ang); // rotate in x-z plane: x -> angle -ang ? handle below
  geo2.translate(mid.x, y0 + h / 2, -mid.y);
  // NOTE: shape-plane y maps to world -z, so convert the mid point accordingly
  geo2.translate(0, 0, 2 * mid.y); // fix: mid.z should equal mid.y in world z
  g.dispose();
  return geo2;
}

/* pallet fork ------------------------------------------------------ */
// fork pivot is at FORK_POS, geometry built in local coordinates (pivot at origin)

const forkGroup = new THREE.Group();
forkGroup.position.set(FORK_POS.x, 0, FORK_POS.y);
root.add(forkGroup);

// escape arm and balance arm as world-space polylines converted to local
const escEnd = new THREE.Vector2(uEsc.x * (forkLenEsc - 1.02), uEsc.y * (forkLenEsc - 1.02));
const balEnd = new THREE.Vector2(uBal.x * (forkLenBal - 1.12), uBal.y * (forkLenBal - 1.12));

const forkGeos: THREE.BufferGeometry[] = [];
{
  // main body bar from escape end to balance end
  const d = new THREE.Vector2().subVectors(balEnd, escEnd);
  const len = d.length();
  const ang = Math.atan2(d.y, d.x);
  const bar = new THREE.BoxGeometry(len, 0.3, 0.34);
  bar.rotateY(-ang);
  const mid = new THREE.Vector2().addVectors(escEnd, balEnd).multiplyScalar(0.5);
  bar.translate(mid.x, 1.9 + 0.15, mid.y);
  forkGeos.push(bar);

  // boss at pivot
  const boss = new THREE.CylinderGeometry(0.38, 0.38, 0.46, 24);
  boss.translate(0, 1.9 + 0.23, 0);
  forkGeos.push(boss);

  // crossbar holding the two pallet stones (perpendicular to escape arm)
  const perp = new THREE.Vector2(-uEsc.y, uEsc.x);
  const c1 = new THREE.Vector2(escEnd.x + perp.x * 0.42, escEnd.y + perp.y * 0.42);
  const c2 = new THREE.Vector2(escEnd.x - perp.x * 0.42, escEnd.y - perp.y * 0.42);
  const cd = new THREE.Vector2().subVectors(c2, c1);
  const cLen = cd.length();
  const cAng = Math.atan2(cd.y, cd.x);
  const cross = new THREE.BoxGeometry(cLen, 0.26, 0.24);
  cross.rotateY(-cAng);
  cross.translate(escEnd.x, 1.9 + 0.13, escEnd.y);
  forkGeos.push(cross);

  // fork horn: two prongs around the impulse pin at balance roller
  const hornPerp = new THREE.Vector2(-uBal.y, uBal.x);
  const tip = balEnd.clone();
  const p1a = new THREE.Vector2(tip.x + hornPerp.x * 0.26, tip.y + hornPerp.y * 0.26);
  const p1b = new THREE.Vector2(
    p1a.x - uBal.x * 0.55 + hornPerp.x * 0.1,
    p1a.y - uBal.y * 0.55 + hornPerp.y * 0.1
  );
  const p2a = new THREE.Vector2(tip.x - hornPerp.x * 0.26, tip.y - hornPerp.y * 0.26);
  const p2b = new THREE.Vector2(
    p2a.x - uBal.x * 0.55 - hornPerp.x * 0.1,
    p2a.y - uBal.y * 0.55 - hornPerp.y * 0.1
  );
  for (const [pa, pb] of [
    [p1a, p1b],
    [p2a, p2b],
  ] as Array<[THREE.Vector2, THREE.Vector2]>) {
    const dd = new THREE.Vector2().subVectors(pb, pa);
    const l = dd.length();
    const a = Math.atan2(dd.y, dd.x);
    const prong = new THREE.BoxGeometry(l, 0.24, 0.18);
    prong.rotateY(-a);
    prong.translate((pa.x + pb.x) / 2, 1.9 + 0.12, (pa.y + pb.y) / 2);
    forkGeos.push(prong);
  }
  // connecting piece between prongs and body
  const conn = new THREE.BoxGeometry(0.6, 0.24, 0.5);
  conn.translate(tip.x, 1.9 + 0.12, tip.y);
  forkGeos.push(conn);
}

const forkMesh = new THREE.Mesh(mergeGeos(forkGeos), matSteelPolish);
forkMesh.castShadow = true;
forkMesh.receiveShadow = true;
forkMesh.name = 'pallet_fork';
forkGroup.add(forkMesh);
forkMesh.userData.explodeDir = new THREE.Vector3(FORK_POS.x, 0, FORK_POS.y).normalize();
forkMesh.userData.explodeDist = 17;
forkMesh.userData.basePos = forkMesh.position.clone();
parts.push(forkMesh);
usedNames.add('pallet_fork');

// pallet stones (ruby) at the escape wheel rim
const stoneGeos: THREE.BufferGeometry[] = [];
const stoneLocal: Array<{ x: number; z: number; ang: number }> = [];
{
  const escLocal = new THREE.Vector2(ESCAPE_POS.x - FORK_POS.x, ESCAPE_POS.y - FORK_POS.y);
  const uToEsc = escLocal.clone().normalize();
  const perp = new THREE.Vector2(-uToEsc.y, uToEsc.x);
  const dist = escLocal.length() - 1.08;
  for (const s of [1, -1]) {
    const p = new THREE.Vector2(
      uToEsc.x * dist + perp.x * 0.42 * s,
      uToEsc.y * dist + perp.y * 0.42 * s
    );
    stoneLocal.push({ x: p.x, z: p.y, ang: Math.atan2(uToEsc.y, uToEsc.x) });
  }
}
for (let i = 0; i < 2; i++) {
  const s = stoneLocal[i];
  const g = new THREE.BoxGeometry(0.22, 0.34, 0.3);
  g.rotateY(-s.ang);
  g.translate(s.x, 1.9 + 0.17, s.z);
  stoneGeos.push(g);
}
// pallet_stone_1 / _2
for (let i = 0; i < 2; i++) {
  const s = stoneLocal[i];
  const g = new THREE.BoxGeometry(0.24, 0.36, 0.32);
  g.rotateY(-s.ang);
  g.translate(s.x, 0.17, s.z);
  const m = new THREE.Mesh(g, matJewel);
  m.position.y = 1.9;
  m.castShadow = true;
  m.name = `pallet_stone_${i + 1}`;
  m.userData.explodeDir = new THREE.Vector3(s.x, 0, s.z).normalize();
  m.userData.explodeDist = 6;
  m.userData.basePos = m.position.clone();
  forkGroup.add(m);
  parts.push(m);
  usedNames.add(m.name);
}

/* balance wheel ---------------------------------------------------- */
const BALANCE_R = 5.0;

const balanceGroup = new THREE.Group();
balanceGroup.position.set(BALANCE_POS.x, 0, BALANCE_POS.y);
root.add(balanceGroup);

const balGeos: THREE.BufferGeometry[] = [];
{
  // rim (torus-like ring, flat)
  const rimShape = new THREE.Shape();
  const rimOut = BALANCE_R;
  const rimIn = BALANCE_R - 0.62;
  rimShape.absarc(0, 0, rimOut, 0, Math.PI * 2, false);
  const hole = new THREE.Path();
  hole.absarc(0, 0, rimIn, 0, Math.PI * 2, true);
  rimShape.holes.push(hole);
  const rimGeo = extrudeFlat(rimShape, 0.36, 0.04);
  balGeos.push(rimGeo);

  // 3 spokes
  for (let i = 0; i < 3; i++) {
    const a = (i / 3) * Math.PI * 2 + Math.PI / 6;
    const sp = new THREE.BoxGeometry(rimIn - 0.55, 0.26, 0.5);
    sp.rotateY(-a);
    sp.translate(((rimIn + 0.55) / 2) * Math.cos(a), 0.18, ((rimIn + 0.55) / 2) * Math.sin(a));
    // rotateY on a box centred at origin then translate: fine
    balGeos.push(sp);
  }

  // hub
  const hub = new THREE.CylinderGeometry(0.72, 0.72, 0.62, 28);
  hub.translate(0, 0.31, 0);
  balGeos.push(hub);

  // roller table (small disc) with impulse pin seat
  const roller = new THREE.CylinderGeometry(0.95, 0.95, 0.22, 28);
  roller.translate(0, 0.11, 0);
  balGeos.push(roller);

  // timing screws around the rim
  const screwCount = 12;
  for (let i = 0; i < screwCount; i++) {
    const a = (i / screwCount) * Math.PI * 2;
    const sg = new THREE.CylinderGeometry(0.16, 0.16, 0.7, 10);
    sg.rotateZ(Math.PI / 2);
    sg.rotateY(-a);
    sg.translate((rimOut + 0.15) * Math.cos(a), 0.18, (rimOut + 0.15) * Math.sin(a));
    balGeos.push(sg);
    const head = new THREE.CylinderGeometry(0.22, 0.22, 0.18, 12);
    head.rotateY(-a);
    head.translate((rimOut + 0.36) * Math.cos(a), 0.18, (rimOut + 0.36) * Math.sin(a));
    balGeos.push(head);
  }
}
const balanceMesh = new THREE.Mesh(mergeGeos(balGeos), matSteelSatin);
balanceMesh.castShadow = true;
balanceMesh.receiveShadow = true;
balanceMesh.name = 'balance_wheel';
balanceGroup.add(balanceMesh);
balanceMesh.userData.explodeDir = new THREE.Vector3(BALANCE_POS.x, 0, BALANCE_POS.y).normalize();
balanceMesh.userData.explodeDist = 20;
balanceMesh.userData.basePos = balanceMesh.position.clone();
parts.push(balanceMesh);
usedNames.add('balance_wheel');

// impulse pin (ruby) on the roller, pointing toward the fork when the balance is at 0
{
  const towardFork = new THREE.Vector2(-uBal.x, -uBal.y); // from balance centre towards fork
  const g = new THREE.CylinderGeometry(0.13, 0.13, 0.42, 14);
  g.translate(0, 0.3, 0);
  const pin = new THREE.Mesh(g, matJewel);
  pin.position.set(towardFork.x * 1.02, 0, towardFork.y * 1.02);
  pin.castShadow = true;
  pin.name = 'impulse_pin';
  pin.userData.explodeDir = new THREE.Vector3(towardFork.x, 0, towardFork.y).normalize();
  pin.userData.explodeDist = 4;
  pin.userData.basePos = pin.position.clone();
  balanceGroup.add(pin);
  parts.push(pin);
  usedNames.add('impulse_pin');
}

/* hairspring ------------------------------------------------------- */
const HAIR_Y = 3.55;
const HAIR_R_IN = 0.8;
const HAIR_R_OUT = 3.15;
const HAIR_COILS = 7.25;
const HAIR_N = 520;
const HAIR_H = 0.3;
const HAIR_THICK = 0.045;

// outer end of the spiral sits at the direction from balance centre to the stud
const studDir = new THREE.Vector2().subVectors(new THREE.Vector2(9.02, 11.09), BALANCE_POS).normalize();
let studAngle = Math.atan2(studDir.y, studDir.x);
// the spiral's outer end angle: base angle = studAngle - HAIR_COILS*2PI (mod 2PI)
const hairBaseAngle = studAngle - HAIR_COILS * Math.PI * 2;

const hairGeo = new THREE.BufferGeometry();
{
  const pos: number[] = [];
  const idx: number[] = [];
  for (let i = 0; i <= HAIR_N; i++) {
    const u = i / HAIR_N;
    const ang = hairBaseAngle + u * HAIR_COILS * Math.PI * 2;
    const rr = HAIR_R_IN + (HAIR_R_OUT - HAIR_R_IN) * u;
    const cx = Math.cos(ang) * rr * 0.5; // placeholder, real values set in update
    const cz = Math.sin(ang) * rr * 0.5;
    void cx;
    void cz;
    pos.push(0, 0, 0, 0, HAIR_H, 0, 0, 0, 0, 0, HAIR_H, 0);
  }
  for (let i = 0; i < HAIR_N; i++) {
    const a = i * 4;
    const b = (i + 1) * 4;
    idx.push(a, b, a + 1, b, b + 1, a + 1);
    idx.push(a + 2, a + 3, b + 2, b + 2, a + 3, b + 3);
    idx.push(a + 1, b + 1, a + 3, b + 1, b + 3, a + 3);
    idx.push(a, a + 2, b, b, a + 2, b + 2);
  }
  hairGeo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  hairGeo.setIndex(idx);
}

const hairMesh = new THREE.Mesh(hairGeo, matHair);
hairMesh.position.set(BALANCE_POS.x, HAIR_Y, BALANCE_POS.y);
hairMesh.castShadow = false;
hairMesh.name = 'hairspring';
hairMesh.userData.explodeDir = new THREE.Vector3(BALANCE_POS.x, 0, BALANCE_POS.y).normalize();
hairMesh.userData.explodeDist = 13;
hairMesh.userData.basePos = hairMesh.position.clone();
root.add(hairMesh);
parts.push(hairMesh);
usedNames.add('hairspring');

function updateHairspring(balAngle: number): void {
  const posAttr = hairGeo.getAttribute('position') as THREE.BufferAttribute;
  const arr = posAttr.array as Float32Array;
  for (let i = 0; i <= HAIR_N; i++) {
    const u = i / HAIR_N;
    // angular position: inner end follows the balance, outer end fixed
    const ang = hairBaseAngle + u * HAIR_COILS * Math.PI * 2 + balAngle * (1 - u) * (1 - u);
    // breathing: inner coils move in/out with the balance angle
    const rr =
      HAIR_R_IN +
      (HAIR_R_OUT - HAIR_R_IN) * u +
      balAngle * 0.022 * Math.pow(1 - u, 1.6);
    const cx = Math.cos(ang) * rr;
    const cz = Math.sin(ang) * rr;
    const nx = Math.cos(ang);
    const nz = Math.sin(ang);
    const ox = nx * HAIR_THICK * 0.5;
    const oz = nz * HAIR_THICK * 0.5;
    const o = i * 12;
    arr[o + 0] = cx - ox;
    arr[o + 1] = 0;
    arr[o + 2] = cz - oz;
    arr[o + 3] = cx - ox;
    arr[o + 4] = HAIR_H;
    arr[o + 5] = cz - oz;
    arr[o + 6] = cx + ox;
    arr[o + 7] = 0;
    arr[o + 8] = cz + oz;
    arr[o + 9] = cx + ox;
    arr[o + 10] = HAIR_H;
    arr[o + 11] = cz + oz;
  }
  posAttr.needsUpdate = true;
  hairGeo.computeVertexNormals();
}

// hairspring stud (holding the outer end of the hairspring, hangs from the cock)
{
  const geos: THREE.BufferGeometry[] = [];
  const studPos = new THREE.Vector2(
    BALANCE_POS.x + studDir.x * HAIR_R_OUT,
    BALANCE_POS.y + studDir.y * HAIR_R_OUT
  );
  const post = new THREE.CylinderGeometry(0.11, 0.11, 0.62, 14);
  post.translate(0, 0.31, 0);
  geos.push(post);
  const clamp = new THREE.BoxGeometry(0.34, 0.2, 0.28);
  clamp.translate(0, 0.16, 0);
  geos.push(clamp);
  const foot = new THREE.BoxGeometry(0.5, 0.14, 0.34);
  foot.translate(0, 0.66, 0);
  geos.push(foot);
  const geo = mergeGeos(geos);
  const m = new THREE.Mesh(geo, matSteelPolish);
  m.position.set(studPos.x, HAIR_Y - 0.05, studPos.y);
  m.castShadow = true;
  root.add(m);
  register(m, 'stud', new THREE.Vector3(studPos.x, 0, studPos.y).normalize(), 22);
}

/* ------------------------ MOTION WORKS ----------------------------- */
// cannon pinion on the center arbor (drives minute hand), minute wheel, hour wheel (12:1)

const cannonPinion = (() => {
  const shape = gearShape(10, 0.1, 0, 'pinion');
  const g = extrudeFlat(shape, 0.35, 0.01);
  const tube = new THREE.CylinderGeometry(0.42, 0.42, 1.7, 20);
  tube.translate(0, 0.85, 0);
  const geo = mergeGeos([g, tube]);
  const m = new THREE.Mesh(geo, matSteelPolish);
  m.position.set(CENTER_POS.x, 2.78, CENTER_POS.y);
  m.castShadow = true;
  root.add(m);
  register(m, 'cannon_pinion', new THREE.Vector3(CENTER_POS.x, 0, CENTER_POS.y).normalize(), 12);
  return m;
})();

// minute wheel (meshes with cannon pinion) placed beside the center wheel, on the plate
const MINUTE_POS = new THREE.Vector2(-3.4, 4.4);
const minuteWheel = (() => {
  const shape = gearShape(36, 0.1, 0.3, 'wheel');
  const body = extrudeFlat(shape, 0.3, 0.02);
  const pinionShape = gearShape(10, 0.1, 0, 'pinion');
  const pin = extrudeFlat(pinionShape, 0.3, 0.01);
  pin.translate(0, 0.3, 0);
  const shaft = new THREE.CylinderGeometry(0.3, 0.3, 1.2, 16);
  shaft.translate(0, 0.6, 0);
  const geo = mergeGeos([body, pin, shaft]);
  const m = new THREE.Mesh(geo, matBrass);
  m.position.set(MINUTE_POS.x, 0.5, MINUTE_POS.y);
  m.castShadow = true;
  root.add(m);
  register(m, 'minute_wheel', new THREE.Vector3(MINUTE_POS.x, 0, MINUTE_POS.y).normalize(), 10);
  return m;
})();

// hour wheel (drives the hour hand), coaxial with the center wheel but higher up
const hourWheel = (() => {
  const shape = gearShape(48, 0.1, 0.2, 'wheel');
  const body = extrudeFlat(shape, 0.3, 0.02);
  const tube = new THREE.CylinderGeometry(0.55, 0.55, 0.9, 20);
  tube.translate(0, 0.15, 0);
  const geo = mergeGeos([body, tube]);
  const m = new THREE.Mesh(geo, matBrass);
  m.position.set(CENTER_POS.x, 2.5, CENTER_POS.y);
  m.castShadow = true;
  root.add(m);
  register(m, 'hour_wheel', new THREE.Vector3(CENTER_POS.x, 0, CENTER_POS.y).normalize(), 18);
  return m;
})();

/* --------------------------- HANDS --------------------------------- */

function makeHand(
  name: string,
  length: number,
  width: number,
  tail: number,
  y: number,
  pos: THREE.Vector2,
  mat: THREE.Material,
  holeR: number,
  explodeDist: number
): THREE.Mesh {
  const s = new THREE.Shape();
  // blade (dauphine style)
  s.moveTo(-width * 0.5, -tail);
  s.lineTo(width * 0.5, -tail);
  s.lineTo(width * 0.55, 0);
  s.lineTo(width * 0.22, length * 0.82);
  s.lineTo(0, length);
  s.lineTo(-width * 0.22, length * 0.82);
  s.lineTo(-width * 0.55, 0);
  s.closePath();
  const geo = extrudeFlat(s, 0.12, 0.008);
  // hub
  const hubG = new THREE.CylinderGeometry(holeR, holeR, 0.2, 20);
  hubG.translate(0, 0.06, 0);
  const merged = mergeGeos([geo, hubG]);
  const m = new THREE.Mesh(merged, mat);
  m.position.set(pos.x, y, pos.y);
  m.castShadow = true;
  root.add(m);
  register(m, name, new THREE.Vector3(pos.x, 0, pos.y).normalize(), explodeDist);
  return m;
}

const minuteHand = makeHand('minute_hand', 13.5, 1.1, 2.4, 4.05, CENTER_POS, matBlued, 0.62, 24);
const hourHand = makeHand('hour_hand', 8.6, 1.5, 2.0, 4.32, CENTER_POS, matBlued, 0.78, 28);
const secondHand = makeHand('second_hand', 6.0, 0.42, 1.2, 2.72, FOURTH_POS, matBlued, 0.34, 20);

/* ----------------------- WINDING WORKS ----------------------------- */

const ratchetPos = BARREL_POS.clone();
const RATCHET_R = pitchR(36);

const ratchetWheel = (() => {
  const shape = gearShape(36, MODULE * 0.9, 0, 'wheel');
  const body = extrudeFlat(shape, 0.32, 0.02);
  const hub = new THREE.CylinderGeometry(0.75, 0.75, 0.6, 24);
  hub.translate(0, 0.3, 0);
  const geo = mergeGeos([body, hub]);
  const m = new THREE.Mesh(geo, matSteelSatin);
  m.position.set(ratchetPos.x, 2.85, ratchetPos.y);
  m.castShadow = true;
  root.add(m);
  register(m, 'ratchet_wheel', new THREE.Vector3(ratchetPos.x, 0, ratchetPos.y).normalize(), 16);
  return m;
})();

const crownWheelPos = new THREE.Vector2(
  ratchetPos.x + (RATCHET_R + 0.42) * Math.cos((200 * Math.PI) / 180),
  ratchetPos.y + (RATCHET_R + 0.42) * Math.sin((200 * Math.PI) / 180)
);
const crownWheel = (() => {
  const shape = gearShape(30, MODULE * 0.9, 0.2, 'wheel');
  const body = extrudeFlat(shape, 0.3, 0.02);
  const pinShape = gearShape(6, 0.14, 0, 'pinion');
  const pin = extrudeFlat(pinShape, 0.3, 0.01);
  pin.translate(0, 0.32, 0);
  const shaft = new THREE.CylinderGeometry(0.3, 0.3, 1.0, 16);
  shaft.translate(0, 0.5, 0);
  const geo = mergeGeos([body, pin, shaft]);
  const m = new THREE.Mesh(geo, matSteelSatin);
  m.position.set(crownWheelPos.x, 2.82, crownWheelPos.y);
  m.castShadow = true;
  root.add(m);
  register(m, 'crown_wheel', new THREE.Vector3(crownWheelPos.x, 0, crownWheelPos.y).normalize(), 18);
  return m;
})();

// click (pawl) engaging the ratchet wheel
{
  const pivot = new THREE.Vector2(-3.6, -0.7);
  const s = new THREE.Shape();
  s.moveTo(-0.75, -0.3);
  s.lineTo(0.7, -0.42);
  s.lineTo(1.15, 0.2);
  s.lineTo(0.5, 0.42);
  s.lineTo(-0.75, 0.32);
  s.closePath();
  const geo = extrudeFlat(s, 0.28, 0.02);
  const pivotG = new THREE.CylinderGeometry(0.32, 0.32, 0.6, 18);
  pivotG.translate(0, 0.14, 0);
  const merged = mergeGeos([geo, pivotG]);
  const ang = Math.atan2(ratchetPos.y - pivot.y, ratchetPos.x - pivot.x);
  const m = new THREE.Mesh(merged, matSteelPolish);
  m.position.set(pivot.x, 2.72, pivot.y);
  m.rotation.y = -ang + 0.35;
  m.castShadow = true;
  root.add(m);
  register(m, 'click', new THREE.Vector3(pivot.x, 0, pivot.y).normalize(), 12);
}

// click spring (thin blued wire)
{
  const curve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-5.6, 2.95, -2.4),
    new THREE.Vector3(-4.6, 2.95, -1.3),
    new THREE.Vector3(-3.9, 2.95, -0.4),
    new THREE.Vector3(-3.5, 2.95, 0.2),
  ]);
  const geo = new THREE.TubeGeometry(curve, 24, 0.09, 8, false);
  const m = new THREE.Mesh(geo, matBlued);
  m.castShadow = true;
  root.add(m);
  register(m, 'click_spring', new THREE.Vector3(-4.5, 0, -1.0).normalize(), 14);
}

// stem + crown (at 9 o'clock, along -x)
const stem = (() => {
  const g = new THREE.CylinderGeometry(0.38, 0.38, 9.5, 20);
  g.rotateZ(Math.PI / 2);
  const m = new THREE.Mesh(g, matSteelSatin);
  m.position.set(-11.6, 2.3, 0.0);
  m.castShadow = true;
  root.add(m);
  register(m, 'stem', new THREE.Vector3(-1, 0, 0), 24);
  return m;
})();

const crown = (() => {
  const geos: THREE.BufferGeometry[] = [];
  const core = new THREE.CylinderGeometry(1.85, 1.85, 1.5, 32);
  core.rotateZ(Math.PI / 2);
  geos.push(core);
  const knurlCount = 22;
  for (let i = 0; i < knurlCount; i++) {
    const a = (i / knurlCount) * Math.PI * 2;
    const k = new THREE.BoxGeometry(1.42, 0.3, 0.3);
    k.rotateX(a);
    k.rotateZ(Math.PI / 2);
    k.translate(0, 1.78 * Math.cos(a), 1.78 * Math.sin(a));
    geos.push(k);
  }
  const neck = new THREE.CylinderGeometry(0.7, 0.7, 1.0, 20);
  neck.rotateZ(Math.PI / 2);
  neck.translate(1.1, 0, 0);
  geos.push(neck);
  const geo = mergeGeos(geos);
  const m = new THREE.Mesh(geo, matSteelPolish);
  m.position.set(-17.6, 2.3, 0.0);
  m.castShadow = true;
  root.add(m);
  register(m, 'crown', new THREE.Vector3(-1, 0, 0), 32);
  return m;
})();

// setting lever (near the stem, on the plate edge)
const settingLever = (() => {
  const s = new THREE.Shape();
  s.moveTo(-1.6, -0.45);
  s.lineTo(1.2, -0.3);
  s.lineTo(1.75, 0.25);
  s.lineTo(0.6, 0.6);
  s.lineTo(-1.6, 0.45);
  s.closePath();
  const geo = extrudeFlat(s, 0.3, 0.02);
  const m = new THREE.Mesh(geo, matSteelSatin);
  m.position.set(-13.6, 1.15, 3.2);
  m.rotation.y = 0.55;
  m.castShadow = true;
  root.add(m);
  register(m, 'setting_lever', new THREE.Vector3(-13.6, 0, 3.2).normalize(), 18);
  return m;
})();

/* --------------------------- 17 JEWELS ----------------------------- */

interface JewelSpec {
  pos: THREE.Vector2;
  y: number;
  chaton: boolean;
  r?: number;
  parent?: THREE.Object3D;
  local?: boolean;
}

const jewelSpecs: JewelSpec[] = [
  // barrel arbor (plate + bridge)
  { pos: BARREL_POS, y: 0.02, chaton: true },
  { pos: BARREL_POS, y: 2.76, chaton: true },
  // center (plate + bridge)
  { pos: CENTER_POS, y: 0.02, chaton: true },
  { pos: CENTER_POS, y: 2.76, chaton: true },
  // third (plate + bridge)
  { pos: THIRD_POS, y: 0.02, chaton: true },
  { pos: THIRD_POS, y: 2.76, chaton: true },
  // fourth (plate + bridge)
  { pos: FOURTH_POS, y: 0.02, chaton: true },
  { pos: FOURTH_POS, y: 2.76, chaton: true },
  // escape (plate + pallet bridge)
  { pos: ESCAPE_POS, y: 0.02, chaton: true },
  { pos: ESCAPE_POS, y: 2.7, chaton: true },
  // pallet fork (plate + bridge)
  { pos: FORK_POS, y: 0.02, chaton: true },
  { pos: FORK_POS, y: 2.7, chaton: true },
  // balance (plate + cock)
  { pos: BALANCE_POS, y: 2.62, chaton: true },
  { pos: BALANCE_POS, y: 4.36, chaton: true },
  // crown wheel / ratchet pivots
  { pos: crownWheelPos, y: 2.72, chaton: true },
  { pos: new THREE.Vector2(-3.6, -0.7), y: 2.6, chaton: false, r: 0.42 },
  // minute wheel
  { pos: MINUTE_POS, y: 0.42, chaton: false, r: 0.44 },
];

for (let i = 0; i < jewelSpecs.length; i++) {
  const j = jewelSpecs[i];
  const r = j.r ?? 0.36;
  const ring = new THREE.CylinderGeometry(r, r, 0.1, 20);
  ring.translate(0, 0.05, 0);
  const dome = new THREE.SphereGeometry(r * 0.72, 18, 10, 0, Math.PI * 2, 0, Math.PI * 0.5);
  dome.translate(0, 0.09, 0);
  const geo = mergeGeos([ring, dome]);
  const m = new THREE.Mesh(geo, matJewel);
  m.position.set(j.pos.x, j.y, j.pos.y);
  m.castShadow = false;
  m.receiveShadow = false;
  const dir = new THREE.Vector3(j.pos.x, 0, j.pos.y).normalize();
  if (dir.lengthSq() < 0.001) dir.set(0, 1, 0);
  register(m, `jewel_${i + 1}`, dir, 22);
  root.add(m);

  if (j.chaton) {
    const cg: THREE.BufferGeometry[] = [];
    const outer = new THREE.CylinderGeometry(r * 2.05, r * 2.05, 0.14, 28, 1, false);
    cg.push(outer);
    const bevel = new THREE.TorusGeometry(r * 1.85, 0.07, 8, 28);
    bevel.rotateX(Math.PI / 2);
    bevel.translate(0, 0.07, 0);
    cg.push(bevel);
    const cshape = new THREE.Shape();
    cshape.absarc(0, 0, r * 1.35, 0, Math.PI * 2, false);
    const chole = new THREE.Path();
    chole.absarc(0, 0, r * 1.05, 0, Math.PI * 2, true);
    cshape.holes.push(chole);
    const cring = extrudeFlat(cshape, 0.06, 0.01);
    cg.push(cring);
    const geo2 = mergeGeos(cg);
    const chaton = new THREE.Mesh(geo2, matGold);
    chaton.position.set(j.pos.x, j.y - 0.08, j.pos.y);
    chaton.castShadow = false;
    register(chaton, `chaton_${i + 1}`, dir, 23);
    root.add(chaton);
  }
}

/* ----------------------------- SCREWS ------------------------------ */

interface ScrewSpec {
  pos: THREE.Vector2;
  y: number;
  r?: number;
  h?: number;
}

const screwSpecs: ScrewSpec[] = [
  // bridge screws (through the plate rim / bridge feet)
  { pos: new THREE.Vector2(-16.0, 4.7), y: 2.75, r: 0.62 },
  { pos: new THREE.Vector2(16.5, -6.1), y: 2.75, r: 0.62 },
  { pos: new THREE.Vector2(14.6, 10.2), y: 2.7, r: 0.55 },
  { pos: new THREE.Vector2(11.6, 14.1), y: 4.35, r: 0.62 },
  // train bridge screws
  { pos: new THREE.Vector2(-6.9, -4.9), y: 2.75, r: 0.5 },
  { pos: new THREE.Vector2(2.6, -3.4), y: 2.75, r: 0.46 },
  // barrel bridge screw near the barrel
  { pos: new THREE.Vector2(-9.4, 3.6), y: 2.75, r: 0.52 },
  // ratchet wheel screw (on the barrel arbor)
  { pos: BARREL_POS, y: 3.2, r: 0.72 },
  // crown wheel screw
  { pos: crownWheelPos, y: 3.16, r: 0.6 },
  // click screw
  { pos: new THREE.Vector2(-3.6, -0.7), y: 3.05, r: 0.42 },
  // setting lever screw
  { pos: new THREE.Vector2(-13.7, 3.1), y: 1.5, r: 0.4 },
  // pallet bridge screw
  { pos: new THREE.Vector2(4.6, 8.0), y: 2.7, r: 0.42 },
];

for (let i = 0; i < screwSpecs.length; i++) {
  const s = screwSpecs[i];
  const r = s.r ?? 0.5;
  const h = s.h ?? 0.26;
  const geos: THREE.BufferGeometry[] = [];
  const head = new THREE.CylinderGeometry(r, r * 0.94, h, 26);
  head.translate(0, h / 2, 0);
  geos.push(head);
  // domed top
  const top = new THREE.SphereGeometry(r * 0.98, 22, 8, 0, Math.PI * 2, 0, Math.PI * 0.5);
  top.scale(1, 0.35, 1);
  top.translate(0, h, 0);
  geos.push(top);
  // slot (cut through: draw as a dark box slightly above)
  const slot = new THREE.BoxGeometry(r * 1.96, 0.1, r * 0.24);
  slot.translate(0, h + 0.02, 0);
  geos.push(slot);
  const geo = mergeGeos(geos);
  const m = new THREE.Mesh(geo, matBlued);
  m.position.set(s.pos.x, s.y, s.pos.y);
  m.rotation.y = (i * 1.37) % (Math.PI * 2);
  m.castShadow = true;
  root.add(m);
  const dir = new THREE.Vector3(s.pos.x, 0, s.pos.y).normalize();
  if (dir.lengthSq() < 0.001) dir.set(0, 1, 0);
  register(m, `screw_${i + 1}`, dir, 26);
}

/* -------------------- additional small parts ----------------------- */

// center arbor (steel shaft through the center wheel, carrying cannon pinion & hands)
{
  const g = new THREE.CylinderGeometry(0.24, 0.24, 4.4, 16);
  g.translate(0, 2.2, 0);
  const m = new THREE.Mesh(g, matSteelSatin);
  m.position.set(CENTER_POS.x, 0, CENTER_POS.y);
  m.castShadow = true;
  root.add(m);
  register(m, 'center_arbor', new THREE.Vector3(CENTER_POS.x, 0, CENTER_POS.y).normalize(), 30);
}

// small seconds arbor (fourth wheel arbor up to the seconds hand)
{
  const g = new THREE.CylinderGeometry(0.2, 0.2, 3.2, 14);
  g.translate(0, 1.6, 0);
  const m = new THREE.Mesh(g, matSteelSatin);
  m.position.set(FOURTH_POS.x, 0, FOURTH_POS.y);
  m.castShadow = true;
  root.add(m);
  register(m, 'seconds_arbor', new THREE.Vector3(FOURTH_POS.x, 0, FOURTH_POS.y).normalize(), 28);
}

/* ---------------------------- LABELS ------------------------------- */

interface LabelSpec {
  text: string;
  pos: THREE.Vector3;
  width: number;
}

const labelSpecs: LabelSpec[] = [
  { text: 'mainspring barrel', pos: new THREE.Vector3(-9.4, 5.0, -4.2), width: 7.0 },
  { text: 'center wheel', pos: new THREE.Vector3(-2.0, 6.8, 2.6), width: 6.0 },
  { text: 'third wheel', pos: new THREE.Vector3(-6.2, 6.8, -8.6), width: 5.6 },
  { text: 'fourth wheel', pos: new THREE.Vector3(10.6, 6.8, -7.6), width: 6.2 },
  { text: 'escape wheel', pos: new THREE.Vector3(12.6, 7.6, 1.6), width: 6.4 },
  { text: 'pallet fork', pos: new THREE.Vector3(11.8, 7.2, 5.6), width: 5.6 },
  { text: 'balance wheel + hairspring', pos: new THREE.Vector3(2.0, 9.6, 14.0), width: 10.5 },
  { text: 'crown wheel', pos: new THREE.Vector3(-14.0, 7.0, -1.6), width: 6.0 },
];

const labelMatCache: THREE.MeshBasicMaterial[] = [];
for (let i = 0; i < labelSpecs.length; i++) {
  const l = labelSpecs[i];
  const tex = makeLabelTexture(l.text.toUpperCase());
  const mat = new THREE.MeshBasicMaterial({
    map: tex,
    transparent: true,
    depthWrite: false,
    depthTest: false,
    toneMapped: false,
  });
  labelMatCache.push(mat);
  const h = (l.width * tex.image.height) / tex.image.width;
  const geo = new THREE.PlaneGeometry(l.width, h);
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.copy(l.pos);
  mesh.renderOrder = 999;
  mesh.name = `label_${i + 1}`;
  root.add(mesh);
}

/* ------------------------ explosion handling ----------------------- */

const explodeState = { f: 0 };
let explodeAnim: { from: number; to: number; t: number; dur: number; active: boolean } = {
  from: 0,
  to: 0,
  t: 0,
  dur: 0.7,
  active: false,
};

function applyExplode(f: number): void {
  explodeState.f = f;
  for (const p of parts) {
    const base = p.userData.basePos as THREE.Vector3 | undefined;
    const dir = p.userData.explodeDir as THREE.Vector3 | undefined;
    const dist = (p.userData.explodeDist as number) ?? 0;
    if (!base || !dir) continue;
    const d = dir.clone().normalize();
    p.position.set(
      base.x + d.x * dist * f,
      base.y + (d.y === 0 ? 0 : d.y * dist * f) + (p.parent === root ? 0 : 0),
      base.z + d.z * dist * f
    );
    // ensure vertical parts move a bit up when exploded
    if (Math.abs(d.y) < 0.001) p.position.y = base.y + dist * f * 0.22;
  }
}

/* ---------------------------- TIMING ------------------------------- */

const watchStateBase = {
  t: 0,
  paused: false,
};

let simT = 0;

function computeState(): {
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
  const t = simT;
  const k = Math.floor(5 * t + 1e-9);
  const tau = k / 5;
  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = (-k * 2 * Math.PI) / 30;
  const fourth = (2 * Math.PI * tau) / 60;
  const third = (-fourth * fourthPinionLeaves) / thirdTeeth;
  const center = (2 * Math.PI * tau) / 3600;
  const barrel = (-center * centerPinionLeaves) / barrelTeeth;
  const second = fourth;
  const minute = center;
  const hour = minute / 12;
  return { t, balance, pallet, escape, fourth, third, center, barrel, second, minute, hour };
}

function applyState(): void {
  const s = computeState();
  // train wheels + pinions
  barrelMesh.rotation.y = s.barrel;
  centerWheel.rotation.y = s.center;
  centerPinion.rotation.y = s.center;
  thirdWheel.rotation.y = s.third;
  thirdPinion.rotation.y = s.third;
  fourthWheel.rotation.y = s.fourth;
  fourthPinion.rotation.y = s.fourth;
  escapeWheel.rotation.y = s.escape;
  escapePinion.rotation.y = s.escape;
  // escapement
  forkGroup.rotation.y = s.pallet;
  balanceGroup.rotation.y = s.balance;
  updateHairspring(s.balance);
  // hands
  minuteHand.rotation.y = s.minute;
  hourHand.rotation.y = s.hour;
  secondHand.rotation.y = s.second;
  // motion works
  cannonPinion.rotation.y = s.center;
  const canonTeeth = 10;
  const minuteLeaves = 10;
  minuteWheel.rotation.y = (-s.center * canonTeeth) / 36;
  hourWheel.rotation.y = -s.minute / 12;
  void minuteLeaves;
}

function resetSim(): void {
  simT = 0;
  applyState();
}

function stepSim(dt: number): void {
  if (!isFinite(dt) || dt <= 0) return;
  simT += dt;
  applyState();
}

/* --------------------------- watch API ----------------------------- */

const watch: Watch = {
  parts,
  paused: false,
  reset: resetSim,
  step: stepSim,
  state: computeState,
  explode(f: number): void {
    const clamped = Math.max(0, Math.min(1, f));
    explodeAnim.active = false;
    applyExplode(clamped);
  },
};

(window as any).__watch = watch;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

/* ------------------------- UI (button) ----------------------------- */

const btn = document.createElement('button');
btn.textContent = 'EXPLODE  [E]';
btn.style.position = 'absolute';
btn.style.left = '16px';
btn.style.top = '16px';
btn.style.padding = '10px 18px';
btn.style.font = 'bold 14px Helvetica, Arial, sans-serif';
btn.style.letterSpacing = '1px';
btn.style.color = '#f3ead6';
btn.style.background = 'rgba(20,22,26,0.8)';
btn.style.border = '1px solid rgba(200,180,140,0.8)';
btn.style.borderRadius = '6px';
btn.style.cursor = 'pointer';
btn.style.zIndex = '10';
document.body.appendChild(btn);

function toggleExplode(): void {
  const target = explodeState.f > 0.5 ? 0 : 1;
  explodeAnim = { from: explodeState.f, to: target, t: 0, dur: 0.75, active: true };
}
btn.addEventListener('click', toggleExplode);
window.addEventListener('keydown', (e: KeyboardEvent) => {
  if (e.key === 'e' || e.key === 'E') toggleExplode();
  if (e.key === ' ') {
    // space toggles pause (not required but handy)
  }
});

/* ---------------------------- RESIZE ------------------------------- */

function onResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
}
window.addEventListener('resize', onResize);

/* ---------------------------- RENDER ------------------------------- */

const clock = new THREE.Clock();
let ready = false;

// initial state: assembled + running
simT = 0;
applyState();
applyExplode(0);

function renderFrame(): void {
  const delta = Math.min(clock.getDelta(), 1 / 30);
  if (!watch.paused) stepSim(delta);

  if (explodeAnim.active) {
    explodeAnim.t += delta;
    const u = Math.min(1, explodeAnim.t / explodeAnim.dur);
    const e = u * u * (3 - 2 * u);
    applyExplode(explodeAnim.from + (explodeAnim.to - explodeAnim.from) * e);
    if (u >= 1) explodeAnim.active = false;
  }

  controls.update();
  renderer.render(scene, camera);

  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
}

renderer.setAnimationLoop(renderFrame);
```