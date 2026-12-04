import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

// ==================================================================================================
//  Setup — 1 unit = 1 mm, movement lies in the x-z plane (plate horizontal), wheel axes vertical (+y)
// ==================================================================================================
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x07070a);
scene.fog = new THREE.Fog(0x07070a, 155, 330);

const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 0.5, 600);
camera.position.set(26, 74, 68);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 5, -3);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
controls.minDistance = 24;
controls.maxDistance = 190;
controls.maxPolarAngle = Math.PI * 0.47;
controls.update();

// Studio-macro lighting: warm key / cool fill / rim
const keyLight = new THREE.DirectionalLight(0xfff1dc, 2.7);
keyLight.position.set(34, 62, 28);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.left = -60;
keyLight.shadow.camera.right = 60;
keyLight.shadow.camera.top = 60;
keyLight.shadow.camera.bottom = -60;
keyLight.shadow.camera.near = 5;
keyLight.shadow.camera.far = 170;
keyLight.shadow.bias = -0.0004;
keyLight.shadow.normalBias = 0.06;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xa8b8d8, 0.55);
fillLight.position.set(-44, 26, 18);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffe9c8, 1.35);
rimLight.position.set(-8, 42, -54);
scene.add(rimLight);

scene.add(new THREE.HemisphereLight(0x6a7286, 0x0a0b0d, 0.55));

// Procedural environment map (no network assets)
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

// ==================================================================================================
//  Canvas textures — Geneva stripes, perlage, floor, engraving
// ==================================================================================================
function canvasTexture(size: number, draw: (ctx: CanvasRenderingContext2D, size: number) => void, repeat = 1): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = c.height = size;
  const ctx = c.getContext('2d')!;
  draw(ctx, size);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.anisotropy = 8;
  tex.repeat.set(repeat, repeat);
  return tex;
}

function drawGenevaStripes(ctx: CanvasRenderingContext2D, size: number): void {
  const base = ctx.createLinearGradient(0, 0, size, size);
  base.addColorStop(0, '#b08b52');
  base.addColorStop(0.45, '#d9ba77');
  base.addColorStop(1, '#9c7a45');
  ctx.fillStyle = base;
  ctx.fillRect(0, 0, size, size);
  const stripes = 16, w = size / stripes;
  for (let i = 0; i < stripes; i++) {
    const x = i * w;
    const g = ctx.createLinearGradient(x, 0, x + w, 0);
    g.addColorStop(0, 'rgba(58,40,16,0.46)');
    g.addColorStop(0.45, 'rgba(255,238,200,0.42)');
    g.addColorStop(1, 'rgba(58,40,16,0.46)');
    ctx.fillStyle = g;
    ctx.fillRect(x, 0, w, size);
  }
  const sheen = ctx.createLinearGradient(0, 0, 0, size);
  sheen.addColorStop(0, 'rgba(255,255,255,0.14)');
  sheen.addColorStop(0.5, 'rgba(255,255,255,0.02)');
  sheen.addColorStop(1, 'rgba(0,0,0,0.18)');
  ctx.fillStyle = sheen;
  ctx.fillRect(0, 0, size, size);
}

function drawPerlage(ctx: CanvasRenderingContext2D, size: number): void {
  const base = ctx.createRadialGradient(size * 0.42, size * 0.42, size * 0.05, size * 0.5, size * 0.5, size * 0.7);
  base.addColorStop(0, '#d3bd8a');
  base.addColorStop(0.55, '#c2a86f');
  base.addColorStop(1, '#94805a');
  ctx.fillStyle = base;
  ctx.fillRect(0, 0, size, size);
  const r = 30, step = 46;
  let row = 0;
  for (let y = -30; y < size + 30; y += step, row++) {
    const off = (row % 2) * (step / 2);
    for (let x = -30; x < size + 30; x += step) {
      const cx = x + off, cy = y;
      const g = ctx.createRadialGradient(cx, cy, 4, cx, cy, r);
      g.addColorStop(0, 'rgba(255,248,228,0.5)');
      g.addColorStop(0.62, 'rgba(140,115,65,0.12)');
      g.addColorStop(0.95, 'rgba(60,45,20,0.30)');
      g.addColorStop(1, 'rgba(255,248,228,0)');
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(cx, cy, r - 3, 0, Math.PI * 2);
      ctx.strokeStyle = 'rgba(255,246,224,0.28)';
      ctx.lineWidth = 2;
      ctx.stroke();
    }
  }
}

const floorTexture = canvasTexture(512, (ctx, size) => {
  const g = ctx.createRadialGradient(size / 2, size / 2, 8, size / 2, size / 2, size / 2);
  g.addColorStop(0, '#2a2820');
  g.addColorStop(0.45, '#171712');
  g.addColorStop(1, '#060608');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, size, size);
});

