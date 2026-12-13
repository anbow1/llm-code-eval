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
const MAX_TRAIL = 20_000;

let simTime = 0;
let altitude = 0;
let verticalVel = 0;
let horizontalVel = 0;
let horizontalPos = 0;
let currentPitch = 0;
let netAccel = (1.3 * M0 * G0) / M0 - G0;
let viewerSpeed: number | null = null;
let resetVisualsFlag = false;

const trail: { x: number; y: number; z: number }[] = [];
const speedButtons: HTMLButtonElement[] = [];
let dataEl: HTMLDivElement;

function clamp(v: number, a: number, b: number): number {
  return Math.max(a, Math.min(b, v));
}

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = clamp((x - edge0) / (edge1 - edge0), 0, 1);
  return t * t * (3 - 2 * t);
}

function getSpeed(): number {
  return viewerSpeed !== null ? viewerSpeed : simTime < 10 ? 1 : 10;
}

function computePitch(t: number): number {
  if (t <= 10) return 0;
  const u = clamp((t - 10) / 140, 0, 1);
  return 0.5 * (u * u * (3 - 2 * u));
}

function updateSpeedButtons(): void {
  for (const b of speedButtons) {
    b.classList.toggle('active', Number(b.dataset.speed) === viewerSpeed);
  }
}

function setViewerSpeed(v: number): void {
  viewerSpeed = v;
  updateSpeedButtons();
}

function resetPhysics(): void {
  simTime = 0;
  altitude = 0;
  verticalVel = 0;
  horizontalVel = 0;
  horizontalPos = 0;
  currentPitch = 0;
  netAccel = (1.3 * M0 * G0) / M0 - G0;
  viewerSpeed = null;
  trail.length = 0;
  resetVisualsFlag = true;
  updateSpeedButtons();
}

function stepPhysics(dt: number): void {
  if (dt > 0) {
    let remaining = dt;
    while (remaining > 1e-9) {
      const h = Math.min(0.02, remaining);
      currentPitch = computePitch(simTime);

      const m = simTime < BURN_TIME ? M0 + (DRY_MASS - M0) * (simTime / BURN_TIME) : DRY_MASS;
      let thrust = 0;
      if (simTime < BURN_TIME) {
        thrust = Math.min(1.3 * M0 * G0, 3 * m * G0);
      }

      const g = G0 * Math.pow(EARTH_R / (EARTH_R + altitude), 2);
      const ax = (thrust / m) * Math.sin(currentPitch);
      const ay = (thrust / m) * Math.cos(currentPitch) - g;

      horizontalVel += ax * h;
      verticalVel += ay * h;
      horizontalPos += horizontalVel * h;
      altitude += verticalVel * h;

      if (altitude < 0) {
        altitude = 0;
        if (verticalVel < 0) verticalVel = 0;
      }

      simTime += h;
      netAccel = ay;
      remaining -= h;
    }
  }

  trail.push({ x: horizontalPos, y: 2 + altitude, z: 0 });
  if (trail.length > MAX_TRAIL) {
    trail.splice(0, trail.length - MAX_TRAIL);
  }
}

const rocketApi = {
  reset: resetPhysics,
  step: stepPhysics,
  state: () => ({
    t: simTime,
    alt: altitude,
    vel: verticalVel,
    acc: netAccel,
    pitch: currentPitch,
    speed: getSpeed(),
  }),
  trail,
  paused: false,
};

(window as any).__rocket = rocketApi;

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance',
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.setClearColor(0x87b8e0, 1);
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#000';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const fog = new THREE.FogExp2(0xc8d8e8, 0.00006);
scene.fog = fog;

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.5, 100_000_000);
camera.position.set(70, 8, 110);
const cameraTarget = new THREE.Vector3(0, 30, 0);

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloomPass = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.9, 0.5, 0.85);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());

const hemi = new THREE.HemisphereLight(0xbfd8ff, 0x4a5a3a, 0.8);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff2e0, 3.2);
sun.position.set(800, 1200, 600);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -260;
sun.shadow.camera.right = 260;
sun.shadow.camera.top = 260;
sun.shadow.camera.bottom = -260;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 4000;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.02;
sun.target.position.set(0, 0, 0);
scene.add(sun);
scene.add(sun.target);

function makeCanvasTexture(
  w: number,
  h: number,
  draw: (ctx: CanvasRenderingContext2D, width: number, height: number) => void,
): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d')!;
  draw(ctx, w, h);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

