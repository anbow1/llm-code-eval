```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.18;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.domElement.style.display = 'block';
renderer.domElement.style.position = 'fixed';
renderer.domElement.style.inset = '0';
renderer.domElement.style.touchAction = 'none';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#050505';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050505);
scene.fog = new THREE.FogExp2(0x050505, 0.006);

const camera = new THREE.PerspectiveCamera(42, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(16, 24, 20);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(1, 1.5, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 8;
controls.maxDistance = 70;
controls.minPolarAngle = 0.08;
controls.maxPolarAngle = Math.PI * 0.49;

const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
scene.environment = envRT.texture;

const keyLight = new THREE.DirectionalLight(0xfff0d8, 3.4);
keyLight.position.set(11, 19, 13);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.left = -22;
keyLight.shadow.camera.right = 22;
keyLight.shadow.camera.top = 22;
keyLight.shadow.camera.bottom = -22;
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 70;
keyLight.shadow.bias = -0.0004;
keyLight.shadow.normalBias = 0.02;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xbcd4ff, 1.25);
fillLight.position.set(-13, 11, -9);
scene.add(fillLight);

const rimLight = new THREE.SpotLight(0xffd9a0, 4.2, 70, Math.PI / 5, 0.55, 1.4);
rimLight.position.set(-9, 17, -15);
rimLight.target.position.set(0, 0, 0);
scene.add(rimLight, rimLight.target);

const ambient = new THREE.HemisphereLight(0xffffff, 0x111111, 0.32);
scene.add(ambient);

function makeCanvasTexture(
  size: number,
  draw: (ctx: CanvasRenderingContext2D, size: number) => void,
  srgb = true
): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d')!;
  draw(ctx, size);
  const texture = new THREE.CanvasTexture(canvas);
  if (srgb) texture.colorSpace = THREE.SRGBColorSpace;
  texture.wrapS = THREE.RepeatWrapping;
  texture.wrapT = THREE.RepeatWrapping;
  texture.anisotropy = 8;
  return texture;
}

const genevaTexture = makeCanvasTexture(512, (ctx, s) => {
  ctx.fillStyle = '#b8b1a3';
  ctx.fillRect(0, 0, s, s);
  for (let x = 0; x < s; x += 32) {
    const g = ctx.createLinearGradient(x, 0, x + 32, 0);
    g.addColorStop(0, 'rgba(255,255,255,0.02)');
    g.addColorStop(0.18, 'rgba(255,255,255,0.30)');
    g.addColorStop(0.42, 'rgba(80,75,65,0.16)');
    g.addColorStop(0.62, 'rgba(255,255,255,0.20)');
    g.addColorStop(1, 'rgba(40,38,34,0.10)');
    ctx.fillStyle = g;
    ctx.fillRect(x, 0, 32, s);
  }
  for (let i = 0; i < 1400; i++) {
    const x = Math.random() * s;
    const y = Math.random() * s;
    ctx.fillStyle = `rgba(255,255,255,${Math.random() * 0.035})`;
    ctx.fillRect(x, y, 1, 1 + Math.random() * 8);
  }
});
genevaTexture.repeat.set(2, 2);

const perlageTexture = makeCanvasTexture(512, (ctx, s) => {
  ctx.fillStyle = '#c8b98d';
  ctx.fillRect(0, 0, s, s);
  const step = 26;
  for (let row = -1; row < s / step + 2; row++) {
    for (let col = -1; col < s / step + 2; col++) {
      const x = col * step + (row % 2 === 0 ? 0 : step * 0.5);
      const y = row * step;
      const g = ctx.createRadialGradient(x - 5, y - 5, 2, x, y, 18);
      g.addColorStop(0, 'rgba(255,255,255,0.24)');
      g.addColorStop(0.55, 'rgba(255,255,255,0.06)');
      g.addColorStop(0.82, 'rgba(60,55,45,0.12)');
      g.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(x, y, 18, 0, Math.PI * 2);
      ctx.fill();
    }
  }
});
perlageTexture.repeat.set(3, 3);

function makeTextTexture(text: string): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 128;
  const ctx = canvas.getContext('2d')!;
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = 'rgba(28,24,20,0.92)';
  ctx.font = 'bold 54px Georgia, serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, canvas.width / 2, canvas.height / 2);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.wrapS = THREE.ClampToEdgeWrapping;
  texture.wrapT = THREE.ClampToEdgeWrapping;
  texture.anisotropy = 8;
  return texture;
}

const brassMat = new THREE.MeshPhysicalMaterial({
  color: 0xd6b36a,
  metalness: 1.0,
  roughness: 0.27,
  envMapIntensity: 1.45,
  clearcoat: 0.22,
  clearcoatRoughness: 0.28
});

const steelMat = new THREE.MeshPhysicalMaterial({
  color: 0xd7dde2,
  metalness: 1.0,
  roughness: 0.17,
  envMapIntensity: 1.55,
  clearcoat: 0.35,
  clearcoatRoughness: 0.16
});

const bluedMat = new THREE.MeshPhysicalMaterial({
  color: 0x17345f,
  metalness: 1.0,
  roughness: 0.18,
  envMapIntensity: 1.6,
  clearcoat: 0.5,
  clearcoatRoughness: 0.12
});

const goldMat = new THREE.MeshPhysicalMaterial({
  color: 0xffcf6b,
  metalness: 1.0,
  roughness: 0.2,
  envMapIntensity: 1.6,
  clearcoat: 0.4,
  clearcoatRoughness: 0.15
});

const rubyMat = new THREE.MeshPhysicalMaterial({
  color: 0x9b0018,
  metalness: 0.0,
  roughness: 0.07,
  transmission: 0.42,
  thickness: 0.5,
  ior: 1.76,
  clearcoat: 1.0,
  clearcoatRoughness: 0.04,
  transparent: true,
  opacity: 0.96,
  envMapIntensity: 1.4
});

const plateMat = new THREE.MeshPhysicalMaterial({
  color: 0xd9c38f,
  map: perlageTexture,
  metalness: 0.95,
  roughness: 0.32,
  envMapIntensity: 1.25,
  clearcoat: 0.18,
  clearcoatRoughness: 0.35
});

const bridgeMat = new THREE.MeshPhysicalMaterial({
  color: 0xd9d3c4,
  map: genevaTexture,
  metalness: 1.0,
  roughness: 0.23,
  envMapIntensity: 1.55,
  clearcoat: 0.45,
  clearcoatRoughness: 0.18
});

const blackMat = new THREE.MeshStandardMaterial({
  color: 0x050505,
  metalness: 0.5,
  roughness: 0.42
});

const parts: THREE.Object3D[] = [];

function register(
  obj: THREE.Object3D,
  name: string,
  dir?: THREE.Vector3,
  distance = 10
): THREE.Object3D {
  obj.name = name;
  const home = obj.position.clone();
  const explodeDir = dir
    ? dir.clone().normalize()
    : new THREE.Vector3(obj.position.x, 2.0 + obj.position.y * 0.5, obj.position.z);
  if (explodeDir.lengthSq() < 1e-6) explodeDir.set(0, 1, 0);
  else explodeDir.normalize();
  obj.userData.home = home;
  obj.userData.explodeDir = explodeDir;
  obj.userData.explodeDistance = distance;
  scene.add(obj);
  parts.push(obj);
  return obj;
}

function addCircleHole(shape: THREE.Shape, x: number, y: number, r: number): void {
  const hole = new THREE.Path();
  hole.absarc(x, y, r, 0, Math.PI * 2, true);
  shape.holes.push(hole);
}

function roundedRectShape(w: number, d: number, r: number): THREE.Shape {
  const s = new THREE.Shape();
  const x = -w / 2;
  const y = -d / 2;
  s.moveTo(x + r, y);
  s.lineTo(x + w - r, y);
  s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + d - r);
  s.quadraticCurveTo(x + w, y + d, x + w - r, y + d);
  s.lineTo(x + r, y + d);
  s.quadraticCurveTo(x, y + d, x, y + d - r);
  s.lineTo(x, y + r);
  s.quadraticCurveTo(x, y, x + r, y);
  return s;
}

function extrudeCentered(shape: THREE.Shape, depth: number, bevel = 0.06): THREE.ExtrudeGeometry {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth,
    bevelEnabled: bevel > 0,
    bevelSegments: 2,
    steps: 1,
    bevelSize: bevel,
    bevelThickness: bevel,
    curveSegments: 24
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -depth / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

interface GearOptions {
  centralHole?: number;
  lightening?: number;
  holeOrbit?: number;
  holeRadius?: number;
}

function gearShape(
  teeth: number,
  radius: number,
  module: number,
  options: GearOptions = {}
): THREE.Shape {
  const shape = new THREE.Shape();
  const root = Math.max(0.05, radius - module * 0.35);
  const tip = radius + module * 0.65;
  const step = (Math.PI * 2) / teeth;

  for (let i = 0; i < teeth; i++) {
    const a = i * step;
    const pts: Array<[number, number]> = [
      [root, a],
      [tip, a + step * 0.18],
      [tip, a + step * 0.32],
      [root, a + step * 0.5]
    ];
    for (let j = 0; j < pts.length; j++) {
      const rr = pts[j][0];
      const aa = pts[j][1];
      const x = Math.cos(aa) * rr;
      const y = Math.sin(aa) * rr;
      if (i === 0 && j === 0) shape.moveTo(x, y);
      else shape.lineTo(x, y);
    }
  }
  shape.closePath();

  if (options.centralHole && options.centralHole > 0) {
    addCircleHole(shape, 0, 0, options.centralHole);
  }

  const lightening = options.lightening ?? 0;
  if (lightening > 0) {
    const orbit = options.holeOrbit ?? radius * 0.55;
    const hr = options.holeRadius ?? radius * 0.18;
    for (let i = 0; i < lightening; i++) {
      const a = (i * Math.PI * 2) / lightening + Math.PI / lightening;
      addCircleHole(shape, Math.cos(a) * orbit, Math.sin(a) * orbit, hr);
    }
  }

  return shape;
}

function makeGearMesh(
  name: string,
  teeth: number,
  radius: number,
  module: number,
  depth: number,
  material: THREE.Material,
  options: GearOptions = {}
): THREE.Mesh {
  const shape = gearShape(teeth, radius, module, options);
  const geo = extrudeCentered(shape, depth, Math.min(0.055, module * 0.55));
  const mesh = new THREE.Mesh(geo, material);
  mesh.name = name;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

function makeBridge(
  name: string,
  w: number,
  d: number,
  x: number,
  z: number,
  y: number,
  holes: Array<{ x: number; y: number; r: number }> = []
): THREE.Mesh {
  const shape = roundedRectShape(w, d, Math.min(w, d) * 0.25);
  for (const h of holes) addCircleHole(shape, h.x, h.y, h.r);
  const geo = extrudeCentered(shape, 0.5, 0.08);
  const mesh = new THREE.Mesh(geo, bridgeMat);
  mesh.position.set(x, y, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  register(mesh, name, new THREE.Vector3(x, 2.6, z), 12);
  return mesh;
}

function makeScrew(name: string, pos: THREE.Vector3): THREE.Group {
  const g = new THREE.Group();
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.5, 12), bluedMat);
  shaft.position.y = -0.2;
  shaft.castShadow = true;
  g.add(shaft);

  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.16, 20), bluedMat);
  head.position.y = 0.08;
  head.castShadow = true;
  head.receiveShadow = true;
  g.add(head);

  const slot = new THREE.Mesh(new THREE.BoxGeometry(0.56, 0.035, 0.085), blackMat);
  slot.position.y = 0.17;
  g.add(slot);

  g.position.copy(pos);
  register(g, name, new THREE.Vector3(pos.x, 2.5, pos.z), 12);
  return g;
}

function makeHand(name: string, length: number, width: number, y: number, x: number, z: number): THREE.Mesh {
  const shape = new THREE.Shape();
  shape.moveTo(-0.45, -width / 2);
  shape.lineTo(length * 0.72, -width * 0.34);
  shape.lineTo(length, 0);
  shape.lineTo(length * 0.72, width * 0.34);
  shape.lineTo(-0.45, width / 2);
  shape.closePath();
  const geo = extrudeCentered(shape, 0.075, 0.018);
  const mesh = new THREE.Mesh(geo, bluedMat);
  mesh.position.set(x, y, z);
  mesh.castShadow = true;
  register(mesh, name, new THREE.Vector3(x, 2.6, z), 14);
  return mesh;
}

function createHairspring(): THREE.Mesh {
  const segments = 260;
  const turns = 5;
  const r0 = 0.22;
  const r1 = 2.0;
  const width = 0.055;

  const positions = new Float32Array((segments + 1) * 2 * 3);
  const normals = new Float32Array(positions.length);
  for (let i = 1; i < normals.length; i += 3) normals[i] = 1;

  const indices: number[] = [];
  for (let i = 0; i < segments; i++) {
    const a = i * 2;
    const b = i * 2 + 1;
    const c = (i + 1) * 2;
    const d = (i + 1) * 2 + 1;
    indices.push(a, c, b, b, c, d);
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geo.setAttribute('normal', new THREE.BufferAttribute(normals, 3));
  geo.setIndex(indices);

  const mesh = new THREE.Mesh(geo, bluedMat);
  mesh.frustumCulled = false;
  mesh.userData.hair = {
    segments,
    turns,
    r0,
    r1,
    width,
    baseAngles: new Float32Array(segments + 1),
    baseRadii: new Float32Array(segments + 1)
  };
  const data = mesh.userData.hair as {
    segments: number;
    turns: number;
    r0: number;
    r1: number;
    width: number;
    baseAngles: Float32Array;
    baseRadii: Float32Array;
  };
  for (let i = 0; i <= segments; i++) {
    const f = i / segments;
    data.baseAngles[i] = f * turns * Math.PI * 2;
    data.baseRadii[i] = r0 + (r1 - r0) * f;
  }
  updateHairspringGeometry(mesh, 0);
  return mesh;
}

function updateHairspringGeometry(mesh: THREE.Mesh, balance: number): void {
  const data = mesh.userData.hair as {
    segments: number;
    r0: number;
    r1: number;
    width: number;
    baseAngles: Float32Array;
    baseRadii: Float32Array;
  };
  const attr = mesh.geometry.getAttribute('position') as THREE.BufferAttribute;
  const arr = attr.array as Float32Array;

  for (let i = 0; i <= data.segments; i++) {
    const f = i / data.segments;
    const a = data.baseAngles[i] + balance * 0.05 * (1 - f);
    const r = data.baseRadii[i] + balance * 0.05 * (1 - f);
    for (let side = 0; side < 2; side++) {
      const rr = r + (side === 0 ? -data.width / 2 : data.width / 2);
      const idx = (i * 2 + side) * 3;
      arr[idx] = Math.cos(a) * rr;
      arr[idx + 1] = 0;
      arr[idx + 2] = Math.sin(a) * rr;
    }
  }
  attr.needsUpdate = true;
}

const centerPos = new THREE.Vector2(0, 0);
const barrelPos = new THREE.Vector2(-4.2, 0);
const thirdPos = new THREE.Vector2(0, 4.5);
const fourthPos = new THREE.Vector2(4.25, 4.5);
const escapePos = new THREE.Vector2(4.25, 0.1);
const balancePos = new THREE.Vector2(8.5, -4.5);
const palletPos = new THREE.Vector2(6.6, -2.0);

function lineAngle(a: THREE.Vector2, b: THREE.Vector2): number {
  return Math.atan2(b.y - a.y, b.x - a.x);
}

const barrelPhase = -lineAngle(barrelPos, centerPos);
const centerWheelPhase = -lineAngle(centerPos, thirdPos);
const thirdWheelPhase = -lineAngle(thirdPos, fourthPos);
const fourthWheelPhase = -lineAngle(fourthPos, escapePos);
const centerPinionPhase = -(lineAngle(barrelPos, centerPos) + Math.PI) - Math.PI / 12;
const thirdPinionPhase = -(lineAngle(centerPos, thirdPos) + Math.PI) - Math.PI / 10;
const fourthPinionPhase = -(lineAngle(thirdPos, fourthPos) + Math.PI) - Math.PI / 10;
const escapePinionPhase = -(lineAngle(fourthPos, escapePos) + Math.PI) - Math.PI / 8;

const barrelWheel = makeGearMesh('mainspring_barrel', 72, 3.6, 0.1, 0.8, brassMat, {
  centralHole: 2.7
});
barrelWheel.position.set(barrelPos.x, 0.5, barrelPos.y);
barrelWheel.geometry.rotateY(barrelPhase);
barrelWheel.userData = {
  teeth: 72,
  pinion: 0,
  radius: 3.6,
  pinionRadius: 0
};
register(barrelWheel, 'mainspring_barrel', new THREE.Vector3(-1, 0.9, 0), 9);

const springPoints: THREE.Vector3[] = [];
for (let i = 0; i <= 260; i++) {
  const f = i / 260;
  const a = f * Math.PI * 2 * 6;
  const r = 0.38 + (2.4 - 0.38) * f;
  springPoints.push(new THREE.Vector3(Math.cos(a) * r, 0, Math.sin(a) * r));
}
const springCurve = new THREE.CatmullRomCurve3(springPoints, false, 'catmullrom', 0.5);
const mainspring = new THREE.Mesh(new THREE.TubeGeometry(springCurve, 280, 0.055, 6, false), bluedMat);
mainspring.position.set(barrelPos.x, 0.5, barrelPos.y);
mainspring.castShadow = true;
register(mainspring, 'mainspring', new THREE.Vector3(-0.5, 1.5, 0), 7);

const arbor = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 2.6, 16), steelMat);
arbor.position.set(barrelPos.x, 1.3, barrelPos.y);
arbor.castShadow = true;
register(arbor, 'arbor', new THREE.Vector3(-0.5, 1.2, 0), 8);

const centerWheel = makeGearMesh('center_wheel', 80, 4.0, 0.1, 0.25, steelMat, {
  centralHole: 0.3,
  lightening: 5,
  holeOrbit: 2.2,
  holeRadius: 0.9
});
centerWheel.position.set(centerPos.x, 1.1, centerPos.y);
centerWheel.geometry.rotateY(centerWheelPhase);
centerWheel.userData = {
  teeth: 80,
  pinion: 12,
  radius: 4.0,
  pinionRadius: 0.6
};
register(centerWheel, 'center_wheel', new THREE.Vector3(0, 1.2, 0), 8);

const centerPinion = makeGearMesh('center_pinion', 12, 0.6, 0.1, 0.4, steelMat, {
  centralHole: 0.08
});
centerPinion.position.set(centerPos.x, 0.5, centerPos.y);
centerPinion.geometry.rotateY(centerPinionPhase);
register(centerPinion, 'center_pinion', new THREE.Vector3(0, 1.8, 0), 10);

const thirdWheel = makeGearMesh('third_wheel', 75, 3.75, 0.1, 0.25, steelMat, {
  centralHole: 0.28,
  lightening: 5,
  holeOrbit: 2.0,
  holeRadius: 0.82
});
thirdWheel.position.set(thirdPos.x, 1.7, thirdPos.y);
thirdWheel.geometry.rotateY(thirdWheelPhase);
thirdWheel.userData = {
  teeth: 75,
  pinion: 10,
  radius: 3.75,
  pinionRadius: 0.5
};
register(thirdWheel, 'third_wheel', new THREE.Vector3(0, 1.2, 1), 9);

const thirdPinion = makeGearMesh('third_pinion', 10, 0.5, 0.1, 0.4, steelMat, {
  centralHole: 0.07
});
thirdPinion.position.set(thirdPos.x, 1.1, thirdPos.y);
thirdPinion.geometry.rotateY(thirdPinionPhase);
register(thirdPinion, 'third_pinion', new THREE.Vector3(0, 1.8, 1), 10);

const fourthWheel = makeGearMesh('fourth_wheel', 80, 4.0, 0.1, 0.25, steelMat, {
  centralHole: 0.28,
  lightening: 5,
  holeOrbit: 2.2,
  holeRadius: 0.9
});
fourthWheel.position.set(fourthPos.x, 2.3, fourthPos.y);
fourthWheel.geometry.rotateY(fourthWheelPhase);
fourthWheel.userData = {
  teeth: 80,
  pinion: 10,
  radius: 4.0,
  pinionRadius: 0.5
};
register(fourthWheel, 'fourth_wheel', new THREE.Vector3(1, 1.2, 1), 9);

const fourthPinion = makeGearMesh('fourth_pinion', 10, 0.5, 0.1, 0.4, steelMat, {
  centralHole: 0.07
});
fourthPinion.position.set(fourthPos.x, 1.7, fourthPos.y);
fourthPinion.geometry.rotateY(fourthPinionPhase);
register(fourthPinion, 'fourth_pinion', new THREE.Vector3(1, 1.8, 1), 10);

const escapeWheel = makeGearMesh('escape_wheel', 15, 0.75, 0.1, 0.18, steelMat, {
  centralHole: 0.12,
  lightening: 3,
  holeOrbit: 0.38,
  holeRadius: 0.1
});
escapeWheel.position.set(escapePos.x, 2.9, escapePos.y);
escapeWheel.userData = {
  teeth: 15,
  pinion: 8,
  radius: 0.75,
  pinionRadius: 0.4
};
register(escapeWheel, 'escape_wheel', new THREE.Vector3(1, 1.2, 0), 8);

const escapePinion = makeGearMesh('escape_pinion', 8, 0.4, 0.1, 0.4, steelMat, {
  centralHole: 0.06
});
escapePinion.position.set(escapePos.x, 2.3, escapePos.y);
escapePinion.geometry.rotateY(escapePinionPhase);
register(escapePinion, 'escape_pinion', new THREE.Vector3(1, 1.8, 0), 10);

const balance = new THREE.Group();
const balanceRim = new THREE.Mesh(new THREE.TorusGeometry(2.0, 0.16, 12, 64), steelMat);
balanceRim.rotation.x = Math.PI / 2;
balanceRim.castShadow = true;
balanceRim.receiveShadow = true;
balance.add(balanceRim);

for (let i = 0; i < 3; i++) {
  const spoke = new THREE.Mesh(new THREE.BoxGeometry(3.8, 0.12, 0.16), steelMat);
  spoke.rotation.y = (i * Math.PI * 2) / 3;
  spoke.castShadow = true;
  balance.add(spoke);
}

for (let i = 0; i < 8; i++) {
  const a = (i * Math.PI * 2) / 8;
  const screw = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.18, 8), goldMat);
  screw.position.set(Math.cos(a) * 2.0, 0.12, Math.sin(a) * 2.0);
  screw.castShadow = true;
  balance.add(screw);
}

balance.position.set(balancePos.x, 3.3, balancePos.y);
register(balance, 'balance_wheel', new THREE.Vector3(1, 1.2, -0.5), 10);

const hairspring = createHairspring();
hairspring.position.set(balancePos.x, 3.5, balancePos.y);
register(hairspring, 'hairspring', new THREE.Vector3(1, 1.8, -0.5), 11);

const stud = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.5, 12), steelMat);
stud.position.set(balancePos.x + 2.0, 3.55, balancePos.y);
stud.castShadow = true;
register(stud, 'stud', new THREE.Vector3(1.4, 1.8, -0.5), 10);

const palletShape = new THREE.Shape();
palletShape.moveTo(-0.16, -1.2);
palletShape.lineTo(0.16, -1.2);
palletShape.lineTo(0.16, 0.2);
palletShape.lineTo(0.92, 0.82);
palletShape.lineTo(0.7, 1.02);
palletShape.lineTo(0.0, 0.52);
palletShape.lineTo(-0.7, 1.02);
palletShape.lineTo(-0.92, 0.82);
palletShape.lineTo(-0.16, 0.2);
palletShape.closePath();

const palletFork = new THREE.Mesh(extrudeCentered(palletShape, 0.18, 0.025), steelMat);
palletFork.position.set(palletPos.x, 2.9, palletPos.y);
palletFork.castShadow = true;
palletFork.receiveShadow = true;
register(palletFork, 'pallet_fork', new THREE.Vector3(0.8, 1.4, -0.3), 9);

const palletStoneLeft = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.13, 0.32), rubyMat);
palletStoneLeft.position.set(-0.74, 0.06, 0.82);
palletStoneLeft.name = 'pallet_stone_left';
palletFork.add(palletStoneLeft);

const palletStoneRight = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.13, 0.32), rubyMat);
palletStoneRight.position.set(0.74, 0.06, 0.82);
palletStoneRight.name = 'pallet_stone_right';
palletFork.add(palletStoneRight);

const cannonPinion = makeGearMesh('cannon_pinion', 10, 0.5, 0.1, 0.5, steelMat, {
  centralHole: 0.08
});
cannonPinion.position.set(centerPos.x, 2.6, centerPos.y);
register(cannonPinion, 'cannon_pinion', new THREE.Vector3(0, 2.0, 0), 12);

const minuteWheel = makeGearMesh('minute_wheel', 30, 1.5, 0.1, 0.22, steelMat, {
  centralHole: 0.2,
  lightening: 3,
  holeOrbit: 0.8,
  holeRadius: 0.35
});
minuteWheel.position.set(2.0, 2.6, 0);
register(minuteWheel, 'minute_wheel', new THREE.Vector3(0.8, 1.8, 0), 10);

const hourWheel = makeGearMesh('hour_wheel', 48, 2.4, 0.1, 0.22, brassMat, {
  centralHole: 1.2
});
hourWheel.position.set(centerPos.x, 2.9, centerPos.y);
register(hourWheel, 'hour_wheel', new THREE.Vector3(0, 2.2, 0), 11);

const minuteHand = makeHand('minute_hand', 7.0, 0.34, 3.8, centerPos.x, centerPos.y);
const hourHand = makeHand('hour_hand', 4.6, 0.42, 3.6, centerPos.x, centerPos.y);
const secondHand = makeHand('second_hand', 4.6, 0.16, 3.8, fourthPos.x, fourthPos.y);

const mainPlate = new THREE.Mesh(new THREE.CylinderGeometry(18, 18, 1.0, 128), plateMat);
mainPlate.position.set(0, -0.5, 0);
mainPlate.castShadow = true;
mainPlate.receiveShadow = true;
register(mainPlate, 'main_plate', new THREE.Vector3(0, 2.2, 0), 14);

const plateRim = new THREE.Mesh(new THREE.TorusGeometry(17.8, 0.18, 10, 128), goldMat);
plateRim.rotation.x = Math.PI / 2;
plateRim.position.set(0, 0.04, 0);
plateRim.castShadow = true;
register(plateRim, 'plate_rim', new THREE.Vector3(0, 2.4, 0), 14);

const barrelBridge = makeBridge('barrel_bridge', 7.0, 5.5, barrelPos.x, barrelPos.y, 2.1, [
  { x: 0, y: 0, r: 0.5 },
  { x: -2.2, y: 1.8, r: 0.22 },
  { x: 2.2, y: -1.8, r: 0.22 }
]);

const trainBridge = makeBridge('train_bridge', 9.0, 2.8, 2.0, 2.5, 3.7, [
  { x: -2.0, y: 2.0, r: 0.26 },
  { x: 2.25, y: 2.0, r: 0.26 },
  { x: 2.25, y: -2.4, r: 0.22 }
]);

const palletBridge = makeBridge('pallet_bridge', 3.0, 2.0, palletPos.x, palletPos.y, 3.8, [
  { x: 0, y: 0, r: 0.22 }
]);

const balanceCock = makeBridge('balance_cock', 3.2, 7.0, balancePos.x, balancePos.y, 4.2, [
  { x: 0, y: 0, r: 0.38 },
  { x: 0, y: 2.4, r: 0.22 },
  { x: 0, y: -2.4, r: 0.22 }
]);

const engravingTexture = makeTextTexture('UNITAS 6497 17 JEWELS SWISS MADE');
const engravingMat = new THREE.MeshBasicMaterial({
  map: engravingTexture,
  transparent: true,
  depthWrite: false,
  side: THREE.DoubleSide
});
const engraving = new THREE.Mesh(new THREE.PlaneGeometry(5.5, 0.7), engravingMat);
engraving.rotation.x = -Math.PI / 2;
engraving.position.set(0, 0.27, 0);
engraving.name = 'engraving';
barrelBridge.add(engraving);

const ratchetWheel = makeGearMesh('ratchet_wheel', 40, 2.0, 0.1, 0.25, steelMat, {
  centralHole: 0.3
});
ratchetWheel.position.set(barrelPos.x, 1.8, barrelPos.y);
register(ratchetWheel, 'ratchet_wheel', new THREE.Vector3(-0.8, 1.8, 0), 10);

const clickShape = new THREE.Shape();
clickShape.moveTo(-0.2, -0.9);
clickShape.lineTo(0.2, -0.9);
clickShape.lineTo(0.34, 0.1);
clickShape.lineTo(0.9, 0.55);
clickShape.lineTo(0.72, 0.78);
clickShape.lineTo(0.05, 0.35);
clickShape.lineTo(-0.34, 0.1);
clickShape.closePath();
const click = new THREE.Mesh(extrudeCentered(clickShape, 0.2, 0.025), steelMat);
click.position.set(-1.8, 1.9, 0);
click.castShadow = true;
register(click, 'click', new THREE.Vector3(-0.5, 1.8, 0), 9);

const crown = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, 1.4, 24), goldMat);
crown.rotation.z = Math.PI / 2;
crown.position.set(19, 1.0, 0);
crown.castShadow = true;
crown.receiveShadow = true;
register(crown, 'crown', new THREE.Vector3(1.4, 1.2, 0), 12);

const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 8, 16), steelMat);
stem.rotation.z = Math.PI / 2;
stem.position.set(15, 1.0, 0);
stem.castShadow = true;
register(stem, 'stem', new THREE.Vector3(1.2, 1.2, 0), 11);

const settingShape = roundedRectShape(2.2, 0.7, 0.22);
const settingLever = new THREE.Mesh(extrudeCentered(settingShape, 0.2, 0.03), steelMat);
settingLever.position.set(14, 1.0, 1.8);
settingLever.castShadow = true;
register(settingLever, 'setting_lever', new THREE.Vector3(1.0, 1.4, 0.6), 10);

makeScrew('screw_1', new THREE.Vector3(-4.2, 2.35, 2.2));
makeScrew('screw_2', new THREE.Vector3(-6.5, 2.35, -1.8));
makeScrew('screw_3', new THREE.Vector3(2.0, 3.95, 4.0));
makeScrew('screw_4', new THREE.Vector3(5.0, 3.95, 2.0));
makeScrew('screw_5', new THREE.Vector3(8.5, 4.45, -2.0));
makeScrew('screw_6', new THREE.Vector3(8.5, 4.45, -7.0));
makeScrew('screw_7', new THREE.Vector3(6.6, 4.05, -0.8));
makeScrew('screw_8', new THREE.Vector3(14.0, 1.35, 0.5));

const jewelPositions: THREE.Vector3[] = [
  new THREE.Vector3(-4.2, 2.0, 0),
  new THREE.Vector3(0, 2.2, 0),
  new THREE.Vector3(0, 2.4, 4.5),
  new THREE.Vector3(4.25, 3.0, 4.5),
  new THREE.Vector3(4.25, 3.6, 0.1),
  new THREE.Vector3(6.6, 3.6, -2.0),
  new THREE.Vector3(8.5, 2.8, -4.5),
  new THREE.Vector3(8.5, 4.4, -4.5),
  new THREE.Vector3(-2.0, 2.2, 0),
  new THREE.Vector3(2.0, 3.0, 0),
  new THREE.Vector3(0, 3.2, 0),
  new THREE.Vector3(14.0, 1.2, 0),
  new THREE.Vector3(14.0, 1.2, 2.0),
  new THREE.Vector3(-1.5, 2.0, 0),
  new THREE.Vector3(-4.2, 2.4, 1.5),
  new THREE.Vector3(2.0, 3.8, 3.0),
  new THREE.Vector3(10.0, 4.2, -3.0)
];

jewelPositions.forEach((p, i) => {
  const jewel = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.26, 0.16, 20), rubyMat);
  jewel.position.copy(p);
  jewel.castShadow = true;
  jewel.receiveShadow = true;
  register(jewel, `jewel_${i + 1}`, new THREE.Vector3(p.x, 2.6, p.z), 11);

  const chaton = new THREE.Mesh(new THREE.TorusGeometry(0.36, 0.07, 8, 24), goldMat);
  chaton.rotation.x = Math.PI / 2;
  chaton.position.copy(p).add(new THREE.Vector3(0, -0.08, 0));
  chaton.castShadow = true;
  register(chaton, `chaton_${i + 1}`, new THREE.Vector3(p.x, 2.4, p.z), 10);
});

const labelData: Array<{ el: HTMLDivElement; obj: THREE.Object3D; offsetY: number }> = [];

function addLabel(obj: THREE.Object3D, text: string, offsetY = 1.2): void {
  const el = document.createElement('div');
  el.textContent = text;
  el.style.cssText =
    'position:absolute;left:0;top:0;pointer-events:none;color:#f6e7c8;' +
    'font:11px/1.2 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;' +
    'background:rgba(0,0,0,0.42);border:1px solid rgba(255,220,160,0.18);' +
    'padding:2px 5px;border-radius:3px;white-space:nowrap;text-shadow:0 1px 2px #000;' +
    'transform:translate(-50%,-50%);will-change:transform;';
  document.body.appendChild(el);
  labelData.push({ el, obj, offsetY });
}

addLabel(barrelWheel, 'mainspring barrel', 1.4);
addLabel(centerWheel, 'center wheel', 1.4);
addLabel(thirdWheel, 'third wheel', 1.4);
addLabel(fourthWheel, 'fourth wheel', 1.4);
addLabel(escapeWheel, 'escape wheel', 1.2);
addLabel(palletFork, 'pallet fork', 1.2);
addLabel(balance, 'balance', 1.4);
addLabel(balanceCock, 'balance cock', 1.4);
addLabel(crown, 'crown', 1.6);
addLabel(barrelBridge, 'barrel bridge', 1.4);

function computeState(time: number) {
  const k = Math.floor(5 * time);
  const tau = k / 5;
  const fourth = (2 * Math.PI * tau) / 60;
  const center = (2 * Math.PI * tau) / 3600;
  const third = -fourth * (fourthWheel.userData.pinion as number) / (thirdWheel.userData.teeth as number);
  const barrel = -center * (centerWheel.userData.pinion as number) / (barrelWheel.userData.teeth as number);
  const escape = -k * (2 * Math.PI) / 30;

  return {
    t: time,
    balance: 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * time),
    pallet: 0.2 * (k % 2 === 0 ? 1 : -1),
    escape,
    fourth,
    third,
    center,
    barrel,
    second: fourth,
    minute: center,
    hour: center / 12
  };
}

function updateVisuals(): void {
  const s = computeState(t);

  barrelWheel.rotation.y = s.barrel;
  mainspring.rotation.y = s.barrel * 0.5;
  centerWheel.rotation.y = s.center;
  centerPinion.rotation.y = s.center;
  thirdWheel.rotation.y = s.third;
  thirdPinion.rotation.y = s.third;
  fourthWheel.rotation.y = s.fourth;
  fourthPinion.rotation.y = s.fourth;
  escapeWheel.rotation.y = s.escape;
  escapePinion.rotation.y = s.escape;

  palletFork.rotation.y = s.pallet;
  balance.rotation.y = s.balance;
  updateHairspringGeometry(hairspring, s.balance);

  cannonPinion.rotation.y = s.center;
  minuteWheel.rotation.y = -s.center * 2.0;
  hourWheel.rotation.y = s.hour;

  minuteHand.rotation.y = s.minute;
  hourHand.rotation.y = s.hour;
  secondHand.rotation.y = s.second;

  ratchetWheel.rotation.y = s.barrel;
}

let t = 0;
let explodeCurrent = 0;
let explodeTarget = 0;

function applyExplode(f: number): void {
  const clamped = Math.max(0, Math.min(1, f));
  for (const obj of parts) {
    const home = obj.userData.home as THREE.Vector3;
    const dir = obj.userData.explodeDir as THREE.Vector3;
    const dist = obj.userData.explodeDistance as number;
    obj.position.copy(home).addScaledVector(dir, clamped * dist);
  }
}

function setExplodeImmediate(f: number): void {
  const clamped = Math.max(0, Math.min(1, f));
  explodeCurrent = clamped;
  explodeTarget = clamped;
  applyExplode(clamped);
}

const watch = {
  paused: false,
  parts,
  reset(): void {
    t = 0;
    updateVisuals();
  },
  step(dt: number): void {
    t += dt;
    updateVisuals();
  },
  state() {
    return computeState(t);
  },
  explode(f: number): void {
    setExplodeImmediate(f);
  }
};

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__watch = watch;
(window as any).__ready = false;

const explodeButton = document.createElement('button');
explodeButton.textContent = 'Explode (E)';
explodeButton.style.cssText =
  'position:fixed;right:16px;bottom:16px;z-index:10;pointer-events:auto;' +
  'color:#f6e7c8;background:rgba(20,18,16,0.82);border:1px solid rgba(255,220,160,0.35);' +
  'border-radius:5px;padding:7px 11px;font:12px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;' +
  'cursor:pointer;box-shadow:0 4px 18px rgba(0,0,0,0.45);';
document.body.appendChild(explodeButton);

explodeButton.addEventListener('click', () => {
  explodeTarget = explodeTarget > 0.5 ? 0 : 1;
});

window.addEventListener('keydown', (event) => {
  if (event.key === 'e' || event.key === 'E') {
    explodeTarget = explodeTarget > 0.5 ? 0 : 1;
  }
});

function updateLabels(): void {
  const v = new THREE.Vector3();
  for (const l of labelData) {
    l.obj.getWorldPosition(v);
    v.y += l.offsetY;
    v.project(camera);
    const x = (v.x * 0.5 + 0.5) * window.innerWidth;
    const y = (-v.y * 0.5 + 0.5) * window.innerHeight;
    if (v.z > 1 || v.z < -1) {
      l.el.style.display = 'none';
    } else {
      l.el.style.display = 'block';
      l.el.style.transform = `translate(-50%, -50%) translate(${x}px, ${y}px)`;
    }
  }
}

function onResize(): void {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}

window.addEventListener('resize', onResize);

const clock = new THREE.Clock();
let firstFrame = true;

function renderLoop(): void {
  const dt = Math.min(clock.getDelta(), 1 / 30);

  if (!watch.paused) watch.step(dt);

  if (Math.abs(explodeCurrent - explodeTarget) > 0.0001) {
    const diff = explodeTarget - explodeCurrent;
    const move = Math.sign(diff) * Math.min(Math.abs(diff), dt * 1.6);
    explodeCurrent += move;
    applyExplode(explodeCurrent);
  }

  controls.update();
  updateLabels();
  renderer.render(scene, camera);

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
}

applyExplode(0);
updateVisuals();
renderer.setAnimationLoop(renderLoop);
```