// Engraved text on the center bridge (transparent plate)
function makeEngravingTexture(): THREE.CanvasTexture {
  const w = 1024, h = 288;
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const ctx = c.getContext('2d')!;
  ctx.clearRect(0, 0, w, h);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = 'rgba(44,33,17,0.28)';
  ctx.font = '700 92px Georgia, "Times New Roman", serif';
  ctx.fillText('UNITAS 6497-1', w / 2 + 3, 116 + 4);
  ctx.fillStyle = 'rgba(40,30,16,0.9)';
  ctx.fillText('UNITAS 6497-1', w / 2, 116);
  ctx.font = '600 48px Georgia, "Times New Roman", serif';
  ctx.fillStyle = 'rgba(44,33,17,0.28)';
  ctx.fillText('17 JEWELS · SWISS MADE', w / 2 + 2, 218 + 3);
  ctx.fillStyle = 'rgba(40,30,16,0.88)';
  ctx.fillText('17 JEWELS · SWISS MADE', w / 2, 218);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

// ==================================================================================================
//  Materials
// ==================================================================================================
const matSteel = new THREE.MeshPhysicalMaterial({ color: 0xe2e6eb, metalness: 1.0, roughness: 0.2, clearcoat: 0.35, clearcoatRoughness: 0.16, envMapIntensity: 1.2 });
const matSteelPolished = new THREE.MeshPhysicalMaterial({ color: 0xf2f5f8, metalness: 1.0, roughness: 0.1, clearcoat: 0.3, clearcoatRoughness: 0.1, envMapIntensity: 1.5 });
const matBrass = new THREE.MeshPhysicalMaterial({ color: 0xcf9f57, metalness: 1.0, roughness: 0.32, clearcoat: 0.18, clearcoatRoughness: 0.3, envMapIntensity: 1.0 });
const matGold = new THREE.MeshPhysicalMaterial({ color: 0xe0b765, metalness: 1.0, roughness: 0.17, clearcoat: 0.45, clearcoatRoughness: 0.14, envMapIntensity: 1.25 });
const matBlued = new THREE.MeshPhysicalMaterial({ color: 0x2c3968, metalness: 1.0, roughness: 0.3, clearcoat: 0.9, clearcoatRoughness: 0.1, envMapIntensity: 1.25 });
const matRuby = new THREE.MeshPhysicalMaterial({ color: 0xc41515, metalness: 0.05, roughness: 0.09, clearcoat: 1.0, clearcoatRoughness: 0.05, emissive: 0x560505, emissiveIntensity: 0.55, envMapIntensity: 1.1 });
const matHairspring = new THREE.MeshPhysicalMaterial({ color: 0x44579a, metalness: 0.95, roughness: 0.28, clearcoat: 0.6, clearcoatRoughness: 0.15, envMapIntensity: 1.35 });
const matDark = new THREE.MeshPhysicalMaterial({ color: 0x1c1d22, metalness: 0.9, roughness: 0.5, envMapIntensity: 0.6 });
const matPlate = new THREE.MeshPhysicalMaterial({ map: canvasTexture(512, drawPerlage, 1 / 34), color: 0xffffff, metalness: 0.88, roughness: 0.3, clearcoat: 0.5, clearcoatRoughness: 0.22, envMapIntensity: 0.95 });
const matBridge = new THREE.MeshPhysicalMaterial({ map: canvasTexture(512, drawGenevaStripes, 1 / 27), color: 0xffffff, metalness: 0.9, roughness: 0.26, clearcoat: 0.6, clearcoatRoughness: 0.16, envMapIntensity: 1.0 });

// ==================================================================================================
//  Movement constants (1 unit = 1 mm)
// ==================================================================================================
const MOD = 0.25;
const BARREL_TEETH = 72, BARREL_R = (MOD * BARREL_TEETH) / 2;
const CENTER_TEETH = 80, CENTER_R = (MOD * CENTER_TEETH) / 2;
const CENTER_PINION = 12, CENTER_PINION_R = (MOD * CENTER_PINION) / 2;
const THIRD_TEETH = 75, THIRD_R = (MOD * THIRD_TEETH) / 2;
const THIRD_PINION = 10, THIRD_PINION_R = (MOD * THIRD_PINION) / 2;
const FOURTH_TEETH = 80, FOURTH_R = (MOD * FOURTH_TEETH) / 2;
const FOURTH_PINION = 10, FOURTH_PINION_R = (MOD * FOURTH_PINION) / 2;
const ESCAPE_TEETH = 15, ESCAPE_R = (MOD * ESCAPE_TEETH) / 2;
const ESCAPE_PINION = 8, ESCAPE_PINION_R = (MOD * ESCAPE_PINION) / 2;

const CENTER_POS = { x: 0, z: 0 };
const BARREL_POS = { x: -9.09, z: 5.25 };
const THIRD_POS = { x: 9.22, z: -6.44 };
const FOURTH_POS = { x: 11.07, z: -16.91 };
const ESCAPE_POS = { x: 8.22, z: -27.54 };
const BALANCE_POS = { x: 13.30, z: -31.10 };
const MINUTE_AXIS_ANGLE = 118 * Math.PI / 180;
const MOON_POS = { x: 6.6 * Math.cos(MINUTE_AXIS_ANGLE), z: 6.6 * Math.sin(MINUTE_AXIS_ANGLE) };

const BAL_DIR = new THREE.Vector3(BALANCE_POS.x, 0, BALANCE_POS.z).normalize();
const COCK_ROOT = new THREE.Vector3(BALANCE_POS.x + BAL_DIR.x * 7.0, 0, BALANCE_POS.z + BAL_DIR.z * 7.0);
const COCK_ANGLE = Math.atan2(BALANCE_POS.z - COCK_ROOT.z, BALANCE_POS.x - COCK_ROOT.x);

const BAL_FROM_ESC = new THREE.Vector3(BALANCE_POS.x - ESCAPE_POS.x, 0, BALANCE_POS.z - ESCAPE_POS.z).normalize();
const FORK_PIVOT = new THREE.Vector3(ESCAPE_POS.x + BAL_FROM_ESC.x * 2.7, 0, ESCAPE_POS.z + BAL_FROM_ESC.z * 2.7);
const FORK_TO_ESC = Math.atan2(ESCAPE_POS.z - FORK_PIVOT.z, ESCAPE_POS.x - FORK_PIVOT.x);

const FORK_BASE_H = 9.1;

// ==================================================================================================
//  Shape builders
// ==================================================================================================
function gearShapePoints(teeth: number, mod: number): THREE.Vector2[] {
  const pitch = (mod * teeth) / 2;
  const rTip = pitch + 0.32 * mod;
  const rRoot = pitch - 0.58 * mod;
  const ta = (Math.PI * 2) / teeth;
  const tHalf = 0.20 * ta;
  const rHalf = 0.34 * ta;
  const pts: THREE.Vector2[] = [];
  for (let i = 0; i < teeth; i++) {
    const a = i * ta;
    pts.push(new THREE.Vector2(rRoot * Math.cos(a - rHalf), rRoot * Math.sin(a - rHalf)));
    pts.push(new THREE.Vector2(rTip * Math.cos(a - tHalf), rTip * Math.sin(a - tHalf)));
    pts.push(new THREE.Vector2(rTip * Math.cos(a + tHalf), rTip * Math.sin(a + tHalf)));
    pts.push(new THREE.Vector2(rRoot * Math.cos(a + rHalf), rRoot * Math.sin(a + rHalf)));
    pts.push(new THREE.Vector2(rRoot * Math.cos(a + ta - rHalf), rRoot * Math.sin(a + ta - rHalf)));
  }
  return pts;
}

function gearGeometry(teeth: number, mod: number, th: number, holeR: number, bevel = 0.05): THREE.BufferGeometry {
  const pts = gearShapePoints(teeth, mod);
  const shape = new THREE.Shape(pts);
  if (holeR > 0.01) {
    const hole = new THREE.Path();
    hole.absarc(0, 0, holeR, 0, Math.PI * 2, true);
    shape.holes.push(hole);
  }
  const geo = new THREE.ExtrudeGeometry(shape, { depth: th, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel * 1.2, bevelSegments: 1, curveSegments: 16 });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -th / 2, 0);
  return geo;
}

function extrudeShape(shape: THREE.Shape, th: number, mat: THREE.Material, bevel = 0.12): THREE.Mesh {
  const geo = new THREE.ExtrudeGeometry(shape, { depth: th, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 2, curveSegments: 24 });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -th / 2, 0);
  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