const concreteTex = makeCanvasTexture(512, 512, (ctx, w, h) => {
  ctx.fillStyle = '#8b8b86';
  ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 18000; i++) {
    const v = 90 + Math.random() * 90;
    ctx.fillStyle = `rgba(${v},${v},${v},${Math.random() * 0.25})`;
    ctx.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 3, 1 + Math.random() * 3);
  }
  ctx.strokeStyle = 'rgba(40,40,40,0.25)';
  ctx.lineWidth = 2;
  for (let i = 0; i < 8; i++) {
    ctx.beginPath();
    let x = Math.random() * w;
    let y = Math.random() * h;
    ctx.moveTo(x, y);
    for (let j = 0; j < 5; j++) {
      x += (Math.random() - 0.5) * 80;
      y += (Math.random() - 0.5) * 80;
      ctx.lineTo(x, y);
    }
    ctx.stroke();
  }
  ctx.strokeStyle = 'rgba(30,30,30,0.32)';
  ctx.lineWidth = 3;
  ctx.strokeRect(0, 0, w, h);
});
concreteTex.wrapS = concreteTex.wrapT = THREE.RepeatWrapping;
concreteTex.repeat.set(8, 8);

const groundTex = makeCanvasTexture(512, 512, (ctx, w, h) => {
  ctx.fillStyle = '#59683d';
  ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 22000; i++) {
    const r = 45 + Math.random() * 70;
    const g = 55 + Math.random() * 80;
    const b = 30 + Math.random() * 45;
    ctx.fillStyle = `rgba(${r},${g},${b},${0.12 + Math.random() * 0.25})`;
    const s = 1 + Math.random() * 5;
    ctx.fillRect(Math.random() * w, Math.random() * h, s, s);
  }
  for (let i = 0; i < 45; i++) {
    ctx.fillStyle = `rgba(${70 + Math.random() * 40},${65 + Math.random() * 35},${40 + Math.random() * 25},0.18)`;
    ctx.beginPath();
    ctx.arc(Math.random() * w, Math.random() * h, 8 + Math.random() * 35, 0, Math.PI * 2);
    ctx.fill();
  }
});
groundTex.wrapS = groundTex.wrapT = THREE.RepeatWrapping;
groundTex.repeat.set(60, 60);

