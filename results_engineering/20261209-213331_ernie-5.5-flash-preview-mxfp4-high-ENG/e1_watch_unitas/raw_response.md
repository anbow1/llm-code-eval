```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

interface TrainData {
  teeth: number;
  pinion: number;
  radius: number;
  pinionRadius: number;
  wheel: THREE.Mesh;
  pinionMesh?: THREE.Mesh;
}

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

interface ExplodeItem {
  obj: THREE.Object3D;
  base: THREE.Vector3;
  dir: THREE.Vector3;
  amount: number;
}

const MODULE = 0.1;
const HAND_BASE = -Math.PI / 2;
const PALLET_X = 2.0;
const PALLET_Z = -5.8;

const AXIS = {
  centerX: 0.0,
  centerZ: 0.0,
  barrelX: 4.2,
  barrelZ: 0.0,
  thirdX: -4.5,
  thirdZ: 0.0,
  fourthX: -4.5,
  fourthZ: -4.25,
  escapeX: -0.1,
  escapeZ: -4.25,
  balanceX: 5.8,
  balanceZ: -8.0,
};

const parts: THREE.Object3D[] = [];
const usedNames = new Set<string>();
const explodeItems: ExplodeItem[] = [];

let explodeCurrent = 0;
let explodeTarget = 0;
let explodeAnimating = false;
let simTime = 0;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050608);

const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.1, 500);
camera.position.set(28.0, 34.0, 36.0);

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: "high-performance",
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const body = document.body;
if (body) {
  body.style.margin = "0";
  body.style.overflow = "hidden";
  body.style.background = "#050608";
  body.appendChild(renderer.domElement);
}
renderer.domElement.style.display = "block";
renderer.domElement.style.position = "fixed";
renderer.domElement.style.top = "0";
renderer.domElement.style.left = "0";
renderer.domElement.style.width = "100%";
renderer.domElement.style.height = "100%";

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2, -1.5);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 16;
controls.maxDistance = 110;
controls.minPolarAngle = 0.08;
controls.maxPolarAngle = Math.PI / 2.05;
controls.update();

const pmrem = new THREE.PMREMGenerator(renderer);
const roomEnvironment = new RoomEnvironment();
const envRT = pmrem.fromScene(roomEnvironment, 0.04);
scene.environment = envRT.texture;
pmrem.dispose();

const keyLight = new THREE.DirectionalLight(0xfff1dc, 3.2);
keyLight.position.set(20, 32, 22);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.left = -26;
keyLight.shadow.camera.right = 26;
keyLight.shadow.camera.top = 26;
keyLight.shadow.camera.bottom = -26;
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 110;
keyLight.shadow.bias = -0.0004;
keyLight.shadow.normalBias = 0.02;
keyLight.target.position.set(0, 0, -2);
scene.add(keyLight);
scene.add(keyLight.target);

const fillLight = new THREE.DirectionalLight(0xcad6ff, 1.25);
fillLight.position.set(-22, 14, 12);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffffff, 2.3);
rimLight.position.set(-8, 18, -28);
scene.add(rimLight);

function makeCanvasTexture(
  width: number,
  height: number,
  draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void,
  repeatX = 1,
  repeatY = repeatX
): THREE.CanvasTexture {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");
  if (!ctx) throw new Error("2D canvas context unavailable");
  draw(ctx, width, height);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.wrapS = THREE.RepeatWrapping;
  texture.wrapT = THREE.RepeatWrapping;
  texture.repeat.set(repeatX, repeatY);
  texture.anisotropy = 8;
  return texture;
}

const perlageTexture = makeCanvasTexture(
  512,
  512,
  (ctx, size) => {
    ctx.fillStyle = "#8a7a57";
    ctx.fillRect(0, 0, size, size);
    for (let y = -40; y < size + 40; y += 48) {
      const offset = Math.abs(Math.floor(y / 48)) % 2 === 0 ? 0 : 24;
      for (let x = -40; x < size + 40; x += 48) {
        const cx = x + offset;
        const gradient = ctx.createRadialGradient(cx, y, 2, cx, y, 30);
        gradient.addColorStop(0, "rgba(255, 240, 200, 0.48)");
        gradient.addColorStop(0.55, "rgba(190, 165, 110, 0.18)");
        gradient.addColorStop(1, "rgba(40, 35, 25, 0)");
        ctx.fillStyle = gradient;
        ctx.beginPath();
        ctx.arc(cx, y, 30, 0, Math.PI * 2);
        ctx.fill();
      }
    }
    ctx.globalAlpha = 0.08;
    for (let i = 0; i < 2200; i++) {
      const x = Math.random() * size;
      const y = Math.random() * size;
      ctx.fillStyle = i % 2 === 0 ? "#ffffff" : "#20180d";
      ctx.fillRect(x, y, 1, 1);
    }
    ctx.globalAlpha = 1;
  },
  4
);

const genevaTexture = makeCanvasTexture(
  512,
  512,
  (ctx, size) => {
    ctx.fillStyle = "#b8b0a2";
    ctx.fillRect(0, 0, size, size);
    ctx.save();
    ctx.translate(size / 2, size / 2);
    ctx.rotate(-Math.PI / 4);
    for (let i = -size; i < size * 2; i += 28) {
      const gradient = ctx.createLinearGradient(i, 0, i + 14, 0);
      gradient.addColorStop(0, "rgba(255, 255, 255, 0.68)");
      gradient.addColorStop(0.5, "rgba(190, 190, 190, 0.12)");
      gradient.addColorStop(1, "rgba(70, 70, 70, 0.34)");
      ctx.fillStyle = gradient;
      ctx.fillRect(i, -size, 14, size * 2);
    }
    ctx.restore();
    ctx.globalAlpha = 0.06;
    for (let i = 0; i < 2600; i++) {
      const x = Math.random() * size;
      const y = Math.random() * size;
      ctx.fillStyle = i % 2 === 0 ? "#ffffff" : "#111111";
      ctx.fillRect(x, y, 1, 1);
    }
    ctx.globalAlpha = 1;
  },
  2
);

const engravingTexture = makeCanvasTexture(
  1024,
  160,
  (ctx, w, h) => {
    ctx.clearRect(0, 0, w, h);
    ctx.fillStyle = "rgba(18, 14, 9, 0.95)";
    ctx.font = "700 46px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("UNITAS 6497 17 JEWELS SWISS MADE", w / 2, h / 2 + 2);
  },
  1
);

const brassMat = new THREE.MeshPhysicalMaterial({
  color: 0xc9a24a,
  metalness: 1.0,
  roughness: 0.28,
  clearcoat: 0.25,
  clearcoatRoughness: 0.3,
  envMapIntensity: 1.2,
});

const goldMat = new THREE.MeshPhysicalMaterial({
  color: 0xffcc66,
  metalness: 1.0,
  roughness: 0.18,
  clearcoat: 0.3,
  clearcoatRoughness: 0.18,
  envMapIntensity: 1.35,
});

const steelMat = new THREE.MeshPhysicalMaterial({
  color: 0xbcc2c8,
  metalness: 1.0,
  roughness: 0.2,
  clearcoat: 0.2,
  clearcoatRoughness: 0.2,
  envMapIntensity: 1.2,
});

const polishedSteelMat = new THREE.MeshPhysicalMaterial({
  color: 0xdde4e8,
  metalness: 1.0,
  roughness: 0.08,
  clearcoat: 0.35,
  clearcoatRoughness: 0.1,
  envMapIntensity: 1.45,
});

const bluedMat = new THREE.MeshPhysicalMaterial({
  color: 0x1a2a63,
  metalness: 0.9,
  roughness: 0.22,
  clearcoat: 0.45,
  clearcoatRoughness: 0.18,
  envMapIntensity: 1.2,
  side: THREE.DoubleSide,
});

const darkSteelMat = new THREE.MeshPhysicalMaterial({
  color: 0x101010,
  metalness: 0.7,
  roughness: 0.4,
  envMapIntensity: 0.8,
});

const rubyMat = new THREE.MeshPhysicalMaterial({
  color: 0xff1122,
  metalness: 0.0,
  roughness: 0.08,
  transmission: 0.55,
  thickness: 0.55,
  ior: 1.75,
  clearcoat: 1.0,
  clearcoatRoughness: 0.05,
  emissive: 0x330000,
  emissiveIntensity: 0.1,
  transparent: true,
  envMapIntensity: 1.4,
});

const plateSideMat = new THREE.MeshPhysicalMaterial({
  color: 0xb99a55,
  metalness: 1.0,
  roughness: 0.3,
  clearcoat: 0.2,
  envMapIntensity: 1.0,
});

const plateMat = new THREE.MeshPhysicalMaterial({
  map: perlageTexture,
  color: 0xffffff,
  metalness: 1.0,
  roughness: 0.32,
  clearcoat: 0.25,
  clearcoatRoughness: 0.32,
  envMapIntensity: 1.1,
});

const bridgeMat = new THREE.MeshPhysicalMaterial({
  map: genevaTexture,
  color: 0xffffff,
  metalness: 1.0,
  roughness: 0.22,
  clearcoat: 0.3,
  clearcoatRoughness: 0.22,
  envMapIntensity: 1.25,
});

const engravingMat = new THREE.MeshBasicMaterial({
  map: engravingTexture,
  transparent: true,
  depthWrite: false,
  side: THREE.DoubleSide,
});

function addPart(obj: THREE.Object3D): void {
  if (!obj.name) throw new Error("Object has no name");
  if (usedNames.has(obj.name)) throw new Error(`Duplicate part name: ${obj.name}`);
  usedNames.add(obj.name);
  parts.push(obj);
}

function addRootObject(
  obj: THREE.Object3D,
  dirOverride?: THREE.Vector3,
  amountOverride?: number
): void {
  scene.add(obj);
  addPart(obj);

  const base = obj.position.clone();
  let dir = new THREE.Vector3(base.x, 0, base.z);

  if (dirOverride) {
    dir.copy(dirOverride);
  } else if (dir.lengthSq() < 1e-8) {
    const a = explodeItems.length * 2.399963229728653;
    dir.set(Math.cos(a), 0, Math.sin(a));
  } else {
    dir.normalize();
    dir.y = base.y > 3 ? 0.8 : base.y > 0 ? 0.25 : -0.15;
    dir.normalize();
  }

  if (dir.lengthSq() < 1e-8) dir.set(0, 1, 0);
  const amount = amountOverride ?? 7 + Math.max(0, base.y) * 0.8;
  explodeItems.push({ obj, base, dir: dir.clone().normalize(), amount });
}

function createMesh(
  name: string,
  geometry: THREE.BufferGeometry,
  material: THREE.Material | THREE.Material[]
): THREE.Mesh {
  const mesh = new THREE.Mesh(geometry, material);
  mesh.name = name;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

function addChildMesh(
  parent: THREE.Object3D,
  name: string,
  geometry: THREE.BufferGeometry,
  material: THREE.Material | THREE.Material[]
): THREE.Mesh {
  const mesh = createMesh(name, geometry, material);
  parent.add(mesh);
  addPart(mesh);
  return mesh;
}

function circleHole(x: number, y: number, r: number): THREE.Path {
  const path = new THREE.Path();
  path.absarc(x, y, r, 0, Math.PI * 2, true);
  return path;
}

function gearShape(
  teeth: number,
  radius: number,
  holeRadius: number,
  windows: number
): THREE.Shape {
  const addendum = MODULE * 0.65;
  const dedendum = MODULE * 0.35;
  const root = Math.max(holeRadius + 0.04, radius - dedendum);
  const tip = radius + addendum;
  const shape = new THREE.Shape();
  const step = (Math.PI * 2) / teeth;

  for (let i = 0; i < teeth; i++) {
    const a0 = i * step;
    const a1 = a0 + step * 0.18;
    const a2 = a0 + step * 0.48;
    const a3 = a0 + step * 0.68;
    const a4 = a0 + step;

    if (i === 0) {
      shape.moveTo(root * Math.cos(a0), root * Math.sin(a0));
    } else {
      shape.lineTo(root * Math.cos(a0), root * Math.sin(a0));
    }
    shape.lineTo(tip * Math.cos(a1), tip * Math.sin(a1));
    shape.lineTo(tip * Math.cos(a2), tip * Math.sin(a2));
    shape.lineTo(root * Math.cos(a3), root * Math.sin(a3));
    shape.lineTo(root * Math.cos(a4), root * Math.sin(a4));
  }

  shape.closePath();

  if (holeRadius > 0) {
    shape.holes.push(circleHole(0, 0, holeRadius));
  }

  if (windows > 0) {
    const centerR = radius * 0.56;
    const winR = Math.min(
      radius * 0.2,
      Math.max(0.04, (radius - holeRadius) * 0.28)
    );
    for (let w = 0; w < windows; w++) {
      const a = (w + 0.5) * ((Math.PI * 2) / windows);
      shape.holes.push(
        circleHole(Math.cos(a) * centerR, Math.sin(a) * centerR, winR)
      );
    }
  }

  return shape;
}

function createGearMesh(
  name: string,
  teeth: number,
  radius: number,
  thickness: number,
  material: THREE.Material,
  windows: number,
  holeRadius: number
): THREE.Mesh {
  const shape = gearShape(teeth, radius, holeRadius, windows);
  const geometry = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelSegments: 1,
    steps: 1,
    bevelSize: 0.006,
    bevelThickness: 0.006,
    curveSegments: 16,
  });
  geometry.rotateX(-Math.PI / 2);
  return createMesh(name, geometry, material);
}

function extrudeHorizontal(
  shape: THREE.Shape,
  thickness: number,
  bevelSize = 0.05,
  bevelSegments = 2
): THREE.ExtrudeGeometry {
  const geometry = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: bevelSize > 0,
    bevelSegments,
    steps: 1,
    bevelSize,
    bevelThickness: bevelSize,
    curveSegments: 24,
  });
  geometry.rotateX(-Math.PI / 2);
  return geometry;
}

function roundedRectShape(
  cx: number,
  cz: number,
  width: number,
  depth: number,
  radius: number
): THREE.Shape {
  const x1 = cx - width / 2;
  const x2 = cx + width / 2;
  const z1 = cz - depth / 2;
  const z2 = cz + depth / 2;
  const y1 = -z2;
  const y2 = -z1;
  const r = Math.min(radius, width / 2, depth / 2);
  const shape = new THREE.Shape();

  shape.moveTo(x1 + r, y1);
  shape.lineTo(x2 - r, y1);
  shape.quadraticCurveTo(x2, y1, x2, y1 + r);
  shape.lineTo(x2, y2 - r);
  shape.quadraticCurveTo(x2, y2, x2 - r, y2);
  shape.lineTo(x1 + r, y2);
  shape.quadraticCurveTo(x1, y2, x1, y2 - r);
  shape.lineTo(x1, y1 + r);
  shape.quadraticCurveTo(x1, y1, x1 + r, y1);
  shape.closePath();
  return shape;
}

function addHole(shape: THREE.Shape, x: number, z: number, r: number): void {
  shape.holes.push(circleHole(x, -z, r));
}

function createSpiralGeometry(
  inner: number,
  outer: number,
  turns: number,
  width: number,
  segments: number
): THREE.BufferGeometry {
  const positions = new Float32Array((segments + 1) * 2 * 3);
  const indices: number[] = [];

  for (let i = 0; i <= segments; i++) {
    const u = i / segments;
    const angle = u * turns * Math.PI * 2;
    const radius = inner + (outer - inner) * u;
    const r1 = Math.max(0.005, radius - width / 2);
    const r2 = radius + width / 2;
    const c = Math.cos(angle);
    const s = Math.sin(angle);

    positions[i * 6 + 0] = r1 * c;
    positions[i * 6 + 1] = 0;
    positions[i * 6 + 2] = r1 * s;
    positions[i * 6 + 3] = r2 * c;
    positions[i * 6 + 4] = 0;
    positions[i * 6 + 5] = r2 * s;

    if (i < segments) {
      const a = i * 2;
      const b = a + 1;
      const c2 = a + 2;
      const d = a + 3;
      indices.push(a, b, c2, b, d, c2);
    }
  }

  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.BufferAttribute(positions, 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  return geometry;
}

function makeLabel(text: string, x: number, y: number, z: number, scale = 3.4): void {
  const canvas = document.createElement("canvas");
  canvas.width = 512;
  canvas.height = 96;
  const ctx = canvas.getContext("2d");
  if (!ctx) throw new Error("2D canvas context unavailable");

  ctx.fillStyle = "rgba(0, 0, 0, 0.65)";
  ctx.fillRect(0, 0, 512, 96);
  ctx.fillStyle = "#f5e7c2";
  ctx.font = "600 34px sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(text, 256, 48);

  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  const material = new THREE.SpriteMaterial({
    map: texture,
    transparent: true,
    depthTest: false,
    depthWrite: false,
  });
  const sprite = new THREE.Sprite(material);
  sprite.name = `label_${text.toLowerCase().replace(/[^a-z0-9]+/g, "_")}`;
  sprite.position.set(x, y, z);
  sprite.scale.set(scale, scale * (96 / 512), 1);
  sprite.renderOrder = 999;
  scene.add(sprite);
}

function makeScrew(
  name: string,
  x: number,
  y: number,
  z: number,
  radius = 0.55
): void {
  const head = createMesh(
    name,
    new THREE.CylinderGeometry(radius, radius, 0.18, 20),
    bluedMat
  );
  head.position.set(x, y, z);
  addRootObject(head);

  const slot = createMesh(
    `${name}_slot`,
    new THREE.BoxGeometry(radius * 1.7, 0.035, radius * 0.3),
    darkSteelMat
  );
  slot.position.set(x, y + 0.095, z);
  slot.rotation.y = 0.4;
  addRootObject(slot);
}

function makeJewel(index: number, x: number, y: number, z: number): void {
  const ruby = createMesh(
    `jewel_${index}`,
    new THREE.CylinderGeometry(0.24, 0.24, 0.14, 16),
    rubyMat
  );
  ruby.position.set(x, y, z);
  addRootObject(ruby);

  const chaton = createMesh(
    `chaton_${index}`,
    new THREE.TorusGeometry(0.36, 0.09, 8, 24),
    goldMat
  );
  chaton.rotation.x = Math.PI / 2;
  chaton.position.set(x, y + 0.08, z);
  addRootObject(chaton);
}

function createTrain(
  key: string,
  wheelName: string,
  teeth: number,
  leaves: number,
  x: number,
  z: number,
  wheelLayer: number,
  pinionLayer: number,
  withPinion: boolean
): TrainData {
  const radius = (MODULE * teeth) / 2;
  const pinionRadius = (MODULE * leaves) / 2;

  const wheel = createGearMesh(
    wheelName,
    teeth,
    radius,
    0.32,
    steelMat,
    5,
    Math.min(0.45, pinionRadius * 0.7)
  );
  wheel.position.set(x, wheelLayer, z);
  wheel.userData = { teeth, pinion: leaves, radius, pinionRadius };
  addRootObject(wheel);

  let pinionMesh: THREE.Mesh | undefined;
  if (withPinion) {
    pinionMesh = createGearMesh(
      `${key}_pinion`,
      leaves,
      pinionRadius,
      0.34,
      polishedSteelMat,
      0,
      Math.min(0.16, pinionRadius * 0.3)
    );
    pinionMesh.position.set(x, pinionLayer, z);
    pinionMesh.userData = {
      teeth: leaves,
      pinion: leaves,
      radius: pinionRadius,
      pinionRadius,
    };
    addRootObject(pinionMesh);
  }

  return {
    teeth,
    pinion: leaves,
    radius,
    pinionRadius,
    wheel,
    pinionMesh,
  };
}

const mainPlate = createMesh(
  "main_plate",
  new THREE.CylinderGeometry(17.5, 17.5, 1.2, 128, 1, false),
  [plateSideMat, plateMat, plateSideMat]
);
mainPlate.position.set(0, -0.6, 0);
addRootObject(mainPlate, new THREE.Vector3(0, -1, 0), 9);

const plateRim = createMesh(
  "plate_rim",
  new THREE.TorusGeometry(17.45, 0.18, 8, 128),
  brassMat
);
plateRim.rotation.x = Math.PI / 2;
plateRim.position.set(0, 0.02, 0);
addRootObject(plateRim);

const barrelData = createTrain(
  "barrel",
  "mainspring_barrel",
  72,
  0,
  AXIS.barrelX,
  AXIS.barrelZ,
  0.35,
  0.35,
  false
);

const centerData = createTrain(
  "center",
  "center_wheel",
  80,
  12,
  AXIS.centerX,
  AXIS.centerZ,
  1.15,
  0.35,
  true
);

const thirdData = createTrain(
  "third",
  "third_wheel",
  75,
  10,
  AXIS.thirdX,
  AXIS.thirdZ,
  1.95,
  1.15,
  true
);

const fourthData = createTrain(
  "fourth",
  "fourth_wheel",
  80,
  10,
  AXIS.fourthX,
  AXIS.fourthZ,
  2.75,
  1.95,
  true
);

const escapeData = createTrain(
  "escape",
  "escape_wheel",
  15,
  8,
  AXIS.escapeX,
  AXIS.escapeZ,
  3.55,
  2.75,
  true
);

const barrelDrum = createMesh(
  "barrel_drum",
  new THREE.CylinderGeometry(3.15, 3.15, 0.75, 64, 1, true),
  steelMat
);
barrelDrum.position.set(AXIS.barrelX, 0.8, AXIS.barrelZ);
addRootObject(barrelDrum);

const mainspring = createMesh(
  "mainspring",
  createSpiralGeometry(0.75, 2.9, 5, 0.12, 240),
  bluedMat
);
mainspring.position.set(AXIS.barrelX, 0.85, AXIS.barrelZ);
addRootObject(mainspring);

const arbor = createMesh(
  "arbor",
  new THREE.CylinderGeometry(0.35, 0.35, 5.9, 20),
  polishedSteelMat
);
arbor.position.set(AXIS.barrelX, 2.95, AXIS.barrelZ);
addRootObject(arbor);

const cannonPinion = createMesh(
  "cannon_pinion",
  new THREE.ExtrudeGeometry(
    (() => {
      const s = new THREE.Shape();
      const teeth = 12;
      const radius = 0.6;
      const root = 0.44;
      const tip = 0.68;
      const step = (Math.PI * 2) / teeth;
      for (let i = 0; i < teeth; i++) {
        const a0 = i * step;
        const a1 = a0 + step * 0.2;
        const a2 = a0 + step * 0.5;
        const a3 = a0 + step * 0.7;
        const a4 = a0 + step;
        if (i === 0) s.moveTo(root * Math.cos(a0), root * Math.sin(a0));
        else s.lineTo(root * Math.cos(a0), root * Math.sin(a0));
        s.lineTo(tip * Math.cos(a1), tip * Math.sin(a1));
        s.lineTo(tip * Math.cos(a2), tip * Math.sin(a2));
        s.lineTo(root * Math.cos(a3), root * Math.sin(a3));
        s.lineTo(root * Math.cos(a4), root * Math.sin(a4));
      }
      s.closePath();
      s.holes.push(circleHole(0, 0, 0.15));
      return s;
    })(),
    {
      depth: 0.35,
      bevelEnabled: true,
      bevelSegments: 1,
      steps: 1,
      bevelSize: 0.006,
      bevelThickness: 0.006,
      curveSegments: 12,
    }
  ),
  polishedSteelMat
);
cannonPinion.geometry.rotateX(-Math.PI / 2);
cannonPinion.position.set(0, 5.45, 0);
addRootObject(cannonPinion);

const minuteWheel = createGearMesh(
  "minute_wheel",
  36,
  1.8,
  0.24,
  steelMat,
  5,
  0.35
);
minuteWheel.position.set(3.0, 5.25, 2.0);
addRootObject(minuteWheel);

const hourWheel = createGearMesh(
  "hour_wheel",
  40,
  2.0,
  0.24,
  steelMat,
  5,
  1.25
);
hourWheel.position.set(0, 5.75, 0);
addRootObject(hourWheel);

function handGeometry(length: number, width: number, tail: number): THREE.ExtrudeGeometry {
  const shape = new THREE.Shape();
  shape.moveTo(-tail, -width * 0.5);
  shape.lineTo(length * 0.72, -width * 0.22);
  shape.lineTo(length, 0);
  shape.lineTo(length * 0.72, width * 0.22);
  shape.lineTo(-tail, width * 0.5);
  shape.lineTo(-tail * 0.2, width * 0.25);
  shape.closePath();
  return extrudeHorizontal(shape, 0.06, 0.006, 1);
}

const minuteHand = createMesh(
  "minute_hand",
  handGeometry(8.0, 0.28, 0.8),
  bluedMat
);
minuteHand.position.set(0, 6.15, 0);
addRootObject(minuteHand);

const hourHand = createMesh(
  "hour_hand",
  handGeometry(6.0, 0.38, 0.9),
  bluedMat
);
hourHand.position.set(0, 6.45, 0);
addRootObject(hourHand);

const secondHand = createMesh(
  "second_hand",
  handGeometry(4.2, 0.09, 0.5),
  bluedMat
);
secondHand.position.set(AXIS.fourthX, 6.0, AXIS.fourthZ);
addRootObject(secondHand);

const palletForkAssembly = new THREE.Group();
palletForkAssembly.name = "pallet_fork_assembly";
palletForkAssembly.position.set(PALLET_X, 4.55, PALLET_Z);
addRootObject(palletForkAssembly);

const forkShape = new THREE.Shape();
forkShape.moveTo(0, -0.2);
forkShape.lineTo(1.8, -0.2);
forkShape.lineTo(2.2, -0.55);
forkShape.lineTo(2.2, -0.22);
forkShape.lineTo(2.9, -0.22);
forkShape.lineTo(2.9, 0.22);
forkShape.lineTo(2.2, 0.22);
forkShape.lineTo(2.2, 0.55);
forkShape.lineTo(1.8, 0.2);
forkShape.lineTo(0, 0.2);
forkShape.closePath();

const palletFork = addChildMesh(
  palletForkAssembly,
  "pallet_fork",
  extrudeHorizontal(forkShape, 0.18, 0.008, 1),
  steelMat
);
palletFork.position.y = 0;

const palletStone1 = addChildMesh(
  palletForkAssembly,
  "pallet_stone_1",
  new THREE.BoxGeometry(0.35, 0.18, 0.22),
  rubyMat
);
palletStone1.position.set(2.45, 0.18, -0.35);

const palletStone2 = addChildMesh(
  palletForkAssembly,
  "pallet_stone_2",
  new THREE.BoxGeometry(0.35, 0.18, 0.22),
  rubyMat
);
palletStone2.position.set(2.45, 0.18, 0.35);

const balanceGroup = new THREE.Group();
balanceGroup.name = "balance_assembly";
balanceGroup.position.set(AXIS.balanceX, 0, AXIS.balanceZ);
addRootObject(balanceGroup);

const balanceWheel = addChildMesh(
  balanceGroup,
  "balance_wheel",
  new THREE.TorusGeometry(4.0, 0.22, 12, 80),
  brassMat
);
balanceWheel.rotation.x = Math.PI / 2;
balanceWheel.position.y = 3.9;

const balanceSpokeX = addChildMesh(
  balanceGroup,
  "balance_spoke_x",
  new THREE.BoxGeometry(7.8, 0.1, 0.14),
  brassMat
);
balanceSpokeX.position.y = 3.9;

const balanceSpokeZ = addChildMesh(
  balanceGroup,
  "balance_spoke_z",
  new THREE.BoxGeometry(0.14, 0.1, 7.8),
  brassMat
);
balanceSpokeZ.position.y = 3.9;

for (let i = 0; i < 6; i++) {
  const a = (i * Math.PI * 2) / 6;
  const screw = addChildMesh(
    balanceGroup,
    `balance_screw_${i + 1}`,
    new THREE.CylinderGeometry(0.18, 0.18, 0.3, 12),
    polishedSteelMat
  );
  screw.position.set(Math.cos(a) * 4.0, 3.9, Math.sin(a) * 4.0);
}

const balanceStaff = addChildMesh(
  balanceGroup,
  "balance_staff",
  new THREE.CylinderGeometry(0.22, 0.22, 1.8, 16),
  polishedSteelMat
);
balanceStaff.position.y = 4.2;

const hairspringInner = 0.55;
const hairspringOuter = 2.8;
const hairspringTurns = 8;
const hairspringSegments = 360;
const hairspringWidth = 0.035;

const hairspringGeometry = createSpiralGeometry(
  hairspringInner,
  hairspringOuter,
  hairspringTurns,
  hairspringWidth,
  hairspringSegments
);

const hairspring = createMesh("hairspring", hairspringGeometry, bluedMat);
hairspring.position.set(AXIS.balanceX, 4.9, AXIS.balanceZ);
addRootObject(hairspring);

const stud = createMesh(
  "stud",
  new THREE.BoxGeometry(0.7, 0.4, 0.7),
  goldMat
);
stud.position.set(AXIS.balanceX + 2.8, 6.0, AXIS.balanceZ);
addRootObject(stud);

const studPin = createMesh(
  "stud_pin",
  new THREE.CylinderGeometry(0.12, 0.12, 1.4, 12),
  polishedSteelMat
);
studPin.position.set(AXIS.balanceX + 2.8, 5.3, AXIS.balanceZ);
addRootObject(studPin);

const trainBridge1Shape = roundedRectShape(-2.25, 0, 6.0, 1.8, 0.7);
addHole(trainBridge1Shape, AXIS.centerX, AXIS.centerZ, 0.8);
addHole(trainBridge1Shape, AXIS.thirdX, AXIS.thirdZ, 0.8);
const trainBridge1 = createMesh(
  "train_bridge_1",
  extrudeHorizontal(trainBridge1Shape, 0.5, 0.05, 2),
  bridgeMat
);
trainBridge1.position.y = 4.65;
addRootObject(trainBridge1);

const trainBridge2Shape = roundedRectShape(-4.5, -2.125, 1.8, 5.8, 0.7);
addHole(trainBridge2Shape, AXIS.thirdX, AXIS.thirdZ, 0.8);
addHole(trainBridge2Shape, AXIS.fourthX, AXIS.fourthZ, 0.8);
const trainBridge2 = createMesh(
  "train_bridge_2",
  extrudeHorizontal(trainBridge2Shape, 0.5, 0.05, 2),
  bridgeMat
);
trainBridge2.position.y = 4.65;
addRootObject(trainBridge2);

const trainBridge3Shape = roundedRectShape(-2.3, -4.25, 5.2, 1.8, 0.7);
addHole(trainBridge3Shape, AXIS.fourthX, AXIS.fourthZ, 0.8);
addHole(trainBridge3Shape, AXIS.escapeX, AXIS.escapeZ, 0.8);
const trainBridge3 = createMesh(
  "train_bridge_3",
  extrudeHorizontal(trainBridge3Shape, 0.5, 0.05, 2),
  bridgeMat
);
trainBridge3.position.y = 4.65;
addRootObject(trainBridge3);

const barrelBridgeShape = roundedRectShape(4.2, 0, 5.2, 5.2, 1.4);
addHole(barrelBridgeShape, AXIS.barrelX, AXIS.barrelZ, 0.9);
const barrelBridge = createMesh(
  "barrel_bridge",
  extrudeHorizontal(barrelBridgeShape, 0.5, 0.05, 2),
  bridgeMat
);
barrelBridge.position.y = 5.8;
addRootObject(barrelBridge);

const palletBridgeShape = roundedRectShape(2.0, -5.8, 2.6, 1.4, 0.4);
addHole(palletBridgeShape, PALLET_X, PALLET_Z, 0.35);
const palletBridge = createMesh(
  "pallet_bridge",
  extrudeHorizontal(palletBridgeShape, 0.4, 0.04, 2),
  bridgeMat
);
palletBridge.position.y = 4.95;
addRootObject(palletBridge);

const balanceCockShape = roundedRectShape(
  AXIS.balanceX,
  AXIS.balanceZ - 1.0,
  1.8,
  7.5,
  0.8
);
addHole(balanceCockShape, AXIS.balanceX, AXIS.balanceZ, 0.75);
const balanceCock = createMesh(
  "balance_cock",
  extrudeHorizontal(balanceCockShape, 0.5, 0.05, 2),
  bridgeMat
);
balanceCock.position.y = 7.2;
addRootObject(balanceCock);

const bridgeEngraving = createMesh(
  "bridge_engraving",
  new THREE.PlaneGeometry(7.0, 1.0),
  engravingMat
);
bridgeEngraving.rotation.x = -Math.PI / 2;
bridgeEngraving.position.set(-2.25, 5.16, 0);
addRootObject(bridgeEngraving);

const crown = createMesh(
  "crown",
  new THREE.CylinderGeometry(2.0, 2.0, 3.0, 32),
  polishedSteelMat
);
crown.rotation.z = Math.PI / 2;
crown.position.set(20.0, 1.2, 0);
addRootObject(crown);

for (let i = 0; i < 16; i++) {
  const a = (i * Math.PI * 2) / 16;
  const flute = createMesh(
    `crown_flute_${i + 1}`,
    new THREE.BoxGeometry(2.6, 0.18, 0.18),
    steelMat
  );
  flute.position.set(
    20.0,
    1.2 + Math.cos(a) * 2.0,
    Math.sin(a) * 2.0
  );
  addRootObject(flute);
}

const stem = createMesh(
  "stem",
  new THREE.CylinderGeometry(0.35, 0.35, 8.0, 16),
  polishedSteelMat
);
stem.rotation.z = Math.PI / 2;
stem.position.set(16.0, 1.2, 0);
addRootObject(stem);

const settingLever = createMesh(
  "setting_lever",
  new THREE.BoxGeometry(2.2, 0.3, 0.7),
  steelMat
);
settingLever.position.set(13.0, 1.1, 0.8);
settingLever.rotation.y = 0.2;
addRootObject(settingLever);

const click = createMesh(
  "click",
  new THREE.BoxGeometry(1.9, 0.22, 0.5),
  steelMat
);
click.position.set(6.8, 6.55, 0.6);
click.rotation.y = -0.5;
addRootObject(click);

const ratchetWheel = createGearMesh(
  "ratchet_wheel",
  40,
  2.0,
  0.25,
  steelMat,
  5,
  0.3
);
ratchetWheel.position.set(AXIS.barrelX, 6.5, AXIS.barrelZ);
addRootObject(ratchetWheel);

const jewelPositions: [number, number, number][] = [
  [0, 5.25, 0],
  [-4.5, 5.25, 0],
  [-4.5, 5.25, -4.25],
  [-0.1, 5.25, -4.25],
  [5.8, 7.75, -8.0],
  [4.2, 6.4, 0],
  [2.0, 5.4, -5.8],
  [0, 0.35, 0],
  [-4.5, 0.35, 0],
  [-4.5, 0.35, -4.25],
  [-0.1, 0.35, -4.25],
  [5.8, 1.0, -8.0],
  [4.2, 0.75, 0],
  [0, 5.65, 0],
  [3.0, 5.55, 2.0],
  [13.0, 1.5, 0.8],
  [6.8, 6.7, 0.6],
];

jewelPositions.forEach((position, index) => {
  makeJewel(index + 1, position[0], position[1], position[2]);
});

makeScrew("screw_1", -1.8, 5.2, 0.8, 0.55);
makeScrew("screw_2", -6.0, 5.2, 0.0, 0.55);
makeScrew("screw_3", -4.5, 5.2, -2.1, 0.55);
makeScrew("screw_4", -2.3, 5.2, -4.8, 0.55);
makeScrew("screw_5", 4.2, 6.35, 1.8, 0.6);
makeScrew("screw_6", 6.8, 7.75, -6.5, 0.55);
makeScrew("screw_7", 1.0, 5.45, -5.0, 0.5);
makeScrew("screw_8", 13.2, 1.8, 0.2, 0.5);
makeScrew("screw_9", -2.0, 5.2, 1.8, 0.5);
makeScrew("screw_10", 0.5, 5.4, -2.0, 0.5);

makeLabel("BARREL", 4.2, 8.2, 0, 3.1);
makeLabel("CENTER", 0, 8.2, 0, 3.1);
makeLabel("THIRD", -4.5, 8.2, 0, 3.1);
makeLabel("FOURTH", -4.5, 8.2, -4.25, 3.1);
makeLabel("ESCAPE", -0.1, 8.2, -4.25, 3.1);
makeLabel("BALANCE", 5.8, 8.8, -8.0, 3.2);
makeLabel("CROWN", 20, 4.0, 0, 2.7);
makeLabel("MAIN PLATE", 0, -1.2, 12, 4.0);
makeLabel("PALLET", 2.0, 5.8, -5.8, 2.8);
makeLabel("HAIRSPRING", 5.8, 6.2, -8.0, 2.8);

const trainRotators: {
  wheel: THREE.Mesh;
  pinion?: THREE.Mesh;
  angle: (s: WatchState) => number;
}[] = [
  { wheel: barrelData.wheel, angle: (s) => s.barrel },
  {
    wheel: centerData.wheel,
    pinion: centerData.pinionMesh,
    angle: (s) => s.center,
  },
  {
    wheel: thirdData.wheel,
    pinion: thirdData.pinionMesh,
    angle: (s) => s.third,
  },
  {
    wheel: fourthData.wheel,
    pinion: fourthData.pinionMesh,
    angle: (s) => s.fourth,
  },
  {
    wheel: escapeData.wheel,
    pinion: escapeData.pinionMesh,
    angle: (s) => s.escape,
  },
];

const palletBase = Math.atan2(
  -(AXIS.escapeZ - PALLET_Z),
  AXIS.escapeX - PALLET_X
);

function stateAt(t: number): WatchState {
  const k = Math.floor(5 * t);
  const tau = k / 5;
  const fourth = (2 * Math.PI * tau) / 60;
  const third = (-fourth * fourthData.pinion) / thirdData.teeth;
  const center = (2 * Math.PI * tau) / 3600;
  const barrel = (-center * centerData.pinion) / barrelData.teeth;

  return {
    t,
    balance: 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t),
    pallet: 0.2 * (k % 2 === 0 ? 1 : -1),
    escape: (-k * 2 * Math.PI) / 30,
    fourth,
    third,
    center,
    barrel,
    second: fourth,
    minute: center,
    hour: center / 12,
  };
}

function applyState(s: WatchState): void {
  for (const item of trainRotators) {
    const angle = item.angle(s);
    item.wheel.rotation.y = angle;
    if (item.pinion) item.pinion.rotation.y = angle;
  }

  palletForkAssembly.rotation.y = palletBase + s.pallet;
  balanceGroup.rotation.y = s.balance;

  minuteHand.rotation.y = HAND_BASE + s.minute;
  hourHand.rotation.y = HAND_BASE + s.hour;
  secondHand.rotation.y = HAND_BASE + s.second;

  cannonPinion.rotation.y = s.minute;
  minuteWheel.rotation.y = s.minute;
  hourWheel.rotation.y = s.hour;

  mainspring.rotation.y = s.barrel;
}

function updateHairspring(t: number): void {
  const attr = hairspringGeometry.getAttribute("position") as THREE.BufferAttribute;
  const breath = Math.sin(2 * Math.PI * 2.5 * t);

  for (let i = 0; i <= hairspringSegments; i++) {
    const u = i / hairspringSegments;
    const angle = u * hairspringTurns * Math.PI * 2;
    const scale = 1 + 0.08 * breath * (1 - u);
    const radius =
      (hairspringInner + (hairspringOuter - hairspringInner) * u) * scale;
    const r1 = Math.max(0.005, radius - hairspringWidth / 2);
    const r2 = radius + hairspringWidth / 2;
    const c = Math.cos(angle);
    const s = Math.sin(angle);

    attr.setXYZ(i * 2, r1 * c, 0, r1 * s);
    attr.setXYZ(i * 2 + 1, r2 * c, 0, r2 * s);
  }

  attr.needsUpdate = true;
  hairspringGeometry.computeVertexNormals();
}

function applyExplode(f: number): void {
  const clamped = THREE.MathUtils.clamp(f, 0, 1);
  explodeCurrent = clamped;
  for (const item of explodeItems) {
    item.obj.position
      .copy(item.base)
      .addScaledVector(item.dir, item.amount * clamped);
  }
}

function toggleExplode(): void {
  explodeAnimating = true;
  explodeTarget = explodeCurrent < 0.5 ? 1 : 0;
}

const watch: any = {
  paused: false,
  parts,
  reset(): void {
    simTime = 0;
    applyState(stateAt(0));
  },
  step(dt: number): void {
    simTime += dt;
  },
  state(): WatchState {
    return stateAt(simTime);
  },
  explode(f: number): void {
    explodeAnimating = false;
    applyExplode(f);
  },
};

(window as any).__watch = watch;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

const explodeButton = document.createElement("button");
explodeButton.textContent = "Explode (E)";
explodeButton.style.cssText =
  "position:fixed;left:20px;bottom:20px;z-index:1000;padding:10px 14px;border-radius:8px;border:1px solid #8a7a57;background:rgba(20,18,14,0.85);color:#f5e7c2;font:600 14px sans-serif;cursor:pointer;backdrop-filter:blur(6px);";
explodeButton.addEventListener("click", () => toggleExplode());
if (body) body.appendChild(explodeButton);

window.addEventListener("keydown", (event: KeyboardEvent) => {
  if (event.repeat) return;
  if (event.key === "e" || event.key === "E") {
    event.preventDefault();
    toggleExplode();
  }
});

function onResize(): void {
  const width = window.innerWidth;
  const height = window.innerHeight;
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(width, height);
}

window.addEventListener("resize", onResize);
onResize();

const clock = new THREE.Clock();
let firstFrame = true;

renderer.setAnimationLoop(() => {
  const delta = clock.getDelta();
  const dt = Math.min(delta, 1 / 30);

  if (!watch.paused) {
    watch.step(dt);
  }

  if (explodeAnimating) {
    const diff = explodeTarget - explodeCurrent;
    const amount = Math.min(Math.abs(diff), dt * 1.6);
    explodeCurrent += Math.sign(diff) * amount;

    if (Math.abs(explodeTarget - explodeCurrent) < 0.0001) {
      explodeCurrent = explodeTarget;
      explodeAnimating = false;
    }

    applyExplode(explodeCurrent);
  }

  const state = watch.state();
  applyState(state);
  updateHairspring(state.t);

  explodeButton.textContent =
    explodeCurrent > 0.5 ? "Assemble (E)" : "Explode (E)";

  controls.update();
  renderer.render(scene, camera);

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});
```