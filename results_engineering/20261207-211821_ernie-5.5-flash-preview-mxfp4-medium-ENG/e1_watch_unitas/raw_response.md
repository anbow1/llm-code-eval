```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050505);

const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(0, 34, 32);

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#050505';

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 0, 2);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 8;
controls.maxDistance = 80;
controls.maxPolarAngle = Math.PI * 0.48;

const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
scene.environment = envRT.texture;

const keyLight = new THREE.DirectionalLight(0xfff1dc, 3.4);
keyLight.position.set(-14, 30, 18);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.left = -26;
keyLight.shadow.camera.right = 26;
keyLight.shadow.camera.top = 26;
keyLight.shadow.camera.bottom = -26;
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 90;
keyLight.shadow.bias = -0.0005;
keyLight.shadow.normalBias = 0.02;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xbcd6ff, 1.15);
fillLight.position.set(22, 18, -12);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffffff, 2.1);
rimLight.position.set(0, 14, -26);
scene.add(rimLight);

const hemi = new THREE.HemisphereLight(0xffffff, 0x111111, 0.35);
scene.add(hemi);

function makeGenevaTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 512;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');

  ctx.fillStyle = '#b9bec6';
  ctx.fillRect(0, 0, 512, 512);

  for (let i = -512; i < 1024; i += 28) {
    const grad = ctx.createLinearGradient(i, 0, i + 28, 0);
    grad.addColorStop(0, 'rgba(255,255,255,0.02)');
    grad.addColorStop(0.25, 'rgba(255,255,255,0.34)');
    grad.addColorStop(0.55, 'rgba(90,96,106,0.18)');
    grad.addColorStop(0.8, 'rgba(255,255,255,0.18)');
    grad.addColorStop(1, 'rgba(0,0,0,0.05)');
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.moveTo(i, 0);
    ctx.lineTo(i + 28, 0);
    ctx.lineTo(i + 28 - 512, 512);
    ctx.lineTo(i - 512, 512);
    ctx.closePath();
    ctx.fill();
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(0.09, 0.09);
  tex.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  return tex;
}

function makePerlageTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 512;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');

  ctx.fillStyle = '#aeb4bd';
  ctx.fillRect(0, 0, 512, 512);

  const spacing = 26;
  for (let y = -spacing; y < 512 + spacing; y += spacing) {
    for (let x = -spacing; x < 512 + spacing; x += spacing) {
      const ox = x + ((Math.floor(y / spacing) & 1) ? spacing * 0.5 : 0);
      const grad = ctx.createRadialGradient(ox - 5, y - 5, 2, ox, y, 15);
      grad.addColorStop(0, 'rgba(255,255,255,0.30)');
      grad.addColorStop(0.45, 'rgba(210,216,224,0.12)');
      grad.addColorStop(0.8, 'rgba(70,76,86,0.12)');
      grad.addColorStop(1, 'rgba(255,255,255,0.02)');
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(ox, y, 15, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(0.13, 0.13);
  tex.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  return tex;
}

function makeTextTexture(text: string): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 256;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');

  ctx.clearRect(0, 0, 1024, 256);
  ctx.fillStyle = 'rgba(18,20,26,0.92)';
  ctx.font = 'bold 46px Arial';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 512, 128);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  return tex;
}

const genevaTex = makeGenevaTexture();
const perlageTex = makePerlageTexture();

const steelMat = new THREE.MeshPhysicalMaterial({
  color: 0xdfe6ee,
  metalness: 1.0,
  roughness: 0.19,
  clearcoat: 0.45,
  clearcoatRoughness: 0.12,
  envMapIntensity: 1.45,
});

const polishedSteelMat = new THREE.MeshPhysicalMaterial({
  color: 0xf1f5fa,
  metalness: 1.0,
  roughness: 0.1,
  clearcoat: 0.7,
  clearcoatRoughness: 0.06,
  envMapIntensity: 1.7,
});

const brassMat = new THREE.MeshPhysicalMaterial({
  color: 0xc9a24a,
  metalness: 1.0,
  roughness: 0.24,
  clearcoat: 0.35,
  clearcoatRoughness: 0.15,
  envMapIntensity: 1.35,
});

const goldMat = new THREE.MeshPhysicalMaterial({
  color: 0xe0b84a,
  metalness: 1.0,
  roughness: 0.18,
  clearcoat: 0.55,
  clearcoatRoughness: 0.08,
  envMapIntensity: 1.6,
});

const bluedMat = new THREE.MeshPhysicalMaterial({
  color: 0x1b2f7a,
  metalness: 0.95,
  roughness: 0.17,
  clearcoat: 0.85,
  clearcoatRoughness: 0.08,
  envMapIntensity: 1.55,
});

const rubyMat = new THREE.MeshPhysicalMaterial({
  color: 0x9d0018,
  metalness: 0.0,
  roughness: 0.06,
  transmission: 0.55,
  thickness: 0.35,
  ior: 1.76,
  clearcoat: 1.0,
  clearcoatRoughness: 0.04,
  transparent: true,
  opacity: 0.96,
  envMapIntensity: 1.5,
});

const darkMat = new THREE.MeshStandardMaterial({
  color: 0x050505,
  metalness: 0.2,
  roughness: 0.62,
});

const plateMat = new THREE.MeshPhysicalMaterial({
  map: perlageTex,
  color: 0xffffff,
  metalness: 0.88,
  roughness: 0.34,
  bumpMap: perlageTex,
  bumpScale: 0.018,
  envMapIntensity: 1.15,
});

const bridgeMat = new THREE.MeshPhysicalMaterial({
  map: genevaTex,
  color: 0xffffff,
  metalness: 0.92,
  roughness: 0.24,
  bumpMap: genevaTex,
  bumpScale: 0.014,
  envMapIntensity: 1.3,
});

const textMat = new THREE.MeshStandardMaterial({
  map: makeTextTexture('UNITAS 6497 17 JEWELS SWISS MADE'),
  transparent: true,
  roughness: 0.55,
  metalness: 0.2,
  polygonOffset: true,
  polygonOffsetFactor: -2,
  depthWrite: false,
});

const parts: THREE.Object3D[] = [];
const partNames = new Set<string>();
const explodeRoots: THREE.Object3D[] = [];

function addPart<T extends THREE.Object3D>(obj: T, name: string): T {
  obj.name = name;
  if (!name || partNames.has(name)) {
    console.warn('Duplicate or empty part name:', name);
  }
  partNames.add(name);
  parts.push(obj);
  return obj;
}

function markExplodeRoot(obj: THREE.Object3D, dir: THREE.Vector3, distance: number): void {
  obj.userData.explodeRoot = true;
  obj.userData.explodeBase = obj.position.clone();
  obj.userData.explodeDir = dir.clone().normalize();
  obj.userData.explodeDistance = distance;
  explodeRoots.push(obj);
}

function applyExplode(f: number): void {
  for (const obj of explodeRoots) {
    const base = obj.userData.explodeBase as THREE.Vector3;
    const dir = obj.userData.explodeDir as THREE.Vector3;
    const dist = obj.userData.explodeDistance as number;
    obj.position.copy(base).addScaledVector(dir, f * dist);
  }
}

function makeGearGeometry(
  teeth: number,
  radius: number,
  thickness: number,
  bore: number,
  spokeHoles: number,
  toothDepth: number,
): THREE.ExtrudeGeometry {
  const shape = new THREE.Shape();
  const step = (Math.PI * 2) / teeth;
  const rTip = radius + toothDepth * 0.5;
  const rRoot = radius - toothDepth * 0.5;

  for (let i = 0; i < teeth; i++) {
    const a0 = i * step;
    const angles = [
      a0,
      a0 + step * 0.12,
      a0 + step * 0.30,
      a0 + step * 0.70,
      a0 + step * 0.88,
    ];
    const radii = [rRoot, rRoot, rTip, rTip, rRoot];

    for (let j = 0; j < angles.length; j++) {
      const ang = angles[j];
      const r = radii[j];
      const x = Math.cos(ang) * r;
      const y = Math.sin(ang) * r;
      if (i === 0 && j === 0) shape.moveTo(x, y);
      else shape.lineTo(x, y);
    }
  }
  shape.closePath();

  const borePath = new THREE.Path();
  borePath.absarc(0, 0, bore, 0, Math.PI * 2, true);
  shape.holes.push(borePath);

  if (spokeHoles > 0) {
    const holeRadius = radius * 0.22;
    const orbit = radius * 0.55;
    for (let i = 0; i < spokeHoles; i++) {
      const a = (i * Math.PI * 2) / spokeHoles + Math.PI / spokeHoles;
      const p = new THREE.Path();
      p.absarc(Math.cos(a) * orbit, Math.sin(a) * orbit, holeRadius, 0, Math.PI * 2, true);
      shape.holes.push(p);
    }
  }

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelSegments: 2,
    steps: 1,
    bevelSize: Math.min(0.03, toothDepth * 0.3),
    bevelThickness: Math.min(0.03, thickness * 0.2),
    curveSegments: 24,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

function makeSpiralGeometry(
  innerR: number,
  outerR: number,
  turns: number,
  width: number,
  thickness: number,
): THREE.ExtrudeGeometry {
  const shape = new THREE.Shape();
  const count = 360;
  const outer: THREE.Vector2[] = [];
  const inner: THREE.Vector2[] = [];

  for (let i = 0; i <= count; i++) {
    const f = i / count;
    const a = f * turns * Math.PI * 2;
    const r = innerR + (outerR - innerR) * f;
    outer.push(new THREE.Vector2(Math.cos(a) * (r + width * 0.5), Math.sin(a) * (r + width * 0.5)));
    inner.push(new THREE.Vector2(Math.cos(a) * (r - width * 0.5), Math.sin(a) * (r - width * 0.5)));
  }

  const first = outer[0]!;
  shape.moveTo(first.x, first.y);
  for (let i = 1; i < outer.length; i++) {
    const p = outer[i]!;
    shape.lineTo(p.x, p.y);
  }
  for (let i = inner.length - 1; i >= 0; i--) {
    const p = inner[i]!;
    shape.lineTo(p.x, p.y);
  }
  shape.closePath();

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: false,
    steps: 1,
    curveSegments: 8,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  return geo;
}

function roundedRectShape(cx: number, cy: number, w: number, h: number, r: number): THREE.Shape {
  const s = new THREE.Shape();
  const x = cx - w / 2;
  const y = cy - h / 2;
  s.moveTo(x + r, y);
  s.lineTo(x + w - r, y);
  s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r);
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h);
  s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r);
  s.quadraticCurveTo(x, y, x + r, y);
  return s;
}

function createBridge(name: string, shape: THREE.Shape, y: number, depth = 0.45): THREE.Mesh {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth,
    bevelEnabled: true,
    bevelSegments: 3,
    steps: 1,
    bevelSize: 0.08,
    bevelThickness: 0.08,
    curveSegments: 24,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -depth / 2, 0);

  const mesh = new THREE.Mesh(geo, bridgeMat);
  mesh.position.y = y;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  addPart(mesh, name);
  scene.add(mesh);
  markExplodeRoot(mesh, new THREE.Vector3(0, 1, 0), 8);
  return mesh;
}

const plateShape = new THREE.Shape();
plateShape.absarc(0, 0, 17.5, 0, Math.PI * 2, false);
const plateGeo = new THREE.ExtrudeGeometry(plateShape, {
  depth: 1.2,
  bevelEnabled: true,
  bevelSegments: 3,
  steps: 1,
  bevelSize: 0.15,
  bevelThickness: 0.15,
  curveSegments: 96,
});
plateGeo.rotateX(-Math.PI / 2);
plateGeo.translate(0, -0.6, 0);

const plate = new THREE.Mesh(plateGeo, plateMat);
plate.position.y = -0.6;
plate.castShadow = true;
plate.receiveShadow = true;
addPart(plate, 'main_plate');
scene.add(plate);
markExplodeRoot(plate, new THREE.Vector3(0, -1, 0), 8);

const barrelBridge = createBridge('barrel_bridge', roundedRectShape(-3.5, 5.0, 9.0, 2.4, 0.9), 1.15);
const trainBridge = createBridge('train_bridge', roundedRectShape(7.5, 3.5, 10.0, 2.2, 0.8), 1.15);
const balanceCock = createBridge('balance_cock', roundedRectShape(6.0, -8.5, 5.2, 3.0, 1.2), 2.15, 0.5);
const palletBridge = createBridge('pallet_bridge', roundedRectShape(10.2, -6.4, 3.2, 2.0, 0.7), 1.5, 0.35);

const textMesh = new THREE.Mesh(new THREE.PlaneGeometry(9.0, 2.25), textMat);
textMesh.rotation.set(-Math.PI / 2, 0, Math.PI);
textMesh.position.set(7.5, 1.39, -3.5);
addPart(textMesh, 'engraved_text');
scene.add(textMesh);
markExplodeRoot(textMesh, new THREE.Vector3(0, 1, 0), 8);

interface TrainData {
  teeth: number;
  pinion: number;
  radius: number;
  pinionRadius: number;
}

const train: Record<'barrel' | 'center' | 'third' | 'fourth' | 'escape', TrainData> = {
  barrel: { teeth: 72, pinion: 0, radius: 3.6, pinionRadius: 0 },
  center: { teeth: 80, pinion: 12, radius: 4.0, pinionRadius: 0.6 },
  third: { teeth: 75, pinion: 10, radius: 3.75, pinionRadius: 0.5 },
  fourth: { teeth: 80, pinion: 10, radius: 4.0, pinionRadius: 0.5 },
  escape: { teeth: 15, pinion: 8, radius: 0.75, pinionRadius: 0.4 },
};

const centerPos = new THREE.Vector2(0, 0);
const barrelPos = new THREE.Vector2(-4.2, 0);
const thirdPos = new THREE.Vector2(4.5, 0);

const fourthAngle = THREE.MathUtils.degToRad(30);
const fourthPos = thirdPos.clone().add(
  new THREE.Vector2(Math.cos(fourthAngle), Math.sin(fourthAngle)).multiplyScalar(
    train.third.radius + train.fourth.pinionRadius,
  ),
);

const escapeAngle = THREE.MathUtils.degToRad(25);
const escapePos = fourthPos.clone().add(
  new THREE.Vector2(Math.cos(escapeAngle), Math.sin(escapeAngle)).multiplyScalar(
    train.fourth.radius + train.escape.pinionRadius,
  ),
);

const balancePos = new THREE.Vector2(6.0, 8.5);
const forkPos = new THREE.Vector2(10.2, 6.4);

let barrelGroup = new THREE.Group();
let centerGroup = new THREE.Group();
let thirdGroup = new THREE.Group();
let fourthGroup = new THREE.Group();
let escapeGroup = new THREE.Group();
let palletGroup = new THREE.Group();
let balanceGroup = new THREE.Group();
let minuteWheelGroup = new THREE.Group();
let hourWheelGroup = new THREE.Group();
let hairspring!: THREE.Mesh;
let cannon!: THREE.Mesh;
let palletBaseAngle = 0;

function createTrainAssembly(
  name: string,
  data: TrainData,
  pos: THREE.Vector2,
  wheelY: number,
  pinionY: number,
  wheelThickness: number,
  spokeHoles: number,
): THREE.Group {
  const group = new THREE.Group();
  group.position.set(pos.x, 0, pos.y);

  const wheelGeo = makeGearGeometry(
    data.teeth,
    data.radius,
    wheelThickness,
    data.radius * 0.12,
    spokeHoles,
    0.09,
  );
  const wheel = new THREE.Mesh(wheelGeo, steelMat);
  wheel.position.y = wheelY;
  wheel.castShadow = true;
  wheel.receiveShadow = true;
  wheel.userData = {
    teeth: data.teeth,
    pinion: data.pinion,
    radius: data.radius,
    pinionRadius: data.pinionRadius,
  };
  addPart(wheel, name);
  group.add(wheel);

  if (data.pinion > 0) {
    const pinionGeo = makeGearGeometry(data.pinion, data.pinionRadius, 0.55, 0.1, 0, 0.06);
    const pinion = new THREE.Mesh(pinionGeo, polishedSteelMat);
    pinion.position.y = pinionY;
    pinion.castShadow = true;
    pinion.receiveShadow = true;
    addPart(pinion, name + '_pinion');
    group.add(pinion);
  }

  addPart(group, name + '_assembly');
  scene.add(group);
  markExplodeRoot(group, new THREE.Vector3(pos.x, 0.8, pos.y).normalize(), 10);
  return group;
}

barrelGroup = createTrainAssembly('mainspring_barrel', train.barrel, barrelPos, 0.85, 0, 1.0, 0);
centerGroup = createTrainAssembly('center_wheel', train.center, centerPos, 0.5, 0.8, 0.35, 5);
thirdGroup = createTrainAssembly('third_wheel', train.third, thirdPos, 0.5, 0.35, 0.35, 5);
fourthGroup = createTrainAssembly('fourth_wheel', train.fourth, fourthPos, 0.5, 0.35, 0.35, 5);
escapeGroup = createTrainAssembly('escape_wheel', train.escape, escapePos, 0.5, 0.35, 0.3, 0);

const mainspring = new THREE.Mesh(makeSpiralGeometry(0.35, 2.55, 6, 0.08, 0.06), bluedMat);
mainspring.position.y = 0.85;
mainspring.castShadow = true;
addPart(mainspring, 'mainspring');
barrelGroup.add(mainspring);

const arbor = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 2.6, 16), steelMat);
arbor.position.set(barrelPos.x, 1.2, barrelPos.y);
arbor.castShadow = true;
addPart(arbor, 'arbor');
scene.add(arbor);
markExplodeRoot(arbor, new THREE.Vector3(barrelPos.x, 0.8, barrelPos.y).normalize(), 10);

const ratchet = new THREE.Mesh(makeGearGeometry(30, 1.5, 0.3, 0.3, 0, 0.08), steelMat);
ratchet.position.set(barrelPos.x, 1.9, barrelPos.y);
ratchet.castShadow = true;
addPart(ratchet, 'ratchet_wheel');
scene.add(ratchet);
markExplodeRoot(ratchet, new THREE.Vector3(barrelPos.x, 0.8, barrelPos.y).normalize(), 10);

const click = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.25, 0.35), steelMat);
click.position.set(barrelPos.x + 1.8, 2.0, barrelPos.y + 1.8);
click.castShadow = true;
addPart(click, 'click');
scene.add(click);
markExplodeRoot(click, new THREE.Vector3(barrelPos.x + 1.8, 0.8, barrelPos.y + 1.8).normalize(), 10);

function makeHand(
  name: string,
  length: number,
  width: number,
  mat: THREE.Material,
  y: number,
  parent: THREE.Object3D,
  counterweight: boolean,
): THREE.Mesh {
  const shape = new THREE.Shape();
  shape.moveTo(-0.3, -width * 0.5);
  shape.lineTo(length * 0.82, -width * 0.25);
  shape.lineTo(length, 0);
  shape.lineTo(length * 0.82, width * 0.25);
  shape.lineTo(-0.3, width * 0.5);
  if (counterweight) {
    shape.lineTo(-1.0, width * 0.5);
    shape.lineTo(-1.0, -width * 0.5);
  }
  shape.closePath();

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: 0.06,
    bevelEnabled: false,
    steps: 1,
    curveSegments: 8,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -0.03, 0);

  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.y = y;
  mesh.castShadow = true;
  addPart(mesh, name);
  parent.add(mesh);
  return mesh;
}

makeHand('minute_hand', 8.0, 0.35, steelMat, 2.6, centerGroup, false);
makeHand('second_hand', 2.3, 0.12, bluedMat, 2.6, fourthGroup, true);

cannon = new THREE.Mesh(makeGearGeometry(10, 0.5, 0.4, 0.12, 0, 0.06), steelMat);
cannon.position.set(0, 2.0, 0);
cannon.castShadow = true;
addPart(cannon, 'cannon_pinion');
scene.add(cannon);
markExplodeRoot(cannon, new THREE.Vector3(0, 1, 0), 12);

minuteWheelGroup.position.set(1.4, 0, 0.6);
const minuteWheel = new THREE.Mesh(makeGearGeometry(30, 1.5, 0.3, 0.3, 4, 0.08), steelMat);
minuteWheel.position.y = 1.8;
minuteWheel.castShadow = true;
addPart(minuteWheel, 'minute_wheel');
minuteWheelGroup.add(minuteWheel);

const minutePinion = new THREE.Mesh(makeGearGeometry(10, 0.5, 0.4, 0.12, 0, 0.06), polishedSteelMat);
minutePinion.position.y = 1.5;
minutePinion.castShadow = true;
addPart(minutePinion, 'minute_wheel_pinion');
minuteWheelGroup.add(minutePinion);

addPart(minuteWheelGroup, 'minute_wheel_assembly');
scene.add(minuteWheelGroup);
markExplodeRoot(minuteWheelGroup, new THREE.Vector3(1.4, 0.8, 0.6).normalize(), 12);

const hourWheel = new THREE.Mesh(makeGearGeometry(40, 2.0, 0.3, 0.3, 4, 0.08), steelMat);
hourWheel.position.y = 1.5;
hourWheel.castShadow = true;
addPart(hourWheel, 'hour_wheel');
hourWheelGroup.add(hourWheel);
makeHand('hour_hand', 5.2, 0.55, steelMat, 2.8, hourWheelGroup, false);

addPart(hourWheelGroup, 'hour_wheel_assembly');
scene.add(hourWheelGroup);
markExplodeRoot(hourWheelGroup, new THREE.Vector3(0, 1, 0), 12);

const rimGeo = new THREE.TorusGeometry(3.8, 0.22, 16, 96);
rimGeo.rotateX(Math.PI / 2);
const balanceRim = new THREE.Mesh(rimGeo, brassMat);
balanceRim.position.y = 1.5;
balanceRim.castShadow = true;
addPart(balanceRim, 'balance_wheel');
balanceGroup.add(balanceRim);

for (let i = 0; i < 3; i++) {
  const spoke = new THREE.Mesh(new THREE.BoxGeometry(7.4, 0.18, 0.18), brassMat);
  spoke.position.y = 1.5;
  spoke.rotation.y = (i * Math.PI) / 3;
  spoke.castShadow = true;
  addPart(spoke, 'balance_spoke_' + (i + 1));
  balanceGroup.add(spoke);
}

const balanceStaff = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 1.8, 16), steelMat);
balanceStaff.position.y = 1.5;
balanceStaff.castShadow = true;
addPart(balanceStaff, 'balance_staff');
balanceGroup.add(balanceStaff);

hairspring = new THREE.Mesh(makeSpiralGeometry(0.35, 2.8, 5, 0.05, 0.02), bluedMat);
hairspring.position.y = 1.8;
hairspring.castShadow = true;
addPart(hairspring, 'hairspring');
balanceGroup.add(hairspring);

balanceGroup.position.set(balancePos.x, 0, balancePos.y);
addPart(balanceGroup, 'balance_wheel_assembly');
scene.add(balanceGroup);
markExplodeRoot(balanceGroup, new THREE.Vector3(balancePos.x, 0.8, balancePos.y).normalize(), 10);

const stud = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 0.5, 16), steelMat);
stud.position.set(balancePos.x + 2.9, 2.2, balancePos.y);
stud.castShadow = true;
addPart(stud, 'stud');
scene.add(stud);
markExplodeRoot(stud, new THREE.Vector3(balancePos.x + 2.9, 0.8, balancePos.y).normalize(), 10);

const forkShape = new THREE.Shape();
forkShape.moveTo(-1.4, -0.18);
forkShape.lineTo(-0.3, -0.18);
forkShape.lineTo(-0.2, -0.55);
forkShape.lineTo(0.2, -0.55);
forkShape.lineTo(0.3, -0.18);
forkShape.lineTo(1.4, -0.18);
forkShape.lineTo(1.4, 0.18);
forkShape.lineTo(0.3, 0.18);
forkShape.lineTo(0.2, 0.55);
forkShape.lineTo(-0.2, 0.55);
forkShape.lineTo(-0.3, 0.18);
forkShape.lineTo(-1.4, 0.18);
forkShape.closePath();

const forkGeo = new THREE.ExtrudeGeometry(forkShape, {
  depth: 0.18,
  bevelEnabled: true,
  bevelSegments: 2,
  steps: 1,
  bevelSize: 0.03,
  bevelThickness: 0.03,
  curveSegments: 8,
});
forkGeo.rotateX(-Math.PI / 2);
forkGeo.translate(0, -0.09, 0);

const forkBody = new THREE.Mesh(forkGeo, steelMat);
forkBody.position.y = 1.4;
forkBody.castShadow = true;
addPart(forkBody, 'pallet_fork');
palletGroup.add(forkBody);

for (let i = 0; i < 2; i++) {
  const stone = new THREE.Mesh(new THREE.BoxGeometry(0.25, 0.12, 0.35), rubyMat);
  stone.position.set(i === 0 ? 1.15 : -1.15, 1.45, i === 0 ? 0.3 : -0.3);
  stone.castShadow = true;
  addPart(stone, 'pallet_stone_' + (i + 1));
  palletGroup.add(stone);
}

palletGroup.position.set(forkPos.x, 0, forkPos.y);
addPart(palletGroup, 'pallet_fork_assembly');
scene.add(palletGroup);
markExplodeRoot(palletGroup, new THREE.Vector3(forkPos.x, 0.8, forkPos.y).normalize(), 10);

palletBaseAngle = Math.atan2(-(balancePos.y - forkPos.y), balancePos.x - forkPos.x);
palletGroup.rotation.y = palletBaseAngle;

const crown = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.2, 1.8, 32), steelMat);
crown.rotation.z = Math.PI / 2;
crown.position.set(-20, 0.8, 0);
crown.castShadow = true;
addPart(crown, 'crown');
scene.add(crown);
markExplodeRoot(crown, new THREE.Vector3(-1, 0.2, 0).normalize(), 12);

const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 4.5, 16), steelMat);
stem.rotation.z = Math.PI / 2;
stem.position.set(-18, 0.8, 0);
stem.castShadow = true;
addPart(stem, 'stem');
scene.add(stem);
markExplodeRoot(stem, new THREE.Vector3(-1, 0.2, 0).normalize(), 12);

const settingLever = new THREE.Mesh(new THREE.BoxGeometry(2.0, 0.25, 0.5), steelMat);
settingLever.position.set(-16, 0.8, 2.0);
settingLever.castShadow = true;
addPart(settingLever, 'setting_lever');
scene.add(settingLever);
markExplodeRoot(settingLever, new THREE.Vector3(-1, 0.2, 0.2).normalize(), 12);

function createScrew(name: string, x: number, z: number, y: number): THREE.Group {
  const group = new THREE.Group();
  group.position.set(x, y, z);

  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.16, 24), bluedMat);
  head.castShadow = true;
  head.receiveShadow = true;
  addPart(head, name + '_head');
  group.add(head);

  const slot = new THREE.Mesh(new THREE.BoxGeometry(0.68, 0.035, 0.12), darkMat);
  slot.position.y = 0.09;
  addPart(slot, name + '_slot');
  group.add(slot);

  addPart(group, name);
  scene.add(group);
  markExplodeRoot(group, new THREE.Vector3(0, 1, 0), 8);
  return group;
}

createScrew('screw_1', -7.0, -3.0, 1.55);
createScrew('screw_2', -1.0, 2.0, 1.55);
createScrew('screw_3', 3.0, -3.0, 1.55);
createScrew('screw_4', 11.0, 3.0, 1.55);
createScrew('screw_5', 7.0, 7.0, 2.55);
createScrew('screw_6', 12.0, 5.0, 1.9);
createScrew('screw_7', 4.0, 9.0, 2.55);
createScrew('screw_8', -5.0, 5.0, 1.55);

function addJewel(index: number, x: number, z: number, y: number): void {
  const jewel = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 0.08, 16), rubyMat);
  jewel.position.set(x, y, z);
  jewel.castShadow = true;
  addPart(jewel, 'jewel_' + index);
  scene.add(jewel);

  const chatonGeo = new THREE.TorusGeometry(0.26, 0.05, 8, 24);
  chatonGeo.rotateX(Math.PI / 2);
  const chaton = new THREE.Mesh(chatonGeo, goldMat);
  chaton.position.set(x, y + 0.02, z);
  chaton.castShadow = true;
  addPart(chaton, 'chaton_' + index);
  scene.add(chaton);

  const dir = new THREE.Vector3(x, 0.6, z);
  if (dir.lengthSq() < 0.001) dir.set(0, 1, 0);
  const n = dir.clone().normalize();
  markExplodeRoot(jewel, n.clone(), 12);
  markExplodeRoot(chaton, n.clone(), 12);
}

addJewel(1, barrelPos.x, barrelPos.y, 1.6);
addJewel(2, centerPos.x, centerPos.y, 1.6);
addJewel(3, thirdPos.x, thirdPos.y, 1.6);
addJewel(4, fourthPos.x, fourthPos.y, 1.6);
addJewel(5, escapePos.x, escapePos.y, 1.6);
addJewel(6, balancePos.x, balancePos.y, 2.05);
addJewel(7, forkPos.x, forkPos.y, 1.7);
addJewel(8, centerPos.x, centerPos.y, 0.1);
addJewel(9, thirdPos.x, thirdPos.y, 0.1);
addJewel(10, fourthPos.x, fourthPos.y, 0.1);
addJewel(11, escapePos.x, escapePos.y, 0.1);
addJewel(12, balancePos.x, balancePos.y, 0.1);
addJewel(13, barrelPos.x, barrelPos.y, 0.1);
addJewel(14, forkPos.x, forkPos.y, 0.1);
addJewel(15, 0, 0, 2.1);
addJewel(16, 1.4, 0.6, 1.9);
addJewel(17, 0, 0, 1.65);

const styleEl = document.createElement('style');
styleEl.textContent = `
  .watch-label {
    position: fixed;
    left: 0;
    top: 0;
    pointer-events: none;
    color: rgba(235, 240, 248, 0.88);
    font: 600 11px/1.1 Arial, sans-serif;
    letter-spacing: 0.04em;
    text-shadow: 0 1px 3px rgba(0,0,0,0.9);
    white-space: nowrap;
    transform: translate(-50%, -50%);
    z-index: 2;
  }
  #explode-button {
    position: fixed;
    right: 18px;
    bottom: 18px;
    z-index: 5;
    padding: 10px 14px;
    border: 1px solid rgba(220, 228, 240, 0.28);
    border-radius: 8px;
    background: rgba(12, 16, 24, 0.78);
    color: #e8edf5;
    font: 600 12px/1 Arial, sans-serif;
    letter-spacing: 0.05em;
    cursor: pointer;
    backdrop-filter: blur(8px);
  }
  #explode-button:hover {
    background: rgba(28, 38, 54, 0.9);
  }
