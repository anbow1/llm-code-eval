```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const renderer = new THREE.WebGLRenderer({ antialias: true, logarithmicDepthBuffer: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x000000);
scene.fog = new THREE.FogExp2(0xb9c9da, 0.00005);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 20000000);
camera.position.set(0, 4, 95);
const cameraTarget = new THREE.Vector3(0, 35, 0);
camera.lookAt(cameraTarget);

const composer = new EffectComposer(renderer);
composer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
composer.setSize(window.innerWidth, window.innerHeight);
composer.addPass(new RenderPass(scene, camera));
composer.addPass(new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.9, 0.6, 0.82));
composer.addPass(new OutputPass());

const sunDir = new THREE.Vector3(0.45, 0.55, -0.7).normalize();
const sun = new THREE.DirectionalLight(0xfff1dd, 3.2);
sun.position.copy(sunDir).multiplyScalar(1200);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -140;
sun.shadow.camera.right = 140;
sun.shadow.camera.top = 140;
sun.shadow.camera.bottom = -140;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 3000;
sun.shadow.bias = -0.0004;
sun.shadow.camera.updateProjectionMatrix();
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0xbfd8ff, 0x4a5a3a, 0.9);
scene.add(hemi);

function makeCanvas(width: number, height: number): HTMLCanvasElement {
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  return canvas;
}

function makeConcreteTexture(): THREE.CanvasTexture {
  const canvas = makeCanvas(512, 512);
  const ctx = canvas.getContext('2d')!;
  ctx.fillStyle = '#9b9b92';
  ctx.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 16000; i++) {
    const v = 100 + Math.floor(Math.random() * 80);
    ctx.fillStyle = `rgba(${v},${v},${v},0.18)`;
    const s = 1 + Math.random() * 3;
    ctx.fillRect(Math.random() * 512, Math.random() * 512, s, s);
  }
  ctx.strokeStyle = 'rgba(55,55,55,0.25)';
  ctx.lineWidth = 1;
  for (let i = 0; i < 18; i++) {
    ctx.beginPath();
    let x = Math.random() * 512;
    let y = Math.random() * 512;
    ctx.moveTo(x, y);
    for (let j = 0; j < 4; j++) {
      x += (Math.random() - 0.5) * 80;
      y += (Math.random() - 0.5) * 80;
      ctx.lineTo(x, y);
    }
    ctx.stroke();
  }
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(4, 4);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function makeGroundTexture(): THREE.CanvasTexture {
  const canvas = makeCanvas(2048, 1024);
  const ctx = canvas.getContext('2d')!;
  ctx.fillStyle = '#4f6b3a';
  ctx.fillRect(0, 0, 2048, 1024);
  for (let i = 0; i < 45000; i++) {
    const r = 1 + Math.random() * 6;
    const g = 70 + Math.floor(Math.random() * 60);
    const b = 35 + Math.floor(Math.random() * 40);
    ctx.fillStyle = `rgba(${40 + Math.floor(Math.random() * 40)},${g},${b},0.25)`;
    ctx.beginPath();
    ctx.arc(Math.random() * 2048, Math.random() * 1024, r, 0, Math.PI * 2);
    ctx.fill();
  }
  for (let i = 0; i < 120; i++) {
    const x = Math.random() * 2048;
    const y = Math.random() * 1024;
    const rx = 20 + Math.random() * 80;
    const ry = 10 + Math.random() * 40;
    ctx.fillStyle = `rgba(${35 + Math.floor(Math.random() * 30)},${60 + Math.floor(Math.random() * 40)},${30 + Math.floor(Math.random() * 20)},0.18)`;
    ctx.beginPath();
    ctx.ellipse(x, y, rx, ry, Math.random() * Math.PI, 0, Math.PI * 2);
    ctx.fill();
  }
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function drawFlag(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number): void {
  const stripeH = h / 13;
  for (let i = 0; i < 13; i++) {
    ctx.fillStyle = i % 2 === 0 ? '#b22234' : '#ffffff';
    ctx.fillRect(x, y + i * stripeH, w, stripeH);
  }
  ctx.fillStyle = '#3c3b6e';
  ctx.fillRect(x, y, w * 0.4, h * 0.54);
  ctx.fillStyle = '#ffffff';
  for (let r = 0; r < 5; r++) {
    for (let c = 0; c < 6; c++) {
      const sx = x + 4 + c * (w * 0.4 - 8) / 6;
      const sy = y + 3 + r * (h * 0.54 - 6) / 5;
      ctx.beginPath();
      ctx.arc(sx, sy, 1.2, 0, Math.PI * 2);
      ctx.fill();
    }
  }
}

function makeRocketTexture(): THREE.CanvasTexture {
  const canvas = makeCanvas(1024, 512);
  const ctx = canvas.getContext('2d')!;
  ctx.fillStyle = '#f3f3ef';
  ctx.fillRect(0, 0, 1024, 512);
  ctx.strokeStyle = 'rgba(0,0,0,0.08)';
  ctx.lineWidth = 2;
  for (let x = 0; x < 1024; x += 64) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, 512);
    ctx.stroke();
  }
  ctx.strokeStyle = 'rgba(0,0,0,0.12)';
  for (let y = 0; y < 512; y += 128) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(1024, y);
    ctx.stroke();
  }
  drawFlag(ctx, 720, 110, 150, 85);
  ctx.fillStyle = '#111111';
  ctx.font = 'bold 72px Arial, sans-serif';
  ctx.fillText('FALCON 9', 150, 300);
  ctx.font = 'bold 28px Arial, sans-serif';
  ctx.fillText('USA', 160, 350);
  ctx.font = '20px Arial, sans-serif';
  ctx.fillText('FALCON 9', 760, 300);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function makeSoftCircleTexture(): THREE.CanvasTexture {
  const canvas = makeCanvas(128, 128);
  const ctx = canvas.getContext('2d')!;
  const grad = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  grad.addColorStop(0, 'rgba(255,255,255,1)');
  grad.addColorStop(0.35, 'rgba(255,255,255,0.65)');
  grad.addColorStop(0.7, 'rgba(255,255,255,0.18)');
  grad.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 128, 128);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeEarthTexture(): THREE.CanvasTexture {
  const canvas = makeCanvas(1024, 512);
  const ctx = canvas.getContext('2d')!;
  ctx.fillStyle = '#1b4f72';
  ctx.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 90; i++) {
    const x = Math.random() * 1024;
    const y = 60 + Math.random() * 392;
    const rx = 20 + Math.random() * 120;
    const ry = 10 + Math.random() * 70;
    const green = Math.random() < 0.7;
    ctx.fillStyle = green
      ? `rgba(${45 + Math.floor(Math.random() * 40)},${80 + Math.floor(Math.random() * 50)},${40 + Math.floor(Math.random() * 30)},0.9)`
      : `rgba(${120 + Math.floor(Math.random() * 50)},${100 + Math.floor(Math.random() * 40)},${60 + Math.floor(Math.random() * 30)},0.85)`;
    ctx.beginPath();
    ctx.ellipse(x, y, rx, ry, Math.random() * Math.PI, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.fillStyle = 'rgba(235,245,250,0.9)';
  ctx.fillRect(0, 0, 1024, 24);
  ctx.fillRect(0, 488, 1024, 24);
  for (let i = 0; i < 12000; i++) {
    const v = 200 + Math.floor(Math.random() * 55);
    ctx.fillStyle = `rgba(${v},${v},${v},0.05)`;
    ctx.fillRect(Math.random() * 1024, Math.random() * 512, 2, 2);
  }
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

const concreteTex = makeConcreteTexture();
const groundTex = makeGroundTexture();
const rocketTex = makeRocketTexture();
const smokeTexture = makeSoftCircleTexture();
const earthTex = makeEarthTexture();

const concreteMat = new THREE.MeshStandardMaterial({ map: concreteTex, roughness: 0.95, metalness: 0.0 });
const groundMat = new THREE.MeshStandardMaterial({ map: groundTex, roughness: 1.0, metalness: 0.0 });
const oceanMat = new THREE.MeshStandardMaterial({ color: 0x1b4f72, roughness: 0.25, metalness: 0.05 });
const beachMat = new THREE.MeshStandardMaterial({ color: 0xc2b280, roughness: 1.0 });
const roadMat = new THREE.MeshStandardMaterial({ color: 0x3b3b3b, roughness: 0.9 });
const metalMat = new THREE.MeshStandardMaterial({ color: 0x3a3f45, roughness: 0.55, metalness: 0.8 });
const darkMetalMat = new THREE.MeshStandardMaterial({ color: 0x1d2024, roughness: 0.6, metalness: 0.7 });
const whiteMat = new THREE.MeshStandardMaterial({ color: 0xf2f2ee, roughness: 0.45, metalness: 0.05 });
const rocketBodyMat = new THREE.MeshStandardMaterial({ map: rocketTex, roughness: 0.5, metalness: 0.05 });
const darkConcreteMat = new THREE.MeshStandardMaterial({ color: 0x2a2a28, roughness: 1.0 });

function addGroundPlane(width: number, length: number, x: number, z: number, material: THREE.Material, rotY = 0, y = 0.06): THREE.Mesh {
  const geo = new THREE.PlaneGeometry(width, length);
  geo.rotateX(-Math.PI / 2);
  const mesh = new THREE.Mesh(geo, material);
  mesh.position.set(x, y, z);
  mesh.rotation.y = rotY;
  mesh.receiveShadow = true;
  scene.add(mesh);
  return mesh;
}

addGroundPlane(40000, 20400, 0, 9800, groundMat, 0, 0.02);
addGroundPlane(40000, 20000, 0, -10400, oceanMat, 0, 0.04);
addGroundPlane(40000, 80, 0, -360, beachMat, 0, 0.05);

addGroundPlane(12, 3000, 250, 1000, roadMat, 0, 0.06);
addGroundPlane(12, 3000, -350, 1000, roadMat, 0, 0.06);
addGroundPlane(3000, 12, 0, 300, roadMat, 0, 0.06);
addGroundPlane(3000, 12, 0, -150, roadMat, 0, 0.06);

const buildingMats = [
  new THREE.MeshStandardMaterial({ color: 0xb9b7ad, roughness: 0.9 }),
  new THREE.MeshStandardMaterial({ color: 0x8f9699, roughness: 0.8 }),
  new THREE.MeshStandardMaterial({ color: 0xd0c9b8, roughness: 0.9 }),
  new THREE.MeshStandardMaterial({ color: 0x7b8588, roughness: 0.85 })
];

for (let i = 0; i < 18; i++) {
  let x = 0;
  let z = 0;
  for (let attempt = 0; attempt < 30; attempt++) {
    x = (Math.random() - 0.5) * 3000;
    z = 200 + Math.random() * 2500;
    if (x * x + z * z > 180 * 180) break;
  }
  const w = 10 + Math.random() * 30;
  const d = 10 + Math.random() * 30;
  const h = 4 + Math.random() * 10;
  const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), buildingMats[i % buildingMats.length]);
  b.position.set(x, h / 2, z);
  b.castShadow = true;
  b.receiveShadow = true;
  scene.add(b);
}

const bushGeo = new THREE.IcosahedronGeometry(1, 0);
const bushMat = new THREE.MeshStandardMaterial({ color: 0x3f5a2a, roughness: 1.0, flatShading: true });
const bushCount = 500;
const bushes = new THREE.InstancedMesh(bushGeo, bushMat, bushCount);
const dummy = new THREE.Object3D();
let placed = 0;
while (placed < bushCount) {
  const x = (Math.random() - 0.5) * 6000;
  const z = -300 + Math.random() * 5000;
  if (x * x + z * z < 160 * 160) continue;
  const s = 1 + Math.random() * 4;
  dummy.position.set(x, s * 0.45, z);
  dummy.scale.set(s, s * 0.6, s);
  dummy.rotation.y = Math.random() * Math.PI * 2;
  dummy.updateMatrix();
  bushes.setMatrixAt(placed, dummy.matrix);
  placed++;
}
bushes.instanceMatrix.needsUpdate = true;
bushes.receiveShadow = true;
scene.add(bushes);

const unitCylinder = new THREE.CylinderGeometry(1, 1, 1, 6);
const upVec = new THREE.Vector3(0, 1, 0);

function addBeam(parent: THREE.Object3D, a: THREE.Vector3, b: THREE.Vector3, radius: number, material: THREE.Material): void {
  const dir = new THREE.Vector3().subVectors(b, a);
  const len = dir.length();
  if (len < 1e-6) return;
  const mesh = new THREE.Mesh(unitCylinder, material);
  mesh.position.copy(a).add(b).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(upVec, dir.normalize());
  mesh.scale.set(radius, len, radius);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
}

function createLattice(height: number, base: number, top: number, segments: number, material: THREE.Material): THREE.Group {
  const group = new THREE.Group();
  const bc = [
    [-base / 2, -base / 2],
    [base / 2, -base / 2],
    [base / 2, base / 2],
    [-base / 2, base / 2]
  ];
  const tc = [
    [-top / 2, -top / 2],
    [top / 2, -top / 2],
    [top / 2, top / 2],
    [-top / 2, top / 2]
  ];
  const level = (s: number, i: number): THREE.Vector3 => {
    const t = s / segments;
    const x = bc[i][0] + (tc[i][0] - bc[i][0]) * t;
    const z = bc[i][1] + (tc[i][1] - bc[i][1]) * t;
    return new THREE.Vector3(x, height * t, z);
  };
  for (let i = 0; i < 4; i++) addBeam(group, level(0, i), level(segments, i), 0.18, material);
  for (let s = 0; s <= segments; s++) {
    for (let i = 0; i < 4; i++) addBeam(group, level(s, i), level(s, (i + 1) % 4), 0.11, material);
  }
  for (let s = 0; s < segments; s++) {
    for (let i = 0; i < 4; i++) {
      addBeam(group, level(s, i), level(s + 1, (i + 1) % 4), 0.09, material);
      addBeam(group, level(s, (i + 1) % 4), level(s + 1, i), 0.09, material);
    }
  }
  const beaconMat = new THREE.MeshStandardMaterial({ color: 0xff2222, emissive: 0xff0000, emissiveIntensity: 2 });
  const beacon = new THREE.Mesh(new THREE.SphereGeometry(0.7, 8, 8), beaconMat);
  beacon.position.y = height + 0.8;
  group.add(beacon);
  return group;
}

function addBox(parent: THREE.Object3D, w: number, h: number, d: number, x: number, y: number, z: number, material: THREE.Material): THREE.Mesh {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), material);
  mesh.position.set(x, y, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
  return mesh;
}

const padGroup = new THREE.Group();
scene.add(padGroup);
addBox(padGroup, 80, 1, 34, 0, -0.5, 23, concreteMat);
addBox(padGroup, 80, 1, 34, 0, -0.5, -23, concreteMat);
addBox(padGroup, 10, 1, 12, -35, -0.5, 0, concreteMat);
addBox(padGroup, 10, 1, 12, 35, -0.5, 0, concreteMat);
addBox(padGroup, 60, 0.5, 12, 0, -2.2, 0, darkConcreteMat);
addBox(padGroup, 60, 2.5, 1, 0, -1.0, 6.5, darkConcreteMat);
addBox(padGroup, 60, 2.5, 1, 0, -1.0, -6.5, darkConcreteMat);

const tower = createLattice(85, 8, 5, 10, metalMat);
tower.position.set(-16, 0, 14);
scene.add(tower);
addBeam(scene, new THREE.Vector3(-12, 52, 14), new THREE.Vector3(-2, 52, 0), 0.35, metalMat);

const mastPositions: [number, number][] = [[70, 70], [-70, 70], [0, -80]];
for (const [mx, mz] of mastPositions) {
  const mast = createLattice(120, 5, 1.5, 8, metalMat);
  mast.position.set(mx, 0, mz);
  scene.add(mast);
}

const rocketGroup = new THREE.Group();
scene.add(rocketGroup);

const engineSection = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 4.6, 32), darkMetalMat);
engineSection.position.y = 3.7;
rocketGroup.add(engineSection);

const nozzleGeo = new THREE.CylinderGeometry(0.28, 0.55, 1.4, 12, 1, true);
const nozzleMat = new THREE.MeshStandardMaterial({ color: 0x2a2a2a, metalness: 0.9, roughness: 0.4, side: THREE.DoubleSide });
for (let i = 0; i < 9; i++) {
  const angle = i === 8 ? 0 : (i / 8) * Math.PI * 2;
  const radius = i === 8 ? 0 : 0.95;
  const nozzle = new THREE.Mesh(nozzleGeo, nozzleMat);
  nozzle.position.set(Math.cos(angle) * radius, 0.7, Math.sin(angle) * radius);
  rocketGroup.add(nozzle);
}

const firstStage = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 42, 32), rocketBodyMat);
firstStage.position.y = 27;
rocketGroup.add(firstStage);

const interstage = new THREE.Mesh(new THREE.CylinderGeometry(1.9, 1.9, 4, 32), darkMetalMat);
interstage.position.y = 50;
rocketGroup.add(interstage);

const secondStage = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 6, 32), whiteMat);
secondStage.position.y = 55;
rocketGroup.add(secondStage);

const fairingProfile = [
  new THREE.Vector2(1.85, 0),
  new THREE.Vector2(1.8, 2),
  new THREE.Vector2(1.6, 5),
  new THREE.Vector2(1.2, 8),
  new THREE.Vector2(0.6, 10.5),
  new THREE.Vector2(0, 12)
];
const fairing = new THREE.Mesh(new THREE.LatheGeometry(fairingProfile, 32), whiteMat);
fairing.position.y = 58;
rocketGroup.add(fairing);

rocketGroup.traverse((obj) => {
  if (obj instanceof THREE.Mesh) {
    obj.castShadow = true;
    obj.receiveShadow = true;
  }
});

const plumeGroup = new THREE.Group();
rocketGroup.add(plumeGroup);

const innerMat = new THREE.MeshBasicMaterial({
  color: 0xfff2b0,
  transparent: true,
  opacity: 0.95,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  side: THREE.DoubleSide
});
const outerMat = new THREE.MeshBasicMaterial({
  color: 0xff7a1a,
  transparent: true,
  opacity: 0.55,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  side: THREE.DoubleSide
});
const innerPlume = new THREE.Mesh(new THREE.CylinderGeometry(0.65, 1.8, 1, 16, 1, true), innerMat);
const outerPlume = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 3.6, 1, 16, 1, true), outerMat);
plumeGroup.add(innerPlume, outerPlume);

const diamondMat = new THREE.MeshBasicMaterial({
  color: 0xfff6c0,
  transparent: true,
  opacity: 0.9,
  blending: THREE.AdditiveBlending,
  depthWrite: false
});
const diamonds: THREE.Mesh[] = [];
for (let i = 0; i < 3; i++) {
  const d = new THREE.Mesh(new THREE.OctahedronGeometry(0.8, 0), diamondMat);
  plumeGroup.add(d);
  diamonds.push(d);
}

const plumeLight = new THREE.PointLight(0xffa040, 0, 600, 2);
plumeLight.position.set(0, -3, 0);
rocketGroup.add(plumeLight);

interface SmokeParticle {
  sprite: THREE.Sprite;
  material: THREE.SpriteMaterial;
  active: boolean;
  age: number;
  maxLife: number;
  vel: THREE.Vector3;
  scale0: number;
  scale1: number;
  baseOpacity: number;
}

const smokePool: SmokeParticle[] = [];
for (let i = 0; i < 260; i++) {
  const mat = new THREE.SpriteMaterial({
    map: smokeTexture,
    color: 0xf4f4f4,
    transparent: true,
    opacity: 0,
    depthWrite: false,
    blending: THREE.NormalBlending
  });
  const sprite = new THREE.Sprite(mat);
  sprite.visible = false;
  sprite.renderOrder = 5;
  scene.add(sprite);
  smokePool.push({
    sprite,
    material: mat,
    active: false,
    age: 0,
    maxLife: 1,
    vel: new THREE.Vector3(),
    scale0: 1,
    scale1: 1,
    baseOpacity: 1
  });
}

let smokeCursor = 0;
let smokeAccumulator = 0;

function spawnSmoke(): void {
  const p = smokePool[smokeCursor];
  smokeCursor = (smokeCursor + 1) % smokePool.length;
  const side = Math.random() < 0.5 ? -1 : 1;
  p.active = true;
  p.age = 0;
  p.maxLife = 6 + Math.random() * 8;
  p.sprite.visible = true;
  p.sprite.position.set(side * (8 + Math.random() * 22), 1 + Math.random() * 4, (Math.random() - 0.5) * 10);
  p.vel.set(side * (6 + Math.random() * 14), 1 + Math.random() * 3, (Math.random() - 0.5) * 4);
  p.scale0 = 4 + Math.random() * 6;
  p.scale1 = 22 + Math.random() * 28;
  p.baseOpacity = 0.35 + Math.random() * 0.35;
  p.material.rotation = Math.random() * Math.PI * 2;
  p.material.opacity = 0;
  p.sprite.scale.set(p.scale0, p.scale0, 1);
}

function updateSmoke(dt: number): void {
  if (dt <= 0) return;
  for (const p of smokePool) {
    if (!p.active) continue;
    p.age += dt;
    const u = p.age / p.maxLife;
    if (u >= 1) {
      p.active = false;
      p.sprite.visible = false;
      continue;
    }
    p.sprite.position.addScaledVector(p.vel, dt);
    p.vel.y += 0.7 * dt;
    p.vel.x *= Math.max(0, 1 - 0.15 * dt);
    p.vel.z *= Math.max(0, 1 - 0.15 * dt);
    const s = p.scale0 + (p.scale1 - p.scale0) * u;
    p.sprite.scale.set(s, s, 1);
    const fadeIn = THREE.MathUtils.smoothstep(u, 0, 0.12);
    p.material.opacity = p.baseOpacity * fadeIn * (1 - u);
  }
}

const MAX_TRAIL = 60000;
const trailPositions = new Float32Array(MAX_TRAIL * 3);
const trailGeo = new THREE.BufferGeometry();
const trailAttr = new THREE.BufferAttribute(trailPositions, 3);
trailAttr.setUsage(THREE.DynamicDrawUsage);
trailGeo.setAttribute('position', trailAttr);
trailGeo.setDrawRange(0, 0);

const contrailLine = new THREE.Line(trailGeo, new THREE.LineBasicMaterial({
  color: 0xffffff,
  transparent: true,
  opacity: 0.8,
  depthWrite: false
}));
contrailLine.frustumCulled = false;
contrailLine.renderOrder = 2;
scene.add(contrailLine);

const contrailPoints = new THREE.Points(trailGeo, new THREE.PointsMaterial({
  map: smokeTexture,
  color: 0xffffff,
  size: 10,
  transparent: true,
  opacity: 0.12,
  depthWrite: false,
  sizeAttenuation: true
}));
contrailPoints.frustumCulled = false;
contrailPoints.renderOrder = 2;
scene.add(contrailPoints);

const skyMat = new THREE.ShaderMaterial({
  uniforms: {
    uSunDir: { value: sunDir.clone() },
    uAltitude: { value: 0 }
  },
  vertexShader: `
    varying vec3 vWorldPosition;
    void main() {
      vec4 worldPosition = modelMatrix * vec4(position, 1.0);
      vWorldPosition = worldPosition.xyz;
      gl_Position = projectionMatrix * viewMatrix * worldPosition;
    }
  `,
  fragmentShader: `
    uniform vec3 uSunDir;
    uniform float uAltitude;
    varying vec3 vWorldPosition;
    void main() {
      vec3 dir = normalize(vWorldPosition - cameraPosition);
      float h = clamp(dir.y, -0.2, 1.0);
      float horizon = pow(1.0 - max(h, 0.0), 5.0);
      vec3 zenith = vec3(0.10, 0.30, 0.75);
      vec3 horizonCol = vec3(0.72, 0.82, 0.92);
      vec3 col = mix(zenith, horizonCol, horizon);
      float sunDot = max(dot(dir, normalize(uSunDir)), 0.0);
      col += vec3(1.0, 0.85, 0.6) * pow(sunDot, 128.0) * 1.5;
      col += vec3(1.0, 0.9, 0.75) * pow(sunDot, 12.0) * 0.18;
      col = mix(col, vec3(0.78, 0.84, 0.92), smoothstep(0.0, 0.25, horizon) * 0.35);
      float fade = smoothstep(55000.0, 100000.0, uAltitude);
      col = mix(col, vec3(0.0), fade);
      gl_FragColor = vec4(col, 1.0);
    }
  `,
  side: THREE.BackSide,
  depthWrite: false,
  depthTest: true
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(9000000, 32, 16), skyMat);
sky.renderOrder = -1000;
sky.frustumCulled = false;
scene.add(sky);

const starCount = 2200;
const starPositions = new Float32Array(starCount * 3);
for (let i = 0; i < starCount; i++) {
  const y = Math.random();
  const r = Math.sqrt(1 - y * y);
  const theta = Math.random() * Math.PI * 2;
  starPositions[i * 3] = Math.cos(theta) * r * 5000000;
  starPositions[i * 3 + 1] = y * 5000000;
  starPositions[i * 3 + 2] = Math.sin(theta) * r * 5000000;
}
const starGeo = new THREE.BufferGeometry();
starGeo.setAttribute('position', new THREE.BufferAttribute(starPositions, 3));
const starMat = new THREE.PointsMaterial({
  color: 0xffffff,
  size: 2.2,
  sizeAttenuation: false,
  transparent: true,
  opacity: 0,
  depthWrite: false,
  depthTest: true
});
const stars = new THREE.Points(starGeo, starMat);
stars.frustumCulled = false;
stars.renderOrder = -900;
scene.add(stars);

const earthMat = new THREE.MeshStandardMaterial({ map: earthTex, roughness: 1.0, metalness: 0.0 });
earthMat.fog = false;
const earth = new THREE.Mesh(new THREE.SphereGeometry(6371000, 64, 32), earthMat);
earth.position.y = -6371000;
scene.add(earth);

const G0 = 9.81;
const EARTH_RADIUS = 6371000;
const M0 = 550000;
const DRY_MASS = 220000;
const BURN_TIME = 200;
const NOMINAL_THRUST = 1.3 * M0 * G0;

interface TrailPoint {
  x: number;
  y: number;
  z: number;
}

let simTime = 0;
let simAlt = 0;
let simVert = 0;
let simHoriz = 0;
let simX = 0;
let simPitch = 0;
let simAcc = 0;
let viewerSpeed: number | null = null;

const trail: TrailPoint[] = [];
const trailTimes: number[] = [];

function massAt(t: number): number {
  if (t >= BURN_TIME) return DRY_MASS;
  return M0 - (M0 - DRY_MASS) * (t / BURN_TIME);
}

function pitchAt(t: number): number {
  if (t <= 10) return 0;
  const u = Math.min(1, (t - 10) / 140);
  return 0.5 * (u * u * (3 - 2 * u));
}

function thrustAt(t: number, m: number): number {
  if (t >= BURN_TIME) return 0;
  return Math.min(NOMINAL_THRUST, 3 * m * G0);
}

function currentSpeed(): number {
  if (viewerSpeed !== null) return viewerSpeed;
  return simTime < 10 ? 1 : 10;
}

function integrate(h: number): void {
  const m = massAt(simTime);
  const thrust = thrustAt(simTime, m);
  const g = G0 * Math.pow(EARTH_RADIUS / (EARTH_RADIUS + simAlt), 2);
  simPitch = pitchAt(simTime);
  const ax = thrust * Math.sin(simPitch) / m;
  const ay = thrust * Math.cos(simPitch) / m - g;
  simAcc = ay;
  simVert += ay * h;
  simHoriz += ax * h;
  simAlt += simVert * h;
  simX += simHoriz * h;
  if (simAlt < 0) {
    simAlt = 0;
    if (simVert < 0) simVert = 0;
  }
  simTime += h;
}

function step(dt: number): void {
  if (!Number.isFinite(dt) || dt <= 0) {
    trail.push({ x: simX, y: simAlt + 0.2, z: 0 });
    trailTimes.push(simTime);
    return;
  }
  let remaining = dt;
  while (remaining > 1e-9) {
    const h = Math.min(0.02, remaining);
    integrate(h);
    remaining -= h;
  }
  trail.push({ x: simX, y: simAlt + 0.2, z: 0 });
  trailTimes.push(simTime);
}

function reset(): void {
  simTime = 0;
  simAlt = 0;
  simVert = 0;
  simHoriz = 0;
  simX = 0;
  simPitch = 0;
  simAcc = 0;
  viewerSpeed = null;
  trail.length = 0;
  trailTimes.length = 0;
  smokeAccumulator = 0;
  smokeCursor = 0;
  for (const p of smokePool) {
    p.active = false;
    p.sprite.visible = false;
  }
  camera.position.set(0, 4, 95);
  cameraTarget.set(0, 35, 0);
  camera.lookAt(cameraTarget);
}

function updateContrail(): void {
  const total = trail.length;
  const start = Math.max(0, total - MAX_TRAIL);
  const count = total - start;
  if (count <= 0) {
    trailGeo.setDrawRange(0, 0);
    contrailLine.visible = false;
    contrailPoints.visible = false;
    return;
  }
  const windX = 0.8;
  const windZ = 0.4;
  for (let i = 0; i < count; i++) {
    const idx = start + i;
    const p = trail[idx];
    const age = Math.max(0, simTime - trailTimes[idx]);
    const o = i * 3;
    trailPositions[o] = p.x + windX * age;
    trailPositions[o + 1] = p.y;
    trailPositions[o + 2] = p.z + windZ * age;
  }
  trailAttr.needsUpdate = true;
  trailGeo.setDrawRange(0, count);
  contrailLine.visible = count > 1;
  contrailPoints.visible = count > 0;
}

const rocket = {
  reset,
  step,
  state() {
    return {
      t: simTime,
      alt: simAlt,
      vel: simVert,
      acc: simAcc,
      pitch: simPitch,
      speed: currentSpeed()
    };
  },
  trail,
  paused: false
};

(window as any).__rocket = rocket;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

const overlay = document.createElement('div');
overlay.style.cssText = 'position:fixed;left:12px;top:12px;padding:8px 10px;color:#ffffff;background:rgba(0,0,0,0.38);font:13px monospace;line-height:1.35;pointer-events:none;text-shadow:0 1px 2px #000;z-index:10;';
document.body.appendChild(overlay);

const buttonContainer = document.createElement('div');
buttonContainer.style.cssText = 'position:fixed;right:12px;bottom:12px;display:flex;gap:6px;z-index:10;';
document.body.appendChild(buttonContainer);

function makeSpeedButton(label: string, value: number): HTMLButtonElement {
  const b = document.createElement('button');
  b.textContent = label;
  b.style.cssText = 'padding:7px 10px;border:0;border-radius:4px;background:rgba(0,0,0,0.55);color:#fff;font:13px monospace;cursor:pointer;';
  b.addEventListener('click', () => {
    viewerSpeed = value;
  });
  return b;
}

buttonContainer.appendChild(makeSpeedButton('x1', 1));
buttonContainer.appendChild(makeSpeedButton('x10', 10));
buttonContainer.appendChild(makeSpeedButton('x30', 30));

window.addEventListener('keydown', (event: KeyboardEvent) => {
  if (event.key === '1') viewerSpeed = 1;
  if (event.key === '2') viewerSpeed = 10;
  if (event.key === '3') viewerSpeed = 30;
});

function updateOverlay(): void {
  const s = rocket.state();
  overlay.textContent = `T+ ${s.t.toFixed(1)} s   ALT ${(s.alt / 1000).toFixed(2)} km   VEL ${s.vel.toFixed(0)} m/s   SPEED x${s.speed}`;
}

function onResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
}

window.addEventListener('resize', onResize);

const clock = new THREE.Clock();
let firstFrame = true;
let elapsed = 0;

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 1 / 30);
  elapsed += dt;
  const speed = rocket.state().speed;

  if (!rocket.paused) {
    rocket.step(dt * speed);
    const simDt = dt * speed;
    const mNow = massAt(simTime);
    const thrustNow = thrustAt(simTime, mNow);
    if (thrustNow > 0 && simAlt < 300) {
      smokeAccumulator += simDt * 50;
      let guard = 0;
      while (smokeAccumulator >= 1 && guard < 200) {
        spawnSmoke();
        smokeAccumulator -= 1;
        guard += 1;
      }
    }
    updateSmoke(simDt);
  }

  rocketGroup.position.set(simX, simAlt + 0.2, 0);
  rocketGroup.rotation.z = -simPitch;

  const m = massAt(simTime);
  const thrust = thrustAt(simTime, m);
  const burning = thrust > 0 && simTime < BURN_TIME;
  plumeGroup.visible = burning;

  if (burning) {
    const altFactor = THREE.MathUtils.smoothstep(simAlt, 0, 80000);
    const flicker = 0.82 + 0.12 * Math.sin(elapsed * 47.0) + 0.06 * Math.sin(elapsed * 91.0 + 1.3);
    const length = (18 + 42 * altFactor + 6 * Math.min(1.5, thrust / (m * G0))) * (0.9 + 0.1 * flicker);
    const width = 1 + 0.9 * altFactor;
    innerPlume.scale.set(width * flicker, length, width * flicker);
    innerPlume.position.y = -length / 2;
    outerPlume.scale.set(width * 1.15 * flicker, length * 1.08, width * 1.15 * flicker);
    outerPlume.position.y = -length * 1.08 / 2;
    for (let i = 0; i < diamonds.length; i++) {
      const d = diamonds[i];
      d.visible = true;
      d.position.y = -length * (0.16 + 0.17 * i);
      const ds = (0.7 + 0.2 * Math.sin(elapsed * 30 + i)) * width;
      d.scale.setScalar(ds);
      d.rotation.y = elapsed * 2 + i;
    }
    plumeLight.intensity = 16000 * flicker * (1 - 0.6 * THREE.MathUtils.smoothstep(simAlt, 0, 100000));
  } else {
    for (const d of diamonds) d.visible = false;
    plumeLight.intensity = 0;
  }

  const rocketCenter = new THREE.Vector3(0, 35, 0).applyQuaternion(rocketGroup.quaternion).add(rocketGroup.position);
  let desiredPos: THREE.Vector3;
  if (simAlt < 90) {
    desiredPos = new THREE.Vector3(0, 4, 95);
  } else {
    desiredPos = new THREE.Vector3(simX - 55, simAlt + 22, 75);
  }
  desiredPos.y = Math.max(2.5, desiredPos.y);
  const k = 12 + speed * 3.0;
  const smooth = 1 - Math.exp(-k * dt);
  camera.position.lerp(desiredPos, smooth);
  cameraTarget.lerp(rocketCenter, smooth);
  camera.lookAt(cameraTarget);

  sky.position.copy(camera.position);
  stars.position.copy(camera.position);
  skyMat.uniforms.uAltitude.value = simAlt;

  const starOpacity = THREE.MathUtils.smoothstep(simAlt, 70000, 100000);
  starMat.opacity = starOpacity;
  stars.visible = starOpacity > 0.01;

  const fog = scene.fog as THREE.FogExp2;
  const high = THREE.MathUtils.smoothstep(simAlt, 0, 100000);
  fog.density = 0.00005 * (1 - 0.9 * high);
  fog.color.setRGB(0.72 - 0.6 * high, 0.8 - 0.65 * high, 0.9 - 0.7 * high);

  updateContrail();
  updateOverlay();
  composer.render();

  if (firstFrame) {
    (window as any).__ready = true;
    firstFrame = false;
  }
});
```