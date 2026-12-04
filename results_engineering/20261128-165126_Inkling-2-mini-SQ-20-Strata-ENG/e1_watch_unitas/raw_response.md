```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

// ============================================================
//  Setup — units: 1 unit = 1 mm, movement lies in the x-z plane
// ============================================================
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
scene.fog = new THREE.Fog(0x07070a, 150, 320);

const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 0.5, 600);
camera.position.set(26, 74, 68);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 5, -3);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
controls.minDistance = 24;
controls.maxDistance = 190;
controls.maxPolarAngle = Math.PI * 0.46;
controls.update();

// Lights — studio macro: key (warm), fill (cool), rim (back-left)
const keyLight = new THREE.DirectionalLight(0xfff1dc, 2.6);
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

// Environment map (procedural — no network assets)
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

// ============================================================
//  Canvas textures (procedural)
// ============================================================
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

// Geneva stripes (cotes de Geneve) for bridges
function drawGenevaStripes(ctx: CanvasRenderingContext2D, size: number): void {
  const base = ctx.createLinearGradient(0, 0, size, size);
  base.addColorStop(0, '#b08b52');
  base.addColorStop(0.45, '#d9ba77');
  base.addColorStop(1, '#9c7a45');
  ctx.fillStyle = base;
  ctx.fillRect(0, 0, size, size);
  const stripes = 16;
  const w = size / stripes;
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

// Perlage (overlapping circular grain) for the main plate
function drawPerlage(ctx: CanvasRenderingContext2D, size: number): void {
  const base = ctx.createRadialGradient(size * 0.42, size * 0.42, size * 0.05, size * 0.5, size * 0.5, size * 0.7);
  base.addColorStop(0, '#d3bd8a');
  base.addColorStop(0.55, '#c2a86f');
  base.addColorStop(1, '#94805a');
  ctx.fillStyle = base;
  ctx.fillRect(0, 0, size, size);
  const r = 30;
  const step = 46;
  let row = 0;
  for (let y = -30; y < size + 30; y += step, row++) {
    const off = (row % 2) * (step / 2);
    for (let x = -30; x < size + 30; x += step) {
      const cx = x + off;
      const cy = y;
      const g = ctx.createRadialGradient(cx, cy, 4, cx, cy, r);
      g.addColorStop(0, 'rgba(255,248,228,0.5)');
      g.addColorStop(0.62, 'rgba(140,115,65,0.12)');
      g.addColorStop(0.95, 'rgba(60,45,20,0.30)');
      g.addColorStop(1, 'rgba(255,248,228,0)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.arc(cx, cy, r - 3, 0, Math.PI * 2);
      ctx.strokeStyle = 'rgba(255,246,224,0.28)';
      ctx.lineWidth = 2;
      ctx.stroke();
    }
  }
}

// Soft radial pool for the floor
const floorTexture = canvasTexture(512, (ctx, size) => {
  const g = ctx.createRadialGradient(size / 2, size / 2, 8, size / 2, size / 2, size / 2);
  g.addColorStop(0, '#2a2820');
  g.addColorStop(0.45, '#171712');
  g.addColorStop(1, '#060608');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, size, size);
});

// Engraved text for the center bridge
const engravingTexture = canvasTexture(1024, (ctx, size) => {
  ctx.clearRect(0, 0, size, size);
  ctx.fillStyle = 'rgba(48,36,18,0.92)';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = '700 128px Georgia, "Times New Roman", serif';
  ctx.fillText('UNITAS 6497-1', size / 2, 200);
  ctx.font = '600 62px Georgia, "Times New Roman", serif';
  ctx.fillText('1 7   J E W E L S', size / 2, 380);
  ctx.font = '500 46px Georgia, "Times New Roman", serif';
  ctx.fillText('S W I S S   M A D E', size / 2, 500);
});

// ============================================================
//  Materials — physically based, env-lit metals
// ============================================================
const matSteel = new THREE.MeshPhysicalMaterial({ color: 0xe2e6eb, metalness: 1.0, roughness: 0.2, clearcoat: 0.35, clearcoatRoughness: 0.16, envMapIntensity: 1.2 });
const matSteelPolished = new THREE.MeshPhysicalMaterial({ color: 0xf2f5f8, metalness: 1.0, roughness: 0.1, clearcoat: 0.3, clearcoatRoughness: 0.1, envMapIntensity: 1.45 });
const matBrass = new THREE.MeshPhysicalMaterial({ color: 0xcf9f57, metalness: 1.0, roughness: 0.32, clearcoat: 0.18, clearcoatRoughness: 0.3, envMapIntensity: 1.0 });
const matGold = new THREE.MeshPhysicalMaterial({ color: 0xe0b765, metalness: 1.0, roughness: 0.17, clearcoat: 0.45, clearcoatRoughness: 0.14, envMapIntensity: 1.25 });
const matBlued = new THREE.MeshPhysicalMaterial({ color: 0x2c3968, metalness: 1.0, roughness: 0.3, clearcoat: 0.9, clearcoatRoughness: 0.1, envMapIntensity: 1.25 });
const matRuby = new THREE.MeshPhysicalMaterial({ color: 0xc41515, metalness: 0.05, roughness: 0.09, clearcoat: 1.0, clearcoatRoughness: 0.05, emissive: 0x560505, emissiveIntensity: 0.55, envMapIntensity: 1.1 });
const matHairspring = new THREE.MeshPhysicalMaterial({ color: 0x44579a, metalness: 0.95, roughness: 0.28, clearcoat: 0.6, clearcoatRoughness: 0.15, envMapIntensity: 1.3 });
const matDark = new THREE.MeshPhysicalMaterial({ color: 0x1c1d22, metalness: 0.9, roughness: 0.5 });

const matPlate = new THREE.MeshPhysicalMaterial({ map: canvasTexture(512, drawPerlage, 1 / 34), color: 0xffffff, metalness: 0.88, roughness: 0.3, clearcoat: 0.5, clearcoatRoughness: 0.22, envMapIntensity: 0.95 });
const matBridge = new THREE.MeshPhysicalMaterial({ map: canvasTexture(512, drawGenevaStripes, 1 / 27), color: 0xffffff, metalness: 0.9, roughness: 0.26, clearcoat: 0.6, clearcoatRoughness: 0.16, envMapIntensity: 1.0 });

// ============================================================
//  Movement constants (1 unit = 1 mm)
// ============================================================
const MOD = 0.25; // tooth module per mesh
const BARREL_TEETH = 72, BARREL_R = (MOD * BARREL_TEETH) / 2;   // 9.0
const CENTER_TEETH = 80, CENTER_R = (MOD * CENTER_TEETH) / 2;    // 10.0
const CENTER_PINION = 12, CENTER_PINION_R = (MOD * CENTER_PINION) / 2; // 1.5
const THIRD_TEETH = 75, THIRD_R = (MOD * THIRD_TEETH) / 2;        // 9.375
const THIRD_PINION = 10, THIRD_PINION_R = (MOD * THIRD_PINION) / 2; // 1.25
const FOURTH_TEETH = 80, FOURTH_R = (MOD * FOURTH_TEETH) / 2;     // 10.0
const FOURTH_PINION = 10, FOURTH_PINION_R = (MOD * FOURTH_PINION) / 2; // 1.25
const ESCAPE_TEETH = 15, ESCAPE_R = (MOD * ESCAPE_TEETH) / 2;      // 1.875
const ESCAPE_PINION = 8, ESCAPE_PINION_R = (MOD * ESCAPE_PINION) / 2; // 1.0

const CENTER_POS = { x: 0, z: 0 };
const BARREL_POS = { x: -9.09, z: 5.25 };
const THIRD_POS = { x: 9.22, z: -6.44 };
const FOURTH_POS = { x: 11.07, z: -16.91 };
const ESCAPE_POS = { x: 8.22, z: -27.54 };
const BALANCE_POS = { x: 13.30, z: -31.10 };
const MOON_POS = { x: -3.10, z: 5.83 }; // minute wheel axis (offset 6.6mm, 118deg)

// Balance cock root: outward radial from balance axis (6.0–7.5mm)
const BAL_DIR = new THREE.Vector3(BALANCE_POS.x, 0, BALANCE_POS.z).normalize();
const COCK_ROOT = new THREE.Vector3(BALANCE_POS.x + BAL_DIR.x * 7.0, 0, BALANCE_POS.z + BAL_DIR.z * 7.0);
const COCK_ANGLE = Math.atan2(BALANCE_POS.z - COCK_ROOT.z, BALANCE_POS.x - COCK_ROOT.x);

// Fork pivot (escape + toward balance 2.7mm)
const BAL_FROM_ESC = new THREE.Vector3(BALANCE_POS.x - ESCAPE_POS.x, 0, BALANCE_POS.z - ESCAPE_POS.z).normalize();
const FORK_PIVOT = new THREE.Vector3(ESCAPE_POS.x + BAL_FROM_ESC.x * 2.7, 0, ESCAPE_POS.z + BAL_FROM_ESC.z * 2.7);
const FORK_TO_ESC = Math.atan2(ESCAPE_POS.z - FORK_PIVOT.z, ESCAPE_POS.x - FORK_PIVOT.x);

// ============================================================
//  Shape helpers
// ============================================================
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

// ============================================================
//  Movement build
// ============================================================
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

const R: Record<string, THREE.Object3D> = {};

// ------- main plate -------
const plateShape = new THREE.Shape();
plateShape.absarc(0, 0, 41, 0, Math.PI * 2, false);
const plate = extrudeShape(plateShape, 1.3, matPlate, 0.4);
plate.position.set(0, -0.65, 0);
addPart('main_plate', plate, 0, 0);

// ------- barrel -------
function buildBarrel(): THREE.Group {
  const g = new THREE.Group();
  const gear = new THREE.Mesh(gearGeometry(BARREL_TEETH, MOD, 1.7, 6.1, 0.06), matBrass);
  gear.castShadow = true; gear.receiveShadow = true;
  g.add(gear);
  // spokes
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

// mainspring — flat spiral inside the barrel
function buildSpiral(r0: number, r1: number, coils: number, tube: number, mat: THREE.Material, y: number): THREE.Mesh {
  const N = Math.round(coils * 120);
  const pts: THREE.Vector3[] = [];
  const startAngle = new THREE.Vector3(BAL_DIR.x, 0, BAL_DIR.z).lengthSq() > 0 ? Math.atan2(BAL_DIR.z, BAL_DIR.x) : 0;
  const total = coils * Math.PI * 2;
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    const r = r0 + (r1 - r0) * t;
    const a = startAngle + t * total;
    pts.push(new THREE.Vector3(Math.cos(a) * r, 0, Math.sin(a) * r));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const geo = new THREE.TubeGeometry(curve, Math.round(N * 1.2), tube, 8, false);
  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = true;
  mesh.position.set(0, y, 0);
  return mesh;
}
const mainspring = buildSpiral(2.6, 5.7, 3.3, 0.30, matBrass, 0);
const mainspringGroup = new THREE.Group();
mainspringGroup.add(mainspring);
mainspringGroup.position.set(BARREL_POS.x, 1.35, BARREL_POS.z);
addPart('mainspring', mainspringGroup, 13, 11);

// barrel arbor
const arbor = new THREE.Group();
const mainArbor = cylinder(0.8, 0.95, 4.9, matSteelPolished, 20);
mainArbor.position.set(0, 2.6, 0);
const arborTip = cylinder(0.55, 0.55, 0.7, matSteelPolished, 16);
arborTip.position.set(0, 5.1, 0);
arbor.add(mainArbor, arborTip);
arbor.position.set(BARREL_POS.x, 0.2, BARREL_POS.z);
addPart('arbor', arbor, 13, 6);

// ------- center wheel -------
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
function pitchROf(teeth: number, mod: number): number { return (mod * teeth) / 2; }

const centerWheel = buildSpokedWheel(CENTER_TEETH, MOD, 1.2, 3.0, 5, 2.45, 1.15, matSteel, matSteelPolished);
centerWheel.position.set(CENTER_POS.x, 3.3, CENTER_POS.z);
addPart('center_wheel', centerWheel, 0, 12);

// center pinion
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

// center arbor (through bridge + to hands)
const centerArbor = cylinder(0.75, 0.75, 16.6, matSteelPolished, 18);
centerArbor.position.set(CENTER_POS.x, 8.9, CENTER_POS.z);
addPart('center_arbor', centerArbor, 0, 11);

// ------- third wheel -------
const thirdWheel = buildSpokedWheel(THIRD_TEETH, MOD, 1.3, 2.9, 5, 2.35, 1.05, matSteel, matSteelPolished);
thirdWheel.position.set(THIRD_POS.x, 5.9, THIRD_POS.z);
addPart('third_wheel', thirdWheel, 12, 6);

const thirdPinion = buildPinion(THIRD_PINION, MOD, 1.0, matSteelPolished, 1.4, 0.5);
thirdPinion.position.set(THIRD_POS.x, 3.3, THIRD_POS.z);
addPart('third_pinion', thirdPinion, 12, 6);

// third arbor
const thirdArbor = cylinder(0.6, 0.6, 5.6, matSteelPolished, 14);
thirdArbor.position.set(THIRD_POS.x, 3.0, THIRD_POS.z);
addPart('third_arbor', thirdArbor, 12, 6);

// ------- fourth wheel -------
const fourthWheel = buildSpokedWheel(FOURTH_TEETH, MOD, 1.3, 2.9, 5, 2.45, 1.1, matSteel, matSteelPolished);
fourthWheel.position.set(FOURTH_POS.x, 8.2, FOURTH_POS.z);
addPart('fourth_wheel', fourthWheel, 14, 6);

const fourthPinion = buildPinion(FOURTH_PINION, MOD, 1.0, matSteelPolished, 1.4, 0.5);
fourthPinion.position.set(FOURTH_POS.x, 5.9, FOURTH_POS.z);
addPart('fourth_pinion', fourthPinion, 14, 6);

// fourth arbor + small seconds hand
const fourthArbor = cylinder(0.55, 0.55, 8.3, matSteelPolished, 16);
fourthArbor.position.set(FOURTH_POS.x, 4.6, FOURTH_POS.z);
addPart('fourth_arbor', fourthArbor, 14, 6);

// ------- escape wheel + pinion -------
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

// escape arbor
const escapeArbor = cylinder(0.5, 0.5, 9.0, matSteelPolished, 14);
escapeArbor.position.set(ESCAPE_POS.x, 5.1, ESCAPE_POS.z);
addPart('escape_arbor', escapeArbor, 16, 7);

// ------- balance -------
function buildBalance(): THREE.Group {
  const g = new THREE.Group();
  const rim = new THREE.Mesh(new THREE.TorusGeometry(5.0, 0.45, 14, 64), matGold);
  rim.rotation.x = Math.PI / 2;
  rim.castShadow = true;
  g.add(rim);
  for (let i = 0; i < 3; i++) {
    const holder = new THREE.Group();
    holder.rotation.y = (i * Math.PI * 2) / 3;
    const spoke = new THREE.Mesh(new THREE.BoxGeometry(4.6, 0.7, 0.75), matGold);
    spoke.position.set(2.45, 0, 0);
    spoke.castShadow = true;
    holder.add(spoke);
    // balance screws
    const screwHolder = new THREE.Group();
    screwHolder.rotation.y = (i * Math.PI * 2) / 3 + Math.PI / 6;
    const s = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.85, 10), matSteelPolished);
    s.rotation.z = Math.PI / 2;
    s.position.set(4.95, 0, 0);
    s.castShadow = true;
    screwHolder.add(s);
    holder.add(screwHolder);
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

// ------- hairspring (blued, thin flat spiral) -------
function buildHairspring(): THREE.Group {
  const g = new THREE.Group();
  const coils = 4.5;
  const r0 = 0.55, r1 = 3.3;
  const startA = Math.atan2(BAL_DIR.z, BAL_DIR.x) - coils * Math.PI * 2;
  const N = 380;
  const pts: THREE.Vector3[] = [];
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    const r = r0 + (r1 - r0) * t;
    const a = startA + t * coils * Math.PI * 2;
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

// ------- stud (outer end of the hairspring, held in the cock) -------
const studPos = new THREE.Vector3(BALANCE_POS.x + BAL_DIR.x * 3.3, 0, BALANCE_POS.z + BAL_DIR.z * 3.3);
const stud = new THREE.Group();
const studPin = cylinder(0.27, 0.27, 1.35, matSteelPolished, 12);
studPin.position.set(0, 0.72, 0);
stud.add(studPin);
const studTip = cylinder(0.45, 0.32, 0.3, matSteelPolished, 12);
studTip.position.set(0, 1.42, 0);
stud.add(studTip);
stud.position.set(studPos.x, 11.15, studPos.z);
addPart('stud', stud, 6, 20);

// ------- pallet fork -------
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
  // support pillar (static-looking, rotation symmetric)
  const post = cylinder(0.5, 0.62, FORK_BASE_H, matSteelPolished, 12);
  post.position.set(0, -FORK_BASE_H / 2 - 0.35, 0);
  g.add(post);
  return g;
}
const FORK_BASE_H = 9.1;
const fork = buildPalletFork();
fork.position.set(FORK_PIVOT.x, 9.68, FORK_PIVOT.z);
addPart('pallet_fork', fork, 17, 9);

// ------- balance cock -------
function buildBalanceCock(): THREE.Group {
  const g = new THREE.Group();
  // tapered arm from root to balance axis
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
  // pillar at root
  const pillar = cylinder(1.3, 1.5, 12.0, matBridge, 20);
  pillar.position.set(0, 6.0, 0);
  g.add(pillar);
  const root = cylinder(2.05, 2.3, 1.1, matBridge, 20);
  root.position.set(0, 0.55, 0);
  g.add(root);
  // stud holder hole at balance end (small nub)
  const end = cylinder(1.15, 1.15, 0.5, matBridge, 16);
  end.position.set(6.35, 0.35, 0);
  g.add(end);
  return g;
}
const balanceCock = buildBalanceCock();
balanceCock.position.set(COCK_ROOT.x, 12.05, COCK_ROOT.z);
balanceCock.rotation.y = -FORK_TO_ESC_FIX; // orientation set below
const _cockDirVec = new THREE.Vector2(BALANCE_POS.x - COCK_ROOT.x, BALANCE_POS.z - COCK_ROOT.z);
const _cockAng = Math.atan2(_cockDirVec.y, _cockDirVec.x);
balanceCock.rotation.y = -_cockAng;
addPart('balance_cock', balanceCock, 4, 22);

// ------- barrel bridge (hub over barrel arbor) -------
const barrelBridgeShape = new THREE.Shape();
barrelBridgeShape.absarc(0, 0, 3.95, 0, Math.PI * 2, false);
barrelBridgeShape.holes.push(new THREE.Path().absarc(0, 0, 1.3, 0, Math.PI * 2, true));
const barrelBridge = extrudeShape(barrelBridgeShape, 0.9, matBridge, 0.14);
barrelBridge.position.set(BARREL_POS.x, 4.4, BARREL_POS.z);
addPart('barrel_bridge', barrelBridge, 13, 10);

// ------- center bridge -------
const centerBridgeShape = new THREE.Shape();
centerBridgeShape.absarc(0, 0, 4.25, 0, Math.PI * 2, false);
centerBridgeShape.holes.push(new THREE.Path().absarc(0, 0, 1.35, 0, Math.PI * 2, true));
const centerBridge = extrudeShape(centerBridgeShape, 0.9, matBridge, 0.14);
centerBridge.position.set(CENTER_POS.x, 7.1, CENTER_POS.z);
addPart('center_bridge', centerBridge, 0, 15);

// engraved text decal on the center bridge
const decal = new THREE.Mesh(
  new THREE.PlaneGeometry(9.0, 2.55),
  new THREE.MeshBasicMaterial({ map: engravingTexture, transparent: true, depthWrite: false, toneMapped: false })
);
decal.rotation.x = -Math.PI / 2;
decal.position.set(CENTER_POS.x, 7.58, CENTER_POS.z);
addPart('engraving_decal', decal, 0, 15.3);

// ------- hands -------
function buildHand(len: number, w: number, tail: number, thick: number, mat: THREE.Material, hubR: number): THREE.Group {
  const g = new THREE.Group();
  const s = new THREE.Shape();
  s.moveTo(len, 0);
  s.lineTo(len * 0.7, w);
  s.lineTo(0.3, w);
  s.lineTo(0.3, -w);
  s.lineTo(len * 0.7, -w);
  s.closePath();
  const body = extrudeShape(s, thick, mat, 0.07);
  g.add(body);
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

// ------- hour train (cannon pinion -> minute wheel -> hour wheel, 12:1) -------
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
  // minute wheel pinion (meshing the hour wheel)
  const pinion = new THREE.Mesh(gearGeometry(30, 0.2, 1.0, 0, 0.03), matSteel);
  pinion.castShadow = true;
  pinion.position.set(0, -0.4, 0);
  // pinion sits one level below the disc (hour wheel mesh height)
  pinion.position.y = -0.55;
  g.add(pinion);
  // minute wheel arbor
  const arborM = cylinder(0.5, 0.5, 13.6, matSteelPolished, 12);
  arborM.position.set(0, -6.5, 0);
  g.add(arborM);
  return g;
})();
minuteWheel.position.set(MOON_POS.x, 14.05, MOON_POS.z);
addPart('minute_wheel', minuteWheel, 12, 19);

// ------- crown / stem / ratchet / setting lever / click -------
const crown = new THREE.Group();
const crownBody = cylinder(3.6, 3.6, 3.4, matSteelPolished, 26);
crownBody.rotation.z = Math.PI / 2;
crownBody.position.set(0, 0, 0);
crownBody.rotation.y = Math.PI / 4;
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
crownBody.castShadow = true;
crown.add(crownBody, crownRing1, crownRing2, crownCap);
crown.position.set(46.0, 2.5, 0);
addPart('crown', crown, 16, 0);

const stem = cylinder(1.3, 1.3, 5.0, matSteel, 16);
stem.rotation.z = Math.PI / 2;
stem.position.set(41.8, 2.5, 0);
addPart('stem', stem, 16, 0);

const ratchet = new THREE.Group();
const ratchetGear = new THREE.Mesh(gearGeometry(16, 0.24, 0.85, 0, 0.03), matSteel);
ratchetGear.rotation.x = 0; // built axis-y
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
// spring arc
const springCurve = new THREE.CatmullRomCurve3([
  new THREE.Vector3(2.6, 0, 0), new THREE.Vector3(2.9, 0, 0.35), new THREE.Vector3(3.1, 0, 0.7), new THREE.Vector3(3.3, 0, 1.05),
]);
const clickSpring = new THREE.Mesh(new THREE.TubeGeometry(springCurve, 16, 0.12, 6), matSteelPolished);
clickSpring.castShadow = true;
clickLever.add(clickSpring);
clickLever.position.set(33.3, 1.5, -3.6);
clickLever.rotation.y = 0.42;
addPart('click', clickLever, 9, 5);

// ------- jewels (17) -------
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
addJewel('jewel_9', BALANCE_POS.x, 11.98, BALANCE_POS.z, 10);
addJewel('jewel_10', FORK_PIVOT.x, 10.35, FORK_PIVOT.z, 9);
addJewel('jewel_11', CENTER_POS.x, 14.95, CENTER_POS.z, 10);
addJewel('jewel_12', MOON_POS.x, 0.14, MOON_POS.z, 7);
addJewel('jewel_13', MOON_POS.x, 15.0, MOON_POS.z, 10);
addJewel('jewel_14', CENTER_POS.x, 15.6, CENTER_POS.z, 10);
addJewel('jewel_15', BALANCE_POS.x, 0.14, BALANCE_POS.z, 7);
addJewel('jewel_16', 33.3, 1.75, 3.4, 8);
addJewel('jewel_17', 36.5, 0.14, 0, 8);

// ------- screws -------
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
addScrew('screw_1', BARREL_POS.x + 3.0 * Math.cos(1.75), 4.85, BARREL_POS.z + 3.0 * Math.sin(1.75), 12);
addScrew('screw_2', BARREL_POS.x + 3.0 * Math.cos(3.98), 4.85, BARREL_POS.z + 3.0 * Math.sin(3.98), 12);
addScrew('screw_3', BARREL_POS.x + 3.0 * Math.cos(5.75), 4.85, BARREL_POS.z + 3.0 * Math.sin(5.75), 12);
addScrew('screw_4', 3.55 * Math.cos(0.61), 7.55, 3.55 * Math.sin(0.61), 16);
addScrew('screw_5', 3.55 * Math.cos(3.67), 7.55, 3.55 * Math.sin(3.67), 16);
addScrew('screw_6', COCK_ROOT.x, 12.9, COCK_ROOT.z, 20);
addScrew('screw_7', -31.6, 0.42, 18.25, 5);
addScrew('screw_8', 6.3, 0.42, -35.9, 5);

// ------- ground plane -------
const ground = new THREE.Mesh(new THREE.CircleGeometry(150, 48), new THREE.MeshStandardMaterial({ map: floorTexture, roughness: 1, metalness: 0 }));
ground.rotation.x = -Math.PI / 2;
ground.position.y = -14;
ground.receiveShadow = true;
scene.add(ground);

// ============================================================
//  Simulation
// ============================================================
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
  mainspringGroup.rotation.y = s.barrel;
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

// ============================================================
//  DOM labels
// ============================================================
const labelDefs: { text: string; part: THREE.Object3D; offset: THREE.Vector3 }[] = [
  { text: 'Mainspring Barrel', part: barrel, offset: new THREE.Vector3(0, 6.6, 0) },
  { text: 'Center Wheel', part: centerWheel, offset: new THREE.Vector3(0, 6.2, 0) },
  { text: 'Third Wheel', part: thirdWheel, offset: new THREE.Vector3(0, 3.4, 0) },
  { text: 'Fourth Wheel', part: fourthWheel, offset: new THREE.Vector3(0, 3.2, 0) },
  { text: 'Escape Wheel', part: escapeWheel, offset: new THREE.Vector3(0, 3.4, 0) },
  { text: 'Balance', part: balance, offset: new THREE.Vector3(0, 3.6, 0) },
  { text: 'Hairspring', part: hairspring, offset: new THREE.Vector3(0, 1.5, 0) },
  { text: 'Pallet Fork', part: fork, offset: new THREE.Vector3(0, 2.4, 0) },
  { text: 'Crown', part: crown, offset: new THREE.Vector3(0, 3.6, 0) },
  { text: 'Minute Wheel', part: minuteWheel, offset: new THREE.Vector3(0, 2.2, 0) },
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
    if (tmpV.z > 1) { l.el.style.display = 'none'; continue; }
    const x = (tmpV.x * 0.5 + 0.5) * window.innerWidth;
    const y = (-tmpV.y * 0.5 + 0.5) * window.innerHeight;
    l.el.style.display = 'block';
    l.el.style.left = `${x}px`;
    l.el.style.top = `${y}px`;
  }
}

// ============================================================
//  UI
// ============================================================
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
btnExplode.addEventListener('click', () => watch.toggleExplode());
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

// ============================================================
//  Render loop (post-processing: shallow DOF)
// ============================================================
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bokehPass = new BokehPass(scene, camera, { focus: 98, aperture: 0.00022, maxblur: 0.0075 });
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

// ---------- balance cock orientation fix ----------
// (rotation.y set above; helper keeps it deterministic)
const FORK_TO_ESC_FIX = 0;
void 0;
```