`;
document.head.appendChild(styleEl);

const button = document.createElement('button');
button.id = 'explode-button';
button.textContent = 'Explode (E)';
document.body.appendChild(button);

function toggleExplode(): void {
  targetExplode = targetExplode > 0.5 ? 0 : 1;
  button.textContent = targetExplode > 0.5 ? 'Assemble (E)' : 'Explode (E)';
}

button.addEventListener('click', toggleExplode);
window.addEventListener('keydown', (event: KeyboardEvent) => {
  if (event.key === 'e' || event.key === 'E') toggleExplode();
});

const labelData: { el: HTMLDivElement; obj: THREE.Object3D; offset: THREE.Vector3 }[] = [];

function addLabel(text: string, obj: THREE.Object3D, offset: THREE.Vector3): void {
  const el = document.createElement('div');
  el.className = 'watch-label';
  el.textContent = text;
  document.body.appendChild(el);
  labelData.push({ el, obj, offset });
}

addLabel('BARREL', barrelGroup, new THREE.Vector3(0, 1.5, 0));
addLabel('CENTER / MINUTE', centerGroup, new THREE.Vector3(0, 1.6, 0));
addLabel('THIRD', thirdGroup, new THREE.Vector3(0, 1.5, 0));
addLabel('FOURTH / SECONDS', fourthGroup, new THREE.Vector3(0, 1.5, 0));
addLabel('ESCAPE', escapeGroup, new THREE.Vector3(0, 1.3, 0));
addLabel('PALLET FORK', palletGroup, new THREE.Vector3(0, 1.2, 0));
addLabel('BALANCE', balanceGroup, new THREE.Vector3(0, 1.7, 0));
addLabel('CROWN', crown, new THREE.Vector3(0, 1.0, 0));
addLabel('RATCHET', ratchet, new THREE.Vector3(0, 1.0, 0));
addLabel('MAIN PLATE', plate, new THREE.Vector3(0, 0.5, 0));

const projected = new THREE.Vector3();

function updateLabels(): void {
  for (const item of labelData) {
    item.obj.getWorldPosition(projected);
    projected.add(item.offset);
    projected.project(camera);

    const x = (projected.x * 0.5 + 0.5) * window.innerWidth;
    const y = (-projected.y * 0.5 + 0.5) * window.innerHeight;

    item.el.style.transform = `translate(-50%, -50%) translate(${x}px, ${y}px)`;
    item.el.style.display = projected.z > 1 ? 'none' : 'block';
  }
}

function computeState(t: number) {
  const k = Math.floor(5 * t);
  const tau = k / 5;

  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = -k * ((Math.PI * 2) / 30);
  const fourth = (Math.PI * 2 * tau) / 60;
  const third = -fourth * (train.fourth.pinion / train.third.teeth);
  const center = (Math.PI * 2 * tau) / 3600;
  const barrel = -center * (train.center.pinion / train.barrel.teeth);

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

let t = 0;
let paused = false;
let currentExplode = 0;
let targetExplode = 0;

function applyState(): void {
  const s = computeState(t);

  barrelGroup.rotation.y = s.barrel;
  centerGroup.rotation.y = s.center;
  thirdGroup.rotation.y = s.third;
  fourthGroup.rotation.y = s.fourth;
  escapeGroup.rotation.y = s.escape;

  palletGroup.rotation.y = palletBaseAngle + s.pallet;
  balanceGroup.rotation.y = s.balance;

  cannon.rotation.y = s.center;
  minuteWheelGroup.rotation.y = -s.center * (10 / 30);
  hourWheelGroup.rotation.y = s.hour;

  const breathe = 1 + 0.035 * Math.sin(2 * Math.PI * 2.5 * t);
  hairspring.scale.set(breathe, 1, breathe);
  hairspring.rotation.y = s.balance * 0.15;
}

const watch = {
  parts,
  get paused(): boolean {
    return paused;
  },
  set paused(value: boolean) {
    paused = value;
  },
  reset(): void {
    t = 0;
    applyState();
  },
  step(dt: number): void {
    t += dt;
  },
  state() {
    return computeState(t);
  },
  explode(f: number): void {
    const clamped = Math.max(0, Math.min(1, f));
    currentExplode = clamped;
    targetExplode = clamped;
    applyExplode(clamped);
  },
};

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__watch = watch;

applyExplode(0);
applyState();

const clock = new THREE.Clock();
let firstFrame = true;

function animate(): void {
  const delta = clock.getDelta();

  if (!paused) {
    t += Math.min(delta, 1 / 30);
  }

  if (Math.abs(targetExplode - currentExplode) > 0.0005) {
    const k = 1 - Math.exp(-delta * 6);
    currentExplode += (targetExplode - currentExplode) * k;
    if (Math.abs(targetExplode - currentExplode) < 0.0005) {
      currentExplode = targetExplode;
    }
    applyExplode(currentExplode);
  }

  applyState();
  controls.update();
  updateLabels();
  renderer.render(scene, camera);

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
}

function onResize(): void {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
}

window.addEventListener('resize', onResize);

renderer.setAnimationLoop(animate);
```