```ts
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

/* ---------------------------------------------------------------------------
 * ETA / Unitas 6497-1 hand-wound mechanical movement
 * Units: 1 unit = 1 mm. Movement lies in the x-z plane, axes vertical (y).
 * --------------------------------------------------------------------------- */

type GearSpec = {
  teeth: number;
  radius: number;
  module: number;
  thickness: number;
  toothFraction?: number;
  holeRadius?: number;
};

type WheelData = {
  teeth: number;
  pinion: number;
  radius: number;
  pinionRadius: number;
};

const TWO_PI = Math.PI * 2;

/* ---------------------------------------------------------------------------
 * Procedural finish textures (canvas only, no external assets)
 * --------------------------------------------------------------------------- */

function createCanvasTexture(
  canvas: HTMLCanvasElement,
  colorSpace: THREE.ColorSpace,
  repeatX: number,
  repeatY: number
): THREE.CanvasTexture {
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = colorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(repeatX, repeatY);
  tex.anisotropy = 8;
  tex.needsUpdate = true;
  return tex;
}

function seededRandom(seed: number): () => number {
  let s = seed >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

/** Perlage: overlapping circular grain on a gilded plate. */
function createPerlageCanvas(): HTMLCanvasElement {
  const size = 512;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  if (!ctx) return canvas;

  ctx.fillStyle = '#c7c7c7';
  ctx.fillRect(0, 0, size, size);

  const rnd = seededRandom(12345);
  const cell = 52;
  const circles: Array<{ x: number; y: number; r: number; seed: number }> = [];

  for (let gy = -2; gy <= size / cell + 2; gy++) {
    for (let gx = -2; gx <= size / cell + 2; gx++) {
      const jx = (rnd() - 0.5) * 18;
      const jy = (rnd() - 0.5) * 18;
      circles.push({
        x: gx * cell + cell * 0.5 + jx,
        y: gy * cell + cell * 0.5 + jy,
        r: 24 + rnd() * 6,
        seed: rnd(),
      });
    }
  }

  // Base subtle brushed shading
  const grad = ctx.createLinearGradient(0, 0, size, size);
  grad.addColorStop(0, 'rgba(255,255,255,0.10)');
  grad.addColorStop(0.5, 'rgba(0,0,0,0.08)');
  grad.addColorStop(1, 'rgba(255,255,255,0.08)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, size, size);

  // Overlapping circular grain
  for (const c of circles) {
    const g = ctx.createRadialGradient(c.x, c.y, 0, c.x, c.y, c.r);
    const bright = c.seed > 0.5 ? 0.22 : 0.12;
    g.addColorStop(0, `rgba(255,255,255,${bright})`);
    g.addColorStop(0.35, `rgba(255,255,255,${bright * 0.65})`);
    g.addColorStop(0.62, 'rgba(0,0,0,0.16)');
    g.addColorStop(0.8, `rgba(255,255,255,${bright * 0.4})`);
    g.addColorStop(1, 'rgba(0,0,0,0.10)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(c.x, c.y, c.r, 0, TWO_PI);
    ctx.fill();

    // concentric tool marks
    ctx.save();
    ctx.strokeStyle = `rgba(255,255,255,${0.16 * c.seed + 0.08})`;
    ctx.lineWidth = 1.3;
    ctx.beginPath();
    ctx.arc(c.x, c.y, c.r * 0.72, 0, TWO_PI);
    ctx.stroke();
    ctx.strokeStyle = 'rgba(0,0,0,0.18)';
    ctx.beginPath();
    ctx.arc(c.x, c.y, c.r * 0.50, 0, TWO_PI);
    ctx.stroke();
    ctx.restore();
  }

  // Fine speckle
  for (let i = 0; i < 900; i++) {
    const x = rnd() * size;
    const y = rnd() * size;
    ctx.fillStyle = rnd() > 0.5 ? 'rgba(255,255,255,0.12)' : 'rgba(0,0,0,0.10)';
    ctx.fillRect(x, y, 1.6, 1.6);
  }

  return canvas;
}

/** Côtes de Genève: parallel Geneva stripes for bridges. */
function createGenevaCanvas(): HTMLCanvasElement {
  const size = 512;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  if (!ctx) return canvas;

  ctx.fillStyle = '#bcbcbc';
  ctx.fillRect(0, 0, size, size);

  // Diagonal-ish continuous bands with alternating light/dark shading
  const bands = 16;
  const bandWidth = size / bands;
  for (let i = 0; i < bands; i++) {
    const x = i * bandWidth;
    const g = ctx.createLinearGradient(x, 0, x + bandWidth, 0);
    const phase = i % 2 === 0;
    if (phase) {
      g.addColorStop(0, '#d7d7d7');
      g.addColorStop(0.35, '#f0f0f0');
      g.addColorStop(0.55, '#b2b2b2');
      g.addColorStop(0.85, '#c8c8c8');
      g.addColorStop(1, '#9c9c9c');
    } else {
      g.addColorStop(0, '#b7b7b7');
      g.addColorStop(0.3, '#a2a2a2');
      g.addColorStop(0.55, '#e6e6e6');
      g.addColorStop(0.82, '#c0c0c0');
      g.addColorStop(1, '#909090');
    }
    ctx.fillStyle = g;
    ctx.fillRect(x, 0, bandWidth + 1, size);
  }

  // Fine tool lines
  ctx.globalAlpha = 0.18;
  for (let i = 0; i < bands; i++) {
    const x = i * bandWidth;
    ctx.strokeStyle = '#2c3638';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(x + 1, 0);
    ctx.lineTo(x + 1, size);
    ctx.stroke();
    ctx.strokeStyle = '#ffffff';
    ctx.beginPath();
    ctx.moveTo(x + bandWidth - 1, 0);
    ctx.lineTo(x + bandWidth - 1, size);
    ctx.stroke();
  }
  ctx.globalAlpha = 1;

  // Slight brushed horizontal grain
  const rnd = seededRandom(678);
  for (let i = 0; i < 1200; i++) {
    const y = rnd() * size;
    const x = rnd() * size;
    ctx.fillStyle = rnd() > 0.5 ? 'rgba(255,255,255,0.07)' : 'rgba(0,0,0,0.07)';
    ctx.fillRect(x, y, 32, 1);
  }

  return canvas;
}

/** Engraved bridge text. */
function createEngravingCanvas(): HTMLCanvasElement {
  const w = 1024;
  const h = 256;
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d');
  if (!ctx) return canvas;
  ctx.clearRect(0, 0, w, h);

  ctx.font = 'bold 60px sans-serif';
  ctx.fillStyle = 'rgba(18, 20, 22, 0.95)';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';

  const text = 'UNITAS 6497  17 JEWELS  SWISS MADE';
  // etched outline-like double draw
  ctx.fillText(text, w / 2, h / 2 + 2);
  ctx.fillStyle = 'rgba(255, 255, 255, 0.22)';
  ctx.fillText(text, w / 2, h / 2 - 2);

  return canvas;
}

function createLabelCanvas(text: string): HTMLCanvasElement {
  const w = 512;
  const h = 128;
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d');
  if (!ctx) return canvas;
  ctx.clearRect(0, 0, w, h);

  const g = ctx.createLinearGradient(0, 0, w, h);
  g.addColorStop(0, 'rgba(20, 24, 32, 0.8)');
  g.addColorStop(1, 'rgba(20, 24, 32, 0.35)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, w, h);

  ctx.font = 'bold 54px sans-serif';
  ctx.fillStyle = 'rgba(190, 200, 210, 0.98)';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, w / 2, h / 2);

  return canvas;
}

/* ---------------------------------------------------------------------------
 * Gear shape builder
 * --------------------------------------------------------------------------- */

function polar(radius: number, angle: number): THREE.Vector2 {
  return new THREE.Vector2(
    Math.cos(angle) * radius,
    Math.sin(angle) * radius
  );
}

function buildGearShape(spec: GearSpec): THREE.Shape {
  const { teeth, radius, module, toothFraction = 0.28, holeRadius } = spec;
  const delta = TWO_PI / teeth;
  const rootRadius = radius - module * 1.1;
  const tipRadius = radius + module * 0.95;

  const shape = new THREE.Shape();

  const points: THREE.Vector2[] = [];
  let first = true;

  for (let i = 0; i < teeth; i++) {
    const a = (i * delta);
    const rootLeft = a - delta * toothFraction;
    const tipLeft = a - delta * toothFraction * 0.72;
    const tipRight = a + delta * toothFraction * 0.72;
    const rootRight = a + delta * toothFraction;

    const pRootLeft = polar(rootRadius, rootLeft);
    const pTipLeft = polar(tipRadius, tipLeft);
    const pTipRight = polar(tipRight, tipRight);
    const pRootRight = polar(rootRadius, rootRight);

    const add = (p: THREE.Vector2) => {
      if (first) {
        shape.moveTo(p.x, p.y);
        first = false;
      } else {
        shape.lineTo(p.x, p.y);
      }
    };

    add(pRootLeft);
    add(pTipLeft);
    add(pTipRight);
    add(pRootRight);

    // root arc midpoint toward next tooth
    const nextLeftAngle = a + delta - delta * toothFraction;
    const midAngle = (rootRight + delta * toothFraction * 0.0) + delta * (1 - 2 * toothFraction) * 0.5;
    add(polar(rootRadius, midAngle));
    // next tooth's rootLeft will be added at next iteration
    void nextLeftAngle;
  }

  shape.closePath();

  if (holeRadius !== undefined && holeRadius > 0) {
    const hole = new THREE.Path();
    const holePoints: THREE.Vector2[] = [];
    const steps = 48;
    for (let i = steps; i >= 0; i--) {
      const a = (i / steps) * TWO_PI;
      holePoints.push(polar(holeRadius, a));
    }
    holePoints.forEach((p, idx) => {
      if (idx === 0) hole.moveTo(p.x, p.y);
      else hole.lineTo(p.x, p.y);
    });
    hole.closePath();
    shape.holes.push(hole);
  }

  return shape;
}

/** Extrudes a shape and lays it horizontally (x-z plane), thickness along +y. */
function buildExtrudedHorizontal(
  shape: THREE.Shape,
  thickness: number,
  bevelSize: number,
  bevelThickness: number,
  bevelSegments: number
): THREE.BufferGeometry {
  const geom = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: bevelSize > 0 && bevelThickness > 0,
    bevelSize,
    bevelThickness,
    bevelSegments,
    curveSegments: 12,
  });
  geom.translate(0, 0, -thickness / 2);
  geom.rotateX(-Math.PI / 2);
  geom.computeVertexNormals();
  return geom;
}

/* ---------------------------------------------------------------------------
 * Global setup: renderer, scene, camera, lights
 * --------------------------------------------------------------------------- */

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;

document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x07080b);

const camera = new THREE.PerspectiveCamera(
  30,
  window.innerWidth / window.innerHeight,
  0.1,
  400
);
camera.position.set(10.5, 17, 15.5);
camera.lookAt(0, 2.0, 0);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2.0, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 4;
controls.maxDistance = 80;
controls.update();

// Environment map (procedural RoomEnvironment, no network)
const pmrem = new THREE.PMREMGenerator(renderer);
pmrem.compileEquirectangularShader();
const roomEnv = new RoomEnvironment();
const envRT = pmrem.fromScene(roomEnv, 0.04);
scene.environment = envRT.texture;

// Studio lighting: key, soft fill, rim
const keyLight = new THREE.DirectionalLight(0xfff4e2, 2.7);
keyLight.position.set(12, 22, 16);
keyLight.castShadow = true;
keyLight.shadow.mapSize.width = 2048;
keyLight.shadow.mapSize.height = 2048;
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 80;
keyLight.shadow.camera.left = -30;
keyLight.shadow.camera.right = 30;
keyLight.shadow.camera.top = 30;
keyLight.shadow.camera.bottom = -30;
keyLight.shadow.bias = -0.0006;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xa8c7ff, 0.55);
fillLight.position.set(-18, 9, -10);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xcfdfff, 1.3);
rimLight.position.set(-9, 12, -22);
scene.add(rimLight);

const ambientLight = new THREE.AmbientLight(0x304060, 0.18);
scene.add(ambientLight);

/* ---------------------------------------------------------------------------
 * Materials (physically based, studio macro look)
 * --------------------------------------------------------------------------- */

const finishTextureCanvas = createGenevaCanvas();
const perlageCanvas = createPerlageCanvas();

const perlageMap = createCanvasTexture(perlageCanvas, THREE.SRGBColorSpace, 0.25, 0.25);
const perlageRough = createCanvasTexture(perlageCanvas, THREE.NoColorSpace, 0.25, 0.25);

const genevaMap = createCanvasTexture(finishTextureCanvas, THREE.SRGBColorSpace, 1.55, 1.55);
const genevaRough = createCanvasTexture(finishTextureCanvas, THREE.NoColorSpace, 1.55, 1.55);

const plateMaterial = new THREE.MeshPhysicalMaterial({
  color: 0xc8a862,
  metalness: 1.0,
  roughness: 0.34,
  roughnessMap: perlageRough,
  map: perlageMap,
  envMapIntensity: 1.2,
  clearcoat: 0.15,
  clearcoatRoughness: 0.35,
});

const bridgeMaterial = new THREE.MeshPhysicalMaterial({
  color: 0xd2b06c,
  metalness: 1.0,
  roughness: 0.30,
  roughnessMap: genevaRough,
  map: genevaMap,
  envMapIntensity: 1.35,
  clearcoat: 0.25,
  clearcoatRoughness: 0.30,
});

const polishedSteel = new THREE.MeshPhysicalMaterial({
  color: 0xd9e1e8,
  metalness: 1.0,
  roughness: 0.11,
  envMapIntensity: 1.5,
  clearcoat: 0.1,
  clearcoatRoughness: 0.12,
});

const brightSteel = new THREE.MeshPhysicalMaterial({
  color: 0xe7edf2,
  metalness: 1.0,
  roughness: 0.22,
  envMapIntensity: 1.3,
});

const gildedBrass = new THREE.MeshPhysicalMaterial({
  color: 0xd0a64d,
  metalness: 1.0,
  roughness: 0.20,
  envMapIntensity: 1.4,
});

const bluedSteel = new THREE.MeshPhysicalMaterial({
  color: 0x1a2e78,
  metalness: 0.95,
  roughness: 0.22,
  envMapIntensity: 1.35,
  clearcoat: 0.5,
  clearcoatRoughness: 0.18,
});

const darkSlotMaterial = new THREE.MeshPhysicalMaterial({
  color: 0x04070f,
  metalness: 0.4,
  roughness: 0.6,
});

const rubyMaterial = new THREE.MeshPhysicalMaterial({
  color: 0xb20b0b,
  metalness: 0.0,
  roughness: 0.07,
  transmission: 0.32,
  thickness: 1.2,
  ior: 1.76,
  clearcoat: 1.0,
  clearcoatRoughness: 0.04,
  transparent: true,
  opacity: 0.96,
  envMapIntensity: 1.15,
});

const goldChatonMaterial = new THREE.MeshPhysicalMaterial({
  color: 0xe0bd63,
  metalness: 1.0,
  roughness: 0.18,
  envMapIntensity: 1.5,
});

/* ---------------------------------------------------------------------------
 * Layout constants (mm)
 * --------------------------------------------------------------------------- */

// Pitch radii with per-mesh module (module = radius*2/teeth)
const barrelTeeth = 72;
const centerTeeth = 80;
const thirdTeeth = 75;
const fourthTeeth = 80;
const escapeTeeth = 15;

const barrelModule = 0.14;
const barrelRadius = barrelModule * barrelTeeth / 2;        // 5.04
const centerPinionLeaves = 12;
const centerPinionRadius = barrelModule * centerPinionLeaves / 2; // 0.84
const barrelCenterDist = barrelRadius + centerPinionRadius; // 5.88

const trainModule = 0.107;
const centerRadius = trainModule * centerTeeth / 2;         // 4.28
const thirdPinionLeaves = 10;
const thirdPinionRadius = trainModule * thirdPinionLeaves / 2; // 0.535
const centerThirdDist = centerRadius + thirdPinionRadius;   // 4.815

const thirdRadius = trainModule * thirdTeeth / 2;           // 4.0125
const fourthPinionLeaves = 10;
const fourthPinionRadius = trainModule * fourthPinionLeaves / 2; // 0.535
const thirdFourthDist = thirdRadius + fourthPinionRadius;  // 4.548

const fourthRadius = trainModule * fourthTeeth / 2;         // 4.28
const escapePinionLeaves = 8;
const escapePinionRadius = trainModule * escapePinionLeaves / 2; // 0.428
const fourthEscapeDist = fourthRadius + escapePinionRadius; // 4.708

const escapeModule = 0.16;
const escapeRadius = escapeModule * escapeTeeth / 2;        // 1.2

const balanceRadius = 4.15;
const balanceAxisFromEscape = 4.0;

// Motion works: cannon pinion (10) ↔ minute wheel teeth (30)
// minute wheel pinion (10) ↔ hour wheel teeth (40), ratio 12:1
const motionModuleA = 0.10; // cannon/minute wheel mesh
const motionModuleB = 0.08; // minute pinion/hour wheel mesh
const cannonPinionLeaves = 10;
const minuteWheelTeeth = 30;
const minutePinionLeaves = 10;
const hourWheelTeeth = 40;
const cannonRadius = motionModuleA * cannonPinionLeaves / 2; // 0.5
const minuteWheelRadius = motionModuleA * minuteWheelTeeth / 2; // 1.5
const minutePinionRadius = motionModuleB * minutePinionLeaves / 2; // 0.4
const hourWheelRadius = motionModuleB * hourWheelTeeth / 2; // 1.6
const centerMinuteWheelDist = cannonRadius + minuteWheelRadius; // 2.0
// equals minutePinionRadius + hourWheelRadius = 2.0

// Axes in x-z plane
const AX_C = new THREE.Vector2(0, 0);
const AX_B = new THREE.Vector2(
  Math.cos(120 * Math.PI / 180) * barrelCenterDist,
  Math.sin(120 * Math.PI / 180) * barrelCenterDist
); // (-2.94, 5.09)
const AX_T = new THREE.Vector2(
  Math.cos(150 * Math.PI / 180) * centerThirdDist,
  Math.sin(150 * Math.PI / 180) * centerThirdDist
); // (-4.17, 2.41)
const AX_F = new THREE.Vector2(
  AX_T.x + Math.cos(210 * Math.PI / 180) * thirdFourthDist,
  AX_T.y + Math.sin(210 * Math.PI / 180) * thirdFourthDist
); // (-8.11, 0.14)
const AX_E = new THREE.Vector2(
  AX_F.x + Math.cos(-30 * Math.PI / 180) * fourthEscapeDist,
  AX_F.y + Math.sin(-30 * Math.PI / 180) * fourthEscapeDist
); // (-4.03, -2.21)
const AX_BAL = new THREE.Vector2(
  AX_E.x + Math.cos(-60 * Math.PI / 180) * balanceAxisFromEscape,
  AX_E.y + Math.sin(-60 * Math.PI / 180) * balanceAxisFromEscape
); // (-2.03, -5.67)
const AX_PAL = new THREE.Vector2(
  (AX_E.x + AX_BAL.x) / 2 + 0.12,
  (AX_E.y + AX_BAL.y) / 2 - 0.10
);
const AX_MIN = new THREE.Vector2(
  AX_C.x + Math.cos(-25 * Math.PI / 180) * centerMinuteWheelDist,
  AX_C.y + Math.sin(-25 * Math.PI / 180) * centerMinuteWheelDist
);

const PLATE_RADIUS = 15.2;

/* Vertical stack layers (y in mm) */
const Y_PLATE = 0.0;
const Y_CENTER_PINION = 4.2;
const Y_CENTER_WHEEL = 3.4;
const Y_THIRD_PINION = 3.4;
const Y_THIRD_WHEEL = 2.7;
const Y_FOURTH_PINION = 2.7;
const Y_FOURTH_WHEEL = 2.0;
const Y_ESCAPE_PINION = 2.0;
const Y_ESCAPE_WHEEL = 1.6;
const Y_PALLET_FORK = 1.6;
const Y_BALANCE = 2.35;
const Y_HAIRSPRING = 3.15;
const Y_BALANCE_COCK = 4.15;
const Y_BALANCE_JEWEL = 4.62;
const Y_BARREL_SPRING = 3.8;
const Y_BARREL_RIM = 4.0;
const Y_BARREL_FLOOR = 3.35;
const Y_RATCHET = 5.55;
const Y_CLICK = 5.55;
const Y_BARREL_BRIDGE = 5.1;
const Y_TRAIN_BRIDGE = 4.55;
const Y_PALLET_BRIDGE = 3.35;
const Y_CANNON = 5.85;
const Y_MIN_WHEEL = 5.85;
const Y_MIN_PINION = 6.45;
const Y_HOUR_WHEEL = 6.45;
const Y_MINUTE_HAND = 7.15;
const Y_HOUR_HAND = 6.95;
const Y_SECONDS_HAND = 7.15;

/* ---------------------------------------------------------------------------
 * Registry of parts and explosion metadata
 * --------------------------------------------------------------------------- */

type PartRecord = {
  object: THREE.Object3D;
  basePosition: THREE.Vector3;
  explodeDir: THREE.Vector3;
  explodeMagnitude: number;
};

const parts: THREE.Object3D[] = [];
const partRecords: PartRecord[] = [];

const movementCenter = new THREE.Vector3(0, 3.0, 0);

function registerPart(object: THREE.Object3D, basePosition: THREE.Vector3, magnitude = 1.0, jitterIndex = 0): void {
  object.name = object.name || 'unnamed_part';
  parts.push(object);

  const dirRaw = basePosition.clone().sub(movementCenter);
  if (dirRaw.lengthSq() < 0.0001) {
    dirRaw.set(0, 1, 0);
  }
  const dir = dirRaw.clone().normalize();

  // deterministic small tangential jitter so stacked parts separate
  const phase = jitterIndex * 2.399963229728653;
  const tangent = new THREE.Vector3(
    Math.cos(phase) * 0.45,
    0.32 + Math.sin(phase * 0.7) * 0.18,
    Math.sin(phase) * 0.45
  );
  dir.add(tangent.multiplyScalar(0.35)).normalize();

  partRecords.push({
    object,
    basePosition: basePosition.clone(),
    explodeDir: dir,
    explodeMagnitude: magnitude,
  });
}

/* ---------------------------------------------------------------------------
 * Geometry helpers
 * --------------------------------------------------------------------------- */

function makeWheelAssembly(
  baseName: string,
  teeth: number,
  radius: number,
  module: number,
  thickness: number,
  y: number,
  axis: THREE.Vector2,
  innerHoleRadius: number,
  hubRadius: number,
  spokeCount: number,
  material: THREE.Material
): THREE.Mesh {
  const rimShape = buildGearShape({
    teeth,
    radius,
    module,
    thickness,
    toothFraction: 0.30,
    holeRadius: innerHoleRadius,
  });

  const rimGeom = buildExtrudedHorizontal(rimShape, thickness, 0.03, 0.03, 2);
  const rimMesh = new THREE.Mesh(rimGeom, material);
  rimMesh.name = baseName;
  rimMesh.position.set(axis.x, y, axis.y);
  rimMesh.castShadow = true;
  rimMesh.receiveShadow = true;

  // Hub
  const hubGeom = new THREE.CylinderGeometry(hubRadius, hubRadius, thickness * 1.7, 24, 1);
  const hubMesh = new THREE.Mesh(hubGeom, material);
  hubMesh.name = `${baseName}_hub`;
  hubMesh.castShadow = true;
  hubMesh.receiveShadow = true;
  hubMesh.position.set(0, 0, 0);
  rimMesh.add(hubMesh);

  // Spokes (crossings)
  const spokeLen = innerHoleRadius - hubRadius;
  for (let i = 0; i < spokeCount; i++) {
    const angle = (i / spokeCount) * TWO_PI + Math.PI / 6;
    const spokeGeom = new THREE.BoxGeometry(spokeLen, thickness * 0.78, 0.34);
    const spokeMesh = new THREE.Mesh(spokeGeom, material);
    spokeMesh.name = `${baseName}_spoke_${i + 1}`;
    spokeMesh.castShadow = true;
    spokeMesh.receiveShadow = true;

    spokeMesh.position.set(
      Math.cos(angle) * ((hubRadius + innerHoleRadius) * 0.5),
      0,
      Math.sin(angle) * ((hubRadius + innerHoleRadius) * 0.5)
    );
    spokeMesh.rotation.y = -angle;
    rimMesh.add(spokeMesh);
  }

  return rimMesh;
}

function makePinion(
  name: string,
  leaves: number,
  radius: number,
  module: number,
  thickness: number,
  y: number,
  axis: THREE.Vector2,
  material: THREE.Material
): THREE.Mesh {
  const shape = buildGearShape({
    teeth: leaves,
    radius,
    module,
    thickness,
    toothFraction: 0.46,
  });
  const geom = buildExtrudedHorizontal(shape, thickness, 0.02, 0.02, 2);
  const mesh = new THREE.Mesh(geom, material);
  mesh.name = name;
  mesh.position.set(axis.x, y, axis.y);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

function makeSpiralStrip(
  name: string,
  outerRadius: number,
  innerRadius: number,
  turns: number,
  stripWidth: number,
  thickness: number,
  y: number,
  axis: THREE.Vector2,
  material: THREE.Material,
  phase = 0
): THREE.Mesh {
  const steps = Math.max(80, Math.floor(turns * 48));
  const outerPoints: THREE.Vector2[] = [];
  const innerPoints: THREE.Vector2[] = [];

  for (let i = 0; i <= steps; i++) {
    const u = i / steps;
    const angle = phase + u * turns * TWO_PI;
    const rOuter = innerRadius + (outerRadius - innerRadius) * u;
    const rInner = Math.max(0.05, rOuter - stripWidth);
    outerPoints.push(polar(rOuter, angle));
    innerPoints.push(polar(rInner, angle));
  }

  const shape = new THREE.Shape();
  shape.moveTo(outerPoints[0].x, outerPoints[0].y);
  for (let i = 1; i < outerPoints.length; i++) {
    shape.lineTo(outerPoints[i].x, outerPoints[i].y);
  }
  for (let i = innerPoints.length - 1; i >= 0; i--) {
    shape.lineTo(innerPoints[i].x, innerPoints[i].y);
  }
  shape.closePath();

  const geom = buildExtrudedHorizontal(shape, thickness, 0.0, 0.0, 1);
  const mesh = new THREE.Mesh(geom, material);
  mesh.name = name;
  mesh.position.set(axis.x, y, axis.y);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

function makeRoundedBridgeShape(points: THREE.Vector2[], radius: number): THREE.Shape {
  // Build a simple rounded arm/capsule-like outline around a centerline
  const shape = new THREE.Shape();
  const segs = points.length;

  // offset both sides and cap ends
  const left: THREE.Vector2[] = [];
  const right: THREE.Vector2[] = [];

  for (let i = 0; i < segs; i++) {
    const p = points[i];
    const prev = i === 0 ? p : points[i - 1];
    const next = i === segs - 1 ? p : points[i + 1];
    const dir = next.clone().sub(prev).normalize();
    const normal = new THREE.Vector2(-dir.y, dir.x);
    left.push(p.clone().add(normal.clone().multiplyScalar(radius)));
    right.push(p.clone().sub(normal.clone().multiplyScalar(radius)));
  }

  shape.moveTo(left[0].x, left[0].y);
  for (let i = 1; i < segs; i++) shape.lineTo(left[i].x, left[i].y);
  // end cap (semicircle-ish)
  const endCenter = points[segs - 1];
  const dirEnd = points[segs - 1].clone().sub(points[segs - 2]).normalize();
  const endTip = endCenter.clone().add(dirEnd.clone().multiplyScalar(radius));
  shape.lineTo(endTip.x, endTip.y);
  // right side reversed
  for (let i = segs - 1; i >= 0; i--) shape.lineTo(right[i].x, right[i].y);
  const startCenter = points[0];
  const dirStart = points[1].clone().sub(points[0]).normalize();
  const startTip = startCenter.clone().sub(dirStart.clone().multiplyScalar(radius));
  shape.lineTo(startTip.x, startTip.y);
  shape.closePath();

  void radius;
  return shape;
}

/* ---------------------------------------------------------------------------
 * Build the movement parts
 * --------------------------------------------------------------------------- */

/* ---------------- Main plate ---------------- */
const plateShape = new THREE.Shape();
const plateSteps = 96;
for (let i = 0; i <= plateSteps; i++) {
  const a = (i / plateSteps) * TWO_PI;
  const p = polar(PLATE_RADIUS, a);
  if (i === 0) plateShape.moveTo(p.x, p.y);
  else plateShape.lineTo(p.x, p.y);
}
plateShape.closePath();

// A few subtle notches on the plate perimeter
const plateGeom = buildExtrudedHorizontal(plateShape, 1.2, 0.12, 0.12, 3);
const plateMesh = new THREE.Mesh(plateGeom, plateMaterial);
plateMesh.name = 'main_plate';
plateMesh.position.set(0, Y_PLATE, 0);
plateMesh.castShadow = true;
plateMesh.receiveShadow = true;
registerPart(plateMesh, new THREE.Vector3(0, Y_PLATE, 0), 0.35, 0);

/* ---------------- Barrel assembly ---------------- */
const barrelRimShape = buildGearShape({
  teeth: barrelTeeth,
  radius: barrelRadius,
  module: barrelModule,
  thickness: 1.0,
  toothFraction: 0.30,
  holeRadius: barrelRadius - 0.55,
});
const barrelRimGeom = buildExtrudedHorizontal(barrelRimShape, 1.0, 0.03, 0.03, 2);
const barrelMesh = new THREE.Mesh(barrelRimGeom, polishedSteel);
barrelMesh.name = 'mainspring_barrel';
barrelMesh.position.set(AX_B.x, Y_BARREL_RIM, AX_B.y);
barrelMesh.castShadow = true;
barrelMesh.receiveShadow = true;
registerPart(barrelMesh, new THREE.Vector3(AX_B.x, Y_BARREL_RIM, AX_B.y), 0.9, 1);

const barrelFloorGeom = new THREE.CylinderGeometry(barrelRadius - 0.58, barrelRadius - 0.58, 0.28, 48, 1);
const barrelFloor = new THREE.Mesh(barrelFloorGeom, gildedBrass);
barrelFloor.name = 'barrel_drum_floor';
barrelFloor.position.set(AX_B.x, Y_BARREL_FLOOR, AX_B.y);
barrelFloor.castShadow = true;
barrelFloor.receiveShadow = true;
registerPart(barrelFloor, new THREE.Vector3(AX_B.x, Y_BARREL_FLOOR, AX_B.y), 0.5, 2);

const mainspring = makeSpiralStrip(
  'mainspring',
  barrelRadius - 0.75,
  1.25,
  9.5,
  0.16,
  0.10,
  Y_BARREL_SPRING,
  AX_B,
  bluedSteel,
  0.0
);
registerPart(mainspring, new THREE.Vector3(AX_B.x, Y_BARREL_SPRING, AX_B.y), 0.55, 3);

const arborGeom = new THREE.CylinderGeometry(0.36, 0.36, 2.2, 20, 1);
const arbor = new THREE.Mesh(arborGeom, polishedSteel);
arbor.name = 'arbor';
arbor.position.set(AX_B.x, 4.35, AX_B.y);
arbor.castShadow = true;
arbor.receiveShadow = true;
registerPart(arbor, new THREE.Vector3(AX_B.x, 4.35, AX_B.y), 0.6, 4);

const arborCap = new THREE.Mesh(
  new THREE.CylinderGeometry(0.62, 0.62, 0.36, 20, 1),
  polishedSteel
);
arborCap.name = 'arbor_cap';
arborCap.position.set(AX_B.x, 5.34, AX_B.y);
arborCap.castShadow = true;
arborCap.receiveShadow = true;
registerPart(arborCap, new THREE.Vector3(AX_B.x, 5.34, AX_B.y), 0.42, 5);

/* Ratchet wheel on the barrel arbor */
const ratchetShape = buildGearShape({
  teeth: 24,
  radius: 1.55,
  module: 0.12,
  thickness: 0.38,
  toothFraction: 0.40,
  holeRadius: 0.52,
});
const ratchetGeom = buildExtrudedHorizontal(ratchetShape, 0.38, 0.025, 0.025, 2);
const ratchet = new THREE.Mesh(ratchetGeom, polishedSteel);
ratchet.name = 'ratchet_wheel';
ratchet.position.set(AX_B.x, Y_RATCHET, AX_B.y);
ratchet.castShadow = true;
ratchet.receiveShadow = true;
registerPart(ratchet, new THREE.Vector3(AX_B.x, Y_RATCHET, AX_B.y), 0.65, 6);

/* Click pawl */
const clickShape = new THREE.Shape();
clickShape.moveTo(0, 0);
clickShape.lineTo(0.85, 0.10);
clickShape.lineTo(0.95, 0.52);
clickShape.lineTo(0.20, 0.62);
clickShape.lineTo(-0.10, 0.34);
clickShape.closePath();
const clickGeom = buildExtrudedHorizontal(clickShape, 0.30, 0.02, 0.02, 2);
const click = new THREE.Mesh(clickGeom, polishedSteel);
click.name = 'click';
click.position.set(AX_B.x + 1.2, Y_CLICK, AX_B.y + 0.18);
click.castShadow = true;
click.receiveShadow = true;
registerPart(click, new THREE.Vector3(AX_B.x + 1.2, Y_CLICK, AX_B.y + 0.18), 0.58, 7);

/* ---------------- Going train wheels & pinions ---------------- */

// center pinion (meshes barrel teeth at Y_CENTER_PINION)
const centerPinion = makePinion(
  'center_pinion',
  centerPinionLeaves,
  centerPinionRadius,
  barrelModule,
  0.42,
  Y_CENTER_PINION,
  AX_C,
  polishedSteel
);
registerPart(centerPinion, new THREE.Vector3(AX_C.x, Y_CENTER_PINION, AX_C.y), 0.55, 8);

// center wheel rim (carries minute hand)
const centerWheel = makeWheelAssembly(
  'center_wheel',
  centerTeeth,
  centerRadius,
  trainModule,
  0.68,
  Y_CENTER_WHEEL,
  AX_C,
  centerRadius - 1.15,
  0.62,
  5,
  polishedSteel
);
registerPart(centerWheel, new THREE.Vector3(AX_C.x, Y_CENTER_WHEEL, AX_C.y), 0.85, 9);

// third pinion (meshes center wheel teeth)
const thirdPinion = makePinion(
  'third_pinion',
  thirdPinionLeaves,
  thirdPinionRadius,
  trainModule,
  0.42,
  Y_THIRD_PINION,
  AX_T,
  polishedSteel
);
registerPart(thirdPinion, new THREE.Vector3(AX_T.x, Y_THIRD_PINION, AX_T.y), 0.55, 10);

// third wheel
const thirdWheel = makeWheelAssembly(
  'third_wheel',
  thirdTeeth,
  thirdRadius,
  trainModule,
  0.64,
  Y_THIRD_WHEEL,
  AX_T,
  thirdRadius - 1.05,
  0.52,
  5,
  polishedSteel
);
registerPart(thirdWheel, new THREE.Vector3(AX_T.x, Y_THIRD_WHEEL, AX_T.y), 0.85, 11);

// fourth pinion (meshes third wheel teeth)
const fourthPinion = makePinion(
  'fourth_pinion',
  fourthPinionLeaves,
  fourthPinionRadius,
  trainModule,
  0.42,
  Y_FOURTH_PINION,
  AX_F,
  polishedSteel
);
registerPart(fourthPinion, new THREE.Vector3(AX_F.x, Y_FOURTH_PINION, AX_F.y), 0.55, 12);

// fourth wheel (carries seconds hand)
const fourthWheel = makeWheelAssembly(
  'fourth_wheel',
  fourthTeeth,
  fourthRadius,
  trainModule,
  0.62,
  Y_FOURTH_WHEEL,
  AX_F,
  fourthRadius - 1.12,
  0.58,
  5,
  polishedSteel
);
registerPart(fourthWheel, new THREE.Vector3(AX_F.x, Y_FOURTH_WHEEL, AX_F.y), 0.85, 13);

// escape pinion (meshes fourth wheel teeth)
const escapePinion = makePinion(
  'escape_pinion',
  escapePinionLeaves,
  escapePinionRadius,
  trainModule,
  0.34,
  Y_ESCAPE_PINION,
  AX_E,
  polishedSteel
);
registerPart(escapePinion, new THREE.Vector3(AX_E.x, Y_ESCAPE_PINION, AX_E.y), 0.55, 14);

// escape wheel: 15 teeth, three spokes/crossings (simplified)
const escapeShape = buildGearShape({
  teeth: escapeTeeth,
  radius: escapeRadius,
  module: escapeModule,
  thickness: 0.34,
  toothFraction: 0.34,
  holeRadius: 0.72,
});
const escapeGeom = buildExtrudedHorizontal(escapeShape, 0.34, 0.02, 0.02, 2);
const escapeWheel = new THREE.Mesh(escapeGeom, polishedSteel);
escapeWheel.name = 'escape_wheel';
escapeWheel.position.set(AX_E.x, Y_ESCAPE_WHEEL, AX_E.y);
escapeWheel.castShadow = true;
escapeWheel.receiveShadow = true;

const escapeHub = new THREE.Mesh(
  new THREE.CylinderGeometry(0.24, 0.24, 0.46, 18, 1),
  polishedSteel
);
escapeHub.name = 'escape_wheel_hub';
escapeHub.position.set(0, 0, 0);
escapeHub.castShadow = true;
escapeHub.receiveShadow = true;
escapeWheel.add(escapeHub);

for (let i = 0; i < 3; i++) {
  const a = (i / 3) * TWO_PI + 0.35;
  const spokeLen = 0.72;
  const spoke = new THREE.Mesh(
    new THREE.BoxGeometry(spokeLen, 0.24, 0.22),
    polishedSteel
  );
  spoke.name = `escape_wheel_spoke_${i + 1}`;
  spoke.position.set(
    Math.cos(a) * (0.72 * 0.42),
    0,
    Math.sin(a) * (0.72 * 0.42)
  );
  spoke.rotation.y = -a;
  spoke.castShadow = true;
  spoke.receiveShadow = true;
  escapeWheel.add(spoke);
}
registerPart(escapeWheel, new THREE.Vector3(AX_E.x, Y_ESCAPE_WHEEL, AX_E.y), 0.85, 15);

/* ---------------- Escapement: pallet fork ---------------- */
/* Lever-shaped fork, pivots at AX_PAL, two pallets reach the escape wheel rim */
const forkShape = new THREE.Shape();
// main lever body from pivot toward balance axis-ish / escape
forkShape.moveTo(-0.30, -0.45);
forkShape.lineTo(0.30, -0.55);
forkShape.lineTo(0.45, 0.10);
forkShape.lineTo(0.30, 0.55);
forkShape.lineTo(-0.20, 0.45);
forkShape.closePath();

const forkGeom = buildExtrudedHorizontal(forkShape, 0.42, 0.025, 0.025, 2);
const palletFork = new THREE.Mesh(forkGeom, polishedSteel);
palletFork.name = 'pallet_fork';
palletFork.position.set(AX_PAL.x, Y_PALLET_FORK, AX_PAL.y);
palletFork.castShadow = true;
palletFork.receiveShadow = true;

// two pallet stones / arms reaching the escape wheel
const palletStoneMat = gildedBrass;
for (const side of [-1, 1]) {
  const armShape = new THREE.Shape();
  armShape.moveTo(0, 0);
  armShape.lineTo(1.1 * side, 0.16 * side);
  armShape.lineTo(1.55 * side, 0.50 * side);
  armShape.lineTo(1.45 * side, 0.80 * side);
  armShape.lineTo(0.55 * side, 0.60 * side);
  armShape.lineTo(0.0, 0.20);
  armShape.closePath();
  const armGeom = buildExtrudedHorizontal(armShape, 0.26, 0.018, 0.018, 2);
  const arm = new THREE.Mesh(armGeom, palletStoneMat);
  arm.name = side > 0 ? 'pallet_fork_arm_right' : 'pallet_fork_arm_left';
  arm.position.set(0, 0.02, 0);
  arm.castShadow = true;
  arm.receiveShadow = true;
  palletFork.add(arm);
}

// fork stem reaching toward the balance impulse jewel
const forkStemShape = new THREE.Shape();
forkStemShape.moveTo(-0.18, 0);
forkStemShape.lineTo(0.18, 0);
forkStemShape.lineTo(0.30, 1.5);
forkStemShape.lineTo(0.0, 2.0);
forkStemShape.lineTo(-0.30, 1.5);
forkStemShape.closePath();
const forkStemGeom = buildExtrudedHorizontal(forkStemShape, 0.24, 0.015, 0.015, 2);
const forkStem = new THREE.Mesh(forkStemGeom, polishedSteel);
forkStem.name = 'pallet_fork_stem';
forkStem.rotation.y = Math.atan2(
  AX_BAL.x - AX_PAL.x,
  (AX_BAL.y - AX_PAL.y)
);
forkStem.castShadow = true;
forkStem.receiveShadow = true;
palletFork.add(forkStem);

registerPart(palletFork, new THREE.Vector3(AX_PAL.x, Y_PALLET_FORK, AX_PAL.y), 0.8, 16);

/* ---------------- Balance wheel, impulse jewel ---------------- */
const balanceShape = buildGearShape({
  teeth: 120, // rim with fine teeth-like balancing screws profile
  radius: balanceRadius,
  module: 0.035,
  thickness: 0.38,
  toothFraction: 0.12,
  holeRadius: balanceRadius - 0.30,
});
const balanceGeom = buildExtrudedHorizontal(balanceShape, 0.38, 0.02, 0.02, 2);
const balanceWheel = new THREE.Mesh(balanceGeom, polishedSteel);
balanceWheel.name = 'balance_wheel';
balanceWheel.position.set(AX_BAL.x, Y_BALANCE, AX_BAL.y);
balanceWheel.castShadow = true;
balanceWheel.receiveShadow = true;

// balance staff
const balanceStaff = new THREE.Mesh(
  new THREE.CylinderGeometry(0.30, 0.30, 0.95, 18, 1),
  polishedSteel
);
balanceStaff.name = 'balance_staff';
balanceStaff.position.set(0, 0, 0);
balanceStaff.castShadow = true;
balanceStaff.receiveShadow = true;
balanceWheel.add(balanceStaff);

// impulse jewel pin on the balance staff roller, near axis
const impulseJewel = new THREE.Mesh(
  new THREE.CylinderGeometry(0.16, 0.16, 0.42, 14, 1),
  rubyMaterial
);
impulseJewel.name = 'impulse_jewel';
impulseJewel.position.set(0.55, 0.0, 0.55);
impulseJewel.castShadow = true;
impulseJewel.receiveShadow = true;
balanceWheel.add(impulseJewel);

// balance rim screws (simplified small balancing screws)
for (let i = 0; i < 8; i++) {
  const a = (i / 8) * TWO_PI;
  const screw = new THREE.Mesh(
    new THREE.CylinderGeometry(0.11, 0.11, 0.18, 10, 1),
    gildedBrass
  );
  screw.name = `balance_screw_${i + 1}`;
  screw.position.set(
    Math.cos(a) * (balanceRadius - 0.18),
    0.03,
    Math.sin(a) * (balanceRadius - 0.18)
  );
  screw.castShadow = true;
  screw.receiveShadow = true;
  balanceWheel.add(screw);
}
registerPart(balanceWheel, new THREE.Vector3(AX_BAL.x, Y_BALANCE, AX_BAL.y), 0.95, 17);

/* ---------------- Hairspring (blued thin flat spiral) ---------------- */
const hairspring = makeSpiralStrip(
  'hairspring',
  balanceRadius - 0.42,
  0.55,
  8.5,
  0.055,
  0.075,
  Y_HAIRSPRING,
  AX_BAL,
  bluedSteel,
  Math.PI * 0.35
);
registerPart(hairspring, new THREE.Vector3(AX_BAL.x, Y_HAIRSPRING, AX_BAL.y), 0.8, 18);

/* Stud attached to the balance cock: small post/cylinder over hairspring outer end */
const studAngle = Math.PI * 0.35 + 8.5 * TWO_PI; // outer end phase approximate
const studPosX = AX_BAL.x + Math.cos(studAngle) * (balanceRadius - 0.42);
const studPosZ = AX_BAL.y + Math.sin(studAngle) * (balanceRadius - 0.42);
const studGeom = new THREE.CylinderGeometry(0.30, 0.30, 0.65, 16, 1);
const stud = new THREE.Mesh(studGeom, polishedSteel);
stud.name = 'stud';
stud.position.set(studPosX, Y_HAIRSPRING + 0.18, studPosZ);
stud.castShadow = true;
stud.receiveShadow = true;
registerPart(stud, new THREE.Vector3(studPosX, Y_HAIRSPRING + 0.18, studPosZ), 0.55, 19);

/* ---------------- Motion works ---------------- */
// Cannon pinion: on center axis, rotates with center wheel/minute hand
const cannonPinion = makePinion(
  'cannon_pinion',
  cannonPinionLeaves,
  cannonRadius,
  motionModuleA,
  0.36,
  Y_CANNON,
  AX_C,
  polishedSteel
);
registerPart(cannonPinion, new THREE.Vector3(AX_C.x, Y_CANNON, AX_C.y), 0.48, 20);

// Minute wheel: wheel teeth mesh cannon pinion
const minuteWheel = makeWheelAssembly(
  'minute_wheel',
  minuteWheelTeeth,
  minuteWheelRadius,
  motionModuleA,
  0.36,
  Y_MIN_WHEEL,
  AX_MIN,
  minuteWheelRadius - 0.52,
  0.26,
  4,
  polishedSteel
);
registerPart(minuteWheel, new THREE.Vector3(AX_MIN.x, Y_MIN_WHEEL, AX_MIN.y), 0.62, 21);

// Minute wheel pinion on same axis, meshes hour wheel teeth
const minutePinion = makePinion(
  'minute_wheel_pinion',
  minutePinionLeaves,
  minutePinionRadius,
  motionModuleB,
  0.32,
  Y_MIN_PINION,
  AX_MIN,
  polishedSteel
);
registerPart(minutePinion, new THREE.Vector3(AX_MIN.x, Y_MIN_PINION, AX_MIN.y), 0.48, 22);

// Hour wheel on center axis, meshes minute wheel pinion
const hourWheel = makeWheelAssembly(
  'hour_wheel',
  hourWheelTeeth,
  hourWheelRadius,
  motionModuleB,
  0.36,
  Y_HOUR_WHEEL,
  AX_C,
  hourWheelRadius - 0.40,
  0.34,
  4,
  polishedSteel
);
registerPart(hourWheel, new THREE.Vector3(AX_C.x, Y_HOUR_WHEEL, AX_C.y), 0.62, 23);

/* ---------------- Hands ---------------- */
function makeHandShape(length: number, width: number, tailLength: number): THREE.Shape {
  const shape = new THREE.Shape();
  shape.moveTo(-width, tailLength);
  shape.lineTo(-width * 0.75, -length);
  shape.lineTo(0, -length - 0.35);
  shape.lineTo(width * 0.75, -length);
  shape.lineTo(width, tailLength);
  shape.closePath();
  return shape;
}

// minute hand: long, tapered, center axis, rotates with center/minute
const minuteHandShape = makeHandShape(11.0, 0.42, 1.1);
const minuteHandGeom = buildExtrudedHorizontal(minuteHandShape, 0.16, 0.015, 0.015, 2);
const minuteHand = new THREE.Mesh(minuteHandGeom, polishedSteel);
minuteHand.name = 'minute_hand';
minuteHand.position.set(AX_C.x, Y_MINUTE_HAND, AX_C.y);
minuteHand.castShadow = true;
minuteHand.receiveShadow = true;
registerPart(minuteHand, new THREE.Vector3(AX_C.x, Y_MINUTE_HAND, AX_C.y), 1.25, 24);

// hour hand: shorter
const hourHandShape = makeHandShape(7.0, 0.62, 1.4);
const hourHandGeom = buildExtrudedHorizontal(hourHandShape, 0.16, 0.015, 0.015, 2);
const hourHand = new THREE.Mesh(hourHandGeom, polishedSteel);
hourHand.name = 'hour_hand';
hourHand.position.set(AX_C.x, Y_HOUR_HAND, AX_C.y);
hourHand.castShadow = true;
hourHand.receiveShadow = true;
registerPart(hourHand, new THREE.Vector3(AX_C.x, Y_HOUR_HAND, AX_C.y), 1.25, 25);

// seconds hand: small, on fourth wheel axis, rotates with fourth/second
const secondHandShape = makeHandShape(3.6, 0.18, 0.55);
const secondHandGeom = buildExtrudedHorizontal(secondHandShape, 0.14, 0.01, 0.01, 2);
const secondHand = new THREE.Mesh(secondHandGeom, polishedSteel);
secondHand.name = 'second_hand';
secondHand.position.set(AX_F.x, Y_SECONDS_HAND, AX_F.y);
secondHand.castShadow = true;
secondHand.receiveShadow = true;
registerPart(secondHand, new THREE.Vector3(AX_F.x, Y_SECONDS_HAND, AX_F.y), 0.95, 26);

/* ---------------------------------------------------------------------------
 * Bridges (Geneva stripes + polished bevelled edges)
 * --------------------------------------------------------------------------- */

function makeBridge(
  name: string,
  centerlinePoints: THREE.Vector2[],
  radius: number,
  y: number,
  thickness: number,
  material: THREE.Material
): THREE.Object3D {
  const shape = makeRoundedBridgeShape(centerlinePoints, radius);
  const geom = buildExtrudedHorizontal(shape, thickness, 0.16, 0.16, 3);
  const mesh = new THREE.Mesh(geom, material);
  mesh.name = name;
  mesh.position.set(0, y, 0);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

// Barrel bridge: covers barrel area and reaches plate edge on upper-left
const barrelBridgePoints: THREE.Vector2[] = [
  AX_B.clone().add(new THREE.Vector2(-2.0, 2.2)),
  AX_B.clone().add(new THREE.Vector2(-0.9, 0.6)),
  AX_B.clone(),
];
const barrelBridge = makeBridge(
  'barrel_bridge',
  barrelBridgePoints,
  2.1,
  Y_BARREL_BRIDGE,
  0.85,
  bridgeMaterial
);
registerPart(barrelBridge, new THREE.Vector3(0, Y_BARREL_BRIDGE, 0), 0.55, 27);

// Train bridge: long arm covering center/third/fourth/escape pivots
const trainBridgePoints: THREE.Vector2[] = [
  AX_C.clone().add(new THREE.Vector2(-4.4, -2.0)),
  AX_C.clone().add(new THREE.Vector2(0.2, 1.0)),
  AX_C.clone(),
  AX_T.clone(),
  AX_F.clone(),
  AX_E.clone(),
  AX_B.clone().add(new THREE.Vector2(-1.4, 1.8)),
];
const trainBridge = makeBridge(
  'train_bridge',
  trainBridgePoints,
  2.0,
  Y_TRAIN_BRIDGE,
  0.85,
  bridgeMaterial
);
registerPart(trainBridge, new THREE.Vector3(0, Y_TRAIN_BRIDGE, 0), 0.55, 28);

// Balance cock: arm from plate edge to balance axis
const balanceCockPoints: THREE.Vector2[] = [
  AX_BAL.clone().add(new THREE.Vector2(2.0, -2.4)),
  AX_BAL.clone().add(new THREE.Vector2(0.8, -0.8)),
  AX_BAL.clone(),
];
// Balance cock name is required; use same bridge builder but custom name
const balanceCock = makeBridge(
  'balance_cock',
  balanceCockPoints,
  2.25,
  Y_BALANCE_COCK,
  0.95,
  bridgeMaterial
);
registerPart(balanceCock, new THREE.Vector3(0, Y_BALANCE_COCK, 0), 0.55, 29);

// Pallet bridge (pallet fork pivot support)
const palletBridgePoints: THREE.Vector2[] = [
  AX_PAL.clone().add(new THREE.Vector2(1.3, -1.1)),
  AX_PAL.clone(),
];
const palletBridge = makeBridge(
  'pallet_bridge',
  palletBridgePoints,
  1.15,
  Y_PALLET_BRIDGE,
  0.65,
  bridgeMaterial
);
registerPart(palletBridge, new THREE.Vector3(0, Y_PALLET_BRIDGE, 0), 0.45, 30);

/* Engraved text on train bridge */
const engraveCanvas = createEngravingCanvas();
const engraveTexture = new THREE.CanvasTexture(engraveCanvas);
engraveTexture.colorSpace = THREE.SRGBColorSpace;
engraveTexture.wrapS = THREE.ClampToEdgeWrapping;
engraveTexture.wrapT = THREE.ClampToEdgeWrapping;
engraveTexture.needsUpdate = true;

const engravePlane = new THREE.PlaneGeometry(10.4, 2.5);
engravePlane.rotateX(-Math.PI / 2);
const engraveMaterial = new THREE.MeshBasicMaterial({
  map: engraveTexture,
  transparent: true,
  opacity: 0.9,
  depthWrite: false,
  toneMapped: false,
});
const engraveMesh = new THREE.Mesh(engravePlane, engraveMaterial);
engraveMesh.name = 'bridge_engraving';
engraveMesh.position.set(2.6, Y_TRAIN_BRIDGE + 0.49, 1.7);
engraveMesh.renderOrder = 5;
registerPart(engraveMesh, new THREE.Vector3(2.6, Y_TRAIN_BRIDGE + 0.49, 1.7), 0.58, 31);

/* ---------------------------------------------------------------------------
 * Winding mechanism: stem, crown, setting lever
 * --------------------------------------------------------------------------- */

// Stem axis along x, at movement edge
const stemGeom = new THREE.CylinderGeometry(0.36, 0.36, 5.0, 20, 1);
stemGeom.rotateZ(Math.PI / 2); // cylinder axis y -> x
const stem = new THREE.Mesh(stemGeom, polishedSteel);
stem.name = 'stem';
stem.position.set(PLATE_RADIUS + 2.4, 3.15, 0.0);
stem.castShadow = true;
stem.receiveShadow = true;
registerPart(stem, new THREE.Vector3(PLATE_RADIUS + 2.4, 3.15, 0.0), 0.6, 32);

// Crown: knurled knob around the stem axis
const crownShape = buildGearShape({
  teeth: 26,
  radius: 2.0,
  module: 0.15,
  thickness: 1.35,
  toothFraction: 0.38,
  holeRadius: 0.55,
});
const crownGeom = new THREE.ExtrudeGeometry(crownShape, {
  depth: 1.35,
  bevelEnabled: true,
  bevelSize: 0.04,
  bevelThickness: 0.04,
  bevelSegments: 2,
  curveSegments: 10,
});
crownGeom.translate(0, 0, -1.35 / 2);
crownGeom.rotateZ(Math.PI / 2); // extrude axis becomes x
const crown = new THREE.Mesh(crownGeom, polishedSteel);
crown.name = 'crown';
crown.position.set(PLATE_RADIUS + 4.6, 3.15, 0.0);
crown.castShadow = true;
crown.receiveShadow = true;
registerPart(crown, new THREE.Vector3(PLATE_RADIUS + 4.6, 3.15, 0.0), 0.8, 33);

// Setting lever: small arm on the winding mechanism rail
const settingLeverShape = new THREE.Shape();
settingLeverShape.moveTo(0, 0);
settingLeverShape.lineTo(1.4, 0.20);
settingLeverShape.lineTo(2.2, 0.85);
settingLeverShape.lineTo(2.0, 1.4);
settingLeverShape.lineTo(0.8, 0.95);
settingLeverShape.lineTo(0.0, 0.55);
settingLeverShape.closePath();
const settingLeverGeom = buildExtrudedHorizontal(settingLeverShape, 0.46, 0.02, 0.02, 2);
const settingLever = new THREE.Mesh(settingLeverGeom, polishedSteel);
settingLever.name = 'setting_lever';
settingLever.position.set(PLATE_RADIUS - 3.8, 5.95, 0.9);
settingLever.castShadow = true;
settingLever.receiveShadow = true;
registerPart(settingLever, new THREE.Vector3(PLATE_RADIUS - 3.8, 5.95, 0.9), 0.62, 34);

/* ---------------------------------------------------------------------------
 * 17 jewels at pivots, each with a golden chaton
 * --------------------------------------------------------------------------- */

type JewelSpec = {
  x: number;
  z: number;
  y: number;
  radius: number;
  thickness: number;
};

const jewelSpecs: JewelSpec[] = [
  // barrel arbor: plate-side and bridge-side
  { x: AX_B.x, z: AX_B.y, y: Y_BARREL_BRIDGE + 0.48, radius: 0.86, thickness: 0.38 },
  { x: AX_B.x, z: AX_B.y, y: Y_BARREL_FLOOR + 0.18, radius: 0.60, thickness: 0.30 },
  // center wheel pivots (bridge top + lower side)
  { x: AX_C.x, z: AX_C.y, y: Y_TRAIN_BRIDGE + 0.50, radius: 0.82, thickness: 0.38 },
  { x: AX_C.x, z: AX_C.y, y: Y_CENTER_WHEEL - 0.36, radius: 0.58, thickness: 0.30 },
  // third wheel pivots
  { x: AX_T.x, z: AX_T.y, y: Y_TRAIN_BRIDGE + 0.50, radius: 0.70, thickness: 0.38 },
  { x: AX_T.x, z: AX_T.y, y: Y_THIRD_WHEEL - 0.34, radius: 0.50, thickness: 0.30 },
  // fourth wheel pivots
  { x: AX_F.x, z: AX_F.y, y: Y_TRAIN_BRIDGE + 0.50, radius: 0.68, thickness: 0.38 },
  { x: AX_F.x, z: AX_F.y, y: Y_FOURTH_WHEEL - 0.34, radius: 0.50, thickness: 0.30 },
  // escape wheel pivots
  { x: AX_E.x, z: AX_E.y, y: Y_TRAIN_BRIDGE + 0.50, radius: 0.56, thickness: 0.36 },
  { x: AX_E.x, z: AX_E.y, y: Y_ESCAPE_WHEEL - 0.22, radius: 0.42, thickness: 0.30 },
  // pallet fork pivot
  { x: AX_PAL.x, z: AX_PAL.y, y: Y_PALLET_BRIDGE + 0.44, radius: 0.62, thickness: 0.36 },
  // balance pivots / cap jewels on cock
  { x: AX_BAL.x, z: AX_BAL.y, y: Y_BALANCE_COCK + 0.50, radius: 0.84, thickness: 0.42 },
  { x: AX_BAL.x, z: AX_BAL.y, y: Y_BALANCE_COCK + 0.50 - 0.16, radius: 0.64, thickness: 0.32 },
  // motion works pivots
  { x: AX_C.x, z: AX_C.y, y: Y_HOUR_WHEEL + 0.36, radius: 0.54, thickness: 0.32 }, // hour wheel/hands
  { x: AX_MIN.x, z: AX_MIN.y, y: Y_MIN_WHEEL + 0.34, radius: 0.48, thickness: 0.30 }, // minute wheel
  // cannon pinion / minute hand pivot jewel
  { x: AX_C.x, z: AX_C.y, y: Y_CANNON + 0.30, radius: 0.46, thickness: 0.30 },
  // seconds / fourth wheel axis top jewel near seconds hand
  { x: AX_F.x, z: AX_F.y, y: Y_SECONDS_HAND - 0.30, radius: 0.54, thickness: 0.30 },
];

const jewelMats: THREE.MeshPhysicalMaterial[] = [];
const chatonMats: THREE.MeshPhysicalMaterial[] = [];

for (let i = 0; i < jewelSpecs.length; i++) {
  const spec = jewelSpecs[i];
  const idx = i + 1;

  const jewelMesh = new THREE.Mesh(
    new THREE.CylinderGeometry(spec.radius, spec.radius, spec.thickness, 28, 1),
    rubyMaterial
  );
  jewelMesh.name = `jewel_${idx}`;
  jewelMesh.position.set(spec.x, spec.y, spec.z);
  jewelMesh.castShadow = false;
  jewelMesh.receiveShadow = true;
  registerPart(jewelMesh, new THREE.Vector3(spec.x, spec.y, spec.z), 0.38 + (idx % 5) * 0.02, 35 + idx);
  jewelMats.push(rubyMaterial as THREE.MeshPhysicalMaterial);

  // golden chaton ring around jewel
  const chatonGeom = new THREE.CylinderGeometry(
    spec.radius + 0.26,
    spec.radius + 0.26,
    Math.max(0.16, spec.thickness * 0.62),
    28,
    1
  );
  const chatonMesh = new THREE.Mesh(chatonGeom, goldChatonMaterial);
  chatonMesh.name = `jewel_${idx}_chaton`;
  chatonMesh.position.set(spec.x, spec.y - spec.thickness * 0.28, spec.z);
  chatonMesh.castShadow = false;
  chatonMesh.receiveShadow = true;
  registerPart(chatonMesh, new THREE.Vector3(spec.x, spec.y - spec.thickness * 0.28, spec.z), 0.36, 60 + idx);
  chatonMats.push(goldChatonMaterial as THREE.MeshPhysicalMaterial);
}

/* ---------------------------------------------------------------------------
 * Heat-blued screws with slotted heads
 * --------------------------------------------------------------------------- */

type ScrewSpec = {
  x: number;
  z: number;
  y: number;
};

const screwSpecs: ScrewSpec[] = [
  { x: AX_B.x - 3.0, z: AX_B.y + 2.5, y: Y_BARREL_BRIDGE + 0.44 },
  { x: AX_B.x + 1.8, z: AX_B.y - 1.2, y: Y_BARREL_BRIDGE + 0.44 },
  { x: AX_C.x - 2.2, z: AX_C.y + 2.0, y: Y_TRAIN_BRIDGE + 0.44 },
  { x: AX_T.x + 1.8, z: AX_T.y - 1.3, y: Y_TRAIN_BRIDGE + 0.44 },
  { x: AX_F.x + 1.4, z: AX_F.y - 1.2, y: Y_TRAIN_BRIDGE + 0.44 },
  { x: AX_E.x - 1.5, z: AX_E.y + 1.4, y: Y_TRAIN_BRIDGE + 0.44 },
  { x: AX_BAL.x - 2.0, z: AX_BAL.y + 1.8, y: Y_BALANCE_COCK + 0.46 },
  { x: AX_BAL.x + 2.2, z: AX_BAL.y - 1.6, y: Y_BALANCE_COCK + 0.46 },
  { x: AX_PAL.x + 0.9, z: AX_PAL.y - 0.9, y: Y_PALLET_BRIDGE + 0.34 },
];

const screwMeshes: THREE.Mesh[] = [];
for (let i = 0; i < screwSpecs.length; i++) {
  const spec = screwSpecs[i];
  const idx = i + 1;

  const screwHead = new THREE.Mesh(
    new THREE.CylinderGeometry(0.82, 0.82, 0.34, 22, 1),
    bluedSteel
  );
  screwHead.name = `screw_${idx}`;
  screwHead.position.set(spec.x, spec.y, spec.z);
  screwHead.castShadow = true;
  screwHead.receiveShadow = true;
  registerPart(screwHead, new THREE.Vector3(spec.x, spec.y, spec.z), 0.55, 70 + idx);

  const slot = new THREE.Mesh(
    new THREE.BoxGeometry(1.45, 0.08, 0.28),
    darkSlotMaterial
  );
  slot.name = `screw_${idx}_slot`;
  slot.position.set(0, 0.17, 0);
  slot.rotation.y = (idx * 0.73) % Math.PI;
  slot.castShadow = false;
  slot.receiveShadow = false;
  screwHead.add(slot);
  screwMeshes.push(screwHead);
}

/* ---------------------------------------------------------------------------
 * Labels near main parts (canvas textures, sprites)
 * --------------------------------------------------------------------------- */

type LabelSpec = {
  name: string;
  text: string;
  x: number;
  y: number;
  z: number;
  scale: number;
};

const labelSpecs: LabelSpec[] = [
  { name: 'label_barrel', text: 'barrel / mainspring', x: AX_B.x, y: 7.2, z: AX_B.y + 4.2, scale: 3.4 },
  { name: 'label_center', text: 'center wheel', x: AX_C.x + 3.2, y: 7.4, z: AX_C.y + 3.6, scale: 3.0 },
  { name: 'label_third', text: 'third wheel', x: AX_T.x - 0.6, y: 7.0, z: AX_T.y + 4.4, scale: 2.9 },
  { name: 'label_fourth', text: 'fourth wheel / seconds', x: AX_F.x - 1.4, y: 7.1, z: AX_F.y - 4.6, scale: 3.0 },
  { name: 'label_escape', text: 'escape wheel 15 teeth', x: AX_E.x - 0.8, y: 7.2, z: AX_E.y - 4.0, scale: 3.2 },
  { name: 'label_pallet', text: 'pallet fork', x: AX_PAL.x - 1.0, y: 6.6, z: AX_PAL.y + 3.8, scale: 2.4 },
  { name: 'label_balance', text: 'balance wheel', x: AX_BAL.x - 2.0, y: 6.8, z: AX_BAL.y - 4.4, scale: 2.9 },
  { name: 'label_hairspring', text: 'hairspring', x: AX_BAL.x + 0.2, y: 6.0, z: AX_BAL.y + 4.2, scale: 2.4 },
];

for (const ls of labelSpecs) {
  const canvas = createLabelCanvas(ls.text);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.needsUpdate = true;

  const mat = new THREE.SpriteMaterial({
    map: tex,
    transparent: true,
    depthWrite: false,
    toneMapped: true,
    opacity: 0.95,
  });
  const sprite = new THREE.Sprite(mat);
  sprite.name = ls.name;
  sprite.position.set(ls.x, ls.y, ls.z);
  sprite.scale.set(ls.scale, ls.scale * 0.34, 1);
  sprite.renderOrder = 9;
  scene.add(sprite);

  registerPart(sprite, new THREE.Vector3(ls.x, ls.y, ls.z), 0.7, 80 + parts.length);
}

/* ---------------------------------------------------------------------------
 * Post-processing: shallow depth of field (BokehPass) + ACES output
 * --------------------------------------------------------------------------- */

const composer = new EffectComposer(renderer);
const renderPass = new RenderPass(scene, camera);
composer.addPass(renderPass);

const bokehPass = new BokehPass(scene, camera, {
  focus: 22.0,
  aperture: 0.00012,
  maxblur: 0.006,
});
bokehPass.renderToScreen = false;
composer.addPass(bokehPass);

const outputPass = new OutputPass();
composer.addPass(outputPass);

/* ---------------------------------------------------------------------------
 * Watch simulation
 * --------------------------------------------------------------------------- */

const watch = {
  t: 0,
  paused: false,
  explodeFactor: 0,
  explodeTarget: 0,
  parts,
};

function state() {
  const t = watch.t;
  const k = Math.floor(5 * t); // beats at 5 Hz
  const tau = k / 5;          // train released time
  const balance = 1.2 * Math.PI * Math.sin(TWO_PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = -k * TWO_PI / 30;           // half tooth (12 deg) per beat
  const fourth = TWO_PI * tau / 60;          // one turn per minute
  const third = -fourth * fourthPinionLeaves / thirdTeeth;
  const center = TWO_PI * tau / 3600;        // one turn per hour
  const barrel = -center * centerPinionLeaves / barrelTeeth;
  const second = fourth;
  const minute = center;
  const hour = minute / 12;

  return {
    t,
    balance,
    pallet,
    escape,
    fourth,
    third,
    center,
    barrel,
    second,
    minute,
    hour,
  };
}

function reset(): void {
  watch.t = 0;
  watch.explodeFactor = 0;
  watch.explodeTarget = 0;
  applyExplosion(0);
  applyAngles(state());
}

function step(dt: number): void {
  if (!isFinite(dt) || dt <= 0) return;
  watch.t += dt;
}

function explode(f: number): void {
  const clamped = Math.min(1, Math.max(0, f));
  watch.explodeFactor = clamped;
  watch.explodeTarget = clamped;
  applyExplosion(clamped);
}

function applyExplosion(f: number): void {
  for (const rec of partRecords) {
    const displacement = rec.explodeDir.clone().multiplyScalar(f * 34 * rec.explodeMagnitude);
    rec.object.position.copy(rec.basePosition).add(displacement);
  }
}

/* ---------------------------------------------------------------------------
 * Rotation application
 * --------------------------------------------------------------------------- */

const WHEEL_ANGLE_PARTS: Array<{ object: THREE.Object3D; getAngle: (s: ReturnType<typeof state>) => number }> = [];

function addAnglePart(object: THREE.Object3D, getter: (s: ReturnType<typeof state>) => number): void {
  WHEEL_ANGLE_PARTS.push({ object, getAngle: getter });
}

addAnglePart(barrelMesh, s => s.barrel);
addAnglePart(barrelFloor, s => s.barrel);
addAnglePart(mainspring, s => s.barrel);
addAnglePart(arbor, s => s.barrel);
addAnglePart(arborCap, s => s.barrel);
addAnglePart(ratchet, s => s.barrel);

addAnglePart(centerPinion, s => s.center);
addAnglePart(centerWheel, s => s.center);
addAnglePart(thirdPinion, s => s.third);
addAnglePart(thirdWheel, s => s.third);
addAnglePart(fourthPinion, s => s.fourth);
addAnglePart(fourthWheel, s => s.fourth);
addAnglePart(escapePinion, s => s.escape);
addAnglePart(escapeWheel, s => s.escape);

addAnglePart(palletFork, s => s.pallet);
addAnglePart(balanceWheel, s => s.balance);

// motion works
addAnglePart(cannonPinion, s => s.center);
addAnglePart(minuteWheel, s => -s.center * cannonPinionLeaves / minuteWheelTeeth);
addAnglePart(minutePinion, s => -s.center * cannonPinionLeaves / minuteWheelTeeth);
addAnglePart(hourWheel, s => s.hour);
addAnglePart(minuteHand, s => s.minute);
addAnglePart(hourHand, s => s.hour);
addAnglePart(secondHand, s => s.second);

function applyAngles(s: ReturnType<typeof state>): void {
  for (const entry of WHEEL_ANGLE_PARTS) {
    entry.object.rotation.y = entry.getAngle(s);
  }

  // Hairspring breathes with balance: coils expand/contract symmetrically,
  // plus a slight rotation near the balance swing.
  const amplitude = 1.2 * Math.PI;
  const breath = Math.abs(s.balance / amplitude); // 0..1
  const breatheScale = 1.0 + 0.10 * breath;
  hairspring.scale.set(breatheScale, 1, breatheScale);
  hairspring.rotation.y = s.balance * 0.32;
}

/* ---------------------------------------------------------------------------
 * Watch API
 * --------------------------------------------------------------------------- */

(window as any).__watch = {
  parts,
  reset,
  step,
  state,
  paused: watch.paused,
  explode,
  get t(): number { return watch.t; },
  set paused(v: boolean) { watch.paused = v; },
  get pausedValue(): boolean { return watch.paused; },
};

(function attachWatchApi(): void {
  const api = (window as any).__watch;
  // Need paused property to reflect current watch.paused.
  Object.defineProperty(api, 'paused', {
    configurable: true,
    enumerable: true,
    get: () => watch.paused,
    set: (v: boolean) => { watch.paused = v; },
  });
})();

/* ---------------------------------------------------------------------------
 * UI: explode button + E key, minimal DOM overlay
 * --------------------------------------------------------------------------- */

const uiContainer = document.createElement('div');
uiContainer.style.position = 'fixed';
uiContainer.style.left = '12px';
uiContainer.style.bottom = '12px';
uiContainer.style.display = 'flex';
uiContainer.style.gap = '8px';
uiContainer.style.zIndex = '10';

const explodeButton = document.createElement('button');
explodeButton.textContent = 'Exploded view (E)';
explodeButton.style.padding = '8px 14px';
explodeButton.style.borderRadius = '8px';
explodeButton.style.background = 'rgba(18,24,34,0.85)';
explodeButton.style.color = '#cbd5e1';
explodeButton.style.border = '1px solid rgba(120,140,160,0.35)';
explodeButton.style.fontFamily = 'sans-serif';
explodeButton.style.fontSize = '13px';

const pauseButton = document.createElement('button');
pauseButton.textContent = 'Pause';
pauseButton.style.padding = '8px 14px';
pauseButton.style.borderRadius = '8px';
pauseButton.style.background = 'rgba(18,24,34,0.85)';
pauseButton.style.color = '#cbd5e1';
pauseButton.style.border = '1px solid rgba(120,140,160,0.35)';
pauseButton.style.fontFamily = 'sans-serif';
pauseButton.style.fontSize = '13px';

uiContainer.appendChild(explodeButton);
uiContainer.appendChild(pauseButton);
document.body.appendChild(uiContainer);

explodeButton.addEventListener('click', () => {
  const target = watch.explodeTarget > 0.5 ? 0 : 1;
  animateExplosionTo(target);
});
pauseButton.addEventListener('click', () => {
  watch.paused = !watch.paused;
  pauseButton.textContent = watch.paused ? 'Resume' : 'Pause';
});

window.addEventListener('keydown', (ev: KeyboardEvent) => {
  if (ev.key === 'e' || ev.key === 'E') {
    const target = watch.explodeTarget > 0.5 ? 0 : 1;
    animateExplosionTo(target);
  }
  if (ev.key === ' ' || ev.key === 'Space') {
    watch.paused = !watch.paused;
    pauseButton.textContent = watch.paused ? 'Resume' : 'Pause';
    ev.preventDefault();
  }
});

function animateExplosionTo(target: number): void {
  watch.explodeTarget = target;
}

/* ---------------------------------------------------------------------------
 * Resize handling
 * --------------------------------------------------------------------------- */

function onResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(w, h);
  composer.setSize(w, h);
  bokehPass.setSize(w, h);
}

window.addEventListener('resize', onResize);

/* ---------------------------------------------------------------------------
 * Render loop
 * --------------------------------------------------------------------------- */

const clock = new THREE.Clock();
let firstFrameRendered = false;

function renderLoop(): void {
  const delta = clock.getDelta();
  const safeDt = Math.min(delta, 1 / 30);

  if (!watch.paused) {
    step(safeDt);
  }

  // animate explosion when driven by E key / button
  const diff = watch.explodeTarget - watch.explodeFactor;
  if (Math.abs(diff) > 0.0001) {
    const rate = 1.6;
    const deltaStep = clamp((diff > 0 ? 1 : -1) * rate * Math.min(delta, 0.05), -Math.abs(diff), Math.abs(diff));
    watch.explodeFactor = clamp(watch.explodeFactor + deltaStep, 0, 1);
    applyExplosion(watch.explodeFactor);
  }

  applyAngles(state());
  controls.update();

  composer.render();

  if (!firstFrameRendered) {
    firstFrameRendered = true;
    (window as any).__ready = true;
    (window as any).__scene = scene;
    (window as any).__camera = camera;
    (window as any).__renderer = renderer;
  }
}

function clamp(v: number, lo: number, hi: number): number {
  return Math.max(lo, Math.min(hi, v));
}

renderer.setAnimationLoop(renderLoop);

/* Initialize assembled state immediately */
reset();
applyAngles(state());

```