function cylinder(rTop: number, rBot: number, h: number, mat: THREE.Material, seg = 24): THREE.Mesh {
  const geo = new THREE.CylinderGeometry(rTop, rBot, h, seg);
  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

function pitchROf(teeth: number, mod: number): number { return (mod * teeth) / 2; }

// ==================================================================================================
//  Movement build
// ==================================================================================================
const movementGroup = new THREE.Group();
scene.add(movementGroup);

const parts: THREE.Object3D[] = [];

function radialOf(x: number, z: number): THREE.Vector3 {
  const l = Math.hypot(x, z);
  if (l < 0.01) return new THREE.Vector3(0, 0, 0);
  return new THREE.Vector3(x / l, 0, z / l);
}

function addPart(name: string, obj: THREE.Object3D, radialMag: number, upMag: number): THREE.Object3D {
  obj.name = name;
  const base = obj.position.clone();
  const dir = radialOf(base.x, base.z).multiplyScalar(radialMag);
  if (dir.lengthSq() < 0.001) dir.set(0, 0, 0);
  dir.y = upMag;
  obj.userData.base = base;
  obj.userData.dir = dir;
  movementGroup.add(obj);
  parts.push(obj);
  return obj;
}

// ---- main plate ----
const plateShape = new THREE.Shape();
plateShape.absarc(0, 0, 41, 0, Math.PI * 2, false);
const plate = extrudeShape(plateShape, 1.3, matPlate, 0.4);
plate.position.set(0, -0.65, 0);
addPart('main_plate', plate, 0, 0);

// ---- barrel ----
function buildBarrel(): THREE.Group {
  const g = new THREE.Group();
  const gear = new THREE.Mesh(gearGeometry(BARREL_TEETH, MOD, 1.7, 6.1, 0.06), matBrass);
  gear.castShadow = true; gear.receiveShadow = true;
  g.add(gear);
  for (let i = 0; i < 4; i++) {
    const holder = new THREE.Group();
    holder.rotation.y = (i * Math.PI) / 2 + 0.3;
    const spoke = new THREE.Mesh(new THREE.BoxGeometry(4.0, 0.85, 1.05), matBrass);
    spoke.position.set(4.05, 0, 0);
    spoke.castShadow = true;
    holder.add(spoke);
    g.add(holder);
  }
  const hub = cylinder(2.0, 2.0, 2.1, matSteelPolished, 20);
  hub.position.set(0, 0.1, 0);
  g.add(hub);
  return g;
}
const barrel = buildBarrel();
barrel.position.set(BARREL_POS.x, 1.4, BARREL_POS.z);
addPart('mainspring_barrel', barrel, 13, 7);

function buildSpiral(r0: number, r1: number, coils: number, tube: number, mat: THREE.Material, startAngle = 0): THREE.Group {
  const g = new THREE.Group();
  const N = Math.round(coils * 100);
  const pts: THREE.Vector3[] = [];
  const total = coils * Math.PI * 2;
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    const r = r0 + (r1 - r0) * t;
    const a = startAngle + t * total;
    pts.push(new THREE.Vector3(Math.cos(a) * r, 0, Math.sin(a) * r));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const geo = new THREE.TubeGeometry(curve, Math.round(N * 1.15), tube, 8, false);
  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = true;
  g.add(mesh);
  return g;
}
const mainspring = buildSpiral(2.6, 5.7, 3.3, 0.30, matBrass, 0.6);
mainspring.position.set(BARREL_POS.x, 1.35, BARREL_POS.z);
addPart('mainspring', mainspring, 13, 11);

const arbor = new THREE.Group();
const mainArborShaft = cylinder(0.8, 0.95, 4.9, matSteelPolished, 20);
mainArborShaft.position.set(0, 2.6, 0);
const arborTip = cylinder(0.55, 0.55, 0.7, matSteelPolished, 16);
arborTip.position.set(0, 5.1, 0);
arbor.add(mainArborShaft, arborTip);
arbor.position.set(BARREL_POS.x, 0.2, BARREL_POS.z);
addPart('arbor', arbor, 13, 6);

// ---- center wheel ----
function buildSpokedWheel(teeth: number, mod: number, th: number, holeR: number, spokeCount: number, hubR: number, spokeW: number, mat: THREE.Material, hubMat: THREE.Material): THREE.Group {
  const g = new THREE.Group();
  const gear = new THREE.Mesh(gearGeometry(teeth, mod, th, holeR, 0.04), mat);
  gear.castShadow = true; gear.receiveShadow = true;
  g.add(gear);
  for (let i = 0; i < spokeCount; i++) {
    const holder = new THREE.Group();
    holder.rotation.y = (i * Math.PI * 2) / spokeCount;
    const spoke = new THREE.Mesh(new THREE.BoxGeometry(pitchROf(teeth, mod) - holeR - 0.6, th * 0.55, spokeW), mat);
    spoke.position.set((holeR + pitchROf(teeth, mod)) / 2 - 0.1, 0, 0);
    spoke.castShadow = true;
    holder.add(spoke);
    g.add(holder);
  }
  const hub = cylinder(hubR, hubR, th * 1.15, hubMat, 24);
  g.add(hub);
  return g;
}
const centerWheel = buildSpokedWheel(CENTER_TEETH, MOD, 1.2, 3.0, 5, 2.45, 1.15, matSteel, matSteelPolished);
centerWheel.position.set(CENTER_POS.x, 3.3, CENTER_POS.z);
addPart('center_wheel', centerWheel, 0, 12);

function buildPinion(leaves: number, mod: number, th: number, mat: THREE.Material, shaftH: number, shaftR: number): THREE.Group {
  const g = new THREE.Group();
  const gear = new THREE.Mesh(gearGeometry(leaves, mod, th, 0, 0.03), mat);
  gear.castShadow = true;
  g.add(gear);
  const shaft = cylinder(shaftR, shaftR, shaftH, mat, 12);
  shaft.position.y = -shaftH / 2 + 0.4;
  g.add(shaft);
  return g;
}

const centerPinion = buildPinion(CENTER_PINION, MOD, 1.1, matSteelPolished, 1.6, 0.55);
centerPinion.position.set(CENTER_POS.x, 1.4, CENTER_POS.z);
addPart('center_pinion', centerPinion, 0, 12.5);

const centerArbor = cylinder(0.75, 0.75, 16.4, matSteelPolished, 18);
centerArbor.position.set(CENTER_POS.x, 8.9, CENTER_POS.z);
addPart('center_arbor', centerArbor, 0, 11);

// ---- third wheel ----
const thirdWheel = buildSpokedWheel(THIRD_TEETH, MOD, 1.3, 2.9, 5, 2.35, 1.05, matSteel, matSteelPolished);
thirdWheel.position.set(THIRD_POS.x, 5.9, THIRD_POS.z);
addPart('third_wheel', thirdWheel, 12, 6);

const thirdPinion = buildPinion(THIRD_PINION, MOD, 1.0, matSteelPolished, 1.4, 0.5);
thirdPinion.position.set(THIRD_POS.x, 3.3, THIRD_POS.z);
addPart('third_pinion', thirdPinion, 12, 6);

const thirdArbor = cylinder(0.6, 0.6, 5.6, matSteelPolished, 14);
thirdArbor.position.set(THIRD_POS.x, 3.0, THIRD_POS.z);
addPart('third_arbor', thirdArbor, 12, 6);

// ---- fourth wheel ----
const fourthWheel = buildSpokedWheel(FOURTH_TEETH, MOD, 1.3, 2.9, 5, 2.45, 1.1, matSteel, matSteelPolished);
fourthWheel.position.set(FOURTH_POS.x, 8.2, FOURTH_POS.z);
addPart('fourth_wheel', fourthWheel, 14, 6);

const fourthPinion = buildPinion(FOURTH_PINION, MOD, 1.0, matSteelPolished, 1.4, 0.5);
fourthPinion.position.set(FOURTH_POS.x, 5.9, FOURTH_POS.z);
addPart('fourth_pinion', fourthPinion, 14, 6);

const fourthArbor = cylinder(0.55, 0.55, 8.3, matSteelPolished, 16);
fourthArbor.position.set(FOURTH_POS.x, 4.6, FOURTH_POS.z);
addPart('fourth_arbor', fourthArbor, 14, 6);

// ---- escape wheel + pinion ----
const escapeWheel = new THREE.Group();
const escapeGear = new THREE.Mesh(gearGeometry(ESCAPE_TEETH, MOD, 0.5, 0, 0.02), matSteelPolished);
escapeGear.castShadow = true;
escapeWheel.add(escapeGear);
const escapeHub = cylinder(1.05, 1.05, 0.8, matSteel, 14);
escapeWheel.add(escapeHub);
escapeWheel.position.set(ESCAPE_POS.x, 9.7, ESCAPE_POS.z);
addPart('escape_wheel', escapeWheel, 16, 7);

const escapePinion = buildPinion(ESCAPE_PINION, MOD, 0.85, matSteel, 1.3, 0.45);
escapePinion.position.set(ESCAPE_POS.x, 8.2, ESCAPE_POS.z);
addPart('escape_pinion', escapePinion, 16, 7);

const escapeArbor = cylinder(0.5, 0.5, 9.0, matSteelPolished, 14);
escapeArbor.position.set(ESCAPE_POS.x, 5.1, ESCAPE_POS.z);
addPart('escape_arbor', escapeArbor, 16, 7);

// ---- balance ----
function buildBalance(): THREE.Group {
  const g = new THREE.Group();
  const rim = new THREE.Mesh(new THREE.TorusGeometry(5.0, 0.45, 14, 64), matGold);
  rim.rotation.x = Math.PI / 2;
  rim.castShadow = true;
  g.add(rim);
  for (let i = 0; i < 3; i++) {
    const holder = new THREE.Group();
    holder.rotation.y = (i * Math.PI * 2) / 3;
    const spoke = new THREE.Mesh(new THREE.BoxGeometry(4.4, 0.7, 0.75), matGold);
    spoke.position.set(2.5, 0, 0);
    spoke.castShadow = true;
    holder.add(spoke);
    g.add(holder);
  }
  for (let i = 0; i < 4; i++) {
    const holder = new THREE.Group();
    holder.rotation.y = (i * Math.PI * 2) / 4 + Math.PI / 8;
    const s = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.9, 10), matSteelPolished);
    s.rotation.z = Math.PI / 2;
    s.position.set(4.98, 0, 0);
    s.castShadow = true;
    holder.add(s);
    g.add(holder);
  }
  const hub = cylinder(0.8, 0.8, 0.95, matGold, 16);
  g.add(hub);
  const pin = cylinder(0.38, 0.38, 9.9, matSteelPolished, 12);
  pin.position.set(0, -4.9, 0);
  g.add(pin);
  const terminal = cylinder(0.38, 0.38, 0.8, matSteel, 12);
  terminal.position.set(0, 0.75, 0);
  g.add(terminal);
  return g;
}
const balance = buildBalance();
balance.position.set(BALANCE_POS.x, 10.2, BALANCE_POS.z);
addPart('balance_wheel', balance, 8, 16);