Wait — I have a bug: I used `FORK_TO_ESC_FIX` before declaring it (const in TDZ) in `balanceCock.rotation.y = -FORK_TO_ESC_FIX;`. Let me fix that in the final answer — remove that bogus line. Also `decorator` of `balanceCock.rotation.y` uses `_cockAng` correctly computed below. Let me clean up all of the issues:

1. `balanceCock.rotation.y = -FORK_TO_ESC_FIX;` — bogus line → remove.
2. `FORK_TO_ESC` used in applyAngles via `-FORK_TO_ESC + s.pallet` — that's fine since FORK_TO_ESC is declared at module scope before use in applyAngles (function called later). But wait — I wrote `-FORK_TO_ESC` — fork local +x should point from pivot toward escape axis; FORK_TO_ESC = atan2(E - P) — points in the direction (dx, dz). rotation.y = -FORK_TO_ESC?? Let me recompute: with rotation.y = θ, local +x maps to world (cosθ, 0, -sinθ). We want world direction (cosα, 0, sinα) where α = FORK_TO_ESC. Need cosθ = cosα and -sinθ = sinα → sinθ = -sinα → θ = -α ✓. So rotation.y = -FORK_TO_ESC ✓. Then oscillation adds pallet ✓.
3. For the balance cock: local arm +x should point from root toward balance axis: direction root→balance = (BALANCE - COCK_ROOT). _cockDirVec should be (BALANCE - COCK_ROOT); angle = atan2(dz, dx) = atan2(BALANCE.z - ROOT.z, BALANCE.x - ROOT.x) ✓ my _cockDirVec has y used for z ✓ ok. rotation.y = -_cockAng ✓. Same for cock construction: shape arm along +x from root at 0 to balance at 6.95 ✓ good.

