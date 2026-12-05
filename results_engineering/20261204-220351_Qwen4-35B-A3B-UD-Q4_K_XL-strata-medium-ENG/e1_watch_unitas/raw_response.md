```ts
/* =====================================================================
   Hand-wound mechanical wristwatch movement  -  ETA / UNITAS 6497-1
   17 jewels - 18000 A/h (2.5 Hz, 5 beats per second) - 15 tooth escape wheel
   Units: 1 unit = 1 mm.  Movement lies in the x-z plane, all axes vertical (y).
   Everything is procedural: no external assets of any kind.
   ===================================================================== */

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

/* ------------------------------------------------------------------ */
/* constants                                                           */
/* ------------------------------------------------------------------ */

const DEG = Math.PI / 180;
const MODULE = 0.2;                 // one gear module (mm) shared by every meshing pair
const BEATS_PER_SEC = 5;            // 18000 vph -> 5 beats / second
const BAL_AMPLITUDE = 1.2 * Math.PI;// 216 deg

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

interface GearSpec { teeth: number; pinion: number; radius: number; pinionRadius: number }
const gs = (teeth: number, pinion: number): GearSpec =>
  ({ teeth, pinion, radius: (MODULE * teeth) / 2, pinionRadius: (MODULE * pinion) / 2 });

/* real 6497 style tooth numbers */
const BARREL = gs(72, 12);   // barrel wheel          (drives centre pinion)
const CENTER = gs(80, 12);   // centre wheel          (1 turn / hour)
const THIRD  = gs(75, 10);   // third wheel
const FOURTH = gs(80, 10);   // fourth wheel          (1 turn / minute)
const ESCAPE = gs(15, 8);    // escape wheel, 15 teeth

/* ------------------------------------------------------------------ */
/* geometry plan (all distances are exact so the teeth really mesh)    */
/* ------------------------------------------------------------------ */

interface V2 { x: number; z: number }
const polar = (from: V2, deg: number, d: number): V2 =>
  ({ x: from.x + Math.cos(deg * DEG) * d, z: from.z + Math.sin(deg * DEG) * d });

const CTR: V2 = { x: 0, z: 0 };
const BAR: V2 = polar(CTR, 197, BARREL.radius + CENTER.pinionRadius);   // 7.2 + 1.2
const THD: V2 = polar(CTR,  33, CENTER.radius + THIRD.pinionRadius);    // 8.0 + 1.0
const FTH: V2 = polar(THD, -63, THIRD.radius + FOURTH.pinionRadius);    // 7.5 + 1.0
const ESC: V2 = polar(FTH, -128, FOURTH.radius + ESCAPE.pinionRadius);  // 8.0 + 0.8
const BAL: V2 = polar(ESC, 195, 10.6);
const PAL: V2 = polar(ESC, 195, 4.2);
const MIN: V2 = polar(CTR, 150, CENTER.pinionRadius + 3.6);             // cannon pinion + minute wheel

const PLATE_C: V2 = { x: 2.0, z: -3.5 };
const PLATE_R = 19.0;

/* vertical stack (mm above the main plate top surface) */
const H = {
  plateTop: 0,
  plateT: 1.3,
  barrelTeeth: 0.75,
  centerPinion: 0.75,
  centerWheel: 1.55,
  thirdPinion: 1.55,
  thirdWheel: 2.35,
  fourthPinion: 2.35,
  fourthWheel: 3.15,
  escapePinion: 3.15,
  escapeWheel: 1.0,
  pallet: 1.0,
  balance: 1.9,
  hairspring: 3.0,
  bridgeLow: 1.65,     // pallet bridge underside
  bridgeHigh: 3.45,    // barrel / train / escape bridges underside
  bridgeT: 0.95,
  cockY: 3.55,
  cockT: 0.85,
  cannonGear: 2.2,
  minuteSmall: 3.2,
  hourGear: 3.2,
  hourTop: 5.05,
  hourHand: 5.2,
  minuteHand: 5.5,
  secondHand: 5.15,
};

/* ------------------------------------------------------------------ */
/* small helpers                                                       */
/* ------------------------------------------------------------------ */

const clamp = (v: number, a: number, b: number): number => Math.min(b, Math.max(a, v));

const usedNames = new Set<string>();
function nm(base: string): string {
  let n = base;
  let i = 2;
  while (usedNames.has(n)) n = base + '_' + String(i++);
  usedNames.add(n);
  return n;
}

function mkMesh(name: string, geo: THREE.BufferGeometry, mat: THREE.Material): THREE.Mesh {
  const m = new THREE.Mesh(geo, mat);
  m.name = nm(name);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

function canvasCtx(w: number, h: number): { c: HTMLCanvasElement; g: CanvasRenderingContext2D } {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  const g = c.getContext('2d');
  if (!g) throw new Error('2D canvas context unavailable');
  return { c, g };
}

/* ------------------------------------------------------------------ */
/* renderer / scene / camera                                           */
/* ------------------------------------------------------------------ */

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x06070a);

const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 0.5, 400);
const CAM_TARGET = new THREE.Vector3(PLATE_C.x, 1.6, PLATE_C.z);
{
  const d = 55, el = 50 * DEG, az = 20 * DEG;
  camera.position.set(
    CAM_TARGET.x + Math.sin(az) * Math.cos(el) * d,
    CAM_TARGET.y + Math.sin(el) * d,
    CAM_TARGET.z + Math.cos(az) * Math.cos(el) * d
  );
}

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.copy(CAM_TARGET);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
controls.minDistance = 6;
controls.maxDistance = 150;
controls.maxPolarAngle = Math.PI * 0.492;
controls.update();

/* ------------------------------------------------------------------ */
/* procedural studio environment (PMREM) - keeps metals from going black */
/* ------------------------------------------------------------------ */

function buildEnvScene(): THREE.Scene {
  const s = new THREE.Scene();
  s.background = new THREE.Color(0x0e1014);
  const panel = (w: number, h: number, hex: number, mul: number, pos: THREE.Vector3): void => {
    const mat = new THREE.MeshBasicMaterial({
      color: new THREE.Color(hex).multiplyScalar(mul),
      side: THREE.DoubleSide,
    });
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
    m.position.copy(pos);
    m.lookAt(0, 0, 0);
    s.add(m);
  };
  panel(70, 70, 0xffffff, 1.15, new THREE.Vector3(0, 45, 6));
  panel(46, 30, 0xfff0d4, 2.6, new THREE.Vector3(-38, 20, 26));
  panel(34, 30, 0xd6e6ff, 1.35, new THREE.Vector3(40, 14, -22));
  panel(60, 40, 0x2a3038, 0.8, new THREE.Vector3(0, -26, -8));
  panel(24, 24, 0xffffff, 3.0, new THREE.Vector3(10, 34, 34));
  return s;
}

const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(buildEnvScene(), 0.05);
scene.environment = envRT.texture;

/* ------------------------------------------------------------------ */
/* lighting - studio macro shot: key, fill, rim                        */
/* ------------------------------------------------------------------ */

const keyLight = new THREE.DirectionalLight(0xffffff, 2.6);
keyLight.position.set(-26, 40, 26);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 5;
keyLight.shadow.camera.far = 130;
keyLight.shadow.camera.left = -28;
keyLight.shadow.camera.right = 28;
keyLight.shadow.camera.top = 28;
keyLight.shadow.camera.bottom = -28;
keyLight.shadow.bias = -0.0006;
keyLight.shadow.normalBias = 0.02;
keyLight.shadow.radius = 2.2;
scene.add(keyLight);
scene.add(keyLight.target);
keyLight.target.position.copy(CAM_TARGET);

const fillLight = new THREE.DirectionalLight(0xbdd4ff, 0.75);
fillLight.position.set(30, 20, -18);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffd6a0, 1.35);
rimLight.position.set(6, 9, -46);
scene.add(rimLight);

scene.add(new THREE.HemisphereLight(0x9fb6d8, 0x1a1408, 0.25));

/* dark table under the movement (catches the soft shadow) */
const table = new THREE.Mesh(
  new THREE.CircleGeometry(90, 96),
  new THREE.MeshStandardMaterial({ color: 0x0b0d11, roughness: 0.5, metalness: 0.25 })
);
table.rotation.x = -Math.PI / 2;
table.position.set(PLATE_C.x, -3.2, PLATE_C.z);
table.receiveShadow = true;
table.name = nm('studio_table');
scene.add(table);

/* ------------------------------------------------------------------ */
/* procedural finishes                                                 */
/* ------------------------------------------------------------------ */

function makePerlageTexture(): THREE.Texture {
  const S = 512;
  const { c, g } = canvasCtx(S, S);
  g.fillStyle = '#8c9299';
  g.fillRect(0, 0, S, S);
  const step = S / 10;                       // 10 grains per 10 mm tile -> 1 mm pitch
  for (let j = -1; j <= 11; j++) {
    for (let i = -1; i <= 11; i++) {
      const ox = (((j % 2) + 2) % 2) * step * 0.5;
      const cx = i * step + ox;
      const cy = j * step;
      const r = step * 0.92;
      const grad = g.createRadialGradient(cx - r * 0.32, cy - r * 0.32, r * 0.05, cx, cy, r);
      grad.addColorStop(0.0, 'rgba(255,255,255,0.60)');
      grad.addColorStop(0.45, 'rgba(206,213,222,0.28)');
      grad.addColorStop(0.86, 'rgba(120,128,138,0.20)');
      grad.addColorStop(1.0, 'rgba(52,58,66,0.42)');
      g.save();
      g.beginPath();
      g.arc(cx, cy, r, 0, Math.PI * 2);
      g.clip();
      g.fillStyle = grad;
      g.fillRect(cx - r, cy - r, 2 * r, 2 * r);
      for (let k = 1; k < 9; k++) {
        g.beginPath();
        g.arc(cx, cy, r * (0.1 + 0.1 * k), 0, Math.PI * 2);
        g.strokeStyle = 'rgba(255,255,255,0.05)';
        g.lineWidth = 1;
        g.stroke();
      }
      g.restore();
    }
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = THREE.RepeatWrapping;
  t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  t.repeat.set(0.1, 0.1);      // ExtrudeGeometry UVs are in mm
  t.anisotropy = 8;
  return t;
}

function makeCotesTexture(): THREE.Texture {
  const S = 512;
  const { c, g } = canvasCtx(S, S);
  g.fillStyle = '#b78f3c';
  g.fillRect(0, 0, S, S);
  const band = S / 6;                                   // 6 stripes per 10 mm tile
  for (let i = -3; i <= 9; i++) {
    const y0 = i * band;
    const grad = g.createLinearGradient(0, y0, 0, y0 + band);
    grad.addColorStop(0.0, 'rgba(255,240,196,0.60)');
    grad.addColorStop(0.30, 'rgba(228,190,110,0.32)');
    grad.addColorStop(0.62, 'rgba(160,118,44,0.20)');
    grad.addColorStop(0.92, 'rgba(92,64,20,0.42)');
    grad.addColorStop(1.0, 'rgba(210,175,95,0.35)');
    g.fillStyle = grad;
    g.fillRect(0, y0, S, band);
    for (let k = 0; k < band; k += 2) {                 // grinding lines along the stripe
      g.fillStyle = k % 4 === 0 ? 'rgba(255,255,255,0.045)' : 'rgba(70,48,14,0.05)';
      g.fillRect(0, y0 + k, S, 1);
    }
    g.fillStyle = 'rgba(255,246,220,0.22)';
    g.fillRect(0, y0, S, 1.5);
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = THREE.RepeatWrapping;
  t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  t.repeat.set(0.1, 0.1);
  t.anisotropy = 8;
  return t;
}

function makeTextTexture(w: number, h: number, lines: Array<{ text: string; px: number; y: number }>): THREE.Texture {
  const { c, g } = canvasCtx(w, h);
  g.clearRect(0, 0, w, h);
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  for (const l of lines) {
    g.font = '600 ' + String(l.px) + 'px Helvetica, Arial, sans-serif';
    g.fillStyle = 'rgba(255,247,220,0.40)';
    g.fillText(l.text, w / 2 + 1.6, l.y + 1.6);
    g.fillStyle = 'rgba(36,24,6,0.92)';
    g.fillText(l.text, w / 2, l.y);
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}

const perlageTex = makePerlageTexture();
const cotesTex = makeCotesTexture();
const bridgeTextTex = makeTextTexture(1024, 256, [
  { text: 'UNITAS 6497', px: 92, y: 88 },
  { text: '17 JEWELS  -  SWISS MADE', px: 50, y: 178 },
]);
const cockTextTex = makeTextTexture(512, 128, [{ text: '17 JEWELS', px: 58, y: 64 }]);

/* ------------------------------------------------------------------ */
/* materials                                                           */
/* ------------------------------------------------------------------ */

const matPlate = new THREE.MeshPhysicalMaterial({
  color: 0xffffff, metalness: 1.0, roughness: 0.4,
  map: perlageTex, bumpMap: perlageTex, bumpScale: 0.035, envMapIntensity: 1.15,
});
const matPlateEdge = new THREE.MeshPhysicalMaterial({
  color: 0xc9ced6, metalness: 1.0, roughness: 0.14, clearcoat: 0.5, clearcoatRoughness: 0.08,
});
const matBridge = new THREE.MeshPhysicalMaterial({
  color: 0xffffff, metalness: 1.0, roughness: 0.28,
  map: cotesTex, bumpMap: cotesTex, bumpScale: 0.02,
  clearcoat: 0.4, clearcoatRoughness: 0.22, envMapIntensity: 1.25,
});
const matBrass = new THREE.MeshPhysicalMaterial({
  color: 0xd8b055, metalness: 1.0, roughness: 0.24, envMapIntensity: 1.2,
});
const matBrassDS = matBrass.clone();
matBrassDS.side = THREE.DoubleSide;
const matSteel = new THREE.MeshPhysicalMaterial({
  color: 0xd7dbdf, metalness: 1.0, roughness: 0.15, clearcoat: 0.45, clearcoatRoughness: 0.1, envMapIntensity: 1.25,
});
const matSteelDark = new THREE.MeshPhysicalMaterial({
  color: 0x9aa1a8, metalness: 1.0, roughness: 0.3, envMapIntensity: 1.0,
});
const matBlue = new THREE.MeshPhysicalMaterial({
  color: 0x27459a, metalness: 1.0, roughness: 0.12, clearcoat: 0.7, clearcoatRoughness: 0.06, envMapIntensity: 1.3,
});
const matGold = new THREE.MeshPhysicalMaterial({
  color: 0xffd489, metalness: 1.0, roughness: 0.13, envMapIntensity: 1.35,
});
const matRuby = new THREE.MeshPhysicalMaterial({
  color: 0xc4102c, metalness: 0.0, roughness: 0.05, transmission: 0.55, thickness: 0.55,
  ior: 1.77, clearcoat: 1.0, clearcoatRoughness: 0.03, emissive: 0x3d0010, emissiveIntensity: 1.0,
  transparent: true, opacity: 0.96, envMapIntensity: 1.4,
});
const matDark = new THREE.MeshStandardMaterial({ color: 0x080a0e, roughness: 0.55, metalness: 0.4 });

function decalMaterial(tex: THREE.Texture): THREE.MeshStandardMaterial {
  return new THREE.MeshStandardMaterial({
    map: tex, transparent: true, roughness: 0.3, metalness: 0.9,
    depthWrite: false, side: THREE.DoubleSide,
  });
}

/* ------------------------------------------------------------------ */
/* shape / extrude helpers                                             */
/* ------------------------------------------------------------------ */

function addCircleHole(shape: THREE.Shape, cx: number, cy: number, r: number): void {
  const p = new THREE.Path();
  p.absarc(cx, cy, r, 0, Math.PI * 2, true);
  shape.holes.push(p);
}

function finishExtrude(shape: THREE.Shape, depth: number, bevel: number): THREE.BufferGeometry {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth,
    bevelEnabled: bevel > 0,
    bevelThickness: bevel,
    bevelSize: bevel,
    bevelSegments: 1,
    curveSegments: 24,
    steps: 1,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -depth / 2, 0);
  return geo;
}

/* involute-ish gear outline (trapezoidal teeth), CCW, in shape space */
function gearOutline(teeth: number, pitchR: number, mod: number): THREE.Vector2[] {
  const rootR = Math.max(0.05, pitchR - 1.25 * mod);
  const tipR = pitchR + mod;
  const p = (Math.PI * 2) / teeth;
  const pts: THREE.Vector2[] = [];
  for (let i = 0; i < teeth; i++) {
    const c = i * p;
    const a1 = c - p * 0.3, a2 = c - p * 0.13, a3 = c + p * 0.13, a4 = c + p * 0.3;
    pts.push(new THREE.Vector2(Math.cos(a1) * rootR, Math.sin(a1) * rootR));
    pts.push(new THREE.Vector2(Math.cos(a2) * tipR, Math.sin(a2) * tipR));
    pts.push(new THREE.Vector2(Math.cos(a3) * tipR, Math.sin(a3) * tipR));
    pts.push(new THREE.Vector2(Math.cos(a4) * rootR, Math.sin(a4) * rootR));
  }
  return pts;
}

/* 15 club-tooth escape wheel outline */
function escapeOutline(teeth: number, pitchR: number, mod: number): THREE.Vector2[] {
  const rootR = Math.max(0.05, pitchR - 1.7 * mod);
  const tipR = pitchR + 0.55 * mod;
  const p = (Math.PI * 2) / teeth;
  const pts: THREE.Vector2[] = [];
  for (let i = 0; i < teeth; i++) {
    const c = i * p;
    const a1 = c - p * 0.34, a2 = c - p * 0.1, a3 = c + p * 0.07, a4 = c + p * 0.3;
    pts.push(new THREE.Vector2(Math.cos(a1) * rootR, Math.sin(a1) * rootR));
    pts.push(new THREE.Vector2(Math.cos(a2) * tipR, Math.sin(a2) * tipR));
    pts.push(new THREE.Vector2(Math.cos(a3) * tipR * 0.94, Math.sin(a3) * tipR * 0.94));
    pts.push(new THREE.Vector2(Math.cos(a4) * rootR, Math.sin(a4) * rootR));
  }
  return pts;
}

function stadiumShape(len: number, wid: number): THREE.Shape {
  const r = wid / 2;
  const s = new THREE.Shape();
  s.moveTo(-len / 2, -r);
  s.lineTo(len / 2, -r);
  s.absarc(len / 2, 0, r, -Math.PI / 2, Math.PI / 2, false);
  s.lineTo(-len / 2, r);
  s.absarc(-len / 2, 0, r, Math.PI / 2, Math.PI * 1.5, false);
  s.closePath();
  return s;
}

function spiralRibbon(r0: number, r1: number, coils: number, width: number, height: number): THREE.BufferGeometry {
  const steps = Math.max(96, Math.round(coils * 44));
  const outer: THREE.Vector2[] = [];
  const inner: THREE.Vector2[] = [];
  for (let i = 0; i <= steps; i++) {
    const u = i / steps;
    const a = u * coils * Math.PI * 2;
    const r = r0 + (r1 - r0) * u;
    outer.push(new THREE.Vector2(Math.cos(a) * (r + width / 2), Math.sin(a) * (r + width / 2)));
    inner.push(new THREE.Vector2(Math.cos(a) * (r - width / 2), Math.sin(a) * (r - width / 2)));
  }
  const pts = outer.concat(inner.reverse());
  return finishExtrude(new THREE.Shape(pts), height, 0);
}

function cylMesh(name: string, r1: number, r2: number, len: number, mat: THREE.Material, seg = 20): THREE.Mesh {
  return mkMesh(name, new THREE.CylinderGeometry(r1, r2, len, seg), mat);
}

function cylAlong(name: string, r: number, len: number, dir: THREE.Vector3, mat: THREE.Material, seg = 20): THREE.Mesh {
  const m = cylMesh(name, r, r, len, mat, seg);
  m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.clone().normalize());
  return m;
}

function barMesh(name: string, len: number, wid: number, hgt: number, mat: THREE.Material): THREE.Mesh {
  return mkMesh(name, new THREE.BoxGeometry(len, hgt, wid), mat);
}

function placeBar(m: THREE.Object3D, a: V2, b: V2, y: number): void {
  m.position.set((a.x + b.x) / 2, y, (a.z + b.z) / 2);
  m.rotation.y = -Math.atan2(b.z - a.z, b.x - a.x);
}

function toLocal(dx: number, dz: number, phi: number): { x: number; y: number } {
  return { x: dx * Math.cos(phi) + dz * Math.sin(phi), y: dx * Math.sin(phi) - dz * Math.cos(phi) };
}

/* ------------------------------------------------------------------ */
/* parts registry + explode                                            */
/* ------------------------------------------------------------------ */

const parts: THREE.Object3D[] = [];

interface PartRec { obj: THREE.Object3D; base: THREE.Vector3; dir: THREE.Vector3; radial: number; lift: number }
const partRecs: PartRec[] = [];

interface RegOpts { radial?: number; lift?: number; dir?: THREE.Vector3 }

function register(obj: THREE.Object3D, opts: RegOpts = {}): THREE.Object3D {
  const base = obj.position.clone();
  let d = opts.dir ? opts.dir.clone() : new THREE.Vector3(base.x - PLATE_C.x, 0, base.z - PLATE_C.z);
  if (d.lengthSq() < 1e-8) d.set(0, 0, -1);
  d.normalize();
  partRecs.push({ obj, base, dir: d, radial: opts.radial ?? 1, lift: opts.lift ?? 0 });
  obj.userData.radial = opts.radial ?? 1;
  obj.userData.lift = opts.lift ?? 0;
  if (parts.indexOf(obj) < 0) parts.push(obj);
  return obj;
}

let explodeValue = 0;
let explodeTarget = 0;
let explodeAnimating = false;

function applyExplode(): void {
  const f = clamp(explodeValue, 0, 1);
  for (const r of partRecs) {
    const amt = f * (5.5 + 7.5 * r.radial);
    r.obj.position.set(
      r.base.x + r.dir.x * amt,
      r.base.y + f * r.lift,
      r.base.z + r.dir.z * amt
    );
  }
}

function explode(f: number): void {
  explodeValue = clamp(Number.isFinite(f) ? f : 0, 0, 1);
  explodeTarget = explodeValue;
  explodeAnimating = false;
  applyExplode();
}

function animateExplode(to: number): void {
  explodeTarget = clamp(to, 0, 1);
  explodeAnimating = true;
}

const movementRoot = new THREE.Group();
movementRoot.name = nm('movement');
scene.add(movementRoot);

/* ------------------------------------------------------------------ */
/* main plate                                                          */
/* ------------------------------------------------------------------ */

{
  const shape = new THREE.Shape();
  shape.absarc(0, 0, PLATE_R, 0, Math.PI * 2, false);
  const plate = mkMesh('main_plate', finishExtrude(shape, H.plateT, 0.16), matPlate);
  plate.position.set(PLATE_C.x, -H.plateT / 2, PLATE_C.z);
  movementRoot.add(plate);
  register(plate, { radial: 0.35, lift: -5, dir: new THREE.Vector3(0, 0, 0) });

  /* polished chamfer ring on the plate rim (visual "anglage") */
  const bevelRing = new THREE.Mesh(new THREE.TorusGeometry(PLATE_R - 0.05, 0.12, 8, 128), matPlateEdge);
  bevelRing.name = nm('main_plate_bevel');
  bevelRing.rotation.x = Math.PI / 2;
  bevelRing.position.copy(plate.position);
  bevelRing.castShadow = false;
  movementRoot.add(bevelRing);
}

/* ------------------------------------------------------------------ */
/* wheel / pinion builders                                             */
/* ------------------------------------------------------------------ */

function buildSpokedWheel(
  name: string, teeth: number, pitchR: number, mod: number, thick: number,
  mat: THREE.Material, spokes: number, hubR: number, rimW: number
): THREE.Group {
  const g = new THREE.Group();
  g.name = nm(name);
  const rootR = Math.max(0.05, pitchR - 1.25 * mod);
  const innerR = Math.max(hubR + 0.35, rootR - rimW);
  const shape = new THREE.Shape(gearOutline(teeth, pitchR, mod));
  addCircleHole(shape, 0, 0, innerR);
  const ring = mkMesh(name + '_teeth', finishExtrude(shape, thick, 0), mat);
  g.add(ring);
  for (let i = 0; i < spokes; i++) {
    const a = (i / spokes) * Math.PI * 2 + 0.2;
    const len = innerR - hubR + 0.3;
    const rc = hubR + len / 2 - 0.15;
    const sp = barMesh(name + '_crossing_' + (i + 1), len, 0.42, thick * 0.8, mat);
    sp.position.set(Math.cos(a) * rc, 0, Math.sin(a) * rc);
    sp.rotation.y = -a;
    g.add(sp);
  }
  const hub = cylMesh(name + '_hub', hubR, hubR, thick * 1.9, mat, 20);
  g.add(hub);
  return g;
}

function buildPinion(
  name: string, teeth: number, pitchR: number, mod: number, thick: number, mat: THREE.Material
): THREE.Group {
  const g = new THREE.Group();
  g.name = nm(name);
  const shape = new THREE.Shape(gearOutline(teeth, pitchR, mod));
  const ring = mkMesh(name + '_leaves', finishExtrude(shape, thick, 0), mat);
  g.add(ring);
  const collar = cylMesh(name + '_collar', pitchR * 0.42, pitchR * 0.42, thick * 1.5, mat, 16);
  g.add(collar);
  return g;
}

/* ------------------------------------------------------------------ */
/* barrel, mainspring, arbor, ratchet wheel, click                     */
/* ------------------------------------------------------------------ */

let barrelGroup!: THREE.Group;
let mainspringGroup!: THREE.Group;

{
  barrelGroup = new THREE.Group();
  barrelGroup.name = nm('mainspring_barrel');
  barrelGroup.position.set(BAR.x, H.barrelTeeth, BAR.z);

  const teethShape = new THREE.Shape(gearOutline(BARREL.teeth, BARREL.radius, MODULE));
  addCircleHole(teethShape, 0, 0, BARREL.radius - 1.5);
  barrelGroup.add(mkMesh('mainspring_barrel_teeth', finishExtrude(teethShape, 0.6, 0), matBrass));

  const wall = new THREE.Mesh(
    new THREE.CylinderGeometry(BARREL.radius - 0.35, BARREL.radius - 0.35, 1.7, 96, 1, true),
    matBrassDS
  );
  wall.name = nm('mainspring_barrel_drum');
  wall.position.y = 1.15;
  wall.castShadow = true;
  wall.receiveShadow = true;
  barrelGroup.add(wall);

  const bottom = cylMesh('mainspring_barrel_bottom', BARREL.radius - 0.35, BARREL.radius - 0.35, 0.2, matBrass, 96);
  bottom.position.y = 0.42;
  barrelGroup.add(bottom);

  const lidRing = new THREE.Mesh(new THREE.TorusGeometry(BARREL.radius - 0.45, 0.1, 8, 96), matBrass);
  lidRing.name = nm('mainspring_barrel_lip');
  lidRing.rotation.x = Math.PI / 2;
  lidRing.position.y = 1.98;
  barrelGroup.add(lidRing);

  movementRoot.add(barrelGroup);
  register(barrelGroup, { radial: 1.0, lift: 1.5 });
  barrelGroup.userData.teeth = BARREL.teeth;
  barrelGroup.userData.pinion = BARREL.pinion;
  barrelGroup.userData.radius = BARREL.radius;
  barrelGroup.userData.pinionRadius = BARREL.pinionRadius;

  /* ---- mainspring (long spiral ribbon inside the drum) ---- */
  mainspringGroup = new THREE.Group();
  mainspringGroup.name = nm('mainspring');
  mainspringGroup.position.set(BAR.x, H.barrelTeeth + 1.22, BAR.z);
  const spring = mkMesh('mainspring_coil', spiralRibbon(1.55, BARREL.radius - 0.85, 6.0, 0.36, 1.4), matSteelDark);
  mainspringGroup.add(spring);
  movementRoot.add(mainspringGroup);
  register(mainspringGroup, { radial: 1.2, lift: 3.5 });

  /* ---- barrel arbor (fixed, held by the bridge) ---- */
  const arbor = new THREE.Group();
  arbor.name = nm('arbor');
  arbor.position.set(BAR.x, 0, BAR.z);
  const shaft = cylMesh('arbor_shaft', 0.85, 0.85, 3.0, matSteel, 6);
  shaft.position.y = 1.5;
  arbor.add(shaft);
  const square = cylMesh('arbor_square', 0.62, 0.62, 0.4, matSteel, 4);
  square.position.y = 3.1;
  arbor.add(square);
  const collar = cylMesh('arbor_collar', 1.25, 1.25, 0.3, matSteel, 24);
  collar.position.y = 0.25;
  arbor.add(collar);
  movementRoot.add(arbor);
  register(arbor, { radial: 0.9, lift: 5.0 });

  /* ---- ratchet wheel (on the arbor, driven by the click) ---- */
  const ratchet = new THREE.Group();
  ratchet.name = nm('ratchet_wheel');
  ratchet.position.set(BAR.x, 3.0, BAR.z);
  const rShape = new THREE.Shape(gearOutline(54, 3.3, 0.1));
  addCircleHole(rShape, 0, 0, 0.9);
  ratchet.add(mkMesh('ratchet_wheel_disc', finishExtrude(rShape, 0.3, 0), matSteel));
  const rScrew = cylMesh('ratchet_wheel_screw', 0.75, 0.75, 0.34, matBlue, 20);
  rScrew.position.y = 0.2;
  ratchet.add(rScrew);
  movementRoot.add(ratchet);
  register(ratchet, { radial: 1.0, lift: 6.0 });

  /* ---- click + click spring ---- */
  const clickDir = 55 * DEG;
  const clickPos: V2 = { x: BAR.x + Math.cos(clickDir) * 4.1, z: BAR.z + Math.sin(clickDir) * 4.1 };
  const click = new THREE.Group();
  click.name = nm('click');
  click.position.set(clickPos.x, 3.18, clickPos.z);
  click.rotation.y = -(clickDir + Math.PI) ;
  const clickBody = barMesh('click_body', 2.6, 0.85, 0.3, matSteel);
  placeBar(clickBody, { x: 0, z: 0 }, { x: -2.4, z: 0 }, 0);
  click.add(clickBody);
  const clickPin = cylMesh('click_pin', 0.22, 0.22, 0.7, matSteel, 12);
  click.add(clickPin);
  movementRoot.add(click);
  register(click, { radial: 1.1, lift: 6.5 });

  const clickSpring = new THREE.Group();
  clickSpring.name = nm('click_spring');
  clickSpring.position.set(clickPos.x + 1.1, 3.18, clickPos.z - 0.9);
  const cs = barMesh('click_spring_blade', 2.2, 0.5, 0.1, matSteel);
  placeBar(cs, { x: 0, z: 0 }, { x: 1.9, z: -0.8 }, 0);
  clickSpring.add(cs);
  movementRoot.add(clickSpring);
  register(clickSpring, { radial: 1.1, lift: 6.5 });
}

/* ------------------------------------------------------------------ */
/* going train                                                         */
/* ------------------------------------------------------------------ */

interface TrainNode {
  name: string;
  spec: GearSpec;
  pos: V2;
  wheelY: number;
  pinionY: number;
  spokes: number;
  group: THREE.Group;
  pinion: THREE.Group;
}

function buildTrainNode(
  name: string, spec: GearSpec, pos: V2, wheelY: number, pinionY: number,
  spokes: number, thick: number, mat: THREE.Material, hubR: number, arborTop: number
): TrainNode {
  const wheel = buildSpokedWheel(name + '_wheel', spec.teeth, spec.radius, MODULE, thick, mat, spokes, hubR, 0.85);
  wheel.position.set(pos.x, wheelY, pos.z);
  wheel.userData.teeth = spec.teeth;
  wheel.userData.pinion = spec.pinion;
  wheel.userData.radius = spec.radius;
  wheel.userData.pinionRadius = spec.pinionRadius;
  movementRoot.add(wheel);
  register(wheel, { radial: 1.0, lift: 3.0 });

  const pin = buildPinion(name + '_pinion', spec.pinion, spec.pinionRadius, MODULE, 0.62, matSteel);
  pin.position.set(pos.x, pinionY, pos.z);
  pin.userData.teeth = spec.pinion;
  pin.userData.pinion = spec.pinion;
  pin.userData.radius = spec.pinionRadius;
  pin.userData.pinionRadius = spec.pinionRadius;
  movementRoot.add(pin);
  register(pin, { radial: 1.0, lift: 4.5 });

  /* arbor spans wheel and pinion */
  const ar = cylMesh(name + '_arbor', 0.2, 0.2, arborTop - wheelY + 0.6, matSteel, 12);
  ar.position.set(pos.x, (wheelY + arborTop) / 2, pos.z);
  ar.name = nm(name + '_arbor');
  movementRoot.add(ar);

  return { name, spec, pos, wheelY, pinionY, spokes, group: wheel, pinion: pin };
}

const centerNode = buildTrainNode('center_wheel', CENTER, CTR, H.centerWheel, H.centerPinion, 5, 0.26, matSteel, 0.95, 3.0);
const thirdNode  = buildTrainNode('third_wheel',  THIRD,  THD, H.thirdWheel,  H.thirdPinion,  5, 0.24, matSteel, 0.9, 4.0);
const fourthNode = buildTrainNode('fourth_wheel', FOURTH, FTH, H.fourthWheel, H.fourthPinion, 5, 0.24, matSteel, 0.9, 5.0);

/* escape wheel: 15 club teeth, 3 crossings */
let escapeWheel!: THREE.Group;
let escapePinion!: THREE.Group;
{
  escapeWheel = new THREE.Group();
  escapeWheel.name = nm('escape_wheel');
  escapeWheel.position.set(ESC.x, H.escapeWheel, ESC.z);
  const eShape = new THREE.Shape(escapeOutline(ESCAPE.teeth, ESCAPE.radius, MODULE));
  addCircleHole(eShape, 0, 0, 0.95);
  escapeWheel.add(mkMesh('escape_wheel_teeth', finishExtrude(eShape, 0.22, 0), matSteel));
  for (let i = 0; i < 3; i++) {
    const a = (i / 3) * Math.PI * 2 + 0.5;
    const sp = barMesh('escape_wheel_crossing_' + (i + 1), 0.85, 0.16, 0.18, matSteel);
    sp.position.set(Math.cos(a) * 0.62, 0, Math.sin(a) * 0.62);
    sp.rotation.y = -a;
    escapeWheel.add(sp);
  }
  const hub = cylMesh('escape_wheel_hub', 0.34, 0.34, 0.42, matSteel, 16);
  escapeWheel.add(hub);
  escapeWheel.userData.teeth = ESCAPE.teeth;
  escapeWheel.userData.pinion = ESCAPE.pinion;
  escapeWheel.userData.radius = ESCAPE.radius;
  escapeWheel.userData.pinionRadius = ESCAPE.pinionRadius;
  movementRoot.add(escapeWheel);
  register(escapeWheel, { radial: 1.0, lift: 3.0 });

  escapePinion = buildPinion('escape_pinion', ESCAPE.pinion, ESCAPE.pinionRadius, MODULE, 0.62, matSteel);
  escapePinion.position.set(ESC.x, H.escapePinion, ESC.z);
  escapePinion.userData.teeth = ESCAPE.pinion;
  escapePinion.userData.pinion = ESCAPE.pinion;
  escapePinion.userData.radius = ESCAPE.radius;
  escapePinion.userData.pinionRadius = ESCAPE.pinionRadius;
  movementRoot.add(escapePinion);
  register(escapePinion, { radial: 1.0, lift: 4.5 });

  const ar = cylMesh('escape_arbor', 0.16, 0.16, H.escapePinion - H.escapeWheel + 0.6, matSteel, 10);
  ar.position.set(ESC.x, (H.escapeWheel + H.escapePinion) / 2, ESC.z);
  movementRoot.add(ar);
}

/* ------------------------------------------------------------------ */
/* pallet fork, balance, hairspring                                    */
/* ------------------------------------------------------------------ */

const aPalletToEscape = Math.atan2(ESC.z - PAL.z, ESC.x - PAL.x);
const aBalanceOut = Math.atan2(BAL.z - PLATE_C.z, BAL.x - PLATE_C.x);

let palletFork!: THREE.Group;
let balanceWheel!: THREE.Group;
let hairspringGroup!: THREE.Group;

{
  /* ---------------- pallet fork (Swiss lever) ---------------- */
  palletFork = new THREE.Group();
  palletFork.name = nm('pallet_fork');
  palletFork.position.set(PAL.x, H.pallet, PAL.z);

  const staff = cylMesh('pallet_fork_staff', 0.22, 0.22, 1.5, matSteel, 14);
  palletFork.add(staff);

  /* two pallet arms reaching toward the escape wheel (local +x) */
  for (let s = -1; s <= 1; s += 2) {
    const a = s * 18 * DEG;
    const arm = barMesh('pallet_fork_arm_' + (s > 0 ? 'a' : 'b'), 2.9, 0.3, 0.22, matSteel);
    const mid = 1.35;
    arm.position.set(Math.cos(a) * mid, 0, Math.sin(a) * mid);
    arm.rotation.y = -a;
    palletFork.add(arm);
    const jewel = mkMesh('pallet_jewel_' + (s > 0 ? 'entry' : 'exit'),
      new THREE.BoxGeometry(0.62, 0.3, 0.26), matRuby);
    jewel.position.set(Math.cos(a) * 2.62, 0, Math.sin(a) * 2.62);
    jewel.rotation.y = -a + s * 0.35;
    palletFork.add(jewel);
  }

  /* lever toward the balance with two horns */
  const lever = barMesh('pallet_fork_lever', 4.4, 0.34, 0.2, matSteel);
  lever.position.set(-2.35, 0, 0);
  palletFork.add(lever);
  for (let s = -1; s <= 1; s += 2) {
    const horn = barMesh('pallet_fork_horn_' + (s > 0 ? 'a' : 'b'), 0.85, 0.16, 0.2, matSteel);
    horn.position.set(-4.85, 0, s * 0.3);
    horn.rotation.y = -s * 0.32;
    palletFork.add(horn);
  }
  const tail = barMesh('pallet_fork_tail', 0.7, 0.5, 0.2, matSteel);
  tail.position.set(-0.6, 0, 0);
  palletFork.add(tail);

  movementRoot.add(palletFork);
  register(palletFork, { radial: 1.1, lift: 3.5 });

  /* ---------------- balance wheel ---------------- */
  balanceWheel = new THREE.Group();
  balanceWheel.name = nm('balance_wheel');
  balanceWheel.position.set(BAL.x, 0, BAL.z);

  const staffB = cylMesh('balance_staff', 0.2, 0.2, 4.4, matSteel, 14);
  staffB.position.y = 1.6;
  balanceWheel.add(staffB);

  const rimShape = new THREE.Shape();
  rimShape.absarc(0, 0, 5.0, 0, Math.PI * 2, false);
  addCircleHole(rimShape, 0, 0, 4.25);
  const rim = mkMesh('balance_rim', finishExtrude(rimShape, 0.44, 0.05), matGold);
  rim.position.y = H.balance;
  balanceWheel.add(rim);

  for (let s = -1; s <= 1; s += 2) {
    const arm = barMesh('balance_arm_' + (s > 0 ? 'a' : 'b'), 8.5, 0.5, 0.3, matGold);
    arm.position.set(s * -0.0, H.balance, 0);
    arm.rotation.y = s > 0 ? 0 : Math.PI;
    balanceWheel.add(arm);
  }
  /* one single crossing bar (real balances are mostly one arm + the rim) */
  const crossBar = barMesh('balance_crossing', 8.6, 0.55, 0.3, matGold);
  crossBar.position.y = H.balance;
  crossBar.rotation.y = 0;
  balanceWheel.add(crossBar);

  /* timing screws around the rim */
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2 + 0.2;
    const dir = new THREE.Vector3(Math.cos(a), 0, Math.sin(a));
    const sc = cylAlong('balance_screw_' + (i + 1), 0.26, 0.55, dir, matBlue, 12);
    sc.position.set(Math.cos(a) * 4.72, H.balance, Math.sin(a) * 4.72);
    balanceWheel.add(sc);
  }

  /* roller table + impulse jewel (engages the fork horns) */
  const roller = cylMesh('roller_table', 0.9, 0.9, 0.26, matSteel, 20);
  roller.position.y = 0.82;
  balanceWheel.add(roller);
  const imp = cylMesh('impulse_jewel', 0.13, 0.13, 0.5, matRuby, 10);
  imp.position.set(0.62, 1.02, 0);
  balanceWheel.add(imp);

  /* collet holding the inner end of the hairspring */
  const collet = cylMesh('hairspring_collet', 0.42, 0.42, 0.24, matBrass, 18);
  collet.position.y = H.hairspring;
  balanceWheel.add(collet);

  movementRoot.add(balanceWheel);
  register(balanceWheel, { radial: 1.0, lift: 4.0 });

  /* ---------------- hairspring: thin flat blued spiral ---------------- */
  hairspringGroup = new THREE.Group();
  hairspringGroup.name = nm('hairspring');
  hairspringGroup.position.set(BAL.x, 0, BAL.z);
  const hair = mkMesh('hairspring_spiral', spiralRibbon(0.78, 3.0, 11, 0.115, 0.07), matBlue);
  hair.position.y = H.hairspring;
  hair.rotation.y = -aBalanceOut;         // outer coil points at the stud
  hairspringGroup.add(hair);
  movementRoot.add(hairspringGroup);
  register(hairspringGroup, { radial: 1.2, lift: 7.5 });

  /* stud on the balance cock, holds the outer hairspring coil */
  const studPos: V2 = { x: BAL.x + Math.cos(aBalanceOut) * 3.0, z: BAL.z + Math.sin(aBalanceOut) * 3.0 };
  const stud = new THREE.Group();
  stud.name = nm('stud');
  stud.position.set(studPos.x, 0, studPos.z);
  const studBody = cylMesh('stud_body', 0.24, 0.24, 1.5, matSteel, 12);
  studBody.position.y = H.hairspring + 0.35;
  stud.add(studBody);
  const studCap = cylMesh('stud_cap', 0.34, 0.3, 0.22, matBrass, 12);
  studCap.position.y = H.hairspring + 1.05;
  stud.add(studCap);
  movementRoot.add(stud);
  register(stud, { radial: 1.2, lift: 8.5 });
}

/* ------------------------------------------------------------------ */
/* bridges, cock, jewels, chatons, screws                              */
/* ------------------------------------------------------------------ */

function bridgeBar(
  name: string, a: V2, b: V2, wid: number, thick: number, y: number,
  pivot: V2 | null, holes: V2[], mat: THREE.Material, bevel: number
): THREE.Group {
  const g = new THREE.Group();
  g.name = nm(name);
  const mid: V2 = { x: (a.x + b.x) / 2, z: (a.z + b.z) / 2 };
  const base = pivot ?? mid;
  g.position.set(base.x, y + thick / 2, base.z);
  const phi = Math.atan2(b.z - a.z, b.x - a.x);
  const len = Math.hypot(b.x - a.x, b.z - a.z);
  const shape = stadiumShape(len, wid);
  for (const h of holes) {
    const l = toLocal(h.x - mid.x, h.z - mid.z, phi);
    addCircleHole(shape, l.x, l.y, 0.75);
  }
  const m = mkMesh(name + '_body', finishExtrude(shape, thick, bevel), mat);
  m.position.set(mid.x - base.x, 0, mid.z - base.z);
  m.rotation.y = -phi;
  g.add(m);
  movementRoot.add(g);
  return g;
}

function ext(from: V2, to: V2, d: number): V2 {
  const dx = to.x - from.x, dz = to.z - from.z;
  const l = Math.hypot(dx, dz) || 1;
  return { x: to.x + (dx / l) * d, z: to.z + (dz / l) * d };
}

/* barrel bridge (carries the required engraving) */
{
  const far: V2 = { x: BAR.x + Math.cos(160 * DEG) * 8.0, z: BAR.z + Math.sin(160 * DEG) * 8.0 };
  const bb = bridgeBar('barrel_bridge', BAR, far, 5.0, H.bridgeT, H.bridgeHigh, BAR, [BAR], matBridge, 0.14);
  register(bb, { radial: 1.0, lift: 8.0 });

  /* engraved plate on the bridge */
  const phi = Math.atan2(far.z - BAR.z, far.x - BAR.x);
  const decGroup = new THREE.Group();
  decGroup.name = nm('barrel_bridge_engraving');
  const mid: V2 = { x: (BAR.x + far.x) / 2, z: (BAR.z + far.z) / 2 };
  decGroup.position.set(mid.x, H.bridgeHigh + H.bridgeT + 0.03, mid.z);
  decGroup.rotation.y = -phi;
  const dec = new THREE.Mesh(new THREE.PlaneGeometry(8.6, 2.3), decalMaterial(bridgeTextTex));
  dec.name = nm('barrel_bridge_engraving_plane');
  dec.rotation.x = -Math.PI / 2;
  decGroup.add(dec);
  bb.add(decGroup);
  decGroup.position.sub(bb.position);
}

/* train bridge (third + fourth pivots) */
const trainBridge = bridgeBar(
  'train_bridge', ext(THD, FTH, 1.6), ext(FTH, THD, 1.6), 2.9, H.bridgeT, H.bridgeHigh, THD, [THD, FTH], matBridge, 0.12
);
register(trainBridge, { radial: 1.0, lift: 8.0 });

/* escape bridge */
const escapeBridge = bridgeBar(
  'escape_bridge', ext(FTH, ESC, 1.6), ext(ESC, FTH, 1.8), 2.6, H.bridgeT, H.bridgeHigh, ESC, [ESC], matBridge, 0.12
);
register(escapeBridge, { radial: 1.0, lift: 8.0 });

/* pallet bridge */
{
  const a: V2 = { x: PAL.x + Math.cos(105 * DEG) * 0.2, z: PAL.z + Math.sin(105 * DEG) * 0.2 };
  const b: V2 = { x: PAL.x + Math.cos(105 * DEG) * 3.6, z: PAL.z + Math.sin(105 * DEG) * 3.6 };
  const pb = bridgeBar('pallet_bridge', a, b, 1.9, 0.7, H.bridgeLow, PAL, [PAL], matBridge, 0.1);
  register(pb, { radial: 1.0, lift: 5.0 });
}

/* balance cock (+ stud end, engraving) */
const balanceCock = (() => {
  const a: V2 = { x: BAL.x, z: BAL.z };
  const b: V2 = { x: BAL.x + Math.cos(aBalanceOut) * 7.6, z: BAL.z + Math.sin(aBalanceOut) * 7.6 };
  const ck = bridgeBar('balance_cock', a, b, 4.6, H.cockT, H.cockY, BAL, [BAL], matBridge, 0.13);
  register(ck, { radial: 1.0, lift: 9.0 });

  const phi = aBalanceOut;
  const mid: V2 = { x: (a.x + b.x) / 2, z: (a.z + b.z) / 2 };
  const decGroup = new THREE.Group();
  decGroup.name = nm('balance_cock_engraving');
  decGroup.position.set(mid.x - ck.position.x, H.cockY + H.cockT + 0.03 - ck.position.y, mid.z - ck.position.z);
  decGroup.rotation.y = -phi;
  const dec = new THREE.Mesh(new THREE.PlaneGeometry(5.2, 1.3), decalMaterial(cockTextTex));
  dec.name = nm('balance_cock_engraving_plane');
  dec.rotation.x = -Math.PI / 2;
  decGroup.add(dec);
  ck.add(decGroup);
  return ck;
})();

/* ---------------- 17 jewels + chatons ---------------- */

let jewelIndex = 0;
function addJewel(p: V2, y: number, chaton: boolean, lift: number): void {
  jewelIndex++;
  const n = 'jewel_' + String(jewelIndex);
  const j = cylMesh(n, 0.46, 0.5, 0.26, matRuby, 20);
  j.position.set(p.x, y, p.z);
  movementRoot.add(j);
  register(j, { radial: 0.9, lift });
  if (chaton) {
    const cn = 'chaton_' + String(chaton);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.62, 0.17, 10, 28), matGold);
    ring.name = nm(cn);
    ring.rotation.x = Math.PI / 2;
    ring.position.set(p.x, y - 0.06, p.z);
    ring.castShadow = true;
    movementRoot.add(ring);
    register(ring, { radial: 0.9, lift });
    if (chaton) jewelChatonCount++;
  }
}
let jewelChatonCount = 0;

const bridgeTopHigh = H.bridgeHigh + H.bridgeT + 0.05;
const cockTop = H.cockY + H.cockT + 0.05;
const palletBridgeTop = H.bridgeLow + 0.7 + 0.05;
const plateTopY = H.plateTop + 0.04;

/* lower jewels, sunk in the main plate */
addJewel(BAR, plateTopY, false, -5);
addJewel(CTR, plateTopY, false, -5);
addJewel(THD, plateTopY, false, -5);
addJewel(FTH, plateTopY, false, -5);
addJewel(ESC, plateTopY, false, -5);
addJewel(PAL, plateTopY, false, -5);
addJewel(BAL, plateTopY, false, -5);
addJewel(MIN, plateTopY, false, -5);
addJewel({ x: 7.8, z: 0 }, plateTopY, false, -5);
addJewel({ x: 11.5, z: 0 }, plateTopY, false, -5);
addJewel({ x: 15.5, z: 0 }, plateTopY, false, -5);
/* upper jewels, in chatons in the bridges and the balance cock */
addJewel(BAR, bridgeTopHigh, 1, 8.0);
addJewel(THD, bridgeTopHigh, 2, 8.0);
addJewel(FTH, bridgeTopHigh, 3, 8.0);
addJewel(ESC, bridgeTopHigh, 4, 8.0);
addJewel(PAL, palletBridgeTop, 5, 5.0);
addJewel(BAL, cockTop, 6, 9.0);

/* ---------------- blued screws ---------------- */

function addScrew(p: V2, y: number, lift: number, headR = 0.55): void {
  const idx = screwCount + 1;
  screwCount++;
  const g = new THREE.Group();
  g.name = nm('screw_' + String(idx));
  g.position.set(p.x, y, p.z);
  const head = cylMesh('screw_' + String(idx) + '_head', headR, headR * 0.94, 0.26, matBlue, 20);
  g.add(head);
  const slot = barMesh('screw_' + String(idx) + '_slot', headR * 1.85, 0.15, 0.1, matDark);
  slot.position.y = 0.12;
  slot.rotation.y = idx * 0.7;
  g.add(slot);
  movementRoot.add(g);
  register(g, { radial: 1.0, lift });
}
let screwCount = 0;

{
  const perp = 160 * DEG + Math.PI / 2;
  const off = (p: V2, d: number, a: number): V2 => ({ x: p.x + Math.cos(a) * d, z: p.z + Math.sin(a) * d });
  const farEnd: V2 = { x: BAR.x + Math.cos(160 * DEG) * 7.2, z: BAR.z + Math.sin(160 * DEG) * 7.2 };
  addScrew(off(farEnd, 1.5, perp), bridgeTopHigh, 8.0);
  addScrew(off(farEnd, -1.5, perp), bridgeTopHigh, 8.0);
  addScrew(off(BAR, 2.2, 160 * DEG), bridgeTopHigh, 8.0);
  addScrew(off(THD, -1.9, Math.atan2(FTH.z - THD.z, FTH.x - THD.x)), bridgeTopHigh, 8.0);
  addScrew(off(FTH, 2.0, Math.atan2(THD.z - FTH.z, THD.x - FTH.x)), bridgeTopHigh, 8.0);
  addScrew(off(ESC, -2.1, Math.atan2(FTH.z - ESC.z, FTH.x - ESC.x)), bridgeTopHigh, 8.0);
  addScrew({ x: PAL.x + Math.cos(105 * DEG) * 3.1, z: PAL.z + Math.sin(105 * DEG) * 3.1 }, palletBridgeTop, 5.0, 0.45);
  addScrew({ x: BAL.x + Math.cos(aBalanceOut) * 6.4, z: BAL.z + Math.sin(aBalanceOut) * 6.4 }, cockTop, 9.0);
  addScrew({ x: PLATE_C.x + 13.0, z: PLATE_C.z + 9.0 }, plateTopY, -5);
  addScrew({ x: PLATE_C.x - 12.0, z: PLATE_C.z - 12.0 }, plateTopY, -5);
}

/* ------------------------------------------------------------------ */
/* motion works (12:1) + hands                                         */
/* ------------------------------------------------------------------ */

let cannonPinion!: THREE.Group;
let minuteWheel!: THREE.Group;
let hourWheel!: THREE.Group;
let minuteHand!: THREE.Group;
let hourHand!: THREE.Group;
let secondHand!: THREE.Group;

{
  /* cannon pinion: toothed tube on the centre arbor */
  cannonPinion = new THREE.Group();
  cannonPinion.name = nm('cannon_pinion');
  cannonPinion.position.set(CTR.x, 0, CTR.z);
  const cTube = cylMesh('cannon_pinion_tube', 0.72, 0.72, 4.9, matBrass, 20);
  cTube.position.y = 2.7;
  cannonPinion.add(cTube);
  const cGear = mkMesh('cannon_pinion_teeth',
    finishExtrude(new THREE.Shape(gearOutline(12, CENTER.pinionRadius, MODULE)), 0.5, 0), matBrass);
  cGear.position.y = H.cannonGear;
  cannonPinion.add(cGear);
  movementRoot.add(cannonPinion);
  register(cannonPinion, { radial: 0.6, lift: 6.0 });

  /* minute wheel: compound - big gear on the cannon pinion, small gear on the hour wheel */
  minuteWheel = new THREE.Group();
  minuteWheel.name = nm('minute_wheel');
  minuteWheel.position.set(MIN.x, 0, MIN.z);
  const mBig = mkMesh('minute_wheel_teeth_big',
    finishExtrude(new THREE.Shape(gearOutline(36, 3.6, MODULE)), 0.42, 0), matSteel);
  mBig.position.y = H.cannonGear;
  minuteWheel.add(mBig);
  const mSmall = mkMesh('minute_wheel_teeth_small',
    finishExtrude(new THREE.Shape(gearOutline(16, 1.6, MODULE)), 0.42, 0), matSteel);
  mSmall.position.y = H.minuteSmall;
  minuteWheel.add(mSmall);
  const mArbor = cylMesh('minute_wheel_arbor', 0.22, 0.22, 3.6, matSteel, 12);
  mArbor.position.y = 1.9;
  minuteWheel.add(mArbor);
  movementRoot.add(minuteWheel);
  register(minuteWheel, { radial: 0.6, lift: 6.5 });

  /* hour wheel: coaxial tube with 32 teeth */
  hourWheel = new THREE.Group();
  hourWheel.name = nm('hour_wheel');
  hourWheel.position.set(CTR.x, 0, CTR.z);
  const hGear = mkMesh('hour_wheel_teeth',
    finishExtrude(new THREE.Shape(gearOutline(32, 3.2, MODULE)), 0.42, 0), matSteel);
  hGear.position.y = H.hourGear;
  hourWheel.add(hGear);
  const hShape = new THREE.Shape();
  hShape.absarc(0, 0, 1.05, 0, Math.PI * 2, false);
  addCircleHole(hShape, 0, 0, 0.78);
  const hTube = mkMesh('hour_wheel_tube', finishExtrude(hShape, H.hourTop - H.hourGear, 0), matBrass);
  hTube.position.y = (H.hourGear + H.hourTop) / 2;
  hourWheel.add(hTube);
  movementRoot.add(hourWheel);
  register(hourWheel, { radial: 0.6, lift: 7.0 });

  /* hands (thin, semi transparent so the mechanism stays readable) */
  const matHandBlue = new THREE.MeshPhysicalMaterial({
    color: 0x1e3f96, metalness: 1.0, roughness: 0.14, clearcoat: 0.8,
    transparent: true, opacity: 0.92, envMapIntensity: 1.3,
  });

  hourHand = new THREE.Group();
  hourHand.name = nm('hour_hand');
  hourHand.position.set(CTR.x, H.hourHand, CTR.z);
  const hh = barMesh('hour_hand_blade', 5.4, 0.66, 0.12, matHandBlue);
  placeBar(hh, { x: -0.9, z: 0 }, { x: 4.5, z: 0 }, 0);
  hourHand.add(hh);
  const hHub = cylMesh('hour_hand_hub', 0.5, 0.5, 0.2, matHandBlue, 16);
  hourHand.add(hHub);
  movementRoot.add(hourHand);
  register(hourHand, { radial: 0.7, lift: 10.0 });

  minuteHand = new THREE.Group();
  minuteHand.name = nm('minute_hand');
  minuteHand.position.set(CTR.x, H.minuteHand, CTR.z);
  const mh = barMesh('minute_hand_blade', 7.9, 0.52, 0.12, matHandBlue);
  placeBar(mh, { x: -1.3, z: 0 }, { x: 6.6, z: 0 }, 0);
  minuteHand.add(mh);
  const mHub = cylMesh('minute_hand_hub', 0.44, 0.44, 0.2, matHandBlue, 16);
  minuteHand.add(mHub);
  movementRoot.add(minuteHand);
  register(minuteHand, { radial: 0.7, lift: 10.5 });

  /* small seconds, carried by the fourth wheel */
  secondHand = new THREE.Group();
  secondHand.name = nm('second_hand');
  secondHand.position.set(FTH.x, H.secondHand, FTH.z);
  const sh = barMesh('second_hand_blade', 3.3, 0.24, 0.1, matHandBlue);
  placeBar(sh, { x: -0.8, z: 0 }, { x: 2.5, z: 0 }, 0);
  secondHand.add(sh);
  const sHub = cylMesh('second_hand_hub', 0.3, 0.3, 0.18, matHandBlue, 14);
  secondHand.add(sHub);
  const sArbor = cylMesh('fourth_arbor_extension', 0.14, 0.14, 1.0, matSteel, 10);
  sArbor.position.y = -0.5;
  secondHand.add(sArbor);
  movementRoot.add(secondHand);
  register(secondHand, { radial: 0.9, lift: 10.0 });
}

/* ------------------------------------------------------------------ */
/* keyless works: crown, stem, setting lever, winding pinion          */
/* ------------------------------------------------------------------ */

{
  const stemDir = new THREE.Vector3(1, 0, 0);

  const crown = new THREE.Group();
  crown.name = nm('crown');
  crown.position.set(21.6, 0.85, 0);
  const knurlShape = new THREE.Shape(gearOutline(46, 2.55, 0.13));
  addCircleHole(knurlShape, 0, 0, 0.5);
  const knurl = mkMesh('crown_knurl', finishExtrude(knurlShape, 2.0, 0.06), matBrass);
  knurl.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), stemDir);
  crown.add(knurl);
  const cap = cylMesh('crown_cap', 2.2, 1.5, 0.5, matBrass, 32);
  cap.position.x = 1.15;
  cap.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), stemDir);
  crown.add(cap);
  const tube = cylMesh('crown_tube', 0.9, 0.9, 0.9, matBrass, 20);
  tube.position.x = -1.3;
  tube.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), stemDir);
  crown.add(tube);
  movementRoot.add(crown);
  register(crown, { radial: 1.4, lift: 2.0 });

  const stem = cylAlong('stem', 0.55, 12.5, stemDir, matSteel, 18);
  stem.position.set(14.4, 0.85, 0);
  movementRoot.add(stem);
  register(stem, { radial: 1.3, lift: 2.5 });

  const windingPinion = buildPinion('winding_pinion', 10, 0.85, 0.16, 0.5, matSteel);
  windingPinion.position.set(7.8, 0.85, 0);
  movementRoot.add(windingPinion);
  register(windingPinion, { radial: 1.0, lift: 2.5 });

  const settingLever = new THREE.Group();
  settingLever.name = nm('setting_lever');
  settingLever.position.set(9.0, 0.5, 1.6);
  const sl = barMesh('setting_lever_blade', 4.4, 0.95, 0.22, matSteel);
  sl.rotation.y = -0.5;
  settingLever.add(sl);
  const slFork = barMesh('setting_lever_fork', 1.0, 1.3, 0.22, matSteel);
  slFork.position.set(-2.1, 0, 1.0);
  slFork.rotation.y = -0.5;
  settingLever.add(slFork);
  movementRoot.add(settingLever);
  register(settingLever, { radial: 1.0, lift: 2.0 });

  const yoke = barMesh('setting_yoke', 2.6, 0.4, 0.18, matSteel);
  yoke.position.set(11.5, 0.5, -1.2);
  yoke.rotation.y = 0.9;
  yoke.name = nm('setting_yoke');
  movementRoot.add(yoke);
  register(yoke, { radial: 1.0, lift: 2.0 });
}

/* ------------------------------------------------------------------ */
/* simulation clock                                                    */
/* ------------------------------------------------------------------ */

let simT = 0;

function state(): WatchState {
  const t = simT;
  const k = Math.floor(BEATS_PER_SEC * t);
  const tau = k / BEATS_PER_SEC;
  const parity = ((k % 2) + 2) % 2;
  const balance = BAL_AMPLITUDE * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (parity === 0 ? 1 : -1);
  const escape = (-k * 2 * Math.PI) / 30;
  const fourth = (2 * Math.PI * tau) / 60;
  const third = -fourth * FOURTH.pinion / THIRD.teeth;
  const center = (2 * Math.PI * tau) / 3600;
  const barrel = -center * CENTER.pinion / BARREL.teeth;
  return {
    t, balance, pallet, escape, fourth, third, center, barrel,
    second: fourth, minute: center, hour: center / 12,
  };
}

function step(dt: number): void {
  if (!Number.isFinite(dt)) return;
  simT += dt;
}

function reset(): void {
  simT = 0;
  updateMechanism(state());
}

function updateMechanism(s: WatchState): void {
  barrelGroup.rotation.y = s.barrel;
  mainspringGroup.rotation.y = s.barrel * 0.35;
  centerNode.group.rotation.y = s.center;
  centerNode.pinion.rotation.y = s.center;
  thirdNode.group.rotation.y = s.third;
  thirdNode.pinion.rotation.y = s.third;
  fourthNode.group.rotation.y = s.fourth;
  fourthNode.pinion.rotation.y = s.fourth;
  escapeWheel.rotation.y = s.escape;
  escapePinion.rotation.y = s.escape;

  palletFork.rotation.y = -aPalletToEscape + s.pallet;
  balanceWheel.rotation.y = s.balance;

  /* hairspring breathes with the balance, outer coil pinned to the stud */
  hairspringGroup.rotation.y = -aBalanceOut + s.balance * 0.32;
  const breathe = 1 + 0.07 * (s.balance / BAL_AMPLITUDE);
  hairspringGroup.scale.set(breathe, 1, breathe);

  cannonPinion.rotation.y = s.minute;
  minuteWheel.rotation.y = -s.minute * (CENTER.pinion / 36);
  hourWheel.rotation.y = s.hour;

  minuteHand.rotation.y = s.minute;
  hourHand.rotation.y = s.hour;
  secondHand.rotation.y = s.second;
}

/* ------------------------------------------------------------------ */
/* labels (DOM)                                                        */
/* ------------------------------------------------------------------ */

interface LabelRec { el: HTMLDivElement; obj: THREE.Object3D; dy: number }
const labelRecs: LabelRec[] = [];
let labelsOn = true;

const labelHost = document.createElement('div');
labelHost.style.cssText =
  'position:fixed;left:0;top:0;right:0;bottom:0;pointer-events:none;overflow:hidden;' +
  'font:11px/1.25 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;';
document.body.appendChild(labelHost);

function addLabel(obj: THREE.Object3D, text: string, dy = 1.6): void {
  const el = document.createElement('div');
  el.textContent = text;
  el.style.cssText =
    'position:absolute;transform:translate(-50%,-50%);white-space:nowrap;color:#eaf0f8;' +
    'background:rgba(6,9,14,0.55);border:1px solid rgba(170,195,235,0.28);' +
    'padding:2px 6px;border-radius:4px;letter-spacing:0.4px;';
  labelHost.appendChild(el);
  labelRecs.push({ el, obj, dy });
}

function findPart(n: string): THREE.Object3D {
  const o = scene.getObjectByName(n);
  return o ?? movementRoot;
}

addLabel(findPart('mainspring_barrel'), 'mainspring barrel 72t', 2.6);
addLabel(findPart('mainspring'), 'mainspring', 2.2);
addLabel(findPart('ratchet_wheel'), 'ratchet wheel', 1.4);
addLabel(findPart('click'), 'click', 1.2);
addLabel(findPart('center_wheel'), 'centre wheel 80t / 1 h', 1.4);
addLabel(findPart('third_wheel'), 'third wheel 75t', 1.4);
addLabel(findPart('fourth_wheel'), 'fourth wheel 80t / 1 min', 1.4);
addLabel(findPart('escape_wheel'), 'escape wheel 15t', 1.4);
addLabel(findPart('pallet_fork'), 'pallet fork', 1.2);
addLabel(findPart('balance_wheel'), 'balance 2.5 Hz', 3.2);
addLabel(findPart('hairspring'), 'hairspring', 1.6);
addLabel(findPart('balance_cock'), 'balance cock', 1.6);
addLabel(findPart('stud'), 'stud', 1.0);
addLabel(findPart('barrel_bridge'), 'barrel bridge (cotes de Geneve)', 1.4);
addLabel(findPart('train_bridge'), 'train bridge', 1.2);
addLabel(findPart('main_plate'), 'main plate (perlage)', 1.0);
addLabel(findPart('cannon_pinion'), 'cannon pinion', 1.6);
addLabel(findPart('minute_wheel'), 'minute wheel', 1.4);
addLabel(findPart('hour_wheel'), 'hour wheel (12:1)', 1.6);
addLabel(findPart('crown'), 'crown', 1.4);
addLabel(findPart('setting_lever'), 'setting lever', 1.0);
addLabel(findPart('second_hand'), 'small seconds', 1.0);

const projV = new THREE.Vector3();
function updateLabels(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  for (const r of labelRecs) {
    if (!labelsOn) {
      r.el.style.display = 'none';
      continue;
    }
    r.obj.getWorldPosition(projV);
    projV.y += r.dy;
    projV.project(camera);
    if (projV.z > 1 || projV.z < -1) {
      r.el.style.display = 'none';
      continue;
    }
    r.el.style.display = 'block';
    r.el.style.left = String((projV.x * 0.5 + 0.5) * w) + 'px';
    r.el.style.top = String((-projV.y * 0.5 + 0.5) * h) + 'px';
  }
}

/* ------------------------------------------------------------------ */
/* UI                                                                  */
/* ------------------------------------------------------------------ */

const ui = document.createElement('div');
ui.style.cssText =
  'position:fixed;left:12px;bottom:12px;display:flex;gap:6px;flex-wrap:wrap;' +
  'font:12px ui-monospace,monospace;pointer-events:auto;';
document.body.appendChild(ui);

function makeButton(text: string): HTMLButtonElement {
  const b = document.createElement('button');
  b.textContent = text;
  b.style.cssText =
    'background:rgba(10,14,20,0.72);color:#dce6f5;border:1px solid rgba(160,190,235,0.3);' +
    'border-radius:5px;padding:5px 9px;cursor:pointer;';
  ui.appendChild(b);
  return b;
}
const btnExplode = makeButton('explode (E)');
const btnPause = makeButton('pause (Space)');
const btnReset = makeButton('reset (R)');
const btnLabels = makeButton('labels (L)');

const readout = document.createElement('div');
readout.style.cssText =
  'position:fixed;right:12px;top:10px;color:#cfe0f7;background:rgba(6,9,14,0.5);' +
  'border:1px solid rgba(160,190,235,0.22);border-radius:5px;padding:6px 9px;' +
  'font:11px/1.5 ui-monospace,monospace;pointer-events:none;white-space:pre;';
document.body.appendChild(readout);

btnExplode.addEventListener('click', () => animateExplode(explodeTarget > 0.5 ? 0 : 1));
btnPause.addEventListener('click', () => { watch.paused = !watch.paused; });
btnReset.addEventListener('click', () => reset());
btnLabels.addEventListener('click', () => { labelsOn = !labelsOn; });

window.addEventListener('keydown', (e: KeyboardEvent) => {
  const k = e.key.toLowerCase();
  if (k === 'e') animateExplode(explodeTarget > 0.5 ? 0 : 1);
  else if (k === ' ') { e.preventDefault(); watch.paused = !watch.paused; }
  else if (k === 'r') reset();
  else if (k === 'l') labelsOn = !labelsOn;
});

/* ------------------------------------------------------------------ */
/* post processing: subtle macro depth of field                        */
/* ------------------------------------------------------------------ */

let composer: EffectComposer | null = null;
let composerOK = true;
let bokehPass: BokehPass | null = null;

try {
  const c = new EffectComposer(renderer);
  c.addPass(new RenderPass(scene, camera));
  const bp = new BokehPass(scene, camera, { focus: 55, aperture: 0.00035, maxblur: 0.006 });
  c.addPass(bp);
  c.addPass(new OutputPass());
  c.setSize(window.innerWidth, window.innerHeight);
  composer = c;
  bokehPass = bp;
} catch (err) {
  composer = null;
  composerOK = false;
}

function renderFrame(): void {
  if (composer && composerOK) {
    try {
      composer.render();
      return;
    } catch (err) {
      composerOK = false;
    }
  }
  renderer.render(scene, camera);
}

function setBokehFocus(): void {
  if (!bokehPass) return;
  const anyPass = bokehPass as unknown as { uniforms?: Record<string, { value: number }>; materialBokeh?: { uniforms: Record<string, { value: number }> } };
  const u = anyPass.uniforms ?? anyPass.materialBokeh?.uniforms;
  if (u && u['focus']) u['focus'].value = camera.position.distanceTo(controls.target);
}

/* ------------------------------------------------------------------ */
/* resize                                                              */
/* ------------------------------------------------------------------ */

window.addEventListener('resize', () => {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  if (composer) composer.setSize(w, h);
});

/* ------------------------------------------------------------------ */
/* public API                                                          */
/* ------------------------------------------------------------------ */

interface WatchAPI {
  parts: THREE.Object3D[];
  paused: boolean;
  readonly t: number;
  reset(): void;
  step(dt: number): void;
  state(): WatchState;
  explode(f: number): void;
  readonly explodeAmount: number;
  train: Record<string, GearSpec>;
}

const watch: WatchAPI = {
  parts,
  paused: false,
  get t(): number { return simT; },
  reset,
  step,
  state,
  explode,
  get explodeAmount(): number { return explodeValue; },
  train: { barrel: BARREL, center: CENTER, third: THIRD, fourth: FOURTH, escape: ESCAPE },
};

(window as unknown as Record<string, unknown>).__scene = scene;
(window as unknown as Record<string, unknown>).__camera = camera;
(window as unknown as Record<string, unknown>).__renderer = renderer;
(window as unknown as Record<string, unknown>).__watch = watch;

/* ------------------------------------------------------------------ */
/* render loop                                                         */
/* ------------------------------------------------------------------ */

const clock = new THREE.Clock();
let firstFrame = true;
let readoutTimer = 0;

updateMechanism(state());
applyExplode();

renderer.setAnimationLoop(() => {
  const dt = clock.getDelta();
  const elapsed = clock.elapsedTime;

  if (!watch.paused) step(Math.min(dt, 1 / 30));

  if (explodeAnimating) {
    const diff = explodeTarget - explodeValue;
    const dir = Math.sign(diff);
    if (dir === 0 || Math.abs(diff) < 1e-4) {
      explodeValue = explodeTarget;
      explodeAnimating = false;
    } else {
      explodeValue += dir * (dt / 1.1);
      if ((dir > 0 && explodeValue > explodeTarget) || (dir < 0 && explodeValue < explodeTarget)) {
        explodeValue = explodeTarget;
        explodeAnimating = false;
      }
    }
    applyExplode();
  }

  updateMechanism(state());
  controls.update();
  setBokehFocus();
  updateLabels();

  readoutTimer += dt;
  if (readoutTimer > 0.12) {
    readoutTimer = 0;
    const s = state();
    const beats = Math.floor(BEATS_PER_SEC * simT);
    readout.textContent =
      'UNITAS 6497-1  17 jewels  18000 A/h\n' +
      't            ' + simT.toFixed(2) + ' s\n' +
      'beats        ' + String(beats) + '  (' + (beats % 2 === 0 ? 'right' : 'left') + ' pallet)\n' +
      'escape       ' + ((s.escape / DEG) % 360).toFixed(1) + ' deg\n' +
      'balance      ' + (s.balance / DEG).toFixed(1) + ' deg\n' +
      'fourth       ' + ((s.fourth / DEG) % 360).toFixed(2) + ' deg\n' +
      'centre       ' + ((s.center / DEG) % 360).toFixed(4) + ' deg\n' +
      'explode      ' + explodeValue.toFixed(2) + (watch.paused ? '   [PAUSED]' : '');
  }

  renderFrame();

  if (firstFrame) {
    firstFrame = false;
    (window as unknown as Record<string, unknown>).__ready = true;
  }
  void elapsed;
});
```