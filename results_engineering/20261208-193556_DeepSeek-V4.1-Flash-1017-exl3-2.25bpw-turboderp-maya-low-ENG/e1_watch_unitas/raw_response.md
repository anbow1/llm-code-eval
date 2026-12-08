```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

/* =====================================================================
   RENDERER
   ===================================================================== */
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

/* =====================================================================
   SCENE / ENVIRONMENT
   ===================================================================== */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x07080b);

const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.035);
scene.environment = envRT.texture;
const maxAniso = renderer.capabilities.getMaxAnisotropy();

/* =====================================================================
   CAMERA / CONTROLS
   ===================================================================== */
const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.1, 400);
camera.position.set(10.5, 27, 23);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(1.5, 2.5, -0.5);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 10;
controls.maxDistance = 120;
controls.update();

/* =====================================================================
   LIGHTS (studio macro)
   ===================================================================== */
const keyLight = new THREE.DirectionalLight(0xfff1dc, 3.1);
keyLight.position.set(14, 30, 17);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 4;
keyLight.shadow.camera.far = 90;
keyLight.shadow.camera.left = -22;
keyLight.shadow.camera.right = 22;
keyLight.shadow.camera.top = 22;
keyLight.shadow.camera.bottom = -22;
keyLight.shadow.bias = -0.0006;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xa9c6ff, 1.35);
fillLight.position.set(-20, 13, -12);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffffff, 2.4);
rimLight.position.set(-7, 8, -28);
scene.add(rimLight);

const hemi = new THREE.HemisphereLight(0x8fa6cc, 0x120a08, 0.45);
scene.add(hemi);

/* backdrop */
const backdropMat = new THREE.MeshStandardMaterial({ color: 0x0a0b0e, roughness: 0.92, metalness: 0.0 });
const backdrop = new THREE.Mesh(new THREE.PlaneGeometry(140, 140), backdropMat);
backdrop.rotation.x = -Math.PI / 2;
backdrop.position.y = -2.4;
backdrop.receiveShadow = true;
scene.add(backdrop);

/* =====================================================================
   GEOMETRY / MATERIAL HELPERS
   ===================================================================== */
function mergeAll(geoms: THREE.BufferGeometry[]): THREE.BufferGeometry {
  const prepped = geoms.map((g) => (g.index !== null ? g.toNonIndexed() : g));
  const merged = mergeGeometries(prepped, false);
  if (!merged) throw new Error('geometry merge failed');
  return merged;
}

function gearGeometry(
  teeth: number,
  moduleSize: number,
  thickness: number,
  addendum: number,
  dedendum: number,
  holeRadius: number | null
): THREE.BufferGeometry {
  const rp = (moduleSize * teeth) / 2;
  const ro = rp + addendum * moduleSize;
  const rr = Math.max(rp - dedendum * moduleSize, 0.05);
  const pitch = (Math.PI * 2) / teeth;
  const tw = pitch * 0.235;
  const fw = pitch * 0.06;
  const pts: THREE.Vector2[] = [];
  const push = (ang: number, r: number): void => {
    pts.push(new THREE.Vector2(Math.cos(ang) * r, Math.sin(ang) * r));
  };
  for (let i = 0; i < teeth; i++) {
    const c = i * pitch;
    push(c - pitch * 0.5, rr);
    push(c - tw - fw, rr);
    push(c - tw, ro);
    push(c + tw, ro);
    push(c + tw + fw, rr);
  }
  const shape = new THREE.Shape();
  shape.moveTo(pts[0].x, pts[0].y);
  for (let i = 1; i < pts.length; i++) shape.lineTo(pts[i].x, pts[i].y);
  shape.closePath();
  if (holeRadius !== null) {
    const hole = new THREE.Path();
    hole.absarc(0, 0, holeRadius, 0, Math.PI * 2, true);
    shape.holes.push(hole);
  }
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelThickness: 0.012,
    bevelSize: 0.012,
    bevelSegments: 2,
    steps: 1,
    curveSegments: 8,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  return geo;
}

function makeWheelGeometry(teeth: number, moduleSize: number, thickness: number, spokeCount: number): THREE.BufferGeometry {
  const rp = (moduleSize * teeth) / 2;
  const rr = Math.max(rp - 1.25 * moduleSize, 0.06);
  const holeR = Math.min(Math.max(rp * 0.55, rr - 0.3), rr * 0.9);
  const hubR = Math.max(holeR * 0.32, 0.09);
  const rim = gearGeometry(teeth, moduleSize, thickness, 1.0, 1.25, holeR);
  const hub = new THREE.CylinderGeometry(hubR, hubR, thickness * 1.8, 20);
  const geoms: THREE.BufferGeometry[] = [rim, hub];
  const spokeLen = holeR - hubR;
  const spokeW = Math.max(Math.min(moduleSize * 2.5, spokeLen * 0.75), 0.05);
  for (let i = 0; i < spokeCount; i++) {
    const a = (i / spokeCount) * Math.PI * 2;
    const bar = new THREE.BoxGeometry(spokeLen, thickness * 0.9, spokeW);
    bar.translate(hubR + spokeLen / 2, 0, 0);
    bar.rotateY(-a);
    geoms.push(bar);
  }
  return mergeAll(geoms);
}

function makePinionGeometry(leaves: number, moduleSize: number, thickness: number): THREE.BufferGeometry {
  const rp = (moduleSize * leaves) / 2;
  const gear = gearGeometry(leaves, moduleSize, thickness, 1.3, 1.0, null);
  const hub = new THREE.CylinderGeometry(rp * 0.5, rp * 0.5, thickness * 2.4, 16);
  return mergeAll([gear, hub]);
}

function makeSpiralTube(inner: number, outer: number, turns: number, tubeRadius: number, segments: number): THREE.BufferGeometry {
  const pts: THREE.Vector3[] = [];
  for (let i = 0; i <= segments; i++) {
    const u = i / segments;
    const ang = u * turns * Math.PI * 2;
    const r = inner + (outer - inner) * u;
    pts.push(new THREE.Vector3(Math.cos(ang) * r, 0, Math.sin(ang) * r));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  return new THREE.TubeGeometry(curve, segments, tubeRadius, 6, false);
}

function armGeometry(a: THREE.Vector3, b: THREE.Vector3, width: number, height: number, y: number): THREE.BufferGeometry {
  const dx = b.x - a.x;
  const dz = b.z - a.z;
  const len = Math.hypot(dx, dz);
  const g = new THREE.BoxGeometry(len, height, width);
  g.rotateY(-Math.atan2(dz, dx));
  g.translate((a.x + b.x) / 2, y, (a.z + b.z) / 2);
  return g;
}

function makeHandGeometry(length: number, width: number, thickness: number): THREE.BufferGeometry {
  const s = new THREE.Shape();
  s.moveTo(-width * 0.9, 0);
  s.lineTo(-width * 0.7, -width * 0.5);
  s.lineTo(length * 0.55, -width * 0.5);
  s.lineTo(length, 0);
  s.lineTo(length * 0.55, width * 0.5);
  s.lineTo(-width * 0.7, width * 0.5);
  s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: thickness, bevelEnabled: false, steps: 1, curveSegments: 2 });
  g.rotateX(-Math.PI / 2);
  return g;
}

/* ---------- procedural textures ---------- */
function createPerlageTexture(): THREE.CanvasTexture {
  const size = 1024;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2d context unavailable');
  ctx.fillStyle = '#9b9b9b';
  ctx.fillRect(0, 0, size, size);
  const spacing = 24;
  for (let y = -spacing; y < size + spacing; y += spacing) {
    for (let x = -spacing; x < size + spacing; x += spacing) {
      const cx = x + ((Math.floor(y / spacing) % 2 === 0) ? 0 : spacing / 2);
      const cy = y;
      const r = 10.5;
      const grad = ctx.createRadialGradient(cx - r * 0.35, cy - r * 0.35, r * 0.15, cx, cy, r);
      grad.addColorStop(0, '#ffffff');
      grad.addColorStop(0.72, '#8b8b8b');
      grad.addColorStop(1, '#5f5f5f');
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,0.22)';
      ctx.lineWidth = 1;
      ctx.stroke();
    }
  }
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(5, 5);
  tex.anisotropy = maxAniso;
  return tex;
}

function createGenevaTexture(): THREE.CanvasTexture {
  const size = 512;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2d context unavailable');
  ctx.fillStyle = '#b9b9b9';
  ctx.fillRect(0, 0, size, size);
  const cx = size / 2;
  const cy = 860;
  for (let i = 0; i < 46; i++) {
    const r = 150 + i * 12;
    ctx.beginPath();
    ctx.arc(cx, cy, r, Math.PI, Math.PI * 2);
    ctx.lineWidth = 5;
    ctx.strokeStyle = i % 2 === 0 ? '#ffffff' : '#787878';
    ctx.stroke();
  }
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(1.6, 1.6);
  tex.anisotropy = maxAniso;
  return tex;
}

function createEngravingTexture(text: string): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 160;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2d context unavailable');
  ctx.clearRect(0, 0, 1024, 160);
  ctx.font = 'bold 64px sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = 'rgba(255,255,255,0.95)';
  ctx.fillText(text, 512, 84);
  ctx.fillStyle = 'rgba(38,34,28,0.95)';
  ctx.fillText(text, 512, 79);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = maxAniso;
  return tex;
}

/* ---------- materials ---------- */
const perlageTex = createPerlageTexture();
const genevaTex = createGenevaTexture();

const brassMat = new THREE.MeshPhysicalMaterial({
  color: 0xd0a250, metalness: 1.0, roughness: 0.27, clearcoat: 0.3, clearcoatRoughness: 0.25,
});
const plateMat = new THREE.MeshPhysicalMaterial({
  color: 0xd8b46c, metalness: 1.0, roughness: 0.42,
  roughnessMap: perlageTex, bumpMap: perlageTex, bumpScale: 0.018,
  clearcoat: 0.25, clearcoatRoughness: 0.3,
});
const bridgeMat = new THREE.MeshPhysicalMaterial({
  color: 0xdadfe6, metalness: 1.0, roughness: 0.28,
  roughnessMap: genevaTex, bumpMap: genevaTex, bumpScale: 0.02,
  clearcoat: 0.45, clearcoatRoughness: 0.15,
});
const steelMat = new THREE.MeshPhysicalMaterial({
  color: 0xc9ced6, metalness: 1.0, roughness: 0.16, clearcoat: 0.5, clearcoatRoughness: 0.1,
});
const bluedMat = new THREE.MeshPhysicalMaterial({
  color: 0x29479a, metalness: 1.0, roughness: 0.22, clearcoat: 0.6, clearcoatRoughness: 0.1,
});
const goldMat = new THREE.MeshPhysicalMaterial({
  color: 0xffc65a, metalness: 1.0, roughness: 0.14, clearcoat: 0.4,
});
const rubyMat = new THREE.MeshPhysicalMaterial({
  color: 0xcf1436, metalness: 0.0, roughness: 0.05,
  transmission: 0.8, thickness: 0.55, ior: 1.76,
  clearcoat: 1.0, clearcoatRoughness: 0.03,
});
const slotMat = new THREE.MeshPhysicalMaterial({ color: 0x0a1120, metalness: 0.7, roughness: 0.5 });

/* =====================================================================
   TRAIN DATA
   ===================================================================== */
interface TrainData {
  teeth: number;
  pinion: number;
  radius: number;
  pinionRadius: number;
}

const MODULE = 0.1;

const BARREL_DATA: TrainData = { teeth: 72, pinion: 12, radius: (MODULE * 72) / 2, pinionRadius: (MODULE * 12) / 2 };
const CENTER_DATA: TrainData = { teeth: 80, pinion: 12, radius: (MODULE * 80) / 2, pinionRadius: (MODULE * 12) / 2 };
const THIRD_DATA: TrainData = { teeth: 75, pinion: 10, radius: (MODULE * 75) / 2, pinionRadius: (MODULE * 10) / 2 };
const FOURTH_DATA: TrainData = { teeth: 80, pinion: 10, radius: (MODULE * 80) / 2, pinionRadius: (MODULE * 10) / 2 };
const ESCAPE_DATA: TrainData = { teeth: 15, pinion: 8, radius: (MODULE * 15) / 2, pinionRadius: (MODULE * 8) / 2 };

/* =====================================================================
   LAYOUT
   ===================================================================== */
const PLATE_RADIUS = 11;
const PLATE_X = 2;
const PLATE_Z = 0;
const MOVEMENT_CENTER = new THREE.Vector3(PLATE_X, 0, PLATE_Z);

function xz(deg: number, dist: number): THREE.Vector3 {
  const a = (deg * Math.PI) / 180;
  return new THREE.Vector3(Math.cos(a) * dist, 0, Math.sin(a) * dist);
}

const centerPos = new THREE.Vector3(0, 0, 0);
const barrelPos = centerPos.clone().add(new THREE.Vector3(-(BARREL_DATA.radius + CENTER_DATA.pinionRadius), 0, 0));
const thirdPos = centerPos.clone().add(xz(45, CENTER_DATA.radius + THIRD_DATA.pinionRadius));
const fourthPos = thirdPos.clone().add(xz(285, THIRD_DATA.radius + FOURTH_DATA.pinionRadius));
const escapePos = fourthPos.clone().add(xz(300, FOURTH_DATA.radius + ESCAPE_DATA.pinionRadius));
const balancePos = new THREE.Vector3(9.6, 0, -2.0);
const palletDir = balancePos.clone().sub(escapePos).setY(0).normalize();
const palletPos = escapePos.clone().add(palletDir.clone().multiplyScalar(2.1));
const barrelRotDir = new THREE.Vector3(-1.07, 0, -1.18).normalize();

const YH = {
  h0: 0.9,
  h1: 1.6,
  h2: 2.3,
  h3: 3.0,
  escape: 3.7,
  pallet: 3.7,
  bridge: 4.25,
  balance: 4.9,
  hairspring: 5.2,
  cock: 5.6,
  cannon: 5.4,
  minuteWheel: 5.4,
  hourWheel: 5.9,
  minutePinion: 5.9,
  hourHand: 6.2,
  minuteHand: 6.35,
  secondHand: 6.5,
};

/* =====================================================================
   PART REGISTRATION
   ===================================================================== */
const parts: THREE.Object3D[] = [];

function shadowify(obj: THREE.Object3D): void {
  obj.traverse((o: THREE.Object3D) => {
    if (o instanceof THREE.Mesh) {
      o.castShadow = true;
      o.receiveShadow = true;
    }
  });
}

function addPart(obj: THREE.Object3D, name: string, base: THREE.Vector3): THREE.Object3D {
  obj.name = name;
  obj.position.copy(base);
  const dir = base.clone().sub(MOVEMENT_CENTER);
  dir.y = 0;
  if (dir.lengthSq() < 0.04) {
    const a = parts.length * 1.618;
    dir.set(Math.cos(a), 0, Math.sin(a));
  }
  dir.normalize();
  dir.y = 0.4;
  dir.normalize();
  obj.userData.base = base.clone();
  obj.userData.explodeDir = dir;
  shadowify(obj);
  scene.add(obj);
  parts.push(obj);
  return obj;
}

function setTrainData(obj: THREE.Object3D, data: TrainData): void {
  obj.userData.teeth = data.teeth;
  obj.userData.pinion = data.pinion;
  obj.userData.radius = data.radius;
  obj.userData.pinionRadius = data.pinionRadius;
}

/* ---------- labels ---------- */
interface LabelEntry {
  sprite: THREE.Sprite;
  base: THREE.Vector3;
  dir: THREE.Vector3;
}
const labels: LabelEntry[] = [];

function makeLabelSprite(text: string): THREE.Sprite {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 128;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2d context unavailable');
  ctx.clearRect(0, 0, 512, 128);
  ctx.fillStyle = 'rgba(8,11,17,0.72)';
  ctx.fillRect(6, 26, 500, 76);
  ctx.strokeStyle = 'rgba(150,185,255,0.45)';
  ctx.lineWidth = 2;
  ctx.strokeRect(6, 26, 500, 76);
  ctx.font = '600 46px sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = '#cfe3ff';
  ctx.fillText(text, 256, 64);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = maxAniso;
  const mat = new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: false, depthWrite: false });
  const sprite = new THREE.Sprite(mat);
  sprite.scale.set(4.6, 1.15, 1);
  sprite.renderOrder = 999;
  return sprite;
}

function addLabel(text: string, at: THREE.Vector3): void {
  const sprite = makeLabelSprite(text);
  sprite.position.copy(at);
  const dir = at.clone().sub(MOVEMENT_CENTER).setY(0.5);
  dir.normalize();
  labels.push({ sprite, base: at.clone(), dir });
  scene.add(sprite);
}

/* =====================================================================
   MAIN PLATE
   ===================================================================== */
const plateGeo = new THREE.CylinderGeometry(PLATE_RADIUS, PLATE_RADIUS, 1.2, 96, 1);
const plateMesh = new THREE.Mesh(plateGeo, plateMat);
addPart(plateMesh, 'main_plate', new THREE.Vector3(PLATE_X, -0.6, PLATE_Z));

/* =====================================================================
   BARREL + MAINSPRING + ARBOR + RATCHET + CLICK
   ===================================================================== */
const barrelGroup = new THREE.Group();
const drumMesh = new THREE.Mesh(new THREE.CylinderGeometry(3.15, 3.15, 1.3, 64), brassMat);
const barrelTeethMesh = new THREE.Mesh(gearGeometry(72, MODULE, 0.45, 1.0, 1.25, 3.15), brassMat);
const barrelCoverMesh = new THREE.Mesh(new THREE.CylinderGeometry(3.1, 3.1, 0.12, 64), steelMat);
barrelCoverMesh.position.y = 0.72;
barrelGroup.add(drumMesh, barrelTeethMesh, barrelCoverMesh);
addPart(barrelGroup, 'mainspring_barrel', barrelPos.clone().setY(YH.h0));
setTrainData(barrelGroup, BARREL_DATA);

const mainspringMesh = new THREE.Mesh(makeSpiralTube(0.55, 2.95, 9, 0.055, 700), bluedMat);
addPart(mainspringMesh, 'mainspring', barrelPos.clone().setY(YH.h0));

const arborMesh = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 3.8, 20), steelMat);
addPart(arborMesh, 'arbor', barrelPos.clone().setY(YH.h0));

const ratchetGeo = mergeAll([
  gearGeometry(12, 0.22, 0.4, 0.8, 0.6, null),
  new THREE.CylinderGeometry(0.5, 0.5, 0.9, 20),
]);
const ratchetMesh = new THREE.Mesh(ratchetGeo, steelMat);
addPart(ratchetMesh, 'ratchet_wheel', barrelPos.clone().setY(2.95));

const clickMesh = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.3, 0.4), steelMat);
addPart(clickMesh, 'click', new THREE.Vector3(barrelPos.x - 1.4, 2.95, 0.95));
clickMesh.rotation.y = 0.4;

const clickSpringMesh = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.15, 0.2), bluedMat);
addPart(clickSpringMesh, 'click_spring', new THREE.Vector3(barrelPos.x - 1.2, 3.15, 1.5));
clickSpringMesh.rotation.y = 0.5;

/* =====================================================================
   GOING TRAIN
   ===================================================================== */
const centerWheelMesh = new THREE.Mesh(makeWheelGeometry(CENTER_DATA.teeth, MODULE, 0.35, 5), steelMat);
addPart(centerWheelMesh, 'center_wheel', centerPos.clone().setY(YH.h1));
setTrainData(centerWheelMesh, CENTER_DATA);

const centerPinionMesh = new THREE.Mesh(makePinionGeometry(CENTER_DATA.pinion, MODULE, 0.45), steelMat);
addPart(centerPinionMesh, 'center_pinion', centerPos.clone().setY(YH.h0));

const thirdWheelMesh = new THREE.Mesh(makeWheelGeometry(THIRD_DATA.teeth, MODULE, 0.35, 5), steelMat);
addPart(thirdWheelMesh, 'third_wheel', thirdPos.clone().setY(YH.h2));
setTrainData(thirdWheelMesh, THIRD_DATA);

const thirdPinionMesh = new THREE.Mesh(makePinionGeometry(THIRD_DATA.pinion, MODULE, 0.45), steelMat);
addPart(thirdPinionMesh, 'third_pinion', thirdPos.clone().setY(YH.h1));

const fourthWheelMesh = new THREE.Mesh(makeWheelGeometry(FOURTH_DATA.teeth, MODULE, 0.35, 5), steelMat);
addPart(fourthWheelMesh, 'fourth_wheel', fourthPos.clone().setY(YH.h3));
setTrainData(fourthWheelMesh, FOURTH_DATA);

const fourthPinionMesh = new THREE.Mesh(makePinionGeometry(FOURTH_DATA.pinion, MODULE, 0.45), steelMat);
addPart(fourthPinionMesh, 'fourth_pinion', fourthPos.clone().setY(YH.h2));

const escapeWheelMesh = new THREE.Mesh(makeWheelGeometry(ESCAPE_DATA.teeth, MODULE, 0.3, 3), steelMat);
addPart(escapeWheelMesh, 'escape_wheel', escapePos.clone().setY(YH.escape));
setTrainData(escapeWheelMesh, ESCAPE_DATA);

const escapePinionMesh = new THREE.Mesh(makePinionGeometry(ESCAPE_DATA.pinion, MODULE, 0.4), steelMat);
addPart(escapePinionMesh, 'escape_pinion', escapePos.clone().setY(YH.h3));

/* =====================================================================
   ESCAPEMENT: PALLET FORK
   ===================================================================== */
const forkDir = escapePos.clone().sub(palletPos).setY(0).normalize();
const forkAngle = -Math.atan2(forkDir.z, forkDir.x);

const forkSteelGeoms: THREE.BufferGeometry[] = [];
const forkBody = new THREE.BoxGeometry(2.0, 0.25, 0.45);
forkSteelGeoms.push(forkBody);
const forkProngA = new THREE.BoxGeometry(0.55, 0.22, 0.15);
forkProngA.translate(-1.1, 0, 0.11);
forkSteelGeoms.push(forkProngA);
const forkProngB = new THREE.BoxGeometry(0.55, 0.22, 0.15);
forkProngB.translate(-1.1, 0, -0.11);
forkSteelGeoms.push(forkProngB);
const forkGeom = mergeAll(forkSteelGeoms);
forkGeom.rotateY(forkAngle);

const forkGroup = new THREE.Group();
const forkSteelMesh = new THREE.Mesh(forkGeom, steelMat);
forkGroup.add(forkSteelMesh);

const palletA = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.26, 0.26), rubyMat);
palletA.position.set(0.95, 0, 0.3);
palletA.rotation.y = forkAngle;
const palletB = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.26, 0.26), rubyMat);
palletB.position.set(0.95, 0, -0.3);
palletB.rotation.y = forkAngle;
forkGroup.add(palletA, palletB);

const forkCenterLocal = new THREE.Vector3(1.0, 0, 0).applyAxisAngle(new THREE.Vector3(0, 1, 0), forkAngle);
palletA.position.copy(forkCenterLocal.clone().add(new THREE.Vector3(0, 0, 0.3)));
palletB.position.copy(forkCenterLocal.clone().add(new THREE.Vector3(0, 0, -0.3)));

addPart(forkGroup, 'pallet_fork', palletPos.clone().setY(YH.pallet));

/* =====================================================================
   BALANCE + HAIRSPRING + COCK + STUD
   ===================================================================== */
const balanceGeoms: THREE.BufferGeometry[] = [];
const balRimGeo = new THREE.TorusGeometry(2.9, 0.3, 14, 72);
balRimGeo.rotateX(-Math.PI / 2);
balanceGeoms.push(balRimGeo);
for (let i = 0; i < 3; i++) {
  const a = (i / 3) * Math.PI * 2;
  const arm = new THREE.BoxGeometry(2.9, 0.2, 0.55);
  arm.translate(1.45, 0, 0);
  arm.rotateY(-a);
  balanceGeoms.push(arm);
}
for (let i = 0; i < 4; i++) {
  const a = (i / 4) * Math.PI * 2 + 0.45;
  const screw = new THREE.CylinderGeometry(0.17, 0.17, 0.75, 12);
  screw.translate(Math.cos(a) * 2.85, 0, Math.sin(a) * 2.85);
  balanceGeoms.push(screw);
}
const balanceGeo = mergeAll(balanceGeoms);
const balanceGroup = new THREE.Group();
balanceGroup.add(new THREE.Mesh(balanceGeo, steelMat));
addPart(balanceGroup, 'balance_wheel', balancePos.clone().setY(YH.balance));

const hairspringMesh = new THREE.Mesh(makeSpiralTube(0.45, 2.4, 8, 0.035, 620), bluedMat);
addPart(hairspringMesh, 'hairspring', balancePos.clone().setY(YH.hairspring));

const cockGeoms: THREE.BufferGeometry[] = [];
cockGeoms.push(armGeometry(new THREE.Vector3(7.2, 0, -3.3), new THREE.Vector3(12.2, 0, -2.0), 2.4, 0.5, YH.cock));
const cockBoss = new THREE.CylinderGeometry(1.1, 1.1, 0.5, 24);
cockBoss.translate(balancePos.x, YH.cock, balancePos.z);
cockGeoms.push(cockBoss);
const cockMesh = new THREE.Mesh(mergeAll(cockGeoms), bridgeMat);
addPart(cockMesh, 'balance_cock', new THREE.Vector3(0, 0, 0));

const studMesh = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.26, 0.5, 14), steelMat);
addPart(studMesh, 'stud', new THREE.Vector3(12.2, YH.hairspring + 0.1, -2.0));

/* =====================================================================
   MOTION WORKS (12:1)
   ===================================================================== */
const cannonPinionMesh = new THREE.Mesh(makePinionGeometry(10, MODULE, 0.45), steelMat);
addPart(cannonPinionMesh, 'cannon_pinion', centerPos.clone().setY(YH.cannon));

const minuteWheelMesh = new THREE.Mesh(makeWheelGeometry(30, MODULE, 0.4, 4), steelMat);
addPart(minuteWheelMesh, 'minute_wheel', new THREE.Vector3(2.0, YH.minuteWheel, 0));

const minutePinionMesh = new THREE.Mesh(makePinionGeometry(8, MODULE, 0.4), steelMat);
addPart(minutePinionMesh, 'minute_pinion', new THREE.Vector3(2.0, YH.minutePinion, 0));

const hourWheelMesh = new THREE.Mesh(makeWheelGeometry(32, MODULE, 0.4, 4), steelMat);
addPart(hourWheelMesh, 'hour_wheel', centerPos.clone().setY(YH.hourWheel));

/* =====================================================================
   HANDS
   ===================================================================== */
const hourHandMesh = new THREE.Mesh(makeHandGeometry(4.5, 0.45, 0.09), bluedMat);
addPart(hourHandMesh, 'hour_hand', centerPos.clone().setY(YH.hourHand));

const minuteHandMesh = new THREE.Mesh(makeHandGeometry(6.6, 0.4, 0.09), bluedMat);
addPart(minuteHandMesh, 'minute_hand', centerPos.clone().setY(YH.minuteHand));

const secondHandMesh = new THREE.Mesh(makeHandGeometry(4.3, 0.2, 0.07), bluedMat);
addPart(secondHandMesh, 'second_hand', fourthPos.clone().setY(YH.secondHand));

/* =====================================================================
   BRIDGES
   ===================================================================== */
const trainBridgeGeoms: THREE.BufferGeometry[] = [];
trainBridgeGeoms.push(armGeometry(centerPos, thirdPos, 1.4, 0.5, YH.bridge));
trainBridgeGeoms.push(armGeometry(thirdPos, fourthPos, 1.4, 0.5, YH.bridge));
trainBridgeGeoms.push(armGeometry(fourthPos, escapePos, 1.4, 0.5, YH.bridge));
const pivots: THREE.Vector3[] = [centerPos, thirdPos, fourthPos, escapePos];
for (const p of pivots) {
  const boss = new THREE.CylinderGeometry(0.85, 0.85, 0.5, 24);
  boss.translate(p.x, YH.bridge, p.z);
  trainBridgeGeoms.push(boss);
}
const trainBridgeMesh = new THREE.Mesh(mergeAll(trainBridgeGeoms), bridgeMat);
addPart(trainBridgeMesh, 'train_bridge', new THREE.Vector3(0, 0, 0));

const barrelBridgeGeo = new THREE.BoxGeometry(6.6, 0.5, 2.6);
barrelBridgeGeo.translate(-4.4, YH.bridge, 0);
const barrelBridgeMesh = new THREE.Mesh(barrelBridgeGeo, bridgeMat);
addPart(barrelBridgeMesh, 'barrel_bridge', new THREE.Vector3(0, 0, 0));

/* engraved text on the barrel bridge */
const engravingTex = createEngravingTexture('UNITAS 6497  17 JEWELS  SWISS MADE');
const engravingMat = new THREE.MeshStandardMaterial({
  map: engravingTex, transparent: true, roughness: 0.35, metalness: 0.9, depthWrite: false,
});
const engravingPlane = new THREE.Mesh(new THREE.PlaneGeometry(5.6, 0.88), engravingMat);
engravingPlane.rotation.x = -Math.PI / 2;
engravingPlane.position.set(-4.4, YH.bridge + 0.27, 0);
engravingPlane.renderOrder = 5;
scene.add(engravingPlane);

/* =====================================================================
   SCREWS
   ===================================================================== */
function makeScrew(name: string, pos: THREE.Vector3): THREE.Group {
  const g = new THREE.Group();
  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.16, 24), bluedMat);
  const slot = new THREE.Mesh(new THREE.BoxGeometry(0.72, 0.07, 0.14), slotMat);
  slot.position.y = 0.07;
  g.add(head, slot);
  addPart(g, name, pos);
  return g;
}

makeScrew('screw_1', new THREE.Vector3(-4.2, 4.5, 0.9));
makeScrew('screw_2', new THREE.Vector3(-4.2, 4.5, -0.9));
makeScrew('screw_3', new THREE.Vector3(0, 4.5, 0));
makeScrew('screw_4', thirdPos.clone().setY(4.5));
makeScrew('screw_5', fourthPos.clone().setY(4.5));
makeScrew('screw_6', escapePos.clone().setY(4.5));
makeScrew('screw_7', balancePos.clone().setY(5.85));
makeScrew('screw_8', new THREE.Vector3(2.0, 0.1, 6.0));

/* =====================================================================
   JEWELS (17)
   ===================================================================== */
function makeJewel(name: string, pos: THREE.Vector3): THREE.Group {
  const g = new THREE.Group();
  const chaton = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.55, 0.12, 20), goldMat);
  const stone = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.34, 0.13, 20), rubyMat);
  stone.position.y = 0.06;
  g.add(chaton, stone);
  addPart(g, name, pos);
  return g;
}

makeJewel('jewel_1', centerPos.clone().setY(4.62));
makeJewel('jewel_2', thirdPos.clone().setY(4.62));
makeJewel('jewel_3', fourthPos.clone().setY(4.62));
makeJewel('jewel_4', escapePos.clone().setY(4.62));
makeJewel('jewel_5', barrelPos.clone().setY(4.62));
makeJewel('jewel_6', balancePos.clone().setY(5.98));
makeJewel('jewel_7', palletPos.clone().setY(3.9));
makeJewel('jewel_8', centerPos.clone().setY(0.12));
makeJewel('jewel_9', thirdPos.clone().setY(0.12));
makeJewel('jewel_10', fourthPos.clone().setY(0.12));
makeJewel('jewel_11', escapePos.clone().setY(0.12));
makeJewel('jewel_12', barrelPos.clone().setY(0.12));
makeJewel('jewel_13', balancePos.clone().setY(0.12));
makeJewel('jewel_14', centerPos.clone().setY(5.15));
makeJewel('jewel_15', new THREE.Vector3(2.0, 5.15, 0));
makeJewel('jewel_16', new THREE.Vector3(2.0, 5.9, 0));
makeJewel('jewel_17', palletPos.clone().setY(0.12));

/* =====================================================================
   CROWN / STEM / SETTING LEVER
   ===================================================================== */
const crownGroup = new THREE.Group();
const crownBodyMesh = new THREE.Mesh(new THREE.CylinderGeometry(2.0, 1.8, 1.6, 32), steelMat);
const crownCapMesh = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.2, 0.35, 24), steelMat);
crownCapMesh.position.y = 0.95;
crownGroup.add(crownBodyMesh, crownCapMesh);
for (let i = 0; i < 14; i++) {
  const a = (i / 14) * Math.PI * 2;
  const ridge = new THREE.Mesh(new THREE.BoxGeometry(0.22, 1.25, 0.5), steelMat);
  ridge.position.set(Math.cos(a) * 1.9, 0, Math.sin(a) * 1.9);
  ridge.rotation.y = -a;
  crownGroup.add(ridge);
}
addPart(crownGroup, 'crown', new THREE.Vector3(-11.4, 1.7, 0));
crownGroup.rotation.z = Math.PI / 2;

const stemMesh = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 5.0, 16), steelMat);
stemMesh.rotation.z = Math.PI / 2;
addPart(stemMesh, 'stem', new THREE.Vector3(-8.3, 1.7, 0));

const settingLeverMesh = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.35, 0.5), steelMat);
addPart(settingLeverMesh, 'setting_lever', new THREE.Vector3(-5.9, 1.7, 0.55));
settingLeverMesh.rotation.y = 0.25;

/* =====================================================================
   LABELS
   ===================================================================== */
addLabel('mainspring barrel', barrelPos.clone().add(new THREE.Vector3(0, 2.3, 0)));
addLabel('center wheel', centerPos.clone().add(new THREE.Vector3(0, 2.7, 0)));
addLabel('third wheel', thirdPos.clone().add(new THREE.Vector3(0, 2.7, 0)));
addLabel('fourth wheel', fourthPos.clone().add(new THREE.Vector3(0, 2.7, 0)));
addLabel('escape wheel', escapePos.clone().add(new THREE.Vector3(0, 2.5, 0)));
addLabel('pallet fork', palletPos.clone().add(new THREE.Vector3(0, 2.3, 0)));
addLabel('balance', balancePos.clone().add(new THREE.Vector3(0, 2.3, 0)));
addLabel('ratchet wheel', barrelPos.clone().add(new THREE.Vector3(0, 5.1, 0)));
addLabel('train bridge', new THREE.Vector3(3.4, 6.4, 1.6));
addLabel('crown', new THREE.Vector3(-11.4, 3.4, 0));

/* =====================================================================
   SIMULATION CLOCK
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

let simTime = 0;

function computeState(): WatchState {
  const t = simTime;
  const k = Math.floor(5 * t);
  const tau = k / 5;
  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = -k * (2 * Math.PI) / 30;
  const fourth = (2 * Math.PI * tau) / 60;
  const third = -fourth * (FOURTH_DATA.pinion / THIRD_DATA.teeth);
  const center = (2 * Math.PI * tau) / 3600;
  const barrel = -center * (CENTER_DATA.pinion / BARREL_DATA.teeth);
  const second = fourth;
  const minute = center;
  const hour = minute / 12;
  return { t, balance, pallet, escape, fourth, third, center, barrel, second, minute, hour };
}

function applyAngles(): void {
  const s = computeState();
  centerWheelMesh.rotation.y = s.center;
  centerPinionMesh.rotation.y = s.center;
  thirdWheelMesh.rotation.y = s.third;
  thirdPinionMesh.rotation.y = s.third;
  fourthWheelMesh.rotation.y = s.fourth;
  fourthPinionMesh.rotation.y = s.fourth;
  escapeWheelMesh.rotation.y = s.escape;
  escapePinionMesh.rotation.y = s.escape;

  barrelGroup.rotation.y = s.barrel;
  mainspringMesh.rotation.y = s.barrel;
  arborMesh.rotation.y = s.barrel;
  ratchetMesh.rotation.y = s.barrel;

  forkGroup.rotation.y = s.pallet;
  balanceGroup.rotation.y = s.balance;

  const breathe = 1 + 0.055 * Math.sin(2 * Math.PI * 2.5 * s.t);
  hairspringMesh.scale.set(breathe, 1, breathe);
  hairspringMesh.rotation.y = s.balance * 0.5;

  cannonPinionMesh.rotation.y = s.minute;
  const minuteWheelAngle = -s.minute * (10 / 30);
  minuteWheelMesh.rotation.y = minuteWheelAngle;
  minutePinionMesh.rotation.y = minuteWheelAngle;
  hourWheelMesh.rotation.y = s.hour;

  hourHandMesh.rotation.y = s.hour;
  minuteHandMesh.rotation.y = s.minute;
  secondHandMesh.rotation.y = s.second;
}

/* =====================================================================
   EXPLODE
   ===================================================================== */
let explodeCurrent = 0;
let explodeTargetValue = 0;
let explodeAnimating = false;

function setExplode(f: number): void {
  const amount = 15 * f;
  const tmp = new THREE.Vector3();
  for (const p of parts) {
    const base = p.userData.base as THREE.Vector3;
    const dir = p.userData.explodeDir as THREE.Vector3;
    tmp.copy(base).addScaledVector(dir, amount);
    p.position.copy(tmp);
  }
  for (const l of labels) {
    tmp.copy(l.base).addScaledVector(l.dir, amount * 1.25);
    l.sprite.position.copy(tmp);
  }
}

function toggleExplode(): void {
  explodeTargetValue = explodeTargetValue > 0.5 ? 0 : 1;
  explodeAnimating = true;
}

window.addEventListener('keydown', (e: KeyboardEvent) => {
  if (e.key === 'e' || e.key === 'E') toggleExplode();
});

const explodeButton = document.createElement('button');
explodeButton.textContent = 'Explode / Assemble (E)';
explodeButton.style.position = 'fixed';
explodeButton.style.left = '16px';
explodeButton.style.bottom = '16px';
explodeButton.style.padding = '9px 16px';
explodeButton.style.background = 'rgba(18,22,30,0.85)';
explodeButton.style.color = '#e6f0ff';
explodeButton.style.border = '1px solid rgba(150,185,255,0.5)';
explodeButton.style.borderRadius = '6px';
explodeButton.style.fontFamily = 'sans-serif';
explodeButton.style.fontSize = '13px';
explodeButton.style.cursor = 'pointer';
explodeButton.addEventListener('click', () => toggleExplode());
document.body.appendChild(explodeButton);

/* =====================================================================
   WATCH API
   ===================================================================== */
const watch = {
  paused: false,
  parts,
  reset(): void {
    simTime = 0;
    applyAngles();
  },
  step(dt: number): void {
    simTime += dt;
  },
  state(): WatchState {
    return computeState();
  },
  explode(f: number): void {
    const clamped = Math.max(0, Math.min(1, f));
    explodeCurrent = clamped;
    explodeTargetValue = clamped;
    explodeAnimating = false;
    setExplode(clamped);
  },
};

(window as any).__watch = watch;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

/* =====================================================================
   POST PROCESSING
   ===================================================================== */
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bokehPass = new BokehPass(scene, camera, { focus: 35, aperture: 0.0007, maxblur: 0.008 });
composer.addPass(bokehPass);
composer.addPass(new OutputPass());

/* =====================================================================
   RESIZE
   ===================================================================== */
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);
});

/* =====================================================================
   INITIAL STATE + LOOP
   ===================================================================== */
setExplode(0);
applyAngles();

let ready = false;
let lastTime = 0;

renderer.setAnimationLoop((time: number) => {
  const delta = lastTime === 0 ? 1 / 60 : Math.min((time - lastTime) / 1000, 0.1);
  lastTime = time;

  if (!watch.paused) watch.step(Math.min(delta, 1 / 30));
  applyAngles();

  if (explodeAnimating) {
    const speed = 1.5;
    if (explodeCurrent < explodeTargetValue) {
      explodeCurrent = Math.min(explodeTargetValue, explodeCurrent + delta * speed);
    } else if (explodeCurrent > explodeTargetValue) {
      explodeCurrent = Math.max(explodeTargetValue, explodeCurrent - delta * speed);
    }
    setExplode(explodeCurrent);
    if (Math.abs(explodeCurrent - explodeTargetValue) < 1e-4) {
      explodeCurrent = explodeTargetValue;
      explodeAnimating = false;
    }
  }

  controls.update();
  composer.render();

  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
});
```