Note: the fork helper `buildPalletFork` references `FORK_BASE_H` before its `const` declaration in module scope but after function declaration — it's only called after declaration (function invocation happens at `const fork = buildPalletFork()` which comes after FORK_BASE_H... wait no — I defined `const FORK_BASE_H = 9.1;` AFTER `function buildPalletFork()` definition but BEFORE `const fork = buildPalletFork();`? Let me check my draft... In my draft:
```
function buildPalletFork(): ... post.position.set(0, -FORK_BASE_H / 2 - 0.35, 0); ...
const FORK_BASE_H = 9.1;
const fork = buildPalletFork();
```
Function declarations are hoisted, but FORK_BASE_H const is NOT (TDZ) — however buildPalletFork is only CALLED at `const fork = buildPalletFork()` — which happens AFTER `const FORK_BASE_H = 9.1;`. TDZ is only violated if the function body executes before the const declaration. It executes at the const fork line → FORK_BASE_H already initialized ✓ OK but I should move FORK_BASE_H declaration before the function for cleanliness.

4. In `buildBalance()` I use `holder.add(screwHolder)` — screwHolder rotated by angle + π/6 — screws placed at 4.95 radius — but the screwHolder rotation for each spoke holder group... the screw holder rotation includes the spoke rotation (i) inside holder... wait I structured: spoke holder.rotation.y = i*120°; inside it I added screwHolder with rotation.y = spokeAngle + π/6 — that's DOUBLE rotating the screw holder (holder already has rotation i*120°, then screwHolder has angle i*120°+π/6 → total 2i*120°+π/6 — wrong but only affects screw placement angle — visually fine (4 screws distributed at weird angles — actually only 3 spokes each carrying 1 screw → 3 screws at 2i*120+30 → i=0: 30°, i=1: 270°?? (2*120+30 = 270), i=2: 2*240+30=510° = 150° — screws at 30, 270, 150 — equally spaced-ish ✓ fine.)