const earthTex = makeCanvasTexture(1024, 512, (ctx, w, h) => {
  ctx.fillStyle = '#1b4f72';
  ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 90; i++) {
    const x = Math.random() * w;
    const y = h * 0.12 + Math.random() * h * 0.76;
    const rx = 18 + Math.random() * 90;
    const ry = 10 + Math.random() * 50;
    const green = Math.random() > 0.35;
    ctx.fillStyle = green
      ? `rgba(${45 + Math.random() * 45},${75 + Math.random() * 55},${35 + Math.random() * 35},0.85)`
      : `rgba(${95 + Math.random() * 45},${75 + Math.random() * 35},${45 + Math.random() * 25},0.8)`;
    ctx.beginPath();
    ctx.ellipse(x, y, rx, ry, Math.random() * Math.PI, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.fillStyle = 'rgba(235,245,250,0.9)';
  ctx.fillRect(0, 0, w, h * 0.055);
  ctx.fillRect(0, h * 0.945, w, h * 0.055);
});
earthTex.wrapS = THREE.RepeatWrapping;

const markingTex = makeCanvasTexture(512, 256, (ctx, w, h) => {
  ctx.clearRect(0, 0, w, h);
  const fx = 18;
  const fy = 28;
  const fw = 150;
  const fh = 84;
  ctx.fillStyle = '#f7f7f7';
  ctx.fillRect(fx, fy, fw, fh);
  for (let i = 0; i < 13; i += 2) {
    ctx.fillStyle = '#b22234';
    ctx.fillRect(fx, fy + (i * fh) / 13, fw, fh / 13);
  }
  ctx.fillStyle = '#3c3b6e';
  ctx.fillRect(fx, fy, fw * 0.42, fh * 0.54);
  ctx.fillStyle = '#ffffff';
  for (let r = 0; r < 5; r++) {
    for (let c = 0; c < 6; c++) {
      const sx = fx + 6 + (c * (fw * 0.42 - 12)) / 6;
      const sy = fy + 5 + (r * (fh * 0.54 - 10)) / 5;
      ctx.beginPath();
      ctx.arc(sx, sy, 1.2, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  ctx.fillStyle = '#1a1a1a';
  ctx.font = 'bold 50px Arial';
  ctx.fillText('FALCON 9', 190, 105);
  ctx.font = 'bold 28px Arial';
  ctx.fillText('SPACEX', 192, 145);
});

const smokeTex = makeCanvasTexture(128, 128, (ctx, w, h) => {
  const g = ctx.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(0.35, 'rgba(255,255,255,0.75)');
  g.addColorStop(0.7, 'rgba(255,255,255,0.25)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, w, h);
});

const contrailTex = makeCanvasTexture(128, 128, (ctx, w, h) => {
  const g = ctx.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
  g.addColorStop(0, 'rgba(255,255,255,0.95)');
  g.addColorStop(0.45, 'rgba(255,255,255,0.45)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, w, h);
});

const groundMat = new THREE.MeshStandardMaterial({ map: groundTex, roughness: 1, metalness: 0 });
const ground = new THREE.Mesh(new THREE.PlaneGeometry(8000, 8000), groundMat);
ground.rotation.x = -Math.PI / 2;
ground.position.set(0, 0.02, 1000);
ground.receiveShadow = true;
scene.add(ground);

const oceanMat = new THREE.MeshStandardMaterial({ color: 0x1d5f8a, roughness: 0.28, metalness: 0.15 });
const ocean = new THREE.Mesh(new THREE.PlaneGeometry(30000, 30000), oceanMat);
ocean.rotation.x = -Math.PI / 2;
ocean.position.set(0, 0.06, -15060);
scene.add(ocean);

const beach = new THREE.Mesh(
  new THREE.PlaneGeometry(8000, 60),
  new THREE.MeshStandardMaterial({ color: 0xc2b280, roughness: 1 }),
);
beach.rotation.x = -Math.PI / 2;
beach.position.set(0, 0.075, -30);
scene.add(beach);

const roadMat = new THREE.MeshStandardMaterial({ color: 0x2b2b2b, roughness: 0.9 });
function addRoad(x: number, z: number, w: number, d: number, rot = 0): void {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.12, d), roadMat);
  m.position.set(x, 0.11, z);
  m.rotation.y = rot;
  m.receiveShadow = true;
  scene.add(m);
}
addRoad(90, 100, 10, 400);
addRoad(-90, 100, 10, 400);
addRoad(0, 180, 300, 10);

const buildingMats = [
  new THREE.MeshStandardMaterial({ color: 0xb8b2a4, roughness: 0.85 }),
  new THREE.MeshStandardMaterial({ color: 0x8f9a9a, roughness: 0.8 }),
  new THREE.MeshStandardMaterial({ color: 0xc4b49a, roughness: 0.9 }),
];
for (let i = 0; i < 20; i++) {
  const x = (Math.random() - 0.5) * 650;
  const z = 100 + Math.random() * 520;
  if (Math.abs(x) < 130 && z < 260) continue;
  const w = 10 + Math.random() * 26;
  const d = 10 + Math.random() * 26;
  const h = 4 + Math.random() * 11;
  const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), buildingMats[i % buildingMats.length]);
  b.position.set(x, h / 2, z);
  b.castShadow = true;
  b.receiveShadow = true;
  scene.add(b);
}

const bushGeo = new THREE.IcosahedronGeometry(1, 0);
const bushMat = new THREE.MeshStandardMaterial({ color: 0x3f5a2a, roughness: 1, flatShading: true });
const bushCount = 700;
const bushes = new THREE.InstancedMesh(bushGeo, bushMat, bushCount);
bushes.castShadow = true;
bushes.receiveShadow = true;
const dummy = new THREE.Object3D();
let bushIndex = 0;
let bushAttempts = 0;
while (bushIndex < bushCount && bushAttempts < bushCount * 12) {
  bushAttempts++;
  const x = (Math.random() - 0.5) * 3000;
  const z = (Math.random() - 0.5) * 3000 + 1000;
  if (z < 20) continue;
  if (Math.abs(x) < 140 && Math.abs(z) < 140) continue;
  const s = 0.8 + Math.random() * 2.5;
  dummy.position.set(x, s * 0.4, z);
  dummy.scale.set(s, s * 0.6, s);
  dummy.rotation.y = Math.random() * Math.PI;
  dummy.updateMatrix();
  bushes.setMatrixAt(bushIndex++, dummy.matrix);
}
bushes.count = bushIndex;
bushes.instanceMatrix.needsUpdate = true;
scene.add(bushes);

const padMat = new THREE.MeshStandardMaterial({ map: concreteTex, roughness: 0.95, metalness: 0 });
const pad = new THREE.Mesh(new THREE.BoxGeometry(220, 2, 220), padMat);
pad.position.y = 1;
pad.castShadow = true;
pad.receiveShadow = true;
scene.add(pad);

const trenchMat = new THREE.MeshStandardMaterial({ color: 0x151515, roughness: 1 });
const trench = new THREE.Mesh(new THREE.BoxGeometry(14, 0.3, 90), trenchMat);
trench.position.set(0, 2.05, 0);
scene.add(trench);

const wallMat = new THREE.MeshStandardMaterial({ map: concreteTex, roughness: 0.9 });
for (const sx of [-1, 1]) {
  const wall = new THREE.Mesh(new THREE.BoxGeometry(3, 3, 90), wallMat);
  wall.position.set(sx * 8.5, 3.5, 0);
  wall.castShadow = true;
  wall.receiveShadow = true;
  scene.add(wall);
}

const metalMat = new THREE.MeshStandardMaterial({ color: 0x5a5a5a, roughness: 0.45, metalness: 0.7 });

function addCylinderBetween(
  parent: THREE.Object3D,
  a: THREE.Vector3,
  b: THREE.Vector3,
  radius: number,
  mat: THREE.Material,
): void {
  const dir = new THREE.Vector3().subVectors(b, a);
  const len = dir.length();
  if (len < 1e-6) return;
  const mesh = new THREE.Mesh(new THREE.CylinderGeometry(radius, radius, len, 6), mat);
  mesh.position.copy(a).add(b).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.multiplyScalar(1 / len));
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
}

function buildTower(x: number, z: number, height: number, baseHalf: number): void {
  const g = new THREE.Group();
  g.position.set(x, 2, z);
  scene.add(g);

  const corners = [
    new THREE.Vector3(-baseHalf, 0, -baseHalf),
    new THREE.Vector3(baseHalf, 0, -baseHalf),
    new THREE.Vector3(baseHalf, 0, baseHalf),
    new THREE.Vector3(-baseHalf, 0, baseHalf),
  ];
  const levels = Math.floor(height / 8);

  for (let l = 0; l < levels; l++) {
    const y0 = l * 8;
    const y1 = (l + 1) * 8;
    for (const c of corners) {
      addCylinderBetween(g, new THREE.Vector3(c.x, y0, c.z), new THREE.Vector3(c.x, y1, c.z), 0.18, metalMat);
    }
  }

  for (let l = 0; l < levels; l++) {
    const y0 = l * 8 + 0.6;
    const y1 = (l + 1) * 8 - 0.6;
    for (let i = 0; i < 4; i++) {
      const a = corners[i];
      const b = corners[(i + 1) % 4];
      addCylinderBetween(g, new THREE.Vector3(a.x, y0, a.z), new THREE.Vector3(b.x, y1, b.z), 0.1, metalMat);
      addCylinderBetween(g, new THREE.Vector3(b.x, y0, b.z), new THREE.Vector3(a.x, y1, a.z), 0.1, metalMat);
    }
  }

  for (let y = 16; y < height; y += 16) {
    const plat = new THREE.Mesh(new THREE.BoxGeometry(baseHalf * 2 + 2, 0.4, baseHalf * 2 + 2), metalMat);
    plat.position.y = y;
    plat.castShadow = true;
    plat.receiveShadow = true;
    g.add(plat);
  }
}

buildTower(-16, 0, 85, 3.5);
addCylinderBetween(scene, new THREE.Vector3(-16, 52, 0), new THREE.Vector3(-2, 52, 0), 0.5, metalMat);

function buildMast(x: number, z: number, height: number, baseRadius: number): void {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  scene.add(g);
  const levels = Math.ceil(height / 10);

  for (let l = 0; l < levels; l++) {
    const y0 = l * 10;
    const y1 = Math.min(height, (l + 1) * 10);
    const r0 = baseRadius * (1 - (0.75 * l) / levels);
    const r1 = baseRadius * (1 - (0.75 * (l + 1)) / levels);

    for (let i = 0; i < 3; i++) {
      const a = (i * Math.PI * 2) / 3;
      const p0 = new THREE.Vector3(Math.cos(a) * r0, y0, Math.sin(a) * r0);
      const p1 = new THREE.Vector3(Math.cos(a) * r1, y1, Math.sin(a) * r1);
      addCylinderBetween(g, p0, p1, 0.12, metalMat);
    }

    const r = baseRadius * (1 - (0.75 * (l + 1)) / levels);
    for (let i = 0; i < 3; i++) {
      const a = (i * Math.PI * 2) / 3;
      const b = ((i + 1) * Math.PI * 2) / 3;
      addCylinderBetween(
        g,
        new THREE.Vector3(Math.cos(a) * r, y1, Math.sin(a) * r),
        new THREE.Vector3(Math.cos(b) * r, y1, Math.sin(b) * r),
        0.08,
        metalMat,
      );
    }
  }

  const top = new THREE.Mesh(
    new THREE.SphereGeometry(0.4, 8, 8),
    new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0x222222 }),
  );
  top.position.y = height;
  g.add(top);
}

