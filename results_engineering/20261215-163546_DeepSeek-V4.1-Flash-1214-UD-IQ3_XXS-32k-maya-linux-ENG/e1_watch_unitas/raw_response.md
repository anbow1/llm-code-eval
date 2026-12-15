```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

/* =========================================================================
   ETA / Unitas 6497-1 — hand-wound mechanical wristwatch movement
   1 unit = 1 mm, movement in the x-z plane, all axes vertical (y)
   ========================================================================= */

const MODULE = 0.1; // tooth module (mm)

/* ------------------------------ renderer ------------------------------- */

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.02;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.style.margin = '0px';
document.body.style.overflow = 'hidden';
document.body.style.background = '#05060a';
document.body.appendChild(renderer.domElement);

/* ------------------------------- scene --------------------------------- */

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x06070a);

const camera = new THREE.PerspectiveCamera(34, window.innerWidth / window.innerHeight, 1, 400);
const TARGET = new THREE.Vector3(-0.5, 1.6, -0.5);
camera.position.set(15.5, 47.0, 24.5);
camera.lookAt(TARGET);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.copy(TARGET);
controls.enableDamping = true;
controls.dampingFactor = 0.075;
controls.minDistance = 12;
controls.maxDistance = 140;
controls.maxPolarAngle = Math.PI * 0.49;

/* environment (for metallic reflections — metal must not render black) */

const pmrem = new THREE.PMREMGenerator(renderer);
pmrem.compileEquirectangularShader();
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.03);
scene.environment = envRT.texture;

/* ------------------------------ lighting ------------------------------- */

const keyLight = new THREE.DirectionalLight(0xfff6e8, 3.1);
keyLight.position.set(18, 52, 26);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.left = -26;
keyLight.shadow.camera.right = 26;
keyLight.shadow.camera.top = 26;
keyLight.shadow.camera.bottom = -26;
keyLight.shadow.camera.near = 8;
keyLight.shadow.camera.far = 130;
keyLight.shadow.bias = -0.0005;
keyLight.shadow.radius = 3;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xbcd4ff, 1.15);
fillLight.position.set(-36, 22, 16);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffd9a8, 1.9);
rimLight.position.set(-14, 14, -40);
scene.add(rimLight);

const rimSpot = new THREE.SpotLight(0x9fc4ff, 900, 140, 0.85, 0.9, 1.6);
rimSpot.position.set(24, 30, -34);
rimSpot.target.position.set(2, 1, -2);
scene.add(rimSpot);
scene.add(rimSpot.target);

scene.add(new THREE.HemisphereLight(0x8090b0, 0x0a0c10, 0.35));

/* ------------------------- procedural textures -------------------------- */

function makeCanvas(w: number, h: number): CanvasRenderingContext2D {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  const ctx = c.getContext('2d');
  if (!ctx) throw new Error('2d context unavailable');
  return ctx;
}

function canvasTexture(ctx: CanvasRenderingContext2D): THREE.CanvasTexture {
  const t = new THREE.CanvasTexture(ctx.canvas);
  t.wrapS = THREE.RepeatWrapping;
  t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/* --- perlage (overlapping circular graining) for the main plate --- */
function makePerlageTexture(repeat: number): THREE.CanvasTexture {
  const S = 256;
  const ctx = makeCanvas(S, S);
  ctx.fillStyle = '#7a6230';
  ctx.fillRect(0, 0, S, S);
  const N = 4;
  const step = S / N;
  const R = step * 0.78;
  for (let gy = -1; gy <= N; gy++) {
    for (let gx = -1; gx <= N; gx++) {
      const cx = gx * step + step * 0.5 + (gy % 2 === 0 ? 0 : step * 0.5);
      const cy = gy * step + step * 0.5;
      const g = ctx.createRadialGradient(cx - R * 0.25, cy - R * 0.25, R * 0.05, cx, cy, R);
      g.addColorStop(0.0, 'rgba(255,240,205,0.95)');
      g.addColorStop(0.35, 'rgba(214,182,110,0.75)');
      g.addColorStop(0.72, 'rgba(140,110,52,0.55)');
      g.addColorStop(1.0, 'rgba(72,55,22,0.35)');
      ctx.beginPath();
      ctx.arc(cx, cy, R, 0, Math.PI * 2);
      ctx.fillStyle = g;
      ctx.fill();
      // fine concentric grain
      ctx.lineWidth = 0.7;
      for (let k = 1; k <= 5; k++) {
        ctx.beginPath();
        ctx.arc(cx, cy, (R * k) / 6, 0, Math.PI * 2);
        ctx.strokeStyle = 'rgba(40,30,10,' + (0.05 + 0.02 * k) + ')';
        ctx.stroke();
      }
    }
  }
  const t = canvasTexture(ctx);
  t.repeat.set(repeat, repeat);
  return t;
}

/* --- côtes de Genève for the bridges --- */
function makeGenevaTexture(repeat: number): THREE.CanvasTexture {
  const S = 256;
  const ctx = makeCanvas(S, S);
  ctx.fillStyle = '#8e9196';
  ctx.fillRect(0, 0, S, S);
  const stripes = 4;
  const w = S / stripes;
  for (let i = 0; i < stripes; i++) {
    const x0 = i * w;
    const g = ctx.createLinearGradient(x0, 0, x0 + w, 0);
    g.addColorStop(0.0, '#5e636b');
    g.addColorStop(0.18, '#c9ced6');
    g.addColorStop(0.5, '#9aa0a8');
    g.addColorStop(0.82, '#dfe4ea');
    g.addColorStop(1.0, '#63686f');
    ctx.fillStyle = g;
    ctx.fillRect(x0, 0, w, S);
  }
  // fine finishing lines
  ctx.globalAlpha = 0.10;
  for (let y = 0; y < S; y += 1) {
    ctx.fillStyle = Math.random() > 0.5 ? '#ffffff' : '#000000';
    ctx.fillRect(0, y, S, 0.6);
  }
  ctx.globalAlpha = 1;
  const t = canvasTexture(ctx);
  t.repeat.set(repeat, repeat);
  return t;
}

/* --- engraved text --- */
function makeTextTexture(text: string): THREE.CanvasTexture {
  const W = 1024;
  const H = 256;
  const ctx = makeCanvas(W, H);
  ctx.clearRect(0, 0, W, H);
  ctx.font = 'bold 92px Georgia, "Times New Roman", serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = 'rgba(20,22,26,0.80)';
  ctx.fillText(text, W / 2 + 3, H / 2 + 3);
  ctx.fillStyle = 'rgba(255,255,255,0.35)';
  ctx.fillText(text, W / 2 - 2, H / 2 - 2);
  ctx.fillStyle = 'rgba(30,33,38,0.88)';
  ctx.fillText(text, W / 2, H / 2);
  const t = new THREE.CanvasTexture(ctx.canvas);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}

const perlageTexPlate = makePerlageTexture(9);
const genevaTexBridge = makeGenevaTexture(0.13);

/* ------------------------------ materials ------------------------------- */

const matSteelPolished = new THREE.MeshPhysicalMaterial({
  color: 0xcfd4da,
  metalness: 1.0,
  roughness: 0.13,
  envMapIntensity: 1.45,
});
const matSteelWheel = new THREE.MeshPhysicalMaterial({
  color: 0xc6cbd2,
  metalness: 1.0,
  roughness: 0.19,
  envMapIntensity: 1.35,
});
const matSteelSatin = new THREE.MeshPhysicalMaterial({
  color: 0xa9afb7,
  metalness: 1.0,
  roughness: 0.36,
  envMapIntensity: 1.1,
});
const matBlued = new THREE.MeshPhysicalMaterial({
  color: 0x1b2a55,
  metalness: 1.0,
  roughness: 0.21,
  envMapIntensity: 1.7,
  clearcoat: 0.4,
  clearcoatRoughness: 0.2,
});
const matGilt = new THREE.MeshPhysicalMaterial({
  color: 0xffffff,
  map: perlageTexPlate,
  metalness: 1.0,
  roughness: 0.42,
  envMapIntensity: 1.15,
});
const matPlateEdge = new THREE.MeshPhysicalMaterial({
  color: 0xd8b45e,
  metalness: 1.0,
  roughness: 0.16,
  envMapIntensity: 1.5,
});
const matBridgeTop = new THREE.MeshPhysicalMaterial({
  color: 0xffffff,
  map: genevaTexBridge,
  metalness: 1.0,
  roughness: 0.26,
  envMapIntensity: 1.35,
});
const matBridgeEdge = new THREE.MeshPhysicalMaterial({
  color: 0xdfe4ea,
  metalness: 1.0,
  roughness: 0.09,
  envMapIntensity: 1.9,
});
const matGold = new THREE.MeshPhysicalMaterial({
  color: 0xe8c15c,
  metalness: 1.0,
  roughness: 0.15,
  envMapIntensity: 1.6,
});
const matRuby = new THREE.MeshPhysicalMaterial({
  color: 0xa8001a,
  metalness: 0.0,
  roughness: 0.04,
  clearcoat: 1.0,
  clearcoatRoughness: 0.02,
  transparent: true,
  opacity: 0.78,
  ior: 1.76,
  reflectivity: 1.0,
  envMapIntensity: 2.2,
  emissive: 0x2a0004,
  emissiveIntensity: 1.0,
});
const matDark = new THREE.MeshStandardMaterial({
  color: 0x111418,
  metalness: 0.6,
  roughness: 0.55,
});

/* --------------------------- geometry helpers --------------------------- */

function gearShape(
  teeth: number,
  pitchRadius: number,
  opts: {
    hubRadius?: number;
    rimInner?: number;
    spokes?: number;
    spokeHalfWidth?: number;
    toothTip?: number;
    toothRoot?: number;
    toothTipHalf?: number;
    toothRootHalf?: number;
  } = {}
): THREE.Shape {
  const p = (Math.PI * 2) / teeth;
  const tipAdd = (opts.toothTip ?? 0.85) * MODULE;
  const rootSub = (opts.toothRoot ?? 1.15) * MODULE;
  const rTip = pitchRadius + tipAdd;
  const rRoot = Math.max(pitchRadius - rootSub, 0.05);
  const hwTip = (opts.toothTipHalf ?? 0.15) * p;
  const hwRoot = (opts.toothRootHalf ?? 0.31) * p;

  const shape = new THREE.Shape();
  let first = true;
  for (let i = 0; i < teeth; i++) {
    const a = i * p;
    const pts: Array<[number, number]> = [
      [rRoot, a - hwRoot],
      [rTip, a - hwTip],
      [rTip, a + hwTip],
      [rRoot, a + hwRoot],
      [rRoot, a + p * 0.5],
    ];
    for (const [r, ang] of pts) {
      const x = Math.cos(ang) * r;
      const y = Math.sin(ang) * r;
      if (first) {
        shape.moveTo(x, y);
        first = false;
      } else {
        shape.lineTo(x, y);
      }
    }
  }
  shape.closePath();

  // crossings (spokes)
  const spokes = opts.spokes ?? 0;
  if (spokes > 0) {
    const hubR = opts.hubRadius ?? pitchRadius * 0.22;
    const rimInner = opts.rimInner ?? rRoot - Math.max(0.12, pitchRadius * 0.09);
    const hw = opts.spokeHalfWidth ?? (Math.PI * 2) / spokes * 0.11;
    if (rimInner > hubR + 0.08) {
      const seg = (Math.PI * 2) / spokes;
      for (let i = 0; i < spokes; i++) {
        const a0 = i * seg + hw;
        const a1 = (i + 1) * seg - hw;
        if (a1 <= a0) continue;
        const hole = new THREE.Path();
        const steps = 10;
        for (let s = 0; s <= steps; s++) {
          const ang = a0 + ((a1 - a0) * s) / steps;
          const x = Math.cos(ang) * rimInner;
          const y = Math.sin(ang) * rimInner;
          if (s === 0) hole.moveTo(x, y);
          else hole.lineTo(x, y);
        }
        for (let s = steps; s >= 0; s--) {
          const ang = a0 + ((a1 - a0) * s) / steps;
          hole.lineTo(Math.cos(ang) * hubR, Math.sin(ang) * hubR);
        }
        hole.closePath();
        shape.holes.push(hole);
      }
    }
  }
  return shape;
}

function extrudeFlat(
  shape: THREE.Shape,
  height: number,
  bevel = 0,
  curveSegments = 12
): THREE.BufferGeometry {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: height,
    bevelEnabled: bevel > 0,
    bevelThickness: bevel,
    bevelSize: bevel,
    bevelSegments: 2,
    curveSegments,
    steps: 1,
  });
  geo.rotateX(-Math.PI / 2); // shape (x,y) -> (x, 0, -y), extrusion along +y
  geo.translate(0, -height / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

function circlePath(cx: number, cy: number, r: number, path?: THREE.Path): THREE.Path {
  const p = path ?? new THREE.Path();
  p.absarc(cx, cy, r, 0, Math.PI * 2, true);
  return p;
}

/* convex-hull bridge outline from a set of circles */
function bridgeShape(circles: Array<{ x: number; z: number; r: number }>, holes: Array<{ x: number; z: number; r: number }>): THREE.Shape {
  const pts: Array<{ x: number; y: number }> = [];
  const SEG = 48;
  for (const c of circles) {
    for (let i = 0; i < SEG; i++) {
      const a = (i / SEG) * Math.PI * 2;
      pts.push({ x: c.x + Math.cos(a) * c.r, y: c.z + Math.sin(a) * c.r });
    }
  }
  pts.sort((a, b) => (a.x === b.x ? a.y - b.y : a.x - b.x));
  const cross = (
    o: { x: number; y: number },
    a: { x: number; y: number },
    b: { x: number; y: number }
  ) => (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
  const lower: Array<{ x: number; y: number }> = [];
  for (const p of pts) {
    while (lower.length >= 2 && cross(lower[lower.length - 2], lower[lower.length - 1], p) <= 0) lower.pop();
    lower.push(p);
  }
  const upper: Array<{ x: number; y: number }> = [];
  for (let i = pts.length - 1; i >= 0; i--) {
    const p = pts[i];
    while (upper.length >= 2 && cross(upper[upper.length - 2], upper[upper.length - 1], p) <= 0) upper.pop();
    upper.push(p);
  }
  lower.pop();
  upper.pop();
  const hull = lower.concat(upper);
  const shape = new THREE.Shape();
  hull.forEach((p, i) => {
    if (i === 0) shape.moveTo(p.x, p.y);
    else shape.lineTo(p.x, p.y);
  });
  shape.closePath();
  for (const h of holes) {
    const hole = new THREE.Path();
    const seg = 40;
    for (let i = 0; i <= seg; i++) {
      const a = (i / seg) * Math.PI * 2;
      const x = h.x + Math.cos(a) * h.r;
      const y = h.z + Math.sin(a) * h.r;
      if (i === 0) hole.moveTo(x, y);
      else hole.lineTo(x, y);
    }
    hole.closePath();
    shape.holes.push(hole);
  }
  return shape;
}

/* --------------------------- layout constants --------------------------- */

const PLATE_TOP = 0;
const PLATE_THICK = 1.5;

// pivots in the x-z plane (mm)
const P_BARREL = new THREE.Vector2(-3.44, 2.41);
const P_CENTER = new THREE.Vector2(0, 0);
const P_THIRD = new THREE.Vector2(1.54, -4.23);
const P_FOURTH = new THREE.Vector2(5.73, -4.97);
const P_ESCAPE = new THREE.Vector2(9.10, -2.14);
const P_BALANCE = new THREE.Vector2(11.80, 3.60);
const P_PALLET = new THREE.Vector2(9.95, -0.33);
const P_CROWN_W = new THREE.Vector2(-7.76, 0.84);
const P_MINUTE = new THREE.Vector2(-0.347, -1.969); // 2.0 mm from centre, angle -100 deg

// gear data (teeth / pinion leaves)
const D = {
  barrel: { teeth: 72, pinion: 0, radius: (MODULE * 72) / 2, pinionRadius: 0 },
  center: { teeth: 80, pinion: 12, radius: (MODULE * 80) / 2, pinionRadius: (MODULE * 12) / 2 },
  third: { teeth: 75, pinion: 10, radius: (MODULE * 75) / 2, pinionRadius: (MODULE * 10) / 2 },
  fourth: { teeth: 80, pinion: 10, radius: (MODULE * 80) / 2, pinionRadius: (MODULE * 10) / 2 },
  escape: { teeth: 15, pinion: 8, radius: (MODULE * 15) / 2, pinionRadius: (MODULE * 8) / 2 },
};

/* ------------------------------- groups --------------------------------- */

const parts: THREE.Object3D[] = [];
const movement = new THREE.Group();
movement.name = 'movement';
scene.add(movement);

function register<T extends THREE.Object3D>(obj: T, name: string): T {
  obj.name = name;
  parts.push(obj);
  movement.add(obj);
  return obj;
}

/* ============================= MAIN PLATE =============================== */

{
  const geo = new THREE.CylinderGeometry(17.6, 17.6, PLATE_THICK, 128, 1, false);
  geo.translate(0, PLATE_TOP - PLATE_THICK / 2, 0);
  const topMat = matGilt.clone();
  topMat.map = perlageTexPlate;
  const plate = new THREE.Mesh(geo, [matPlateEdge, topMat, matPlateEdge]);
  plate.castShadow = true;
  plate.receiveShadow = true;
  plate.name = 'main_plate';
  parts.push(plate);
  movement.add(plate);
}

/* ============================ BARREL SYSTEM ============================= */

// toothed barrel drum (open top so the mainspring is visible)
const barrelGeo = extrudeFlat(gearShape(72, D.barrel.radius, { toothTip: 0.8, toothRoot: 1.1 }), 0.5, 0.02);
{
  // punch a big circular hole for the spring cavity
  const shape = gearShape(72, D.barrel.radius, { toothTip: 0.8, toothRoot: 1.1 });
  const cavity = new THREE.Path();
  cavity.absarc(0, 0, D.barrel.radius - 1.0, 0, Math.PI * 2, true);
  shape.holes.push(cavity);
  barrelGeo.dispose();
}
const barrelHoleShape = gearShape(72, D.barrel.radius, { toothTip: 0.8, toothRoot: 1.1 });
barrelHoleShape.holes.push(circlePath(0, 0, D.barrel.radius - 1.0));
const mainBarrel = new THREE.Mesh(
  extrudeFlat(barrelHoleShape, 0.5, 0.02),
  [matGilt.clone(), matSteelPolished]
);
mainBarrel.position.set(P_BARREL.x, 0.45, P_BARREL.y);
mainBarrel.castShadow = true;
mainBarrel.receiveShadow = true;
register(mainBarrel, 'mainspring_barrel');

// bottom disc of the barrel (child, unnamed)
{
  const discGeo = new THREE.CylinderGeometry(D.barrel.radius - 0.95, D.barrel.radius - 0.95, 0.08, 72);
  discGeo.translate(0, -0.24, 0);
  const disc = new THREE.Mesh(discGeo, matSteelSatin);
  disc.castShadow = true;
  disc.receiveShadow = true;
  mainBarrel.add(disc);
}

// mainspring — ribbon spiral
function spiralShape(rIn: number, rOut: number, turns: number, thickness: number): THREE.Shape {
  const shape = new THREE.Shape();
  const total = turns * Math.PI * 2;
  const steps = Math.max(64, Math.floor(turns * 90));
  const rOf = (a: number) => rIn + ((rOut - rIn) * (a / total));
  for (let i = 0; i <= steps; i++) {
    const a = (i / steps) * total;
    const r = rOf(a) + thickness / 2;
    const x = Math.cos(a) * r;
    const y = Math.sin(a) * r;
    if (i === 0) shape.moveTo(x, y);
    else shape.lineTo(x, y);
  }
  for (let i = steps; i >= 0; i--) {
    const a = (i / steps) * total;
    const r = Math.max(rOf(a) - thickness / 2, 0.05);
    shape.lineTo(Math.cos(a) * r, Math.sin(a) * r);
  }
  shape.closePath();
  return shape;
}

const mainspring = new THREE.Mesh(
  extrudeFlat(spiralShape(0.95, D.barrel.radius - 1.25, 4.5, 0.14), 0.42, 0.0),
  matBlued.clone()
);
(mainspring.material as THREE.MeshPhysicalMaterial).color.setHex(0x4a4438);
(mainspring.material as THREE.MeshPhysicalMaterial).metalness = 1.0;
(mainspring.material as THREE.MeshPhysicalMaterial).roughness = 0.32;
mainspring.position.set(P_BARREL.x, 0.46, P_BARREL.y);
mainspring.castShadow = true;
register(mainspring, 'mainspring');

// barrel arbor
const arbor = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 3.0, 24), matSteelPolished);
{
  const g = arbor.geometry;
  g.translate(0, 0.6, 0);
  const square = new THREE.BoxGeometry(0.9, 0.45, 0.9);
  square.translate(0, 1.75, 0);
  const hub = new THREE.CylinderGeometry(1.0, 1.0, 0.22, 24);
  hub.translate(0, 2.05, 0);
  const merged = new THREE.Group();
  const sq = new THREE.Mesh(square, matSteelPolished);
  const hb = new THREE.Mesh(hub, matSteelPolished);
  sq.castShadow = true;
  hb.castShadow = true;
  arbor.castShadow = true;
  arbor.add(sq);
  arbor.add(hb);
  merged.clear();
}
arbor.position.set(P_BARREL.x, 0.0, P_BARREL.y);
register(arbor, 'arbor');

/* ---------------------------- winding parts ----------------------------- */

const ratchetGeo = extrudeFlat(gearShape(48, 2.4, { hubRadius: 0.75, spokes: 5 }), 0.25, 0.015);
const ratchet = new THREE.Mesh(ratchetGeo, [matSteelWheel, matSteelPolished]);
ratchet.position.set(P_BARREL.x, 3.26, P_BARREL.y);
ratchet.castShadow = true;
register(ratchet, 'ratchet_wheel');

const crownWheelGeo = extrudeFlat(gearShape(44, 2.2, { hubRadius: 0.7, spokes: 5 }), 0.25, 0.015);
const crownWheel = new THREE.Mesh(crownWheelGeo, [matSteelWheel, matSteelPolished]);
crownWheel.position.set(P_CROWN_W.x, 3.26, P_CROWN_W.y);
crownWheel.castShadow = true;
register(crownWheel, 'crown_wheel');

// click + click spring
{
  const clickShape = new THREE.Shape();
  const pts: Array<[number, number]> = [
    [0, -0.22],
    [1.7, -0.16],
    [2.0, 0.0],
    [1.7, 0.16],
    [0, 0.22],
  ];
  pts.forEach(([x, y], i) => (i === 0 ? clickShape.moveTo(x, y) : clickShape.lineTo(x, y)));
  clickShape.closePath();
  clickShape.holes.push(circlePath(0, 0, 0.18));
  const click = new THREE.Mesh(extrudeFlat(clickShape, 0.18, 0.01), [matSteelPolished, matSteelPolished]);
  const cw = new THREE.Vector2(P_BARREL.x - 1.6, P_BARREL.y + 3.4);
  click.position.set(cw.x, 3.45, cw.y);
  click.rotation.y = -Math.atan2(P_BARREL.y - cw.y, P_BARREL.x - cw.x);
  click.castShadow = true;
  register(click, 'click');

  const springShape = new THREE.Shape();
  springShape.moveTo(0, -0.12);
  springShape.lineTo(2.1, -0.09);
  springShape.lineTo(2.1, 0.09);
  springShape.lineTo(0, 0.12);
  springShape.closePath();
  const clickSpring = new THREE.Mesh(extrudeFlat(springShape, 0.08, 0.0), matBlued);
  clickSpring.position.set(cw.x + 0.5, 3.62, cw.y + 0.4);
  clickSpring.rotation.y = 0.5;
  register(clickSpring, 'click_spring');
}

// stem + crown
{
  const stemGeo = new THREE.CylinderGeometry(0.45, 0.45, 7.5, 20);
  stemGeo.rotateZ(Math.PI / 2);
  const stem = new THREE.Mesh(stemGeo, matSteelPolished);
  stem.position.set(21.0, 3.26, 0.0);
  stem.castShadow = true;
  register(stem, 'stem');

  // winding pinion on the stem
  const wpShape = gearShape(12, 0.6, { toothTip: 0.8, toothRoot: 1.1 });
  const wpGeo = extrudeFlat(wpShape, 0.6, 0.01);
  const wp = new THREE.Mesh(wpGeo, matSteelPolished);
  wp.position.set(18.2, 3.26, 0.0);
  wp.rotation.x = Math.PI / 2;
  register(wp, 'winding_pinion');

  // crown (knurled)
  const crownGeo = new THREE.CylinderGeometry(2.3, 2.3, 2.4, 28, 1, false);
  crownGeo.rotateZ(Math.PI / 2);
  const crown = new THREE.Mesh(crownGeo, matSteelPolished);
  crown.position.set(25.2, 3.26, 0.0);
  crown.castShadow = true;
  const knurl = new THREE.CylinderGeometry(2.55, 2.55, 1.9, 24, 1, true);
  knurl.rotateZ(Math.PI / 2);
  const knurlMesh = new THREE.Mesh(knurl, matSteelSatin);
  crown.add(knurlMesh);
  register(crown, 'crown');

  // setting lever
  const slShape = new THREE.Shape();
  slShape.moveTo(-0.25, -0.3);
  slShape.lineTo(2.6, -0.18);
  slShape.lineTo(3.0, 0.0);
  slShape.lineTo(2.6, 0.18);
  slShape.lineTo(-0.25, 0.3);
  slShape.closePath();
  slShape.holes.push(circlePath(0, 0, 0.2));
  const sl = new THREE.Mesh(extrudeFlat(slShape, 0.2, 0.01), [matSteelPolished, matSteelPolished]);
  sl.position.set(14.2, 2.9, 1.6);
  sl.rotation.y = -0.55;
  sl.castShadow = true;
  register(sl, 'setting_lever');
}

/* ============================== GOING TRAIN ============================= */

// phases so that teeth really mesh (see derivation: tooth at line of centres)
function meshPhase(teeth: number, alphaRad: number, driven: boolean): number {
  if (!driven) return -alphaRad; // tooth of the driving wheel points at the pinion
  const p = (Math.PI * 2) / teeth;
  return Math.PI / teeth - alphaRad - Math.PI + p * 0.0;
}

const ang = (a: THREE.Vector2, b: THREE.Vector2) => Math.atan2(b.y - a.y, b.x - a.x);
const A_BARREL_CENTER = ang(P_BARREL, P_CENTER);
const A_CENTER_THIRD = ang(P_CENTER, P_THIRD);
const A_THIRD_FOURTH = ang(P_THIRD, P_FOURTH);
const A_FOURTH_ESCAPE = ang(P_FOURTH, P_ESCAPE);

// --- centre wheel + pinion ---
const centerWheelMesh = new THREE.Mesh(
  extrudeFlat(gearShape(D.center.teeth, D.center.radius, { hubRadius: 0.95, spokes: 5 }), 0.18, 0.012),
  [matSteelWheel, matSteelPolished]
);
centerWheelMesh.position.set(P_CENTER.x, 0.85, P_CENTER.y);
centerWheelMesh.rotation.y = meshPhase(D.center.teeth, A_CENTER_THIRD, false);
centerWheelMesh.castShadow = true;
register(centerWheelMesh, 'center_wheel');
centerWheelMesh.userData = { teeth: D.center.teeth, pinion: D.center.pinion, radius: D.center.radius, pinionRadius: D.center.pinionRadius };

const centerPinionMesh = new THREE.Mesh(
  extrudeFlat(gearShape(12, D.center.pinionRadius, { toothTip: 0.9, toothRoot: 1.35, toothTipHalf: 0.14, toothRootHalf: 0.3 }), 0.55, 0.01),
  matSteelPolished
);
centerPinionMesh.position.set(P_CENTER.x, 0.45, P_CENTER.y);
centerPinionMesh.rotation.y = meshPhase(12, A_BARREL_CENTER, true);
centerPinionMesh.castShadow = true;
register(centerPinionMesh, 'center_pinion');

// --- third wheel + pinion ---
const thirdWheelMesh = new THREE.Mesh(
  extrudeFlat(gearShape(D.third.teeth, D.third.radius, { hubRadius: 0.9, spokes: 5 }), 0.18, 0.012),
  [matSteelWheel, matSteelPolished]
);
thirdWheelMesh.position.set(P_THIRD.x, 1.35, P_THIRD.y);
thirdWheelMesh.rotation.y = meshPhase(D.third.teeth, A_THIRD_FOURTH, false);
thirdWheelMesh.castShadow = true;
register(thirdWheelMesh, 'third_wheel');
thirdWheelMesh.userData = { teeth: D.third.teeth, pinion: D.third.pinion, radius: D.third.radius, pinionRadius: D.third.pinionRadius };

const thirdPinionMesh = new THREE.Mesh(
  extrudeFlat(gearShape(10, D.third.pinionRadius, { toothTip: 0.9, toothRoot: 1.35, toothTipHalf: 0.14, toothRootHalf: 0.3 }), 0.4, 0.01),
  matSteelPolished
);
thirdPinionMesh.position.set(P_THIRD.x, 0.85, P_THIRD.y);
thirdPinionMesh.rotation.y = meshPhase(10, A_CENTER_THIRD, true);
thirdPinionMesh.castShadow = true;
register(thirdPinionMesh, 'third_pinion');

// --- fourth wheel + pinion ---
const fourthWheelMesh = new THREE.Mesh(
  extrudeFlat(gearShape(D.fourth.teeth, D.fourth.radius, { hubRadius: 0.9, spokes: 5 }), 0.18, 0.012),
  [matSteelWheel, matSteelPolished]
);
fourthWheelMesh.position.set(P_FOURTH.x, 1.85, P_FOURTH.y);
fourthWheelMesh.rotation.y = meshPhase(D.fourth.teeth, A_FOURTH_ESCAPE, false);
fourthWheelMesh.castShadow = true;
register(fourthWheelMesh, 'fourth_wheel');
fourthWheelMesh.userData = { teeth: D.fourth.teeth, pinion: D.fourth.pinion, radius: D.fourth.radius, pinionRadius: D.fourth.pinionRadius };

const fourthPinionMesh = new THREE.Mesh(
  extrudeFlat(gearShape(10, D.fourth.pinionRadius, { toothTip: 0.9, toothRoot: 1.35, toothTipHalf: 0.14, toothRootHalf: 0.3 }), 0.4, 0.01),
  matSteelPolished
);
fourthPinionMesh.position.set(P_FOURTH.x, 1.35, P_FOURTH.y);
fourthPinionMesh.rotation.y = meshPhase(10, A_THIRD_FOURTH, true);
fourthPinionMesh.castShadow = true;
register(fourthPinionMesh, 'fourth_pinion');

// --- escape wheel + pinion ---
const escapeWheelMesh = new THREE.Mesh(
  extrudeFlat(
    gearShape(D.escape.teeth, D.escape.radius, {
      hubRadius: 0.16,
      spokes: 4,
      toothTip: 1.05,
      toothRoot: 0.9,
      toothTipHalf: 0.07,
      toothRootHalf: 0.3,
    }),
    0.15,
    0.008
  ),
  [matSteelWheel, matSteelPolished]
);
escapeWheelMesh.position.set(P_ESCAPE.x, 2.35, P_ESCAPE.y);
escapeWheelMesh.rotation.y = meshPhase(D.escape.teeth, A_FOURTH_ESCAPE, true) * 0 + 0.4;
escapeWheelMesh.castShadow = true;
register(escapeWheelMesh, 'escape_wheel');
escapeWheelMesh.userData = { teeth: D.escape.teeth, pinion: D.escape.pinion, radius: D.escape.radius, pinionRadius: D.escape.pinionRadius };

const escapePinionMesh = new THREE.Mesh(
  extrudeFlat(gearShape(8, D.escape.pinionRadius, { toothTip: 0.9, toothRoot: 1.35, toothTipHalf: 0.14, toothRootHalf: 0.3 }), 0.4, 0.01),
  matSteelPolished
);
escapePinionMesh.position.set(P_ESCAPE.x, 1.85, P_ESCAPE.y);
escapePinionMesh.rotation.y = meshPhase(8, A_FOURTH_ESCAPE, true);
escapePinionMesh.castShadow = true;
register(escapePinionMesh, 'escape_pinion');

// arbors (steel shafts) for the train
function makeArbor(name: string, x: number, z: number, yBottom: number, yTop: number, r = 0.28): THREE.Mesh {
  const h = yTop - yBottom;
  const g = new THREE.CylinderGeometry(r, r, h, 16);
  const m = new THREE.Mesh(g, matSteelPolished);
  m.position.set(x, yBottom + h / 2, z);
  m.castShadow = true;
  register(m, name);
  return m;
}
makeArbor('center_arbor', P_CENTER.x, P_CENTER.y, 0.0, 4.4, 0.32);
makeArbor('third_arbor', P_THIRD.x, P_THIRD.y, 0.05, 2.9, 0.24);
makeArbor('fourth_arbor', P_FOURTH.x, P_FOURTH.y, 0.05, 2.9, 0.24);
makeArbor('escape_arbor', P_ESCAPE.x, P_ESCAPE.y, 0.05, 2.75, 0.2);

/* ============================== ESCAPEMENT ============================== */

// fork axis: from pallet pivot towards the balance
const forkDir = new THREE.Vector2(P_BALANCE.x - P_PALLET.x, P_BALANCE.y - P_PALLET.y);
const forkAxisAngle = Math.atan2(forkDir.y, forkDir.x);
const forkBaseRot = -forkAxisAngle;

const forkShape = new THREE.Shape();
{
  const p: Array<[number, number]> = [
    [-1.46, -0.5],
    [-1.32, -0.5],
    [-1.05, -0.2],
    [-0.45, -0.3],
    [-0.42, -0.42],
    [0.3, -0.42],
    [0.42, -0.24],
    [2.45, -0.2],
    [2.45, -0.42],
    [2.82, -0.42],
    [2.86, -0.12],
    [2.98, 0.0],
    [2.86, 0.12],
    [2.82, 0.42],
    [2.45, 0.42],
    [2.45, 0.2],
    [0.42, 0.24],
    [0.3, 0.42],
    [-0.42, 0.42],
    [-0.45, 0.3],
    [-1.05, 0.2],
    [-1.32, 0.5],
    [-1.46, 0.5],
    [-1.46, -0.5],
  ];
  p.forEach(([x, y], i) => (i === 0 ? forkShape.moveTo(x, y) : forkShape.lineTo(x, y)));
  forkShape.closePath();
  forkShape.holes.push(circlePath(0, 0, 0.26));
}
const palletFork = new THREE.Mesh(extrudeFlat(forkShape, 0.18, 0.008), [matSteelPolished, matSteelPolished]);
palletFork.position.set(P_PALLET.x, 2.35, P_PALLET.y);
palletFork.rotation.y = forkBaseRot;
palletFork.castShadow = true;
{
  // pallet stones at the end of the T bar (red rubies)
  const stoneGeo = new THREE.BoxGeometry(0.22, 0.2, 0.16);
  for (const s of [-1, 1]) {
    const stone = new THREE.Mesh(stoneGeo, matRuby);
    stone.position.set(-1.34, 0.0, s * 0.44);
    stone.rotation.y = s * 0.5;
    palletFork.add(stone);
  }
}
register(palletFork, 'pallet_fork');

// impulse jewel on the balance roller (child of balance)
const palletBridgeShape = bridgeShape(
  [
    { x: P_PALLET.x, z: P_PALLET.y, r: 0.85 },
    { x: (P_PALLET.x + P_ESCAPE.x) / 2 + 0.4, z: (P_PALLET.y + P_ESCAPE.y) / 2 + 0.9, r: 0.7 },
  ],
  [{ x: P_PALLET.x, z: P_PALLET.y, r: 0.32 }]
);
const palletBridge = new THREE.Mesh(
  extrudeFlat(palletBridgeShape, 0.4, 0.05, 24),
  [matBridgeEdge, matBridgeEdge]
);
palletBridge.position.set(0, 2.72, 0);
palletBridge.castShadow = true;
palletBridge.receiveShadow = true;
register(palletBridge, 'pallet_bridge');

/* =============================== BALANCE ================================ */

const balanceWheel = new THREE.Mesh(new THREE.TorusGeometry(4.1, 0.32, 14, 96), matSteelPolished);
balanceWheel.rotation.x = Math.PI / 2;
balanceWheel.position.set(P_BALANCE.x, 2.75, P_BALANCE.y);
balanceWheel.castShadow = true;
{
  // hub + spokes + timing screws (children)
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.55, 20), matSteelPolished);
  balanceWheel.add(hub);
  for (let i = 0; i < 3; i++) {
    const a = (i / 3) * Math.PI * 2 + 0.4;
    const sp = new THREE.Mesh(new THREE.BoxGeometry(3.9, 0.22, 0.4), matSteelSatin);
    sp.position.set(Math.cos(a) * 2.2, 0, Math.sin(a) * 2.2);
    sp.rotation.y = -a;
    sp.castShadow = true;
    balanceWheel.add(sp);
  }
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    const sc = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.55, 12), matGold);
    sc.position.set(Math.cos(a) * 4.25, 0, Math.sin(a) * 4.25);
    sc.rotation.z = Math.PI / 2;
    sc.rotation.y = -a;
    balanceWheel.add(sc);
  }
  // roller + impulse jewel
  const roller = new THREE.Mesh(new THREE.CylinderGeometry(1.05, 1.05, 0.22, 28), matSteelPolished);
  roller.position.y = -0.25;
  balanceWheel.add(roller);
  const impulse = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.34, 0.22), matRuby);
  const iAng = Math.atan2(P_PALLET.y - P_BALANCE.y, P_PALLET.x - P_BALANCE.x);
  impulse.position.set(Math.cos(-iAng) * 0.85, -0.25, Math.sin(-iAng) * 0.85);
  balanceWheel.add(impulse);
  // hairspring collet
  const collet = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.3, 16), matSteelPolished);
  collet.position.y = 0.35;
  balanceWheel.add(collet);
}
register(balanceWheel, 'balance_wheel');

// balance staff
const balanceStaff = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, 3.5, 16), matSteelPolished);
balanceStaff.position.set(P_BALANCE.x, 1.75, P_BALANCE.y);
balanceStaff.castShadow = true;
register(balanceStaff, 'balance_staff');

// hairspring — blued flat spiral
const hairspring = new THREE.Mesh(
  extrudeFlat(spiralShape(0.35, 1.95, 6.0, 0.055), 0.1, 0.0),
  matBlued
);
hairspring.position.set(P_BALANCE.x, 3.1, P_BALANCE.y);
hairspring.castShadow = true;
register(hairspring, 'hairspring');

// stud holding the outer end of the hairspring
const studAngle = forkAxisAngle + 1.15;
const stud = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.5, 0.45), matSteelPolished);
stud.position.set(
  P_BALANCE.x + Math.cos(studAngle) * 1.95,
  3.1,
  P_BALANCE.y + Math.sin(studAngle) * 1.95
);
stud.rotation.y = -studAngle;
stud.castShadow = true;
register(stud, 'stud');

/* ================================ BRIDGES =============================== */

// train bridge (covers centre / third / fourth pivots + a small boss at the escape)
const trainBridgeShape = bridgeShape(
  [
    { x: P_CENTER.x, z: P_CENTER.y, r: 1.85 },
    { x: P_THIRD.x, z: P_THIRD.y, r: 2.35 },
    { x: P_FOURTH.x, z: P_FOURTH.y, r: 2.45 },
    { x: P_ESCAPE.x, z: P_ESCAPE.y, r: 0.62 },
    { x: P_PALLET.x, z: P_PALLET.y, r: 0.75 },
    { x: -1.35, z: 1.1, r: 1.25 },
  ],
  [
    { x: P_CENTER.x, z: P_CENTER.y, r: 0.55 },
    { x: P_THIRD.x, z: P_THIRD.y, r: 0.55 },
    { x: P_FOURTH.x, z: P_FOURTH.y, r: 0.55 },
    { x: P_ESCAPE.x, z: P_ESCAPE.y, r: 0.3 },
    { x: P_PALLET.x, z: P_PALLET.y, r: 0.32 },
  ]
);
const trainBridge = new THREE.Mesh(
  extrudeFlat(trainBridgeShape, 0.5, 0.07, 24),
  [matBridgeTop, matBridgeEdge]
);
trainBridge.position.set(0, 2.7, 0);
trainBridge.castShadow = true;
trainBridge.receiveShadow = true;
register(trainBridge, 'train_bridge');

// barrel bridge (partial — keeps barrel & mainspring visible)
const barrelBridgeShape = bridgeShape(
  [
    { x: P_BARREL.x, z: P_BARREL.y, r: 2.0 },
    { x: P_CROWN_W.x, z: P_CROWN_W.y, r: 1.95 },
    { x: -9.8, z: 7.2, r: 3.4 },
    { x: -12.0, z: 2.0, r: 1.6 },
  ],
  [
    { x: P_BARREL.x, z: P_BARREL.y, r: 0.6 },
    { x: P_CROWN_W.x, z: P_CROWN_W.y, r: 0.5 },
  ]
);
const barrelBridge = new THREE.Mesh(
  extrudeFlat(barrelBridgeShape, 0.5, 0.07, 24),
  [matBridgeTop, matBridgeEdge]
);
barrelBridge.position.set(0, 2.7, 0);
barrelBridge.castShadow = true;
barrelBridge.receiveShadow = true;
register(barrelBridge, 'barrel_bridge');
{
  // engraved text on the barrel bridge
  const tex = makeTextTexture('UNITAS 6497  17 JEWELS  SWISS MADE');
  const mat = new THREE.MeshStandardMaterial({
    map: tex,
    transparent: true,
    metalness: 0.6,
    roughness: 0.45,
    depthWrite: false,
  });
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(7.4, 1.85), mat);
  plane.rotation.x = -Math.PI / 2;
  plane.position.set(-8.9, 2.98, 6.4);
  barrelBridge.add(plane);
}

// balance cock
const balanceCockShape = bridgeShape(
  [
    { x: P_BALANCE.x, z: P_BALANCE.y, r: 2.25 },
    { x: 13.6, z: 7.4, r: 1.7 },
  ],
  [{ x: P_BALANCE.x, z: P_BALANCE.y, r: 0.42 }]
);
const balanceCock = new THREE.Mesh(
  extrudeFlat(balanceCockShape, 0.55, 0.08, 24),
  [matBridgeTop, matBridgeEdge]
);
balanceCock.position.set(0, 3.55, 0);
balanceCock.castShadow = true;
balanceCock.receiveShadow = true;
register(balanceCock, 'balance_cock');

/* ============================ MOTION WORKS ============================== */

// cannon pinion on the centre arbor
const cannonShape = gearShape(10, 0.5, { toothTip: 0.85, toothRoot: 1.35 });
const cannonPinion = new THREE.Mesh(
  extrudeFlat(cannonShape, 0.4, 0.01),
  matSteelPolished
);
cannonPinion.position.set(P_CENTER.x, 3.62, P_CENTER.y);
cannonPinion.castShadow = true;
register(cannonPinion, 'cannon_pinion');

// minute wheel (30 t) + minute pinion (8 leaves) on a secondary arbor
const minuteWheel = new THREE.Mesh(
  extrudeFlat(gearShape(30, 1.5, { hubRadius: 0.4, spokes: 4, toothTip: 0.85, toothRoot: 1.15 }), 0.16, 0.01),
  [matSteelWheel, matSteelPolished]
);
minuteWheel.position.set(P_MINUTE.x, 3.62, P_MINUTE.y);
minuteWheel.castShadow = true;
register(minuteWheel, 'minute_wheel');

const minutePinion = new THREE.Mesh(
  extrudeFlat(gearShape(8, 0.4, { toothTip: 0.85, toothRoot: 1.35 }), 0.34, 0.008),
  matSteelPolished
);
minutePinion.position.set(P_MINUTE.x, 4.02, P_MINUTE.y);
minutePinion.castShadow = true;
register(minutePinion, 'minute_pinion');

const minuteArbor = makeArbor('minute_arbor', P_MINUTE.x, P_MINUTE.y, 3.3, 4.5, 0.18);

// hour wheel (32 t) coaxial with the centre
const hourWheel = new THREE.Mesh(
  extrudeFlat(gearShape(32, 1.6, { hubRadius: 0.55, spokes: 4, toothTip: 0.85, toothRoot: 1.15 }), 0.16, 0.01),
  [matSteelWheel, matSteelPolished]
);
hourWheel.position.set(P_CENTER.x, 4.02, P_CENTER.y);
hourWheel.castShadow = true;
register(hourWheel, 'hour_wheel');

/* ================================= HANDS ================================ */

function handShape(len: number, w: number, tail: number): THREE.Shape {
  const s = new THREE.Shape();
  s.moveTo(-tail, -w * 0.85);
  s.lineTo(len * 0.28, -w);
  s.lineTo(len, 0);
  s.lineTo(len * 0.28, w);
  s.lineTo(-tail, w * 0.85);
  s.closePath();
  return s;
}

const hourHand = new THREE.Mesh(
  extrudeFlat(handShape(7.5, 0.45, 1.4), 0.12, 0.0),
  matSteelPolished
);
hourHand.position.set(P_CENTER.x, 4.62, P_CENTER.y);
hourHand.castShadow = true;
register(hourHand, 'hour_hand');

const minuteHand = new THREE.Mesh(
  extrudeFlat(handShape(11.5, 0.34, 1.6), 0.12, 0.0),
  matSteelPolished
);
minuteHand.position.set(P_CENTER.x, 4.78, P_CENTER.y);
minuteHand.castShadow = true;
register(minuteHand, 'minute_hand');

const secondHand = new THREE.Mesh(
  extrudeFlat(handShape(6.0, 0.16, 1.6), 0.1, 0.0),
  matBlued
);
secondHand.position.set(P_FOURTH.x, 4.4, P_FOURTH.y);
secondHand.castShadow = true;
register(secondHand, 'second_hand');

// second hand post
makeArbor('second_hand_post', P_FOURTH.x, P_FOURTH.y, 1.9, 4.4, 0.16);

/* ================================= JEWELS =============================== */

const jewelDefs: Array<{ x: number; z: number; y: number; r: number; chaton: boolean }> = [
  { x: P_BARREL.x, z: P_BARREL.y, y: 2.96, r: 0.62, chaton: true },
  { x: P_BARREL.x, z: P_BARREL.y, y: 0.02, r: 0.62, chaton: true },
  { x: P_CENTER.x, z: P_CENTER.y, y: 2.96, r: 0.5, chaton: true },
  { x: P_CENTER.x, z: P_CENTER.y, y: 0.02, r: 0.5, chaton: true },
  { x: P_THIRD.x, z: P_THIRD.y, y: 2.96, r: 0.5, chaton: true },
  { x: P_THIRD.x, z: P_THIRD.y, y: 0.02, r: 0.5, chaton: true },
  { x: P_FOURTH.x, z: P_FOURTH.y, y: 2.96, r: 0.5, chaton: true },
  { x: P_FOURTH.x, z: P_FOURTH.y, y: 0.02, r: 0.5, chaton: true },
  { x: P_ESCAPE.x, z: P_ESCAPE.y, y: 2.96, r: 0.32, chaton: true },
  { x: P_ESCAPE.x, z: P_ESCAPE.y, y: 0.02, r: 0.32, chaton: true },
  { x: P_PALLET.x, z: P_PALLET.y, y: 2.93, r: 0.3, chaton: true },
  { x: P_PALLET.x, z: P_PALLET.y, y: 0.02, r: 0.3, chaton: true },
  { x: P_BALANCE.x, z: P_BALANCE.y, y: 3.84, r: 0.42, chaton: false },
  { x: P_BALANCE.x, z: P_BALANCE.y, y: 0.02, r: 0.42, chaton: true },
  { x: P_MINUTE.x, z: P_MINUTE.y, y: 4.2, r: 0.28, chaton: false },
  { x: P_MINUTE.x, z: P_MINUTE.y, y: 2.96, r: 0.28, chaton: true },
  { x: P_CROWN_W.x, z: P_CROWN_W.y, y: 2.96, r: 0.45, chaton: true },
];

jewelDefs.forEach((d, i) => {
  const jewel = new THREE.Mesh(
    new THREE.CylinderGeometry(d.r, d.r, 0.16, 24),
    matRuby
  );
  jewel.position.set(d.x, d.y, d.z);
  register(jewel, 'jewel_' + (i + 1));
  if (d.chaton) {
    const chaton = new THREE.Mesh(
      new THREE.CylinderGeometry(d.r + 0.28, d.r + 0.34, 0.14, 28),
      matGold
    );
    chaton.position.set(d.x, d.y - 0.02, d.z);
    chaton.castShadow = true;
    register(chaton, 'chaton_' + (i + 1));
  }
});

/* ================================ SCREWS ================================ */

function makeScrew(name: string, x: number, y: number, z: number, r = 0.55): void {
  const head = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 0.94, 0.22, 24), matBlued);
  head.position.set(x, y, z);
  head.castShadow = true;
  const slot = new THREE.Mesh(new THREE.BoxGeometry(r * 2.05, 0.1, r * 0.22), matDark);
  slot.position.y = 0.03;
  head.add(slot);
  register(head, name);
}

makeScrew('screw_1', P_BARREL.x, 3.44, P_BARREL.y, 0.6);
makeScrew('screw_2', P_CROWN_W.x, 3.44, P_CROWN_W.y, 0.6);
makeScrew('screw_3', -9.8, 2.98, 7.2, 0.62);
makeScrew('screw_4', -12.0, 2.98, 2.0, 0.62);
makeScrew('screw_5', -1.35, 2.98, 1.1, 0.55);
makeScrew('screw_6', 1.54, 2.98, -4.23, 0.5);
makeScrew('screw_7', 5.73, 2.98, -4.97, 0.5);
makeScrew('screw_8', 13.6, 3.86, 7.4, 0.6);
makeScrew('screw_9', P_BALANCE.x, 3.86, P_BALANCE.y, 0.42);
makeScrew('screw_10', (P_PALLET.x + P_ESCAPE.x) / 2 + 0.4, 2.98, (P_PALLET.y + P_ESCAPE.y) / 2 + 0.9, 0.45);

/* ============================== SIMULATION ============================== */

const V_ANG = (2 * Math.PI) / 60;

function computeState(t: number) {
  const k = Math.floor(5 * t + 1e-9);
  const tau = k / 5;
  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = (-k * 2 * Math.PI) / 30;
  const fourth = (2 * Math.PI * tau) / 60;
  const third = (-fourth * D.fourth.pinion) / D.third.teeth;
  const center = (2 * Math.PI * tau) / 3600;
  const barrel = (-center * D.center.pinion) / D.barrel.teeth;
  const second = fourth;
  const minute = center;
  const hour = minute / 12;
  return { t, balance, pallet, escape, fourth, third, center, barrel, second, minute, hour };
}

let simTime = 0;
let paused = false;

interface WatchAPI {
  parts: THREE.Object3D[];
  reset(): void;
  step(dt: number): void;
  state(): ReturnType<typeof computeState>;
  paused: boolean;
  explode(f: number): void;
  explodeAmount: number;
  setExploded(e: boolean): void;
  toggleExplode(): void;
}

/* ------------------------------- explode -------------------------------- */

interface ExplodeInfo {
  obj: THREE.Object3D;
  base: THREE.Vector3;
  offset: THREE.Vector3;
}

const explodeInfos: ExplodeInfo[] = [];
let explodeAmount = 0;

function buildExplode(): void {
  explodeInfos.length = 0;
  for (const p of parts) {
    const base = p.position.clone();
    const radial = new THREE.Vector3(base.x, 0, base.z);
    const len = radial.length();
    if (len < 1e-4) radial.set(0.36, 0, 0.93);
    else radial.multiplyScalar(1 / len);
    const y = Math.max(base.y, 0);
    const offset = radial.multiplyScalar(11.0).add(new THREE.Vector3(0, 4.0 + y * 7.0, 0));
    explodeInfos.push({ obj: p, base, offset });
  }
}

function applyExplode(f: number): void {
  explodeAmount = Math.max(0, Math.min(1, f));
  for (const info of explodeInfos) {
    info.obj.position.copy(info.base).addScaledVector(info.offset, explodeAmount);
  }
}

buildExplode();

/* ------------------------------- labels --------------------------------- */

interface LabelInfo {
  el: HTMLDivElement;
  pos: THREE.Vector3;
  part: string;
}

const labelData: Array<{ text: string; part: string; y: number }> = [
  { text: 'mainspring barrel', part: 'mainspring_barrel', y: 1.2 },
  { text: 'mainspring', part: 'mainspring', y: 1.2 },
  { text: 'centre wheel (1 rev/h)', part: 'center_wheel', y: 1.4 },
  { text: 'third wheel', part: 'third_wheel', y: 1.8 },
  { text: 'fourth wheel (1 rev/min)', part: 'fourth_wheel', y: 2.3 },
  { text: 'escape wheel (15 t)', part: 'escape_wheel', y: 2.8 },
  { text: 'pallet fork', part: 'pallet_fork', y: 2.8 },
  { text: 'balance wheel (2.5 Hz)', part: 'balance_wheel', y: 3.2 },
  { text: 'hairspring', part: 'hairspring', y: 3.5 },
  { text: 'balance cock', part: 'balance_cock', y: 4.1 },
  { text: 'ratchet wheel', part: 'ratchet_wheel', y: 3.8 },
  { text: 'crown wheel', part: 'crown_wheel', y: 3.8 },
  { text: 'click', part: 'click', y: 4.0 },
  { text: 'cannon pinion', part: 'cannon_pinion', y: 4.1 },
  { text: 'minute wheel', part: 'minute_wheel', y: 4.1 },
  { text: 'hour wheel', part: 'hour_wheel', y: 4.5 },
  { text: 'crown', part: 'crown', y: 4.0 },
  { text: 'stem', part: 'stem', y: 4.0 },
  { text: 'setting lever', part: 'setting_lever', y: 3.4 },
  { text: 'main plate (perlage)', part: 'main_plate', y: -0.9 },
  { text: 'train bridge', part: 'train_bridge', y: 3.2 },
  { text: 'barrel bridge', part: 'barrel_bridge', y: 3.2 },
  { text: 'jewel + chaton', part: 'jewel_3', y: 3.4 },
];

const labels: LabelInfo[] = [];
const labelLayer = document.createElement('div');
labelLayer.style.position = 'fixed';
labelLayer.style.left = '0px';
labelLayer.style.top = '0px';
labelLayer.style.width = '100%';
labelLayer.style.height = '100%';
labelLayer.style.pointerEvents = 'none';
labelLayer.style.fontFamily = 'ui-monospace, Menlo, Consolas, monospace';
labelLayer.style.zIndex = '10';
document.body.appendChild(labelLayer);

for (const ld of labelData) {
  const part = parts.find((p) => p.name === ld.part);
  if (!part) continue;
  const el = document.createElement('div');
  el.textContent = ld.text;
  el.style.position = 'absolute';
  el.style.transform = 'translate(-50%,-50%)';
  el.style.padding = '2px 6px';
  el.style.fontSize = '11px';
  el.style.letterSpacing = '0.02em';
  el.style.color = 'rgba(228,236,248,0.92)';
  el.style.background = 'rgba(10,14,22,0.55)';
  el.style.border = '1px solid rgba(150,180,220,0.25)';
  el.style.borderRadius = '3px';
  el.style.whiteSpace = 'nowrap';
  el.style.textShadow = '0 1px 2px rgba(0,0,0,0.8)';
  labelLayer.appendChild(el);
  const pos = new THREE.Vector3();
  part.getWorldPosition(pos);
  pos.y = ld.y;
  labels.push({ el, pos, part: ld.part });
}

const projVec = new THREE.Vector3();
function updateLabels(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  for (const l of labels) {
    const part = parts.find((p) => p.name === l.part);
    if (part) {
      part.getWorldPosition(projVec);
      projVec.y += l.pos.y - part.position.y > 0 ? 0 : 0;
      projVec.set(projVec.x, l.pos.y + part.position.y * 0.4, projVec.z);
    }
    projVec.project(camera);
    const visible = projVec.z < 1;
    if (!visible) {
      l.el.style.display = 'none';
      continue;
    }
    l.el.style.display = 'block';
    const sx = (projVec.x * 0.5 + 0.5) * w;
    const sy = (-projVec.y * 0.5 + 0.5) * h;
    l.el.style.left = sx.toFixed(1) + 'px';
    l.el.style.top = sy.toFixed(1) + 'px';
  }
}

/* ---------------------------- UI (button) ------------------------------- */

const btn = document.createElement('button');
btn.textContent = 'EXPLODE (E)';
btn.style.position = 'fixed';
btn.style.left = '18px';
btn.style.bottom = '18px';
btn.style.zIndex = '20';
btn.style.padding = '9px 16px';
btn.style.fontFamily = 'ui-monospace, Menlo, Consolas, monospace';
btn.style.fontSize = '12px';
btn.style.letterSpacing = '0.08em';
btn.style.color = '#dfe7f5';
btn.style.background = 'rgba(18,24,36,0.8)';
btn.style.border = '1px solid rgba(140,175,225,0.35)';
btn.style.borderRadius = '4px';
btn.style.cursor = 'pointer';
document.body.appendChild(btn);

let explodeTarget = 0;
let animateExplode = false;
let explodeStart = 0;
let explodeFrom = 0;

function setExplodedTarget(v: number): void {
  explodeTarget = v;
  animateExplode = true;
  explodeFrom = explodeAmount;
  explodeStart = performance.now();
}
btn.addEventListener('click', () => setExplodedTarget(explodeTarget > 0.5 ? 0 : 1));

/* ---------------------------- render loop ------------------------------- */

function updateObjects(t: number): void {
  const s = computeState(t);

  mainBarrel.rotation.y = s.barrel;
  mainspring.rotation.y = s.barrel;
  arbor.rotation.y = s.barrel;
  ratchet.rotation.y = s.barrel;
  crownWheel.rotation.y = -(s.barrel * 48) / 44;

  centerWheelMesh.rotation.y = s.center + meshPhase(D.center.teeth, A_CENTER_THIRD, false);
  centerPinionMesh.rotation.y = s.center + meshPhase(12, A_BARREL_CENTER, true);
  thirdWheelMesh.rotation.y = s.third + meshPhase(D.third.teeth, A_THIRD_FOURTH, false);
  thirdPinionMesh.rotation.y = s.third + meshPhase(10, A_CENTER_THIRD, true);
  fourthWheelMesh.rotation.y = s.fourth + meshPhase(D.fourth.teeth, A_FOURTH_ESCAPE, false);
  fourthPinionMesh.rotation.y = s.fourth + meshPhase(10, A_THIRD_FOURTH, true);
  escapeWheelMesh.rotation.y = s.escape + 0.4;
  escapePinionMesh.rotation.y = s.escape + meshPhase(8, A_FOURTH_ESCAPE, true);

  palletFork.rotation.y = forkBaseRot + s.pallet;
  balanceWheel.rotation.y = s.balance;
  balanceStaff.rotation.y = s.balance;

  // hairspring breathes and follows half the balance rotation
  const breathe = 1 + 0.045 * (s.balance / (1.2 * Math.PI));
  hairspring.scale.set(breathe, 1, breathe);
  hairspring.rotation.y = s.balance * 0.5;

  // motion works
  hourWheel.rotation.y = s.hour + 0.3;
  cannonPinion.rotation.y = s.minute + 0.2;
  minuteWheel.rotation.y = -s.minute / 3 + 0.15;
  minutePinion.rotation.y = -s.minute / 3 + 0.15;
  minuteArbor.rotation.y = -s.minute / 3;

  // hands
  hourHand.rotation.y = s.hour;
  minuteHand.rotation.y = s.minute;
  secondHand.rotation.y = s.second;
}

let firstFrameDone = false;
let lastTime = performance.now();

function frame(): void {
  const now = performance.now();
  let delta = (now - lastTime) / 1000;
  lastTime = now;
  if (!Number.isFinite(delta) || delta < 0) delta = 0;

  if (!paused) {
    simTime += Math.min(delta, 1 / 30);
  }

  if (animateExplode) {
    const dur = 700;
    const p = Math.min(1, (now - explodeStart) / dur);
    const e = p * p * (3 - 2 * p);
    applyExplode(explodeFrom + (explodeTarget - explodeFrom) * e);
    if (p >= 1) {
      animateExplode = false;
      applyExplode(explodeTarget);
    }
  }

  updateObjects(simTime);
  controls.update();
  updateLabels();
  renderer.render(scene, camera);

  if (!firstFrameDone) {
    firstFrameDone = true;
    (window as any).__ready = true;
  }
}

renderer.setAnimationLoop(frame);

/* ------------------------------ resize ---------------------------------- */

function onResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
}
window.addEventListener('resize', onResize);

/* ------------------------------- keyboard ------------------------------- */

window.addEventListener('keydown', (e: KeyboardEvent) => {
  if (e.key === 'e' || e.key === 'E') setExplodedTarget(explodeTarget > 0.5 ? 0 : 1);
  if (e.key === ' ') paused = !paused;
});

/* ------------------------------ public API ------------------------------ */

const watch: WatchAPI = {
  parts,
  reset(): void {
    simTime = 0;
    updateObjects(0);
  },
  step(dt: number): void {
    if (!Number.isFinite(dt)) return;
    simTime += dt;
    updateObjects(simTime);
  },
  state(): ReturnType<typeof computeState> {
    return computeState(simTime);
  },
  get paused(): boolean {
    return paused;
  },
  set paused(v: boolean) {
    paused = v;
  },
  explode(f: number): void {
    animateExplode = false;
    applyExplode(f);
  },
  get explodeAmount(): number {
    return explodeAmount;
  },
  setExploded(e: boolean): void {
    this.explode(e ? 1 : 0);
  },
  toggleExplode(): void {
    setExplodedTarget(explodeTarget > 0.5 ? 0 : 1);
  },
};

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__watch = watch;
```