// ---- hairspring (blued thin flat spiral) ----
function buildHairspring(): THREE.Group {
  const g = new THREE.Group();
  const coils = 4.5;
  const r0 = 0.55, r1 = 3.3;
  const startA = Math.atan2(BAL_DIR.z, BAL_DIR.x) - coils * Math.PI * 2;
  const N = 380;
  const pts: THREE.Vector3[] = [];
  const total = coils * Math.PI * 2;
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    const r = r0 + (r1 - r0) * t;
    const a = startA + t * total;
    pts.push(new THREE.Vector3(Math.cos(a) * r, 0, Math.sin(a) * r));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const geo = new THREE.TubeGeometry(curve, 430, 0.14, 6, false);
  const mesh = new THREE.Mesh(geo, matHairspring);
  mesh.castShadow = true;
  g.add(mesh);
  const collet = cylinder(0.34, 0.34, 0.7, matHairspring, 12);
  collet.position.set(0, -0.35, 0);
  g.add(collet);
  return g;
}
const hairspring = buildHairspring();
hairspring.position.set(BALANCE_POS.x, 11.35, BALANCE_POS.z);
addPart('hairspring', hairspring, 6, 19);

// ---- stud (outer end of hairspring) ----
const studPos = new THREE.Vector3(BALANCE_POS.x + BAL_DIR.x * 3.3, 0, BALANCE_POS.z + BAL_DIR.z * 3.3);
const stud = new THREE.Group();
const studPin = cylinder(0.27, 0.27, 0.7, matSteelPolished, 12);
studPin.position.set(0, 0.35, 0);
stud.add(studPin);
const studTip = cylinder(0.45, 0.32, 0.28, matSteelPolished, 12);
studTip.position.set(0, 0.8, 0);
stud.add(studTip);
stud.position.set(studPos.x, 11.05, studPos.z);
addPart('stud', stud, 6, 20);