buildMast(-100, -100, 130, 2.2);
buildMast(100, -100, 130, 2.2);
buildMast(0, 140, 130, 2.2);

const whiteMat = new THREE.MeshStandardMaterial({ color: 0xf4f4f4, roughness: 0.42, metalness: 0.05 });
const darkMat = new THREE.MeshStandardMaterial({ color: 0x202020, roughness: 0.6, metalness: 0.35 });
const nozzleMat = new THREE.MeshStandardMaterial({
  color: 0x333333,
  roughness: 0.3,
  metalness: 0.9,
  side: THREE.DoubleSide,
});

const rocket = new THREE.Group();
scene.add(rocket);

function addRocketMesh(geo: THREE.BufferGeometry, mat: THREE.Material, y: number): THREE.Mesh {
  const m = new THREE.Mesh(geo, mat);
  m.position.y = y;
  m.castShadow = true;
  m.receiveShadow = true;
  rocket.add(m);
  return m;
}

addRocketMesh(new THREE.CylinderGeometry(1.85, 1.85, 50, 32), whiteMat, 31.1);
addRocketMesh(new THREE.CylinderGeometry(1.86, 1.86, 4, 32), darkMat, 58.1);
addRocketMesh(new THREE.CylinderGeometry(1.85, 1.85, 5, 32), whiteMat, 62.6);
addRocketMesh(new THREE.CylinderGeometry(1.85, 1.85, 2.5, 32), whiteMat, 66.35);
addRocketMesh(new THREE.ConeGeometry(1.85, 2.4, 32), whiteMat, 68.8);
addRocketMesh(new THREE.CylinderGeometry(1.65, 1.65, 4.5, 32), darkMat, 3.85);
addRocketMesh(new THREE.CylinderGeometry(1.86, 1.86, 0.6, 32), darkMat, 30);

