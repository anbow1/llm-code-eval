```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const G0 = 9.81;
const EARTH_R = 6_371_000;
const M0 = 550_000;
const DRY_MASS = 220_000;
const BURN_TIME = 200;
const PAD_TOP = 0;

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - edge0) / (edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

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
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.setClearColor(0x000000, 1);
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#000';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x000000);
const fog = new THREE.Fog(0xc8d8e4, 300, 20_000);
scene.fog = fog;

const camera = new THREE.PerspectiveCamera(
  55,
  window.innerWidth / window.innerHeight,
  0.5,
  20_000_000,
);
camera.position.set(55, 6, 95);
const camTarget = new THREE.Vector3(0, 35, 0);
camera.lookAt(camTarget);

const maxAniso = renderer.capabilities.getMaxAnisotropy();
const sunDir = new THREE.Vector3(-0.35, 0.45, -0.82).normalize();

const sun = new THREE.DirectionalLight(0xfff2df, 3.2);
sun.position.copy(sunDir).multiplyScalar(520);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -260;
sun.shadow.camera.right = 260;
sun.shadow.camera.top = 260;
sun.shadow.camera.bottom = -260;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 1200;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.02;
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0xbfd8ff, 0x4a3f2a, 0.62);
scene.add(hemi);

function makeConcreteTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = c.height = 512;
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = '#9b988f';
  ctx.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 22_000; i++) {
    const v = 70 + Math.floor(Math.random() * 100);
    const a = 0.025 + Math.random() * 0.09;
    ctx.fillStyle = `rgba(${v},${v},${v - 4},${a})`;
    const s = 1 + Math.random() * 2.5;
    ctx.fillRect(Math.random() * 512, Math.random() * 512, s, s);
  }
  ctx.strokeStyle = 'rgba(55,53,49,0.22)';
  ctx.lineWidth = 1;
  for (let i = 0; i < 24; i++) {
    ctx.beginPath();
    let x = Math.random() * 512;
    let y = Math.random() * 512;
    ctx.moveTo(x, y);
    for (let j = 0; j < 5; j++) {
      x += (Math.random() - 0.5) * 55;
      y += (Math.random() - 0.5) * 55;
      ctx.lineTo(x, y);
    }
    ctx.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(9, 9);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = maxAniso;
  return t;
}

function makeGroundTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = c.height = 512;
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = '#4b5a32';
  ctx.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 9000; i++) {
    const g = 45 + Math.floor(Math.random() * 65);
    const r = 35 + Math.floor(Math.random() * 45);
    const b = 20 + Math.floor(Math.random() * 35);
    const a = 0.04 + Math.random() * 0.13;
    ctx.fillStyle = `rgba(${r},${g},${b},${a})`;
    const s = 1 + Math.random() * 5;
    ctx.fillRect(Math.random() * 512, Math.random() * 512, s, s);
  }
  for (let i = 0; i < 260; i++) {
    const x = Math.random() * 512;
    const y = Math.random() * 512;
    const r = 4 + Math.random() * 24;
    const grd = ctx.createRadialGradient(x, y, 0, x, y, r);
    grd.addColorStop(0, 'rgba(94,84,48,0.16)');
    grd.addColorStop(1, 'rgba(94,84,48,0)');
    ctx.fillStyle = grd;
    ctx.fillRect(x - r, y - r, r * 2, r * 2);
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(70, 70);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = maxAniso;
  return t;
}

function makeMarkingTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 1024;
  const ctx = c.getContext('2d')!;
  ctx.clearRect(0, 0, 512, 1024);

  const fx = 42;
  const fy = 42;
  const fw = 230;
  const fh = 122;
  const stripe = fh / 13;
  for (let i = 0; i < 13; i++) {
    ctx.fillStyle = i % 2 === 0 ? '#b22234' : '#f7f7f7';
    ctx.fillRect(fx, fy + i * stripe, fw, stripe + 1);
  }
  ctx.fillStyle = '#3c3b6e';
  ctx.fillRect(fx, fy, fw * 0.42, stripe * 7);
  ctx.fillStyle = '#ffffff';
  for (let row = 0; row < 5; row++) {
    for (let col = 0; col < 6; col++) {
      const sx = fx + 10 + col * 14 + (row % 2) * 5;
      const sy = fy + 8 + row * 14;
      ctx.beginPath();
      ctx.arc(sx, sy, 1.8, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  ctx.fillStyle = '#20201f';
  ctx.font = 'bold 92px Arial, Helvetica, sans-serif';
  ctx.fillText('FALCON', 38, 310);
  ctx.font = 'bold 150px Arial, Helvetica, sans-serif';
  ctx.fillText('9', 38, 455);
  ctx.font = 'bold 42px Arial, Helvetica, sans-serif';
  ctx.fillText('SPACEX', 42, 525);

  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = maxAniso;
  return t;
}

function makeParticleTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const ctx = c.getContext('2d')!;
  const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(0.22, 'rgba(255,255,255,0.82)');
  g.addColorStop(0.55, 'rgba(255,255,255,0.28)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

const concreteTex = makeConcreteTexture();
const groundTex = makeGroundTexture();
const markingTex = makeMarkingTexture();
const particleTex = makeParticleTexture();

const concreteMat = new THREE.MeshStandardMaterial({
  map: concreteTex,
  color: 0xffffff,
  roughness: 0.92,
  metalness: 0.0,
});
const groundMat = new THREE.MeshStandardMaterial({
  map: groundTex,
  color: 0xffffff,
  roughness: 1.0,
  metalness: 0.0,
});
const metalMat = new THREE.MeshStandardMaterial({
  color: 0x8b9096,
  roughness: 0.38,
  metalness: 0.78,
});
const darkMetalMat = new THREE.MeshStandardMaterial({
  color: 0x303338,
  roughness: 0.42,
  metalness: 0.82,
});
const whiteMat = new THREE.MeshStandardMaterial({
  color: 0xf2f2f0,
  roughness: 0.44,
  metalness: 0.05,
});
const darkBandMat = new THREE.MeshStandardMaterial({
  color: 0x17191c,
  roughness: 0.62,
  metalness: 0.18,
});
const engineMat = new THREE.MeshStandardMaterial({
  color: 0x2b2d31,
  roughness: 0.3,
  metalness: 0.9,
});
const roadMat = new THREE.MeshStandardMaterial({
  color: 0x262626,
  roughness: 0.92,
  metalness: 0.0,
});
const sandMat = new THREE.MeshStandardMaterial({
  color: 0xc2b184,
  roughness: 1.0,
  metalness: 0.0,
});
const oceanMat = new THREE.MeshPhysicalMaterial({
  color: 0x1b4a63,
  roughness: 0.28,
  metalness: 0.05,
  clearcoat: 0.65,
  clearcoatRoughness: 0.22,
});

const localWorld = new THREE.Group();
scene.add(localWorld);

const land = new THREE.Mesh(new THREE.PlaneGeometry(40_000, 22_000), groundMat);
land.rotation.x = -Math.PI / 2;
land.position.set(0, 0, 9000);
land.receiveShadow = true;
localWorld.add(land);

const beach = new THREE.Mesh(new THREE.PlaneGeometry(40_000, 320), sandMat);
beach.rotation.x = -Math.PI / 2;
beach.position.set(0, 0.035, -1840);
beach.receiveShadow = true;
localWorld.add(beach);

const ocean = new THREE.Mesh(new THREE.PlaneGeometry(400_000, 400_000), oceanMat);
ocean.rotation.x = -Math.PI / 2;
ocean.position.set(0, -0.65, -200_000);
ocean.receiveShadow = true;
localWorld.add(ocean);

function addRoad(x: number, z: number, w: number, l: number, rotY: number): void {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, l), roadMat);
  m.rotation.x = -Math.PI / 2;
  m.rotation.z = rotY;
  m.position.set(x, 0.07, z);
  m.receiveShadow = true;
  localWorld.add(m);
}
addRoad(300, 5000, 14, 30_000, 0);
addRoad(0, 620, 30_000, 14, Math.PI / 2);
addRoad(-1200, 2600, 10, 12_000, 0.35);

const buildingMats = [
  new THREE.MeshStandardMaterial({ color: 0xb8b4a8, roughness: 0.9 }),
  new THREE.MeshStandardMaterial({ color: 0x9ea4a8, roughness: 0.85 }),
  new THREE.MeshStandardMaterial({ color: 0xc9c5b8, roughness: 0.92 }),
  new THREE.MeshStandardMaterial({ color: 0x7e858a, roughness: 0.8 }),
];
for (let i = 0; i < 26; i++) {
  let x = 0;
  let z = 0;
  do {
    x = (Math.random() - 0.5) * 6500;
    z = -1200 + Math.random() * 6500;
  } while (Math.hypot(x, z) < 240);
  const w = 8 + Math.random() * 18;
  const d = 8 + Math.random() * 18;
  const h = 4 + Math.random() * 11;
  const b = new THREE.Mesh(
    new THREE.BoxGeometry(w, h, d),
    buildingMats[i % buildingMats.length],
  );
  b.position.set(x, h * 0.5, z);
  b.castShadow = true;
  b.receiveShadow = true;
  localWorld.add(b);
  const roof = new THREE.Mesh(
    new THREE.BoxGeometry(w * 1.04, 0.5, d * 1.04),
    darkMetalMat,
  );
  roof.position.set(x, h + 0.25, z);
  roof.castShadow = true;
  roof.receiveShadow = true;
  localWorld.add(roof);
}

const vegGeo = new THREE.IcosahedronGeometry(1, 0);
const vegMat = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  roughness: 1.0,
  metalness: 0.0,
  flatShading: true,
});
const veg = new THREE.InstancedMesh(vegGeo, vegMat, 900);
const dummy = new THREE.Object3D();
const vegColor = new THREE.Color();
for (let i = 0; i < 900; i++) {
  let x = 0;
  let z = 0;
  do {
    x = (Math.random() - 0.5) * 9500;
    z = -1500 + Math.random() * 7600;
  } while (Math.hypot(x, z) < 185);
  const s = 1.2 + Math.random() * 4.2;
  dummy.position.set(x, s * 0.55, z);
  dummy.rotation.set(Math.random() * 0.4, Math.random() * Math.PI * 2, Math.random() * 0.4);
  dummy.scale.set(s * (0.8 + Math.random() * 0.7), s, s * (0.8 + Math.random() * 0.7));
  dummy.updateMatrix();
  veg.setMatrixAt(i, dummy.matrix);
  vegColor.setHSL(
    0.21 + Math.random() * 0.09,
    0.32 + Math.random() * 0.28,
    0.16 + Math.random() * 0.13,
  );
  veg.setColorAt(i, vegColor);
}
veg.instanceMatrix.needsUpdate = true;
if (veg.instanceColor) veg.instanceColor.needsUpdate = true;
veg.receiveShadow = true;
localWorld.add(veg);

const pad = new THREE.Mesh(new THREE.BoxGeometry(150, 2, 150), concreteMat);
pad.position.set(0, -1, 0);
pad.receiveShadow = true;
pad.castShadow = true;
localWorld.add(pad);

const trenchMat = new THREE.MeshStandardMaterial({
  color: 0x0b0b0c,
  roughness: 1.0,
  metalness: 0.0,
});
const trench = new THREE.Mesh(new THREE.BoxGeometry(16, 0.22, 112), trenchMat);
trench.position.set(0, 0.03, 0);
trench.receiveShadow = true;
localWorld.add(trench);
for (const sx of [-8.5, 8.5]) {
  const wall = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1.1, 112), concreteMat);
  wall.position.set(sx, 0.55, 0);
  wall.castShadow = true;
  wall.receiveShadow = true;
  localWorld.add(wall);
}
for (let i = 0; i < 4; i++) {
  const a = (i / 4) * Math.PI * 2 + Math.PI / 4;
  const clamp = new THREE.Mesh(new THREE.BoxGeometry(2.2, 1.4, 2.2), darkMetalMat);
  clamp.position.set(Math.cos(a) * 4.6, 0.7, Math.sin(a) * 4.6);
  clamp.castShadow = true;
  clamp.receiveShadow = true;
  localWorld.add(clamp);
}

function makeBeam(
  a: THREE.Vector3,
  b: THREE.Vector3,
  radius: number,
  material: THREE.Material,
): THREE.Mesh {
  const dir = new THREE.Vector3().subVectors(b, a);
  const len = dir.length();
  const geo = new THREE.CylinderGeometry(radius, radius, len, 6, 1, false);
  const mesh = new THREE.Mesh(geo, material);
  mesh.position.copy(a).add(b).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

const tower = new THREE.Group();
tower.position.set(14, 0, 0);
const towerCorners = [
  new THREE.Vector3(-1, 0, -1),
  new THREE.Vector3(1, 0, -1),
  new THREE.Vector3(1, 0, 1),
  new THREE.Vector3(-1, 0, 1),
];
const towerH = 95;
function towerPoint(corner: THREE.Vector3, y: number): THREE.Vector3 {
  const s = 1 - 0.36 * (y / towerH);
  return new THREE.Vector3(corner.x * 4.2 * s, y, corner.z * 4.2 * s);
}
for (const c of towerCorners) {
  tower.add(makeBeam(towerPoint(c, 0), towerPoint(c, towerH), 0.34, metalMat));
}
for (let y = 10; y < towerH; y += 10) {
  for (let i = 0; i < 4; i++) {
    const a = towerCorners[i];
    const b = towerCorners[(i + 1) % 4];
    tower.add(makeBeam(towerPoint(a, y), towerPoint(b, y), 0.16, metalMat));
    if (y + 10 < towerH) {
      tower.add(makeBeam(towerPoint(a, y), towerPoint(b, y + 10), 0.11, metalMat));
    }
  }
}
for (const y of [20, 40, 60, 80]) {
  const platform = new THREE.Mesh(new THREE.BoxGeometry(9.4, 0.38, 9.4), metalMat);
  platform.position.set(0, y, 0);
  platform.castShadow = true;
  platform.receiveShadow = true;
  tower.add(platform);
}
for (const y of [20, 40, 60]) {
  tower.add(makeBeam(new THREE.Vector3(-4, y, 0), new THREE.Vector3(-14.2, y, 0), 0.24, metalMat));
}
localWorld.add(tower);

function createLightningMast(angle: number): THREE.Group {
  const g = new THREE.Group();
  g.position.set(Math.cos(angle) * 132, 0, Math.sin(angle) * 132);
  const base = 3.4;
  const top = 1.15;
  const h = 162;
  const corners = [
    new THREE.Vector3(-1, 0, -1),
    new THREE.Vector3(1, 0, -1),
    new THREE.Vector3(1, 0, 1),
    new THREE.Vector3(-1, 0, 1),
  ];
  const p = (c: THREE.Vector3, y: number): THREE.Vector3 => {
    const s = 1 - 0.68 * (y / h);
    return new THREE.Vector3(c.x * base * s, y, c.z * base * s);
  };
  for (const c of corners) {
    g.add(makeBeam(p(c, 0), p(c, h), 0.28, metalMat));
  }
  for (let y = 18; y < h; y += 18) {
    for (let i = 0; i < 4; i++) {
      const a = corners[i];
      const b = corners[(i + 1) % 4];
      g.add(makeBeam(p(a, y), p(b, y), 0.12, metalMat));
      if (y + 18 < h) {
        g.add(makeBeam(p(a, y), p(b, y + 18), 0.09, metalMat));
      }
    }
  }
  return g;
}
localWorld.add(createLightningMast(Math.PI * 0.22));
localWorld.add(createLightningMast(Math.PI * 0.78));
localWorld.add(createLightningMast(Math.PI * 1.28));

let simTime = 0;
let alt = 0;
let downrange = 0;
let vx = 0;
let vy = 0;
let manualSpeed: number | null = null;
let speedButtons: HTMLButtonElement[] = [];

const trail: Array<{ x: number; y: number; z: number }> = [];

function massAt(t: number): number {
  const u = Math.min(1, Math.max(0, t / BURN_TIME));
  return M0 + (DRY_MASS - M0) * u;
}

function thrustAt(t: number, m: number): number {
  if (t >= BURN_TIME) return 0;
  return Math.min(1.3 * M0 * G0, 3 * m * G0);
}

function pitchAt(t: number): number {
  if (t <= 10) return 0;
  if (t < 150) {
    const u = (t - 10) / 140;
    return 0.5 * (u * u * (3 - 2 * u));
  }
  return 0.5;
}

function currentThrottle(): number {
  return simTime < BURN_TIME ? 1 : 0;
}

function getPlaybackSpeed(): number {
  return manualSpeed !== null ? manualSpeed : simTime < 10 ? 1 : 10;
}

function resetSmoke(): void {
  smokeAge.fill(1e9);
  smokeLife.fill(1);
  smokeOpacities.fill(0);
  smokeAccumulator = 0;
  smokeCursor = 0;
  for (let i = 0; i < MAX_SMOKE; i++) {
    smokePositions[i * 3 + 1] = -1000;
  }
  smokePosAttr.needsUpdate = true;
  smokeOpacityAttr.needsUpdate = true;
  smokeSizeAttr.needsUpdate = true;
  smokeColorAttr.needsUpdate = true;
}

function resetVisualTrail(): void {
  visualTrail.length = 0;
  syncedTrailCount = 0;
  trailPosAttr.needsUpdate = true;
  trailGeo.setDrawRange(0, 0);
}

function reset(): void {
  simTime = 0;
  alt = 0;
  downrange = 0;
  vx = 0;
  vy = 0;
  trail.length = 0;
  manualSpeed = null;
  resetSmoke();
  resetVisualTrail();
  updateSpeedButtons();
  camera.position.set(55, 6, 95);
  camTarget.set(0, 35, 0);
  camera.lookAt(camTarget);
}

function step(dt: number): void {
  if (!Number.isFinite(dt) || dt <= 0) return;
  let remaining = dt;
  while (remaining > 1e-9) {
    const h = Math.min(0.02, remaining);
    const m = massAt(simTime);
    const T = thrustAt(simTime, m);
    const pitch = pitchAt(simTime);
    const g = G0 * Math.pow(EARTH_R / (EARTH_R + alt), 2);
    const aT = T / m;
    const ax = aT * Math.sin(pitch);
    const ay = aT * Math.cos(pitch) - g;

    vx += ax * h;
    vy += ay * h;
    downrange += vx * h;
    alt += vy * h;
    if (alt < PAD_TOP) {
      alt = PAD_TOP;
      if (vy < 0) vy = 0;
    }
    simTime += h;
    remaining -= h;
  }
  trail.push({ x: downrange, y: alt, z: 0 });
}

function state(): {
  t: number;
  alt: number;
  vel: number;
  acc: number;
  pitch: number;
  speed: number;
} {
  const m = massAt(simTime);
  const T = thrustAt(simTime, m);
  const pitch = pitchAt(simTime);
  const g = G0 * Math.pow(EARTH_R / (EARTH_R + alt), 2);
  const acc = (T / m) * Math.cos(pitch) - g;
  return {
    t: simTime,
    alt,
    vel: Math.hypot(vx, vy),
    acc,
    pitch,
    speed: getPlaybackSpeed(),
  };
}

const rocketApi = {
  reset,
  step,
  state,
  trail,
  paused: false,
};

(window as any).__rocket = rocketApi;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

const rocket = new THREE.Group();
scene.add(rocket);

const engineSection = new THREE.Mesh(
  new THREE.CylinderGeometry(1.85, 1.85, 3.8, 32),
  engineMat,
);
engineSection.position.y = 3.1;
rocket.add(engineSection);

for (let i = 0; i < 9; i++) {
  let x = 0;
  let z = 0;
  if (i > 0) {
    const a = ((i - 1) / 8) * Math.PI * 2;
    x = Math.cos(a) * 0.92;
    z = Math.sin(a) * 0.92;
  }
  const nozzle = new THREE.Mesh(
    new THREE.CylinderGeometry(0.28, 0.52, 1.2, 12, 1, true),
    engineMat,
  );
  nozzle.position.set(x, 0.6, z);
  rocket.add(nozzle);
}

const mainBody = new THREE.Mesh(
  new THREE.CylinderGeometry(1.85, 1.85, 47, 32),
  whiteMat,
);
mainBody.position.y = 28.5;
rocket.add(mainBody);

const interstage = new THREE.Mesh(
  new THREE.CylinderGeometry(1.86, 1.86, 5, 32),
  darkBandMat,
);
interstage.position.y = 54.5;
rocket.add(interstage);

for (const y of [52, 57]) {
  const ring = new THREE.Mesh(
    new THREE.CylinderGeometry(1.9, 1.9, 0.32, 32),
    darkMetalMat,
  );
  ring.position.y = y;
  rocket.add(ring);
}

const fairingProfile = [
  new THREE.Vector2(1.85, 57),
  new THREE.Vector2(1.85, 61.5),
  new THREE.Vector2(1.76, 63.5),
  new THREE.Vector2(1.52, 65.5),
  new THREE.Vector2(1.08, 67.6),
  new THREE.Vector2(0.55, 69.1),
  new THREE.Vector2(0.0, 70),
];
const fairing = new THREE.Mesh(new THREE.LatheGeometry(fairingProfile, 32), whiteMat);
rocket.add(fairing);

const markingMat = new THREE.MeshStandardMaterial({
  map: markingTex,
  transparent: true,
  roughness: 0.6,
  metalness: 0.0,
  polygonOffset: true,
  polygonOffsetFactor: -1,
});
const markingFront = new THREE.Mesh(new THREE.PlaneGeometry(2.35, 8.2), markingMat);
markingFront.position.set(0, 43, 1.865);
rocket.add(markingFront);
const markingBack = new THREE.Mesh(new THREE.PlaneGeometry(2.35, 8.2), markingMat);
markingBack.position.set(0, 43, -1.865);
markingBack.rotation.y = Math.PI;
rocket.add(markingBack);
const markingRight = new THREE.Mesh(new THREE.PlaneGeometry(2.35, 8.2), markingMat);
markingRight.position.set(1.865, 43, 0);
markingRight.rotation.y = Math.PI / 2;
rocket.add(markingRight);
const markingLeft = new THREE.Mesh(new THREE.PlaneGeometry(2.35, 8.2), markingMat);
markingLeft.position.set(-1.865, 43, 0);
markingLeft.rotation.y = -Math.PI / 2;
rocket.add(markingLeft);

rocket.traverse((obj) => {
  if (obj instanceof THREE.Mesh) {
    obj.castShadow = true;
    obj.receiveShadow = true;
  }
});

const plumeCones = new THREE.Group();
rocket.add(plumeCones);

const plumeCoreMat = new THREE.ShaderMaterial({
  uniforms: {
    uTime: { value: 0 },
    uIntensity: { value: 1 },
  },
  vertexShader: `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    uniform float uTime;
    uniform float uIntensity;
    varying vec2 vUv;
    void main() {
      float y = clamp(vUv.y, 0.0, 1.0);
      float a = smoothstep(0.0, 0.88, y);
      float flicker = 0.82 + 0.18 * sin(uTime * 47.0 + y * 23.0);
      vec3 col = mix(vec3(1.0, 0.32, 0.035), vec3(1.0, 0.96, 0.78), pow(y, 2.2));
      gl_FragColor = vec4(col * (1.25 + 0.35 * flicker), a * uIntensity * flicker);
    }
  `,
  transparent: true,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
  side: THREE.DoubleSide,
});

const plumeOuterMat = new THREE.ShaderMaterial({
  uniforms: {
    uTime: { value: 0 },
    uIntensity: { value: 0.55 },
  },
  vertexShader: `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    uniform float uTime;
    uniform float uIntensity;
    varying vec2 vUv;
    void main() {
      float y = clamp(vUv.y, 0.0, 1.0);
      float a = smoothstep(0.0, 0.92, y);
      float flicker = 0.8 + 0.2 * sin(uTime * 31.0 + y * 17.0);
      vec3 col = mix(vec3(1.0, 0.16, 0.015), vec3(1.0, 0.58, 0.16), y);
      gl_FragColor = vec4(col, a * uIntensity * flicker);
    }
  `,
  transparent: true,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
  side: THREE.DoubleSide,
});

const plumeInner = new THREE.Mesh(
  new THREE.CylinderGeometry(0.28, 1.05, 1, 14, 1, true),
  plumeCoreMat,
);
plumeInner.position.y = -0.5;
plumeCones.add(plumeInner);

const plumeOuter = new THREE.Mesh(
  new THREE.CylinderGeometry(0.95, 3.8, 1, 18, 1, true),
  plumeOuterMat,
);
plumeOuter.position.y = -0.5;
plumeCones.add(plumeOuter);

const glowMat = new THREE.SpriteMaterial({
  map: particleTex,
  color: 0xffd9a0,
  transparent: true,
  opacity: 1,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
});
const glow = new THREE.Sprite(glowMat);
glow.position.set(0, -2, 0);
glow.scale.set(18, 18, 1);
rocket.add(glow);

const diamondMat = new THREE.SpriteMaterial({
  map: particleTex,
  color: 0xfff2c8,
  transparent: true,
  opacity: 0.9,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
});
const diamondSprites: THREE.Sprite[] = [];
for (let i = 0; i < 5; i++) {
  const s = new THREE.Sprite(diamondMat);
  s.position.set(0, -2 - i * 2, 0);
  s.scale.set(2.8, 2.8, 1);
  rocket.add(s);
  diamondSprites.push(s);
}

const plumeLight = new THREE.PointLight(0xffb060, 0, 650, 2);
plumeLight.position.set(0, -2, 0);
plumeLight.castShadow = false;
rocket.add(plumeLight);

const MAX_SMOKE = 700;
const smokePositions = new Float32Array(MAX_SMOKE * 3);
const smokeSizes = new Float32Array(MAX_SMOKE);
const smokeOpacities = new Float32Array(MAX_SMOKE);
const smokeColors = new Float32Array(MAX_SMOKE * 3);
const smokeVel = new Float32Array(MAX_SMOKE * 3);
const smokeAge = new Float32Array(MAX_SMOKE);
const smokeLife = new Float32Array(MAX_SMOKE);
const smokeBaseSize = new Float32Array(MAX_SMOKE);
let smokeCursor = 0;
let smokeAccumulator = 0;

for (let i = 0; i < MAX_SMOKE; i++) {
  smokeAge[i] = 1e9;
  smokeLife[i] = 1;
  smokePositions[i * 3 + 1] = -1000;
  smokeColors[i * 3] = 0.9;
  smokeColors[i * 3 + 1] = 0.9;
  smokeColors[i * 3 + 2] = 0.9;
}

const smokeGeo = new THREE.BufferGeometry();
const smokePosAttr = new THREE.BufferAttribute(smokePositions, 3);
smokePosAttr.setUsage(THREE.DynamicDrawUsage);
const smokeSizeAttr = new THREE.BufferAttribute(smokeSizes, 1);
smokeSizeAttr.setUsage(THREE.DynamicDrawUsage);
const smokeOpacityAttr = new THREE.BufferAttribute(smokeOpacities, 1);
smokeOpacityAttr.setUsage(THREE.DynamicDrawUsage);
const smokeColorAttr = new THREE.BufferAttribute(smokeColors, 3);
smokeColorAttr.setUsage(THREE.DynamicDrawUsage);
smokeGeo.setAttribute('position', smokePosAttr);
smokeGeo.setAttribute('aSize', smokeSizeAttr);
smokeGeo.setAttribute('aOpacity', smokeOpacityAttr);
smokeGeo.setAttribute('aColor', smokeColorAttr);

const smokeMat = new THREE.ShaderMaterial({
  vertexShader: `
    attribute float aSize;
    attribute float aOpacity;
    attribute vec3 aColor;
    varying float vOpacity;
    varying vec3 vColor;
    void main() {
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      gl_PointSize = min(230.0, aSize * (300.0 / max(1.0, -mv.z)));
      gl_Position = projectionMatrix * mv;
      vOpacity = aOpacity;
      vColor = aColor;
    }
  `,
  fragmentShader: `
    varying float vOpacity;
    varying vec3 vColor;
    void main() {
      vec2 c = gl_PointCoord - vec2(0.5);
      float d = length(c);
      float a = smoothstep(0.5, 0.04, d) * vOpacity;
      if (a < 0.008) discard;
      gl_FragColor = vec4(vColor, a);
    }
  `,
  transparent: true,
  depthWrite: false,
  depthTest: true,
  blending: THREE.NormalBlending,
});

const smokePoints = new THREE.Points(smokeGeo, smokeMat);
smokePoints.frustumCulled = false;
smokePoints.renderOrder = 2;
scene.add(smokePoints);

function spawnSmokeParticle(intensity: number): void {
  const i = smokeCursor;
  smokeCursor = (smokeCursor + 1) % MAX_SMOKE;
  const side = Math.random() < 0.5 ? -1 : 1;
  smokeAge[i] = 0;
  smokeLife[i] = 5 + Math.random() * 9;
  smokePositions[i * 3] = (Math.random() - 0.5) * 12;
  smokePositions[i * 3 + 1] = 1 + Math.random() * 4;
  smokePositions[i * 3 + 2] = side * (42 + Math.random() * 14);
  smokeVel[i * 3] = (Math.random() - 0.5) * 5;
  smokeVel[i * 3 + 1] = 1 + Math.random() * 4;
  smokeVel[i * 3 + 2] = side * (10 + Math.random() * 22) * intensity;
  smokeBaseSize[i] = 6 + Math.random() * 16;
  smokeSizes[i] = smokeBaseSize[i];
  smokeOpacities[i] = 0;
  const shade = 0.74 + Math.random() * 0.26;
  smokeColors[i * 3] = shade;
  smokeColors[i * 3 + 1] = shade;
  smokeColors[i * 3 + 2] = shade * 0.98;
}

function updateSmoke(dt: number, throttle: number, altitude: number): void {
  if (dt > 0) {
    const rate = altitude < 3000 ? 50 + 150 * throttle : 0;
    smokeAccumulator += dt * rate;
    while (smokeAccumulator >= 1) {
      spawnSmokeParticle(Math.max(0.2, throttle));
      smokeAccumulator -= 1;
    }
  }
  for (let i = 0; i < MAX_SMOKE; i++) {
    if (smokeAge[i] < smokeLife[i]) {
      smokeAge[i] += dt;
      const age = smokeAge[i];
      const lifeT = Math.min(1, age / smokeLife[i]);
      smokePositions[i * 3] += smokeVel[i * 3] * dt;
      smokePositions[i * 3 + 1] += smokeVel[i * 3 + 1] * dt;
      smokePositions[i * 3 + 2] += smokeVel[i * 3 + 2] * dt;
      smokeVel[i * 3 + 1] += (2.2 - smokeVel[i * 3 + 1] * 0.18) * dt;
      smokeVel[i * 3] *= Math.exp(-0.12 * dt);
      smokeVel[i * 3 + 2] *= Math.exp(-0.12 * dt);
      smokePositions[i * 3] += Math.sin(age * 1.7 + i) * 0.35 * dt;
      smokePositions[i * 3 + 2] += Math.cos(age * 1.3 + i * 0.7) * 0.35 * dt;
      smokeSizes[i] = smokeBaseSize[i] * (1 + lifeT * 2.3);
      smokeOpacities[i] = Math.min(1, age * 2.2) * (1 - lifeT) * 0.55;
    } else {
      smokeOpacities[i] = 0;
    }
  }
  smokePosAttr.needsUpdate = true;
  smokeSizeAttr.needsUpdate = true;
  smokeOpacityAttr.needsUpdate = true;
  smokeColorAttr.needsUpdate = true;
}

const MAX_TRAIL = 20_000;
const trailPositions = new Float32Array(MAX_TRAIL * 3);
const trailGeo = new THREE.BufferGeometry();
const trailPosAttr = new THREE.BufferAttribute(trailPositions, 3);
trailPosAttr.setUsage(THREE.DynamicDrawUsage);
trailGeo.setAttribute('position', trailPosAttr);
trailGeo.setDrawRange(0, 0);

const trailLine = new THREE.Line(
  trailGeo,
  new THREE.LineBasicMaterial({
    color: 0xffffff,
    transparent: true,
    opacity: 0.55,
    depthWrite: false,
  }),
);
trailLine.frustumCulled = false;
trailLine.renderOrder = 1;
scene.add(trailLine);

const trailPoints = new THREE.Points(
  trailGeo,
  new THREE.PointsMaterial({
    map: particleTex,
    color: 0xffffff,
    size: 9,
    transparent: true,
    opacity: 0.18,
    depthWrite: false,
    sizeAttenuation: true,
  }),
);
trailPoints.frustumCulled = false;
trailPoints.renderOrder = 1;
scene.add(trailPoints);

interface TrailVisual {
  x: number;
  y: number;
  z: number;
  age: number;
}
const visualTrail: TrailVisual[] = [];
let syncedTrailCount = 0;

function updateContrail(dt: number): void {
  const source = rocketApi.trail;
  if (source.length < syncedTrailCount) {
    visualTrail.length = 0;
    syncedTrailCount = 0;
  }
  while (syncedTrailCount < source.length) {
    const p = source[syncedTrailCount];
    visualTrail.push({ x: p.x, y: p.y, z: p.z, age: 0 });
    syncedTrailCount++;
  }
  if (visualTrail.length > MAX_TRAIL) {
    visualTrail.splice(0, visualTrail.length - MAX_TRAIL);
  }
  for (let i = 0; i < visualTrail.length; i++) {
    const p = visualTrail[i];
    p.age += dt;
    const drift = p.age * 0.7;
    trailPositions[i * 3] = p.x + drift * 0.8;
    trailPositions[i * 3 + 1] = p.y;
    trailPositions[i * 3 + 2] = p.z + drift * 0.25;
  }
  trailPosAttr.needsUpdate = true;
  trailGeo.setDrawRange(0, visualTrail.length);
  trailLine.visible = visualTrail.length > 1;
  trailPoints.visible = visualTrail.length > 1;
}

const skyGeo = new THREE.SphereGeometry(500_000, 32, 16);
const skyMat = new THREE.ShaderMaterial({
  uniforms: {
    uSunDir: { value: sunDir.clone() },
    uAltitude: { value: 0 },
    uZenith: { value: new THREE.Color(0x2a6fb0) },
    uHorizon: { value: new THREE.Color(0xcfe0ea) },
    uGround: { value: new THREE.Color(0x2a2a2a) },
  },
  vertexShader: `
    varying vec3 vWorldPosition;
    void main() {
      vec4 wp = modelMatrix * vec4(position, 1.0);
      vWorldPosition = wp.xyz;
      gl_Position = projectionMatrix * viewMatrix * wp;
    }
  `,
  fragmentShader: `
    uniform vec3 uSunDir;
    uniform float uAltitude;
    uniform vec3 uZenith;
    uniform vec3 uHorizon;
    uniform vec3 uGround;
    varying vec3 vWorldPosition;
    void main() {
      vec3 dir = normalize(vWorldPosition - cameraPosition);
      float h = dir.y;
      vec3 sky = mix(uHorizon, uZenith, pow(clamp(h, 0.0, 1.0), 0.55));
      float sunDot = max(dot(dir, normalize(uSunDir)), 0.0);
      sky += vec3(1.0, 0.78, 0.46) * pow(sunDot, 128.0) * 1.2;
      sky += vec3(1.0, 0.9, 0.72) * pow(sunDot, 8.0) * 0.10;
      sky += vec3(1.0, 0.98, 0.9) * smoothstep(0.9996, 0.99996, sunDot) * 1.4;
      sky = mix(sky, uHorizon, exp(-abs(h) * 14.0) * 0.34);
      if (h < 0.0) {
        sky = mix(uHorizon * 0.78, uGround, smoothstep(0.0, 0.3, -h));
      }
      float space = smoothstep(60000.0, 100000.0, uAltitude);
      sky = mix(sky, vec3(0.0), space);
      gl_FragColor = vec4(sky, 1.0);
    }
  `,
  side: THREE.BackSide,
  depthWrite: false,
  depthTest: false,
});
const skyMesh = new THREE.Mesh(skyGeo, skyMat);
skyMesh.frustumCulled = false;
skyMesh.renderOrder = -2;
scene.add(skyMesh);

const starCount = 2600;
const starPositions = new Float32Array(starCount * 3);
const starColors = new Float32Array(starCount * 3);
for (let i = 0; i < starCount; i++) {
  const u = Math.random() * 2 - 1;
  const theta = Math.random() * Math.PI * 2;
  const s = Math.sqrt(1 - u * u);
  const r = 400_000;
  starPositions[i * 3] = r * s * Math.cos(theta);
  starPositions[i * 3 + 1] = r * u;
  starPositions[i * 3 + 2] = r * s * Math.sin(theta);
  const warm = Math.random();
  starColors[i * 3] = 0.8 + warm * 0.2;
  starColors[i * 3 + 1] = 0.82 + warm * 0.18;
  starColors[i * 3 + 2] = 1.0;
}
const starGeo = new THREE.BufferGeometry();
starGeo.setAttribute('position', new THREE.BufferAttribute(starPositions, 3));
starGeo.setAttribute('color', new THREE.BufferAttribute(starColors, 3));
const starMat = new THREE.PointsMaterial({
  size: 1.55,
  sizeAttenuation: false,
  vertexColors: true,
  transparent: true,
  opacity: 0,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
});
const stars = new THREE.Points(starGeo, starMat);
stars.frustumCulled = false;
stars.renderOrder = -1;
scene.add(stars);

const earthGeo = new THREE.SphereGeometry(EARTH_R, 128, 64);
const earthMat = new THREE.ShaderMaterial({
  uniforms: {
    uSunDir: { value: sunDir.clone() },
  },
  vertexShader: `
    varying vec3 vWorldPos;
    varying vec3 vNormal;
    void main() {
      vec4 wp = modelMatrix * vec4(position, 1.0);
      vWorldPos = wp.xyz;
      vNormal = normalize(mat3(modelMatrix) * normal);
      gl_Position = projectionMatrix * viewMatrix * wp;
    }
  `,
  fragmentShader: `
    uniform vec3 uSunDir;
    varying vec3 vWorldPos;
    varying vec3 vNormal;
    void main() {
      vec3 n = normalize(vNormal);
      float dist = length(vWorldPos.xz);
      float land = smoothstep(-35000.0, -12000.0, vWorldPos.z);
      land *= 1.0 - smoothstep(180000.0, 320000.0, dist);
      float n1 = sin(vWorldPos.x * 0.00021) * sin(vWorldPos.z * 0.00017);
      land = clamp(land + n1 * 0.18, 0.0, 1.0);
      vec3 ocean = vec3(0.015, 0.09, 0.16);
      vec3 landCol = mix(vec3(0.08, 0.13, 0.05), vec3(0.22, 0.19, 0.10), n1 * 0.5 + 0.5);
      vec3 col = mix(ocean, landCol, land);
      float diff = max(dot(n, normalize(uSunDir)), 0.0);
      col *= 0.18 + 0.95 * diff;
      gl_FragColor = vec4(col, 1.0);
    }
  `,
  side: THREE.FrontSide,
});
const earth = new THREE.Mesh(earthGeo, earthMat);
earth.position.set(0, -EARTH_R - 2, 0);
earth.frustumCulled = false;
scene.add(earth);

const overlay = document.createElement('div');
overlay.style.cssText = `
  position: fixed;
  left: 12px;
  top: 12px;
  z-index: 10;
  padding: 10px 12px;
  border-radius: 8px;
  background: rgba(0,0,0,0.58);
  color: #fff;
  font: 12px/1.35 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  letter-spacing: 0.02em;
  user-select: none;
  pointer-events: auto;
  box-shadow: 0 4px 18px rgba(0,0,0,0.35);
  backdrop-filter: blur(4px);