// ---- pallet fork ----
function buildPalletFork(): THREE.Group {
  const g = new THREE.Group();
  const forkMat = matSteelPolished;
  for (const s of [1, -1]) {
    const arm = new THREE.Group();
    arm.rotation.y = s * 0.36;
    const armBox = new THREE.Mesh(new THREE.BoxGeometry(2.75, 0.42, 0.95), forkMat);
    armBox.position.set(1.5, 0, 0);
    armBox.castShadow = true;
    arm.add(armBox);
    const prong = new THREE.Mesh(new THREE.BoxGeometry(1.55, 0.42, 0.75), forkMat);
    prong.position.set(2.6, 0, -s * 0.62);
    prong.rotation.y = s * 0.5;
    prong.castShadow = true;
    arm.add(prong);
    g.add(arm);
  }
  const hub = cylinder(0.72, 0.78, 0.55, forkMat, 18);
  g.add(hub);
  const pin = cylinder(0.32, 0.32, 2.2, matSteelPolished, 12);
  pin.position.set(0, 0.9, 0);
  g.add(pin);
  const post = cylinder(0.5, 0.62, FORK_BASE_H, matSteelPolished, 12);
  post.position.set(0, -FORK_BASE_H / 2 - 0.35, 0);
  g.add(post);
  return g;
}
const fork = buildPalletFork();
fork.position.set(FORK_PIVOT.x, 9.68, FORK_PIVOT.z);
addPart('pallet_fork', fork, 17, 9);

// ---- balance cock ----
function buildBalanceCock(): THREE.Group {
  const g = new THREE.Group();
  const s = new THREE.Shape();
  s.moveTo(0, -1.75);
  s.lineTo(4.55, -1.0);
  s.lineTo(6.95, 0);
  s.lineTo(4.55, 1.0);
  s.lineTo(0, 1.75);
  s.closePath();
  const arm = extrudeShape(s, 0.85, matBridge, 0.1);
  arm.position.set(0, 0.45, 0);
  g.add(arm);
  const pillar = cylinder(1.3, 1.5, 12.0, matBridge, 20);
  pillar.position.set(0, -6.0, 0);
  g.add(pillar);
  const root = cylinder(2.1, 2.35, 1.1, matBridge, 20);
  root.position.set(0, 0.55, 0);
  g.add(root);
  const end = cylinder(1.15, 1.15, 0.5, matBridge, 16);
  end.position.set(6.75, 0.35, 0);
  g.add(end);
  return g;
}
const balanceCock = buildBalanceCock();
balanceCock.position.set(COCK_ROOT.x, 12.05, COCK_ROOT.z);
balanceCock.rotation.y = -COCK_ANGLE;
addPart('balance_cock', balanceCock, 4, 22);

// ---- bridges ----
const barrelBridgeShape = new THREE.Shape();
barrelBridgeShape.absarc(0, 0, 3.95, 0, Math.PI * 2, false);
barrelBridgeShape.holes.push(new THREE.Path().absarc(0, 0, 1.3, 0, Math.PI * 2, true));
const barrelBridge = extrudeShape(barrelBridgeShape, 0.9, matBridge, 0.14);
barrelBridge.position.set(BARREL_POS.x, 4.4, BARREL_POS.z);
addPart('barrel_bridge', barrelBridge, 13, 10);

const centerBridgeShape = new THREE.Shape();
centerBridgeShape.absarc(0, 0, 6.2, 0, Math.PI * 2, false);
centerBridgeShape.holes.push(new THREE.Path().absarc(0, 0, 1.35, 0, Math.PI * 2, true));
const centerBridge = extrudeShape(centerBridgeShape, 0.9, matBridge, 0.14);
centerBridge.position.set(CENTER_POS.x, 7.1, CENTER_POS.z);
addPart('center_bridge', centerBridge, 0, 15);

// engraved text on the center bridge
const decal = new THREE.Mesh(
  new THREE.PlaneGeometry(5.6, 1.55),
  new THREE.MeshBasicMaterial({ map: makeEngravingTexture(), transparent: true, depthWrite: false, toneMapped: false })
);
decal.rotation.x = -Math.PI / 2;
decal.position.set(CENTER_POS.x, 7.58, -3.9);
addPart('engraving_decal', decal, 0, 15.3);

// ---- hands ----
function buildHand(len: number, w: number, tail: number, thick: number, mat: THREE.Material, hubR: number): THREE.Group {
  const g = new THREE.Group();
  const s = new THREE.Shape();
  s.moveTo(len, 0);
  s.lineTo(len * 0.7, w);
  s.lineTo(0.3, w);
  s.lineTo(0.3, -w);
  s.lineTo(len * 0.7, -w);
  s.closePath();
  g.add(extrudeShape(s, thick, mat, 0.07));
  if (tail > 0) {
    const tailDisc = cylinder(tail, tail, thick * 0.85, mat, 20);
    tailDisc.position.set(-tail * 0.85, 0, 0);
    g.add(tailDisc);
  }
  const hub = cylinder(hubR, hubR, 0.5, matGold, 18);
  hub.position.set(0, thick * 0.5, 0);
  g.add(hub);
  return g;
}
const minuteHand = buildHand(17.5, 0.95, 2.15, 0.32, matGold, 0.9);
minuteHand.position.set(CENTER_POS.x, 17.05, CENTER_POS.z);
addPart('minute_hand', minuteHand, 0, 27);

const hourHand = buildHand(13.0, 1.05, 2.5, 0.34, matGold, 0.8);
hourHand.position.set(CENTER_POS.x, 16.15, CENTER_POS.z);
addPart('hour_hand', hourHand, 0, 24);

const secondsHand = buildHand(8.0, 0.5, 1.05, 0.24, matSteelPolished, 0.55);
secondsHand.position.set(FOURTH_POS.x, 9.0, FOURTH_POS.z);
addPart('seconds_hand', secondsHand, 14, 17);

// ---- hour train (cannon pinion -> minute wheel -> hour wheel, 12:1) ----
const cannon = buildPinion(6, 0.2, 1.0, matGold, 0.9, 0.5);
cannon.position.set(CENTER_POS.x, 14.4, CENTER_POS.z);
addPart('cannon_pinion', cannon, 0, 25);

const hourWheel = (() => {
  const g = new THREE.Group();
  const gear = new THREE.Mesh(gearGeometry(36, 0.2, 1.0, 1.9, 0.03), matGold);
  gear.castShadow = true;
  g.add(gear);
  const hub = cylinder(2.1, 2.1, 1.35, matGold, 18);
  g.add(hub);
  for (let i = 0; i < 3; i++) {
    const holder = new THREE.Group();
    holder.rotation.y = (i * Math.PI * 2) / 3;
    const spoke = new THREE.Mesh(new THREE.BoxGeometry(2.1, 0.55, 0.75), matGold);
    spoke.position.set(2.5, 0, 0);
    spoke.castShadow = true;
    holder.add(spoke);
    g.add(holder);
  }
  return g;
})();
hourWheel.position.set(CENTER_POS.x, 13.4, CENTER_POS.z);
addPart('hour_wheel', hourWheel, 0, 22);