Better: move screwHolder to g directly (not inside holder). Let me restructure: in the spoke loop, add only spoke to holder; then separately add 4 balance screws at angles 30/150/270/330 as their own groups. Cleaner.

5. In `buildSpiral`, startAngle uses BAL_DIR — that's the stud direction; for the MAINSPRING I don't want stud-direction alignment... mainspring direction — actually for mainspring any start is fine. But using BAL_DIR there is misleading; harmless. Let me make the spiral function accept an optional startAngle parameter, default 0.

6. `ratchet` rotation: the gear built with axis +y; setting `ratchet.rotation.z = Math.PI/2` maps axis to -x — but wait, that rotates the ENTIRE group including the ratchetHub cylinder (built axis y) — rotation.z applies to children ✓. BUT the ease: I set `ratchet.add(ratchetGear, ratchetHub)` then `ratchet.rotation.z = π/2` — group rotation ✓.

However — the ratchet part explode dir: radialOf(36.5, 0) = (1,0,0) → dir = (12, 8, 0) ✓ good.

But hold on — the ratchet group rotation.z = π/2 also means the group's local position... fine.

7. The crown `crownBody.rotation.x/y/z` — I wrote `crownBody.rotation.z = Math.PI/2` and then `crownBody.rotation.y = Math.PI/4` — fine (cylinder axis → x; then rotated a bit for knurl feel ✓).

