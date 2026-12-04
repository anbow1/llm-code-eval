```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

/* =========================================================================
   ETA / Unitas 6497-1 — hand wound, 18 000 A/h, Swiss lever, 15-tooth escape
   1 unit = 1 mm, movement lies in the x-z plane, all wheel axes along +y
   ========================================================================= */

const TWO_PI = Math.PI * 2;
const MODULE = 0.1;

/* ------------------------------------------------------------------ maths */
function mod2pi(x: number): number {
  const r = x % TWO_PI;
  return r < 0 ? r + TWO_PI : r;
}
function polarXZ(x0: number, z0: number, ang: number, d: number): { x: number; z: number } {
  return { x: x0 + Math.cos(ang) * d, z: z0 + Math.sin(ang) * d };
}

/* --------------------------------------------------------------- renderer */
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.style.margin = '0px';
document.body.style.background = '#05060a';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x08090c);

const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.4, 600);
camera.position.set(5.5, 33, 34);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 1.4, 0.5);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 12;
controls.maxDistance = 130;
controls.maxPolarAngle = Math.PI * 0.495;
controls.update();

/* ---------------------------------------------------------- environment */
const pmrem = new THREE.PMREMGenerator(renderer);
pmrem.compileEquirectangularShader();
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
scene.environment = envRT.texture;

/* ---------------------------------------------------------------- lights */
const keyLight = new THREE.DirectionalLight(0xfff2e0, 3.1);
keyLight.position.set(20, 34, 16);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.left = -26;
keyLight.shadow.camera.right = 26;
keyLight.shadow.camera.top = 26;
keyLight.shadow.camera.bottom = -26;
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 110;
keyLight.shadow.bias = -0.0006;
keyLight.shadow.radius = 3;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0x9db4ff, 0.85);
fillLight.position.set(-24, 16, -12);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffd9a8, 1.6);
rimLight.position.set(-6, 10, -30);
scene.add(rimLight);

const ambLight = new THREE.HemisphereLight(0x39435c, 0x0a0b0e, 0.55);
scene.add(ambLight);

/* ------------------------------------------------------- canvas textures */
interface CanvasCtx { canvas: HTMLCanvasElement; ctx: CanvasRenderingContext2D; }
function canvas2d(w: number, h: number): CanvasCtx {
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D context unavailable');
  return { canvas, ctx };
}

function perlageTexture(): THREE.CanvasTexture {
  const S = 512;
  const { canvas, ctx } = canvas2d(S, S);
  ctx.fillStyle = '#9a9ea4';
  ctx.fillRect(0, 0, S, S);
  const r = 38;
  const stepX = r * 1.32;
  const stepY = r * 1.14;
  let row = 0;
  for (let y = -r; y < S + r; y += stepY, row++) {
    const off = (row % 2) * stepX * 0.5;
    for (let x = -r + off; x < S + r; x += stepX) {
      const g = ctx.createRadialGradient(x - r * 0.35, y - r * 0.35, r * 0.08, x, y, r);
      g.addColorStop(0.0, 'rgba(245,248,251,0.95)');
      g.addColorStop(0.45, 'rgba(190,196,203,0.85)');
      g.addColorStop(0.85, 'rgba(120,126,134,0.75)');
      g.addColorStop(1.0, 'rgba(80,85,92,0.55)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, TWO_PI);
      ctx.fill();
    }
  }
  ctx.globalAlpha = 0.16;
  for (let i = 0; i < 260; i++) {
    ctx.strokeStyle = i % 2 === 0 ? '#ffffff' : '#4a4f56';
    ctx.lineWidth = 1;
    ctx.beginPath();
    const cx = Math.random() * S;
    const cy = Math.random() * S;
    const rr = 6 + Math.random() * 22;
    ctx.arc(cx, cy, rr, Math.random() * TWO_PI, Math.random() * TWO_PI);
    ctx.stroke();
  }
  ctx.globalAlpha = 1;
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

function genevaTexture(): THREE.CanvasTexture {
  const S = 1024;
  const { canvas, ctx } = canvas2d(S, S);
  ctx.fillStyle = '#a5abb3';
  ctx.fillRect(0, 0, S, S);
  ctx.save();
  ctx.translate(S / 2, S / 2);
  ctx.rotate(-Math.PI / 7);
  ctx.translate(-S / 2, -S / 2);
  const band = 104;
  for (let x = -S * 1.6; x < S * 1.6; x += band) {
    const g = ctx.createLinearGradient(x, 0, x + band, 0);
    g.addColorStop(0.0, '#575d66');
    g.addColorStop(0.14, '#b7bdc6');
    g.addColorStop(0.28, '#f2f5f9');
    g.addColorStop(0.48, '#c3c9d2');
    g.addColorStop(0.72, '#7c828b');
    g.addColorStop(0.9, '#5c626a');
    g.addColorStop(1.0, '#575d66');
    ctx.fillStyle = g;
    ctx.fillRect(x, -S * 2, band, S * 4);
  }
  ctx.globalAlpha = 0.14;
  for (let i = 0; i < 300; i++) {
    ctx.strokeStyle = i % 2 === 0 ? '#ffffff' : '#31363d';
    ctx.lineWidth = 1;
    ctx.beginPath();
    const y = Math.random() * S * 3 - S;
    ctx.moveTo(-S, y);
    ctx.lineTo(S * 2, y + Math.random() * 6 - 3);
    ctx.stroke();
  }
  ctx.globalAlpha = 1;
  ctx.restore();
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

function engravingTexture(text: string): THREE.CanvasTexture {
  const W = 1024;
  const H = 256;
  const { canvas, ctx } = canvas2d(W, H);
  ctx.clearRect(0, 0, W, H);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = '600 96px "Helvetica Neue", Helvetica, Arial, sans-serif';
  ctx.fillStyle = 'rgba(255,255,255,1)';
  ctx.fillText(text, W / 2, H / 2);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

/* --------------------------------------------------------------- materials */
const texPerlage = perlageTexture();
texPerlage.repeat.set(3, 3);
const texGeneva = genevaTexture();
texGeneva.repeat.set(0.1, 0.1);

const matPlate = new THREE.MeshPhysicalMaterial({
  color: 0xc9a95c,
  metalness: 1.0,
  roughness: 0.36,
  map: texPerlage,
  roughnessMap: texPerlage,
  clearcoat: 0.25,
  clearcoatRoughness: 0.45,
  envMapIntensity: 1.15,
});

const matBridge = new THREE.MeshPhysicalMaterial({
  color: 0xd3d7dd,
  metalness: 1.0,
  roughness: 0.24,
  map: texGeneva,
  roughnessMap: texGeneva,
  clearcoat: 0.4,
  clearcoatRoughness: 0.22,
  envMapIntensity: 1.25,
});

const matSteel = new THREE.MeshPhysicalMaterial({
  color: 0xe9edf3, metalness: 1.0, roughness: 0.15,
  clearcoat: 0.45, clearcoatRoughness: 0.1, envMapIntensity: 1.35,
});

const matSteelDark = new THREE.MeshPhysicalMaterial({
  color: 0x9aa1aa, metalness: 1.0, roughness: 0.32, envMapIntensity: 1.0,
});

const matGilt = new THREE.MeshPhysicalMaterial({
  color: 0xd9b25e, metalness: 1.0, roughness: 0.28,
  clearcoat: 0.35, clearcoatRoughness: 0.2, envMapIntensity: 1.2,
});

const matBrass = new THREE.MeshPhysicalMaterial({
  color: 0xc9973c, metalness: 1.0, roughness: 0.3, envMapIntensity: 1.15,
});

const matBlued = new THREE.MeshPhysicalMaterial({
  color: 0x1e4f9e, metalness: 1.0, roughness: 0.22,
  clearcoat: 0.6, clearcoatRoughness: 0.12, envMapIntensity: 1.3,
});

const matRuby = new THREE.MeshPhysicalMaterial({
  color: 0xb31235, metalness: 0.0, roughness: 0.05,
  transmission: 0.55, thickness: 0.7, ior: 1.76,
  transparent: true, clearcoat: 1.0, clearcoatRoughness: 0.03,
  emissive: 0x3a0410, emissiveIntensity: 0.5, envMapIntensity: 1.6,
});

const matGold = new THREE.MeshPhysicalMaterial({
  color: 0xe0b648, metalness: 1.0, roughness: 0.22, envMapIntensity: 1.3,
});

const matSpring = new THREE.MeshPhysicalMaterial({
  color: 0x36414f, metalness: 1.0, roughness: 0.35, side: THREE.DoubleSide,
  clearcoat: 0.3, envMapIntensity: 0.9,
});

const matHairspring = new THREE.MeshPhysicalMaterial({
  color: 0x2b5aa8, metalness: 1.0, roughness: 0.25, side: THREE.DoubleSide,
  clearcoat: 0.6, clearcoatRoughness: 0.15, envMapIntensity: 1.2,
});

const matEngrave = new THREE.MeshStandardMaterial({
  map: engravingTexture('UNITAS 6497 · 17 JEWELS · SWISS MADE'),
  color: 0x2a2c30, transparent: true, roughness: 0.55, metalness: 0.4,
  polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
  depthWrite: false,
});

/* ------------------------------------------------------- geometry helpers */
function gearOutlinePoints(teeth: number, module: number): THREE.Vector2[] {
  const rPitch = (module * teeth) / 2;
  const rTip = rPitch + module * 0.92;
  const rRoot = Math.max(module * 1.2, rPitch - module * 1.08);
  const step = TWO_PI / teeth;
  const per = 9;
  const total = teeth * per;
  const pts: THREE.Vector2[] = [];
  for (let i = 0; i < total; i++) {
    const a = (i / total) * TWO_PI;
    const f = (a / step) % 1;
    const t = Math.min(f, 1 - f);
    let r: number;
    if (t < 0.11) {
      r = rTip;
    } else if (t < 0.3) {
      r = rTip + (rRoot - rTip) * ((t - 0.11) / 0.19);
    } else {
      r = rRoot;
    }
    pts.push(new THREE.Vector2(Math.cos(a) * r, Math.sin(a) * r));
  }
  return pts;
}

function crossingHoles(rOuter: number, rInner: number, count: number, gap: number): THREE.Path[] {
  const paths: THREE.Path[] = [];
  const pitch = TWO_PI / count;
  const slot = pitch - gap;
  for (let i = 0; i < count; i++) {
    const a0 = i * pitch + gap * 0.5;
    const a1 = a0 + slot;
    const p = new THREE.Path();
    p.absarc(0, 0, rOuter, a0, a1, false);
    p.absarc(0, 0, rInner, a1, a0, true);
    p.closePath();
    paths.push(p);
  }
  return paths;
}

interface GearOpts {
  spokes?: number;
  hub?: number;
  rimInner?: number;
  centerHole?: number;
  bevel?: number;
}

function extrudeFlat(shape: THREE.Shape | THREE.Shape[], depth: number, bevel: number): THREE.BufferGeometry {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth,
    bevelEnabled: bevel > 0,
    bevelThickness: bevel,
    bevelSize: bevel,
    bevelSegments: 3,
    curveSegments: 14,
    steps: 1,
  });
  geo.rotateX(Math.PI / 2);
  geo.translate(0, depth / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

function gearGeometry(teeth: number, module: number, depth: number, opts: GearOpts = {}): THREE.BufferGeometry {
  const pts = gearOutlinePoints(teeth, module);
  const shape = new THREE.Shape(pts);
  const rPitch = (module * teeth) / 2;
  const rRoot = Math.max(module * 1.2, rPitch - module * 1.08);
  const spokes = opts.spokes ?? 0;
  if (spokes > 0) {
    const hub = opts.hub ?? Math.max(0.3, rPitch * 0.26);
    const rimInner = opts.rimInner ?? Math.max(hub + 0.18, rRoot - Math.max(0.22, rPitch * 0.17));
    const holes = crossingHoles(rimInner, hub, spokes, (TWO_PI / spokes) * 0.34);
    for (const h of holes) shape.holes.push(h);
    const bore = new THREE.Path();
    bore.absarc(0, 0, Math.max(0.12, hub * 0.5), 0, TWO_PI, true);
    shape.holes.push(bore);
  } else {
    const boreR = opts.centerHole ?? 0;
    if (boreR > 0) {
      const bore = new THREE.Path();
      bore.absarc(0, 0, boreR, 0, TWO_PI, true);
      shape.holes.push(bore);
    }
  }
  return extrudeFlat(shape, depth, opts.bevel ?? 0.025);
}

function armShape(
  x0: number, z0: number, x1: number, z1: number,
  w0: number, w1: number, bulge: number
): THREE.Shape {
  const N = 22;
  const dx = x1 - x0;
  const dz = z1 - z0;
  const len = Math.hypot(dx, dz) || 1;
  const nx = -dz / len;
  const nz = dx / len;
  const cx = (x0 + x1) / 2 + nx * bulge;
  const cz = (z0 + z1) / 2 + nz * bulge;
  const left: THREE.Vector2[] = [];
  const right: THREE.Vector2[] = [];
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    const it = 1 - t;
    const px = it * it * x0 + 2 * it * t * cx + t * t * x1;
    const pz = it * it * z0 + 2 * it * t * cz + t * t * z1;
    const tx = 2 * it * (cx - x0) + 2 * t * (x1 - cx);
    const tz = 2 * it * (cz - z0) + 2 * t * (z1 - cz);
    const tl = Math.hypot(tx, tz) || 1;
    const ux = -tz / tl;
    const uz = tx / tl;
    const w = (w0 + (w1 - w0) * t) / 2;
    left.push(new THREE.Vector2(px + ux * w, pz + uz * w));
    right.push(new THREE.Vector2(px - ux * w, pz - uz * w));
  }
  const pts: THREE.Vector2[] = [];
  for (const p of left) pts.push(p);
  for (let i = right.length - 1; i >= 0; i--) pts.push(right[i]);
  return new THREE.Shape(pts);
}

function spiralRibbon(
  turns: number, r0: number, r1: number,
  width: number, height: number, segsPerTurn: number
): THREE.BufferGeometry {
  const total = Math.max(8, Math.round(turns * segsPerTurn));
  const pts: THREE.Vector3[] = [];
  for (let i = 0; i <= total; i++) {
    const t = i / total;
    const a = t * turns * TWO_PI;
    const r = r0 + (r1 - r0) * t;
    pts.push(new THREE.Vector3(Math.cos(a) * r, 0, Math.sin(a) * r));
  }
  const positions: number[] = [];
  const hw = width / 2;
  const hh = height / 2;
  for (let i = 0; i <= total; i++) {
    const p = pts[i];
    const prev = pts[Math.max(0, i - 1)];
    const next = pts[Math.min(total, i + 1)];
    const tx = next.x - prev.x;
    const tz = next.z - prev.z;
    const tl = Math.hypot(tx, tz) || 1;
    const nx = -tz / tl;
    const nz = tx / tl;
    positions.push(p.x + nx * hw, hh, p.z + nz * hw);
    positions.push(p.x - nx * hw, hh, p.z - nz * hw);
    positions.push(p.x - nx * hw, -hh, p.z - nz * hw);
    positions.push(p.x + nx * hw, -hh, p.z + nz * hw);
  }
  const indices: number[] = [];
  for (let i = 0; i < total; i++) {
    const a = i * 4;
    const b = (i + 1) * 4;
    for (let j = 0; j < 4; j++) {
      const j2 = (j + 1) % 4;
      indices.push(a + j, b + j, b + j2);
      indices.push(a + j, b + j2, a + j2);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

/* --------------------------------------------------------------- registry */
const parts: THREE.Object3D[] = [];

type RotKey =
  | 'balance' | 'pallet' | 'escape' | 'fourth' | 'third'
  | 'center' | 'barrel' | 'second' | 'minute' | 'hour';

interface Rotator { obj: THREE.Object3D; alpha: number; key: RotKey; }
const rotators: Rotator[] = [];

function addPart(obj: THREE.Object3D, name: string, x: number, y: number, z: number): THREE.Object3D {
  obj.name = name;
  obj.position.set(x, y, z);
  obj.userData.basePos = new THREE.Vector3(x, y, z);
  obj.traverse((o: THREE.Object3D) => {
    const m = o as THREE.Mesh;
    if ((m as unknown as { isMesh?: boolean }).isMesh) {
      m.castShadow = true;
      m.receiveShadow = true;
    }
  });
  scene.add(obj);
  parts.push(obj);
  return obj;
}

function addRotator(obj: THREE.Object3D, alpha: number, key: RotKey): void {
  rotators.push({ obj, alpha, key });
  obj.rotation.y = -alpha;
}

function mesh(geo: THREE.BufferGeometry, mat: THREE.Material): THREE.Mesh {
  return new THREE.Mesh(geo, mat);
}

/* -------------------------------------------------------------- movement */
const DEG = Math.PI / 180;

// --- train definition (one module, radius = module * teeth / 2)
const TRAIN = {
  barrel: { teeth: 72, pinion: 0, radius: 3.6, pinionRadius: 0 },
  center: { teeth: 80, pinion: 12, radius: 4.0, pinionRadius: 0.6 },
  third: { teeth: 75, pinion: 10, radius: 3.75, pinionRadius: 0.5 },
  fourth: { teeth: 80, pinion: 10, radius: 4.0, pinionRadius: 0.5 },
  escape: { teeth: 15, pinion: 8, radius: 0.75, pinionRadius: 0.4 },
};

// --- layout (distances = wheel radius + pinion radius of the driven wheel)
const dirBarrel = 215 * DEG;
const dirThird = -22 * DEG;
const dirFourth = 38 * DEG;
const dirEscape = 105 * DEG;

const pCenter = { x: 0, z: 0 };
const pBarrel = polarXZ(0, 0, dirBarrel, TRAIN.barrel.radius + TRAIN.center.pinionRadius); // 4.20
const pThird = polarXZ(0, 0, dirThird, TRAIN.center.radius + TRAIN.third.pinionRadius); // 4.50
const pFourth = polarXZ(pThird.x, pThird.z, dirFourth, TRAIN.third.radius + TRAIN.fourth.pinionRadius); // 4.25
const pEscape = polarXZ(pFourth.x, pFourth.z, dirEscape, TRAIN.fourth.radius + TRAIN.escape.pinionRadius); // 4.40
const pBalance = { x: 1.0, z: 8.2 };
const pFork = { x: (pEscape.x + pBalance.x) / 2, z: (pEscape.z + pBalance.z) / 2 };

// --- tooth-phase alignment so that the teeth really interleave
function alignPair(phi: number, nDriver: number, nDriven: number): { a: number; b: number } {
  const pd = TWO_PI / nDriver;
  const pn = TWO_PI / nDriven;
  const a = mod2pi(phi) % pd;
  const b = mod2pi(phi + Math.PI + pn / 2) % pn;
  return { a, b };
}

const phiBarrel = dirBarrel + Math.PI;   // barrel -> center
const phiCenter = dirThird;              // center -> third
const phiThird = dirFourth;              // third  -> fourth
const phiFourth = dirEscape;             // fourth -> escape

const alB = alignPair(phiBarrel, TRAIN.barrel.teeth, TRAIN.center.pinion);
const alC = alignPair(phiCenter, TRAIN.center.teeth, TRAIN.third.pinion);
const alT = alignPair(phiThird, TRAIN.third.teeth, TRAIN.fourth.pinion);
const alF = alignPair(phiFourth, TRAIN.fourth.teeth, TRAIN.escape.pinion);

const alphaBarrel = alB.a;
const alphaCenterPinion = alB.b;
const alphaCenterWheel = alC.a;
const alphaThirdPinion = alC.b;
const alphaThirdWheel = alT.a;
const alphaFourthPinion = alT.b;
const alphaFourthWheel = alF.a;
const alphaEscapePinion = alF.b;
const alphaEscapeWheel = 0.06;

// --- heights
const Y_PLATE = -0.5;
const Y_PINION = 1.15;
const Y_WHEEL = 1.75;
const Y_BRIDGE = 2.6;
const Y_COCK = 3.05;

/* ------------------------------------------------------------ main plate */
{
  const geo = new THREE.CylinderGeometry(15.5, 15.5, 1.4, 128, 1);
  const plate = mesh(geo, matPlate);
  addPart(plate, 'main_plate', 0, Y_PLATE, 0);
}

/* --------------------------------------------------------------- barrel */
{
  const drum = mesh(gearGeometry(72, MODULE, 1.55, { centerHole: 0.58, bevel: 0.05 }), matBrass);
  drum.userData.teeth = TRAIN.barrel.teeth;
  drum.userData.pinion = TRAIN.barrel.pinion;
  drum.userData.radius = TRAIN.barrel.radius;
  drum.userData.pinionRadius = TRAIN.barrel.pinionRadius;
  addPart(drum, 'mainspring_barrel', pBarrel.x, Y_PINION, pBarrel.z);
  addRotator(drum, alphaBarrel, 'barrel');

  const spring = mesh(spiralRibbon(7.5, 0.65, 2.75, 0.11, 1.25, 40), matSpring);
  addPart(spring, 'mainspring', pBarrel.x, Y_PINION, pBarrel.z);

  const arbor = mesh(new THREE.CylinderGeometry(0.45, 0.45, 3.6, 24), matSteel);
  addPart(arbor, 'barrel_arbor', pBarrel.x, 1.8, pBarrel.z);
  addRotator(arbor, alphaBarrel, 'barrel');
}

/* ---------------------------------------------------------- centre wheel */
{
  const wheelGeo = gearGeometry(80, MODULE, 0.3, { spokes: 5, hub: 1.0, bevel: 0.02 });
  const wheel = mesh(wheelGeo, matSteel);
  wheel.userData.teeth = TRAIN.center.teeth;
  wheel.userData.pinion = TRAIN.center.pinion;
  wheel.userData.radius = TRAIN.center.radius;
  wheel.userData.pinionRadius = TRAIN.center.pinionRadius;
  addPart(wheel, 'center_wheel', pCenter.x, Y_WHEEL, pCenter.z);
  addRotator(wheel, alphaCenterWheel, 'center');

  const pinion = mesh(gearGeometry(12, MODULE, 1.7, { centerHole: 0.2, bevel: 0.02 }), matSteelDark);
  addPart(pinion, 'center_pinion', pCenter.x, Y_PINION, pCenter.z);
  addRotator(pinion, alphaCenterPinion, 'center');

  const arbor = mesh(new THREE.CylinderGeometry(0.32, 0.32, 6.1, 20), matSteel);
  addPart(arbor, 'center_arbor', pCenter.x, 2.95, pCenter.z);
  addRotator(arbor, 0, 'center');
}

/* ----------------------------------------------------------- third wheel */
{
  const wheel = mesh(gearGeometry(75, MODULE, 0.3, { spokes: 5, hub: 0.95, bevel: 0.02 }), matSteel);
  wheel.userData.teeth = TRAIN.third.teeth;
  wheel.userData.pinion = TRAIN.third.pinion;
  wheel.userData.radius = TRAIN.third.radius;
  wheel.userData.pinionRadius = TRAIN.third.pinionRadius;
  addPart(wheel, 'third_wheel', pThird.x, Y_WHEEL, pThird.z);
  addRotator(wheel, alphaThirdWheel, 'third');

  const pinion = mesh(gearGeometry(10, MODULE, 1.7, { centerHole: 0.18, bevel: 0.02 }), matSteelDark);
  addPart(pinion, 'third_pinion', pThird.x, Y_PINION, pThird.z);
  addRotator(pinion, alphaThirdPinion, 'third');

  const arbor = mesh(new THREE.CylinderGeometry(0.3, 0.3, 3.0, 18), matSteel);
  addPart(arbor, 'third_arbor', pThird.x, 1.7, pThird.z);
  addRotator(arbor, 0, 'third');
}

/* ---------------------------------------------------------- fourth wheel */
{
  const wheel = mesh(gearGeometry(80, MODULE, 0.3, { spokes: 5, hub: 1.0, bevel: 0.02 }), matSteel);
  wheel.userData.teeth = TRAIN.fourth.teeth;
  wheel.userData.pinion = TRAIN.fourth.pinion;
  wheel.userData.radius = TRAIN.fourth.radius;
  wheel.userData.pinionRadius = TRAIN.fourth.pinionRadius;
  addPart(wheel, 'fourth_wheel', pFourth.x, Y_WHEEL, pFourth.z);
  addRotator(wheel, alphaFourthWheel, 'fourth');

  const pinion = mesh(gearGeometry(10, MODULE, 1.7, { centerHole: 0.18, bevel: 0.02 }), matSteelDark);
  addPart(pinion, 'fourth_pinion', pFourth.x, Y_PINION, pFourth.z);
  addRotator(pinion, alphaFourthPinion, 'fourth');

  const arbor = mesh(new THREE.CylinderGeometry(0.28, 0.28, 6.1, 18), matSteel);
  addPart(arbor, 'fourth_arbor', pFourth.x, 2.95, pFourth.z);
  addRotator(arbor, 0, 'fourth');
}

/* ---------------------------------------------------------- escape wheel */
{
  const wheel = mesh(gearGeometry(15, MODULE, 0.3, { spokes: 5, hub: 0.2, rimInner: 0.6, bevel: 0.015 }), matSteel);
  wheel.userData.teeth = TRAIN.escape.teeth;
  wheel.userData.pinion = TRAIN.escape.pinion;
  wheel.userData.radius = TRAIN.escape.radius;
  wheel.userData.pinionRadius = TRAIN.escape.pinionRadius;
  addPart(wheel, 'escape_wheel', pEscape.x, Y_WHEEL, pEscape.z);
  addRotator(wheel, alphaEscapeWheel, 'escape');

  const pinion = mesh(gearGeometry(8, MODULE, 1.7, { centerHole: 0.14, bevel: 0.015 }), matSteelDark);
  addPart(pinion, 'escape_pinion', pEscape.x, Y_PINION, pEscape.z);
  addRotator(pinion, alphaEscapePinion, 'escape');

  const arbor = mesh(new THREE.CylinderGeometry(0.22, 0.22, 2.9, 16), matSteel);
  addPart(arbor, 'escape_arbor', pEscape.x, 1.65, pEscape.z);
  addRotator(arbor, 0, 'escape');
}

/* ------------------------------------------------------------ pallet fork */
{
  const forkGroup = new THREE.Group();
  const phiBal = Math.atan2(pBalance.z - pFork.z, pBalance.x - pFork.x);

  const bodyPts: THREE.Vector2[] = [
    new THREE.Vector2(-0.32, -0.3),
    new THREE.Vector2(1.6, -0.46),
    new THREE.Vector2(2.1, -0.52),
    new THREE.Vector2(2.16, -0.26),
    new THREE.Vector2(1.66, -0.12),
    new THREE.Vector2(1.66, 0.12),
    new THREE.Vector2(2.16, 0.26),
    new THREE.Vector2(2.1, 0.52),
    new THREE.Vector2(1.6, 0.46),
    new THREE.Vector2(-0.32, 0.3),
  ];
  const shapes: THREE.Shape[] = [new THREE.Shape(bodyPts)];
  shapes.push(armShape(-0.12, 0.1, -2.28, 0.32, 0.32, 0.2, 0.06));
  shapes.push(armShape(-0.12, -0.1, -2.28, -0.32, 0.32, 0.2, -0.06));

  const body = mesh(extrudeFlat(shapes, 0.28, 0.03), matSteel);
  body.castShadow = true;
  body.receiveShadow = true;
  forkGroup.add(body);

  const stoneGeo = new THREE.BoxGeometry(0.18, 0.32, 0.3);
  const entryStone = new THREE.Mesh(stoneGeo, matRuby);
  entryStone.position.set(-2.32, 0, 0.33);
  const exitStone = new THREE.Mesh(stoneGeo, matRuby);
  exitStone.position.set(-2.32, 0, -0.33);
  forkGroup.add(entryStone, exitStone);

  forkGroup.name = 'pallet_fork';
  forkGroup.position.set(pFork.x, Y_WHEEL, pFork.z);
  forkGroup.userData.basePos = new THREE.Vector3(pFork.x, Y_WHEEL, pFork.z);
  forkGroup.traverse((o: THREE.Object3D) => {
    const m = o as THREE.Mesh;
    if ((m as unknown as { isMesh?: boolean }).isMesh) {
      m.castShadow = true;
      m.receiveShadow = true;
    }
  });
  scene.add(forkGroup);
  parts.push(forkGroup);
  addRotator(forkGroup, phiBal, 'pallet');

  const arbor = mesh(new THREE.CylinderGeometry(0.2, 0.2, 2.9, 16), matSteel);
  addPart(arbor, 'pallet_arbor', pFork.x, 1.65, pFork.z);
  addRotator(arbor, 0, 'pallet');

  addPart(entryStone, 'pallet_stone_entry', pFork.x, Y_WHEEL, pFork.z);
  // keep the stones attached to the fork instead of the scene graph
  scene.remove(entryStone);
  parts.pop();
}

/* -------------------------------------------------------- balance wheel */
{
  const balGroup = new THREE.Group();

  const rimShape = new THREE.Shape();
  rimShape.absarc(0, 0, 2.9, 0, TWO_PI, false);
  const rimHole = new THREE.Path();
  rimHole.absarc(0, 0, 2.55, 0, TWO_PI, true);
  rimShape.holes.push(rimHole);
  const rim = new THREE.Mesh(extrudeFlat(rimShape, 0.55, 0.05), matGilt);
  balGroup.add(rim);

  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 1.05, 20), matSteel);
  balGroup.add(hub);

  const armA = new THREE.Mesh(new THREE.BoxGeometry(5.1, 0.34, 0.42), matGilt);
  armA.rotation.y = Math.PI / 2;
  balGroup.add(armA);
  const armB = new THREE.Mesh(new THREE.BoxGeometry(5.1, 0.34, 0.42), matGilt);
  balGroup.add(armB);

  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * TWO_PI;
    const screw = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.78, 14), matSteelDark);
    screw.position.set(Math.cos(a) * 2.72, 0, Math.sin(a) * 2.72);
    balGroup.add(screw);
  }

  balGroup.name = 'balance_wheel';
  balGroup.position.set(pBalance.x, 2.15, pBalance.z);
  balGroup.userData.basePos = new THREE.Vector3(pBalance.x, 2.15, pBalance.z);
  balGroup.traverse((o: THREE.Object3D) => {
    const m = o as THREE.Mesh;
    if ((m as unknown as { isMesh?: boolean }).isMesh) {
      m.castShadow = true;
      m.receiveShadow = true;
    }
  });
  scene.add(balGroup);
  parts.push(balGroup);
  addRotator(balGroup, 0, 'balance');

  const balArbor = mesh(new THREE.CylinderGeometry(0.24, 0.24, 3.6, 16), matSteel);
  addPart(balArbor, 'balance_arbor', pBalance.x, 1.9, pBalance.z);
  addRotator(balArbor, 0, 'balance');

  const roller = mesh(new THREE.CylinderGeometry(1.05, 1.05, 0.16, 24), matSteelDark);
  addPart(roller, 'roller_table', pBalance.x, 1.5, pBalance.z);
  addRotator(roller, 0, 'balance');

  const imp = mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.34, 12), matRuby);
  const impOff = 0.95;
  addPart(imp, 'impulse_jewel', pBalance.x + impOff, 1.5, pBalance.z);
}

/* ------------------------------------------------------------- hairspring */
let hairspring: THREE.Mesh | null = null;
{
  const geo = spiralRibbon(12, 0.42, 2.2, 0.05, 0.13, 52);
  const hs = mesh(geo, matHairspring);
  hairspring = hs;
  addPart(hs, 'hairspring', pBalance.x, 2.75, pBalance.z);

  const stud = mesh(new THREE.BoxGeometry(0.34, 0.34, 0.34), matSteelDark);
  addPart(stud, 'stud', pBalance.x + 2.2, 2.75, pBalance.z);

  const reg = mesh(new THREE.BoxGeometry(1.2, 0.14, 0.26), matSteel);
  addPart(reg, 'regulator_index', pBalance.x + 1.4, 2.9, pBalance.z);
}

/* --------------------------------------------------------------- hands */
function handGeometry(len: number, w: number, tail: number): THREE.BufferGeometry {
  const s = new THREE.Shape();
  const pts: THREE.Vector2[] = [
    new THREE.Vector2(-tail, -w * 0.45),
    new THREE.Vector2(0, -w * 0.7),
    new THREE.Vector2(len * 0.55, -w * 0.5),
    new THREE.Vector2(len * 0.92, -w * 0.28),
    new THREE.Vector2(len, 0),
    new THREE.Vector2(len * 0.92, w * 0.28),
    new THREE.Vector2(len * 0.55, w * 0.5),
    new THREE.Vector2(0, w * 0.7),
    new THREE.Vector2(-tail, w * 0.45),
  ];
  s.setFromPoints(pts);
  const hub = new THREE.Path();
  hub.absarc(0, 0, w * 0.85, 0, TWO_PI, true);
  s.holes.push(hub);
  return extrudeFlat(s, 0.07, 0.012);
}
{
  const hourHand = mesh(handGeometry(2.9, 0.34, 0.4), matBlued);
  addPart(hourHand, 'hour_hand', 0, 4.0, 0);
  addRotator(hourHand, 0, 'hour');

  const minuteHand = mesh(handGeometry(4.3, 0.26, 0.45), matBlued);
  addPart(minuteHand, 'minute_hand', 0, 4.3, 0);
  addRotator(minuteHand, 0, 'minute');

  const secondHand = mesh(handGeometry(3.6, 0.09, 0.5), matBlued);
  addPart(secondHand, 'second_hand', pFourth.x, 4.3, pFourth.z);
  addRotator(secondHand, 0, 'second');

  const hourTube = mesh(new THREE.CylinderGeometry(0.42, 0.42, 1.0, 18), matSteel);
  addPart(hourTube, 'hour_wheel_tube', 0, 3.6, 0);
}

/* ------------------------------------------------------- motion works */
const MOTION_M1 = 0.06;
const MOTION_M2 = 0.075;
{
  const cannonGeo = gearGeometry(10, MOTION_M1, 0.7, { centerHole: 0.22, bevel: 0.015 });
  const cannon = mesh(cannonGeo, matSteelDark);
  addPart(cannon, 'cannon_pinion', 0, 3.35, 0);
  addRotator(cannon, 0, 'minute');

  const minuteWheel = mesh(gearGeometry(40, MOTION_M1, 0.28, { spokes: 4, hub: 0.32, bevel: 0.015 }), matSteel);
  const minutePos = polarXZ(0, 0, 140 * DEG, 1.5);
  addPart(minuteWheel, 'minute_wheel', minutePos.x, 3.3, minutePos.z);
  addRotator(minuteWheel, 0, 'hour');

  const mwPinion = mesh(gearGeometry(10, MOTION_M2, 1.3, { centerHole: 0.16, bevel: 0.015 }), matSteelDark);
  addPart(mwPinion, 'minute_wheel_pinion', minutePos.x, 3.35, minutePos.z);
  addRotator(mwPinion, 0, 'hour');

  const hourWheel = mesh(gearGeometry(30, MOTION_M2, 0.28, { spokes: 4, hub: 0.4, bevel: 0.015 }), matGold);
  addPart(hourWheel, 'hour_wheel', 0, 3.75, 0);
  addRotator(hourWheel, 0, 'hour');
}

/* ------------------------------------------------------- winding parts */
{
  const ratchet = mesh(gearGeometry(48, 0.1, 0.5, { spokes: 5, hub: 0.55, bevel: 0.03 }), matSteel);
  addPart(ratchet, 'ratchet_wheel', pBarrel.x, 3.75, pBarrel.z);

  const crownWheelPos = polarXZ(pBarrel.x, pBarrel.z, 300 * DEG, 4.0);
  const crownWheel = mesh(gearGeometry(32, 0.1, 0.45, { spokes: 4, hub: 0.45, bevel: 0.03 }), matBrass);
  addPart(crownWheel, 'crown_wheel', crownWheelPos.x, 3.7, crownWheelPos.z);

  const stemGeo = new THREE.CylinderGeometry(0.32, 0.32, 16.5, 16);
  stemGeo.rotateZ(Math.PI / 2);
  const stem = mesh(stemGeo, matSteel);
  addPart(stem, 'stem', crownWheelPos.x + 9.2, 3.55, crownWheelPos.z);

  const crownGeo = new THREE.CylinderGeometry(1.55, 1.55, 1.5, 32, 1);
  crownGeo.rotateZ(Math.PI / 2);
  const crown = mesh(crownGeo, matSteel);
  addPart(crown, 'crown', crownWheelPos.x + 17.4, 3.55, crownWheelPos.z);

  const lever = mesh(new THREE.BoxGeometry(2.6, 0.22, 0.6), matSteel);
  addPart(lever, 'setting_lever', crownWheelPos.x + 1.4, 3.3, crownWheelPos.z - 1.5);

  const clickArm = mesh(new THREE.BoxGeometry(2.1, 0.2, 0.5), matSteel);
  addPart(clickArm, 'click', pBarrel.x + 2.2, 3.95, pBarrel.z + 1.4);

  const clickSpring = mesh(new THREE.TorusGeometry(0.9, 0.09, 8, 24, Math.PI * 1.2), matSteelDark);
  clickSpring.rotation.x = Math.PI / 2;
  addPart(clickSpring, 'click_spring', pBarrel.x + 3.3, 3.95, pBarrel.z + 2.3);
}

/* --------------------------------------------------------------- bridges */
{
  const BC = { x: -2.6, z: -0.9 };
  const shapes: THREE.Shape[] = [
    armShape(0, 0, pBarrel.x - BC.x, pBarrel.z - BC.z, 3.4, 3.9, 0.35),
    armShape(0, 0, pCenter.x - BC.x, pCenter.z - BC.z, 3.0, 2.4, -0.3),
    armShape(0, 0, -9.5 - BC.x, 2.0 - BC.z, 1.5, 1.9, 0.2),
  ];
  const bridge = mesh(extrudeFlat(shapes, 0.8, 0.07), matBridge);
  addPart(bridge, 'barrel_bridge', BC.x, Y_BRIDGE, BC.z);
}

{
  const TC = { x: 5.9, z: 2.2 };
  const shapes: THREE.Shape[] = [
    armShape(0, 0, pThird.x - TC.x, pThird.z - TC.z, 3.1, 2.7, 0.3),
    armShape(0, 0, pFourth.x - TC.x, pFourth.z - TC.z, 3.1, 2.7, -0.25),
    armShape(0, 0, pEscape.x - TC.x, pEscape.z - TC.z, 2.5, 2.1, 0.2),
    armShape(0, 0, 11.5 - TC.x, 6.0 - TC.z, 1.3, 1.8, 0.1),
  ];
  const bridge = mesh(extrudeFlat(shapes, 0.8, 0.07), matBridge);
  addPart(bridge, 'train_bridge', TC.x, Y_BRIDGE, TC.z);
}

{
  const PC = { x: pFork.x, z: pFork.z };
  const shapes: THREE.Shape[] = [armShape(0, 0, 5.6 - PC.x, 9.2 - PC.z, 1.9, 2.6, 0.15)];
  const bridge = mesh(extrudeFlat(shapes, 0.7, 0.06), matBridge);
  addPart(bridge, 'pallet_bridge', PC.x, Y_BRIDGE, PC.z);
}

{
  const CC = { x: pBalance.x, z: pBalance.z };
  const shapes: THREE.Shape[] = [
    armShape(0, 0, 4.6 - CC.x, 11.6 - CC.z, 2.3, 3.2, 0.3),
  ];
  const cock = mesh(extrudeFlat(shapes, 0.85, 0.08), matBridge);
  addPart(cock, 'balance_cock', CC.x, Y_COCK, CC.z);
}

// engraving decal on the barrel bridge
{
  const decal = new THREE.Mesh(new THREE.PlaneGeometry(11, 2.75), matEngrave);
  decal.rotation.x = -Math.PI / 2;
  addPart(decal, 'engraving', -2.6, Y_BRIDGE + 0.44, -0.2);
}

/* --------------------------------------------------------------- pillars */
const pillars: { x: number; z: number }[] = [
  { x: -9.5, z: 2.0 },
  { x: 11.5, z: 6.0 },
  { x: 5.5, z: 9.0 },
  { x: 4.6, z: 11.6 },
];
for (let i = 0; i < pillars.length; i++) {
  const p = pillars[i];
  const geo = new THREE.CylinderGeometry(0.62, 0.62, 2.3, 20);
  const pillar = mesh(geo, matBridge);
  addPart(pillar, 'pillar_' + (i + 1), p.x, Y_PLATE + 1.75, p.z);
}

/* ----------------------------------------------------------------- jewels */
interface JewelSpot { x: number; y: number; z: number; }
const jewelSpots: JewelSpot[] = [
  { x: pCenter.x, y: 2.55, z: pCenter.z },        // 1 centre top
  { x: pCenter.x, y: -0.15, z: pCenter.z },       // 2 centre bottom
  { x: pThird.x, y: 2.55, z: pThird.z },          // 3 third top
  { x: pThird.x, y: -0.15, z: pThird.z },         // 4 third bottom
  { x: pFourth.x, y: 2.55, z: pFourth.z },        // 5 fourth top
  { x: pFourth.x, y: -0.15, z: pFourth.z },       // 6 fourth bottom
  { x: pEscape.x, y: 2.55, z: pEscape.z },        // 7 escape top
  { x: pEscape.x, y: -0.15, z: pEscape.z },       // 8 escape bottom
  { x: pFork.x, y: 2.45, z: pFork.z },            // 9 pallet top
  { x: pFork.x, y: -0.15, z: pFork.z },           // 10 pallet bottom
  { x: pBalance.x, y: 3.1, z: pBalance.z },       // 11 balance top
  { x: pBalance.x, y: -0.15, z: pBalance.z },     // 12 balance bottom
  { x: pBalance.x, y: 3.35, z: pBalance.z },      // 13 balance cap
  { x: pBarrel.x, y: 2.65, z: pBarrel.z },        // 14 barrel top
  { x: pBarrel.x, y: -0.15, z: pBarrel.z },       // 15 barrel bottom
  { x: -1.15, y: 3.05, z: 0.96 },                 // 16 minute wheel
  { x: 0, y: 3.05, z: 0 },                        // 17 cannon pinion
];

const chatonGeo = new THREE.CylinderGeometry(0.44, 0.44, 0.16, 20);
const stoneGeo = new THREE.CylinderGeometry(0.26, 0.26, 0.24, 20);
for (let i = 0; i < jewelSpots.length; i++) {
  const s = jewelSpots[i];
  const g = new THREE.Group();
  const chaton = new THREE.Mesh(chatonGeo, matGold);
  chaton.position.y = -0.05;
  const stone = new THREE.Mesh(stoneGeo, matRuby);
  stone.position.y = 0.06;
  g.add(chaton, stone);
  g.traverse((o: THREE.Object3D) => {
    const m = o as THREE.Mesh;
    if ((m as unknown as { isMesh?: boolean }).isMesh) {
      m.castShadow = true;
      m.receiveShadow = true;
    }
  });
  addPart(g, 'jewel_' + (i + 1), s.x, s.y, s.z);
}

/* ----------------------------------------------------------------- screws */
const screwSpots: { x: number; y: number; z: number }[] = [
  { x: -9.5, y: Y_BRIDGE + 0.45, z: 2.0 },
  { x: 0.7, y: Y_BRIDGE + 0.45, z: -0.3 },
  { x: 11.5, y: Y_BRIDGE + 0.45, z: 6.0 },
  { x: 5.6, y: Y_BRIDGE + 0.45, z: 9.2 },
  { x: 4.6, y: Y_COCK + 0.5, z: 11.6 },
  { x: -6.2, y: Y_BRIDGE + 0.45, z: -5.6 },
];
for (let i = 0; i < screwSpots.length; i++) {
  const s = screwSpots[i];
  const g = new THREE.Group();
  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.66, 0.66, 0.34, 24), matBlued);
  const slot = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.1, 0.16), matSteelDark);
  slot.position.y = 0.16;
  g.add(head, slot);
  g.traverse((o: THREE.Object3D) => {
    const m = o as THREE.Mesh;
    if ((m as unknown as { isMesh?: boolean }).isMesh) {
      m.castShadow = true;
      m.receiveShadow = true;
    }
  });
  addPart(g, 'screw_' + (i + 1), s.x, s.y, s.z);
}

/* ----------------------------------------------------------- explode view */
function explodeDirection(base: THREE.Vector3, i: number): THREE.Vector3 {
  const ang = i * 2.399963229728653; // golden angle
  const v = new THREE.Vector3(
    base.x * 0.85 + Math.cos(ang) * 2.1,
    0.6 + (i % 4) * 0.32,
    base.z * 0.85 + Math.sin(ang) * 2.1
  );
  if (v.lengthSq() < 1e-6) v.set(0, 1, 0);
  return v.normalize();
}

const explodeDirs: THREE.Vector3[] = parts.map((p, i) => {
  const base = p.userData.basePos as THREE.Vector3;
  return explodeDirection(base, i);
});

let explodeCur = 0;
let explodeTarget = 0;

function applyExplode(f: number): void {
  const ff = Math.max(0, Math.min(1, f));
  for (let i = 0; i < parts.length; i++) {
    const p = parts[i];
    const base = p.userData.basePos as THREE.Vector3;
    p.position.copy(base).addScaledVector(explodeDirs[i], ff * 15);
  }
}

/* --------------------------------------------------------------- labels */
const labels: { sprite: THREE.Sprite; target: THREE.Object3D }[] = [];

function makeLabel(text: string): THREE.Sprite {
  const W = 512;
  const H = 128;
  const { canvas, ctx } = canvas2d(W, H);
  ctx.clearRect(0, 0, W, H);
  ctx.fillStyle = 'rgba(8,10,14,0.72)';
  const r = 22;
  ctx.beginPath();
  ctx.moveTo(r, 8);
  ctx.lineTo(W - r, 8);
  ctx.quadraticCurveTo(W - 8, 8, W - 8, r);
  ctx.lineTo(W - 8, H - r);
  ctx.quadraticCurveTo(W - 8, H - 8, W - r, H - 8);
  ctx.lineTo(r, H - 8);
  ctx.quadraticCurveTo(8, H - 8, 8, H - r);
  ctx.lineTo(8, r);
  ctx.quadraticCurveTo(8, 8, r, 8);
  ctx.closePath();
  ctx.fill();
  ctx.strokeStyle = 'rgba(255,215,140,0.75)';
  ctx.lineWidth = 3;
  ctx.stroke();
  ctx.font = '600 56px "Helvetica Neue", Helvetica, Arial, sans-serif';
  ctx.fillStyle = '#ffe6bb';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, W / 2, H / 2 + 2);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  const mat = new THREE.SpriteMaterial({
    map: tex, transparent: true, depthTest: false, depthWrite: false,
  });
  const sprite = new THREE.Sprite(mat);
  sprite.scale.set(3.4, 0.85, 1);
  sprite.renderOrder = 999;
  return sprite;
}

function labelFor(name: string, text: string): void {
  const target = parts.find((p) => p.name === name);
  if (!target) return;
  const sprite = makeLabel(text);
  sprite.position.copy(target.position);
  sprite.position.y += 3.4;
  scene.add(sprite);
  labels.push({ sprite, target });
}

labelFor('mainspring_barrel', 'Mainspring barrel');
labelFor('center_wheel', 'Centre wheel');
labelFor('third_wheel', 'Third wheel');
labelFor('fourth_wheel', 'Fourth wheel');
labelFor('escape_wheel', 'Escape wheel (15)');
labelFor('pallet_fork', 'Pallet fork');
labelFor('balance_wheel', 'Balance wheel');
labelFor('hairspring', 'Hairspring');
labelFor('ratchet_wheel', 'Ratchet wheel');
labelFor('crown', 'Crown / stem');
labelFor('minute_wheel', 'Minute wheel');
labelFor('hour_wheel', 'Hour wheel');
labelFor('cannon_pinion', 'Cannon pinion');
labelFor('second_hand', 'Seconds hand');
labelFor('minute_hand', 'Minute hand');
labelFor('main_plate', 'Main plate');

/* ------------------------------------------------------- simulated clock */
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
  const balance = 1.2 * Math.PI * Math.sin(TWO_PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = -k * (TWO_PI / 30);
  const fourth = (TWO_PI * tau) / 60;
  const third = (-fourth * TRAIN.fourth.pinion) / TRAIN.third.teeth;
  const center = (TWO_PI * tau) / 3600;
  const barrel = (-center * TRAIN.center.pinion) / TRAIN.barrel.teeth;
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
}

let simTime = 0;

function applyState(): void {
  const s = computeState(simTime);
  for (let i = 0; i < rotators.length; i++) {
    const r = rotators[i];
    r.obj.rotation.y = -(r.alpha + s[r.key]);
  }
  if (hairspring) {
    const amp = s.balance / (1.2 * Math.PI);
    const sc = 1 + 0.055 * amp;
    hairspring.scale.set(sc, 1, sc);
  }
  for (let i = 0; i < labels.length; i++) {
    const l = labels[i];
    l.sprite.position.set(l.target.position.x, l.target.position.y + 3.4, l.target.position.z);
  }
}

applyExplode(0);
applyState();

const watch = {
  get t(): number { return simTime; },
  set t(v: number) { simTime = v; },
  paused: false,
  reset(): void {
    simTime = 0;
    applyState();
  },
  step(dt: number): void {
    simTime += dt;
  },
  state(): WatchState {
    return computeState(simTime);
  },
  explode(f: number): void {
    explodeCur = Math.max(0, Math.min(1, f));
    explodeTarget = explodeCur;
    applyExplode(explodeCur);
  },
  parts,
};

(window as any).__watch = watch;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

/* ------------------------------------------------------------- explode UI */
function toggleExplode(): void {
  explodeTarget = explodeTarget > 0.5 ? 0 : 1;
}

window.addEventListener('keydown', (ev: KeyboardEvent) => {
  if (ev.key === 'e' || ev.key === 'E') toggleExplode();
});

const button = document.createElement('button');
button.textContent = 'Explode view (E)';
button.style.cssText =
  'position:fixed;left:16px;top:16px;padding:9px 16px;background:#171b22;color:#f0e0bd;' +
  'border:1px solid #56503f;border-radius:7px;font:600 13px/1.2 system-ui,sans-serif;' +
  'cursor:pointer;z-index:10;letter-spacing:.02em';
button.addEventListener('click', toggleExplode);
document.body.appendChild(button);

/* ------------------------------------------------------- post-processing */
const composer = new EffectComposer(renderer);
composer.setSize(window.innerWidth, window.innerHeight);
const renderPass = new RenderPass(scene, camera);
composer.addPass(renderPass);

const bokehPass = new BokehPass(scene, camera, {
  focus: 46.0,
  aperture: 0.00035,
  maxblur: 0.008,
});
composer.addPass(bokehPass);

const outputPass = new OutputPass();
composer.addPass(outputPass);

/* --------------------------------------------------------------- resize */
window.addEventListener('resize', () => {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
});

/* ------------------------------------------------------------ main loop */
let lastTime = performance.now();
let ready = false;

renderer.setAnimationLoop(() => {
  const now = performance.now();
  const delta = Math.min((now - lastTime) / 1000, 1 / 30);
  lastTime = now;

  if (!watch.paused) {
    watch.step(delta);
  }

  const u = (bokehPass as any).uniforms;
  if (u && u['focus']) {
    u['focus'].value = camera.position.distanceTo(controls.target);
  }

  if (explodeCur !== explodeTarget) {
    const rate = delta / 1.1;
    const diff = explodeTarget - explodeCur;
    explodeCur += Math.sign(diff) * Math.min(Math.abs(diff), rate);
    applyExplode(explodeCur);
  }

  applyState();
  controls.update();
  composer.render();

  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
});
```