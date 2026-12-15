```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

// -----------------------------------------------------------------------------
// Types / helpers
// -----------------------------------------------------------------------------

type Pt2 = { x: number; z: number };

function makeCanvasTexture(
  width: number,
  height: number,
  draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void,
  repeatX = 1,
  repeatY = 1
): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = width;
  c.height = height;
  const ctx = c.getContext('2d');
  if (ctx) draw(ctx, width, height);
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(repeatX, repeatY);
  tex.anisotropy = 8;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function perlageTexture(): THREE.CanvasTexture {
  return makeCanvasTexture(512, 512, (ctx, w, h) => {
    ctx.fillStyle = '#b99642';
    ctx.fillRect(0, 0, w, h);
    const step = 36;
    for (let y = -step; y < h + step; y += step * 0.86) {
      for (let x = -step; x < w + step; x += step) {
        const ox = (Math.round(y / (step * 0.86)) % 2) * step * 0.5;
        const cx = x + ox;
        const cy = y;
        const g = ctx.createRadialGradient(cx - 8, cy - 8, 0, cx, cy, step * 0.62);
        g.addColorStop(0, 'rgba(255,245,200,0.75)');
        g.addColorStop(0.35, 'rgba(235,205,130,0.45)');
        g.addColorStop(0.7, 'rgba(120,95,35,0.35)');
        g.addColorStop(1, 'rgba(60,45,15,0.22)');
        ctx.save();
        ctx.beginPath();
        ctx.arc(cx, cy, step * 0.58, 0, Math.PI * 2);
        ctx.fillStyle = g;
        ctx.fill();
        ctx.strokeStyle = 'rgba(70,50,18,0.22)';
        ctx.lineWidth = 1.0;
        ctx.stroke();
        ctx.restore();
        // fine radial grain
        ctx.save();
        ctx.translate(cx, cy);
        ctx.strokeStyle = 'rgba(255,240,190,0.10)';
        ctx.lineWidth = 0.7;
        for (let k = 0; k < 14; k++) {
          const a = (k / 14) * Math.PI * 2;
          ctx.beginPath();
          ctx.moveTo(Math.cos(a) * 4, Math.sin(a) * 4);
          ctx.lineTo(Math.cos(a) * step * 0.5, Math.sin(a) * step * 0.5);
          ctx.stroke();
        }
        ctx.restore();
      }
    }
  }, 3, 3);
}

function genevaTexture(): THREE.CanvasTexture {
  return makeCanvasTexture(512, 512, (ctx, w, h) => {
    ctx.fillStyle = '#c7ccd2';
    ctx.fillRect(0, 0, w, h);
    // diagonal Geneva stripes
    const stripe = 46;
    for (let i = -h; i < w + h; i += stripe) {
      const grad = ctx.createLinearGradient(i, 0, i + stripe, h);
      grad.addColorStop(0, 'rgba(255,255,255,0.28)');
      grad.addColorStop(0.35, 'rgba(245,248,255,0.12)');
      grad.addColorStop(0.5, 'rgba(255,255,255,0.50)');
      grad.addColorStop(0.62, 'rgba(170,180,195,0.18)');
      grad.addColorStop(1, 'rgba(255,255,255,0.08)');
      ctx.save();
      ctx.translate(w / 2, h / 2);
      ctx.rotate(-Math.PI / 4);
      ctx.fillStyle = grad;
      ctx.fillRect(i - w, -h, stripe, h * 2);
      ctx.restore();
    }
    // subtle fine polishing lines
    ctx.globalAlpha = 0.085;
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 0.7;
    for (let y = 0; y < h; y += 3) {
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(w, y);
      ctx.stroke();
    }
    ctx.globalAlpha = 1;
    // tiny darker separators
    ctx.strokeStyle = 'rgba(90,100,115,0.18)';
    ctx.lineWidth = 1.2;
    for (let i = -h; i < w + h; i += stripe) {
      ctx.save();
      ctx.translate(w / 2, h / 2);
      ctx.rotate(-Math.PI / 4);
      ctx.beginPath();
      ctx.moveTo(i - w, -h);
      ctx.lineTo(i - w, h);
      ctx.stroke();
      ctx.restore();
    }
  }, 2.2, 2.2);
}

function labelTexture(text: string): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 96;
  const ctx = c.getContext('2d');
  if (ctx) {
    ctx.clearRect(0, 0, c.width, c.height);
    ctx.font = 'bold 34px Arial, Helvetica, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = 'rgba(0,0,0,0.55)';
    ctx.fillText(text, c.width / 2 + 2, c.height / 2 + 2);
    ctx.fillStyle = 'rgba(255,248,225,0.96)';
    ctx.fillText(text, c.width / 2, c.height / 2);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

// Simple 2D convex hull (Andrew monotone chain)
function convexHull(points: Pt2[]): Pt2[] {
  const pts = points.slice().sort((a, b) => (a.x - b.x) || (a.z - b.z));
  if (pts.length <= 2) return pts;
  const cross = (o: Pt2, a: Pt2, b: Pt2) =>
    (a.x - o.x) * (b.z - o.z) - (a.z - o.z) * (b.x - o.x);
  const lower: Pt2[] = [];
  for (const p of pts) {
    while (lower.length >= 2 && cross(lower[lower.length - 2], lower[lower.length - 1], p) <= 0) lower.pop();
    lower.push(p);
  }
  const upper: Pt2[] = [];
  for (let i = pts.length - 1; i >= 0; i--) {
    const p = pts[i];
    while (upper.length >= 2 && cross(upper[upper.length - 2], upper[upper.length - 1], p) <= 0) upper.pop();
    upper.push(p);
  }
  lower.pop();
  upper.pop();
  return lower.concat(upper);
}

function circlePoints(cx: number, cz: number, r: number, n = 40): Pt2[] {
  const out: Pt2[] = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    out.push({ x: cx + Math.cos(a) * r, z: cz + Math.sin(a) * r });
  }
  return out;
}

function shapeFromPoints(points: Pt2[]): THREE.Shape {
  const s = new THREE.Shape();
  if (points.length === 0) return s;
  s.moveTo(points[0].x, points[0].z);
  for (let i = 1; i < points.length; i++) s.lineTo(points[i].x, points[i].z);
  s.closePath();
  return s;
}

function extrudeInXZ(shape: THREE.Shape, thickness: number, bevel = 0): THREE.ExtrudeGeometry {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: bevel > 0,
    bevelSize: bevel,
    bevelThickness: bevel,
    bevelSegments: 2,
    curveSegments: 24,
    steps: 1
  });
  geo.rotateX(Math.PI / 2);
  geo.translate(0, thickness / 2, 0);
  return geo;
}

function makeGearShape(
  teeth: number,
  radius: number,
  module: number,
  spokes = 0,
  ringInnerFactor = 0.72,
  hubFactor = 0.18,
  toothDepthTip = 0.85,
  toothDepthRoot = 1.05
): THREE.Shape {
  const tipR = radius + module * toothDepthTip;
  const rootR = radius - module * toothDepthRoot;
  const pitch = (Math.PI * 2) / teeth;
  const pts: Pt2[] = [];

  // Outer toothed profile. Tooth centered at shape angle 0.
  for (let i = 0; i < teeth; i++) {
    const a = i * pitch;
    const p = pitch;
    const rootLeft = a - 0.45 * p;
    const tipLeft = a - 0.20 * p;
    const tipRight = a + 0.20 * p;
    const rootRight = a + 0.45 * p;
    const valleyMid = a + 0.5 * p;
    pts.push({ x: Math.cos(rootLeft) * rootR, z: Math.sin(rootLeft) * rootR });
    pts.push({ x: Math.cos(tipLeft) * tipR, z: Math.sin(tipLeft) * tipR });
    pts.push({ x: Math.cos(tipRight) * tipR, z: Math.sin(tipRight) * tipR });
    pts.push({ x: Math.cos(rootRight) * rootR, z: Math.sin(rootRight) * rootR });
    pts.push({ x: Math.cos(valleyMid) * rootR, z: Math.sin(valleyMid) * rootR });
  }

  const shape = shapeFromPoints(pts);

  if (spokes > 0) {
    const ringInner = radius * ringInnerFactor;
    const hub = Math.max(radius * hubFactor, module * 2.2);
    const spokeWidth = (Math.PI * 2 / spokes) * 0.16;
    const holes: THREE.Path[] = [];
    const spokePitch = (Math.PI * 2) / spokes;
    const arcSegs = 10;
    for (let s = 0; s < spokes; s++) {
      const aStart = s * spokePitch + spokeWidth * 0.5;
      const aEnd = (s + 1) * spokePitch - spokeWidth * 0.5;
      if (aEnd <= aStart) continue;
      const holePts: Pt2[] = [];
      // outer arc from aStart to aEnd at ringInner
      for (let j = 0; j <= arcSegs; j++) {
        const a = aStart + (aEnd - aStart) * (j / arcSegs);
        holePts.push({ x: Math.cos(a) * ringInner, z: Math.sin(a) * ringInner });
      }
      // inner arc back at hub
      for (let j = arcSegs; j >= 0; j--) {
        const a = aStart + (aEnd - aStart) * (j / arcSegs);
        holePts.push({ x: Math.cos(a) * hub, z: Math.sin(a) * hub });
      }
      const hole = new THREE.Path();
      hole.moveTo(holePts[0].x, holePts[0].z);
      for (let j = 1; j < holePts.length; j++) hole.lineTo(holePts[j].x, holePts[j].z);
      hole.closePath();
      holes.push(hole);
    }
    shape.holes = holes;
  }

  return shape;
}

function createGearGeometry(
  teeth: number,
  radius: number,
  module: number,
  thickness: number,
  spokes: number,
  phase: number
): THREE.ExtrudeGeometry {
  const shape = makeGearShape(teeth, radius, module, spokes, 0.72, 0.18);
  const geo = extrudeInXZ(shape, thickness, 0.012);
  // bake mesh phase into geometry so mesh.rotation.y can be the pure simulated angle
  geo.rotateY(phase);
  return geo;
}

function createPinionGeometry(
  leaves: number,
  radius: number,
  module: number,
  thickness: number,
  phase: number
): THREE.ExtrudeGeometry {
  // Pinion leaves: a little thicker/rounded look but still an extruded toothed shape.
  const shape = makeGearShape(leaves, radius, module, 0, 1, 1, 0.70, 1.20);
  const geo = extrudeInXZ(shape, thickness, 0.006);
  geo.rotateY(phase);
  return geo;
}

function createCapsuleBridgeGeometry(
  a: Pt2,
  ra: number,
  b: Pt2,
  rb: number,
  thickness: number
): THREE.ExtrudeGeometry {
  const pts = circlePoints(a.x, a.z, ra, 44).concat(circlePoints(b.x, b.z, rb, 44));
  const hull = convexHull(pts);
  const shape = shapeFromPoints(hull);
  const geo = extrudeInXZ(shape, thickness, 0.05);
  return geo;
}

function createRingWheelGeometry(
  outerRadius: number,
  ringInner: number,
  hubRadius: number,
  spokes: number,
  thickness: number,
  phase = 0
): THREE.ExtrudeGeometry {
  const outerPts: Pt2[] = [];
  const seg = 72;
  for (let i = 0; i < seg; i++) {
    const a = (i / seg) * Math.PI * 2;
    outerPts.push({ x: Math.cos(a) * outerRadius, z: Math.sin(a) * outerRadius });
  }
  const shape = shapeFromPoints(outerPts);
  const spokePitch = (Math.PI * 2) / spokes;
  const spokeWidth = spokePitch * 0.17;
  const holes: THREE.Path[] = [];
  const arcSegs = 12;
  for (let s = 0; s < spokes; s++) {
    const aStart = s * spokePitch + spokeWidth * 0.5;
    const aEnd = (s + 1) * spokePitch - spokeWidth * 0.5;
    const hp: Pt2[] = [];
    for (let j = 0; j <= arcSegs; j++) {
      const a = aStart + (aEnd - aStart) * (j / arcSegs);
      hp.push({ x: Math.cos(a) * ringInner, z: Math.sin(a) * ringInner });
    }
    for (let j = arcSegs; j >= 0; j--) {
      const a = aStart + (aEnd - aStart) * (j / arcSegs);
      hp.push({ x: Math.cos(a) * hubRadius, z: Math.sin(a) * hubRadius });
    }
    const hole = new THREE.Path();
    hole.moveTo(hp[0].x, hp[0].z);
    for (let j = 1; j < hp.length; j++) hole.lineTo(hp[j].x, hp[j].z);
    hole.closePath();
    holes.push(hole);
  }
  shape.holes = holes;
  const geo = extrudeInXZ(shape, thickness, 0.015);
  geo.rotateY(phase);
  return geo;
}

// -----------------------------------------------------------------------------
// Renderer / scene / camera
// -----------------------------------------------------------------------------

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#07080b';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x07080c);
scene.fog = new THREE.FogExp2(0x07080c, 0.0035);

const camera = new THREE.PerspectiveCamera(34, window.innerWidth / window.innerHeight, 0.1, 300);
camera.position.set(2.5, 40, 36);
camera.lookAt(1.0, 4.2, 0.5);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(1.0, 4.2, 0.5);
controls.enableDamping = true;
controls.dampingFactor = 0.075;
controls.minDistance = 12;
controls.maxDistance = 130;
controls.maxPolarAngle = Math.PI * 0.49;
controls.update();

// Environment map for metal reflections
const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.035);
scene.environment = envRT.texture;
(pmrem as any).dispose?.();

// Studio-ish lights
const keyLight = new THREE.DirectionalLight(0xfff2dd, 5.2);
keyLight.position.set(-24, 48, 28);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 5;
keyLight.shadow.camera.far = 120;
keyLight.shadow.camera.left = -22;
keyLight.shadow.camera.right = 22;
keyLight.shadow.camera.top = 22;
keyLight.shadow.camera.bottom = -22;
keyLight.shadow.bias = -0.0003;
keyLight.shadow.normalBias = 0.02;
keyLight.shadow.radius = 3.5;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xcfe4ff, 1.7);
fillLight.position.set(26, 22, -18);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffd7b0, 2.6);
rimLight.position.set(16, 26, 30);
scene.add(rimLight);

const hemi = new THREE.HemisphereLight(0xbfd7ff, 0x2a1c0a, 0.55);
scene.add(hemi);

// Dark studio table under the movement
const tableMat = new THREE.MeshStandardMaterial({ color: 0x07090d, roughness: 0.55, metalness: 0.25 });
const table = new THREE.Mesh(new THREE.CircleGeometry(95, 80), tableMat);
table.rotation.x = -Math.PI / 2;
table.position.y = -7.5;
table.receiveShadow = true;
table.name = 'studio_table';
scene.add(table);

// -----------------------------------------------------------------------------
// Materials
// -----------------------------------------------------------------------------

const perlageMap = perlageTexture();
const genevaMap = genevaTexture();

const plateMat = new THREE.MeshPhysicalMaterial({
  color: 0xd6b25a,
  map: perlageMap,
  metalness: 1.0,
  roughness: 0.26,
  clearcoat: 0.55,
  clearcoatRoughness: 0.2,
  envMapIntensity: 1.35
});

const bridgeMat = new THREE.MeshPhysicalMaterial({
  color: 0xd8dee6,
  map: genevaMap,
  metalness: 1.0,
  roughness: 0.22,
  clearcoat: 0.7,
  clearcoatRoughness: 0.14,
  envMapIntensity: 1.55
});

const bridgeGiltMat = new THREE.MeshPhysicalMaterial({
  color: 0xd9b55d,
  map: genevaMap,
  metalness: 1.0,
  roughness: 0.24,
  clearcoat: 0.6,
  clearcoatRoughness: 0.16,
  envMapIntensity: 1.4
});

const steelMat = new THREE.MeshPhysicalMaterial({
  color: 0xdfe5ec,
  metalness: 1.0,
  roughness: 0.16,
  clearcoat: 0.7,
  clearcoatRoughness: 0.1,
  envMapIntensity: 1.6
});

const brushedSteelMat = new THREE.MeshPhysicalMaterial({
  color: 0xc6ccd4,
  metalness: 1.0,
  roughness: 0.32,
  clearcoat: 0.35,
  clearcoatRoughness: 0.2,
  envMapIntensity: 1.25
});

const brassMat = new THREE.MeshPhysicalMaterial({
  color: 0xe2bc62,
  metalness: 1.0,
  roughness: 0.2,
  clearcoat: 0.6,
  clearcoatRoughness: 0.12,
  envMapIntensity: 1.45
});

const darkBrassMat = new THREE.MeshPhysicalMaterial({
  color: 0xb78f3f,
  metalness: 1.0,
  roughness: 0.28,
  clearcoat: 0.35,
  clearcoatRoughness: 0.2,
  envMapIntensity: 1.25
});

const bluedSteelMat = new THREE.MeshPhysicalMaterial({
  color: 0x163a78,
  metalness: 1.0,
  roughness: 0.16,
  clearcoat: 0.85,
  clearcoatRoughness: 0.06,
  envMapIntensity: 1.8
});

const darkSteelMat = new THREE.MeshPhysicalMaterial({
  color: 0x333a44,
  metalness: 0.95,
  roughness: 0.3,
  clearcoat: 0.35,
  envMapIntensity: 1.1
});

const rubyMat = new THREE.MeshPhysicalMaterial({
  color: 0xb40026,
  metalness: 0.0,
  roughness: 0.045,
  transmission: 0.72,
  thickness: 0.9,
  ior: 1.76,
  clearcoat: 1.0,
  clearcoatRoughness: 0.02,
  transparent: true,
  opacity: 0.95,
  envMapIntensity: 1.8,
  attenuationColor: new THREE.Color(0xff2040),
  attenuationDistance: 2.0
});

const goldChatonMat = new THREE.MeshPhysicalMaterial({
  color: 0xe6bd54,
  metalness: 1.0,
  roughness: 0.18,
  clearcoat: 0.65,
  clearcoatRoughness: 0.1,
  envMapIntensity: 1.55
});

const handMat = new THREE.MeshPhysicalMaterial({
  color: 0x1d4a9c,
  metalness: 1.0,
  roughness: 0.14,
  clearcoat: 0.9,
  clearcoatRoughness: 0.05,
  envMapIntensity: 1.9
});

const springMat = new THREE.MeshPhysicalMaterial({
  color: 0x172c57,
  metalness: 1.0,
  roughness: 0.18,
  clearcoat: 0.8,
  clearcoatRoughness: 0.08,
  envMapIntensity: 1.7,
  side: THREE.DoubleSide
});

const hairspringMat = new THREE.MeshPhysicalMaterial({
  color: 0x0d2f66,
  metalness: 1.0,
  roughness: 0.13,
  clearcoat: 1.0,
  clearcoatRoughness: 0.04,
  envMapIntensity: 2.0,
  side: THREE.DoubleSide
});

// -----------------------------------------------------------------------------
// Geometry helpers for merged parts
// -----------------------------------------------------------------------------

function transformGeo(geo: THREE.BufferGeometry, pos: THREE.Vector3, rotY = 0, rotX = 0): THREE.BufferGeometry {
  const m = new THREE.Matrix4();
  const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(rotX, rotY, 0));
  m.compose(pos, q, new THREE.Vector3(1, 1, 1));
  geo.applyMatrix4(m);
  return geo;
}

function cylinderGeo(radius: number, thickness: number, radialSegments = 20): THREE.BufferGeometry {
  const g = new THREE.CylinderGeometry(radius, radius, thickness, radialSegments);
  return g;
}

function boxGeo(sx: number, sy: number, sz: number): THREE.BufferGeometry {
  return new THREE.BoxGeometry(sx, sy, sz);
}

function mergeAll(geos: THREE.BufferGeometry[]): THREE.BufferGeometry {
  const merged = mergeGeometries(geos, false);
  if (merged) return merged;
  // Fallback: return first geometry (should not happen)
  return geos[0];
}

// -----------------------------------------------------------------------------
// Layout / kinematics constants
// -----------------------------------------------------------------------------

const MODULE = 0.1;

// Train data
const barrelTeeth = 72;
const centerTeeth = 80;
const thirdTeeth = 75;
const fourthTeeth = 80;
const escapeTeeth = 15;

const barrelRadius = MODULE * barrelTeeth / 2; // 3.6
const centerRadius = MODULE * centerTeeth / 2; // 4.0
const thirdRadius = MODULE * thirdTeeth / 2; // 3.75
const fourthRadius = MODULE * fourthTeeth / 2; // 4.0
const escapeRadius = MODULE * escapeTeeth / 2; // 0.75

const centerPinionLeaves = 12;
const thirdPinionLeaves = 10;
const fourthPinionLeaves = 10;
const escapePinionLeaves = 8;

const centerPinionRadius = MODULE * centerPinionLeaves / 2; // 0.6
const thirdPinionRadius = MODULE * thirdPinionLeaves / 2; // 0.5
const fourthPinionRadius = MODULE * fourthPinionLeaves / 2; // 0.5
const escapePinionRadius = MODULE * escapePinionLeaves / 2; // 0.4

// Motion works
const cannonPinionTeeth = 10;
const minuteWheelTeeth = 30;
const minutePinionLeaves = 8;
const hourWheelTeeth = 32;
const cannonPinionRadius = MODULE * cannonPinionTeeth / 2; // 0.5
const minuteWheelRadius = MODULE * minuteWheelTeeth / 2; // 1.5
const minutePinionRadius = MODULE * minutePinionLeaves / 2; // 0.4
const hourWheelRadius = MODULE * hourWheelTeeth / 2; // 1.6

// Axes positions in x-z plane (mm)
const AX_BARREL: Pt2 = { x: -4.2, z: 0.0 };
const AX_CENTER: Pt2 = { x: 0.0, z: 0.0 };
const AX_THIRD: Pt2 = { x: 4.5 * Math.cos(Math.PI * 70 / 180), z: 4.5 * Math.sin(Math.PI * 70 / 180) }; // (1.539, 4.228)
const AX_FOURTH: Pt2 = { x: AX_THIRD.x + 4.25, z: AX_THIRD.z }; // (5.789, 4.228)
const AX_ESCAPE: Pt2 = {
  x: AX_FOURTH.x + 4.4 * Math.cos(-Math.PI * 70 / 180),
  z: AX_FOURTH.z + 4.4 * Math.sin(-Math.PI * 70 / 180)
}; // (7.294, 0.094)

const AX_BALANCE: Pt2 = { x: 9.8, z: -4.8 };
const AX_PALLET: Pt2 = { x: 8.2, z: -1.7 };

const AX_MINUTE_WHEEL: Pt2 = { x: 2.0, z: 0.0 };

// Vertical planes (y)
const Y_BARREL = 1.60;
const Y_CENTER_PINION = 1.62;
const Y_CENTER_WHEEL = 2.55;
const Y_THIRD_PINION = 2.58;
const Y_THIRD_WHEEL = 3.50;
const Y_FOURTH_PINION = 3.53;
const Y_FOURTH_WHEEL = 4.46;
const Y_ESCAPE_PINION = 4.49;
const Y_ESCAPE_WHEEL = 5.38;
const Y_PALLET = 5.38;
const Y_BALANCE = 6.80;
const Y_HAIRSPRING = 7.06;
const Y_BRIDGE_BOTTOM = 7.32;
const BRIDGE_THICKNESS = 0.62;
const Y_BRIDGE_TOP = Y_BRIDGE_BOTTOM + BRIDGE_THICKNESS;
const Y_BALANCE_COCK_BOTTOM = 7.50;
const Y_BALANCE_COCK_TOP = Y_BALANCE_COCK_BOTTOM + 0.64;

const Y_CANNON = 8.28;
const Y_MINUTE_WHEEL = 8.28;
const Y_MINUTE_PINION = 8.86;
const Y_HOUR_WHEEL = 8.86;
const Y_HAND_SECOND = 9.32;
const Y_HAND_MINUTE = 9.58;
const Y_HAND_HOUR = 9.84;

// -----------------------------------------------------------------------------
// Scene root, plate, bridges
// -----------------------------------------------------------------------------

const movementRoot = new THREE.Group();
movementRoot.name = 'movement_root';
scene.add(movementRoot);

const parts: THREE.Object3D[] = [];

type PartMeta = {
  obj: THREE.Object3D;
  base: THREE.Vector3;
  dir: THREE.Vector3;
  dist: number;
  isLabelAnchor?: boolean;
};

const partMeta = new Map<string, PartMeta>();

const MOVE_CENTER = new THREE.Vector3(1.0, 4.2, 0.4);

function registerPart(obj: THREE.Object3D, baseOverride?: THREE.Vector3, explodeDist = 21): void {
  obj.name = obj.name || `part_${parts.length}`;
  obj.traverse((o) => {
    if ((o as THREE.Mesh).isMesh) {
      o.castShadow = true;
      o.receiveShadow = true;
    }
  });
  movementRoot.add(obj);
  parts.push(obj);

  const base = baseOverride ? baseOverride.clone() : obj.position.clone();
  const rel = base.clone().sub(MOVE_CENTER);
  if (rel.length() < 0.8) {
    // deterministic spread for central parts
    const idx = parts.length;
    const a = idx * 2.399963229728653;
    rel.set(Math.cos(a) * 1.2, (idx % 7 - 3) * 0.45, Math.sin(a) * 1.2);
  }
  // deterministic small jitter to guarantee separation of stacked parts
  const idx = parts.length;
  rel.x += Math.sin(idx * 12.9898) * 0.55;
  rel.y += Math.cos(idx * 78.233) * 0.6;
  rel.z += Math.sin(idx * 37.719) * 0.55;
  rel.normalize();
  partMeta.set(obj.name, { obj, base, dir: rel, dist: explodeDist });
}

function registerPartGrouped(obj: THREE.Object3D, baseOverride?: THREE.Vector3): void {
  registerPart(obj, baseOverride);
}

// Main plate
const plateRadius = 15.4;
const plateCenter: Pt2 = { x: 1.0, z: 0.0 };
const plateThickness = 1.35;

const plateShapePts: Pt2[] = [];
{
  // slightly lobed circular plate (still a circle with a small crown/stem notch side)
  const n = 96;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    let r = plateRadius;
    // small notch where stem enters (to the right)
    const da = Math.abs(THREE.MathUtils.euclideanModulo(a - 0.0 + Math.PI, Math.PI * 2) - Math.PI);
    if (da < 0.08) r -= 1.1;
    plateShapePts.push({ x: plateCenter.x + Math.cos(a) * r, z: plateCenter.z + Math.sin(a) * r });
  }
}
const plateGeo = extrudeInXZ(shapeFromPoints(plateShapePts), plateThickness, 0.14);
const mainPlate = new THREE.Mesh(plateGeo, plateMat);
mainPlate.name = 'main_plate';
mainPlate.position.set(0, -plateThickness / 2, 0);
registerPart(mainPlate, new THREE.Vector3(plateCenter.x, 0.0, plateCenter.z), 0);

// A thin darker rim around plate
const plateRim = new THREE.Mesh(
  new THREE.TorusGeometry(plateRadius, 0.16, 14, 120),
  darkBrassMat
);
plateRim.rotation.x = Math.PI / 2;
plateRim.position.set(plateCenter.x, 0.06, plateCenter.z);
plateRim.name = 'plate_rim';
registerPart(plateRim, new THREE.Vector3(plateCenter.x, 0.06, plateCenter.z), 0);

// Perlage top surface disc (slightly above plate) to get a clean texture
const plateTopDisc = new THREE.Mesh(
  new THREE.CircleGeometry(plateRadius - 0.35, 100),
  new THREE.MeshPhysicalMaterial({
    color: 0xd8b55d,
    map: perlageMap,
    metalness: 1.0,
    roughness: 0.25,
    clearcoat: 0.5,
    clearcoatRoughness: 0.2,
    envMapIntensity: 1.35
  })
);
plateTopDisc.rotation.x = -Math.PI / 2;
plateTopDisc.position.set(plateCenter.x, 0.01, plateCenter.z);
plateTopDisc.name = 'plate_perlage';
registerPart(plateTopDisc, new THREE.Vector3(plateCenter.x, 0.01, plateCenter.z), 0);

// -----------------------------------------------------------------------------
// Wheels / pinions
// -----------------------------------------------------------------------------

function angle(a: Pt2, b: Pt2): number {
  return Math.atan2(b.z - a.z, b.x - a.x);
}

// Phases for proper tooth/gap interleaving at t=0 (baked into geometry)
const PH_BARREL = -angle(AX_BARREL, AX_CENTER); // ~0
const PH_CENTER_PINION = -angle(AX_BARREL, AX_CENTER) - Math.PI + Math.PI / centerPinionLeaves;
const PH_CENTER_WHEEL = -angle(AX_CENTER, AX_THIRD);
const PH_THIRD_PINION = -angle(AX_CENTER, AX_THIRD) - Math.PI + Math.PI / thirdPinionLeaves;
const PH_THIRD_WHEEL = -angle(AX_THIRD, AX_FOURTH);
const PH_FOURTH_PINION = -angle(AX_THIRD, AX_FOURTH) - Math.PI + Math.PI / fourthPinionLeaves;
const PH_FOURTH_WHEEL = -angle(AX_FOURTH, AX_ESCAPE);
const PH_ESCAPE_PINION = -angle(AX_FOURTH, AX_ESCAPE) - Math.PI + Math.PI / escapePinionLeaves;
const PH_ESCAPE_WHEEL = 0;
const PH_CANNON = -angle(AX_CENTER, AX_MINUTE_WHEEL);
const PH_MINUTE_WHEEL = -angle(AX_CENTER, AX_MINUTE_WHEEL) - Math.PI + Math.PI / minuteWheelTeeth;
const PH_MINUTE_PINION = -angle(AX_MINUTE_WHEEL, AX_CENTER);
const PH_HOUR_WHEEL = -angle(AX_MINUTE_WHEEL, AX_CENTER) - Math.PI + Math.PI / hourWheelTeeth;

function makeTrainWheel(
  name: string,
  teeth: number,
  radius: number,
  thickness: number,
  spokes: number,
  phase: number,
  posX: number,
  posZ: number,
  posY: number,
  mat: THREE.Material
): THREE.Mesh {
  const geo = createGearGeometry(teeth, radius, MODULE, thickness, spokes, phase);
  const mesh = new THREE.Mesh(geo, mat);
  mesh.name = name;
  mesh.position.set(posX, posY, posZ);
  mesh.userData = {
    teeth,
    pinion: 0,
    radius,
    pinionRadius: 0
  };
  registerPart(mesh, new THREE.Vector3(posX, posY, posZ), 22);
  return mesh;
}

function makePinion(
  name: string,
  leaves: number,
  radius: number,
  thickness: number,
  phase: number,
  posX: number,
  posZ: number,
  posY: number
): THREE.Mesh {
  const geo = createPinionGeometry(leaves, radius, MODULE, thickness, phase);
  const mesh = new THREE.Mesh(geo, steelMat);
  mesh.name = name;
  mesh.position.set(posX, posY, posZ);
  mesh.userData = {
    teeth: leaves,
    pinion: leaves,
    radius,
    pinionRadius: radius
  };
  registerPart(mesh, new THREE.Vector3(posX, posY, posZ), 19);
  return mesh;
}

// Barrel toothed wheel
const barrelMesh = makeTrainWheel(
  'mainspring_barrel',
  barrelTeeth,
  barrelRadius,
  0.36,
  6,
  PH_BARREL,
  AX_BARREL.x,
  AX_BARREL.z,
  Y_BARREL,
  brassMat
);
barrelMesh.userData = { teeth: barrelTeeth, pinion: 0, radius: barrelRadius, pinionRadius: 0 };

// Barrel drum bottom + wall
const drumBottom = new THREE.Mesh(
  cylinderGeo(barrelRadius - 0.35, 0.16, 56),
  darkBrassMat
);
drumBottom.name = 'barrel_drum_bottom';
drumBottom.position.set(AX_BARREL.x, Y_BARREL - 0.45, AX_BARREL.z);
registerPart(drumBottom, drumBottom.position.clone(), 18);

const drumWallShape = new THREE.Shape();
{
  const ro = barrelRadius - 0.16;
  const ri = barrelRadius - 0.42;
  const pts: Pt2[] = [];
  const n = 64;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    pts.push({ x: Math.cos(a) * ro, z: Math.sin(a) * ro });
  }
  drumWallShape.setFromPoints(pts.map((p) => new THREE.Vector2(p.x, p.z)));
  const hole = new THREE.Path();
  const hp: Pt2[] = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    hp.push({ x: Math.cos(a) * ri, z: Math.sin(a) * ri });
  }
  hole.setFromPoints(hp.map((p) => new THREE.Vector2(p.x, p.z)));
  drumWallShape.holes.push(hole);
}
const drumWall = new THREE.Mesh(extrudeInXZ(drumWallShape, 0.85, 0.03), brassMat);
drumWall.name = 'barrel_drum_wall';
drumWall.position.set(AX_BARREL.x, Y_BARREL - 0.15, AX_BARREL.z);
registerPart(drumWall, drumWall.position.clone(), 18);

// Barrel arbor (a vertical pivot/arbor)
const arborParts: THREE.BufferGeometry[] = [];
{
  const shaft = cylinderGeo(0.28, 6.7, 20);
  transformGeo(shaft, new THREE.Vector3(0, 3.35, 0));
  arborParts.push(shaft);
  const cap = cylinderGeo(0.62, 0.22, 24);
  transformGeo(cap, new THREE.Vector3(0, 6.78, 0));
  arborParts.push(cap);
  const hook = boxGeo(0.7, 0.16, 0.22);
  transformGeo(hook, new THREE.Vector3(0.35, 1.55, 0), 0);
  arborParts.push(hook);
}
const arbor = new THREE.Mesh(mergeAll(arborParts), steelMat);
arbor.name = 'arbor';
arbor.position.set(AX_BARREL.x, 0, AX_BARREL.z);
registerPart(arbor, new THREE.Vector3(AX_BARREL.x, 3.4, AX_BARREL.z), 24);

// Mainspring ribbon (spiral)
function createSpiralRibbon(
  innerR: number,
  outerR: number,
  turns: number,
  radialThickness: number,
  height: number,
  samplesPerTurn = 70,
  yOffset = 0
): THREE.BufferGeometry {
  const total = Math.max(20, Math.floor(turns * samplesPerTurn));
  const positions: number[] = [];
  const indices: number[] = [];

  for (let i = 0; i <= total; i++) {
    const u = i / total;
    const r = innerR + (outerR - innerR) * u;
    const ang = turns * Math.PI * 2 * u;
    const c = Math.cos(ang);
    const s = Math.sin(ang);
    const ri = r - radialThickness * 0.5;
    const ro = r + radialThickness * 0.5;
    const y0 = yOffset;
    const y1 = yOffset + height;

    // 4 vertices per station: inner-bottom, inner-top, outer-top, outer-bottom
    positions.push(
      c * ri, y0, s * ri,
      c * ri, y1, s * ri,
      c * ro, y1, s * ro,
      c * ro, y0, s * ro
    );
  }
  for (let i = 0; i < total; i++) {
    const a = i * 4;
    const b = (i + 1) * 4;
    // inner wall
    indices.push(a, b, a + 1, a + 1, b, b + 1);
    // outer wall
    indices.push(a + 3, a + 2, b + 3, b + 3, a + 2, b + 2);
    // top
    indices.push(a + 1, b + 1, a + 2, a + 2, b + 1, b + 2);
    // bottom
    indices.push(a, a + 3, b, b, a + 3, b + 3);
  }
  // end caps (optional)
  for (const end of [0, total]) {
    const a = end * 4;
    indices.push(a, a + 1, a + 2, a, a + 2, a + 3);
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

const mainspringGeo = createSpiralRibbon(1.05, 3.02, 5.5, 0.075, 0.72, 76, 0.0);
const mainspring = new THREE.Mesh(mainspringGeo, springMat);
mainspring.name = 'mainspring';
mainspring.position.set(AX_BARREL.x, Y_BARREL + 0.12, AX_BARREL.z);
mainspring.geometry.rotateY(0.6);
registerPart(mainspring, new THREE.Vector3(AX_BARREL.x, Y_BARREL + 0.48, AX_BARREL.z), 20);

// Center wheel + pinion
const centerPinion = makePinion(
  'center_pinion',
  centerPinionLeaves,
  centerPinionRadius,
  0.62,
  PH_CENTER_PINION,
  AX_CENTER.x,
  AX_CENTER.z,
  Y_CENTER_PINION
);
const centerWheel = makeTrainWheel(
  'center_wheel',
  centerTeeth,
  centerRadius,
  0.30,
  5,
  PH_CENTER_WHEEL,
  AX_CENTER.x,
  AX_CENTER.z,
  Y_CENTER_WHEEL,
  steelMat
);
centerWheel.userData = {
  teeth: centerTeeth,
  pinion: centerPinionLeaves,
  radius: centerRadius,
  pinionRadius: centerPinionRadius
};

// Third wheel + pinion
const thirdPinion = makePinion(
  'third_pinion',
  thirdPinionLeaves,
  thirdPinionRadius,
  0.62,
  PH_THIRD_PINION,
  AX_THIRD.x,
  AX_THIRD.z,
  Y_THIRD_PINION
);
const thirdWheel = makeTrainWheel(
  'third_wheel',
  thirdTeeth,
  thirdRadius,
  0.30,
  5,
  PH_THIRD_WHEEL,
  AX_THIRD.x,
  AX_THIRD.z,
  Y_THIRD_WHEEL,
  steelMat
);
thirdWheel.userData = {
  teeth: thirdTeeth,
  pinion: thirdPinionLeaves,
  radius: thirdRadius,
  pinionRadius: thirdPinionRadius
};

// Fourth wheel + pinion
const fourthPinion = makePinion(
  'fourth_pinion',
  fourthPinionLeaves,
  fourthPinionRadius,
  0.62,
  PH_FOURTH_PINION,
  AX_FOURTH.x,
  AX_FOURTH.z,
  Y_FOURTH_PINION
);
const fourthWheel = makeTrainWheel(
  'fourth_wheel',
  fourthTeeth,
  fourthRadius,
  0.30,
  5,
  PH_FOURTH_WHEEL,
  AX_FOURTH.x,
  AX_FOURTH.z,
  Y_FOURTH_WHEEL,
  steelMat
);
fourthWheel.userData = {
  teeth: fourthTeeth,
  pinion: fourthPinionLeaves,
  radius: fourthRadius,
  pinionRadius: fourthPinionRadius
};

// Escape wheel + pinion
const escapePinion = makePinion(
  'escape_pinion',
  escapePinionLeaves,
  escapePinionRadius,
  0.62,
  PH_ESCAPE_PINION,
  AX_ESCAPE.x,
  AX_ESCAPE.z,
  Y_ESCAPE_PINION
);
const escapeWheel = makeTrainWheel(
  'escape_wheel',
  escapeTeeth,
  escapeRadius,
  0.24,
  4,
  PH_ESCAPE_WHEEL,
  AX_ESCAPE.x,
  AX_ESCAPE.z,
  Y_ESCAPE_WHEEL,
  steelMat
);
// Escape wheel special: club teeth are a little deeper; keep teeth data exact
escapeWheel.userData = {
  teeth: escapeTeeth,
  pinion: escapePinionLeaves,
  radius: escapeRadius,
  pinionRadius: escapePinionRadius
};

// -----------------------------------------------------------------------------
// Pallet fork + pallet stones + impulse pin
// -----------------------------------------------------------------------------

const palletAngleToEscape = angle(AX_PALLET, AX_ESCAPE); // ~2.035 rad
const palletAngleToBalance = angle(AX_PALLET, AX_BALANCE);

const palletForkGeos: THREE.BufferGeometry[] = [];
{
  // Hub
  const hub = cylinderGeo(0.44, 0.55, 24);
  transformGeo(hub, new THREE.Vector3(0, 0, 0));
  palletForkGeos.push(hub);

  // Main lever bar towards fork horns (negative local x = towards balance)
  const barLen = 2.30;
  const bar = boxGeo(barLen, 0.42, 0.22);
  transformGeo(bar, new THREE.Vector3(-0.05 - barLen * 0.5, 0, 0), 0);
  palletForkGeos.push(bar);

  // Two fork horns
  const hornLen = 0.58;
  for (const sign of [-1, 1]) {
    const horn = boxGeo(hornLen, 0.36, 0.11);
    transformGeo(horn, new THREE.Vector3(-2.43 - hornLen * 0.5, 0, sign * 0.27), 0);
    palletForkGeos.push(horn);
  }

  // Two pallet arms
  const armAngles = [25, -25].map((d) => THREE.MathUtils.degToRad(d));
  const armLen = 1.10;
  for (const a of armAngles) {
    const arm = boxGeo(armLen, 0.38, 0.16);
    transformGeo(arm, new THREE.Vector3(0.26 + armLen * 0.5, 0, 0), -a);
    // Note: transformGeo applies position in rotated? We need center along rotated direction
  }
}
// Build pallet arms correctly (position along direction)
{
  const armAngles = [25, -25].map((d) => THREE.MathUtils.degToRad(d));
  const armLen = 1.10;
  for (const a of armAngles) {
    const arm = boxGeo(armLen, 0.38, 0.16);
    arm.translate(armLen * 0.5 + 0.26, 0, 0);
    arm.rotateY(-a);
    palletForkGeos.push(arm);
  }
}
const palletForkGeo = mergeAll(palletForkGeos);
// Orient fork geometry: local +x points toward escape at rotation 0
palletForkGeo.rotateY(-palletAngleToEscape);
const palletFork = new THREE.Mesh(palletForkGeo, steelMat);
palletFork.name = 'pallet_fork';
palletFork.position.set(AX_PALLET.x, Y_PALLET, AX_PALLET.z);
registerPart(palletFork, new THREE.Vector3(AX_PALLET.x, Y_PALLET, AX_PALLET.z), 23);

// Pallet stones: red jewels at arm tips.
const palletStoneMeshes: THREE.Mesh[] = [];
const palletStoneOffsets: { angle: number; dist: number; y: number }[] = [];
for (let i = 0; i < 2; i++) {
  const localAngle = (i === 0 ? 1 : -1) * THREE.MathUtils.degToRad(25);
  const dist = 1.32;
  const stone = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.32, 0.22), rubyMat);
  stone.name = `pallet_stone_${i + 1}`;
  const worldAngle = palletAngleToEscape + localAngle;
  stone.position.set(
    AX_PALLET.x + Math.cos(worldAngle) * dist,
    Y_PALLET,
    AX_PALLET.z + Math.sin(worldAngle) * dist
  );
  registerPart(stone, stone.position.clone(), 16);
  palletStoneMeshes.push(stone);
  palletStoneOffsets.push({ angle: localAngle, dist, y: Y_PALLET });
}

// Impulse pin on balance (separate mesh, moves with balance)
const impulseRadius = 0.70;
const balanceToPalletAngle = angle(AX_BALANCE, AX_PALLET);
const impulsePin = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 1.5, 16), rubyMat);
impulsePin.name = 'impulse_pin';
{
  const a = balanceToPalletAngle;
  impulsePin.position.set(
    AX_BALANCE.x + Math.cos(a) * impulseRadius,
    5.86,
    AX_BALANCE.z + Math.sin(a) * impulseRadius
  );
}
registerPart(impulsePin, impulsePin.position.clone(), 15);

// -----------------------------------------------------------------------------
// Balance wheel, hairspring, stud
// -----------------------------------------------------------------------------

const balanceRadius = 3.0;
const balanceGeo = createRingWheelGeometry(balanceRadius, 2.63, 0.34, 4, 0.42);
// add rim screws (merged)
const balanceScrewGeos: THREE.BufferGeometry[] = [];
for (let i = 0; i < 10; i++) {
  const a = (i / 10) * Math.PI * 2;
  const s = cylinderGeo(0.12, 0.52, 10);
  transformGeo(s, new THREE.Vector3(Math.cos(a) * (balanceRadius - 0.18), 0, Math.sin(a) * (balanceRadius - 0.18)));
  balanceScrewGeos.push(s);
}
const balanceFinalGeo = mergeAll([balanceGeo, ...balanceScrewGeos]);
const balanceWheel = new THREE.Mesh(balanceFinalGeo, brassMat);
balanceWheel.name = 'balance_wheel';
balanceWheel.position.set(AX_BALANCE.x, Y_BALANCE, AX_BALANCE.z);
registerPart(balanceWheel, new THREE.Vector3(AX_BALANCE.x, Y_BALANCE, AX_BALANCE.z), 25);

// Balance staff (vertical, beneath balance)
const balanceStaff = new THREE.Mesh(
  new THREE.CylinderGeometry(0.20, 0.20, 6.5, 18),
  steelMat
);
balanceStaff.name = 'balance_staff';
balanceStaff.position.set(AX_BALANCE.x, 3.7, AX_BALANCE.z);
registerPart(balanceStaff, balanceStaff.position.clone(), 16);

// Hairspring: flat spiral ribbon
const hairspringGeo = createSpiralRibbon(0.68, 2.25, 7.0, 0.025, 0.10, 84, 0.0);
hairspringGeo.rotateY(0.35);
const hairspring = new THREE.Mesh(hairspringGeo, hairspringMat);
hairspring.name = 'hairspring';
hairspring.position.set(AX_BALANCE.x, Y_HAIRSPRING, AX_BALANCE.z);
registerPart(hairspring, new THREE.Vector3(AX_BALANCE.x, Y_HAIRSPRING, AX_BALANCE.z), 24);

// Stud at outer hairspring end
const studAngle = 0.35 + 7.0 * Math.PI * 2; // outer end angle approx
const studR = 2.28;
const stud = new THREE.Mesh(
  mergeAll([
    transformGeo(cylinderGeo(0.22, 0.7, 16), new THREE.Vector3(0, 0, 0)),
    transformGeo(boxGeo(0.45, 0.18, 0.3), new THREE.Vector3(0.28, 0, 0))
  ]),
  steelMat
);
stud.name = 'stud';
stud.position.set(
  AX_BALANCE.x + Math.cos(0.35 + Math.PI * 2 * 0.0) * studR,
  Y_HAIRSPRING + 0.12,
  AX_BALANCE.z + Math.sin(0.35) * studR
);
// Put it at the actual outer end angle
{
  const endAng = 0.35 + 7.0 * Math.PI * 2;
  stud.position.set(
    AX_BALANCE.x + Math.cos(endAng) * 2.25,
    Y_HAIRSPRING + 0.10,
    AX_BALANCE.z + Math.sin(endAng) * 2.25
  );
  stud.rotation.y = -endAng;
}
registerPart(stud, stud.position.clone(), 18);

// -----------------------------------------------------------------------------
// Bridges
// -----------------------------------------------------------------------------

function bridgeNameAndPlace(
  name: string,
  a: Pt2,
  ra: number,
  b: Pt2,
  rb: number,
  yBottom: number,
  mat: THREE.Material,
  dist = 20
): THREE.Mesh {
  const geo = createCapsuleBridgeGeometry(a, ra, b, rb, BRIDGE_THICKNESS);
  const m = new THREE.Mesh(geo, mat);
  m.name = name;
  m.position.set(0, yBottom + BRIDGE_THICKNESS / 2, 0);
  registerPart(m, new THREE.Vector3((a.x + b.x) * 0.5, yBottom + BRIDGE_THICKNESS * 0.5, (a.z + b.z) * 0.5), dist);
  return m;
}

const barrelBridge = bridgeNameAndPlace(
  'barrel_bridge',
  AX_BARREL,
  1.45,
  { x: -12.8, z: -0.4 },
  1.05,
  Y_BRIDGE_BOTTOM,
  bridgeGiltMat
);

const centerBridge = bridgeNameAndPlace(
  'center_bridge',
  AX_CENTER,
  1.05,
  { x: 0.2, z: -11.9 },
  0.85,
  Y_BRIDGE_BOTTOM,
  bridgeMat
);

const thirdBridge = bridgeNameAndPlace(
  'third_bridge',
  AX_THIRD,
  1.05,
  { x: -1.4, z: 11.8 },
  0.84,
  Y_BRIDGE_BOTTOM,
  bridgeMat
);

const fourthBridge = bridgeNameAndPlace(
  'fourth_bridge',
  AX_FOURTH,
  1.07,
  { x: 10.8, z: 9.6 },
  0.86,
  Y_BRIDGE_BOTTOM,
  bridgeMat
);

const escapeBridge = bridgeNameAndPlace(
  'escape_bridge',
  AX_ESCAPE,
  0.85,
  { x: 13.2, z: 1.6 },
  0.78,
  Y_BRIDGE_BOTTOM,
  bridgeMat
);

const palletBridge = bridgeNameAndPlace(
  'pallet_bridge',
  AX_PALLET,
  0.78,
  { x: 13.0, z: -1.1 },
  0.75,
  Y_BRIDGE_BOTTOM,
  bridgeMat
);

// Balance cock (more elaborate: boss + arm from plate side)
const balanceCockShapePts = circlePoints(AX_BALANCE.x, AX_BALANCE.z, 1.25, 44).concat(
  circlePoints(12.9, -7.9, 1.0, 36)
);
const balanceCockHull = convexHull(balanceCockShapePts);
const balanceCockGeo = extrudeInXZ(shapeFromPoints(balanceCockHull), 0.64, 0.06);
const balanceCock = new THREE.Mesh(balanceCockGeo, bridgeGiltMat);
balanceCock.name = 'balance_cock';
balanceCock.position.set(0, Y_BALANCE_COCK_BOTTOM + 0.64 / 2, 0);
registerPart(balanceCock, new THREE.Vector3(10.5, Y_BALANCE_COCK_BOTTOM, -5.5), 22);

// Engraved text plate on the center bridge/train bridge (a separate thin plane with text canvas)
function engravedTextTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 1024;
  c.height = 192;
  const ctx = c.getContext('2d');
  if (ctx) {
    ctx.clearRect(0, 0, c.width, c.height);
    ctx.font = '600 58px Georgia, "Times New Roman", serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.lineWidth = 2.2;
    ctx.strokeStyle = 'rgba(55,62,75,0.9)';
    ctx.fillStyle = 'rgba(245,248,255,0.92)';
    const txt = 'UNITAS 6497  17 JEWELS  SWISS MADE';
    ctx.strokeText(txt, c.width / 2, c.height / 2);
    ctx.fillText(txt, c.width / 2, c.height / 2);
    // subtle shadow below
    ctx.globalAlpha = 0.35;
    ctx.fillStyle = '#11161f';
    ctx.fillText(txt, c.width / 2 + 2, c.height / 2 + 3);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}
const textGeo = new THREE.PlaneGeometry(8.2, 1.55);
const textMat = new THREE.MeshBasicMaterial({
  map: engravedTextTexture(),
  transparent: true,
  depthWrite: false,
  opacity: 0.92,
  side: THREE.DoubleSide
});
const engraving = new THREE.Mesh(textGeo, textMat);
engraving.name = 'bridge_engraving';
engraving.rotation.x = -Math.PI / 2;
engraving.rotation.z = -0.18;
engraving.position.set(4.7, Y_BRIDGE_BOTTOM + BRIDGE_THICKNESS + 0.02, 6.2);
registerPart(engraving, engraving.position.clone(), 0);

// -----------------------------------------------------------------------------
// Motion works
// -----------------------------------------------------------------------------

const cannonPinion = makePinion(
  'cannon_pinion',
  cannonPinionTeeth,
  cannonPinionRadius,
  0.40,
  PH_CANNON,
  AX_CENTER.x,
  AX_CENTER.z,
  Y_CANNON
);
cannonPinion.userData = {
  teeth: cannonPinionTeeth,
  pinion: 0,
  radius: cannonPinionRadius,
  pinionRadius: 0
};

const minuteWheel = makeTrainWheel(
  'minute_wheel',
  minuteWheelTeeth,
  minuteWheelRadius,
  0.34,
  4,
  PH_MINUTE_WHEEL,
  AX_MINUTE_WHEEL.x,
  AX_MINUTE_WHEEL.z,
  Y_MINUTE_WHEEL,
  brassMat
);
minuteWheel.userData = {
  teeth: minuteWheelTeeth,
  pinion: minutePinionLeaves,
  radius: minuteWheelRadius,
  pinionRadius: minutePinionRadius
};

const minutePinion = makePinion(
  'minute_pinion',
  minutePinionLeaves,
  minutePinionRadius,
  0.40,
  PH_MINUTE_PINION,
  AX_MINUTE_WHEEL.x,
  AX_MINUTE_WHEEL.z,
  Y_MINUTE_PINION
);

const hourWheel = makeTrainWheel(
  'hour_wheel',
  hourWheelTeeth,
  hourWheelRadius,
  0.34,
  4,
  PH_HOUR_WHEEL,
  AX_CENTER.x,
  AX_CENTER.z,
  Y_HOUR_WHEEL,
  brassMat
);
hourWheel.userData = {
  teeth: hourWheelTeeth,
  pinion: 0,
  radius: hourWheelRadius,
  pinionRadius: 0
};

// -----------------------------------------------------------------------------
// Hands
// -----------------------------------------------------------------------------

function makeHandGeometry(length: number, width: number, thickness: number): THREE.BufferGeometry {
  // A slender tapered hand pointing along +z at rotation 0.
  const shape = new THREE.Shape();
  const w = width * 0.5;
  shape.moveTo(-w * 1.25, 0.0);
  shape.lineTo(-w * 0.7, 0.22);
  shape.lineTo(-w * 0.55, length * 0.72);
  shape.lineTo(-w * 0.18, length);
  shape.lineTo(w * 0.18, length);
  shape.lineTo(w * 0.55, length * 0.72);
  shape.lineTo(w * 0.7, 0.22);
  shape.lineTo(w * 1.25, 0.0);
  shape.closePath();
  // shape is in XY where Y will map to world Z after rotateX(+PI/2)
  const geo = extrudeInXZ(shape, thickness, 0.015);
  // Actually extrudeInXZ maps shape Y to world Z, so it already points along +Z.
  return geo;
}

const secondHand = new THREE.Mesh(makeHandGeometry(4.6, 0.18, 0.10), handMat);
secondHand.name = 'second_hand';
secondHand.position.set(AX_FOURTH.x, Y_HAND_SECOND, AX_FOURTH.z);
registerPart(secondHand, secondHand.position.clone(), 20);

const minuteHand = new THREE.Mesh(makeHandGeometry(5.8, 0.30, 0.12), handMat);
minuteHand.name = 'minute_hand';
minuteHand.position.set(AX_CENTER.x, Y_HAND_MINUTE, AX_CENTER.z);
registerPart(minuteHand, minuteHand.position.clone(), 20);

const hourHand = new THREE.Mesh(makeHandGeometry(4.0, 0.42, 0.14), handMat);
hourHand.name = 'hour_hand';
hourHand.position.set(AX_CENTER.x, Y_HAND_HOUR, AX_CENTER.z);
registerPart(hourHand, hourHand.position.clone(), 20);

// Hand hubs / center caps
const handCaps: THREE.Mesh[] = [];
for (const [name, x, z, y] of [
  ['hand_cap_second', AX_FOURTH.x, AX_FOURTH.z, Y_HAND_SECOND],
  ['hand_cap_minute', AX_CENTER.x, AX_CENTER.z, Y_HAND_MINUTE],
  ['hand_cap_hour', AX_CENTER.x, AX_CENTER.z, Y_HAND_HOUR]
] as [string, number, number, number][]) {
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 0.12, 18), bluedSteelMat);
  cap.name = name;
  cap.position.set(x, y + 0.07, z);
  registerPart(cap, cap.position.clone(), 15);
  handCaps.push(cap);
}

// -----------------------------------------------------------------------------
// Mainspring ratchet wheel, crown wheel, click
// -----------------------------------------------------------------------------

// Ratchet wheel on barrel arbor (above barrel bridge)
const ratchetRadius = 2.25;
const ratchetShape = makeGearShape(40, ratchetRadius, MODULE * 0.9, 0, 1, 1, 0.9, 1.2);
const ratchetGeo = extrudeInXZ(ratchetShape, 0.32, 0.015);
const ratchetWheel = new THREE.Mesh(ratchetGeo, steelMat);
ratchetWheel.name = 'ratchet_wheel';
ratchetWheel.position.set(AX_BARREL.x, Y_BRIDGE_TOP + 0.22, AX_BARREL.z);
ratchetWheel.userData = { teeth: 40, pinion: 0, radius: ratchetRadius, pinionRadius: 0 };
registerPart(ratchetWheel, ratchetWheel.position.clone(), 20);

// Crown wheel (engages ratchet, at the stem)
const crownWheelRadius = 1.55;
const crownWheelShape = makeGearShape(28, crownWheelRadius, MODULE * 0.9, 4, 0.7, 0.2, 0.9, 1.2);
const crownWheelGeo = extrudeInXZ(crownWheelShape, 0.30, 0.015);
const crownWheel = new THREE.Mesh(crownWheelGeo, steelMat);
crownWheel.name = 'crown_wheel';
crownWheel.position.set(-9.1, Y_BRIDGE_TOP + 0.24, 2.2);
crownWheel.userData = { teeth: 28, pinion: 0, radius: crownWheelRadius, pinionRadius: 0 };
registerPart(crownWheel, crownWheel.position.clone(), 20);

// Click
const clickGeos: THREE.BufferGeometry[] = [];
{
  const arm = boxGeo(2.2, 0.28, 0.30);
  transformGeo(arm, new THREE.Vector3(1.0, 0, 0));
  clickGeos.push(arm);
  const pivot = cylinderGeo(0.28, 0.45, 18);
  transformGeo(pivot, new THREE.Vector3(0, 0, 0));
  clickGeos.push(pivot);
  const nose = cylinderGeo(0.14, 0.34, 12);
  transformGeo(nose, new THREE.Vector3(2.1, 0, 0.18));
  clickGeos.push(nose);
}
const click = new THREE.Mesh(mergeAll(clickGeos), steelMat);
click.name = 'click';
click.position.set(-8.2, Y_BRIDGE_TOP + 0.36, 0.9);
click.rotation.y = -0.45;
registerPart(click, click.position.clone(), 18);

// -----------------------------------------------------------------------------
// Stem, crown, setting lever
// -----------------------------------------------------------------------------

const stem = new THREE.Mesh(
  mergeAll([
    transformGeo(cylinderGeo(0.32, 0.22, 18), new THREE.Vector3(0, 0, 0)),
    transformGeo(cylinderGeo(0.30, 0.22, 18), new THREE.Vector3(0.7, 0, 0)),
    transformGeo(cylinderGeo(0.28, 0.22, 18), new THREE.Vector3(1.4, 0, 0))
  ]),
  steelMat
);
stem.name = 'stem';
stem.rotation.z = Math.PI / 2;
stem.position.set(12.0, Y_BRIDGE_TOP + 0.50, 0.0);
registerPart(stem, stem.position.clone(), 22);

const crownGeos: THREE.BufferGeometry[] = [];
{
  // Crown: fluted knob at the right end
  const knob = cylinderGeo(2.25, 2.8, 32);
  transformGeo(knob, new THREE.Vector3(0, 0, 0));
  crownGeos.push(knob);
  // flutes / knurling
  for (let i = 0; i < 24; i++) {
    const a = (i / 24) * Math.PI * 2;
    const flute = boxGeo(0.16, 2.9, 0.22);
    transformGeo(flute, new THREE.Vector3(Math.cos(a) * 2.28, 0, Math.sin(a) * 2.28), 0);
    crownGeos.push(flute);
  }
  const neck = cylinderGeo(0.55, 1.3, 18);
  transformGeo(neck, new THREE.Vector3(-2.0, 0, 0));
  crownGeos.push(neck);
}
const crown = new THREE.Mesh(mergeAll(crownGeos), steelMat);
crown.name = 'crown';
crown.rotation.z = Math.PI / 2;
crown.position.set(17.4, Y_BRIDGE_TOP + 0.50, 0.0);
registerPart(crown, crown.position.clone(), 28);

const settingLever = new THREE.Mesh(
  mergeAll([
    transformGeo(boxGeo(2.8, 0.26, 0.35), new THREE.Vector3(1.4, 0, 0)),
    transformGeo(cylinderGeo(0.30, 0.44, 16), new THREE.Vector3(0, 0, 0)),
    transformGeo(boxGeo(0.65, 0.22, 0.28), new THREE.Vector3(2.7, 0, 0.28), 0.55)
  ]),
  steelMat
);
settingLever.name = 'setting_lever';
settingLever.position.set(8.3, Y_BRIDGE_TOP + 0.38, 0.8);
settingLever.rotation.y = 0.18;
registerPart(settingLever, settingLever.position.clone(), 19);

// -----------------------------------------------------------------------------
// Jewels and chatons
// -----------------------------------------------------------------------------

type JewelPlacement = {
  x: number;
  z: number;
  y: number;
  r?: number;
  chaton?: boolean;
};

const jewelPlacements: JewelPlacement[] = [
  // Barrel arbor: lower and upper
  { x: AX_BARREL.x, z: AX_BARREL.z, y: 0.22, r: 0.48 },
  { x: AX_BARREL.x, z: AX_BARREL.z, y: Y_BRIDGE_TOP + 0.24, r: 0.48 },
  // Center: lower and upper
  { x: AX_CENTER.x, z: AX_CENTER.z, y: 0.22, r: 0.44 },
  { x: AX_CENTER.x, z: AX_CENTER.z, y: Y_BRIDGE_TOP + 0.22, r: 0.44 },
  // Third
  { x: AX_THIRD.x, z: AX_THIRD.z, y: 0.22, r: 0.42 },
  { x: AX_THIRD.x, z: AX_THIRD.z, y: Y_BRIDGE_TOP + 0.22, r: 0.42 },
  // Fourth
  { x: AX_FOURTH.x, z: AX_FOURTH.z, y: 0.22, r: 0.42 },
  { x: AX_FOURTH.x, z: AX_FOURTH.z, y: Y_BRIDGE_TOP + 0.22, r: 0.42 },
  // Escape
  { x: AX_ESCAPE.x, z: AX_ESCAPE.z, y: 0.22, r: 0.38 },
  { x: AX_ESCAPE.x, z: AX_ESCAPE.z, y: Y_BRIDGE_TOP + 0.20, r: 0.38 },
  // Pallet fork
  { x: AX_PALLET.x, z: AX_PALLET.z, y: 0.22, r: 0.38 },
  { x: AX_PALLET.x, z: AX_PALLET.z, y: Y_BRIDGE_TOP + 0.20, r: 0.38 },
  // Balance: lower and upper
  { x: AX_BALANCE.x, z: AX_BALANCE.z, y: 0.26, r: 0.62 },
  { x: AX_BALANCE.x, z: AX_BALANCE.z, y: Y_BALANCE_COCK_TOP + 0.10, r: 0.62 },
  // Motion works: minute wheel, minute pinion, hour wheel
  { x: AX_MINUTE_WHEEL.x, z: AX_MINUTE_WHEEL.z, y: 0.24, r: 0.38 },
  { x: AX_MINUTE_WHEEL.x, z: AX_MINUTE_WHEEL.z, y: Y_MINUTE_PINION + 0.28, r: 0.34 },
  { x: AX_CENTER.x, z: AX_CENTER.z, y: Y_HOUR_WHEEL + 0.28, r: 0.42 }
];

const jewelMeshes: THREE.Mesh[] = [];
const chatonMeshes: THREE.Mesh[] = [];

for (let i = 0; i < jewelPlacements.length; i++) {
  const jp = jewelPlacements[i];
  const r = jp.r ?? 0.42;
  const y = jp.y;

  const jewel = new THREE.Mesh(
    new THREE.CylinderGeometry(r, r * 0.92, 0.30, 24),
    rubyMat
  );
  jewel.name = `jewel_${i + 1}`;
  jewel.position.set(jp.x, y, jp.z);
  registerPart(jewel, jewel.position.clone(), 15);
  jewelMeshes.push(jewel);

  // golden chaton ring around jewel
  const chaton = new THREE.Mesh(
    new THREE.TorusGeometry(r + 0.12, 0.12, 10, 28),
    goldChatonMat
  );
  chaton.rotation.x = Math.PI / 2;
  chaton.name = `chaton_${i + 1}`;
  chaton.position.set(jp.x, y - 0.02, jp.z);
  registerPart(chaton, chaton.position.clone(), 15);
  chatonMeshes.push(chaton);

  // small oil sink / pivot dot in center
  const pivot = new THREE.Mesh(
    new THREE.CylinderGeometry(r * 0.32, r * 0.32, 0.36, 16),
    darkSteelMat
  );
  pivot.name = `jewel_pivot_${i + 1}`;
  pivot.position.set(jp.x, y + 0.02, jp.z);
  registerPart(pivot, pivot.position.clone(), 15);
}

// -----------------------------------------------------------------------------
// Screws (heat-blued, slotted)
// -----------------------------------------------------------------------------

type ScrewPlacement = { x: number; z: number; y: number; r?: number; rot?: number };

const screwPlacements: ScrewPlacement[] = [
  // barrel bridge
  { x: -12.2, z: -0.3, y: Y_BRIDGE_TOP + 0.22, r: 0.45, rot: 0.4 },
  { x: -7.7, z: 1.1, y: Y_BRIDGE_TOP + 0.22, r: 0.40, rot: 1.2 },
  { x: -7.8, z: -1.6, y: Y_BRIDGE_TOP + 0.22, r: 0.38, rot: 2.1 },
  // center bridge
  { x: 0.2, z: -11.2, y: Y_BRIDGE_TOP + 0.22, r: 0.42, rot: 0.7 },
  { x: -0.8, z: -6.3, y: Y_BRIDGE_TOP + 0.22, r: 0.36, rot: 1.8 },
  // third bridge
  { x: -0.9, z: 11.2, y: Y_BRIDGE_TOP + 0.22, r: 0.38, rot: 2.4 },
  // fourth bridge
  { x: 10.3, z: 9.1, y: Y_BRIDGE_TOP + 0.22, r: 0.40, rot: 0.3 },
  { x: 8.5, z: 7.3, y: Y_BRIDGE_TOP + 0.22, r: 0.34, rot: 1.5 },
  // escape bridge
  { x: 12.7, z: 1.5, y: Y_BRIDGE_TOP + 0.22, r: 0.36, rot: 2.7 },
  // pallet bridge
  { x: 12.5, z: -1.0, y: Y_BRIDGE_TOP + 0.22, r: 0.36, rot: 1.0 },
  // balance cock
  { x: 12.6, z: -7.7, y: Y_BALANCE_COCK_TOP + 0.20, r: 0.42, rot: 0.9 },
  { x: 10.8, z: -5.5, y: Y_BALANCE_COCK_TOP + 0.20, r: 0.34, rot: 2.0 }
];

for (let i = 0; i < screwPlacements.length; i++) {
  const sp = screwPlacements[i];
  const r = sp.r ?? 0.38;
  const geos: THREE.BufferGeometry[] = [];
  const head = cylinderGeo(r, 0.20, 20);
  transformGeo(head, new THREE.Vector3(0, 0, 0));
  geos.push(head);
  // slot: a dark thin box sitting in head top (merged as geometry, slight raised)
  const slot = boxGeo(r * 1.8, 0.08, r * 0.22);
  transformGeo(slot, new THREE.Vector3(0, 0.12, 0), sp.rot ?? 0);
  geos.push(slot);
  const screw = new THREE.Mesh(mergeAll(geos), bluedSteelMat);
  screw.name = `screw_${i + 1}`;
  screw.position.set(sp.x, sp.y, sp.z);
  registerPart(screw, screw.position.clone(), 14);
}

// Additional decorative bridge screws (plain)
for (let i = 0; i < 6; i++) {
  const a = (i / 6) * Math.PI * 2 + 0.3;
  const r = 13.9;
  const x = plateCenter.x + Math.cos(a) * r;
  const z = plateCenter.z + Math.sin(a) * r;
  const screwGeo = mergeAll([
    transformGeo(cylinderGeo(0.36, 0.18, 16), new THREE.Vector3(0, 0, 0)),
    transformGeo(boxGeo(0.68, 0.07, 0.08), new THREE.Vector3(0, 0.11, 0), a)
  ]);
  const screw = new THREE.Mesh(screwGeo, bluedSteelMat);
  screw.name = `plate_screw_${i + 1}`;
  screw.position.set(x, 0.22, z);
  registerPart(screw, screw.position.clone(), 16);
}

// -----------------------------------------------------------------------------
// Labels (sprites, depth test off)
// -----------------------------------------------------------------------------

const labelGroup = new THREE.Group();
labelGroup.name = 'labels';
scene.add(labelGroup);

type LabelInfo = {
  sprite: THREE.Sprite;
  base: THREE.Vector3;
  dir: THREE.Vector3;
  dist: number;
  partName: string;
};

const labels: LabelInfo[] = [];

function addLabel(partName: string, text: string, yOffset = 1.4): void {
  const meta = partMeta.get(partName);
  const basePos = meta ? meta.base.clone() : new THREE.Vector3(0, 8, 0);
  const dir = meta ? meta.dir.clone() : new THREE.Vector3(0, 1, 0);
  const dist = meta ? meta.dist : 0;

  const tex = labelTexture(text);
  const mat = new THREE.SpriteMaterial({
    map: tex,
    transparent: true,
    depthTest: false,
    depthWrite: false,
    toneMapped: false,
    fog: false
  });
  const sprite = new THREE.Sprite(mat);
  const scale = 5.0;
  sprite.scale.set(scale, scale * 0.1875, 1);
  sprite.renderOrder = 1000;
  const pos = new THREE.Vector3(
    basePos.x,
    Math.max(basePos.y + yOffset, Y_BRIDGE_TOP + 1.5),
    basePos.z
  );
  sprite.position.copy(pos);
  labelGroup.add(sprite);
  labels.push({
    sprite,
    base: pos.clone(),
    dir: dir.clone(),
    dist: dist + 8,
    partName
  });
}

addLabel('mainspring_barrel', 'mainspring barrel', 2.4);
addLabel('center_wheel', 'center wheel', 2.0);
addLabel('third_wheel', 'third wheel', 2.0);
addLabel('fourth_wheel', 'fourth wheel', 2.0);
addLabel('escape_wheel', 'escape wheel', 2.3);
addLabel('pallet_fork', 'pallet fork', 3.0);
addLabel('balance_wheel', 'balance wheel', 2.0);
addLabel('hairspring', 'hairspring', 1.8);
addLabel('balance_cock', 'balance cock', 1.2);
addLabel('cannon_pinion', 'cannon pinion', 1.0);
addLabel('minute_wheel', 'minute wheel', 1.0);
addLabel('hour_wheel', 'hour wheel', 1.0);
addLabel('crown', 'crown', 1.8);
addLabel('stem', 'stem', 1.8);
addLabel('setting_lever', 'setting lever', 1.6);
addLabel('ratchet_wheel', 'ratchet wheel', 1.4);
addLabel('click', 'click', 1.4);
addLabel('main_plate', 'main plate', 2.5);

// -----------------------------------------------------------------------------
// Simulation state
// -----------------------------------------------------------------------------

let simTime = 0;
let currentExplode = 0;
let targetExplode = 0;

const watch = {
  paused: false,
  reset(): void {
    simTime = 0;
    updateVisuals(0);
  },
  step(dt: number): void {
    simTime += dt;
  },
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
  } {
    const t = simTime;
    const k = Math.floor(5 * t);
    const tau = k / 5;

    const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
    const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
    const escape = -k * (2 * Math.PI / 30);
    const fourth = 2 * Math.PI * tau / 60;
    const third = -fourth * fourthPinionLeaves / thirdTeeth;
    const center = 2 * Math.PI * tau / 3600;
    const barrel = -center * centerPinionLeaves / barrelTeeth;
    const second = fourth;
    const minute = center;
    const hour = minute / 12;

    return { t, balance, pallet, escape, fourth, third, center, barrel, second, minute, hour };
  },
  explode(f: number): void {
    const clamped = THREE.MathUtils.clamp(f, 0, 1);
    currentExplode = clamped;
    targetExplode = clamped;
    applyExplode(clamped);
  },
  parts
};
(window as any).__watch = watch;

// -----------------------------------------------------------------------------
// Explode application
// -----------------------------------------------------------------------------

function applyExplode(f: number): void {
  for (const obj of parts) {
    const meta = partMeta.get(obj.name);
    if (!meta) continue;
    obj.position.copy(meta.base).addScaledVector(meta.dir, meta.dist * f);
  }
  for (const l of labels) {
    l.sprite.position.copy(l.base).addScaledVector(l.dir, l.dist * f);
  }
}

// -----------------------------------------------------------------------------
// Visual update
// -----------------------------------------------------------------------------

function updateVisuals(_dt: number): void {
  const st = watch.state();

  // Train wheels and pinions (mesh rotation.y = pure state angle, phases baked in geometry)
  barrelMesh.rotation.y = st.barrel;
  centerPinion.rotation.y = st.center;
  centerWheel.rotation.y = st.center;
  thirdPinion.rotation.y = st.third;
  thirdWheel.rotation.y = st.third;
  fourthPinion.rotation.y = st.fourth;
  fourthWheel.rotation.y = st.fourth;
  escapePinion.rotation.y = st.escape;
  escapeWheel.rotation.y = st.escape;

  // Mainspring slowly unwinds; rotate slightly and scale very subtly
  mainspring.rotation.y = -st.barrel * 0.25;
  const springS = 1.0 + Math.sin(st.barrel * 0.5) * 0.012;
  mainspring.scale.set(springS, 1, springS);

  // Motion works
  cannonPinion.rotation.y = st.center;
  const minuteWheelAngle = -st.center * (cannonPinionTeeth / minuteWheelTeeth);
  minuteWheel.rotation.y = minuteWheelAngle;
  minutePinion.rotation.y = minuteWheelAngle;
  hourWheel.rotation.y = st.hour;

  // Hands
  secondHand.rotation.y = st.second;
  minuteHand.rotation.y = st.minute;
  hourHand.rotation.y = st.hour;

  // Pallet fork
  palletFork.rotation.y = st.pallet;

  // Pallet stones follow fork
  for (let i = 0; i < palletStoneMeshes.length; i++) {
    const off = palletStoneOffsets[i];
    const worldAngle = palletAngleToEscape + off.angle - st.pallet;
    palletStoneMeshes[i].position.set(
      AX_PALLET.x + Math.cos(worldAngle) * off.dist,
      off.y,
      AX_PALLET.z + Math.sin(worldAngle) * off.dist
    );
    palletStoneMeshes[i].rotation.y = st.pallet;
  }

  // Balance
  balanceWheel.rotation.y = st.balance;

  // Impulse pin follows balance
  {
    const a = balanceToPalletAngle - st.balance;
    impulsePin.position.set(
      AX_BALANCE.x + Math.cos(a) * impulseRadius,
      5.86,
      AX_BALANCE.z + Math.sin(a) * impulseRadius
    );
    impulsePin.rotation.y = st.balance * 0.2;
  }

  // Hairspring breathing with balance
  const amplitude = 1.2 * Math.PI;
  const breathe = 1.0 + 0.045 * (st.balance / amplitude);
  hairspring.scale.set(breathe, 1, breathe);
  // inner coils wind slightly; rotate very slightly around its center
  hairspring.rotation.y = st.balance * 0.06;

  // Balance staff subtle rotation with balance
  balanceStaff.rotation.y = st.balance * 0.5;

  // Ratchet wheel and crown wheel rotate during winding; slow drift visual
  ratchetWheel.rotation.y = st.barrel;
  crownWheel.rotation.y = -st.barrel * 1.3;
}

// -----------------------------------------------------------------------------
// Post processing: mild depth of field
// -----------------------------------------------------------------------------

const composer = new EffectComposer(renderer);
const renderPass = new RenderPass(scene, camera);
composer.addPass(renderPass);

const bokehPass = new BokehPass(scene, camera, {
  focus: 58.0,
  aperture: 0.00012,
  maxblur: 0.008
});
composer.addPass(bokehPass);

// -----------------------------------------------------------------------------
// UI: button + key E
// -----------------------------------------------------------------------------

const btn = document.createElement('button');
btn.textContent = 'Explode / Assemble (E)';
btn.style.position = 'fixed';
btn.style.left = '16px';
btn.style.bottom = '16px';
btn.style.zIndex = '10';
btn.style.padding = '10px 14px';
btn.style.borderRadius = '8px';
btn.style.border = '1px solid rgba(255,255,255,0.25)';
btn.style.background = 'rgba(15,18,26,0.72)';
btn.style.color = '#f1e7cf';
btn.style.font = '600 13px Arial, Helvetica, sans-serif';
btn.style.cursor = 'pointer';
btn.style.backdropFilter = 'blur(6px)';
btn.addEventListener('click', () => {
  targetExplode = targetExplode > 0.5 ? 0 : 1;
});
document.body.appendChild(btn);

window.addEventListener('keydown', (ev) => {
  if (ev.key === 'e' || ev.key === 'E') {
    targetExplode = targetExplode > 0.5 ? 0 : 1;
  }
});

// -----------------------------------------------------------------------------
// Resize
// -----------------------------------------------------------------------------

function onResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
  const bp: any = bokehPass as any;
  if (bp.uniforms) {
    // BokehPass uses its own uniform structure in some three versions
  }
}
window.addEventListener('resize', onResize);

// -----------------------------------------------------------------------------
// Main loop
// -----------------------------------------------------------------------------

let firstFrame = true;
let lastTime = performance.now();

renderer.setAnimationLoop(() => {
  const now = performance.now();
  const delta = Math.min((now - lastTime) / 1000, 0.1);
  lastTime = now;

  if (!watch.paused) {
    watch.step(Math.min(delta, 1 / 30));
  }

  // Animate explode only when driven by E/button; explode(f) itself is immediate.
  if (Math.abs(currentExplode - targetExplode) > 1e-5) {
    const d = targetExplode - currentExplode;
    const speed = 1.65;
    const maxStep = speed * Math.min(delta, 1 / 30);
    if (Math.abs(d) <= maxStep) {
      currentExplode = targetExplode;
    } else {
      currentExplode += Math.sign(d) * maxStep;
    }
    applyExplode(currentExplode);
  }

  updateVisuals(delta);

  controls.update();

  // Update DOF focus based on camera-target distance
  const dist = camera.position.distanceTo(controls.target);
  const bp: any = bokehPass as any;
  if (bp?.uniforms?.focus?.value !== undefined) {
    bp.uniforms.focus.value = dist;
    bp.uniforms.aperture.value = 0.00012;
    bp.uniforms.maxblur.value = 0.008;
  } else if ((bokehPass as any).focus !== undefined) {
    (bokehPass as any).focus = dist;
  }

  composer.render();

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});

// Ensure initial assembled view and initial angles
applyExplode(0);
updateVisuals(0);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
```