const nozzleGeo = new THREE.CylinderGeometry(0.12, 0.32, 1.6, 12, 1, true);
for (let i = 0; i < 9; i++) {
  let x = 0;
  let z = 0;
  if (i > 0) {
    const a = ((i - 1) * Math.PI * 2) / 8;
    x = Math.cos(a) * 1.0;
    z = Math.sin(a) * 1.0;
  }
  const n = new THREE.Mesh(nozzleGeo, nozzleMat);
  n.position.set(x, 0.8, z);
  n.castShadow = true;
  rocket.add(n);
}

const markMat = new THREE.MeshStandardMaterial({
  map: markingTex,
  transparent: true,
  roughness: 0.5,
  metalness: 0,
  depthWrite: false,
  polygonOffset: true,
  polygonOffsetFactor: -2,
});
const mark1 = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 1.6), markMat);
mark1.position.set(0, 45, 1.86);
rocket.add(mark1);
const mark2 = mark1.clone();
mark2.position.z = -1.86;
mark2.rotation.y = Math.PI;
rocket.add(mark2);

const plumeUniforms = {
  uTime: { value: 0 },
  uIntensity: { value: 1 },
};

const plume = new THREE.Group();
rocket.add(plume);
plume.visible = false;

const plumeGeo = new THREE.CylinderGeometry(0.9, 2.8, 1, 16, 1, true);
plumeGeo.translate(0, -0.5, 0);
const plumeMat = new THREE.ShaderMaterial({
  uniforms: plumeUniforms,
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
      float y = vUv.y;
      float flick = 0.85 + 0.15 * sin(uTime * 37.0 + y * 20.0) + 0.08 * sin(uTime * 61.0 - y * 13.0);
      vec3 hot = vec3(1.0, 0.95, 0.75);
      vec3 mid = vec3(1.0, 0.55, 0.12);
      vec3 col = mix(mid, hot, smoothstep(0.1, 0.9, y));
      float alpha = smoothstep(0.0, 0.12, y) * (0.55 + 0.45 * y) * flick * uIntensity;
      gl_FragColor = vec4(col * 2.2, alpha);
    }
  `,
  transparent: true,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
  side: THREE.DoubleSide,
  toneMapped: false,
});
const plumeMesh = new THREE.Mesh(plumeGeo, plumeMat);
plume.add(plumeMesh);

const coreGeo = new THREE.CylinderGeometry(0.35, 1.1, 1, 12, 1, true);
coreGeo.translate(0, -0.5, 0);
const coreMat = new THREE.MeshBasicMaterial({
  color: 0xfff4c4,
  transparent: true,
  opacity: 0.9,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  toneMapped: false,
  side: THREE.DoubleSide,
});
const coreMesh = new THREE.Mesh(coreGeo, coreMat);
plume.add(coreMesh);

const diamondMat = new THREE.MeshBasicMaterial({
  color: 0xffffff,
  transparent: true,
  opacity: 0.8,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  toneMapped: false,
});
for (let i = 0; i < 5; i++) {
  const d = new THREE.Mesh(new THREE.OctahedronGeometry(0.28, 0), diamondMat);
  d.position.y = -0.12 - i * 0.16;
  d.scale.set(1, 0.5, 1);
  plume.add(d);
}

const plumeLight = new THREE.PointLight(0xffa040, 0, 600, 2);
plumeLight.position.set(0, -2, 0);
rocket.add(plumeLight);

const MAX_SMOKE = 700;
interface SmokeParticle {
  active: boolean;
  pos: THREE.Vector3;
  vel: THREE.Vector3;
  age: number;
  life: number;
  size: number;
  color: THREE.Color;
}

const smokeParticles: SmokeParticle[] = [];
for (let i = 0; i < MAX_SMOKE; i++) {
  smokeParticles.push({
    active: false,
    pos: new THREE.Vector3(),
    vel: new THREE.Vector3(),
    age: 0,
    life: 1,
    size: 1,
    color: new THREE.Color(1, 1, 1),
  });
}

const smokePositions = new Float32Array(MAX_SMOKE * 3);
const smokeSizes = new Float32Array(MAX_SMOKE);
const smokeAlphas = new Float32Array(MAX_SMOKE);
const smokeColors = new Float32Array(MAX_SMOKE * 3);

const smokeGeo = new THREE.BufferGeometry();
smokeGeo.setAttribute('position', new THREE.BufferAttribute(smokePositions, 3).setUsage(THREE.DynamicDrawUsage));
smokeGeo.setAttribute('size', new THREE.BufferAttribute(smokeSizes, 1).setUsage(THREE.DynamicDrawUsage));
smokeGeo.setAttribute('alpha', new THREE.BufferAttribute(smokeAlphas, 1).setUsage(THREE.DynamicDrawUsage));
smokeGeo.setAttribute('color', new THREE.BufferAttribute(smokeColors, 3).setUsage(THREE.DynamicDrawUsage));

const smokeMat = new THREE.ShaderMaterial({
  uniforms: {
    uTexture: { value: smokeTex },
  },
  vertexShader: `
    attribute float size;
    attribute float alpha;
    attribute vec3 color;
    varying float vAlpha;
    varying vec3 vColor;
    void main() {
      vAlpha = alpha;
      vColor = color;
      vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
      gl_PointSize = size * (500.0 / max(1.0, -mvPosition.z));
      gl_Position = projectionMatrix * mvPosition;
    }
  `,
  fragmentShader: `
    uniform sampler2D uTexture;
    varying float vAlpha;
    varying vec3 vColor;
    void main() {
      vec4 tex = texture2D(uTexture, gl_PointCoord);
      gl_FragColor = vec4(vColor, tex.a * vAlpha);
    }
  `,
  transparent: true,
  depthWrite: false,
  depthTest: true,
  blending: THREE.NormalBlending,
});

const smokePoints = new THREE.Points(smokeGeo, smokeMat);
smokePoints.frustumCulled = false;
scene.add(smokePoints);
let smokeAccumulator = 0;

function spawnSmoke(): void {
  const p = smokeParticles.find((q) => !q.active);
  if (!p) return;
  p.active = true;
  p.age = 0;
  p.life = 6 + Math.random() * 8;
  p.size = 8 + Math.random() * 18;
  const side = Math.random() < 0.5 ? -1 : 1;
  p.pos.set(side * (4 + Math.random() * 6), 2 + Math.random() * 3, (Math.random() - 0.5) * 24);
  p.vel.set(side * (8 + Math.random() * 22), 1 + Math.random() * 5, (Math.random() - 0.5) * 10);
  const v = 0.75 + Math.random() * 0.25;
  p.color.setRGB(v, v, v);
}

function clearSmoke(): void {
  smokeAccumulator = 0;
  for (const p of smokeParticles) p.active = false;
  smokeAlphas.fill(0);
  smokeSizes.fill(0);
  const a = smokeGeo.getAttribute('alpha') as THREE.BufferAttribute;
  const s = smokeGeo.getAttribute('size') as THREE.BufferAttribute;
  a.needsUpdate = true;
  s.needsUpdate = true;
}

function writeSmokeAttributes(): void {
  for (let i = 0; i < MAX_SMOKE; i++) {
    const p = smokeParticles[i];
    if (p.active) {
      smokePositions[i * 3] = p.pos.x;
      smokePositions[i * 3 + 1] = p.pos.y;
      smokePositions[i * 3 + 2] = p.pos.z;
      smokeSizes[i] = p.size * (0.6 + 1.4 * (p.age / p.life));
      smokeAlphas[i] = Math.sin((Math.PI * p.age) / p.life) * 0.55;
      smokeColors[i * 3] = p.color.r;
      smokeColors[i * 3 + 1] = p.color.g;
      smokeColors[i * 3 + 2] = p.color.b;
    } else {
      smokeAlphas[i] = 0;
      smokeSizes[i] = 0;
      smokePositions[i * 3] = 0;
      smokePositions[i * 3 + 1] = -1000;
      smokePositions[i * 3 + 2] = 0;
    }
  }
  (smokeGeo.getAttribute('position') as THREE.BufferAttribute).needsUpdate = true;
  (smokeGeo.getAttribute('size') as THREE.BufferAttribute).needsUpdate = true;
  (smokeGeo.getAttribute('alpha') as THREE.BufferAttribute).needsUpdate = true;
  (smokeGeo.getAttribute('color') as THREE.BufferAttribute).needsUpdate = true;
}

function updateSmoke(dtSim: number): void {
  if (dtSim > 0) {
    let rate = 0;
    if (simTime < 25 && altitude < 500) {
      rate = simTime < 5 ? 90 : 45;
    }
    smokeAccumulator += dtSim * rate;
    let guard = 0;
    while (smokeAccumulator >= 1 && guard < 200) {
      smokeAccumulator -= 1;
      spawnSmoke();
      guard++;
    }

    for (const p of smokeParticles) {
      if (!p.active) continue;
      p.age += dtSim;
      if (p.age >= p.life) {
        p.active = false;
        continue;
      }
      p.pos.addScaledVector(p.vel, dtSim);
      p.vel.y += 2.8 * dtSim;
      p.vel.x *= Math.max(0, 1 - 0.7 * dtSim);
      p.vel.z *= Math.max(0, 1 - 0.7 * dtSim);
    }
  }
  writeSmokeAttributes();
}

const trailGeo = new THREE.BufferGeometry();
const trailPositions = new Float32Array(MAX_TRAIL * 3);
trailGeo.setAttribute('position', new THREE.BufferAttribute(trailPositions, 3).setUsage(THREE.DynamicDrawUsage));
trailGeo.setDrawRange(0, 0);

const trailLine = new THREE.Line(
  trailGeo,
  new THREE.LineBasicMaterial({
    color: 0xffffff,
    transparent: true,
    opacity: 0.55,
    depthWrite: false,
    fog: false,
  }),
);
trailLine.frustumCulled = false;
scene.add(trailLine);

const trailPoints = new THREE.Points(
  trailGeo,
  new THREE.PointsMaterial({
    color: 0xffffff,
    size: 9,
    map: contrailTex,
    transparent: true,
    opacity: 0.35,
    depthWrite: false,
    sizeAttenuation: true,
    fog: false,
    alphaTest: 0.01,
  }),
);
trailPoints.frustumCulled = false;
scene.add(trailPoints);

function updateContrail(): void {
  const count = Math.min(trail.length, MAX_TRAIL);
  const attr = trailGeo.getAttribute('position') as THREE.BufferAttribute;
  const arr = attr.array as Float32Array;
  const start = trail.length - count;
  for (let i = 0; i < count; i++) {
    const p = trail[start + i];
    arr[i * 3] = p.x;
    arr[i * 3 + 1] = p.y;
    arr[i * 3 + 2] = p.z;
  }
  attr.needsUpdate = true;
  trailGeo.setDrawRange(0, count);
  trailLine.visible = count > 1;
  trailPoints.visible = count > 0;
}

const starCount = 2500;
const starPositions = new Float32Array(starCount * 3);
const starColors = new Float32Array(starCount * 3);
for (let i = 0; i < starCount; i++) {
  const theta = Math.random() * Math.PI * 2;
  const phi = Math.acos(2 * Math.random() - 1);
  const r = 4_000_000;
  starPositions[i * 3] = r * Math.sin(phi) * Math.cos(theta);
  starPositions[i * 3 + 1] = r * Math.cos(phi);
  starPositions[i * 3 + 2] = r * Math.sin(phi) * Math.sin(theta);
  const c = 0.75 + Math.random() * 0.25;
  starColors[i * 3] = c;
  starColors[i * 3 + 1] = c;
  starColors[i * 3 + 2] = Math.min(1, c + Math.random() * 0.2);
}
const starGeo = new THREE.BufferGeometry();
starGeo.setAttribute('position', new THREE.BufferAttribute(starPositions, 3));
starGeo.setAttribute('color', new THREE.BufferAttribute(starColors, 3));
const starMat = new THREE.PointsMaterial({
  size: 2.4,
  sizeAttenuation: false,
  transparent: true,
  opacity: 0,
  depthWrite: false,
  fog: false,
  vertexColors: true,
});
const stars = new THREE.Points(starGeo, starMat);
stars.frustumCulled = false;
stars.renderOrder = -1;
scene.add(stars);

const skyUniforms = {
  uAltitude: { value: 0 },
  uSunDirection: { value: new THREE.Vector3(800, 1200, 600).normalize() },
};
const skyMat = new THREE.ShaderMaterial({
  uniforms: skyUniforms,
  vertexShader: `
    varying vec3 vWorldPosition;
    void main() {
      vec4 worldPosition = modelMatrix * vec4(position, 1.0);
      vWorldPosition = worldPosition.xyz;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    uniform float uAltitude;
    uniform vec3 uSunDirection;
    varying vec3 vWorldPosition;
    void main() {
      vec3 dir = normalize(vWorldPosition - cameraPosition);
      float h = clamp(dir.y, -1.0, 1.0);
      float horizon = pow(1.0 - max(h, 0.0), 4.0);
      vec3 zenith = vec3(0.10, 0.32, 0.72);
      vec3 horizonCol = vec3(0.72, 0.82, 0.90);
      vec3 col = mix(zenith, horizonCol, horizon);
      float sun = max(dot(dir, normalize(uSunDirection)), 0.0);
      col += vec3(1.0, 0.85, 0.60) * pow(sun, 64.0) * 0.9;
      col += vec3(1.0, 0.90, 0.70) * pow(sun, 8.0) * 0.15;
      float space = smoothstep(50000.0, 100000.0, uAltitude);
      col = mix(col, vec3(0.0), space);
      if (h < 0.0) {
        col = mix(col, vec3(0.04, 0.10, 0.18), clamp(-h * 3.0, 0.0, 1.0));
      }
      gl_FragColor = vec4(col, 1.0);
    }
  `,
  side: THREE.BackSide,
  depthWrite: false,
  depthTest: false,
  fog: false,
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(5_000_000, 32, 16), skyMat);
sky.renderOrder = -2;
sky.frustumCulled = false;
scene.add(sky);

const earth = new THREE.Mesh(
  new THREE.SphereGeometry(EARTH_R, 64, 32),
  new THREE.MeshStandardMaterial({ map: earthTex, roughness: 1, metalness: 0 }),
);
earth.position.y = -EARTH_R;
scene.add(earth);

const overlay = document.createElement('div');
Object.assign(overlay.style, {
  position: 'fixed',
  top: '12px',
  left: '12px',
  padding: '10px 12px',
  color: '#ffffff',
  background: 'rgba(0,0,0,0.42)',
  fontFamily: 'monospace',
  fontSize: '13px',
  lineHeight: '1.45',
  borderRadius: '6px',
  pointerEvents: 'none',
  textShadow: '0 1px 2px rgba(0,0,0,0.8)',
  userSelect: 'none',
});
document.body.appendChild(overlay);

const titleEl = document.createElement('div');
titleEl.textContent = 'FALCON 9 — LAUNCH';
titleEl.style.fontWeight = 'bold';
titleEl.style.marginBottom = '4px';
overlay.appendChild(titleEl);

dataEl = document.createElement('div');
overlay.appendChild(dataEl);

const speedEl = document.createElement('div');
speedEl.style.display = 'flex';
speedEl.style.gap = '6px';
speedEl.style.marginTop = '7px';
speedEl.style.pointerEvents = 'auto';
overlay.appendChild(speedEl);

for (const v of [1, 10, 30]) {
  const b = document.createElement('button');
  b.textContent = `x${v}`;
  b.dataset.speed = String(v);
  Object.assign(b.style, {
    pointerEvents: 'auto',
    cursor: 'pointer',
    border: '1px solid rgba(255,255,255,0.45)',
    background: 'rgba(255,255,255,0.08)',
    color: '#ffffff',
    borderRadius: '4px',
    padding: '3px 8px',
    fontFamily: 'monospace',
    fontSize: '12px',
  });
  b.addEventListener('click', () => setViewerSpeed(v));
  speedButtons.push(b);
  speedEl.appendChild(b);
}
updateSpeedButtons();

window.addEventListener('keydown', (e) => {
  if (e.key === '1') setViewerSpeed(1);
  else if (e.key === '2') setViewerSpeed(10);
  else if (e.key === '3') setViewerSpeed(30);
});

function updateCamera(dtReal: number): void {
  const lowPos = new THREE.Vector3(70, 8, 110);
  const rocketBase = new THREE.Vector3(horizontalPos, 2 + altitude, 0);
  const rocketCenter = rocketBase.clone().add(new THREE.Vector3(0, 35, 0));
  const chaseOffset = new THREE.Vector3(50, 45, 60);
  const chasePos = rocketBase.clone().add(chaseOffset);
  const blend = smoothstep(70, 140, altitude);
  const desiredPos = lowPos.clone().lerp(chasePos, blend);
  const desiredTarget = rocketCenter;

  if (blend > 0.98) {
    camera.position.copy(desiredPos);
    cameraTarget.copy(desiredTarget);
  } else {
    camera.position.lerp(desiredPos, 1 - Math.exp(-dtReal * 3.5));
    cameraTarget.lerp(desiredTarget, 1 - Math.exp(-dtReal * 5.0));
  }
  camera.lookAt(cameraTarget);
}

function updateVisuals(dtReal: number, dtSim: number): void {
  if (resetVisualsFlag) {
    clearSmoke();
    camera.position.set(70, 8, 110);
    cameraTarget.set(0, 30, 0);
    resetVisualsFlag = false;
  }

  rocket.position.set(horizontalPos, 2 + altitude, 0);
  rocket.rotation.z = -currentPitch;

  const burning = simTime > 0.0001 && simTime < BURN_TIME;
  plume.visible = burning;
  if (burning) {
    const air = Math.exp(-altitude / 8000);
    const len = 18 + 95 * (1 - air);
    const wid = 2.4 + 7.5 * (1 - air);
    plume.scale.set(wid, len, wid);
    plumeUniforms.uTime.value = simTime;
    plumeUniforms.uIntensity.value = 1;
    plumeLight.intensity =
      5000 + 2200 * Math.sin(simTime * 37.0) + 1100 * Math.sin(simTime * 71.0);
  } else {
    plumeLight.intensity = 0;
  }

  updateSmoke(dtSim);
  updateContrail();
  updateCamera(dtReal);

  sky.position.copy(camera.position);
  stars.position.copy(camera.position);
  skyUniforms.uAltitude.value = altitude;
  starMat.opacity = smoothstep(70000, 100000, altitude);
  fog.density = 0.00006 * Math.exp(-altitude / 15000) + 0.000002;

  dataEl.textContent = `T+ ${simTime.toFixed(1)} s   ALT ${(altitude / 1000).toFixed(2)} km   VEL ${verticalVel.toFixed(
    0,
  )} m/s   SPEED x${getSpeed()}`;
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

function animate(): void {
  const rawDelta = clock.getDelta();
  const frameDt = Math.min(rawDelta, 1 / 30);
  const speed = getSpeed();

  if (!rocketApi.paused) {
    rocketApi.step(frameDt * speed);
  }

  const visualDt = rocketApi.paused ? 0 : frameDt * speed;
  updateVisuals(Math.min(rawDelta, 0.1), visualDt);
  composer.render();

  if (firstFrame) {
    (window as any).__ready = true;
    firstFrame = false;
  }
}

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

renderer.setAnimationLoop(animate);
```