`;
overlay.innerHTML = `
  <div style="font-size:13px;font-weight:700;margin-bottom:4px;letter-spacing:0.08em;">FALCON 9 · LAUNCH</div>
  <div id="mission">T+ 00:00.0</div>
  <div id="data">ALT 0.00 km · VEL 0 m/s</div>
  <div id="speed">SPEED x1</div>
  <div style="margin-top:7px;display:flex;gap:5px;">
    <button data-speed="1" style="cursor:pointer;border:0;border-radius:4px;padding:4px 8px;background:#222;color:#fff;font:inherit;">x1</button>
    <button data-speed="10" style="cursor:pointer;border:0;border-radius:4px;padding:4px 8px;background:#222;color:#fff;font:inherit;">x10</button>
    <button data-speed="30" style="cursor:pointer;border:0;border-radius:4px;padding:4px 8px;background:#222;color:#fff;font:inherit;">x30</button>
  </div>
  <div style="font-size:10px;opacity:0.7;margin-top:5px;">keys 1 / 2 / 3</div>
`;
document.body.appendChild(overlay);

const missionEl = overlay.querySelector('#mission') as HTMLElement;
const dataEl = overlay.querySelector('#data') as HTMLElement;
const speedEl = overlay.querySelector('#speed') as HTMLElement;
speedButtons = Array.from(overlay.querySelectorAll('button'));

function updateSpeedButtons(): void {
  for (const b of speedButtons) {
    const v = Number(b.dataset.speed ?? '1');
    const active = manualSpeed === v;
    b.style.background = active ? '#ffcc66' : '#222';
    b.style.color = active ? '#111' : '#fff';
  }
}

function setManualSpeed(v: number): void {
  manualSpeed = v;
  updateSpeedButtons();
}

for (const b of speedButtons) {
  b.addEventListener('click', () => {
    setManualSpeed(Number(b.dataset.speed ?? '1'));
  });
}

window.addEventListener('keydown', (e) => {
  if (e.key === '1') setManualSpeed(1);
  else if (e.key === '2') setManualSpeed(10);
  else if (e.key === '3') setManualSpeed(30);
});

updateSpeedButtons();

function updateOverlay(st: ReturnType<typeof state>): void {
  const t = st.t;
  const mm = Math.floor(t / 60).toString().padStart(2, '0');
  const ss = (t % 60).toFixed(1).padStart(4, '0');
  missionEl.textContent = `T+ ${mm}:${ss}`;
  dataEl.textContent = `ALT ${(st.alt / 1000).toFixed(2)} km · VEL ${st.vel.toFixed(0)} m/s`;
  speedEl.textContent = `SPEED x${st.speed}`;
}

function updateRocketVisuals(st: ReturnType<typeof state>, throttle: number): void {
  rocket.position.set(downrange, alt, 0);
  rocket.rotation.z = -st.pitch;

  const flicker =
    0.86 +
    0.1 * Math.sin(simTime * 47.0) +
    0.04 * Math.sin(simTime * 91.0 + 1.7);
  const length = 14 + Math.min(90, st.alt * 0.0008);
  const width = 1 + Math.min(3.5, st.alt / 25_000);

  plumeCones.visible = throttle > 0.01;
  plumeCones.scale.set(width, length, width);
  plumeCoreMat.uniforms.uTime.value = simTime;
  plumeCoreMat.uniforms.uIntensity.value = throttle * (1.05 + flicker * 0.35);
  plumeOuterMat.uniforms.uTime.value = simTime;
  plumeOuterMat.uniforms.uIntensity.value = throttle * (0.42 + flicker * 0.22);

  glow.visible = throttle > 0.01;
  glow.position.y = -2;
  const gs = (10 + width * 5) * (0.9 + flicker * 0.18);
  glow.scale.set(gs, gs, 1);
  glowMat.opacity = throttle * (0.78 + flicker * 0.22);

  for (let i = 0; i < diamondSprites.length; i++) {
    const s = diamondSprites[i];
    s.visible = throttle > 0.01;
    s.position.y = -length * (0.18 + i * 0.13);
    const sc = (2.8 - i * 0.25) * (0.8 + flicker * 0.2);
    s.scale.set(sc, sc, 1);
  }
  diamondMat.opacity = throttle * (0.72 + flicker * 0.24);

  plumeLight.intensity = throttle * (18_000 + 8_000 * flicker);
  plumeLight.position.y = -2;
}

function updateEnvironment(st: ReturnType<typeof state>): void {
  const high = smoothstep(20_000, 100_000, st.alt);
  const paleFog = new THREE.Color(0xc8d8e4);
  const spaceFog = new THREE.Color(0x05070d);
  fog.color.copy(paleFog).lerp(spaceFog, high);
  fog.near = 300 + high * 100_000;
  fog.far = 20_000 + high * 2_000_000;
  hemi.intensity = 0.62 * (1 - high * 0.86);
  localWorld.visible = st.alt < 80_000;

  skyMesh.position.copy(camera.position);
  skyMat.uniforms.uAltitude.value = st.alt;

  stars.position.copy(camera.position);
  const starOpacity = smoothstep(70_000, 100_000, st.alt);
  starMat.opacity = starOpacity;
  stars.visible = starOpacity > 0.001;
}

function updateCamera(dt: number, st: ReturnType<typeof state>): void {
  const center = new THREE.Vector3(
    downrange + Math.sin(st.pitch) * 35,
    st.alt + Math.cos(st.pitch) * 35,
    0,
  );
  const follow = smoothstep(80, 350, st.alt);
  const padPos = new THREE.Vector3(55, 6, 95);
  const chaseOffset = new THREE.Vector3(45, 12, 65);
  const chasePos = center.clone().add(chaseOffset);
  const desired = padPos.clone().lerp(chasePos, follow);
  desired.y = Math.max(2, desired.y);

  const padLook = new THREE.Vector3(0, 35, 0);
  const chaseLook = center.clone().add(new THREE.Vector3(0, 4, 0));
  const desiredTarget = padLook.clone().lerp(chaseLook, follow);

  const rate = 18 + st.speed * 10;
  const k = 1 - Math.exp(-dt * rate);
  camera.position.lerp(desired, k);
  camTarget.lerp(desiredTarget, k);

  if (follow > 0.45) {
    const toCam = camera.position.clone().sub(center);
    const maxDist = 105;
    if (toCam.length() > maxDist) {
      camera.position.copy(center).add(toCam.setLength(maxDist));
    }
  }
  camera.lookAt(camTarget);
}

const composer = new EffectComposer(renderer);
composer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
composer.setSize(window.innerWidth, window.innerHeight);
composer.addPass(new RenderPass(scene, camera));
const bloomPass = new UnrealBloomPass(
  new THREE.Vector2(window.innerWidth, window.innerHeight),
  0.9,
  0.55,
  0.82,
);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());

function onResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(w, h);
  composer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  composer.setSize(w, h);
}
window.addEventListener('resize', onResize);

const clock = new THREE.Clock();
let firstFrame = true;

renderer.setAnimationLoop(() => {
  const delta = Math.min(clock.getDelta(), 1 / 30);
  const speed = getPlaybackSpeed();
  const simDelta = rocketApi.paused ? 0 : delta * speed;

  if (!rocketApi.paused) {
    step(simDelta);
  }

  const st = state();
  const throttle = currentThrottle();

  updateRocketVisuals(st, throttle);
  updateSmoke(simDelta, throttle, st.alt);
  updateContrail(delta);
  updateEnvironment(st);
  updateCamera(delta, st);
  updateOverlay(st);

  composer.render();

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});
```