const minuteWheel = (() => {
  const g = new THREE.Group();
  const disc = new THREE.Mesh(gearGeometry(60, 0.2, 1.1, 2.35, 0.03), matSteel);
  disc.castShadow = true;
  g.add(disc);
  for (let i = 0; i < 5; i++) {
    const holder = new THREE.Group();
    holder.rotation.y = (i * Math.PI * 2) / 5;
    const spoke = new THREE.Mesh(new THREE.BoxGeometry(3.5, 0.6, 0.85), matSteel);
    spoke.position.set(3.95, 0, 0);
    spoke.castShadow = true;
    holder.add(spoke);
    g.add(holder);
  }
  const hub = cylinder(2.35, 2.35, 1.4, matSteelPolished, 18);
  g.add(hub);
  const pinion = new THREE.Mesh(gearGeometry(30, 0.2, 1.0, 0, 0.03), matSteel);
  pinion.castShadow = true;
  pinion.position.set(0, -0.55, 0);
  g.add(pinion);
  const arborM = cylinder(0.5, 0.5, 13.4, matSteelPolished, 12);
  arborM.position.set(0, -6.2, 0);
  g.add(arborM);
  return g;
})();
minuteWheel.position.set(MOON_POS.x, 14.05, MOON_POS.z);
addPart('minute_wheel', minuteWheel, 12, 19);

// ---- crown / stem / ratchet / setting lever / click ----
const crown = new THREE.Group();
const crownBody = cylinder(3.6, 3.6, 3.4, matSteelPolished, 26);
crownBody.rotation.z = Math.PI / 2;
crownBody.position.set(0, 0, 0);
crownBody.castShadow = true;
const crownRing1 = new THREE.Mesh(new THREE.TorusGeometry(3.65, 0.32, 10, 30), matSteelPolished);
crownRing1.rotation.y = Math.PI / 2;
crownRing1.position.set(-1.0, 0, 0);
crownRing1.castShadow = true;
const crownRing2 = crownRing1.clone();
crownRing2.position.set(1.0, 0, 0);
const crownCap = cylinder(2.85, 3.2, 0.45, matSteelPolished, 24);
crownCap.rotation.z = Math.PI / 2;
crownCap.position.set(2.0, 0, 0);
crownCap.castShadow = true;
crown.add(crownBody, crownRing1, crownRing2, crownCap);
crown.position.set(46.0, 2.5, 0);
addPart('crown', crown, 16, 0);

const stem = cylinder(1.3, 1.3, 5.0, matSteel, 16);
stem.rotation.z = Math.PI / 2;
stem.position.set(41.8, 2.5, 0);
addPart('stem', stem, 16, 0);

const ratchet = new THREE.Group();
const ratchetGear = new THREE.Mesh(gearGeometry(16, 0.24, 0.85, 0, 0.03), matSteel);
ratchetGear.castShadow = true;
ratchet.add(ratchetGear);
const ratchetHub = cylinder(0.85, 0.85, 1.5, matSteel, 14);
ratchet.add(ratchetHub);
ratchet.rotation.z = Math.PI / 2;
ratchet.position.set(36.5, 2.5, 0);
addPart('ratchet_wheel', ratchet, 12, 8);

const settingLever = new THREE.Group();
const leverPlate = new THREE.Mesh(new THREE.BoxGeometry(5.6, 0.5, 1.9), matBrass);
leverPlate.castShadow = true;
const leverTab = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.5, 1.0), matBrass);
leverTab.position.set(-2.5, 0, 0.95);
leverTab.castShadow = true;
settingLever.add(leverPlate, leverTab);
settingLever.position.set(33.3, 1.5, 3.4);
settingLever.rotation.y = -0.45;
addPart('setting_lever', settingLever, 9, 5);

const clickLever = new THREE.Group();
const clickPlate = new THREE.Mesh(new THREE.BoxGeometry(4.8, 0.45, 1.5), matSteel);
clickPlate.castShadow = true;
const clickTooth = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.45, 0.9), matSteel);
clickTooth.position.set(-2.1, 0, 0.55);
clickTooth.castShadow = true;
clickLever.add(clickPlate, clickTooth);
const springCurve = new THREE.CatmullRomCurve3([
  new THREE.Vector3(2.6, 0, 0),
  new THREE.Vector3(2.9, 0, 0.35),
  new THREE.Vector3(3.1, 0, 0.7),
  new THREE.Vector3(3.3, 0, 1.05),
]);
const clickSpring = new THREE.Mesh(new THREE.TubeGeometry(springCurve, 16, 0.12, 6), matSteelPolished);
clickSpring.castShadow = true;
clickLever.add(clickSpring);
clickLever.position.set(33.3, 1.5, -3.6);
clickLever.rotation.y = 0.42;
addPart('click', clickLever, 9, 5);

// ---- jewels (17) ----
function addJewel(name: string, x: number, y: number, z: number, up: number): THREE.Object3D {
  const g = new THREE.Group();
  const chaton = cylinder(1.18, 1.28, 0.3, matGold, 20);
  chaton.position.set(0, 0.15, 0);
  const ruby = cylinder(0.82, 0.9, 0.38, matRuby, 18);
  ruby.position.set(0, 0.32, 0);
  ruby.castShadow = true;
  g.add(chaton, ruby);
  g.position.set(x, y, z);
  return addPart(name, g, 3, up);
}
addJewel('jewel_1', BARREL_POS.x, 0.14, BARREL_POS.z, 8);
addJewel('jewel_2', CENTER_POS.x, 0.14, CENTER_POS.z, 7);
addJewel('jewel_3', CENTER_POS.x, 7.58, CENTER_POS.z, 10);
addJewel('jewel_4', THIRD_POS.x, 0.14, THIRD_POS.z, 7);
addJewel('jewel_5', FOURTH_POS.x, 0.14, FOURTH_POS.z, 7);
addJewel('jewel_6', FOURTH_POS.x, 8.92, FOURTH_POS.z, 10);
addJewel('jewel_7', ESCAPE_POS.x, 0.14, ESCAPE_POS.z, 8);
addJewel('jewel_8', ESCAPE_POS.x, 8.82, ESCAPE_POS.z, 9);
addJewel('jewel_9', BALANCE_POS.x, 11.42, BALANCE_POS.z, 10);
addJewel('jewel_10', FORK_PIVOT.x, 10.35, FORK_PIVOT.z, 9);
addJewel('jewel_11', CENTER_POS.x, 14.95, CENTER_POS.z, 10);
addJewel('jewel_12', MOON_POS.x, 0.14, MOON_POS.z, 7);
addJewel('jewel_13', MOON_POS.x, 15.0, MOON_POS.z, 10);
addJewel('jewel_14', CENTER_POS.x, 15.6, CENTER_POS.z, 10);
addJewel('jewel_15', BALANCE_POS.x, 0.14, BALANCE_POS.z, 7);
addJewel('jewel_16', 33.3, 1.75, 3.4, 8);
addJewel('jewel_17', 36.5, 0.14, 0, 8);

