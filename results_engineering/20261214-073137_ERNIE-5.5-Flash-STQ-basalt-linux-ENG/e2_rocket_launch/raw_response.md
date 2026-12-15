```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { Sky } from 'three/addons/objects/Sky.js';

const G0 = 9.81;
const EARTH_R = 6371000;
const M0 = 550000;
const DRY_MASS = 220000;
const BURN_TIME = 200;
const PAD_TOP = 1.2;

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance',
  logarithmicDepthBuffer: true,
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#000';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fc4e8);

const camera = new THREE.PerspectiveCamera(
  55,
  window.innerWidth / window.innerHeight,
  0.5,
  20000000,
);
camera.position.set(55, 3, -110);
camera.lookAt(0, 35, 0);

const sky = new Sky();
sky.scale.setScalar(450000);
scene.add(sky);
const skyMat = sky.material as THREE.ShaderMaterial;
skyMat.uniforms['turbidity'].value = 10;
skyMat.uniforms['rayleigh'].value = 2;
skyMat.uniforms['mieCoefficient'].value = 0.005;
skyMat.uniforms['mieDirectionalG'].value = 0.8;
skyMat.uniforms['sunPosition'].value = new THREE.Vector3(120, 180, 80).normalize();

const starCount = 2500;
const starPositions = new Float32Array(starCount * 3);
for (let i = 0; i < starCount; i++) {
  const u = Math.random() * 2 - 1;
  const theta = Math.random() * Math.PI * 2;
  const s = Math.sqrt(1 - u * u);
  const r = 300000;
  starPositions[i * 3] = Math.cos(theta) * s * r;
  starPositions[i * 3 + 1] = u * r;
  starPositions[i * 3 + 2] = Math.sin(theta) * s * r;
}
const starGeo = new THREE.BufferGeometry();
starGeo.setAttribute('position', new THREE.BufferAttribute(starPositions, 3));
const starMat = new THREE.PointsMaterial({
  color: 0xffffff,
  size: 1.6,
  sizeAttenuation: false,
  transparent: true,
  opacity: 0,
  depthWrite: false,
  fog: false,
});
const stars = new THREE.Points(starGeo, starMat);
stars.frustumCulled = false;
stars.renderOrder = 3;
stars.visible = false;
scene.add(stars);

const sun = new THREE.DirectionalLight(0xfff1dd, 3.2);
sun.position.set(120, 180, 80);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -150;
sun.shadow.camera.right = 150;
sun.shadow.camera.top = 150;
sun.shadow.camera.bottom = -150;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 600;
sun.shadow.bias = -0.0004;
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0xa9c8e8, 0x4a3b2a, 0.7);
scene.add(hemi);

const fog = new THREE.FogExp2(0xb9c9d8, 0.00007);
scene.fog = fog;

const bgGround = new THREE.Color(0x9fc4e8);
const bgSpace = new THREE.Color(0x000000);
const bgColor = new THREE.Color();

function makeCanvasTexture(
  width: number,
  height: number,
  draw: (ctx: CanvasRenderingContext2D) => void,
): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('Canvas 2D context unavailable');
  draw(ctx);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  return tex;
}

const concreteTex = makeCanvasTexture(512, 512, (ctx) => {
  ctx.fillStyle = '#9a9a96';
  ctx.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 9000; i++) {
    const g = Math.floor(110 + Math.random() * 90);
    ctx.fillStyle = `rgba(${g},${g},${g},0.22)`;
    const s = 1 + Math.random() * 3;
    ctx.fillRect(Math.random() * 512, Math.random() * 512, s, s);
  }
  ctx.strokeStyle = 'rgba(55,55,55,0.25)';
  ctx.lineWidth = 2;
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
});
concreteTex.repeat.set(4, 4);

const groundTex = makeCanvasTexture(512, 512, (ctx) => {
  ctx.fillStyle = '#4b5a2a';
  ctx.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 14000; i++) {
    const r = Math.floor(35 + Math.random() * 70);
    const g = Math.floor(55 + Math.random() * 85);
    const b = Math.floor(20 + Math.random() * 40);
    ctx.fillStyle = `rgba(${r},${g},${b},${0.25 + Math.random() * 0.5})`;
    const s = 1 + Math.random() * 5;
    ctx.fillRect(Math.random() * 512, Math.random() * 512, s, s);
  }
});
groundTex.repeat.set(120, 20);

const vegTex = makeCanvasTexture(256, 256, (ctx) => {
  ctx.fillStyle = '#2f4a1e';
  ctx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 2600; i++) {
    const g = Math.floor(45 + Math.random() * 90);
    ctx.fillStyle = `rgba(${Math.floor(g * 0.55)},${g},${Math.floor(g * 0.35)},0.65)`;
    const s = 1 + Math.random() * 5;
    ctx.fillRect(Math.random() * 256, Math.random() * 256, s, s);
  }
});

const oceanTex = makeCanvasTexture(512, 512, (ctx) => {
  ctx.fillStyle = '#1d4f6b';
  ctx.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 6000; i++) {
    const a = 0.05 + Math.random() * 0.18;
    ctx.strokeStyle = `rgba(190,225,240,${a})`;
    ctx.lineWidth = 1;
    const y = Math.random() * 512;
    const x = Math.random() * 512;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + 8 + Math.random() * 30, y + (Math.random() - 0.5) * 3);
    ctx.stroke();
  }
});
oceanTex.repeat.set(80, 80);

const earthTex = makeCanvasTexture(1024, 512, (ctx) => {
  ctx.fillStyle = '#174a72';
  ctx.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 70; i++) {
    const x = Math.random() * 1024;
    const y = 80 + Math.random() * 350;
    const rx = 20 + Math.random() * 90;
    const ry = 10 + Math.random() * 55;
    ctx.fillStyle = Math.random() < 0.5 ? '#4a6b2f' : '#6b5a32';
    ctx.beginPath();
    ctx.ellipse(x, y, rx, ry, Math.random() * Math.PI, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.fillStyle = 'rgba(235,245,250,0.9)';
  ctx.fillRect(0, 0, 1024, 26);
  ctx.fillRect(0, 486, 1024, 26);
});
earthTex.wrapS = THREE.RepeatWrapping;
earthTex.wrapT = THREE.ClampToEdgeWrapping;

const bodyTex = makeCanvasTexture(1024, 512, (ctx) => {
  ctx.fillStyle = '#f4f4f2';
  ctx.fillRect(0, 0, 1024, 512);
  ctx.strokeStyle = 'rgba(0,0,0,0.08)';
  ctx.lineWidth = 2;
  for (let y = 40; y < 512; y += 48) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(1024, y);
    ctx.stroke();
  }
  const fw = 180;
  const fh = 100;
  const fx = 80;
  const fy = 80;
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(fx, fy, fw, fh);
  ctx.fillStyle = '#b22234';
  for (let i = 0; i < 7; i++) {
    ctx.fillRect(fx, fy + i * (fh / 7), fw, fh / 14);
  }
  ctx.fillStyle = '#3c3b6e';
  ctx.fillRect(fx, fy, fw * 0.45, fh * 0.55);
  ctx.fillStyle = '#ffffff';
  for (let i = 0; i < 5; i++) {
    for (let j = 0; j < 3; j++) {
      ctx.fillRect(fx + 8 + i * 14, fy + 8 + j * 12, 3, 3);
    }
  }
  ctx.fillStyle = '#111111';
  ctx.font = 'bold 74px Arial';
  ctx.fillText('FALCON 9', 330, 180);
  ctx.font = 'bold 42px Arial';
  ctx.fillText('SPACEX', 330, 240);
  ctx.font = '28px Arial';
  ctx.fillText('CAPE CANAVERAL', 330, 290);
});
bodyTex.wrapS = THREE.RepeatWrapping;
bodyTex.wrapT = THREE.ClampToEdgeWrapping;

const groundMat = new THREE.MeshStandardMaterial({
  map: groundTex,
  roughness: 1,
  metalness: 0,
});
const oceanMat = new THREE.MeshStandardMaterial({
  map: oceanTex,
  roughness: 0.22,
  metalness: 0.12,
});
const concreteMat = new THREE.MeshStandardMaterial({
  map: concreteTex,
  roughness: 0.95,
  metalness: 0,
});
const beachMat = new THREE.MeshStandardMaterial({
  color: 0xc9b98a,
  roughness: 1,
});
const roadMat = new THREE.MeshStandardMaterial({
  color: 0x2b2b2b,
  roughness: 0.9,
});
const towerMat = new THREE.MeshStandardMaterial({
  color: 0x8f949a,
  metalness: 0.6,
  roughness: 0.55,
});
const bodyMat = new THREE.MeshStandardMaterial({
  map: bodyTex,
  roughness: 0.42,
  metalness: 0.05,
});
const bandMat = new THREE.MeshStandardMaterial({
  color: 0x151515,
  roughness: 0.6,
  metalness: 0.2,
});
const interstageMat = new THREE.MeshStandardMaterial({
  color: 0x2b2b2b,
  roughness: 0.7,
  metalness: 0.2,
});
const engineMat = new THREE.MeshStandardMaterial({
  color: 0x3a3a3a,
  metalness: 0.7,
  roughness: 0.4,
});
const nozzleMat = new THREE.MeshStandardMaterial({
  color: 0x242424,
  metalness: 0.8,
  roughness: 0.35,
  side: THREE.DoubleSide,
});
const trenchMat = new THREE.MeshStandardMaterial({
  color: 0x141414,
  roughness: 1,
});
const wallMat = new THREE.MeshStandardMaterial({
  map: concreteTex,
  color: 0x777777,
  roughness: 1,
});

const earthMat = new THREE.MeshStandardMaterial({
  map: earthTex,
  roughness: 1,
  metalness: 0,
});
const earthSphere = new THREE.Mesh(
  new THREE.SphereGeometry(EARTH_R, 64, 32),
  earthMat,
);
earthSphere.position.set(0, -EARTH_R, 0);
earthSphere.frustumCulled = false;
scene.add(earthSphere);

const ground = new THREE.Mesh(new THREE.PlaneGeometry(200000, 16000), groundMat);
ground.rotation.x = -Math.PI / 2;
ground.position.set(0, -0.05, -2000);
ground.receiveShadow = true;
scene.add(ground);

const ocean = new THREE.Mesh(new THREE.PlaneGeometry(600000, 600000), oceanMat);
ocean.rotation.x = -Math.PI / 2;
ocean.position.set(0, -0.2, 306000);
scene.add(ocean);

const beach = new THREE.Mesh(new THREE.PlaneGeometry(200000, 300), beachMat);
beach.rotation.x = -Math.PI / 2;
beach.position.set(0, 0.02, 5850);
scene.add(beach);

const localDetails = new THREE.Group();
scene.add(localDetails);

function addRoad(x: number, z: number, w: number, d: number): void {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.06, d), roadMat);
  m.position.set(x, 0.03, z);
  m.receiveShadow = true;
  localDetails.add(m);
}
addRoad(0, -70, 12, 320);
addRoad(-110, 0, 320, 10);
addRoad(110, 0, 320, 10);
addRoad(0, 120, 12, 260);

const buildingMats = [
  new THREE.MeshStandardMaterial({ color: 0x8a8f94, roughness: 0.8 }),
  new THREE.MeshStandardMaterial({ color: 0xb0a58e, roughness: 0.85 }),
  new THREE.MeshStandardMaterial({ color: 0x6f7a80, roughness: 0.8 }),
];
for (let i = 0; i < 26; i++) {
  const x = (Math.random() - 0.5) * 2400;
  const z = -1200 + Math.random() * 6200;
  if (Math.hypot(x, z) < 150) continue;
  const w = 10 + Math.random() * 30;
  const d = 10 + Math.random() * 30;
  const h = 4 + Math.random() * 10;
  const b = new THREE.Mesh(
    new THREE.BoxGeometry(w, h, d),
    buildingMats[i % buildingMats.length],
  );
  b.position.set(x, h / 2, z);
  b.castShadow = true;
  b.receiveShadow = true;
  localDetails.add(b);
}

const vegGeo = new THREE.IcosahedronGeometry(1, 0);
const vegMat = new THREE.MeshStandardMaterial({
  map: vegTex,
  color: 0x6b8a4a,
  roughness: 1,
});
const vegCount = 1200;
const veg = new THREE.InstancedMesh(vegGeo, vegMat, vegCount);
const dummy = new THREE.Object3D();
for (let i = 0; i < vegCount; i++) {
  let x = 0;
  let z = 0;
  do {
    x = (Math.random() - 0.5) * 3200;
    z = -1600 + Math.random() * 7600;
  } while (Math.hypot(x, z) < 130);
  const sx = 1.5 + Math.random() * 5;
  const sy = 1 + Math.random() * 4;
  const sz = 1.5 + Math.random() * 5;
  dummy.position.set(x, sy * 0.45, z);
  dummy.scale.set(sx, sy, sz);
  dummy.rotation.y = Math.random() * Math.PI;
  dummy.updateMatrix();
  veg.setMatrixAt(i, dummy.matrix);
}
veg.instanceMatrix.needsUpdate = true;
veg.receiveShadow = true;
localDetails.add(veg);

const pad = new THREE.Mesh(new THREE.BoxGeometry(70, 1.2, 70), concreteMat);
pad.position.set(0, 0.6, 0);
pad.castShadow = true;
pad.receiveShadow = true;
scene.add(pad);

const trench = new THREE.Mesh(new THREE.BoxGeometry(14, 0.2, 50), trenchMat);
trench.position.set(0, 1.21, 0);
scene.add(trench);

for (const sx of [-1, 1]) {
  const wall = new THREE.Mesh(new THREE.BoxGeometry(1.2, 2.5, 50), wallMat);
  wall.position.set(sx * 7.6, 1.6, 0);
  wall.castShadow = true;
  wall.receiveShadow = true;
  scene.add(wall);
}

const beamGeo = new THREE.CylinderGeometry(1, 1, 1, 5);
const upVec = new THREE.Vector3(0, 1, 0);

function addBeam(
  group: THREE.Group,
  a: THREE.Vector3,
  b: THREE.Vector3,
  radius: number,
  mat: THREE.Material,
): void {
  const dir = new THREE.Vector3().subVectors(b, a);
  const len = dir.length();
  if (len < 1e-6) return;
  const mesh = new THREE.Mesh(beamGeo, mat);
  mesh.position.copy(a).add(b).multiplyScalar(0.5);
  mesh.scale.set(radius, len, radius);
  mesh.quaternion.setFromUnitVectors(upVec, dir.normalize());
  mesh.castShadow = true;
  group.add(mesh);
}

function makeLatticeTower(
  height: number,
  width: number,
  mat: THREE.Material,
): THREE.Group {
  const g = new THREE.Group();
  const h = width / 2;
  const legR = 0.18;
  for (const sx of [-1, 1]) {
    for (const sz of [-1, 1]) {
      addBeam(
        g,
        new THREE.Vector3(sx * h, 0, sz * h),
        new THREE.Vector3(sx * h, height, sz * h),
        legR,
        mat,
      );
    }
  }
  for (let y = 0; y < height; y += 10) {
    const y2 = Math.min(y + 10, height);
    addBeam(g, new THREE.Vector3(-h, y, -h), new THREE.Vector3(h, y, -h), 0.1, mat);
    addBeam(g, new THREE.Vector3(-h, y, h), new THREE.Vector3(h, y, h), 0.1, mat);
    addBeam(g, new THREE.Vector3(-h, y, -h), new THREE.Vector3(-h, y, h), 0.1, mat);
    addBeam(g, new THREE.Vector3(h, y, -h), new THREE.Vector3(h, y, h), 0.1, mat);
    addBeam(g, new THREE.Vector3(-h, y, -h), new THREE.Vector3(h, y2, -h), 0.09, mat);
    addBeam(g, new THREE.Vector3(h, y, -h), new THREE.Vector3(-h, y2, -h), 0.09, mat);
    addBeam(g, new THREE.Vector3(-h, y, h), new THREE.Vector3(h, y2, h), 0.09, mat);
    addBeam(g, new THREE.Vector3(h, y, h), new THREE.Vector3(-h, y2, h), 0.09, mat);
    addBeam(g, new THREE.Vector3(-h, y, -h), new THREE.Vector3(-h, y2, h), 0.09, mat);
    addBeam(g, new THREE.Vector3(-h, y, h), new THREE.Vector3(-h, y2, -h), 0.09, mat);
    addBeam(g, new THREE.Vector3(h, y, -h), new THREE.Vector3(h, y2, h), 0.09, mat);
    addBeam(g, new THREE.Vector3(h, y, h), new THREE.Vector3(h, y2, -h), 0.09, mat);
  }
  return g;
}

const tower = makeLatticeTower(95, 7, towerMat);
tower.position.set(-14, 0, 0);
scene.add(tower);
for (const y of [20, 40, 60, 80]) {
  const arm = new THREE.Mesh(new THREE.BoxGeometry(12, 0.8, 1.2), towerMat);
  arm.position.set(-8, y, 0);
  arm.castShadow = true;
  scene.add(arm);
}

const mastPositions = [
  new THREE.Vector3(-70, 0, -70),
  new THREE.Vector3(70, 0, -70),
  new THREE.Vector3(0, 0, 90),
];
for (const p of mastPositions) {
  const mast = makeLatticeTower(110, 4, towerMat);
  mast.position.copy(p);
  scene.add(mast);
}

const rocketGroup = new THREE.Group();
scene.add(rocketGroup);

const body = new THREE.Mesh(
  new THREE.CylinderGeometry(1.85, 1.85, 55, 32, 1, false),
  bodyMat,
);
body.position.y = 30.5;
body.castShadow = true;
body.receiveShadow = true;
rocketGroup.add(body);

const band = new THREE.Mesh(
  new THREE.CylinderGeometry(1.88, 1.88, 0.8, 32),
  bandMat,
);
band.position.y = 58.2;
band.castShadow = true;
rocketGroup.add(band);

const interstage = new THREE.Mesh(
  new THREE.CylinderGeometry(1.9, 1.9, 3, 32),
  interstageMat,
);
interstage.position.y = 59.5;
interstage.castShadow = true;
rocketGroup.add(interstage);

const fairingPts: THREE.Vector2[] = [];
for (let i = 0; i <= 10; i++) {
  const y = (i / 10) * 9;
  let r = 1.85;
  if (i > 5) r = 1.85 * Math.pow(1 - (i - 5) / 5, 0.7);
  fairingPts.push(new THREE.Vector2(Math.max(0.001, r), y));
}
const fairing = new THREE.Mesh(new THREE.LatheGeometry(fairingPts, 32), bodyMat);
fairing.position.y = 61;
fairing.castShadow = true;
rocketGroup.add(fairing);

const engineSection = new THREE.Mesh(
  new THREE.CylinderGeometry(1.85, 1.85, 3, 32),
  engineMat,
);
engineSection.position.y = 1.5;
engineSection.castShadow = true;
rocketGroup.add(engineSection);

const nozzleGeo = new THREE.CylinderGeometry(0.18, 0.34, 1.1, 12, 1, true);
for (let i = 0; i < 9; i++) {
  const a = (i / 8) * Math.PI * 2;
  const r = i === 8 ? 0 : 1.05;
  const n = new THREE.Mesh(nozzleGeo, nozzleMat);
  n.position.set(Math.cos(a) * r, 0.55, Math.sin(a) * r);
  n.castShadow = true;
  rocketGroup.add(n);
}

const plumeGroup = new THREE.Group();
rocketGroup.add(plumeGroup);

const plumeGeo = new THREE.CylinderGeometry(0.35, 1, 1, 16, 1, true);
const coreMat = new THREE.MeshBasicMaterial({
  color: 0xfff6c8,
  transparent: true,
  opacity: 0.95,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  side: THREE.DoubleSide,
  toneMapped: false,
});
const outerMat = new THREE.MeshBasicMaterial({
  color: 0xff7a18,
  transparent: true,
  opacity: 0.5,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  side: THREE.DoubleSide,
  toneMapped: false,
});
const core = new THREE.Mesh(plumeGeo, coreMat);
core.renderOrder = 5;
plumeGroup.add(core);
const outer = new THREE.Mesh(plumeGeo, outerMat);
outer.renderOrder = 4;
plumeGroup.add(outer);

const diamondGeo = new THREE.OctahedronGeometry(0.55, 0);
const diamondMat = new THREE.MeshBasicMaterial({
  color: 0xfff2b0,
  transparent: true,
  opacity: 0.9,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  toneMapped: false,
});
const diamonds: THREE.Mesh[] = [];
for (let i = 0; i < 5; i++) {
  const d = new THREE.Mesh(diamondGeo, diamondMat);
  d.renderOrder = 6;
  plumeGroup.add(d);
  diamonds.push(d);
}

const plumeLight = new THREE.PointLight(0xffb060, 0, 500, 2);
scene.add(plumeLight);

const MAX_PARTICLES = 1500;
const pPositions = new Float32Array(MAX_PARTICLES * 3);
const pSizes = new Float32Array(MAX_PARTICLES);
const pAlphas = new Float32Array(MAX_PARTICLES);
const pColors = new Float32Array(MAX_PARTICLES * 3);
const pVel = new Float32Array(MAX_PARTICLES * 3);
const pAge = new Float32Array(MAX_PARTICLES);
const pLife = new Float32Array(MAX_PARTICLES);
const pActive = new Uint8Array(MAX_PARTICLES);
let pCursor = 0;
let spawnAcc = 0;

const pPosAttr = new THREE.BufferAttribute(pPositions, 3);
const pSizeAttr = new THREE.BufferAttribute(pSizes, 1);
const pAlphaAttr = new THREE.BufferAttribute(pAlphas, 1);
const pColorAttr = new THREE.BufferAttribute(pColors, 3);
pPosAttr.setUsage(THREE.DynamicDrawUsage);
pSizeAttr.setUsage(THREE.DynamicDrawUsage);
pAlphaAttr.setUsage(THREE.DynamicDrawUsage);
pColorAttr.setUsage(THREE.DynamicDrawUsage);

const particleGeo = new THREE.BufferGeometry();
particleGeo.setAttribute('position', pPosAttr);
particleGeo.setAttribute('aSize', pSizeAttr);
particleGeo.setAttribute('aAlpha', pAlphaAttr);
particleGeo.setAttribute('aColor', pColorAttr);

const particleMaterial = new THREE.ShaderMaterial({
  uniforms: {
    uScale: { value: 1 },
  },
  vertexShader: `
    uniform float uScale;
    attribute float aSize;
    attribute float aAlpha;
    attribute vec3 aColor;
    varying float vAlpha;
    varying vec3 vColor;
    void main() {
      vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
      gl_PointSize = aSize * (uScale / max(0.001, -mvPosition.z));
      gl_Position = projectionMatrix * mvPosition;
      vAlpha = aAlpha;
      vColor = aColor;
    }
  `,
  fragmentShader: `
    varying float vAlpha;
    varying vec3 vColor;
    void main() {
      vec2 c = gl_PointCoord - vec2(0.5);
      float d = length(c);
      float a = smoothstep(0.5, 0.05, d);
      a = pow(a, 1.6);
      if (a * vAlpha < 0.003) discard;
      gl_FragColor = vec4(vColor, a * vAlpha);
    }
  `,
  transparent: true,
  depthWrite: false,
  depthTest: true,
  blending: THREE.NormalBlending,
});

const particles = new THREE.Points(particleGeo, particleMaterial);
particles.frustumCulled = false;
particles.renderOrder = 2;
scene.add(particles);

const MAX_TRAIL = 20000;
const trailPositions = new Float32Array(MAX_TRAIL * 3);
const trailAttr = new THREE.BufferAttribute(trailPositions, 3);
trailAttr.setUsage(THREE.DynamicDrawUsage);
const trailGeo = new THREE.BufferGeometry();
trailGeo.setAttribute('position', trailAttr);
trailGeo.setDrawRange(0, 0);
const trailMat = new THREE.LineBasicMaterial({
  color: 0xffffff,
  transparent: true,
  opacity: 0.75,
  depthWrite: false,
});
const trailLine = new THREE.Line(trailGeo, trailMat);
trailLine.frustumCulled = false;
scene.add(trailLine);

const initialCamPos = new THREE.Vector3(55, 3, -110);
const camPos = initialCamPos.clone();
const camTarget = new THREE.Vector3(0, 35, 0);
const chaseOffset = new THREE.Vector3(-55, 18, -75);
const tempCenter = new THREE.Vector3();
const tempDesired = new THREE.Vector3();
const zAxis = new THREE.Vector3(0, 0, 1);

let simTime = 0;
let alt = 0;
let vy = 0;
let vx = 0;
let downrange = 0;
let viewerSpeed: number | null = null;
let elapsed = 0;

const trail: Array<{ x: number; y: number; z: number }> = [];

function massAt(t: number): number {
  if (t >= BURN_TIME) return DRY_MASS;
  return M0 + (DRY_MASS - M0) * (t / BURN_TIME);
}

function thrustAt(t: number, m: number): number {
  if (t >= BURN_TIME) return 0;
  return Math.min(1.3 * M0 * G0, 3 * m * G0);
}

function pitchAt(t: number): number {
  if (t <= 10) return 0;
  if (t >= 150) return 0.5;
  const u = (t - 10) / 140;
  return 0.5 * u * u * (3 - 2 * u);
}

function gravityAt(h: number): number {
  const r = EARTH_R / (EARTH_R + Math.max(0, h));
  return G0 * r * r;
}

function netVerticalAccel(): number {
  const m = massAt(simTime);
  const T = thrustAt(simTime, m);
  const pitch = pitchAt(simTime);
  const g = gravityAt(alt);
  return (T / m) * Math.cos(pitch) - g;
}

function integrate(h: number): void {
  const m = massAt(simTime);
  const T = thrustAt(simTime, m);
  const pitch = pitchAt(simTime);
  const g = gravityAt(alt);
  const ax = (T / m) * Math.sin(pitch);
  const ay = (T / m) * Math.cos(pitch) - g;
  vx += ax * h;
  vy += ay * h;
  downrange += vx * h;
  alt += vy * h;
  simTime += h;
  if (alt < 0) {
    alt = 0;
    if (vy < 0) vy = 0;
  }
}

function pushTrail(): void {
  trail.push({ x: downrange, y: PAD_TOP + alt, z: 0 });
}

function stepSim(dt: number): void {
  if (!Number.isFinite(dt) || dt <= 0) {
    pushTrail();
    return;
  }
  let remaining = dt;
  while (remaining > 1e-12) {
    const h = Math.min(0.02, remaining);
    integrate(h);
    remaining -= h;
  }
  pushTrail();
}

function currentSpeed(): number {
  if (viewerSpeed !== null) return viewerSpeed;
  return simTime < 10 ? 1 : 10;
}

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - edge0) / (edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

function formatTime(t: number): string {
  const m = Math.floor(t / 60);
  const s = t - m * 60;
  return `${m.toString().padStart(2, '0')}:${s.toFixed(1).padStart(4, '0')}`;
}

function spawnSteam(): void {
  const i = pCursor;
  pCursor = (pCursor + 1) % MAX_PARTICLES;
  const angle = Math.random() * Math.PI * 2;
  const sp = 5 + Math.random() * 16;
  const x = (Math.random() - 0.5) * 12;
  const z = (Math.random() - 0.5) * 44;
  const y = PAD_TOP + 0.6 + Math.random() * 2.5;
  const vx0 = Math.cos(angle) * sp;
  const vz0 = Math.sin(angle) * sp * 0.7;
  const vy0 = 0.5 + Math.random() * 3.5;
  const size = 5 + Math.random() * 12;
  const life = 7 + Math.random() * 10;
  const white = Math.random() < 0.68;
  const r = white ? 0.92 : 0.52;
  const g = white ? 0.94 : 0.52;
  const b = white ? 0.97 : 0.55;
  pActive[i] = 1;
  pAge[i] = 0;
  pLife[i] = life;
  pSizes[i] = size;
  pAlphas[i] = 0;
  pPositions[i * 3] = x;
  pPositions[i * 3 + 1] = y;
  pPositions[i * 3 + 2] = z;
  pVel[i * 3] = vx0;
  pVel[i * 3 + 1] = vy0;
  pVel[i * 3 + 2] = vz0;
  pColors[i * 3] = r;
  pColors[i * 3 + 1] = g;
  pColors[i * 3 + 2] = b;
}

function updateParticles(dt: number, t: number): void {
  if (dt > 0) {
    const m = massAt(t);
    const T = thrustAt(t, m);
    let rate = 0;
    if (T > 0) {
      if (t < 12) rate = 110;
      else if (t < 40) rate = 35;
      else if (t < 80) rate = 8;
    }
    spawnAcc += rate * dt;
    let guard = 0;
    while (spawnAcc >= 1 && guard < 250) {
      spawnAcc -= 1;
      spawnSteam();
      guard++;
    }
    if (guard >= 250) spawnAcc = 0;

    for (let i = 0; i < MAX_PARTICLES; i++) {
      if (!pActive[i]) continue;
      pAge[i] += dt;
      if (pAge[i] >= pLife[i]) {
        pActive[i] = 0;
        pAlphas[i] = 0;
        continue;
      }
      const ix = i * 3;
      pVel[ix] *= Math.max(0, 1 - 0.18 * dt);
      pVel[ix + 2] *= Math.max(0, 1 - 0.18 * dt);
      pVel[ix + 1] += 1.1 * dt;
      pPositions[ix] += pVel[ix] * dt;
      pPositions[ix + 1] += pVel[ix + 1] * dt;
      pPositions[ix + 2] += pVel[ix + 2] * dt;
      pSizes[i] = Math.min(90, pSizes[i] + 3.0 * dt);
      const ageN = pAge[i] / pLife[i];
      pAlphas[i] = Math.max(0, 1 - ageN) * 0.55 * Math.min(1, pAge[i] * 2.0);
    }
  }
  pPosAttr.needsUpdate = true;
  pSizeAttr.needsUpdate = true;
  pAlphaAttr.needsUpdate = true;
  pColorAttr.needsUpdate = true;
}

function resetParticles(): void {
  pActive.fill(0);
  pAge.fill(0);
  pLife.fill(0);
  pSizes.fill(0);
  pAlphas.fill(0);
  spawnAcc = 0;
  pCursor = 0;
  pPosAttr.needsUpdate = true;
  pSizeAttr.needsUpdate = true;
  pAlphaAttr.needsUpdate = true;
  pColorAttr.needsUpdate = true;
}

function updatePlume(elapsedTime: number): void {
  const m = massAt(simTime);
  const T = thrustAt(simTime, m);
  const active = T > 0;
  plumeGroup.visible = active;
  if (!active) {
    plumeLight.intensity = 0;
    return;
  }
  const thin = 1 - Math.exp(-alt / 22000);
  const length = 8 + 130 * thin;
  const width = 1.3 + 11 * thin;
  const flick =
    0.82 +
    0.12 * Math.sin(elapsedTime * 43.0) +
    0.06 * Math.sin(elapsedTime * 97.0 + 1.7);
  core.scale.set(width * 0.45, length, width * 0.45);
  core.position.y = -length * 0.5;
  outer.scale.set(width, length * 1.08, width);
  outer.position.y = -length * 0.54;
  (core.material as THREE.MeshBasicMaterial).opacity = 0.85 * flick;
  (outer.material as THREE.MeshBasicMaterial).opacity = 0.42 * flick;
  for (let i = 0; i < diamonds.length; i++) {
    const d = diamonds[i];
    const f = 0.18 + i * 0.14;
    d.position.y = -length * f;
    const s = 0.6 + 0.4 * Math.sin(elapsedTime * 30.0 + i * 1.7);
    d.scale.setScalar(s * (1 + thin * 0.6));
    (d.material as THREE.MeshBasicMaterial).opacity = 0.8 * flick;
  }
  plumeLight.position.set(
    rocketGroup.position.x,
    rocketGroup.position.y + 0.8,
    rocketGroup.position.z,
  );
  const throttle = Math.min(1, T / (1.3 * M0 * G0));
  plumeLight.intensity =
    (18000 + 22000 * flick) * (0.5 + 0.5 * throttle);
}

function updateTrail(elapsedTime: number): void {
  const n = Math.min(trail.length, MAX_TRAIL);
  const start = Math.max(0, trail.length - MAX_TRAIL);
  for (let i = 0; i < n; i++) {
    const p = trail[start + i];
    const drift =
      Math.sin(i * 0.08 + elapsedTime * 0.12) * Math.min(25, i * 0.06);
    const driftZ =
      Math.cos(i * 0.06 + elapsedTime * 0.1) * Math.min(18, i * 0.04);
    trailPositions[i * 3] = p.x + drift;
    trailPositions[i * 3 + 1] = p.y;
    trailPositions[i * 3 + 2] = p.z + driftZ;
  }
  trailGeo.setDrawRange(0, n);
  trailAttr.needsUpdate = true;
  trailLine.visible = n > 1;
}

function updateCamera(delta: number, pitch: number): void {
  const center = tempCenter
    .set(0, 35, 0)
    .applyAxisAngle(zAxis, -pitch)
    .add(rocketGroup.position);
  const chase = alt > 90;
  const desiredPos = chase
    ? tempDesired.copy(rocketGroup.position).add(chaseOffset)
    : initialCamPos;
  const posT = 1 - Math.exp(-delta * (chase ? 7 : 2));
  camPos.lerp(desiredPos, posT);
  camTarget.lerp(center, 1 - Math.exp(-delta * 8));
  camera.position.copy(camPos);
  camera.lookAt(camTarget);
}

function updateSky(): void {
  const a = alt;
  sky.visible = a < 70000;
  const fade = smoothstep(30000, 100000, a);
  bgColor.copy(bgGround).lerp(bgSpace, fade);
  scene.background = bgColor;
  fog.density = a > 80000 ? 0 : 0.00007 * Math.exp(-a / 18000);
  const starOpacity = smoothstep(70000, 100000, a);
  stars.visible = starOpacity > 0.001;
  starMat.opacity = starOpacity;
  skyMat.uniforms['rayleigh'].value =
    2.0 * (1.0 - smoothstep(40000, 90000, a)) + 0.05;
  skyMat.uniforms['turbidity'].value =
    10.0 * (1.0 - smoothstep(20000, 70000, a)) + 0.5;
  const localVisible = a < 30000;
  ground.visible = localVisible;
  ocean.visible = localVisible;
  beach.visible = localVisible;
  localDetails.visible = localVisible;
}

const overlay = document.createElement('div');
overlay.style.cssText =
  'position:fixed;left:12px;top:12px;z-index:10;color:#fff;font:12px/1.4 monospace;background:rgba(0,0,0,0.45);padding:8px 10px;border-radius:6px;pointer-events:none;text-shadow:0 1px 2px #000;';
const dataEl = document.createElement('div');
dataEl.style.cssText = 'white-space:pre;';
overlay.appendChild(dataEl);
const controls = document.createElement('div');
controls.style.cssText =
  'margin-top:6px;display:flex;gap:6px;pointer-events:auto;';
const speedValues = [1, 10, 30];
const speedLabels = ['x1', 'x10', 'x30'];
const buttons: HTMLButtonElement[] = [];
for (let i = 0; i < 3; i++) {
  const b = document.createElement('button');
  b.textContent = speedLabels[i];
  b.style.cssText =
    'font:12px monospace;color:#ddd;background:rgba(255,255,255,0.14);border:1px solid rgba(255,255,255,0.25);border-radius:4px;padding:3px 7px;cursor:pointer;';
  b.addEventListener('click', () => setSpeed(speedValues[i]));
  controls.appendChild(b);
  buttons.push(b);
}
overlay.appendChild(controls);
document.body.appendChild(overlay);

function setSpeed(v: number): void {
  viewerSpeed = v;
  updateSpeedButtons();
}

function updateSpeedButtons(): void {
  for (let i = 0; i < buttons.length; i++) {
    const chosen =
      viewerSpeed !== null
        ? viewerSpeed === speedValues[i]
        : i === 0
          ? simTime < 10
          : i === 1
            ? simTime >= 10
            : false;
    buttons[i].style.background = chosen
      ? 'rgba(43,127,255,0.9)'
      : 'rgba(255,255,255,0.14)';
    buttons[i].style.color = chosen ? '#fff' : '#ddd';
  }
}

function updateOverlay(speed: number): void {
  const km = alt / 1000;
  dataEl.textContent = `T+ ${formatTime(simTime)}  ALT ${km.toFixed(2)} km  VEL ${vy.toFixed(0)} m/s  x${speed}${rocket.paused ? '  PAUSED' : ''}`;
  updateSpeedButtons();
}

function resetCamera(): void {
  camPos.copy(initialCamPos);
  camTarget.set(0, 35, 0);
  camera.position.copy(camPos);
  camera.lookAt(camTarget);
}

const rocket = {
  paused: false,
  reset(): void {
    simTime = 0;
    alt = 0;
    vy = 0;
    vx = 0;
    downrange = 0;
    viewerSpeed = null;
    trail.length = 0;
    rocketGroup.position.set(0, PAD_TOP, 0);
    rocketGroup.rotation.z = 0;
    resetParticles();
    resetCamera();
    updateSpeedButtons();
  },
  step(dt: number): void {
    stepSim(dt);
  },
  state(): {
    t: number;
    alt: number;
    vel: number;
    acc: number;
    pitch: number;
    speed: number;
  } {
    return {
      t: simTime,
      alt,
      vel: vy,
      acc: netVerticalAccel(),
      pitch: pitchAt(simTime),
      speed: Math.sqrt(vx * vx + vy * vy),
    };
  },
  trail,
};

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__rocket = rocket;

function updateWorld(delta: number, speed: number, elapsedTime: number): void {
  const pitch = pitchAt(simTime);
  rocketGroup.position.set(downrange, PAD_TOP + alt, 0);
  rocketGroup.rotation.z = -pitch;
  updatePlume(elapsedTime);
  const simDelta = rocket.paused ? 0 : Math.min(delta, 1 / 30) * speed;
  updateParticles(Math.min(simDelta, 0.12), simTime);
  updateTrail(elapsedTime);
  updateCamera(delta, pitch);
  updateSky();
  updateOverlay(speed);
}

function onResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(w, h);
  composer.setSize(w, h);
  const fovRad = (camera.fov * Math.PI) / 180;
  particleMaterial.uniforms.uScale.value =
    (h * renderer.getPixelRatio()) / (2 * Math.tan(fovRad / 2));
}

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(
  new THREE.Vector2(window.innerWidth, window.innerHeight),
  0.9,
  0.6,
  0.85,
);
composer.addPass(bloom);
composer.addPass(new OutputPass());

window.addEventListener('resize', onResize);
window.addEventListener('keydown', (e: KeyboardEvent) => {
  if (e.key === '1') setSpeed(1);
  else if (e.key === '2') setSpeed(10);
  else if (e.key === '3') setSpeed(30);
});

onResize();
updateSpeedButtons();

let lastTime = performance.now();
let firstFrame = true;

renderer.setAnimationLoop((time: number) => {
  const delta = Math.min(Math.max(0, (time - lastTime) / 1000), 0.1);
  lastTime = time;
  const speed = currentSpeed();
  if (!rocket.paused) {
    rocket.step(Math.min(delta, 1 / 30) * speed);
  }
  elapsed += delta;
  updateWorld(delta, speed, elapsed);
  composer.render();
  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});
```