8. Missing parts — I have: mainspring_barrel ✓, mainspring ✓, arbor ✓, center_wheel ✓, center_pinion ✓, center_arbor (extra fine name "center_arbor") ✓, third_wheel ✓, third_pinion ✓, third_arbor ✓, fourth_wheel ✓, fourth_pinion ✓, fourth_arbor ✓, escape_wheel ✓, escape_pinion ✓, escape_arbor ✓, balance_wheel ✓, hairspring ✓, stud ✓, pallet_fork ✓, balance_cock ✓, barrel_bridge ✓, center_bridge ✓, engraving_decal ✓, hands(3) ✓, cannon_pinion ✓, hour_wheel ✓, minute_wheel ✓, crown ✓, stem ✓, ratchet_wheel ✓, setting_lever ✓, click ✓, main_plate ✓, jewels 1-17 ✓, screws 1-8 ✓. Total count: 4 + 1+1+1 +1+1+1 +1+1+1 +1+1+1 +1+1+1 +1+1 +2 bridges +1 decal +3 hands +3 hour train +4 crown/stem/ratchet/lever/click (5) +plate +17 +8 = let's count: 1 mainspring_barrel, 2 mainspring, 3 arbor, 4 center_wheel, 5 center_pinion, 6 center_arbor, 7 third_wheel, 8 third_pinion, 9 third_arbor, 10 fourth_wheel, 11 fourth_pinion, 12 fourth_arbor, 13 escape_wheel, 14 escape_pinion, 15 escape_arbor, 16 balance_wheel, 17 hairspring, 18 stud, 19 pallet_fork, 20 balance_cock, 21 barrel_bridge, 22 center_bridge, 23 engraving_decal, 24 minute_hand, 25 hour_hand, 26 seconds_hand, 27 cannon_pinion, 28 hour_wheel, 29 minute_wheel, 30 crown, 31 stem, 32 ratchet_wheel, 33 setting_lever, 34 click, 35 main_plate, 36..52 jewels, 53..60 screws. 60 parts ✓ ≥40 ✓.

Missing in spec list: "the bridges" ✓ (barrel, center, cock) ✓, "screws" ✓, "main plate" ✓, "crown" ✓, "stem" ✓, "setting_lever" ✓, "click" ✓, "ratchet_wheel" ✓, "cannon_pinion" ✓, "hour_wheel" ✓, "minute_wheel" ✓, "mainspring_barrel" ✓, "mainspring" ✓, "arbor" ✓, "center_wheel" ✓, "third_wheel" ✓, "fourth_wheel" ✓, "escape_wheel" ✓ + pinions ✓, "pallet_fork" ✓, "balance_wheel" ✓, "hairspring" ✓, "balance_cock" ✓, "stud" ✓, "jewel_1..17" ✓. 

Missing: "their pinions" ✓ all pinions present (center, third, fourth, escape, cannon, minute? no — minute wheel pinion is built INTO minute wheel group). Hmm — the minute wheel's pinion is inside the minute_wheel group (not a separate named part). That's fine — spec says "their pinions" for the WHEELS (center, third, fourth, escape wheel). ✓.

9. `addPart` for parts ALREADY positioned — set before addPart ✓ I do that.

10. In `buildBalanceCock` — arm uses `matBridge` and barrel_bridge... fine. Note: the balance cock pillar cylinder at local (0, 6.0, 0): height 12.0 spans y ∈ [0, 12] relative to cock group (positioned at y=12.05) → world y ∈ [12.05, 24.05]. WRONG — pillar should span from plate (y=0) UNDER the cock! Let me fix: the cock group is positioned at (COCK_ROOT, 12.05, COCK_ROOT.z); pillar should go from y=0 (plate) up to the cock — i.e., LOCAL y from -12.05 to 0. So pillar center at local y = -6.0, height 12.0 ✓. And the arm at local y = 0.45 ✓ (in the same plane as the cock ✓). And root cylinder at local y = 0.55 ✓ (around the root at cock level ✓). End nub at (6.35, 0.35, 0) ✓.

But — the screw at root (screw_6 at y=12.9) — cock group at 12.05; screw position (COCK_ROOT.x, 12.9, COCK_ROOT.z) absolute ✓ separate part ✓.

Pillar r=1.3 at root — plate at y=0 ✓ pillar spans 0 → 12.05 ✓.

Pillar at root — does it clip the plate screws? Pillar at (15.95, -37.45) near screw_8 at (6.3, -35.9) — distance 9.7 ✓ fine.

11. Balance cock pillar must not clip the balance rim: pillar r≈1.3-1.5 + cock arm... pillar is at root; rim at 7.0 away; rim r=5.0 (0.45 tube → max 5.45): 1.3 + 5.45 = 6.75 < 7.0 ✓ actually — wait the pillar bottom at plate might overlap balance rim? Rim at y 9.75-10.65 — pillar passes through plate region at y 0..12 — rim is at y 9.75+ — pillar top at 12.05: rim at 9.75-10.65 radius 5.0 — pillar r=1.3 at 7.0 distance: closest point on rim circle to pillar axis: 7.0 - 5.0 (rim circle radius) + 0.45 (tube) = 2.45 — pillar edge at 1.3 — clear ✓✓.

12. The hairspring tube at y=11.35 — the balance rim top at 10.65 ✓ below it ✓.

13. Hairspring should be INSIDE the balance cock's bulb — bulb end at 6.95 → balance axis at 6.95 from root?? wait — cock arm from root (0,0) to balance axis at 6.95 (LOCAL coords, arm +x from 0 to 6.95): root at COCK_ROOT, balance axis at distance... COCK_ROOT was computed as balance + BAL_DIR*7.0 → distance from root to balance = 7.0 ✓ arm length 6.95 ✓ the end nub at (6.35, 0.35, 0)... hmm — the bulb END should be at the balance axis (6.95) — set the nub at (6.75, 0.35, 0). The stud at balance pos + BAL_DIR*3.3 — that's 3.3mm AWAY from balance axis (toward the cock root). Cock arm passes over the stud at local x = 7.0 - 3.3 = 3.7 (along arm from root) — stud rises (world y 11.15→12.5) — the cock arm at world y 11.95-12.85... stud top 12.5 > arm bottom 11.95?? stud tip at 11.15+1.42+0.15 = 12.72 > 11.95 — stud PIERCES the cock ✗!! Fix: shorten stud: stud pin height 1.1, tip at 11.15+1.1 = 12.25 (below cock bottom 11.95?) 12.25 > 11.95 ✗ still pierces. Lower stud plane: stud from y=11.0 to 11.85: pin 0.7 tall at (0, 0.35, 0), tip at (0, 0.85, 0): total top 11.85 < 11.95 ✓ clear. Adjust stud geometry: pin h=0.65 at y=0.33; tip h=0.25 at y=0.72.

Actually — the cock arm should have a HOLE at the stud/hole where the spring anchors: real balance cocks have a small notch/slot. Stylized: leave stud below the cock; visually the spring "points at" under the cock — plausible enough (simplified shape allowed).