// ---- screws (gold-capped blued screws) ----
function addScrew(name: string, x: number, y: number, z: number, up: number): THREE.Object3D {
  const g = new THREE.Group();
  const head = cylinder(0.78, 0.82, 0.32, matBlued, 20);
  head.position.set(0, 0.16, 0);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(0.78, 18, 8, 0, Math.PI * 2, 0, Math.PI / 2), matBlued);
  dome.scale.set(1, 0.42, 1);
  dome.position.set(0, 0.3, 0);
  dome.castShadow = true;
  const slot = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.1, 0.26), matDark);
  slot.position.set(0, 0.44, 0);
  slot.castShadow = true;
  g.add(head, dome, slot);
  g.position.set(x, y, z);
  return addPart(name, g, 2, up);
}
addScrew('screw_1', BARREL_POS.x + 3.0 * Math.cos(1.9), 4.85, BARREL_POS.z + 3.0 * Math.sin(1.9), 12);
addScrew('screw_2', BARREL_POS.x + 3.0 * Math.cos(3.9), 4.85, BARREL_POS.z + 3.0 * Math.sin(3.9), 12);
addScrew('screw_3', BARREL_POS.x + 3.0 * Math.cos(5.35), 4.85, BARREL_POS.z + 3.0 * Math.sin(5.35), 12);
addScrew('screw_4', 5.0 * Math.cos(0.68), 7.55, 5.0 * Math.sin(0.68), 16);
addScrew('screw_5', 5.0 * Math.cos(0.68 + Math.PI), 7.55, 5.0 * Math.sin(0.68 + Math.PI), 16);
addScrew('screw_6', COCK_ROOT.x, 13.12, COCK_ROOT.z, 20);
addScrew('screw_7', -31.6, 0.42, 18.25, 5);
addScrew('screw_8', 6.3, 0.42, -35.9, 5);

// ---- ground ----
const ground = new THREE.Mesh(new THREE.CircleGeometry(150, 48), new THREE.MeshStandardMaterial({ map: floorTexture, roughness: 1, metalness: 0 }));
ground.rotation.x = -Math.PI / 2;
ground.position.y = -14;
ground.receiveShadow = true;
scene.add(ground);

// ==================================================================================================
//  Simulation — exact formulas
// ==================================================================================================
function getState(t: number) {
  const k = Math.floor(5 * t);
  const tau = k / 5;
  const fourth = (2 * Math.PI * tau) / 60;
  const center = (2 * Math.PI * tau) / 3600;
  return {
    t, k, tau,
    balance: 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t),
    pallet: 0.2 * (k % 2 === 0 ? 1 : -1),
    escape: -k * Math.PI * 2 / 30,
    fourth,
    third: -fourth * (FOURTH_PINION / THIRD_TEETH),
    center,
    barrel: -center * (CENTER_PINION / BARREL_TEETH),
    second: fourth,
    minute: center,
    hour: center / 12,
    cannon: center,
    minuteWheel: -center / 10,
    hourWheel: center / 12,
  };
}

let wT = 0;
let explodeCurrent = 0;
let explodeTarget = 0;

function applyAngles(): void {
  const s = getState(wT);
  centerWheel.rotation.y = s.center;
  centerPinion.rotation.y = s.center;
  barrel.rotation.y = s.barrel;
  mainspring.rotation.y = s.barrel;
  thirdWheel.rotation.y = s.third;
  thirdPinion.rotation.y = s.third;
  fourthWheel.rotation.y = s.fourth;
  fourthPinion.rotation.y = s.fourth;
  escapeWheel.rotation.y = s.escape;
  escapePinion.rotation.y = s.escape;
  fork.rotation.y = -FORK_TO_ESC + s.pallet;
  balance.rotation.y = s.balance;
  const breathe = s.balance / (1.2 * Math.PI);
  const b = 1 + 0.055 * breathe;
  hairspring.scale.set(b, 1, b);
  minuteHand.rotation.y = s.minute;
  hourHand.rotation.y = s.hour;
  secondsHand.rotation.y = s.second;
  cannon.rotation.y = s.cannon;
  minuteWheel.rotation.y = s.minuteWheel;
  hourWheel.rotation.y = s.hourWheel;
}

function applyExplode(f: number): void {
  for (const p of parts) {
    const base = p.userData.base as THREE.Vector3;
    const dir = p.userData.dir as THREE.Vector3;
    p.position.set(base.x + dir.x * f, base.y + dir.y * f, base.z + dir.z * f);
  }
}

const watch = {
  parts,
  paused: false,
  get t() { return wT; },
  get explodeF() { return explodeCurrent; },
  state: (t?: number) => getState(t ?? wT),
  reset(): void {
    wT = 0;
    applyAngles();
  },
  step(dt: number): void {
    wT += dt;
    applyAngles();
  },
  explode(f: number): void {
    const clamped = Math.min(1, Math.max(0, f));
    explodeCurrent = clamped;
    explodeTarget = clamped;
    applyExplode(clamped);
  },
  toggleExplode(): void {
    explodeTarget = explodeTarget > 0.5 ? 0 : 1;
  },
  setPaused(p: boolean): void { this.paused = p; },
};
(window as any).__watch = watch;

// ==================================================================================================
//  DOM labels
// ==================================================================================================
const labelDefs: { text: string; part: THREE.Object3D; offset: THREE.Vector3 }[] = [
  { text: 'Mainspring Barrel', part: barrel, offset: new THREE.Vector3(0, 6.6, 0) },
  { text: 'Center Wheel', part: centerWheel, offset: new THREE.Vector3(0, 6.2, 0) },
  { text: 'Third Wheel', part: thirdWheel, offset: new THREE.Vector3(0, 3.4, 0) },
  { text: 'Fourth Wheel', part: fourthWheel, offset: new THREE.Vector3(0, 3.4, 0) },
  { text: 'Escape Wheel', part: escapeWheel, offset: new THREE.Vector3(0, 3.4, 0) },
  { text: 'Balance', part: balance, offset: new THREE.Vector3(0, 3.6, 0) },
  { text: 'Hairspring', part: hairspring, offset: new THREE.Vector3(0, 1.6, 0) },
  { text: 'Pallet Fork', part: fork, offset: new THREE.Vector3(0, 2.6, 0) },
  { text: 'Crown', part: crown, offset: new THREE.Vector3(0, 3.6, 0) },
  { text: 'Minute Wheel', part: minuteWheel, offset: new THREE.Vector3(0, 2.4, 0) },
];
const labelContainer = document.createElement('div');
labelContainer.style.cssText = 'position:fixed;inset:0;pointer-events:none;z-index:5;overflow:hidden;';
document.body.appendChild(labelContainer);
const labelEls: { el: HTMLDivElement; part: THREE.Object3D; offset: THREE.Vector3 }[] = [];
for (const def of labelDefs) {
  const el = document.createElement('div');
  el.className = 'part-label';
  el.textContent = def.text;
  labelContainer.appendChild(el);
  labelEls.push({ el, part: def.part, offset: def.offset });
}
let labelsVisible = true;

