```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const BARREL_TEETH = 72;
const CENTER_TEETH = 80;
const CENTER_PINION = 12;
const THIRD_TEETH = 75;
const THIRD_PINION = 10;
const FOURTH_TEETH = 80;
const FOURTH_PINION = 10;
const ESCAPE_TEETH = 15;
const ESCAPE_PINION = 8;
const MODULE = 0.16;

const barrelRadius = (MODULE * BARREL_TEETH) / 2;
const centerRadius = (MODULE * CENTER_TEETH) / 2;
const thirdRadius = (MODULE * THIRD_TEETH) / 2;
const fourthRadius = (MODULE * FOURTH_TEETH) / 2;
const escapeRadius = (MODULE * ESCAPE_TEETH) / 2;
const centerPinionRadius = (MODULE * CENTER_PINION) / 2;
const thirdPinionRadius = (MODULE * THIRD_PINION) / 2;
const fourthPinionRadius = (MODULE * FOURTH_PINION) / 2;
const escapePinionRadius = (MODULE * ESCAPE_PINION) / 2;

const barrelToCenter = barrelRadius + centerPinionRadius;
const centerToThird = centerRadius + thirdPinionRadius;
const thirdToFourth = thirdRadius + fourthPinionRadius;
const fourthToEscape = fourthRadius + escapePinionRadius;

const centerPos = new THREE.Vector3(0, 0, 0);
const barrelPos = new THREE.Vector3(-barrelToCenter, 0, 0);
const thirdPos = new THREE.Vector3(centerToThird, 0, 0);
const fourthAngle = THREE.MathUtils.degToRad(120);
const fourthPos = new THREE.Vector3(
  thirdPos.x + thirdToFourth * Math.cos(fourthAngle),
  0,
  thirdPos.z + thirdToFourth * Math.sin(fourthAngle)
);
const escapeAngle = THREE.MathUtils.degToRad(210);
const escapePos = new THREE.Vector3(
  fourthPos.x + fourthToEscape * Math.cos(escapeAngle),
  0,
  fourthPos.z + fourthToEscape * Math.sin(escapeAngle)
);
const balancePos = new THREE.Vector3(-8.0, 0, 7.5);
const palletPos = new THREE.Vector3(-5.2, 0, 5.0);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050505);
scene.fog = new THREE.FogExp2(0x050505, 0.007);

const camera = new THREE.PerspectiveCamera(
  40,
  window.innerWidth / window.innerHeight,
  0.1,
  200
);
camera.position.set(0, 40, 34);

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
renderer.domElement.style.width = '100%';
renderer.domElement.style.height = '100%';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#050505';
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 1.0, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 12;
controls.maxDistance = 95;
controls.maxPolarAngle = Math.PI * 0.49;
controls.update();

const pmrem = new THREE.PMREMGenerator(renderer);
const envTexture = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environment = envTexture;

const keyLight = new THREE.DirectionalLight(0xfff2dd, 3.4);
keyLight.position.set(14, 30, 18);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.left = -28;
keyLight.shadow.camera.right = 28;
keyLight.shadow.camera.top = 28;
keyLight.shadow.camera.bottom = -28;
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 90;
keyLight.shadow.bias = -0.0004;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xbcd4ff, 1.25);
fillLight.position.set(-20, 14, -12);
scene.add(fillLight);

const rimLight = new THREE.SpotLight(0xffdfb0, 5.0, 90, Math.PI / 5, 0.55, 1.4);
rimLight.position.set(-12, 22, -24);
rimLight.target.position.set(0, 0, 0);
scene.add(rimLight);
scene.add(rimLight.target);

const hemi = new THREE.HemisphereLight(0xffffff, 0x111111, 0.35);
scene.add(hemi);

const ground = new THREE.Mesh(
  new THREE.CircleGeometry(42, 64),
  new THREE.MeshStandardMaterial({
    color: 0x050505,
    roughness: 0.92,
    metalness: 0.08,
  })
);
ground.name = 'studio_ground';
ground.rotation.x = -Math.PI / 2;
ground.position.y = -1.2;
ground.receiveShadow = true;
scene.add(ground);

function makePerlageTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 512;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');
  ctx.fillStyle = '#b79a60';
  ctx.fillRect(0, 0, 512, 512);
  for (let y = -32; y < 544; y += 32) {
    for (let x = -32; x < 544; x += 32) {
      const ox = (Math.floor(y / 32) % 2) * 16;
      const cx = x + ox;
      const cy = y;
      const g = ctx.createRadialGradient(cx - 7, cy - 7, 2, cx, cy, 23);
      g.addColorStop(0, 'rgba(255,246,214,0.58)');
      g.addColorStop(0.55, 'rgba(190,160,100,0.22)');
      g.addColorStop(1, 'rgba(50,38,18,0.0)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(cx, cy, 23, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(3, 3);
  return tex;
}

function makeGenevaTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 512;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');
  ctx.fillStyle = '#c8b27a';
  ctx.fillRect(0, 0, 512, 512);
  for (let i = -512; i < 1024; i += 28) {
    const grad = ctx.createLinearGradient(i, 0, i + 28, 0);
    grad.addColorStop(0, 'rgba(255,255,255,0.02)');
    grad.addColorStop(0.45, 'rgba(255,250,225,0.28)');
    grad.addColorStop(0.55, 'rgba(70,55,25,0.18)');
    grad.addColorStop(1, 'rgba(255,255,255,0.02)');
    ctx.strokeStyle = grad;
    ctx.lineWidth = 22;
    ctx.beginPath();
    ctx.moveTo(i, 0);
    ctx.lineTo(i + 512, 512);
    ctx.stroke();
  }
  for (let i = 0; i < 2400; i++) {
    const x = Math.random() * 512;
    const y = Math.random() * 512;
    ctx.fillStyle = `rgba(255,255,255,${Math.random() * 0.035})`;
    ctx.fillRect(x, y, 1, 1);
  }
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  return tex;
}

function makeEngravingTexture(text: string): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 256;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = 'bold 58px Georgia';
  ctx.fillStyle = 'rgba(255,255,255,0.18)';
  ctx.fillText(text, 512, 126);
  ctx.fillStyle = 'rgba(18,14,8,0.92)';
  ctx.fillText(text, 512, 130);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeLabelTexture(text: string): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 128;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = 'rgba(8,8,8,0.78)';
  ctx.fillRect(4, 4, 504, 120);
  ctx.strokeStyle = 'rgba(255,255,255,0.38)';
  ctx.lineWidth = 3;
  ctx.strokeRect(4, 4, 504, 120);
  ctx.fillStyle = '#f4efe4';
  ctx.font = 'bold 34px Arial';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 256, 64);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

const perlageTexture = makePerlageTexture();
perlageTexture.anisotropy = renderer.capabilities.getMaxAnisotropy();
const genevaTexture = makeGenevaTexture();
genevaTexture.anisotropy = renderer.capabilities.getMaxAnisotropy();

const brassMat = new THREE.MeshPhysicalMaterial({
  color: 0xc9a24b,
  metalness: 1.0,
  roughness: 0.27,
  clearcoat: 0.35,
  clearcoatRoughness: 0.22,
  envMapIntensity: 1.25,
});

const steelMat = new THREE.MeshPhysicalMaterial({
  color: 0xcfd6df,
  metalness: 1.0,
  roughness: 0.2,
  clearcoat: 0.45,
  clearcoatRoughness: 0.15,
  envMapIntensity: 1.35,
});

const bluedMat = new THREE.MeshPhysicalMaterial({
  color: 0x1b3a6b,
  metalness: 0.92,
  roughness: 0.24,
  clearcoat: 0.5,
  clearcoatRoughness: 0.16,
  envMapIntensity: 1.2,
});

const goldMat = new THREE.MeshPhysicalMaterial({
  color: 0xd4af37,
  metalness: 1.0,
  roughness: 0.22,
  clearcoat: 0.4,
  envMapIntensity: 1.3,
});

const rubyMat = new THREE.MeshPhysicalMaterial({
  color: 0x9e0b1f,
  metalness: 0.0,
  roughness: 0.08,
  transmission: 0.42,
  thickness: 0.55,
  ior: 1.76,
  clearcoat: 1.0,
  clearcoatRoughness: 0.05,
  transparent: true,
  opacity: 0.96,
  envMapIntensity: 1.5,
});

const plateMat = new THREE.MeshPhysicalMaterial({
  color: 0xffffff,
  metalness: 0.88,
  roughness: 0.34,
  map: perlageTexture,
  bumpMap: perlageTexture,
  bumpScale: 0.018,
  clearcoat: 0.2,
  clearcoatRoughness: 0.3,
  envMapIntensity: 1.15,
});

const bridgeMat = new THREE.MeshPhysicalMaterial({
  color: 0xffffff,
  metalness: 0.9,
  roughness: 0.28,
  map: genevaTexture,
  bumpMap: genevaTexture,
  bumpScale: 0.012,
  clearcoat: 0.35,
  clearcoatRoughness: 0.2,
  envMapIntensity: 1.25,
});

const handMat = new THREE.MeshPhysicalMaterial({
  color: 0xe8edf5,
  metalness: 1.0,
  roughness: 0.16,
  clearcoat: 0.6,
  clearcoatRoughness: 0.1,
  envMapIntensity: 1.4,
});

const darkMat = new THREE.MeshStandardMaterial({
  color: 0x111111,
  metalness: 0.65,
  roughness: 0.38,
});

const parts: THREE.Object3D[] = [];
interface PartRecord {
  object: THREE.Object3D;
  base: THREE.Vector3;
  dir: THREE.Vector3;
  distance: number;
}
const partRecords: PartRecord[] = [];

interface LabelSprite {
  sprite: THREE.Sprite;
  target: THREE.Object3D;
  offset: THREE.Vector3;
}
const labelSprites: LabelSprite[] = [];

function addPart(
  obj: THREE.Object3D,
  name: string,
  customDir?: THREE.Vector3,
  distance?: number
): void {
  obj.name = name;
  scene.add(obj);
  parts.push(obj);
  const base = obj.position.clone();
  let dir = customDir
    ? customDir.clone()
    : new THREE.Vector3(obj.position.x, 0.35, obj.position.z);
  if (dir.lengthSq() < 1e-6) dir.set(0, 1, 0);
  dir.normalize();
  const dist =
    distance !== undefined ? distance : 8 + (partRecords.length % 5) * 1.4;
  partRecords.push({ object: obj, base, dir, distance: dist });
}

function gearShape(
  radius: number,
  teeth: number,
  module: number,
  innerRadius: number
): THREE.Shape {
  const shape = new THREE.Shape();
  const pitch = (Math.PI * 2) / teeth;
  const tipR = radius + module * 0.85;
  const rootR = Math.max(radius - module * 0.95, radius * 0.55);

  for (let i = 0; i < teeth; i++) {
    const a0 = i * pitch - pitch * 0.5;
    const a1 = i * pitch - pitch * 0.28;
    const a2 = i * pitch + pitch * 0.28;
    const a3 = i * pitch + pitch * 0.5;
    if (i === 0) {
      shape.moveTo(Math.cos(a0) * rootR, Math.sin(a0) * rootR);
    } else {
      shape.lineTo(Math.cos(a0) * rootR, Math.sin(a0) * rootR);
    }
    shape.lineTo(Math.cos(a1) * tipR, Math.sin(a1) * tipR);
    shape.lineTo(Math.cos(a2) * tipR, Math.sin(a2) * tipR);
    shape.lineTo(Math.cos(a3) * rootR, Math.sin(a3) * rootR);
  }
  shape.closePath();

  if (innerRadius > 0) {
    const hole = new THREE.Path();
    hole.absarc(0, 0, innerRadius, 0, Math.PI * 2, true);
    shape.holes.push(hole);
  }
  return shape;
}

function gearGeometry(
  radius: number,
  teeth: number,
  module: number,
  thickness: number,
  innerRadius: number
): THREE.ExtrudeGeometry {
  const shape = gearShape(radius, teeth, module, innerRadius);
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelSegments: 2,
    steps: 1,
    bevelSize: Math.min(module * 0.18, 0.04),
    bevelThickness: Math.min(module * 0.15, 0.03),
    curveSegments: 20,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

function internalGearGeometry(
  innerRadius: number,
  outerRadius: number,
  teeth: number,
  module: number,
  thickness: number
): THREE.ExtrudeGeometry {
  const shape = new THREE.Shape();
  shape.absarc(0, 0, outerRadius, 0, Math.PI * 2, false);

  const pitch = (Math.PI * 2) / teeth;
  const pts: THREE.Vector2[] = [];
  for (let i = 0; i < teeth; i++) {
    const a0 = i * pitch - pitch * 0.5;
    const a1 = i * pitch - pitch * 0.28;
    const a2 = i * pitch + pitch * 0.28;
    const a3 = i * pitch + pitch * 0.5;
    const rRoot = innerRadius + module * 0.25;
    const rTip = innerRadius - module * 0.85;
    pts.push(new THREE.Vector2(Math.cos(a0) * rRoot, Math.sin(a0) * rRoot));
    pts.push(new THREE.Vector2(Math.cos(a1) * rTip, Math.sin(a1) * rTip));
    pts.push(new THREE.Vector2(Math.cos(a2) * rTip, Math.sin(a2) * rTip));
    pts.push(new THREE.Vector2(Math.cos(a3) * rRoot, Math.sin(a3) * rRoot));
  }
  pts.reverse();

  const hole = new THREE.Path();
  hole.moveTo(pts[0].x, pts[0].y);
  for (let i = 1; i < pts.length; i++) hole.lineTo(pts[i].x, pts[i].y);
  hole.closePath();
  shape.holes.push(hole);

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelSegments: 2,
    steps: 1,
    bevelSize: 0.04,
    bevelThickness: 0.03,
    curveSegments: 32,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

function createWheel(
  name: string,
  teeth: number,
  module: number,
  thickness: number,
  material: THREE.Material,
  spokes: number,
  hubRadius: number,
  innerFactor: number
): THREE.Group {
  const radius = (module * teeth) / 2;
  const group = new THREE.Group();
  group.name = name;
  group.userData = { teeth, radius };

  const rim = new THREE.Mesh(
    gearGeometry(radius, teeth, module, thickness, radius * innerFactor),
    material
  );
  rim.name = `${name}_rim`;
  rim.castShadow = true;
  rim.receiveShadow = true;
  group.add(rim);

  const innerR = radius * innerFactor;
  const start = hubRadius * 0.8;
  const spokeLen = Math.max(0.1, innerR - start);
  const mid = start + spokeLen / 2;
  for (let i = 0; i < spokes; i++) {
    const angle = (i / spokes) * Math.PI * 2;
    const spoke = new THREE.Mesh(
      new THREE.BoxGeometry(
        spokeLen,
        thickness * 0.75,
        Math.max(0.16, radius * 0.07)
      ),
      material
    );
    spoke.name = `${name}_spoke_${i + 1}`;
    spoke.position.set(Math.cos(angle) * mid, 0, Math.sin(angle) * mid);
    spoke.rotation.y = -angle;
    spoke.castShadow = true;
    spoke.receiveShadow = true;
    group.add(spoke);
  }

  const hub = new THREE.Mesh(
    new THREE.CylinderGeometry(hubRadius, hubRadius, thickness * 1.4, 24),
    material
  );
  hub.name = `${name}_hub`;
  hub.castShadow = true;
  hub.receiveShadow = true;
  group.add(hub);

  return group;
}

function createPinion(
  name: string,
  leaves: number,
  module: number,
  thickness: number,
  material: THREE.Material
): THREE.Group {
  const radius = (module * leaves) / 2;
  const group = new THREE.Group();
  group.name = name;
  group.userData = { leaves, radius };

  const rim = new THREE.Mesh(
    gearGeometry(radius, leaves, module, thickness, radius * 0.25),
    material
  );
  rim.name = `${name}_teeth`;
  rim.castShadow = true;
  rim.receiveShadow = true;
  group.add(rim);

  const hub = new THREE.Mesh(
    new THREE.CylinderGeometry(radius * 0.35, radius * 0.35, thickness * 1.5, 16),
    material
  );
  hub.name = `${name}_hub`;
  hub.castShadow = true;
  hub.receiveShadow = true;
  group.add(hub);

  return group;
}

function roundedRectShape(w: number, h: number, r: number): THREE.Shape {
  const s = new THREE.Shape();
  const x = -w / 2;
  const y = -h / 2;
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

function createBridge(
  name: string,
  length: number,
  width: number,
  thickness: number,
  pos: THREE.Vector3,
  rotY: number,
  material: THREE.Material
): THREE.Mesh {
  const shape = roundedRectShape(length, width, Math.min(width * 0.45, 1.2));
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelSegments: 2,
    steps: 1,
    bevelSize: 0.1,
    bevelThickness: 0.08,
    curveSegments: 24,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  const mesh = new THREE.Mesh(geo, material);
  mesh.name = name;
  mesh.position.copy(pos);
  mesh.rotation.y = rotY;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

function createScrew(
  name: string,
  x: number,
  y: number,
  z: number,
  scale = 1
): THREE.Group {
  const group = new THREE.Group();
  group.name = name;
  group.position.set(x, y, z);

  const shaft = new THREE.Mesh(
    new THREE.CylinderGeometry(0.16 * scale, 0.16 * scale, 0.5 * scale, 16),
    bluedMat
  );
  shaft.name = `${name}_shaft`;
  shaft.position.y = -0.1 * scale;
  shaft.castShadow = true;
  group.add(shaft);

  const head = new THREE.Mesh(
    new THREE.CylinderGeometry(0.42 * scale, 0.42 * scale, 0.16 * scale, 24),
    bluedMat
  );
  head.name = `${name}_head`;
  head.position.y = 0.22 * scale;
  head.castShadow = true;
  head.receiveShadow = true;
  group.add(head);

  const slot = new THREE.Mesh(
    new THREE.BoxGeometry(0.62 * scale, 0.035 * scale, 0.1 * scale),
    darkMat
  );
  slot.name = `${name}_slot`;
  slot.position.y = 0.31 * scale;
  slot.rotation.y = 0.4;
  group.add(slot);

  return group;
}

function createJewel(name: string, pos: THREE.Vector3): THREE.Mesh {
  const mesh = new THREE.Mesh(
    new THREE.CylinderGeometry(0.28, 0.28, 0.14, 24),
    rubyMat
  );
  mesh.name = name;
  mesh.position.copy(pos);
  return mesh;
}

function createChaton(name: string, pos: THREE.Vector3): THREE.Mesh {
  const mesh = new THREE.Mesh(
    new THREE.TorusGeometry(0.38, 0.08, 8, 24),
    goldMat
  );
  mesh.name = name;
  mesh.rotation.x = Math.PI / 2;
  mesh.position.copy(pos);
  mesh.castShadow = true;
  return mesh;
}

function spiralGeometry(
  r0: number,
  r1: number,
  turns: number,
  tubeRadius: number,
  segments = 240
): THREE.TubeGeometry {
  const pts: THREE.Vector3[] = [];
  for (let i = 0; i <= segments; i++) {
    const u = i / segments;
    const a = u * Math.PI * 2 * turns;
    const r = r0 + (r1 - r0) * u;
    pts.push(new THREE.Vector3(Math.cos(a) * r, 0, Math.sin(a) * r));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  return new THREE.TubeGeometry(curve, segments, tubeRadius, 4, false);
}

function createHand(
  name: string,
  length: number,
  width: number,
  material: THREE.Material,
  tail = 0.6
): THREE.Group {
  const group = new THREE.Group();
  group.name = name;

  const shape = new THREE.Shape();
  shape.moveTo(-tail, -width * 0.5);
  shape.lineTo(length * 0.75, -width * 0.35);
  shape.lineTo(length, 0);
  shape.lineTo(length * 0.75, width * 0.35);
  shape.lineTo(-tail, width * 0.5);
  shape.closePath();

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: 0.08,
    bevelEnabled: true,
    bevelSegments: 1,
    steps: 1,
    bevelSize: 0.02,
    bevelThickness: 0.02,
    curveSegments: 8,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -0.04, 0);

  const blade = new THREE.Mesh(geo, material);
  blade.name = `${name}_blade`;
  blade.castShadow = true;
  group.add(blade);
  return group;
}

function createLabel(
  text: string,
  target: THREE.Object3D,
  offset: THREE.Vector3
): void {
  const tex = makeLabelTexture(text);
  const mat = new THREE.SpriteMaterial({
    map: tex,
    transparent: true,
    depthTest: false,
    depthWrite: false,
  });
  const sprite = new THREE.Sprite(mat);
  const safe = text.replace(/[^a-z0-9]+/gi, '_').toLowerCase();
  sprite.name = `label_${safe}`;
  const w = Math.max(3.8, Math.min(7.6, text.length * 0.13));
  sprite.scale.set(w, w * 0.25, 1);
  sprite.renderOrder = 100;
  scene.add(sprite);
  labelSprites.push({ sprite, target, offset });
}

const plateShape = new THREE.Shape();
plateShape.absarc(0, 0, 18.5, 0, Math.PI * 2, false);
const holeData: Array<[number, number, number]> = [
  [barrelPos.x, barrelPos.z, 0.95],
  [centerPos.x, centerPos.z, 0.95],
  [thirdPos.x, thirdPos.z, 0.95],
  [fourthPos.x, fourthPos.z, 0.95],
  [escapePos.x, escapePos.z, 0.8],
  [palletPos.x, palletPos.z, 0.75],
  [balancePos.x, balancePos.z, 0.9],
];
for (const [x, z, r] of holeData) {
  const hole = new THREE.Path();
  hole.absarc(x, -z, r, 0, Math.PI * 2, true);
  plateShape.holes.push(hole);
}
const plateGeo = new THREE.ExtrudeGeometry(plateShape, {
  depth: 0.8,
  bevelEnabled: true,
  bevelSegments: 2,
  steps: 1,
  bevelSize: 0.12,
  bevelThickness: 0.1,
  curveSegments: 64,
});
plateGeo.rotateX(-Math.PI / 2);
plateGeo.translate(0, -0.4, 0);
const mainPlate = new THREE.Mesh(plateGeo, plateMat);
mainPlate.name = 'main_plate';
mainPlate.castShadow = true;
mainPlate.receiveShadow = true;
addPart(mainPlate, 'main_plate', new THREE.Vector3(0, -1, 0), 6);

const barrelGroup = new THREE.Group();
barrelGroup.name = 'mainspring_barrel';
barrelGroup.position.set(barrelPos.x, 1.2, barrelPos.z);
barrelGroup.userData = {
  teeth: BARREL_TEETH,
  pinion: 0,
  radius: barrelRadius,
  pinionRadius: 0,
};

const barrelRim = new THREE.Mesh(
  gearGeometry(barrelRadius, BARREL_TEETH, MODULE, 0.35, barrelRadius * 0.72),
  brassMat
);
barrelRim.name = 'mainspring_barrel_rim';
barrelRim.castShadow = true;
barrelRim.receiveShadow = true;
barrelGroup.add(barrelRim);

const barrelDrum = new THREE.Mesh(
  new THREE.CylinderGeometry(
    barrelRadius * 0.94,
    barrelRadius * 0.94,
    0.9,
    64,
    1,
    true
  ),
  brassMat
);
barrelDrum.name = 'mainspring_barrel_drum';
barrelDrum.castShadow = true;
barrelDrum.receiveShadow = true;
barrelGroup.add(barrelDrum);

const barrelBottom = new THREE.Mesh(
  new THREE.CylinderGeometry(
    barrelRadius * 0.94,
    barrelRadius * 0.94,
    0.08,
    64
  ),
  brassMat
);
barrelBottom.name = 'mainspring_barrel_bottom';
barrelBottom.position.y = -0.45;
barrelBottom.castShadow = true;
barrelBottom.receiveShadow = true;
barrelGroup.add(barrelBottom);

addPart(barrelGroup, 'mainspring_barrel');

const mainspring = new THREE.Mesh(
  spiralGeometry(0.8, barrelRadius * 0.8, 7, 0.035, 300),
  bluedMat
);
mainspring.name = 'mainspring';
mainspring.position.set(barrelPos.x, 1.2, barrelPos.z);
mainspring.castShadow = true;
addPart(mainspring, 'mainspring', new THREE.Vector3(0, 1, 0), 10);

const arbor = new THREE.Mesh(
  new THREE.CylinderGeometry(0.32, 0.32, 3.2, 24),
  steelMat
);
arbor.name = 'arbor';
arbor.position.set(barrelPos.x, 1.2, barrelPos.z);
arbor.castShadow = true;
addPart(arbor, 'arbor');

const centerWheel = createWheel(
  'center_wheel',
  CENTER_TEETH,
  MODULE,
  0.18,
  steelMat,
  5,
  0.55,
  0.68
);
centerWheel.position.set(centerPos.x, 1.8, centerPos.z);
centerWheel.userData = {
  teeth: CENTER_TEETH,
  pinion: CENTER_PINION,
  radius: centerRadius,
  pinionRadius: centerPinionRadius,
};
addPart(centerWheel, 'center_wheel', new THREE.Vector3(0, 1, 0), 10);

const centerPinion = createPinion(
  'center_pinion',
  CENTER_PINION,
  MODULE,
  0.22,
  steelMat
);
centerPinion.position.set(centerPos.x, 1.2, centerPos.z);
addPart(centerPinion, 'center_pinion');

const thirdWheel = createWheel(
  'third_wheel',
  THIRD_TEETH,
  MODULE,
  0.18,
  steelMat,
  5,
  0.5,
  0.68
);
thirdWheel.position.set(thirdPos.x, 2.4, thirdPos.z);
thirdWheel.userData = {
  teeth: THIRD_TEETH,
  pinion: THIRD_PINION,
  radius: thirdRadius,
  pinionRadius: thirdPinionRadius,
};
addPart(thirdWheel, 'third_wheel');

const thirdPinion = createPinion(
  'third_pinion',
  THIRD_PINION,
  MODULE,
  0.22,
  steelMat
);
thirdPinion.position.set(thirdPos.x, 1.8, thirdPos.z);
addPart(thirdPinion, 'third_pinion');

const fourthWheel = createWheel(
  'fourth_wheel',
  FOURTH_TEETH,
  MODULE,
  0.18,
  steelMat,
  5,
  0.52,
  0.68
);
fourthWheel.position.set(fourthPos.x, 3.0, fourthPos.z);
fourthWheel.userData = {
  teeth: FOURTH_TEETH,
  pinion: FOURTH_PINION,
  radius: fourthRadius,
  pinionRadius: fourthPinionRadius,
};
addPart(fourthWheel, 'fourth_wheel');

const fourthPinion = createPinion(
  'fourth_pinion',
  FOURTH_PINION,
  MODULE,
  0.22,
  steelMat
);
fourthPinion.position.set(fourthPos.x, 2.4, fourthPos.z);
addPart(fourthPinion, 'fourth_pinion');

const escapeWheel = createWheel(
  'escape_wheel',
  ESCAPE_TEETH,
  MODULE,
  0.12,
  steelMat,
  5,
  0.18,
  0.55
);
escapeWheel.position.set(escapePos.x, 3.6, escapePos.z);
escapeWheel.userData = {
  teeth: ESCAPE_TEETH,
  pinion: ESCAPE_PINION,
  radius: escapeRadius,
  pinionRadius: escapePinionRadius,
};
addPart(escapeWheel, 'escape_wheel');

const escapePinion = createPinion(
  'escape_pinion',
  ESCAPE_PINION,
  MODULE,
  0.2,
  steelMat
);
escapePinion.position.set(escapePos.x, 3.0, escapePos.z);
addPart(escapePinion, 'escape_pinion');

const palletFork = new THREE.Group();
palletFork.name = 'pallet_fork';
palletFork.position.set(palletPos.x, 3.8, palletPos.z);

const palletHub = new THREE.Mesh(
  new THREE.CylinderGeometry(0.35, 0.35, 0.28, 20),
  steelMat
);
palletHub.name = 'pallet_fork_hub';
palletHub.castShadow = true;
palletFork.add(palletHub);

const palletArmGeo = new THREE.BoxGeometry(2.4, 0.18, 0.28);
const palletArmA = new THREE.Mesh(palletArmGeo, steelMat);
palletArmA.name = 'pallet_fork_arm_a';
palletArmA.position.x = 1.2;
palletArmA.castShadow = true;
palletFork.add(palletArmA);

const palletArmB = new THREE.Mesh(palletArmGeo, steelMat);
palletArmB.name = 'pallet_fork_arm_b';
palletArmB.position.x = -1.2;
palletArmB.castShadow = true;
palletFork.add(palletArmB);

const forkGeo = new THREE.BoxGeometry(0.8, 0.16, 0.18);
const forkA = new THREE.Mesh(forkGeo, steelMat);
forkA.name = 'pallet_fork_prong_a';
forkA.position.set(2.6, 0, 0.25);
forkA.castShadow = true;
palletFork.add(forkA);

const forkB = new THREE.Mesh(forkGeo, steelMat);
forkB.name = 'pallet_fork_prong_b';
forkB.position.set(2.6, 0, -0.25);
forkB.castShadow = true;
palletFork.add(forkB);

const palletStoneA = new THREE.Mesh(
  new THREE.BoxGeometry(0.35, 0.22, 0.22),
  rubyMat
);
palletStoneA.name = 'pallet_stone_entry';
palletStoneA.position.set(1.9, 0, 0.32);
palletFork.add(palletStoneA);

const palletStoneB = new THREE.Mesh(
  new THREE.BoxGeometry(0.35, 0.22, 0.22),
  rubyMat
);
palletStoneB.name = 'pallet_stone_exit';
palletStoneB.position.set(1.9, 0, -0.32);
palletFork.add(palletStoneB);

addPart(palletFork, 'pallet_fork');

const balanceWheel = new THREE.Group();
balanceWheel.name = 'balance_wheel';
balanceWheel.position.set(balancePos.x, 4.2, balancePos.z);

const balanceRim = new THREE.Mesh(
  new THREE.TorusGeometry(4.0, 0.32, 12, 64),
  steelMat
);
balanceRim.name = 'balance_wheel_rim';
balanceRim.rotation.x = Math.PI / 2;
balanceRim.castShadow = true;
balanceRim.receiveShadow = true;
balanceWheel.add(balanceRim);

for (let i = 0; i < 3; i++) {
  const angle = (i / 3) * Math.PI * 2;
  const spoke = new THREE.Mesh(
    new THREE.BoxGeometry(3.6, 0.18, 0.24),
    steelMat
  );
  spoke.name = `balance_wheel_spoke_${i + 1}`;
  spoke.position.set(Math.cos(angle) * 1.8, 0, Math.sin(angle) * 1.8);
  spoke.rotation.y = -angle;
  spoke.castShadow = true;
  balanceWheel.add(spoke);
}

const balanceHub = new THREE.Mesh(
  new THREE.CylinderGeometry(0.5, 0.5, 0.5, 24),
  steelMat
);
balanceHub.name = 'balance_wheel_hub';
balanceHub.castShadow = true;
balanceWheel.add(balanceHub);

for (let i = 0; i < 8; i++) {
  const angle = (i / 8) * Math.PI * 2;
  const screw = new THREE.Mesh(
    new THREE.CylinderGeometry(0.12, 0.12, 0.25, 8),
    goldMat
  );
  screw.name = `balance_screw_${i + 1}`;
  screw.position.set(Math.cos(angle) * 4.0, 0.2, Math.sin(angle) * 4.0);
  screw.castShadow = true;
  balanceWheel.add(screw);
}

const balanceStaff = new THREE.Mesh(
  new THREE.CylinderGeometry(0.18, 0.18, 2.0, 16),
  steelMat
);
balanceStaff.name = 'balance_staff';
balanceStaff.position.y = -0.55;
balanceStaff.castShadow = true;
balanceWheel.add(balanceStaff);

addPart(balanceWheel, 'balance_wheel');

const hairspring = new THREE.Group();
hairspring.name = 'hairspring';
hairspring.position.set(balancePos.x, 4.8, balancePos.z);
const hairspringCoil = new THREE.Mesh(
  spiralGeometry(0.35, 3.2, 6, 0.025, 300),
  bluedMat
);
hairspringCoil.name = 'hairspring_coil';
hairspringCoil.castShadow = true;
hairspring.add(hairspringCoil);
addPart(hairspring, 'hairspring', new THREE.Vector3(0, 1, 0), 12);

const stud = new THREE.Mesh(
  new THREE.CylinderGeometry(0.18, 0.18, 0.5, 16),
  steelMat
);
stud.name = 'stud';
stud.position.set(balancePos.x + 3.2, 5.2, balancePos.z);
stud.castShadow = true;
addPart(stud, 'stud');

const barrelBridge = createBridge(
  'barrel_bridge',
  11.5,
  3.6,
  0.35,
  new THREE.Vector3(barrelPos.x / 2, 5.2, 0),
  0,
  bridgeMat
);
addPart(barrelBridge, 'barrel_bridge');

const trainMid = new THREE.Vector3(
  (centerPos.x + fourthPos.x) / 2,
  5.0,
  (centerPos.z + fourthPos.z) / 2
);
const trainAngle = -Math.atan2(fourthPos.z - centerPos.z, fourthPos.x - centerPos.x);
const trainBridge = createBridge(
  'train_bridge',
  10.5,
  3.4,
  0.35,
  trainMid,
  trainAngle,
  bridgeMat
);
addPart(trainBridge, 'train_bridge');

const engravingTex = makeEngravingTexture(
  'UNITAS 6497 17 JEWELS SWISS MADE'
);
const engravingMat = new THREE.MeshBasicMaterial({
  map: engravingTex,
  transparent: true,
  depthWrite: false,
  polygonOffset: true,
  polygonOffsetFactor: -2,
});
const engraving = new THREE.Mesh(
  new THREE.PlaneGeometry(8.0, 2.0),
  engravingMat
);
engraving.name = 'engraving';
engraving.rotation.x = -Math.PI / 2;
engraving.position.set(0, 0.2, 0);
engraving.renderOrder = 2;
trainBridge.add(engraving);

const balanceCock = createBridge(
  'balance_cock',
  9.0,
  3.2,
  0.35,
  new THREE.Vector3(balancePos.x, 5.8, balancePos.z),
  0,
  bridgeMat
);
addPart(balanceCock, 'balance_cock');

const cannonPinion = createPinion(
  'cannon_pinion',
  12,
  MODULE,
  0.22,
  steelMat
);
cannonPinion.position.set(centerPos.x, 4.0, centerPos.z);
addPart(cannonPinion, 'cannon_pinion');

const minutePinion = createPinion(
  'minute_pinion',
  10,
  MODULE,
  0.22,
  steelMat
);
minutePinion.position.set(1.76, 4.0, 0);
addPart(minutePinion, 'minute_pinion');

const minuteWheel = createWheel(
  'minute_wheel',
  30,
  MODULE,
  0.18,
  steelMat,
  4,
  0.45,
  0.65
);
minuteWheel.position.set(1.76, 4.4, 0);
addPart(minuteWheel, 'minute_wheel');

const hourWheel = new THREE.Mesh(
  internalGearGeometry(4.0, 4.8, 50, MODULE, 0.18),
  steelMat
);
hourWheel.name = 'hour_wheel';
hourWheel.position.set(centerPos.x, 4.4, centerPos.z);
hourWheel.castShadow = true;
hourWheel.receiveShadow = true;
hourWheel.userData = { teeth: 50, radius: 4.0 };
addPart(hourWheel, 'hour_wheel');

const ratchetWheel = createWheel(
  'ratchet_wheel',
  30,
  MODULE,
  0.18,
  steelMat,
  5,
  0.45,
  0.65
);
ratchetWheel.position.set(barrelPos.x, 4.8, barrelPos.z);
addPart(ratchetWheel, 'ratchet_wheel');

const click = new THREE.Group();
click.name = 'click';
click.position.set(barrelPos.x + 2.8, 4.8, barrelPos.z + 0.8);
const clickArm = new THREE.Mesh(
  new THREE.BoxGeometry(2.0, 0.18, 0.35),
  steelMat
);
clickArm.name = 'click_arm';
clickArm.castShadow = true;
click.add(clickArm);
const clickTip = new THREE.Mesh(
  new THREE.BoxGeometry(0.45, 0.2, 0.45),
  steelMat
);
clickTip.name = 'click_tip';
clickTip.position.set(-1.0, 0, 0);
clickTip.castShadow = true;
click.add(clickTip);
addPart(click, 'click');

const stem = new THREE.Mesh(
  new THREE.CylinderGeometry(0.22, 0.22, 6.0, 16),
  steelMat
);
stem.name = 'stem';
stem.rotation.z = Math.PI / 2;
stem.position.set(-15.0, 1.5, 0);
stem.castShadow = true;
addPart(stem, 'stem');

const crown = new THREE.Mesh(
  new THREE.CylinderGeometry(1.2, 1.2, 1.6, 32),
  steelMat
);
crown.name = 'crown';
crown.rotation.z = Math.PI / 2;
crown.position.set(-18.2, 1.5, 0);
crown.castShadow = true;
addPart(crown, 'crown');

const settingLever = new THREE.Group();
settingLever.name = 'setting_lever';
settingLever.position.set(-12.5, 2.0, 0.8);
const settingArm = new THREE.Mesh(
  new THREE.BoxGeometry(3.0, 0.2, 0.5),
  steelMat
);
settingArm.name = 'setting_lever_arm';
settingArm.castShadow = true;
settingLever.add(settingArm);
const settingPivot = new THREE.Mesh(
  new THREE.CylinderGeometry(0.25, 0.25, 0.4, 16),
  steelMat
);
settingPivot.name = 'setting_lever_pivot';
settingPivot.castShadow = true;
settingLever.add(settingPivot);
addPart(settingLever, 'setting_lever');

const screwPositions: Array<[number, number, number]> = [
  [-3.36, 5.55, -1.4],
  [-3.36, 5.55, 1.4],
  [2.0, 5.35, 2.0],
  [5.5, 5.35, 4.5],
  [balancePos.x - 2.5, 6.15, balancePos.z - 1.0],
  [balancePos.x + 2.5, 6.15, balancePos.z + 1.0],
  [10.0, 0.65, -8.0],
  [-10.0, 0.65, 8.0],
];
for (let i = 0; i < screwPositions.length; i++) {
  const [x, y, z] = screwPositions[i];
  const screw = createScrew(`screw_${i + 1}`, x, y, z, 1.0);
  addPart(screw, `screw_${i + 1}`);
}

const jewelPositions: THREE.Vector3[] = [
  new THREE.Vector3(barrelPos.x, 5.2, barrelPos.z),
  new THREE.Vector3(centerPos.x, 5.2, centerPos.z),
  new THREE.Vector3(thirdPos.x, 5.2, thirdPos.z),
  new THREE.Vector3(fourthPos.x, 5.2, fourthPos.z),
  new THREE.Vector3(escapePos.x, 4.2, escapePos.z),
  new THREE.Vector3(palletPos.x, 4.2, palletPos.z),
  new THREE.Vector3(balancePos.x, 6.0, balancePos.z),
  new THREE.Vector3(0, 4.6, 0),
  new THREE.Vector3(1.76, 4.6, 0),
  new THREE.Vector3(0, 4.8, 0),
  new THREE.Vector3(barrelPos.x, 4.9, barrelPos.z),
  new THREE.Vector3(barrelPos.x + 2.8, 4.9, barrelPos.z + 0.8),
  new THREE.Vector3(-12.5, 2.2, 0.8),
  new THREE.Vector3(-15.0, 1.8, 0),
  new THREE.Vector3(-18.2, 1.8, 0),
  new THREE.Vector3(fourthPos.x, 5.8, fourthPos.z),
  new THREE.Vector3(thirdPos.x, 5.8, thirdPos.z),
];
for (let i = 0; i < jewelPositions.length; i++) {
  const jewel = createJewel(`jewel_${i + 1}`, jewelPositions[i]);
  addPart(jewel, `jewel_${i + 1}`);
}
for (let i = 0; i < 5; i++) {
  const pos = jewelPositions[i].clone();
  pos.y += 0.06;
  const chaton = createChaton(`chaton_${i + 1}`, pos);
  addPart(chaton, `chaton_${i + 1}`);
}

const minuteHand = createHand('minute_hand', 7.2, 0.45, handMat, 0.8);
minuteHand.position.set(centerPos.x, 6.2, centerPos.z);
addPart(minuteHand, 'minute_hand', new THREE.Vector3(0, 1, 0), 14);

const hourHand = createHand('hour_hand', 4.8, 0.62, handMat, 0.7);
hourHand.position.set(centerPos.x, 6.0, centerPos.z);
addPart(hourHand, 'hour_hand', new THREE.Vector3(0, 1, 0), 15);

const secondHand = createHand('second_hand', 5.2, 0.16, handMat, 1.0);
secondHand.position.set(fourthPos.x, 6.1, fourthPos.z);
addPart(secondHand, 'second_hand', new THREE.Vector3(0, 1, 0), 13);

const centerCap = new THREE.Mesh(
  new THREE.CylinderGeometry(0.32, 0.32, 0.25, 20),
  steelMat
);
centerCap.name = 'center_cap';
centerCap.position.set(centerPos.x, 6.45, centerPos.z);
centerCap.castShadow = true;
addPart(centerCap, 'center_cap', new THREE.Vector3(0, 1, 0), 16);

const secondCap = new THREE.Mesh(
  new THREE.CylinderGeometry(0.22, 0.22, 0.2, 16),
  steelMat
);
secondCap.name = 'second_cap';
secondCap.position.set(fourthPos.x, 6.3, fourthPos.z);
secondCap.castShadow = true;
addPart(secondCap, 'second_cap', new THREE.Vector3(0, 1, 0), 15);

createLabel('MAINSPRING BARREL', barrelGroup, new THREE.Vector3(0, 2.4, 0));
createLabel('CENTER WHEEL', centerWheel, new THREE.Vector3(0, 2.0, 0));
createLabel('THIRD WHEEL', thirdWheel, new THREE.Vector3(0, 2.0, 0));
createLabel('FOURTH WHEEL', fourthWheel, new THREE.Vector3(0, 2.0, 0));
createLabel('ESCAPE WHEEL', escapeWheel, new THREE.Vector3(0, 1.6, 0));
createLabel('PALLET FORK', palletFork, new THREE.Vector3(0, 1.8, 0));
createLabel('BALANCE WHEEL', balanceWheel, new THREE.Vector3(0, 2.0, 0));
createLabel('HAIRSPRING', hairspring, new THREE.Vector3(0, 1.6, 0));
createLabel('BALANCE COCK', balanceCock, new THREE.Vector3(0, 1.5, 0));
createLabel('RATCHET WHEEL', ratchetWheel, new THREE.Vector3(0, 1.8, 0));
createLabel('CROWN', crown, new THREE.Vector3(0, 1.4, 0));
createLabel('MAIN PLATE', mainPlate, new THREE.Vector3(-10.0, 2.0, -10.0));

let t = 0;
let currentExplode = 0;
let targetExplode = 0;
let explodeAnimating = false;
let paused = false;

function computeState() {
  const k = Math.floor(5 * t);
  const tau = k / 5;
  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = -k * ((2 * Math.PI) / 30);
  const fourth = (2 * Math.PI * tau) / 60;
  const third = -fourth * (FOURTH_PINION / THIRD_TEETH);
  const center = (2 * Math.PI * tau) / 3600;
  const barrel = -center * (CENTER_PINION / BARREL_TEETH);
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

function applyExplode(f: number): void {
  const clamped = Math.max(0, Math.min(1, f));
  for (const rec of partRecords) {
    rec.object.position
      .copy(rec.base)
      .addScaledVector(rec.dir, rec.distance * clamped);
  }
}

function setExplodeImmediate(f: number): void {
  const clamped = Math.max(0, Math.min(1, f));
  currentExplode = clamped;
  targetExplode = clamped;
  explodeAnimating = false;
  applyExplode(clamped);
}

function toggleExplode(): void {
  targetExplode = currentExplode < 0.5 ? 1 : 0;
  explodeAnimating = true;
}

function updateVisuals(): void {
  const s = computeState();

  barrelGroup.rotation.y = s.barrel;
  mainspring.rotation.y = s.barrel * 0.65;
  centerWheel.rotation.y = s.center;
  centerPinion.rotation.y = s.center;
  thirdWheel.rotation.y = s.third;
  thirdPinion.rotation.y = s.third;
  fourthWheel.rotation.y = s.fourth;
  fourthPinion.rotation.y = s.fourth;
  escapeWheel.rotation.y = s.escape;
  escapePinion.rotation.y = s.escape;
  palletFork.rotation.y = s.pallet;
  balanceWheel.rotation.y = s.balance;
  hairspring.rotation.y = s.balance * 0.08;
  hairspring.scale.setScalar(1 + 0.045 * Math.sin(2 * Math.PI * 2.5 * s.t));

  cannonPinion.rotation.y = s.minute;
  minutePinion.rotation.y = -s.minute * (12 / 10);
  minuteWheel.rotation.y = -s.minute * (12 / 10);
  hourWheel.rotation.y = s.hour;

  minuteHand.rotation.y = s.minute;
  hourHand.rotation.y = s.hour;
  secondHand.rotation.y = s.second;

  ratchetWheel.rotation.y = s.barrel * 0.15;

  for (const label of labelSprites) {
    label.sprite.position.copy(label.target.position).add(label.offset);
  }
}

const watch = {
  paused: false,
  reset(): void {
    t = 0;
    updateVisuals();
  },
  step(dt: number): void {
    t += dt;
  },
  state: computeState,
  explode: setExplodeImmediate,
  parts,
};

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__watch = watch;
(window as any).__ready = false;

const button = document.createElement('button');
button.textContent = 'Explode / Assemble (E)';
button.style.cssText =
  'position:fixed;left:16px;bottom:16px;z-index:10;padding:10px 14px;border:1px solid rgba(255,255,255,0.35);border-radius:8px;background:rgba(15,15,15,0.82);color:#f4efe4;font:14px Arial;cursor:pointer;backdrop-filter:blur(6px);';
button.addEventListener('click', () => toggleExplode());
document.body.appendChild(button);

window.addEventListener('keydown', (event) => {
  if (event.repeat) return;
  if (event.key === 'e' || event.key === 'E') {
    toggleExplode();
  }
});

function onResize(): void {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}
window.addEventListener('resize', onResize);

const clock = new THREE.Clock();
let firstFrame = true;

function animate(): void {
  const dt = Math.min(clock.getDelta(), 1 / 30);

  if (!watch.paused) {
    watch.step(dt);
  }

  if (explodeAnimating) {
    const k = 1 - Math.exp(-dt * 5.5);
    currentExplode += (targetExplode - currentExplode) * k;
    if (Math.abs(targetExplode - currentExplode) < 0.001) {
      currentExplode = targetExplode;
      explodeAnimating = false;
    }
    applyExplode(currentExplode);
  }

  updateVisuals();
  controls.update();
  renderer.render(scene, camera);

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
}

renderer.setAnimationLoop(animate);
```