Also the stud position: 3.3 from balance axis toward root vs hairspring outer coil radius 3.3 at stud direction (BAL_DIR) — the stud direction = BAL_DIR (outward, toward root) ✓ matches spring start angle (startAngle = atan2(BAL_DIR...) - 4.5*2π — outer end direction = startAngle + 4.5*2π = BAL_DIR direction ✓✓.

14. `buildHairspring` — start angle: spiral should be FIXED (not rotating). Group at balance axis; geometry local; spiral angular offset doesn't matter visually except outer end at stud. ✓ as computed.

15. `buildSpiral` for mainspring — spiral centered at barrel ✓ any orientation ✓.

16. In `buildPalletFork` — the local arm and prong positions: prongs at local (2.6, 0, ∓0.62) — wait arm rotation.y = s*0.36; arm box along +x; prong along the arm at the tip pointing back toward the escape wheel: the fork local +x points TOWARD escape axis ✓ so prongs at tips point back along -x ✓ (box rotated s*0.5 — slightly splayed ✓ fine).

Fork pin shaft r=0.32 extends from y -0.35?? The fork group at (pivot, 9.68, z): hub at local y 0 (world 9.68); pin local y 0.9 (world 10.58, height 2.2: world 9.48-11.68) — rises above the wheel ✓ OK-ish; pin top 11.68 — above the fork, below the cock ✓ fine.

Support post: cylinder(0.5, 0.62, FORK_BASE_H) at local y = -FORK_BASE_H/2 - 0.35: height 9.1: world y ∈ [9.33 - 9.1 - 0.35 = 0.2 ... wait: local post center at (0, -4.9, 0) with height 9.1 → local y ∈ [-9.45, -0.35] → world y ∈ [0.23, 9.33] ✓ good (post rises from plate to fork ✓).

17. `applyAngles` — hairspring scale: group contains spiral + collet. Scaling scales xz ✓ y untouched ✓.

18. Balance arbor pin: inside buildBalance, cylinder r=0.38 h=9.9 at local y=-4.9 → world y ∈ [10.2-9.85, 10.2-0.05] = [0.35, 10.15] ✓ good (rises from plate to balance ✓).

19. `minuseHand` length 17.5 vs center bridge radius 4.25 — the hand rotates at y=17.05 above everything ✓.

20. `secondsHand` at y=9.0 at fourth axis — fourth wheel gear top 8.85 ✓ hand just above ✓. But wait — the fork pin shaft (escape arbor? no, this is fourth arbor separate) ✓.

21. Hmm — `secondsHand` rotates about fourth axis: rotation.y = s.second ✓.

22. `cannon` — buildPinion(6, 0.2, ...) — 6 leaves at module 0.2: radius 0.6 ✓.

23. `hourWheel` — gear 36t m=0.2 r=3.6: built hole 1.9: rim from 1.9-3.6 ✓; spokes: box length 2.1 centered at x=2.5 — hmm spoke boxes from x=1.45 to 3.55 — inside rim ✓ but overlaps spokes... eh fine.

Wait — hourWheel mesh uses `gearGeometry(36, 0.2, 1.0, 1.9, 0.03)` — hole 1.9 ✓.

24. `minuteWheel` — disc gear 60t m=0.2 r=6.0, hole 2.35, th 1.1 at local y=0 (group at 14.05): disc world y ∈ [13.5, 14.6] ✓ (cannon pinion at y=14.4, th 1.0: 13.9-14.9 ✓ same height band ✓ meshing ✓ — cannon pinion at center axis (origin) r=0.6; minute disc at MOON_POS offset 6.6: distance 6.6 = 0.6+6.0 ✓✓.

Minute wheel pinion: inside minuteWheel group — the GROUP ROTATES (rotation.y = s.minuteWheel) — but the hour wheel meshing needs the minute wheel's PINION at hour-wheel height (12.9?? I put hour wheel at 13.4 (13.9-12.9?? hmm: hour wheel extrusion th 1.0 centered at 13.4 → 12.9-13.9) — wait hourWheel group at (0, 13.4, 0), gear local y=0, th 1.0: world 12.9-13.9 ✓. Minute wheel pinion should mesh at same height: minute pinion local y = -0.55 (group at 14.05) → world 13.5, th... I created `pinion` with `gearGeometry(30, 0.2, 1.0, 0, 0.03)` then `pinion.position.y = -0.55` → world y ∈ [12.95, 13.95] ✓ meshing with hour wheel (12.9-13.9) ✓✓ distance: MOON_POS offset 6.6 = hour 3.6 + pinion 3.0 ✓✓✓.

The pinion is INSIDE the minuteWheel group (rotating together) ✓ its mesh rotates at s.minuteWheel — but wait: the pinion mesh is a child of minuteWheel group; rotating the group rotates both disc and pinion ✓ correct (same arbor) ✓.

But the pinion needs its own teeth alignment... visually fine.

Note: the minuteWheel group ALSO has the arborM (cylinder r=0.5 from local -12.7 to 0.9 → world y ∈ [1.35, 14.95]) ✓ long pin shaft ✓.

25. Balance cock orientation fix: `balanceCock.rotation.y = -_cockAng` — where _cockAng = atan2(BALANCE.z - COCK_ROOT.z, BALANCE.x - COCK_ROOT.x). BALANCE=(13.3,-31.1); COCK_ROOT = 13.3+BAL_DIR*7 = (13.3+0.392*7, -31.1-0.922*7) = (15.95, -37.45). Direction root→balance = (-2.65, 6.35) — atan2(6.35, -2.65) ≈ 1.97 rad ✓ rotation.y = -1.97 ✓.

Cock arm from local 0 to 6.95 along local +x — maps to direction root→balance ✓ bulb at balance axis ✓.

26. The decal: plane horizontal, positioned at center bridge top (7.58): plane size 9.0×2.55 — slightly larger than center bridge (4.25 radius = 8.5 diameter) — plane 9.0 wide vs bridge 8.5 — bleeds over the edge slightly — reduce plane to 8.0×2.3. Let me set 7.9×2.2 and font sizes adjusted.

Also decal plane must be WIDE enough vs text: text canvas 1024x768? I used square canvasTexture(1024) but text placed at y 200/380/500 — canvas is 1024x1024, text centered at x=512 ✓ canvas heights: y=200 (title), 380 (jewels), 500 (swiss made) ✓ fits.

But wait — `canvasTexture(1024, draw)` — draw uses `size`=1024 → font sizes 128/62/46 — copied ✓. Plane 7.9×7.9?? No — PlaneGeometry(7.9, 2.2) with a 1024x1024 texture — text would be squished into center band (plane aspect 7.9:2.2 = 3.6:1; texture 1:1 → distortion!!). Fix: make canvas 1024x288 (non-square) — my canvasTexture helper is square-only. Let me make a dedicated decal canvas 1024x288. Adjust helper? I'll write a custom function for the decal texture.

Let me restructure: `function textTexture(w, h, draw)` generic for the decal.

27. `extrudeShape` for the decal? No — decal uses PlaneGeometry ✓.

28. The gear shape extrusion: for `holeR > 0.01` — spokes boxes might clip the rim... fine.

29. For the barrel spokes: spokes at local (4.05, 0, 0) with holder rotation (i*π/2 + 0.3): box length 4.0 centered at 4.05 → spans 2.05-6.05 ✓ over the spring/hub ✓. But the barrel gear ring has hole 6.1 → spokes radius from hub (2.0) to 6.05 ✓ good.

Spoke boxes height 0.85 vs barrel th 1.7 — inside ✓.

30. Center wheel: spoke boxes length = pitchR - holeR - 0.6 = 10.0-3.0-0.6 = 6.4, centered at (holeR+pitchR)/2 - 0.1 = 5.7 → spans 2.5-8.9 ✓ (hole 3.0: spokes start 2.5 — overlaps hub r 2.45 ✓ visually connected ✓).

31. Ground: CircleGeometry(150) with map radial gradient — CircleGeometry UVs are 0..1 centered ✓.

32. Screws on center bridge at radius 3.55, bridge radius 4.25 — heads at 3.55 ✓ inside ✓.

Screw y positions: barrel bridge top 4.4+0.45=4.85 ✓ (screw base y=4.85 ✓ given). Center bridge top 7.1+0.45=7.55 ✓ (given).

33. Jewel on center bridge top (jewel_3 at 7.58) ✓ (center bridge top at 7.55 — jewel base sits at 7.58 ✓).

34. The `engraving_decal` — plane at 7.58 exactly at jewel_3 position?? jewel_3 at (0, 7.58, 0) — center of the bridge — decal text centered at (0, 7.58, 0) — OVERLAP: the engraved text would be hidden under the jewel hub! The decal plane is at 7.58, the jewel chaton spans 7.58-7.88 at center — the decal area is mostly visible except center ✓; but the text title "UNITAS 6497-1" centered at center — partially covered by the jewel — meh. Move decal text toward the rim: put the decal plane offset? Rotate decal -90° — decal at center with jewel on top — acceptable? I'd rather offset decal plane to one side: shift decal +z 2.2 — plane 7.9×2.2 centered at (0, 7.58, 1.2)? It would still cover the jewel region (plane half-width 3.95 > 1.2+1.0) — the jewel pokes through the decal plane?? Jewel at (0, 7.58..) — decal plane at y=7.58 exactly at jewel base — z-fight-ish with chaton side? The chaton is a cylinder at the center — the decal plane is UNDER the jewel (centered plane) — the decal plane (transparent + depthWrite false) will render text under the jewel — the jewel covers the middle of the text. Bad UX but not breaking. Better: place the decal with the text around the jewel? Make the decal text arc? Too much. Alternative: decal plane offset to (0, 7.58, 0) but with the jewel REMOVED from center? The jewel_3 represents the center-top pivot — real watches have the jewel AT the center. Solution: split the engraving into three arcs around the center? Simpler: put the text on the BRIDGE's underside?? Not visible.

Alternative: put engraved text on the BARREL bridge (which has NO arbor hole? no — it has a center hole and the arbor — the text can be placed in an annular region of the barrel bridge offset from center): place decal on the barrel bridge top at offset position (e.g., local (0, 4.9, +3.4) toward the watch center side) — text readable ✓ no conflict with arbor (r<1.3 hole) ✓ (plane 7.9?? too wide — barrel bridge radius 3.95 — text plane max ~6 wide — use 5.6×1.6). Or simply put the decal on the center bridge spanning an offset: plane 6.2×1.9 at (0, 7.58, -2.6) (toward -z, clear of center hub). Bridge radius 4.25; plane centered z=-2.3, half-width 3.1... plane spans z ∈ [-3.35, -1.25], x ∈ [-3.1, 3.1] — corners at (±3.1, -3.35) → radius sqrt(9.61+11.22)=4.56 > 4.25 — slight overhang at corners (invisible-ish as it's the plane over the rim boundary... actually visible overhang — ugly).

Cleanest: engrave the text on the plate instead!? Spec says "an engraved text on the bridge". Hmm.

OK — alternative: NO center jewel hole; jewel_3 sitting on the center bridge top CENTER but text placed in the annulus: put the text at the bottom edge of the center bridge: decal plane 5.4×1.45 at (0, 7.58, 2.55) — corners (±2.7, 2.55±0.72) — radius of (2.7, 1.83) = 3.26 < 4.25 ✓; for (2.7, 3.27) = sqrt(7.29+10.69) = 4.24 < 4.25 ✓ JUST inside! Plane 5.4 wide... half=2.7 ✓, height 1.45 (z from 1.83 to 3.28) ✓ fits within radius 4.25 ✓ (4.24 < 4.25 ✓). Text canvas 1024x256 with single line "UNITAS 6497 17 JEWELS SWISS MADE" — at font ~84px single line + small second line? Plane aspect 5.4:1.45 = 3.7:1; canvas 1024x276 ≈ 3.7 ✓ good.

Hmm wait — but screw_4 at (2.91, 2.04) and screw_5 at (-2.91, -2.04) — decal at z ∈ [1.83, 3.28] — screw_4 at (2.91, 2.04) is INSIDE the decal region ✗!! Move screw_4 angle to 0.61: (3.55cos0.61, 3.55sin0.61) = (2.9, 2.04) — inside. Move the screws to diametrically opposite angles avoiding decal: screw_4 angle 2.4 rad: (3.55cos2.4, 3.55sin2.4) = (-2.62, 2.38)? inside decal zone too (z 2.38, x -2.62 — within plane x∈[-2.7,2.7], z∈[1.83,3.28] — yes inside!). Choose decal at z ∈ [-3.3,-1.7] (negative-z side) and screws at +z: screw_4 at (2.9, 2.04) ✓ (z outside [-3.3,-1.7] ✓); screw_5 at angle π+0.61: (-2.9, -2.04) — INSIDE decal zone ✗. Use diametric screws at angle 0.5 (x=3.12, z=1.70) and 0.5+π: (-3.12, -1.70) — second inside decal zone z=-1.7 (borderline 2<|1.7|? decal zone z ∈ [-3.3,-1.7]: -1.70 borderline ✗). Screw angles 0.75 and 0.75+π: (2.72, 2.37), (-2.72, -2.37) — second inside ✗ again.

Better: put the decal text CENTERED but ROUTE AROUND the jewel: can't.

ALTERNATIVE: place the engraving on the barrel bridge (clean, no jewels at its top, but has 3 screws + arbor hole at center) — put text on barrel bridge offset from its center toward the center-wheel direction (away from arbor, but the bridge only radius 3.95 — plane 3.4×1.0 at local (0, 4.92, -2.5) toward... screws at angles 1.75/3.98/5.75 rad: (3.0cos1.75, 3.0sin1.75) = (-0.54, 2.96); (-2.79, 1.0); (2.87, -1.0). Local decal zone? barrel bridge radius 3.95. Decal plane 3.4×1.0 at local (0, 4.93, -2.3): spans x∈[-1.7,1.7], z∈[-2.8,-1.8]: screws at local (0.54?...) — screw at local angle 5.75: (2.87, -1.0) — z=-1.0 outside ✓; screw at 1.75: (-0.54, 2.96) ✓; screw at 3.98: (-2.79, 1.0) ✓; arbor hole center r 1.3 — decal z ≤ -1.8 clear ✓. Text at 3.4mm wide with 84px font — legible ✓ (plane aspect 3.4:1.0 = 3.4; canvas 1024x301).

Hmm — actually simpler: keep the text on the CENTER bridge but placed AT THE FAR EDGE (z = -2.6) with NO jewels on the center bridge (move jewel_3 OFF the center bridge?? — jewel_3 was the center bridge pivot jewel... I could relocate jewel_3 to the arbor above the bridge instead — but the jewel at the pivot is nice. Alternatively place the center bridge jewel at y=7.58 center and put the decal text at the edge z=2.6 with screws on -z side: screws at angle 2.4 (x=-2.6, z=+2.4)?? ugh.

DECISION — DECISION: put engraved text on the BARREL bridge (clean geometry). jewel_3 stays on center bridge (center) ✓ no conflict (no decal on center bridge). Text plane 3.6×1.05 at barrel bridge top: world position (BARREL_POS.x + 0, 4.9, BARREL_POS.z - 2.15) — wait which direction? "toward the movement center" — barrel axis at (-9.09, 5.25); movement center (0,0) is direction (9.09, -5.25)/10.5 = (0.866, -0.5) — toward center = +x and -z. The decal zone on the bridge should face the movement center: place decal at local offset (0.866*2.4, -0.5*2.4) = (2.08, -1.2) — but screws at local angles 1.75°(z+), etc.:

screw positions (radius 3.0): angle 1.75: (-0.54, 2.96); angle 3.98: (-2.79, 1.00); angle 5.75: (2.87, -1.00). Decal zone (local): plane 3.5×1.0 at (2.0, 4.92, -1.25): spans x ∈ [0.25, 3.75], z ∈ [-1.75, -0.75]. Screws: (2.87, -1.00) — INSIDE decal zone ✗!!! Move that screw to angle 5.2: (2.05, -2.14)? z=-2.14 outside ✓ barely. Screw angles: 1.75, 3.98, 5.2? Let me redo clean angles: screws at 1.9, 3.9, 5.35 (rad): positions: (3.0cos1.9, 3.0sin1.9) = (-0.97, 2.83); (3.0cos3.9, 3.0sin3.9) = (-2.58, -1.40); (3.0cos5.35, 3.0sin5.35) = (2.10, -2.12). Decal zone needs to avoid: arbor hole (r 1.3), screws at (-0.97,2.83), (-2.58,-1.40), (2.10,-2.12). Put decal at local (0.7, 4.92, -2.45): plane 3.3×0.95: spans x∈[-0.95, 2.35], z∈[-2.93,-1.98]. Screws: (2.10,-2.12) — INSIDE ✗. Take decal at local (-1.4, 4.92, -2.5): spans x∈[-3.05, 0.25], z∈[-2.98,-2.02]. Screw (-2.58,-1.40): z=-1.40 outside ✓; screw (2.10,-2.12): x=2.10 outside ✓; screw (-0.97, 2.83): outside ✓; arbor hole r1.3 at origin: decal z ≤ -1.98 clear ✓. Decal corners: (-3.05, -2.98) → radius = sqrt(9.3+8.88)=4.27 > 3.95 ✗ overhang!! Plane 3.0×0.85 at local (-1.2, 4.92, -2.3): spans x∈[-2.7, 0.3], z∈[-2.73,-1.88]: corner radius sqrt(7.29+7.45)=3.84 < 3.95 ✓✓.

And rotate the decal? Align decal with movement center direction — rotate decal by angle of (center-from-barrel) = atan2(-0.5, 0.866) = -0.52 rad — rotate decal plane by rotation.y? — decal is horizontal plane rotated -π/2 about x; rotating in plane — add rotation.z? Simplest: don't rotate; text axis-aligned — fine (engravings on bridges align with bridge features — whatever).

Hmm — 3.0mm wide text: is "UNITAS 6497-1" legible at 3mm width? ~65% glyph size — too tiny really. The text is mainly for the macro look — ok, make text plane bigger — overhanging slightly beyond bridge edge is BAD...

New idea — forget the barrel bridge text: put the text decal on the PLATE near the edge? Spec wants bridge engraving. Alternatively, ENLARGE the center bridge to radius 4.25 and put the text AROUND the center jewel as a curved arc?? Too complex.

Simplest robust: make the CENTER bridge BIGGER (radius 6.2) and put text in the lower annulus. Does the center bridge overlap the barrel bridge? Barrel bridge radius 3.95 at distance 10.5 from origin — 3.95+6.2 = 10.15 < 10.5 ✓ JUST clear!! (barely — visual gap 0.35mm ✓). Center bridge radius 6.2 at y 7.1 vs third gear footprint (r 9.375 at distance 11.25): footprint overlap = 6.2+9.375 = 15.6 > 11.25 ✗✗ (third gear y 5.25-6.55; center bridge y 6.65-7.55 ✓ vertical separation — gap 0.1mm ✓ NO CLIP (bridge is ABOVE third gear) ✓✓). Center bridge y=7.1 (6.65-7.55): third gear top 6.55 ✓ gap 0.1 ✓.

Now with radius 6.2: jewel_3 at center top (center hole 1.35); scrolls text on bottom annulus: decal plane 3.8×1.05 at local (0, 7.58, -3.55): spans x ∈ [-1.9, 1.9], z ∈ [-4.08, -3.03]: corner radius sqrt(3.61+16.65) = 4.5 < 6.2 ✓✓. Screws: radius 5.0 — screw_4 at angle 0.68: (3.8, 3.19)? position (5.0cos0.68, 5.0sin0.68) = (3.87, 3.15); screw_5 at 0.68+π: (-3.87, -3.15) — INSIDE decal zone (x -3.87 outside ✓ [-1.9,1.9] ✓ not inside!!) ✓✓. Screws at (3.87, 3.15) & (-3.87, -3.15) ✓ outside decal ✓✓✓. 

Decal at (0, 7.58, -3.55): the text extends z to -4.08... on the bridge bottom annulus ✓ nice "UNITAS 6497-1 17JEWELS SWISS MADE" — two lines on 3.8×1.05 plane — tiny but crisp-ish. Make plane 5.6×1.35 at (0, 7.58, -3.9): spans z ∈ [-4.58, -3.23], x ∈ [-2.8, 2.8]: corner radius sqrt(7.84+20.98)=5.36 < 6.2 ✓✓.

Font sizes: canvas 1024x280: line1 "UNITAS 6497-1" at font 96px; line2 "17 JEWELS · SWISS MADE" font 56px ✓.

35. screw_6 at cock root — on the cock top surface (cock arm top world y = 12.05 + 0.45 + 0.85?? — arm at local y 0.45 (th 0.85: 0.03-0.88 + bevel) → top ~12.05+0.88 = 12.93 → screw at 12.93 ✓ set y=12.9 ✓.

36. Jewel positions sanity check: jewel_6 at fourth axis y 8.92 (above fourth gear 8.85) ✓; escape wheel at 9.7; fork at 9.68 (pivot, not at escape axis) ✓ no overlap.

37. jewel_8 at escape axis y=8.82: below escape wheel (9.42) above escape pinion (8.2±0.5) ✓ clear ✓.

38. Jewel 10 at fork pivot (10.35): above fork (9.68+0.55=9.93 top) below hairspring 11.35 ✓ clear ✓.

39. jewel_16 at setting lever pivot (33.3, 1.75, 3.4) ✓ (lever at y 1.5 (thickness 0.5: 1.25-1.75) — jewel at 1.75 + chaton 0.3 → 2.05... ✓ ok.

40. Screws at plate (screw_7 at (-31.6, 0.42, 18.25), screw_8 at (6.3, 0.42, -35.9)) — pillar at cock root (15.95,-37.45): screw_8 at (6.3,-35.9) — distance to pillar = sqrt(9.65² + 1.55²) = 9.77 ✓ clear.

41. Setting lever at (33.3, 1.5, 3.4) — near ratchet at (36.5, 2.5, 0) — distance = sqrt(3.2² + 3.4²) = 4.66 — not meshing visually... the spec just wants parts present (ratchet/lever/click EXIST) — it's a simplified model ✓ fine. Actually — ratchet disc at (36.5, 2.5, 0) with teeth radius ~2.3 — lever at 33.3,3.4 — gap ✓ visually okay (they look adjacent).

42. The stem — cylinder along x from x=39.3 to 44.3 ✓ (5.0 length at x=41.8).

43. Which parts explode and where — the plate at dir (0,0,0): stays ✓.

44. For the crown, stem — base x = 46 and 41.8 — explode dir radial (1,0,0)*16 ✓ fine (also up 0).

45. `applyExplode` for hands — up 24-27 ✓ — hands rise above everything ✓.

46. Balance cock explode — dir radial*4 + up 22 ✓.

Now — final code revision to resolve everything above. Screw/Jewel z-fighting: jewel 4 at 0.14 with plate top at 0.0 — jewel base at 0.14 ✓ chaton bottom at 0.14 ✓ sits on plate ✓.

One more: main spring at barrel y=1.35 (spiral local y=0, tube 0.30) — inside barrel gear (1.0-1.8) ✓.

Barrel gear hole 6.1 — spring outer coil 5.7 < 6.1 ✓ visible through hole ✓.

Barrel spokes (box length 4.0, at x span 2.05-6.05) block spring view — spokes only 4, spring visible between ✓.

Screw heads above bridges — their explode up 12-20 ✓ spread.

Now write final code. Also handle `void 0` — remove.

One more important detail — `applyAngles` when labels... labels refresh each frame ✓. Explode updates each frame ✓.

Also — pallet fork rotation: `fork.rotation.y = -FORK_TO_ESC + s.pallet` ✓.

Escape wheel rotation — s.escape — NEGATIVE: -k*2π/30 — fine.

Hairspring plane: group at (BALANCE_POS.x, 11.35, BALANCE_POS.z); spiral local y=0 ✓.

Let me also double check balance arbor (inside buildBalance at local y=-4.9): group at (Bv, 10.2): arbor spans world 0.35-10.15 ✓ reaches plate region above it ✓ hmm — the jewel_15 at plate below balance at (Bv, 0.14) ✓ (arbor passes through it ✓ realistic ✓).

Ratchet gear: `gearGeometry(16, 0.24, 0.85, 0, 0.03)` — r = 0.24*16/2 = 1.92 ✓ + tips ~2.0.

Setting lever tooth at (-2.5, 0, 0.95)... fine.

Click at (33.3, 1.5, -3.6), rotation.y 0.42 — near ratchet ✓.

Labels: the balance cock's stud/labels... fine.

Now finalize: remove the misleading balance cock declaration line `balanceCock.rotation.y = -FORK_TO_ESC_FIX;` (bogus).

Also `buildBalanceCock` — screw_6 must sit at root top: at local root the pillar is there; cock root cylinder at local (0, 0.55, 0) r=2.05-2.3 — screw at world (COCK_ROOT.x, 12.9, COCK_ROOT.z) — at root position ✓ on top of root cylinder (12.05+1.1/2 = 12.6) — screw base 12.9 → floating 0.3 above ✗ — set screw y=12.62 (root top at 12.05+0.55+0.55 = 13.15?? Let me compute: root = cylinder(2.05, 2.3, 1.1) at local y=0.55 — spans local 0.0-1.1 → world 12.05-13.15 — screw at 13.1 ✓ base y=13.1.

But wait — the arm at local y 0.45 (th 0.85+bevel) — arm top ≈ 12.05+0.45+0.55 ≈ 13.05. Screw at 13.1 ✓ sits on arm at root? The root cylinder spans up to 13.15 — screw base 13.1 ✓ embedded 0.05 ✓ good.

Pillar: local cylinder r 1.3/1.5, center local y=-6.0 (spans local -12..0) → world 0.05..12.05 ✓.

One more: the cock arm shape — should be BELOW the screw at root? arm top 13.05, screw at 13.1 sits above it at the pillar root (2.05 r > arm width 1.75 — screw over pillar ✓ good).

Balance cock explode dir: radial*4 + up 22 — the cock will fly way up, pillar too — the pillar sliding against balance jewel/arbor? Fine visually (exploded view separates).

Ok — also the screw_6 explode dir: up 20 + radial*2 — screw goes up just below the cock (22) — separated ✓ nice.

Now write the FINAL CODE for the answer. Also careful — THREE.CatmullRomCurve3 used for mainspring/hairspring ✓; TubeGeometry import via THREE ✓.

Also `void FORK_TO_ESC` no... just remove.

One more: `getState` returns `third: -fourth * (FOURTH_PINION / THIRD_TEETH)` — FOURTH_PINION=10 ✓ (spec: third(t) = -fourth(t) * fourth.pinion / third.teeth = -fourth * 10/75 ✓).

`barrel: -center * (CENTER_PINION / BARREL_TEETH)` = -center * 12/72 ✓.

Apply angles uses s.cannon, s.minuteWheel, s.hourWheel ✓.

Also — CRITICAL: `watch.state(t?)` — spec might call `state()` with no args — works ✓; also might call `state(someTime)`? works ✓.

Let me finalize the file content now. Also — the spring helix for click (tube along a CatmullRom path) ✓.

Writing final answer below.```ts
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
```