const tmpV = new THREE.Vector3();
const tmpS = new THREE.Vector3();
const camDir = new THREE.Vector3();

function updateLabels(): void {
  if (!labelsVisible) {
    for (const l of labelEls) l.el.style.display = 'none';
    return;
  }
  camera.getWorldDirection(camDir);
  for (const l of labelEls) {
    l.part.getWorldPosition(tmpV);
    tmpV.add(l.offset);
    tmpS.subVectors(tmpV, camera.position);
    if (tmpS.dot(camDir) < 0) { l.el.style.display = 'none'; continue; }
    tmpV.project(camera);
    if (tmpV.z > 1 || tmpV.z < -1) { l.el.style.display = 'none'; continue; }
    const x = (tmpV.x * 0.5 + 0.5) * window.innerWidth;
    const y = (-tmpV.y * 0.5 + 0.5) * window.innerHeight;
    l.el.style.display = 'block';
    l.el.style.left = `${x}px`;
    l.el.style.top = `${y}px`;
  }
}

// ==================================================================================================
//  UI
// ==================================================================================================
const ui = document.createElement('div');
ui.id = 'ui';
ui.innerHTML = `
  <h1>UNITAS <span>6497-1</span></h1>
  <p>17 JEWELS · 18 000 VPH · SWISS LEVER ESCAPEMENT</p>
  <div class="row">
    <button id="btnExplode" title="Toggle exploded view (E)">Explode ⤢</button>
    <button id="btnPause" title="Pause / resume (P)">Pause ⏸</button>
    <button id="btnReset" title="Reset time (R)">Reset ↺</button>
    <button id="btnLabels" title="Toggle labels (L)">Labels ◉</button>
  </div>
  <p class="keyhint">Drag to orbit · wheel to zoom</p>
`;
document.body.appendChild(ui);

const btnExplode = document.getElementById('btnExplode')!;
const btnPause = document.getElementById('btnPause')!;
const btnReset = document.getElementById('btnReset')!;
const btnLabels = document.getElementById('btnLabels')!;
btnExplode.addEventListener('click', () => toggleExplodeAnim());
btnPause.addEventListener('click', () => togglePause());
btnReset.addEventListener('click', () => watch.reset());
btnLabels.addEventListener('click', () => toggleLabels());

function togglePause(): void {
  watch.setPaused(!watch.paused);
  btnPause.textContent = watch.paused ? 'Resume ▶' : 'Pause ⏸';
  btnPause.classList.toggle('active', watch.paused);
}
function toggleLabels(): void {
  labelsVisible = !labelsVisible;
  btnLabels.classList.toggle('active', labelsVisible);
}
function toggleExplodeAnim(): void {
  watch.toggleExplode();
  btnExplode.classList.toggle('active', explodeTarget > 0.5);
}

window.addEventListener('keydown', (e) => {
  const k = e.key.toLowerCase();
  if (k === 'e') toggleExplodeAnim();
  else if (k === 'p') togglePause();
  else if (k === 'r') watch.reset();
  else if (k === 'l') toggleLabels();
});
btnLabels.classList.add('active');

// ==================================================================================================
//  Styles
// ==================================================================================================
const style = document.createElement('style');
style.textContent = `
  html, body { margin: 0; padding: 0; overflow: hidden; background: #07070a; height: 100%; }
  canvas { display: block; }
  #ui { position: fixed; top: 16px; left: 16px; z-index: 10; color: #e8e2d2; font-family: Georgia, 'Times New Roman', serif;
        background: rgba(12,12,16,0.62); border: 1px solid rgba(220,200,160,0.16); border-radius: 12px;
        padding: 14px 18px; backdrop-filter: blur(8px); box-shadow: 0 10px 40px rgba(0,0,0,0.55); max-width: 330px; }
  #ui h1 { margin: 0 0 2px 0; font-size: 21px; letter-spacing: 0.12em; font-weight: 700; color: #eadcb4; }
  #ui h1 span { color: #c8a24f; }
  #ui p { margin: 2px 0 0 0; font-size: 9px; letter-spacing: 0.22em; color: #9b927c; }
  #ui .row { display: flex; gap: 7px; margin-top: 12px; flex-wrap: wrap; }
  #ui button { cursor: pointer; font-family: inherit; font-size: 11px; letter-spacing: 0.05em;
    color: #e5ddc8; background: rgba(52,48,38,0.72); border: 1px solid rgba(220,200,160,0.22);
    border-radius: 7px; padding: 6px 11px; transition: all 0.18s ease; }
  #ui button:hover { background: rgba(84,74,52,0.85); border-color: rgba(232,211,160,0.45); color: #fff2d4; }
  #ui button.active { background: rgba(122,92,42,0.72); border-color: rgba(255,220,150,0.6); color: #ffe9b3; }
  #ui .keyhint { margin-top: 10px; font-size: 9px; letter-spacing: 0.14em; color: #6f6a58; }
  .part-label { position: absolute; margin-left: -1px; transform: translate(-50%, -150%);
    font-family: Georgia, serif; font-size: 11px; font-weight: 600; letter-spacing: 0.07em;
    color: #f0e9d6; background: rgba(10,10,14,0.74); border: 1px solid rgba(214,188,132,0.28);
    border-radius: 6px; padding: 3px 9px; white-space: nowrap; pointer-events: none;
    box-shadow: 0 4px 18px rgba(0,0,0,0.5); }
`;
document.head.appendChild(style);

// ==================================================================================================
//  Render loop (with shallow DOF)
// ==================================================================================================
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bokehPass = new BokehPass(scene, camera, { focus: 98, aperture: 0.00020, maxblur: 0.0065 });
composer.addPass(bokehPass);
composer.addPass(new OutputPass());

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);
});

const clock = new THREE.Clock();
let ready = false;

applyAngles();
applyExplode(0);

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.1);
  if (!watch.paused) watch.step(Math.min(dt, 1 / 30));

  if (Math.abs(explodeCurrent - explodeTarget) > 0.0012) {
    explodeCurrent += (explodeTarget - explodeCurrent) * Math.min(1, dt * 5.5);
    if (Math.abs(explodeCurrent - explodeTarget) < 0.0014) explodeCurrent = explodeTarget;
    applyExplode(explodeCurrent);
  }

  controls.update();
  composer.render();
  updateLabels();

  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
});

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
