```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';

/* ------------------------------------------------------------------------------------------
   ETA / Unitas 6497-1  —  simplified but mechanically faithful, procedural materials only.
   1 unit = 1 mm.
------------------------------------------------------------------------------------------ */

const MODULE = 0.1; // mm tooth module

/* ---------------------------------- renderer / scene ---------------------------------- */

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x07080b);

const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.5, 400);
const viewTarget = new THREE.Vector3(2.2, 2.6, 0.6);
camera.position.set(3.0, 27.0, 21.5);
camera.lookAt(viewTarget);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.copy(viewTarget);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 8;
controls.maxDistance = 120;
controls.maxPolarAngle = Math.PI * 0.49;
controls.update();

/* ---------------------------------- environment ---------------------------------- */

const pmrem = new THREE.PMREMGenerator(renderer);
pmrem.compileEquirectangularShader();
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
scene.environment = envRT.texture;
pmrem.dispose();

/* ---------------------------------- lighting ---------------------------------- */

const key = new THREE.DirectionalLight(0xfff1de, 2.4);
key.position.set(14, 26, 16);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.near = 4;
key.shadow.camera.far = 90;
key.shadow.camera.left = -24;
key.shadow.camera.right = 24;
key.shadow.camera.top = 24;
key.shadow.camera.bottom = -24;
key.shadow.bias = -0.0008;
key.shadow.normalBias = 0.02;
scene.add(key);

const fill = new THREE.DirectionalLight(0xbcd2ff, 0.75);
fill.position.set(-22, 14, -14);
scene.add(fill);

const rim = new THREE.DirectionalLight(0xffffff, 1.6);
rim.position.set(-8, 9, 26);
scene.add(rim);

const softTop = new THREE.DirectionalLight(0xfff8f0, 0.55);
softTop.position.set(-2, 30, -2);
scene.add(softTop);

scene.add(new THREE.HemisphereLight(0x9fb6d8, 0x1a1410, 0.35));

/* ---------------------------------- procedural textures ---------------------------------- */

function canvasTexture(draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void,
                       size = 512): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = size;
  c.height = size;
  const ctx = c.getContext('2d');
  if (ctx) draw(ctx, size, size);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = THREE.RepeatWrapping;
  t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8;
  return t;
}

/* Côtes de Genève: soft alternating bright/dark arcs */
const genevaTex = canvasTexture((ctx, w, h) => {
  ctx.fillStyle = '#b9a46a';
  ctx.fillRect(0, 0, w, h);
  const stripes = 26;
  for (let i = 0; i < stripes; i++) {
    const y0 = (i / stripes) * h;
    const grad = ctx.createLinearGradient(0, y0, 0, y0 + h / stripes);
    grad.addColorStop(0.0, 'rgba(255,246,214,0.55)');
    grad.addColorStop(0.35, 'rgba(214,190,120,0.15)');
    grad.addColorStop(0.75, 'rgba(84,66,30,0.30)');
    grad.addColorStop(1.0, 'rgba(255,250,230,0.35)');
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.moveTo(-20, y0);
    ctx.bezierCurveTo(w * 0.28, y0 + 6, w * 0.62, y0 - 6, w + 20, y0 + 3);
    ctx.lineTo(w + 20, y0 + h / stripes);
    ctx.bezierCurveTo(w * 0.62, y0 + h / stripes - 6, w * 0.28, y0 + h / stripes + 6, -20, y0 + h / stripes);
    ctx.closePath();
    ctx.fill();
  }
  // subtle circular brushing
  for (let i = 0; i < 900; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    ctx.fillStyle = Math.random() > 0.5 ? 'rgba(255,255,240,0.05)' : 'rgba(40,30,10,0.05)';
    ctx.fillRect(x, y, 2, 2);
  }
});

/* Perlage: overlapping circular graining */
const perlageTex = canvasTexture((ctx, w, h) => {
  ctx.fillStyle = '#9d9384';
  ctx.fillRect(0, 0, w, h);
  const r = 17;
  const stepX = r * 1.55;
  const stepY = r * 1.35;
  let row = 0;
  for (let y = -r; y < h + r; y += stepY) {
    const offset = (row % 2) * stepX * 0.5;
    for (let x = -r; x < w + r; x += stepX) {
      const cx = x + offset;
      const cy = y;
      const g = ctx.createRadialGradient(cx - r * 0.25, cy - r * 0.25, 1, cx, cy, r);
      g.addColorStop(0, 'rgba(230,222,205,0.55)');
      g.addColorStop(0.45, 'rgba(160,150,132,0.30)');
      g.addColorStop(0.85, 'rgba(48,42,32,0.30)');
      g.addColorStop(1, 'rgba(20,16,10,0.35)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.fill();
      // concentric swirl lines
      ctx.strokeStyle = 'rgba(255,255,235,0.10)';
      ctx.lineWidth = 1;
      for (let k = 1; k < 4; k++) {
        ctx.beginPath();
        ctx.arc(cx, cy, r * (0.25 + k * 0.2), 0, Math.PI * 2);
        ctx.stroke();
      }
    }
    row++;
  }
});

/* Engraved marking */
const engraveTex = canvasTexture((ctx, w, h) => {
  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = 'rgba(0,0,0,0)';
  ctx.fillRect(0, 0, w, h);
  ctx.fillStyle = 'rgba(32,24,12,0.92)';
  ctx.font = 'bold 38px monospace';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('UNITAS 6497  17 JEWELS', w / 2, h * 0.42);
  ctx.font = 'bold 30px monospace';
  ctx.fillText('SWISS  MADE', w / 2, h * 0.66);
}, 512);

/* ---------------------------------- materials ---------------------------------- */

const steel = new THREE.MeshPhysicalMaterial({
  color: 0xd8dde3, metalness: 1.0, roughness: 0.16, envMapIntensity: 1.4,
  clearcoat: 0.25, clearcoatRoughness: 0.15,
});
const steelDark = new THREE.MeshPhysicalMaterial({
  color: 0xb8bfc7, metalness: 1.0, roughness: 0.28, envMapIntensity: 1.2,
});
const blued = new THREE.MeshPhysicalMaterial({
  color: 0x22375e, metalness: 1.0, roughness: 0.14, envMapIntensity: 1.5,
  clearcoat: 0.5, clearcoatRoughness: 0.1,
});
const brass = new THREE.MeshPhysicalMaterial({
  color: 0xd9b25a, metalness: 1.0, roughness: 0.22, envMapIntensity: 1.35,
});
const gold = new THREE.MeshPhysicalMaterial({
  color: 0xe0b64b, metalness: 1.0, roughness: 0.16, envMapIntensity: 1.5,
});
const ruby = new THREE.MeshPhysicalMaterial({
  color: 0x9a1024, metalness: 0.0, roughness: 0.05,
  transmission: 0.55, thickness: 0.45, ior: 1.76,
  clearcoat: 1.0, clearcoatRoughness: 0.06, envMapIntensity: 1.1,
});
const plateMat = new THREE.MeshPhysicalMaterial({
  map: perlageTex, color: 0xcabf9d, metalness: 0.92, roughness: 0.34,
  envMapIntensity: 1.0, clearcoat: 0.15, clearcoatRoughness: 0.4,
});
const bridgeMat = new THREE.MeshPhysicalMaterial({
  map: genevaTex, color: 0xd4bd7d, metalness: 0.95, roughness: 0.24,
  envMapIntensity: 1.2, clearcoat: 0.25, clearcoatRoughness: 0.2,
});
const engraveMat = new THREE.MeshBasicMaterial({
  map: engraveTex, transparent: true, depthWrite: false,
  polygonOffset: true, polygonOffsetFactor: -2,
});

/* ---------------------------------- helpers ---------------------------------- */

const parts: THREE.Object3D[] = [];
const partRecords: { obj: THREE.Object3D; home: THREE.Vector3; dir: THREE.Vector3 }[] = [];
const sceneCentre = new THREE.Vector3(2.2, 2.2, 0.4);

function register(obj: THREE.Object3D): THREE.Object3D {
  parts.push(obj);
  const home = obj.position.clone();
  const d = home.clone().sub(sceneCentre);
  if (d.length() < 0.25) {
    const a = parts.length * 2.39996;
    d.set(Math.cos(a) * 0.45, 0.9, Math.sin(a) * 0.45);
  }
  d.y += 0.75;
  d.normalize();
  partRecords.push({ obj, home, dir: d });
  return obj;
}

function makeGearShape(teeth: number, pitchR: number, module: number, crossings = 0): THREE.Shape {
  const tipR = pitchR + module * 0.85;
  const rootR = Math.max(pitchR - module * 1.05, pitchR * 0.25);
  const pitchAngle = (Math.PI * 2) / teeth;
  const pts: THREE.Vector2[] = [];
  for (let i = 0; i < teeth; i++) {
    const a = i * pitchAngle;
    pts.push(new THREE.Vector2(rootR * Math.cos(a - 0.30 * pitchAngle), rootR * Math.sin(a - 0.30 * pitchAngle)));
    pts.push(new THREE.Vector2(tipR * Math.cos(a - 0.17 * pitchAngle), tipR * Math.sin(a - 0.17 * pitchAngle)));
    pts.push(new THREE.Vector2(tipR * Math.cos(a - 0.10 * pitchAngle), tipR * Math.sin(a - 0.10 * pitchAngle)));
    pts.push(new THREE.Vector2(tipR * Math.cos(a + 0.10 * pitchAngle), tipR * Math.sin(a + 0.10 * pitchAngle)));
    pts.push(new THREE.Vector2(tipR * Math.cos(a + 0.17 * pitchAngle), tipR * Math.sin(a + 0.17 * pitchAngle)));
    pts.push(new THREE.Vector2(rootR * Math.cos(a + 0.30 * pitchAngle), rootR * Math.sin(a + 0.30 * pitchAngle)));
  }
  const shape = new THREE.Shape(pts);

  if (crossings > 0 && pitchR > 0.9) {
    const rIn = pitchR * 0.33;
    const rOut = pitchR * 0.85;
    const sector = (Math.PI * 2) / crossings;
    const span = sector * 0.62;
    for (let j = 0; j < crossings; j++) {
      const a0 = j * sector + sector * 0.19;
      const a1 = a0 + span;
      const hp: THREE.Vector2[] = [];
      const arcs = 10;
      for (let k = 0; k <= arcs; k++) {
        const a = a0 + (a1 - a0) * (k / arcs);
        hp.push(new THREE.Vector2(rOut * Math.cos(a), rOut * Math.sin(a)));
      }
      for (let k = arcs; k >= 0; k--) {
        const a = a0 + (a1 - a0) * (k / arcs);
        hp.push(new THREE.Vector2(rIn * Math.cos(a), rIn * Math.sin(a)));
      }
      shape.holes.push(new THREE.Path(hp));
    }
  }
  return shape;
}

function gearGeometry(teeth: number, pitchR: number, thickness: number, crossings = 0): THREE.BufferGeometry {
  const shape = makeGearShape(teeth, pitchR, MODULE, crossings);
  const g = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelThickness: Math.min(0.018, thickness * 0.2),
    bevelSize: Math.min(0.018, pitchR * 0.03),
    bevelSegments: 2,
    steps: 1,
  });
  // shape was built in XY, extruded along +Z  ->  lay it flat in XZ with axis +Y
  g.rotateX(-Math.PI / 2);
  g.translate(0, -thickness / 2, 0);
  g.computeVertexNormals();
  return g;
}

function makeWheel(name: string, teeth: number, pinionLeaves: number, pitchR: number,
                   pinionR: number, thickness: number, mat: THREE.Material): THREE.Mesh {
  const mesh = new THREE.Mesh(gearGeometry(teeth, pitchR, thickness, 5), mat);
  mesh.name = name;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  mesh.userData = { teeth, pinion: pinionLeaves, radius: pitchR, pinionRadius: pinionR };
  return mesh;
}

function makePinion(name: string, leaves: number, pitchR: number, thickness: number,
                    mat: THREE.Material): THREE.Mesh {
  const mesh = new THREE.Mesh(gearGeometry(leaves, pitchR, thickness, 0), mat);
  mesh.name = name;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

function cylinder(name: string, r: number, h: number, mat: THREE.Material,
                  radialSegments = 28): THREE.Mesh {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, radialSegments), mat);
  m.name = name;
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

function roundedRectShape(w: number, h: number, r: number): THREE.Shape {
  const s = new THREE.Shape();
  const x0 = -w / 2, x1 = w / 2, y0 = -h / 2, y1 = h / 2;
  s.moveTo(x0 + r, y0);
  s.lineTo(x1 - r, y0);
  s.quadraticCurveTo(x1, y0, x1, y0 + r);
  s.lineTo(x1, y1 - r);
  s.quadraticCurveTo(x1, y1, x1 - r, y1);
  s.lineTo(x0 + r, y1);
  s.quadraticCurveTo(x0, y1, x0, y1 - r);
  s.lineTo(x0, y0 + r);
  s.quadraticCurveTo(x0, y0, x0 + r, y0);
  return s;
}

/** A band of given width following a polyline in the XZ plane (returns a Shape in XY). */
function bandShape(points: THREE.Vector2[], width: number): THREE.Shape {
  const half = width / 2;
  const left: THREE.Vector2[] = [];
  const right: THREE.Vector2[] = [];
  const n = points.length;
  for (let i = 0; i < n; i++) {
    const prev = points[Math.max(i - 1, 0)];
    const next = points[Math.min(i + 1, n - 1)];
    const dPrev = new THREE.Vector2().subVectors(points[i], prev);
    const dNext = new THREE.Vector2().subVectors(next, points[i]);
    const nPrev = new THREE.Vector2(-dPrev.y, dPrev.x).normalize();
    const nNext = new THREE.Vector2(-dNext.y, dNext.x).normalize();
    const nm = new THREE.Vector2(nPrev.x + nNext.x, nPrev.y + nNext.y);
    if (nm.length() < 1e-6) nm.copy(nNext);
    nm.normalize();
    left.push(new THREE.Vector2(points[i].x + nm.x * half, points[i].y + nm.y * half));
    right.push(new THREE.Vector2(points[i].x - nm.x * half, points[i].y - nm.y * half));
  }
  const outline: THREE.Vector2[] = [];
  for (const p of left) outline.push(p);
  for (let i = n - 1; i >= 0; i--) outline.push(right[i]);
  return new THREE.Shape(outline);
}

function bandMesh(name: string, pts: THREE.Vector2[], width: number, thickness: number,
                 y: number, mat: THREE.Material): THREE.Mesh {
  const shape = bandShape(pts, width);
  const g = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelThickness: 0.028,
    bevelSize: 0.028,
    bevelSegments: 3,
    steps: 1,
  });
  g.rotateX(-Math.PI / 2);            // flat in XZ
  g.translate(0, -thickness / 2, 0);
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, mat);
  m.name = name;
  m.position.set(0, y, 0);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

function plateShape(w: number, h: number, r: number): THREE.Shape {
  return roundedRectShape(w, h, r);
}

/* ---------------------------------- positions ---------------------------------- */

const P = {
  barrel: new THREE.Vector2(-4.2, 0),
  center: new THREE.Vector2(0, 0),
  third: new THREE.Vector2(4.5 * Math.cos(THREE.MathUtils.degToRad(55)), 4.5 * Math.sin(THREE.MathUtils.degToRad(55))),
  fourth: new THREE.Vector2(),
  escape: new THREE.Vector2(),
};
{
  const d1 = new THREE.Vector2(Math.cos(THREE.MathUtils.degToRad(-8)), Math.sin(THREE.MathUtils.degToRad(-8))).multiplyScalar(4.25);
  P.fourth.copy(P.third).add(d1);
  const d2 = new THREE.Vector2(Math.cos(THREE.MathUtils.degToRad(-75)), Math.sin(THREE.MathUtils.degToRad(-75))).multiplyScalar(4.4);
  P.escape.copy(P.fourth).add(d2);
}

const PALLET = new THREE.Vector2(9.4, -2.9);
const BALANCE = new THREE.Vector2(11.2, -1.6);

const R = {
  barrel: 3.6,
  centerPinion: 0.6,
  center: 4.0,
  thirdPinion: 0.5,
  third: 3.75,
  fourthPinion: 0.5,
  fourth: 4.0,
  escapePinion: 0.4,
  escape: 0.75,
};

const LEVEL = {
  barrel: 1.0,
  centerPinion: 1.0,
  center: 1.6,
  thirdPinion: 1.6,
  third: 2.2,
  fourthPinion: 2.2,
  fourth: 2.8,
  escapePinion: 2.8,
  escape: 3.4,
  fork: 3.4,
  roller: 3.4,
  hairspring: 4.25,
  balance: 4.6,
  bridge: 3.9,
  cock: 4.95,
  motion1: 4.15,
  motion2: 4.55,
  hourWheel: 4.55,
  handMin: 6.3,
  handHour: 5.9,
  handSec: 5.5,
};

/* mesh phase offsets so the teeth really interleave at t = 0 */

function toothPhase(from: THREE.Vector2, to: THREE.Vector2): number {
  const phi = Math.atan2(to.y - from.y, to.x - from.x);
  return -phi;
}
function gapPhase(from: THREE.Vector2, to: THREE.Vector2, teeth: number): number {
  const phi = Math.atan2(to.y - from.y, to.x - from.x);
  return -phi - Math.PI / teeth;
}

const phase = {
  barrel: toothPhase(P.barrel, P.center),
  centerPinion: gapPhase(P.center, P.barrel, 12),
  centerWheel: toothPhase(P.center, P.third),
  thirdPinion: gapPhase(P.third, P.center, 10),
  thirdWheel: toothPhase(P.third, P.fourth),
  fourthPinion: gapPhase(P.fourth, P.third, 10),
  fourthWheel: toothPhase(P.fourth, P.escape),
  escapePinion: gapPhase(P.escape, P.fourth, 8),
};

/* ---------------------------------- plate ---------------------------------- */

const PLATE_W = 25.4;
const PLATE_H = 16.4;

const plate = new THREE.Mesh(
  new THREE.ExtrudeGeometry(plateShape(PLATE_W, PLATE_H, 3.0), {
    depth: 1.0, bevelEnabled: true, bevelThickness: 0.12, bevelSize: 0.12, bevelSegments: 3,
  }),
  plateMat
);
plate.geometry.rotateX(-Math.PI / 2);
plate.geometry.translate(0, -0.5, 0);
plate.name = 'main_plate';
plate.position.set(2.0, 0, 0);
plate.rotation.y = 0;
plate.receiveShadow = true;
plate.castShadow = true;
register(plate);
scene.add(plate);

/* a thin case ring, purely cosmetic, keeps the plate edges visually "machined" */
const caseRing = new THREE.Mesh(
  new THREE.TorusGeometry(13.6, 0.4, 12, 120),
  steelDark
);
caseRing.name = 'case_ring';
caseRing.rotation.x = Math.PI / 2;
caseRing.position.set(2.0, -0.35, 0);
caseRing.castShadow = true;
caseRing.receiveShadow = true;
register(caseRing);
scene.add(caseRing);

/* ---------------------------------- barrel, mainspring, arbor, ratchet, click ---------------- */

const barrel = makeWheel('mainspring_barrel', 72, 0, R.barrel, 0, 1.5, brass);
const barrelShapeG = gearGeometry(72, R.barrel, 1.5, 0);
/* carve the drum opening by re-making with a big hole */
{
  const shape = makeGearShape(72, R.barrel, MODULE, 0);
  shape.holes.push(new THREE.Path().absarc(0, 0, 2.55, 0, Math.PI * 2, false));
  const g = new THREE.ExtrudeGeometry(shape, {
    depth: 1.5, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 2,
  });
  g.rotateX(-Math.PI / 2);
  g.translate(0, -0.75, 0);
  g.computeVertexNormals();
  barrel.geometry.dispose();
  barrel.geometry = g;
}
barrel.position.set(P.barrel.x, LEVEL.barrel, P.barrel.y);
barrel.userData = { teeth: 72, pinion: 0, radius: R.barrel, pinionRadius: 0 };
register(barrel);
scene.add(barrel);

/* mainspring : flat blued spiral ribbon inside the barrel */
{
  const pts: THREE.Vector3[] = [];
  const coils = 6.5;
  const steps = 420;
  for (let i = 0; i <= steps; i++) {
    const f = i / steps;
    const ang = f * coils * Math.PI * 2;
    const rad = 0.95 + f * 1.45;
    pts.push(new THREE.Vector3(Math.cos(ang) * rad, 0, Math.sin(ang) * rad));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const tube = new THREE.TubeGeometry(curve, steps, 0.075, 6, false);
  const spring = new THREE.Mesh(tube, blued);
  spring.name = 'mainspring';
  spring.position.set(P.barrel.x, LEVEL.barrel + 0.28, P.barrel.y);
  spring.castShadow = true;
  spring.receiveShadow = true;
  register(spring);
  scene.add(spring);
}

const arbor = cylinder('arbor', 0.42, 3.2, steel);
arbor.position.set(P.barrel.x, 1.85, P.barrel.y);
register(arbor);
scene.add(arbor);

const ratchet = makeWheel('ratchet_wheel', 30, 0, 1.55, 0, 0.7, blued);
ratchet.position.set(P.barrel.x, LEVEL.bridge + 0.55, P.barrel.y);
ratchet.userData = { teeth: 30, pinion: 0, radius: 1.55, pinionRadius: 0 };
register(ratchet);
scene.add(ratchet);

/* click : small pawl resting on the ratchet */
{
  const s = new THREE.Shape();
  s.moveTo(-0.9, -0.25);
  s.lineTo(0.2, -0.45);
  s.lineTo(0.75, -0.1);
  s.lineTo(0.35, 0.35);
  s.lineTo(-0.75, 0.3);
  s.lineTo(-0.9, -0.25);
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.35, bevelEnabled: true, bevelThickness: 0.04, bevelSize: 0.04, bevelSegments: 2 });
  g.rotateX(-Math.PI / 2);
  g.translate(0, -0.175, 0);
  const m = new THREE.Mesh(g, steel);
  m.name = 'click';
  m.position.set(P.barrel.x + 1.9, LEVEL.bridge + 0.5, P.barrel.y + 1.15);
  m.rotation.y = -1.2;
  m.castShadow = true;
  m.receiveShadow = true;
  register(m);
  scene.add(m);
}
const clickSpring = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.05, 6, 40, Math.PI * 1.3), blued);
clickSpring.name = 'click_spring';
clickSpring.rotation.x = Math.PI / 2;
clickSpring.position.set(P.barrel.x + 2.5, LEVEL.bridge + 0.55, P.barrel.y + 0.6);
register(clickSpring);
scene.add(clickSpring);

/* ---------------------------------- going train ---------------------------------- */

const centerWheel = makeWheel('center_wheel', 80, 12, R.center, R.centerPinion, 0.5, steel);
centerWheel.position.set(P.center.x, LEVEL.center, P.center.y);
register(centerWheel);
scene.add(centerWheel);

const centerPinion = makePinion('center_pinion', 12, R.centerPinion, 0.7, steelDark);
centerPinion.position.set(P.center.x, LEVEL.centerPinion, P.center.y);
register(centerPinion);
scene.add(centerPinion);

const centerArbor = cylinder('center_arbor', 0.32, 4.4, steel);
centerArbor.position.set(P.center.x, 2.0, P.center.y);
register(centerArbor);
scene.add(centerArbor);

const thirdWheel = makeWheel('third_wheel', 75, 10, R.third, R.thirdPinion, 0.5, steel);
thirdWheel.position.set(P.third.x, LEVEL.third, P.third.y);
register(thirdWheel);
scene.add(thirdWheel);

const thirdPinion = makePinion('third_pinion', 10, R.thirdPinion, 0.7, steelDark);
thirdPinion.position.set(P.third.x, LEVEL.thirdPinion, P.third.y);
register(thirdPinion);
scene.add(thirdPinion);

const thirdArbor = cylinder('third_arbor', 0.3, 2.7, steel);
thirdArbor.position.set(P.third.x, 1.6, P.third.y);
register(thirdArbor);
scene.add(thirdArbor);

const fourthWheel = makeWheel('fourth_wheel', 80, 10, R.fourth, R.fourthPinion, 0.5, steel);
fourthWheel.position.set(P.fourth.x, LEVEL.fourth, P.fourth.y);
register(fourthWheel);
scene.add(fourthWheel);

const fourthPinion = makePinion('fourth_pinion', 10, R.fourthPinion, 0.7, steelDark);
fourthPinion.position.set(P.fourth.x, LEVEL.fourthPinion, P.fourth.y);
register(fourthPinion);
scene.add(fourthPinion);

const fourthArbor = cylinder('fourth_arbor', 0.3, 3.1, steel);
fourthArbor.position.set(P.fourth.x, 1.9, P.fourth.y);
register(fourthArbor);
scene.add(fourthArbor);

const escapeWheel = makeWheel('escape_wheel', 15, 8, R.escape, R.escapePinion, 0.4, steel);
escapeWheel.position.set(P.escape.x, LEVEL.escape, P.escape.y);
register(escapeWheel);
scene.add(escapeWheel);

const escapePinion = makePinion('escape_pinion', 8, R.escapePinion, 0.7, steelDark);
escapePinion.position.set(P.escape.x, LEVEL.escapePinion, P.escape.y);
register(escapePinion);
scene.add(escapePinion);

const escapeArbor = cylinder('escape_arbor', 0.26, 3.4, steel);
escapeArbor.position.set(P.escape.x, 1.9, P.escape.y);
register(escapeArbor);
scene.add(escapeArbor);

/* ---------------------------------- escapement ---------------------------------- */

/* pallet fork : local +x points toward the balance */
const forkBaseAngle = Math.atan2(-(BALANCE.y - PALLET.y), BALANCE.x - PALLET.x);
{
  const s = new THREE.Shape();
  s.moveTo(-1.55, 0.30);
  s.lineTo(-0.20, 0.58);
  s.lineTo(0.55, 0.95);
  s.lineTo(1.38, 0.95);
  s.lineTo(1.38, 0.30);
  s.lineTo(0.78, 0.12);
  s.lineTo(0.78, -0.12);
  s.lineTo(1.38, -0.30);
  s.lineTo(1.38, -0.95);
  s.lineTo(0.55, -0.95);
  s.lineTo(-0.20, -0.58);
  s.lineTo(-1.55, -0.30);
  s.lineTo(-1.55, 0.30);
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.55, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.05, bevelSegments: 2 });
  g.rotateX(-Math.PI / 2);
  g.translate(0, -0.275, 0);
  const m = new THREE.Mesh(g, steel);
  m.name = 'pallet_fork';
  m.position.set(PALLET.x, LEVEL.fork, PALLET.y);
  m.rotation.y = forkBaseAngle;
  m.castShadow = true;
  m.receiveShadow = true;
  register(m);
  scene.add(m);
}
/* two ruby pallet stones at the escape wheel end */
const palletStoneA = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.32, 0.2), ruby);
palletStoneA.name = 'pallet_stone_a';
palletStoneA.position.set(PALLET.x + 0.0, LEVEL.fork, PALLET.y);
register(palletStoneA);
scene.add(palletStoneA);
const palletStoneB = palletStoneA.clone();
palletStoneB.name = 'pallet_stone_b';
palletStoneB.material = ruby;
register(palletStoneB);
scene.add(palletStoneB);

const forkArbor = cylinder('pallet_arbor', 0.24, 3.6, steel);
forkArbor.position.set(PALLET.x, 1.7, PALLET.y);
register(forkArbor);
scene.add(forkArbor);

const forkBoss = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.1, 8, 32), gold);
forkBoss.name = 'fork_boss';
forkBoss.rotation.x = Math.PI / 2;
forkBoss.position.set(PALLET.x, LEVEL.fork + 0.34, PALLET.y);
register(forkBoss);
scene.add(forkBoss);

/* ---------------------------------- balance, hairspring, staff, roller, cock, stud -------- */

const balanceGroup = new THREE.Group();
balanceGroup.name = 'balance_wheel';
{
  const rim = new THREE.Mesh(new THREE.TorusGeometry(2.85, 0.22, 12, 90), steel);
  rim.name = 'balance_rim';
  rim.rotation.x = Math.PI / 2;
  rim.castShadow = true;
  rim.receiveShadow = true;
  balanceGroup.add(rim);

  for (let i = 0; i < 3; i++) {
    const spoke = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.16, 0.34), steel);
    spoke.name = 'balance_spoke_' + i;
    spoke.position.set(0, 0, 0);
    spoke.rotation.y = (i * Math.PI * 2) / 3;
    spoke.castShadow = true;
    balanceGroup.add(spoke);
  }
  const hub = cylinder('balance_hub', 0.55, 0.4, steel);
  balanceGroup.add(hub);

  for (let i = 0; i < 4; i++) {
    const screw = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.26, 12), gold);
    screw.name = 'balance_screw_' + i;
    const a = (i * Math.PI * 2) / 4 + Math.PI / 4;
    screw.position.set(Math.cos(a) * 2.72, 0.16, Math.sin(a) * 2.72);
    screw.castShadow = true;
    balanceGroup.add(screw);
  }
}
balanceGroup.position.set(BALANCE.x, LEVEL.balance, BALANCE.y);
register(balanceGroup);
scene.add(balanceGroup);

/* hairspring: flat spiral, blued; it breathes with the balance */
const hairspringMesh = (() => {
  const pts: THREE.Vector3[] = [];
  const coils = 10;
  const steps = 700;
  for (let i = 0; i <= steps; i++) {
    const f = i / steps;
    const ang = f * coils * Math.PI * 2;
    const rad = 0.35 + f * 1.55;
    pts.push(new THREE.Vector3(Math.cos(ang) * rad, 0, Math.sin(ang) * rad));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const tube = new THREE.TubeGeometry(curve, steps, 0.035, 5, false);
  const m = new THREE.Mesh(tube, blued);
  m.name = 'hairspring';
  m.position.set(BALANCE.x, LEVEL.hairspring, BALANCE.y);
  m.castShadow = true;
  register(m);
  return m;
})();
scene.add(hairspringMesh);

/* stud : where the outer end is clamped on the cock */
const stud = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.5, 0.45), steel);
stud.name = 'stud';
stud.position.set(BALANCE.x + 1.9, LEVEL.hairspring + 0.16, BALANCE.y);
stud.castShadow = true;
register(stud);
scene.add(stud);

const balanceStaff = cylinder('balance_staff', 0.24, 4.5, steel);
balanceStaff.position.set(BALANCE.x, 2.3, BALANCE.y);
register(balanceStaff);
scene.add(balanceStaff);

/* roller table + impulse pin, at pallet-fork level */
const roller = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.95, 0.22, 32), steelDark);
roller.name = 'roller';
roller.position.set(BALANCE.x, LEVEL.roller, BALANCE.y);
roller.castShadow = true;
register(roller);
scene.add(roller);
const impulsePin = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.32, 12), ruby);
impulsePin.name = 'impulse_pin';
impulsePin.position.set(BALANCE.x - 0.9, LEVEL.roller + 0.02, BALANCE.y);
register(impulsePin);
scene.add(impulsePin);

/* ---------------------------------- bridges & cock ---------------------------------- */

const bridgeBarrel = bandMesh(
  'bridge_barrel',
  [new THREE.Vector2(-9.6, 2.4), new THREE.Vector2(-6.6, 1.2), P.barrel.clone()],
  2.1, 0.55, LEVEL.bridge, bridgeMat
);
register(bridgeBarrel);
scene.add(bridgeBarrel);

const bridgeTrain = bandMesh(
  'bridge_train',
  [P.third.clone(), new THREE.Vector2(4.55, 6.55), P.fourth.clone()],
  2.3, 0.55, LEVEL.bridge, bridgeMat
);
register(bridgeTrain);
scene.add(bridgeTrain);

const bridgeEscape = bandMesh(
  'bridge_escape',
  [P.escape.clone(), new THREE.Vector2(8.85, -4.1), new THREE.Vector2(10.2, -6.9)],
  1.9, 0.55, LEVEL.bridge, bridgeMat
);
register(bridgeEscape);
scene.add(bridgeEscape);

const cock = bandMesh(
  'balance_cock',
  [new THREE.Vector2(13.6, 4.9), new THREE.Vector2(12.3, 0.9), BALANCE.clone()],
  2.4, 0.6, LEVEL.cock, bridgeMat
);
register(cock);
scene.add(cock);

/* engraved text, laid on the barrel bridge */
{
  const w = 4.6, h = 1.15;
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(w, h), engraveMat);
  plane.name = 'engraved_text';
  plane.rotation.x = -Math.PI / 2;
  plane.position.set(-8.0, LEVEL.bridge + 0.29, 2.15);
  plane.rotation.z = 0;
  register(plane);
  scene.add(plane);
}

/* ---------------------------------- motion works & hands ---------------------------------- */

const cannonPinion = makePinion('cannon_pinion', 10, 0.5, 0.6, gold);
cannonPinion.position.set(P.center.x, LEVEL.motion1, P.center.y);
register(cannonPinion);
scene.add(cannonPinion);

const minuteWheelPos = new THREE.Vector2(P.center.x + 2.0, P.center.y);
const minuteWheel = makeWheel('minute_wheel', 30, 8, 1.5, 0.4, 0.45, steel);
minuteWheel.position.set(minuteWheelPos.x, LEVEL.motion1, minuteWheelPos.y);
register(minuteWheel);
scene.add(minuteWheel);

const minutePinion = makePinion('minute_wheel_pinion', 8, 0.4, 0.55, steelDark);
minutePinion.position.set(minuteWheelPos.x, LEVEL.motion2, minuteWheelPos.y);
register(minutePinion);
scene.add(minutePinion);

const hourWheel = makeWheel('hour_wheel', 32, 0, 1.6, 0, 0.45, brass);
hourWheel.position.set(P.center.x, LEVEL.hourWheel, P.center.y);
hourWheel.userData = { teeth: 32, pinion: 0, radius: 1.6, pinionRadius: 0 };
register(hourWheel);
scene.add(hourWheel);

function makeHandShape(len: number, tail: number): THREE.Shape {
  const s = new THREE.Shape();
  s.moveTo(-tail * 0.55, 0.13);
  s.lineTo(-tail, 0.0);
  s.lineTo(-tail * 0.55, -0.13);
  s.lineTo(0.34, -0.13);
  s.lineTo(0.34, -0.20);
  s.lineTo(len - 0.6, -0.20);
  s.lineTo(len, -0.05);
  s.lineTo(len, 0.05);
  s.lineTo(len - 0.6, 0.20);
  s.lineTo(0.34, 0.20);
  s.lineTo(0.34, 0.13);
  s.closePath();
  return s;
}

function makeHand(name: string, len: number, y: number, x: number, z: number): THREE.Mesh {
  const g = new THREE.ExtrudeGeometry(makeHandShape(len, 0.6), {
    depth: 0.18, bevelEnabled: true, bevelThickness: 0.02, bevelSize: 0.02, bevelSegments: 2,
  });
  g.rotateX(-Math.PI / 2);
  g.translate(0, -0.09, 0);
  const m = new THREE.Mesh(g, blued);
  m.name = name;
  m.position.set(x, y, z);
  m.castShadow = true;
  register(m);
  return m;
}

const minuteHand = makeHand('minute_hand', 6.4, LEVEL.handMin, P.center.x, P.center.y);
scene.add(minuteHand);
const hourHand = makeHand('hour_hand', 4.4, LEVEL.handHour, P.center.x, P.center.y);
scene.add(hourHand);
const secondHand = makeHand('second_hand', 2.6, LEVEL.handSec, P.fourth.x, P.fourth.y);
scene.add(secondHand);

/* ---------------------------------- crown / stem / setting lever ---------------------------------- */

const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 5.2, 20), steel);
stem.name = 'stem';
stem.rotation.z = Math.PI / 2;
stem.position.set(-11.4, 1.15, 0);
stem.castShadow = true;
register(stem);
scene.add(stem);

/* crown : fluted, axis along the stem (x) */
{
  const shape = makeGearShape(22, 2.1, 0.1, 0);
  const g = new THREE.ExtrudeGeometry(shape, {
    depth: 1.9, bevelEnabled: true, bevelThickness: 0.08, bevelSize: 0.08, bevelSegments: 3,
  });
  g.rotateX(-Math.PI / 2);      // axis +Y
  g.rotateZ(Math.PI / 2);       // axis +X
  g.translate(0, 0, -0.95);
  const m = new THREE.Mesh(g, steel);
  m.name = 'crown';
  m.position.set(-14.1, 1.15, 0);
  m.castShadow = true;
  m.receiveShadow = true;
  register(m);
  scene.add(m);
}
{
  const c2 = new THREE.Mesh(new THREE.CylinderGeometry(1.35, 1.35, 1.9, 28), steelDark);
  c2.name = 'crown_cap';
  c2.rotation.z = Math.PI / 2;
  c2.position.set(-14.1, 1.15, 0);
  register(c2);
  scene.add(c2);
}

/* setting lever (dial side) */
{
  const s = new THREE.Shape();
  s.moveTo(-0.2, -0.35);
  s.lineTo(1.6, -0.25);
  s.lineTo(1.9, 0.15);
  s.lineTo(0.6, 0.4);
  s.lineTo(-0.25, 0.35);
  s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.4, bevelEnabled: true, bevelThickness: 0.04, bevelSize: 0.04, bevelSegments: 2 });
  g.rotateX(-Math.PI / 2);
  g.translate(0, -0.2, 0);
  const m = new THREE.Mesh(g, steelDark);
  m.name = 'setting_lever';
  m.position.set(-9.2, 0.35, 1.1);
  m.rotation.y = 0.35;
  m.castShadow = true;
  register(m);
  scene.add(m);
}

/* ---------------------------------- jewels (17) ---------------------------------- */

type JewelSpec = { x: number; z: number; y: number };
const jewelSpecs: JewelSpec[] = [
  { x: P.barrel.x, z: P.barrel.y, y: 0.06 },        // 1 barrel lower
  { x: P.barrel.x, z: P.barrel.y, y: LEVEL.bridge + 0.34 }, // 2 barrel upper
  { x: P.center.x, z: P.center.y, y: 0.06 },        // 3 center lower
  { x: P.center.x, z: P.center.y, y: LEVEL.bridge + 0.34 }, // 4 center upper
  { x: P.third.x, z: P.third.y, y: 0.06 },          // 5 third lower
  { x: P.third.x, z: P.third.y, y: LEVEL.bridge + 0.34 },   // 6 third upper
  { x: P.fourth.x, z: P.fourth.y, y: 0.06 },        // 7 fourth lower
  { x: P.fourth.x, z: P.fourth.y, y: LEVEL.bridge + 0.34 }, // 8 fourth upper
  { x: P.escape.x, z: P.escape.y, y: 0.06 },        // 9 escape lower
  { x: P.escape.x, z: P.escape.y, y: LEVEL.bridge + 0.30 }, // 10 escape upper
  { x: PALLET.x, z: PALLET.y, y: 0.06 },            // 11 pallet lower
  { x: PALLET.x, z: PALLET.y, y: LEVEL.bridge + 0.30 },     // 12 pallet upper
  { x: BALANCE.x, z: BALANCE.y, y: 0.06 },          // 13 balance lower
  { x: BALANCE.x, z: BALANCE.y, y: LEVEL.cock + 0.34 },     // 14 balance upper
  { x: P.center.x, z: P.center.y, y: LEVEL.motion1 + 0.30 }, // 15 cannon
  { x: minuteWheelPos.x, z: minuteWheelPos.y, y: LEVEL.motion1 + 0.30 }, // 16 minute wheel
  { x: P.center.x, z: P.center.y, y: LEVEL.hourWheel + 0.30 }, // 17 hour wheel
];

for (let i = 0; i < jewelSpecs.length; i++) {
  const spec = jewelSpecs[i];
  const rubyMesh = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.28, 24), ruby);
  rubyMesh.name = 'jewel_' + (i + 1);
  rubyMesh.position.set(spec.x, spec.y, spec.z);
  rubyMesh.castShadow = false;
  rubyMesh.receiveShadow = false;
  register(rubyMesh);
  scene.add(rubyMesh);

  const chaton = new THREE.Mesh(new THREE.TorusGeometry(0.5, 0.12, 8, 28), gold);
  chaton.name = 'chaton_' + (i + 1);
  chaton.rotation.x = Math.PI / 2;
  chaton.position.set(spec.x, spec.y, spec.z);
  register(chaton);
  scene.add(chaton);
}

/* ---------------------------------- screws ---------------------------------- */

const screwPositions: THREE.Vector3[] = [
  new THREE.Vector3(-8.1, LEVEL.bridge + 0.34, 3.6),
  new THREE.Vector3(3.5, LEVEL.bridge + 0.34, 6.0),
  new THREE.Vector3(8.2, LEVEL.bridge + 0.34, -5.6),
  new THREE.Vector3(13.0, LEVEL.cock + 0.34, 3.6),
  new THREE.Vector3(-8.7, 0.15, -3.2),
  new THREE.Vector3(11.6, 0.15, 5.3),
];

for (let i = 0; i < screwPositions.length; i++) {
  const pos = screwPositions[i];
  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.26, 22), blued);
  head.name = 'screw_' + (i + 1);
  head.position.copy(pos);
  head.castShadow = true;
  head.receiveShadow = true;
  register(head);
  scene.add(head);

  const slot = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.08, 0.14), steelDark);
  slot.name = 'screw_slot_' + (i + 1);
  slot.position.set(pos.x, pos.y + 0.12, pos.z);
  slot.rotation.y = (i * 0.9);
  register(slot);
  scene.add(slot);
}

/* ---------------------------------- labels ---------------------------------- */

const labelRecords: { sprite: THREE.Sprite; base: THREE.Vector3; dir: THREE.Vector3 }[] = [];

function makeLabel(text: string, x: number, y: number, z: number): void {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 128;
  const ctx = c.getContext('2d');
  if (ctx) {
    ctx.clearRect(0, 0, 512, 128);
    ctx.fillStyle = 'rgba(8,10,14,0.72)';
    ctx.beginPath();
    ctx.roundRect(6, 12, 500, 104, 18);
    ctx.fill();
    ctx.strokeStyle = 'rgba(255,215,140,0.55)';
    ctx.lineWidth = 3;
    ctx.stroke();
    ctx.fillStyle = '#f3e2b2';
    ctx.font = 'bold 42px monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(text, 256, 66);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  const mat = new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: true, depthWrite: false });
  const sp = new THREE.Sprite(mat);
  sp.name = 'label_' + text.replace(/[^a-zA-Z0-9]/g, '_');
  sp.scale.set(3.4, 0.85, 1);
  sp.position.set(x, y, z);
  scene.add(sp);
  const d = new THREE.Vector3(x - sceneCentre.x, y - sceneCentre.y, z - sceneCentre.z);
  if (d.length() < 0.25) d.set(0.4, 1, 0.3);
  d.normalize();
  labelRecords.push({ sprite: sp, base: sp.position.clone(), dir: d });
}

makeLabel('MAINSPRING BARREL', P.barrel.x, 6.6, P.barrel.y - 3.4);
makeLabel('CENTER WHEEL', P.center.x - 1.6, 6.9, P.center.y - 3.2);
makeLabel('THIRD WHEEL', P.third.x + 0.4, 7.4, P.third.y + 1.6);
makeLabel('FOURTH WHEEL', P.fourth.x + 1.4, 7.0, P.fourth.y + 1.8);
makeLabel('ESCAPE WHEEL', P.escape.x - 1.0, 5.9, P.escape.y - 2.4);
makeLabel('PALLET FORK', PALLET.x - 0.6, 5.1, PALLET.y - 1.4);
makeLabel('BALANCE', BALANCE.x - 1.0, 6.9, BALANCE.y + 2.4);
makeLabel('HAIRSPRING', BALANCE.x + 0.5, 5.7, BALANCE.y - 2.6);
makeLabel('CROWN', -14.1, 4.2, 0);
makeLabel('HOUR / MINUTE HANDS', P.center.x - 3.2, 7.8, P.center.y + 4.2);

/* ---------------------------------- simulated clock ---------------------------------- */

type WatchState = {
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

type WatchExplode = (f: number) => void;

const watch = {
  t: 0,
  paused: false,
  parts,

  reset(): void {
    this.t = 0;
    applyAngles();
    applyExplode(explodeFactor);
  },

  step(dt: number): void {
    if (!Number.isFinite(dt) || dt < 0) return;
    this.t += dt;
  },

  state(): WatchState {
    const t = this.t;
    const k = Math.floor(5 * t);
    const tau = k / 5;
    const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
    const pallet = 0.2 * ((k % 2 === 0) ? 1 : -1);
    const escape = -k * (Math.PI * 2 / 30);
    const fourth = (Math.PI * 2) * tau / 60;
    const third = -fourth * (R.fourthPinion / R.third);
    const center = (Math.PI * 2) * tau / 3600;
    const barrel = -center * (R.centerPinion / R.barrel);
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
      hour: center / 12,
    };
  },
};

/* ---------------------------------- animation application ---------------------------------- */

function applyAngles(): void {
  const s = watch.state();

  barrel.rotation.y = -s.barrel + phase.barrel;
  ratchet.rotation.y = -s.barrel + phase.barrel;

  centerWheel.rotation.y = -s.center + phase.centerWheel;
  centerPinion.rotation.y = -s.center + phase.centerPinion;

  thirdWheel.rotation.y = -s.third + phase.thirdWheel;
  thirdPinion.rotation.y = -s.third + phase.thirdPinion;

  fourthWheel.rotation.y = -s.fourth + phase.fourthWheel;
  fourthPinion.rotation.y = -s.fourth + phase.fourthPinion;

  escapeWheel.rotation.y = -s.escape;
  escapePinion.rotation.y = -s.escape + phase.escapePinion;

  const fork = scene.getObjectByName('pallet_fork');
  if (fork) fork.rotation.y = forkBaseAngle + s.pallet;

  balanceGroup.rotation.y = -s.balance;
  roller.rotation.y = -s.balance;
  impulsePin.rotation.y = 0;

  const breathe = 1 + 0.055 * Math.sin(2 * Math.PI * 2.5 * s.t + Math.PI * 0.5);
  hairspringMesh.scale.set(breathe, 1, breathe);

  minuteHand.rotation.y = -s.minute;
  hourHand.rotation.y = -s.hour;
  secondHand.rotation.y = -s.second;
}

let explodeFactor = 0;

function applyExplode(f: number): void {
  explodeFactor = THREE.MathUtils.clamp(f, 0, 1);
  for (const rec of partRecords) {
    const dist = 7.5 + rec.home.distanceTo(sceneCentre) * 0.7;
    rec.obj.position.copy(rec.home).addScaledVector(rec.dir, explodeFactor * dist);
  }
  for (const rec of labelRecords) {
    const dist = 6.5;
    rec.sprite.position.copy(rec.base).addScaledVector(rec.dir, explodeFactor * dist);
  }
}

/* fix the pallet stones to the fork body (they ride with it) */
{
  const forkObj = scene.getObjectByName('pallet_fork') as THREE.Mesh | undefined;
  if (forkObj) {
    const localA = new THREE.Vector3(-1.42, 0.0, 0.22);
    const localB = new THREE.Vector3(-1.42, 0.0, -0.22);
    palletStoneA.position.copy(localA).applyMatrix4(forkObj.matrixWorld);
    palletStoneB.position.copy(localB).applyMatrix4(forkObj.matrixWorld);
    // attach them to the fork so they flip with it
    forkObj.add(palletStoneA);
    forkObj.add(palletStoneB);
    palletStoneA.position.copy(localA);
    palletStoneB.position.copy(localB);
  }
}

/* ---------------------------------- post-processing ---------------------------------- */

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bokeh = new BokehPass(scene, camera, {
  focus: 31.0,
  aperture: 0.0018,
  maxblur: 0.012,
} as any);
composer.addPass(bokeh);

/* ---------------------------------- resize ---------------------------------- */

window.addEventListener('resize', () => {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
});

/* ---------------------------------- keyboard / button ---------------------------------- */

let explodeTarget = 0;
let explodeAnimating = false;

function toggleExplode(): void {
  explodeTarget = explodeTarget > 0.5 ? 0 : 1;
  explodeAnimating = true;
}

window.addEventListener('keydown', (e: KeyboardEvent) => {
  if (e.key === 'e' || e.key === 'E') toggleExplode();
  if (e.key === ' ') {
    watch.paused = !watch.paused;
    e.preventDefault();
  }
});

const btn = document.createElement('button');
btn.textContent = 'Explode / Assemble (E)';
btn.style.position = 'fixed';
btn.style.left = '16px';
btn.style.bottom = '16px';
btn.style.padding = '10px 14px';
btn.style.font = 'bold 13px monospace';
btn.style.color = '#f3e2b2';
btn.style.background = 'rgba(20,22,28,0.85)';
btn.style.border = '1px solid rgba(255,215,140,0.5)';
btn.style.borderRadius = '8px';
btn.style.cursor = 'pointer';
btn.style.zIndex = '10';
btn.addEventListener('click', toggleExplode);
document.body.appendChild(btn);

/* ---------------------------------- loop ---------------------------------- */

applyExplode(0);
applyAngles();

let firstFrame = true;
const clock = new THREE.Clock();

renderer.setAnimationLoop(() => {
  const delta = Math.min(clock.getDelta(), 1 / 30);

  if (!watch.paused) {
    watch.step(delta);
  }
  applyAngles();

  if (explodeAnimating) {
    const diff = explodeTarget - explodeFactor;
    const speed = 2.5;
    if (Math.abs(diff) < 0.008) {
      explodeFactor = explodeTarget;
      explodeAnimating = false;
    } else {
      explodeFactor += Math.sign(diff) * Math.min(Math.abs(diff), speed * delta);
    }
    applyExplode(explodeFactor);
  }

  controls.update();
  composer.render();

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});

/* ---------------------------------- test surface ---------------------------------- */

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__watch = watch;
(window as any).__explode = applyExplode as WatchExplode;
```