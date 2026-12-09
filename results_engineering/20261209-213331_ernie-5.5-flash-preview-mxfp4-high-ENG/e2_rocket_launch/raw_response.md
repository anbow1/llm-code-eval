```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const win = window as any;

const g0 = 9.81;
const earthRadius = 6371000;
const liftoffMass = 550000;
const dryMass = 220000;
const burnTime = 200;
const padTop = 2.4;
const nominalThrust = 1.3 * liftoffMass * g0;

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const fog = new THREE.FogExp2(0xcbd8e8, 0.000028);
scene.fog = fog;

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 5000000);
const initialCamPos = new THREE.Vector3(-120, 5.5, 95);
const initialCamLook = new THREE.Vector3(0, 37, 0);
const chaseOffset = new THREE.Vector3(-58, 18, 64);
const camLook = initialCamLook.clone();
camera.position.copy(initialCamPos);
camera.lookAt(camLook);

const composer = new EffectComposer(renderer);
composer.setPixelRatio(renderer.getPixelRatio());
composer.setSize(window.innerWidth, window.innerHeight);
composer.addPass(new RenderPass(scene, camera));
const bloomPass = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.95, 0.55, 0.75);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());

const sim = {
  t: 0,
  alt: 0,
  x: 0,
  z: 0,
  vx: 0,
  vy: 0,
  acc: 0,
  pitch: 0
};

const trail: { x: number; y: number; z: number }[] = [];
let viewerSpeed: number | null = null;

function smoothstep(min: number, max: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - min) / (max - min)));
  return t * t * (3 - 2 * t);
}

function massAt(t: number): number {
  if (t >= burnTime) return dryMass;
  const u = Math.min(1, Math.max(0, t / burnTime));
  return liftoffMass - (liftoffMass - dryMass) * u;
}

function thrustAt(t: number, m: number): number {
  if (t >= burnTime) return 0;
  return Math.min(nominalThrust, 3 * m * g0);
}

function gravityAt(h: number): number {
  const r = earthRadius + Math.max(0, h);
  return g0 * (earthRadius / r) * (earthRadius / r);
}

function pitchAt(t: number): number {
  if (t <= 10) return 0;
  if (t >= 150) return 0.5;
  const u = (t - 10) / 140;
  return 0.5 * (u * u * (3 - 2 * u));
}

function computeAcc(): number {
  const m = massAt(sim.t);
  const T = thrustAt(sim.t, m);
  return (T * Math.cos(pitchAt(sim.t))) / m - gravityAt(sim.alt);
}

sim.acc = computeAcc();

function advanceSim(dt: number): void {
  if (!Number.isFinite(dt) || dt <= 0) return;
  let remaining = dt;
  while (remaining > 1e-12) {
    const h = Math.min(0.02, remaining);
    const tMid = sim.t + h * 0.5;
    const m = massAt(tMid);
    const T = thrustAt(tMid, m);
    const p = pitchAt(tMid);
    const altMid = sim.alt + sim.vy * h * 0.5;
    const g = gravityAt(altMid);
    const ay = (T * Math.cos(p)) / m - g;
    const ax = (T * Math.sin(p)) / m;

    sim.vx += ax * h;
    sim.vy += ay * h;
    sim.x += sim.vx * h;
    sim.alt += sim.vy * h;

    if (sim.alt < 0) {
      sim.alt = 0;
      if (sim.vy < 0) sim.vy = 0;
    }

    sim.t += h;
    remaining -= h;
  }

  sim.pitch = pitchAt(sim.t);
  sim.acc = computeAcc();
  trail.push({ x: sim.x, y: padTop + sim.alt, z: sim.z });
}

function currentSpeed(): number {
  return viewerSpeed ?? (sim.t < 10 ? 1 : 10);
}

interface FlightState {
  t: number;
  alt: number;
  vel: number;
  acc: number;
  pitch: number;
  speed: number;
}

function getState(): FlightState {
  return {
    t: sim.t,
    alt: sim.alt,
    vel: Math.hypot(sim.vx, sim.vy),
    acc: sim.acc,
    pitch: sim.pitch,
    speed: currentSpeed()
  };
}

function makeCanvasTexture(
  width: number,
  height: number,
  draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void
): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas context unavailable');
  draw(ctx, width, height);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

const concreteTex = makeCanvasTexture(512, 512, (ctx, w, h) => {
  ctx.fillStyle = '#8b887e';
  ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 18000; i++) {
    const v = Math.floor(110 + Math.random() * 70);
    ctx.fillStyle = `rgba(${v},${v - 3},${v - 10},${0.04 + Math.random() * 0.12})`;
    const s = Math.random() * 2 + 0.5;
    ctx.fillRect(Math.random() * w, Math.random() * h, s, s);
  }
  ctx.strokeStyle = 'rgba(65,65,60,0.35)';
  ctx.lineWidth = 2;
  for (let i = 0; i <= 4; i++) {
    const p = (i * w) / 4;
    ctx.beginPath();
    ctx.moveTo(p, 0);
    ctx.lineTo(p, h);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(0, p);
    ctx.lineTo(w, p);
    ctx.stroke();
  }
  for (let i = 0; i < 40; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    const r = 20 + Math.random() * 80;
    const g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, 'rgba(60,55,45,0.18)');
    g.addColorStop(1, 'rgba(60,55,45,0)');
    ctx.fillStyle = g;
    ctx.fillRect(x - r, y - r, r * 2, r * 2);
  }
});
concreteTex.wrapS = THREE.RepeatWrapping;
concreteTex.wrapT = THREE.RepeatWrapping;
concreteTex.repeat.set(4, 4);

const groundTex = makeCanvasTexture(512, 512, (ctx, w, h) => {
  ctx.fillStyle = '#55663a';
  ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 520; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    const r = 5 + Math.random() * 48;
    const colors = ['#6f7f44', '#3f4f2a', '#7a6b45', '#8a7c52', '#4a5e30'];
    const color = colors[Math.floor(Math.random() * colors.length)]!;
    const g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, color);
    g.addColorStop(1, 'rgba(85,102,58,0)');
    ctx.fillStyle = g;
    ctx.fillRect(x - r, y - r, r * 2, r * 2);
  }
  for (let i = 0; i < 9000; i++) {
    const g = Math.floor(65 + Math.random() * 80);
    const r = Math.floor(45 + Math.random() * 40);
    const b = Math.floor(25 + Math.random() * 35);
    ctx.fillStyle = `rgba(${r},${g},${b},${0.12 + Math.random() * 0.28})`;
    const s = 1 + Math.random() * 2.5;
    ctx.fillRect(Math.random() * w, Math.random() * h, s, s);
  }
});
groundTex.wrapS = THREE.RepeatWrapping;
groundTex.wrapT = THREE.RepeatWrapping;
groundTex.repeat.set(30, 30);

const vegTex = makeCanvasTexture(128, 128, (ctx, w, h) => {
  ctx.fillStyle = '#3f5a2a';
  ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 700; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    const r = 1 + Math.random() * 6;
    const g = Math.floor(55 + Math.random() * 75);
    const b = Math.floor(25 + Math.random() * 35);
    ctx.fillStyle = `rgba(${Math.floor(35 + Math.random() * 40)},${g},${b},${0.25 + Math.random() * 0.5})`;
    ctx.beginPath();
    ctx.ellipse(x, y, r, r * 0.55, Math.random() * Math.PI, 0, Math.PI * 2);
    ctx.fill();
  }
});

const bodyTex = makeCanvasTexture(1024, 1024, (ctx, w, h) => {
  ctx.fillStyle = '#f4f4f4';
  ctx.fillRect(0, 0, w, h);

  ctx.strokeStyle = 'rgba(175,175,175,0.35)';
  ctx.lineWidth = 2;
  for (let i = 0; i < 8; i++) {
    const x = (i * w) / 7;
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, h);
    ctx.stroke();
  }
  for (let i = 0; i < 5; i++) {
    const y = (i * h) / 4;
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(w, y);
    ctx.stroke();
  }

  const fx = 110;
  const fy = 190;
  const fw = 190;
  const fh = 102;
  for (let i = 0; i < 13; i++) {
    ctx.fillStyle = i % 2 === 0 ? '#b22234' : '#ffffff';
    ctx.fillRect(fx, fy + (i * fh) / 13, fw, fh / 13 + 1);
  }
  ctx.fillStyle = '#1a2f6b';
  ctx.fillRect(fx, fy, fw * 0.45, fh * 0.54);
  ctx.fillStyle = '#ffffff';
  for (let row = 0; row < 5; row++) {
    for (let col = 0; col < 6; col++) {
      ctx.beginPath();
      ctx.arc(fx + 12 + col * 13, fy + 10 + row * 11, 1.8, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  ctx.fillStyle = '#111111';
  ctx.font = 'bold 92px Arial';
  ctx.textAlign = 'left';
  ctx.fillText('FALCON 9', 340, 430);
  ctx.font = 'bold 38px Arial';
  ctx.fillText('SPACEX', 345, 492);

  ctx.fillStyle = '#222222';
  ctx.fillRect(790, 560, 8, 190);
  ctx.font = 'bold 26px Arial';
  ctx.fillText('F9', 815, 760);
});
bodyTex.wrapS = THREE.RepeatWrapping;
bodyTex.wrapT = THREE.RepeatWrapping;

const earthTex = makeCanvasTexture(1024, 512, (ctx, w, h) => {
  ctx.fillStyle = '#0b2f55';
  ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 90; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    const rx = 8 + Math.random() * 90;
    const ry = 4 + Math.random() * 45;
    const g = Math.floor(55 + Math.random() * 80);
    const r = Math.floor(35 + Math.random() * 70);
    const b = Math.floor(25 + Math.random() * 35);
    ctx.fillStyle = `rgba(${r},${g},${b},${0.5 + Math.random() * 0.5})`;
    ctx.beginPath();
    ctx.ellipse(x, y, rx, ry, Math.random() * Math.PI, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.fillStyle = 'rgba(230,240,245,0.75)';
  ctx.fillRect(0, 0, w, 18);
  ctx.fillRect(0, h - 18, w, 18);
});

const softTex = makeCanvasTexture(128, 128, (ctx, w, h) => {
  const g = ctx.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(0.25, 'rgba(255,255,255,0.75)');
  g.addColorStop(0.6, 'rgba(255,255,255,0.2)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, w, h);
});

const concreteMat = new THREE.MeshStandardMaterial({ map: concreteTex, roughness: 0.92, metalness: 0.02 });
const groundMat = new THREE.MeshStandardMaterial({ map: groundTex, roughness: 1.0, metalness: 0.0 });
const oceanMat = new THREE.MeshPhysicalMaterial({
  color: 0x1c4e72,
  roughness: 0.22,
  metalness: 0.05,
  clearcoat: 0.5,
  clearcoatRoughness: 0.25
});
const roadMat = new THREE.MeshStandardMaterial({ color: 0x3a3a3c, roughness: 0.95 });
const roofMat = new THREE.MeshStandardMaterial({ color: 0x8a8f93, roughness: 0.8, metalness: 0.1 });
const buildingMat = new THREE.MeshStandardMaterial({ color: 0xd6d2c8, roughness: 0.8 });
const steelMat = new THREE.MeshStandardMaterial({ color: 0x9ca3a8, metalness: 0.75, roughness: 0.42 });
const darkSteelMat = new THREE.MeshStandardMaterial({ color: 0x3b3f44, metalness: 0.7, roughness: 0.5 });
const trenchMat = new THREE.MeshStandardMaterial({ color: 0x1d1d1d, roughness: 1.0 });
const wallMat = new THREE.MeshStandardMaterial({ color: 0x5e5a52, roughness: 0.95 });
const bushMat = new THREE.MeshStandardMaterial({ map: vegTex, color: 0x7f9a5b, roughness: 1.0 });
const bodyMat = new THREE.MeshStandardMaterial({ map: bodyTex, color: 0xffffff, roughness: 0.48, metalness: 0.06 });
const whiteMat = new THREE.MeshStandardMaterial({ color: 0xf4f4f2, roughness: 0.5, metalness: 0.05 });
const rocketDarkMat = new THREE.MeshStandardMaterial({ color: 0x25282c, roughness: 0.45, metalness: 0.65 });
const nozzleMat = new THREE.MeshStandardMaterial({ color: 0x2c2e31, roughness: 0.4, metalness: 0.8, side: THREE.DoubleSide });

const localSurface = new THREE.Group();
scene.add(localSurface);

const ocean = new THREE.Mesh(new THREE.PlaneGeometry(300000, 300000), oceanMat);
ocean.rotation.x = -Math.PI / 2;
ocean.position.y = -0.15;
ocean.receiveShadow = true;
localSurface.add(ocean);

const land = new THREE.Mesh(new THREE.PlaneGeometry(30000, 30000), groundMat);
land.rotation.x = -Math.PI / 2;
land.position.set(-7000, 0, 0);
land.receiveShadow = true;
localSurface.add(land);

const beach = new THREE.Mesh(
  new THREE.PlaneGeometry(400, 30000),
  new THREE.MeshStandardMaterial({ color: 0xc8b58a, roughness: 1.0 })
);
beach.rotation.x = -Math.PI / 2;
beach.position.set(7900, 0.03, 0);
beach.receiveShadow = true;
localSurface.add(beach);

const road1 = new THREE.Mesh(new THREE.BoxGeometry(26000, 0.12, 18), roadMat);
road1.position.set(-6000, 0.07, -1200);
road1.receiveShadow = true;
localSurface.add(road1);

const road2 = new THREE.Mesh(new THREE.BoxGeometry(10000, 0.12, 22), roadMat);
road2.position.set(-5000, 0.07, 1600);
road2.receiveShadow = true;
localSurface.add(road2);

function addBuilding(x: number, z: number, w: number, d: number, h: number): void {
  const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), buildingMat);
  b.position.set(x, h / 2 + 0.05, z);
  b.castShadow = true;
  b.receiveShadow = true;
  localSurface.add(b);
  const r = new THREE.Mesh(new THREE.BoxGeometry(w + 1, 0.3, d + 1), roofMat);
  r.position.set(x, h + 0.2, z);
  r.castShadow = true;
  localSurface.add(r);
}

addBuilding(-330, -650, 70, 34, 11);
addBuilding(-450, -720, 52, 28, 8);
addBuilding(-260, -780, 46, 30, 7);
addBuilding(-600, -560, 36, 26, 6);
addBuilding(360, -720, 54, 30, 9);
addBuilding(520, -640, 40, 24, 7);
addBuilding(-220, 700, 58, 32, 8);
addBuilding(420, 760, 48, 28, 10);

const bushGeo = new THREE.IcosahedronGeometry(1, 0);
const bushCount = 1100;
const bushes = new THREE.InstancedMesh(bushGeo, bushMat, bushCount);
const dummy = new THREE.Object3D();
let bi = 0;
while (bi < bushCount) {
  const x = -18000 + Math.random() * 26000;
  const z = -14000 + Math.random() * 28000;
  if (Math.abs(x) < 80 && Math.abs(z) < 80) continue;
  if (Math.abs(z + 1200) < 30 && x > -19000) continue;
  const s = 0.5 + Math.random() * 2.0;
  dummy.position.set(x, s * 0.35, z);
  dummy.scale.set(s, s * 0.7, s);
  dummy.rotation.set(0, Math.random() * Math.PI * 2, 0);
  dummy.updateMatrix();
  bushes.setMatrixAt(bi, dummy.matrix);
  bi++;
}
bushes.instanceMatrix.needsUpdate = true;
bushes.receiveShadow = true;
bushes.castShadow = false;
localSurface.add(bushes);

const padGroup = new THREE.Group();
scene.add(padGroup);

const leftSlab = new THREE.Mesh(new THREE.BoxGeometry(39, 2.4, 70), concreteMat);
leftSlab.position.set(-25.5, 1.2, 0);
leftSlab.castShadow = true;
leftSlab.receiveShadow = true;
padGroup.add(leftSlab);

const rightSlab = new THREE.Mesh(new THREE.BoxGeometry(39, 2.4, 70), concreteMat);
rightSlab.position.set(25.5, 1.2, 0);
rightSlab.castShadow = true;
rightSlab.receiveShadow = true;
padGroup.add(rightSlab);

const trenchFloor = new THREE.Mesh(new THREE.BoxGeometry(12, 0.3, 70), trenchMat);
trenchFloor.position.set(0, 0.15, 0);
trenchFloor.receiveShadow = true;
padGroup.add(trenchFloor);

const wallL = new THREE.Mesh(new THREE.BoxGeometry(0.4, 2.2, 70), wallMat);
wallL.position.set(-6.2, 1.1, 0);
wallL.receiveShadow = true;
padGroup.add(wallL);

const wallR = new THREE.Mesh(new THREE.BoxGeometry(0.4, 2.2, 70), wallMat);
wallR.position.set(6.2, 1.1, 0);
wallR.receiveShadow = true;
padGroup.add(wallR);

function addBeam(
  parent: THREE.Object3D,
  a: THREE.Vector3,
  b: THREE.Vector3,
  radius: number,
  mat: THREE.Material
): THREE.Mesh {
  const dir = new THREE.Vector3().subVectors(b, a);
  const len = dir.length();
  const mesh = new THREE.Mesh(new THREE.CylinderGeometry(radius, radius, len, 6, 1, false), mat);
  mesh.position.copy(a).add(b).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.clone().normalize());
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
  return mesh;
}

const tower = new THREE.Group();
tower.position.set(-16, 0, 0);
padGroup.add(tower);

const towerH = 90;
const baseR = 3.5;
const topR = 2.2;
const corners: [number, number][] = [
  [-1, -1],
  [1, -1],
  [1, 1],
  [-1, 1]
];

for (const c of corners) {
  addBeam(
    tower,
    new THREE.Vector3(c[0] * baseR, 0, c[1] * baseR),
    new THREE.Vector3(c[0] * topR, towerH, c[1] * topR),
    0.28,
    steelMat
  );
}

const towerLevels = 10;
for (let l = 0; l < towerLevels; l++) {
  const y0 = l * (towerH / towerLevels);
  const y1 = (l + 1) * (towerH / towerLevels);
  const r0 = baseR + (topR - baseR) * (y0 / towerH);
  const r1 = baseR + (topR - baseR) * (y1 / towerH);

  for (let i = 0; i < corners.length; i++) {
    const c = corners[i]!;
    const n = corners[(i + 1) % corners.length]!;

    addBeam(
      tower,
      new THREE.Vector3(c[0] * r1, y1, c[1] * r1),
      new THREE.Vector3(n[0] * r1, y1, n[1] * r1),
      0.1,
      steelMat
    );

    addBeam(
      tower,
      new THREE.Vector3(c[0] * r0, y0, c[1] * r0),
      new THREE.Vector3(n[0] * r1, y1, n[1] * r1),
      0.1,
      steelMat
    );
  }
}

addBeam(tower, new THREE.Vector3(2.5, 45, 0), new THREE.Vector3(16, 45, 0), 0.35, steelMat);
addBeam(tower, new THREE.Vector3(2.5, 55, 0), new THREE.Vector3(16, 55, 0), 0.25, steelMat);
addBeam(tower, new THREE.Vector3(2.5, 65, 0), new THREE.Vector3(16, 65, 0), 0.2, steelMat);

function addLightningMast(x: number, z: number): void {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  padGroup.add(g);
  const h = 120;
  const base = 4.5;
  const top = 1.0;

  for (const c of corners) {
    addBeam(
      g,
      new THREE.Vector3(c[0] * base, 0, c[1] * base),
      new THREE.Vector3(c[0] * top, h, c[1] * top),
      0.12,
      steelMat
    );
  }

  const levels = 7;
  for (let l = 0; l < levels; l++) {
    const y0 = l * (h / levels);
    const y1 = (l + 1) * (h / levels);
    const r0 = base + (top - base) * (y0 / h);
    const r1 = base + (top - base) * (y1 / h);

    for (let i = 0; i < corners.length; i++) {
      const c = corners[i]!;
      const n = corners[(i + 1) % corners.length]!;

      addBeam(
        g,
        new THREE.Vector3(c[0] * r1, y1, c[1] * r1),
        new THREE.Vector3(n[0] * r1, y1, n[1] * r1),
        0.06,
        steelMat
      );

      addBeam(
        g,
        new THREE.Vector3(c[0] * r0, y0, c[1] * r0),
        new THREE.Vector3(n[0] * r1, y1, n[1] * r1),
        0.06,
        steelMat
      );
    }
  }

  const spike = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.12, 12, 6), darkSteelMat);
  spike.position.y = h + 6;
  spike.castShadow = true;
  g.add(spike);
}

addLightningMast(55, -35);
addLightningMast(-50, -40);
addLightningMast(55, 45);

const rocketGroup = new THREE.Group();
rocketGroup.position.set(0, padTop, 0);
scene.add(rocketGroup);

function addCylinder(
  parent: THREE.Object3D,
  radius: number,
  height: number,
  y: number,
  mat: THREE.Material,
  segments = 32
): THREE.Mesh {
  const mesh = new THREE.Mesh(new THREE.CylinderGeometry(radius, radius, height, segments, 1, false), mat);
  mesh.position.y = y;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
  return mesh;
}

const nozzleGeo = new THREE.CylinderGeometry(0.28, 0.52, 1.2, 12, 1, true);
for (let i = 0; i < 8; i++) {
  const angle = (i / 8) * Math.PI * 2;
  const n = new THREE.Mesh(nozzleGeo, nozzleMat);
  n.position.set(Math.cos(angle) * 1.15, 0.6, Math.sin(angle) * 1.15);
  n.castShadow = true;
  rocketGroup.add(n);
}
const centerNozzle = new THREE.Mesh(nozzleGeo, nozzleMat);
centerNozzle.position.y = 0.6;
centerNozzle.castShadow = true;
rocketGroup.add(centerNozzle);

addCylinder(rocketGroup, 1.85, 3.6, 3.0, rocketDarkMat, 32);
addCylinder(rocketGroup, 1.85, 36.7, 23.15, bodyMat, 32);
addCylinder(rocketGroup, 1.85, 2.0, 42.5, rocketDarkMat, 32);
addCylinder(rocketGroup, 1.85, 10.0, 48.5, whiteMat, 32);
addCylinder(rocketGroup, 1.85, 7.0, 56.75, whiteMat, 32);

const nosePoints: THREE.Vector2[] = [];
const noseH = 10;
for (let i = 0; i <= 12; i++) {
  const u = i / 12;
  const r = 1.85 * Math.pow(Math.cos((u * Math.PI) / 2), 0.65);
  nosePoints.push(new THREE.Vector2(r, u * noseH));
}
const nose = new THREE.Mesh(new THREE.LatheGeometry(nosePoints, 32), whiteMat);
nose.position.y = 60;
nose.castShadow = true;
rocketGroup.add(nose);

const raceway = new THREE.Mesh(new THREE.BoxGeometry(0.12, 40, 0.12), darkSteelMat);
raceway.position.set(1.9, 24, 0);
raceway.castShadow = true;
rocketGroup.add(raceway);

for (let i = 0; i < 4; i++) {
  const angle = (i * Math.PI) / 2;
  const fin = new THREE.Mesh(new THREE.BoxGeometry(0.12, 1.1, 2.0), darkSteelMat);
  fin.position.set(Math.cos(angle) * 2.0, 39.0, Math.sin(angle) * 2.0);
  fin.rotation.y = -angle;
  fin.castShadow = true;
  rocketGroup.add(fin);
}

const flameGroup = new THREE.Group();
flameGroup.position.y = -0.1;
rocketGroup.add(flameGroup);

const flameMats: THREE.MeshBasicMaterial[] = [];
const flameBase: number[] = [];

function addFlameCone(radius: number, height: number, color: number, opacity: number, segments: number): void {
  const geo = new THREE.ConeGeometry(radius, height, segments, 1, true);
  geo.rotateZ(Math.PI);
  const mat = new THREE.MeshBasicMaterial({
    color,
    transparent: true,
    opacity,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    side: THREE.DoubleSide
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.y = -height / 2;
  flameGroup.add(mesh);
  flameMats.push(mat);
  flameBase.push(opacity);
}

addFlameCone(0.8, 10, 0xffffff, 0.95, 16);
addFlameCone(1.8, 20, 0xffa040, 0.65, 16);
addFlameCone(3.2, 32, 0xff7a20, 0.28, 16);

const diamondMat = new THREE.MeshBasicMaterial({
  color: 0xffffff,
  transparent: true,
  opacity: 0.9,
  blending: THREE.AdditiveBlending,
  depthWrite: false
});
const diamonds: THREE.Mesh[] = [];
for (let i = 0; i < 4; i++) {
  const d = new THREE.Mesh(new THREE.SphereGeometry(0.55, 8, 8), diamondMat);
  d.position.y = -4.0 - i * 5.0;
  flameGroup.add(d);
  diamonds.push(d);
}

const flameLight = new THREE.PointLight(0xffb066, 9000, 600, 2);
flameLight.position.set(0, -10, 0);
rocketGroup.add(flameLight);

interface SmokeParticle {
  active: boolean;
  x: number;
  y: number;
  z: number;
  vx: number;
  vy: number;
  vz: number;
  age: number;
  life: number;
  size0: number;
  size1: number;
  opacity: number;
}

const maxSmoke = 1000;
const smokeParticles: SmokeParticle[] = [];
for (let i = 0; i < maxSmoke; i++) {
  smokeParticles.push({
    active: false,
    x: 0,
    y: 0,
    z: 0,
    vx: 0,
    vy: 0,
    vz: 0,
    age: 0,
    life: 1,
    size0: 1,
    size1: 1,
    opacity: 0
  });
}

const smokePos = new Float32Array(maxSmoke * 3);
const smokeSizes = new Float32Array(maxSmoke);
const smokeOpacities = new Float32Array(maxSmoke);
const smokeGeom = new THREE.BufferGeometry();
const smokePosAttr = new THREE.BufferAttribute(smokePos, 3);
smokePosAttr.setUsage(THREE.DynamicDrawUsage);
const smokeSizeAttr = new THREE.BufferAttribute(smokeSizes, 1);
smokeSizeAttr.setUsage(THREE.DynamicDrawUsage);
const smokeOpacityAttr = new THREE.BufferAttribute(smokeOpacities, 1);
smokeOpacityAttr.setUsage(THREE.DynamicDrawUsage);
smokeGeom.setAttribute('position', smokePosAttr);
smokeGeom.setAttribute('aSize', smokeSizeAttr);
smokeGeom.setAttribute('aOpacity', smokeOpacityAttr);
smokeGeom.setDrawRange(0, maxSmoke);

const smokeMat = new THREE.ShaderMaterial({
  uniforms: {
    uMap: { value: softTex },
    uPixelRatio: { value: renderer.getPixelRatio() },
    uColor: { value: new THREE.Color(0xffffff) }
  },
  vertexShader: `
    uniform float uPixelRatio;
    attribute float aSize;
    attribute float aOpacity;
    varying float vOpacity;
    void main() {
      vOpacity = aOpacity;
      vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
      gl_PointSize = clamp(aSize * uPixelRatio * (300.0 / max(1.0, -mvPosition.z)), 1.0, 512.0);
      gl_Position = projectionMatrix * mvPosition;
    }
  `,
  fragmentShader: `
    uniform sampler2D uMap;
    uniform vec3 uColor;
    varying float vOpacity;
    void main() {
      vec4 tex = texture2D(uMap, gl_PointCoord);
      float a = tex.a * vOpacity;
      if (a < 0.01) discard;
      gl_FragColor = vec4(uColor, a);
    }
  `,
  transparent: true,
  depthWrite: false,
  blending: THREE.NormalBlending
});

const smoke = new THREE.Points(smokeGeom, smokeMat);
smoke.frustumCulled = false;
scene.add(smoke);

let smokeEmitAcc = 0;
let smokeSpawnIndex = 0;

function spawnSmoke(): void {
  const p = smokeParticles[smokeSpawnIndex]!;
  smokeSpawnIndex = (smokeSpawnIndex + 1) % maxSmoke;
  const side = Math.random() < 0.5 ? -1 : 1;
  p.active = true;
  p.x = (Math.random() - 0.5) * 8;
  p.y = 1.2 + Math.random() * 1.5;
  p.z = side * (20 + Math.random() * 18);
  p.vx = (Math.random() - 0.5) * 3;
  p.vy = 0.3 + Math.random() * 0.8;
  p.vz = side * (8 + Math.random() * 18);
  p.age = 0;
  p.life = 6 + Math.random() * 10;
  p.size0 = 3 + Math.random() * 6;
  p.size1 = 22 + Math.random() * 40;
  p.opacity = 0.45 + Math.random() * 0.25;
}

function clearSmoke(): void {
  for (const p of smokeParticles) p.active = false;
  smokePos.fill(0);
  smokeSizes.fill(0);
  smokeOpacities.fill(0);
  smokePosAttr.needsUpdate = true;
  smokeSizeAttr.needsUpdate = true;
  smokeOpacityAttr.needsUpdate = true;
}

function updateSmoke(dt: number): void {
  if (sim.t < 30 && sim.alt < 400) {
    smokeEmitAcc += dt * 90;
    let guard = 0;
    while (smokeEmitAcc >= 1 && guard < 50) {
      spawnSmoke();
      smokeEmitAcc -= 1;
      guard += 1;
    }
  } else {
    smokeEmitAcc = 0;
  }

  for (let i = 0; i < maxSmoke; i++) {
    const p = smokeParticles[i]!;
    if (!p.active) {
      smokeOpacities[i] = 0;
      continue;
    }

    p.age += dt;
    if (p.age >= p.life) {
      p.active = false;
      smokeOpacities[i] = 0;
      continue;
    }

    const u = p.age / p.life;
    p.vy += (0.5 + u * 2.5) * dt;
    p.vx *= Math.exp(-0.18 * dt);
    p.vz *= Math.exp(-0.12 * dt);
    p.x += p.vx * dt;
    p.y += p.vy * dt;
    p.z += p.vz * dt;

    if (p.y < 1.2) {
      p.y = 1.2;
      if (p.vy < 0) p.vy = 0.2;
    }

    const swirl = Math.sin(p.age * 1.1 + i * 0.7) * 0.6 * dt;
    p.x += swirl;

    const size = THREE.MathUtils.lerp(p.size0, p.size1, Math.min(1, u * 1.6));
    smokeSizes[i] = size;
    smokePos[i * 3] = p.x;
    smokePos[i * 3 + 1] = p.y;
    smokePos[i * 3 + 2] = p.z;

    const fadeIn = smoothstep(0.0, 0.08, u);
    const fadeOut = 1.0 - smoothstep(0.55, 1.0, u);
    smokeOpacities[i] = fadeIn * fadeOut * p.opacity;
  }

  smokePosAttr.needsUpdate = true;
  smokeSizeAttr.needsUpdate = true;
  smokeOpacityAttr.needsUpdate = true;
}

const maxTrailVisual = 40000;
const trailPositions = new Float32Array(maxTrailVisual * 3);
const trailGeom = new THREE.BufferGeometry();
const trailPosAttr = new THREE.BufferAttribute(trailPositions, 3);
trailPosAttr.setUsage(THREE.DynamicDrawUsage);
trailGeom.setAttribute('position', trailPosAttr);
trailGeom.setDrawRange(0, 0);

const trailGroup = new THREE.Group();
scene.add(trailGroup);

const trailLine = new THREE.Line(
  trailGeom,
  new THREE.LineBasicMaterial({
    color: 0xffffff,
    transparent: true,
    opacity: 0.75,
    depthWrite: false
  })
);
trailLine.frustumCulled = false;
trailGroup.add(trailLine);

const trailPoints = new THREE.Points(
  trailGeom,
  new THREE.PointsMaterial({
    map: softTex,
    color: 0xffffff,
    size: 7,
    sizeAttenuation: true,
    transparent: true,
    opacity: 0.28,
    depthWrite: false,
    blending: THREE.NormalBlending
  })
);
trailPoints.frustumCulled = false;
trailGroup.add(trailPoints);

function updateTrailVisual(elapsed: number): void {
  const count = Math.min(trail.length, maxTrailVisual);
  if (count > 0) {
    const start = trail.length - count;
    for (let i = 0; i < count; i++) {
      const p = trail[start + i]!;
      trailPositions[i * 3] = p.x;
      trailPositions[i * 3 + 1] = p.y;
      trailPositions[i * 3 + 2] = p.z;
    }
  }
  trailPosAttr.needsUpdate = true;
  trailGeom.setDrawRange(0, count);
  trailGroup.position.x = Math.sin(elapsed * 0.03) * 3.0;
  trailGroup.position.z = Math.cos(elapsed * 0.02) * 2.0;
}

const skyUniforms = {
  uAltitude: { value: 0 },
  uSunDir: { value: new THREE.Vector3(-0.45, 0.65, 0.35).normalize() }
};

const skyMat = new THREE.ShaderMaterial({
  uniforms: skyUniforms,
  vertexShader: `
    varying vec3 vDir;
    void main() {
      vDir = normalize(position);
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    varying vec3 vDir;
    uniform float uAltitude;
    uniform vec3 uSunDir;

    void main() {
      float alt = clamp(uAltitude / 100000.0, 0.0, 1.0);
      float h = clamp(vDir.y, 0.0, 1.0);

      vec3 horizonLow = vec3(0.60, 0.74, 0.88);
      vec3 horizonHigh = vec3(0.01, 0.02, 0.05);
      float horizonMix = smoothstep(0.0, 0.85, alt);
      vec3 horizonCol = mix(horizonLow, horizonHigh, horizonMix);

      vec3 zenithLow = vec3(0.12, 0.38, 0.78);
      vec3 zenithHigh = vec3(0.0, 0.0, 0.002);
      float zenithMix = smoothstep(0.05, 1.0, alt);
      vec3 zenithCol = mix(zenithLow, zenithHigh, zenithMix);

      float t = pow(h, 0.55);
      vec3 col = mix(horizonCol, zenithCol, t);

      float sun = max(dot(normalize(vDir), normalize(uSunDir)), 0.0);
      col += vec3(1.0, 0.75, 0.45) * pow(sun, 220.0) * 2.0;
      col += vec3(1.0, 0.85, 0.65) * pow(sun, 12.0) * 0.15 * (1.0 - alt);

      if (vDir.y < 0.0) {
        col = mix(vec3(0.28, 0.36, 0.42), horizonCol, smoothstep(-0.2, 0.0, vDir.y));
      }

      gl_FragColor = vec4(col, 1.0);
    }
  `,
  side: THREE.BackSide,
  depthWrite: false,
  depthTest: false
});

const sky = new THREE.Mesh(new THREE.SphereGeometry(1000000, 64, 32), skyMat);
sky.frustumCulled = false;
sky.renderOrder = -1000;
scene.add(sky);

const starCount = 2200;
const starPositions = new Float32Array(starCount * 3);
const starColors = new Float32Array(starCount * 3);
for (let i = 0; i < starCount; i++) {
  const z = Math.random() * 2 - 1;
  const a = Math.random() * Math.PI * 2;
  const r = Math.sqrt(1 - z * z);
  const x = Math.cos(a) * r * 900000;
  const y = z * 900000;
  const zz = Math.sin(a) * r * 900000;
  starPositions[i * 3] = x;
  starPositions[i * 3 + 1] = y;
  starPositions[i * 3 + 2] = zz;
  const c = new THREE.Color().setHSL(0.55 + Math.random() * 0.1, 0.15 + Math.random() * 0.3, 0.7 + Math.random() * 0.3);
  starColors[i * 3] = c.r;
  starColors[i * 3 + 1] = c.g;
  starColors[i * 3 + 2] = c.b;
}

const starGeom = new THREE.BufferGeometry();
starGeom.setAttribute('position', new THREE.BufferAttribute(starPositions, 3));
starGeom.setAttribute('color', new THREE.BufferAttribute(starColors, 3));

const starMat = new THREE.PointsMaterial({
  size: 2.2,
  sizeAttenuation: false,
  transparent: true,
  opacity: 0,
  vertexColors: true,
  depthWrite: false,
  depthTest: true
});

const stars = new THREE.Points(starGeom, starMat);
stars.frustumCulled = false;
stars.renderOrder = 1;
scene.add(stars);

const earthMat = new THREE.MeshStandardMaterial({ map: earthTex, roughness: 1.0, metalness: 0.0 });
const earth = new THREE.Mesh(new THREE.SphereGeometry(earthRadius, 128, 64), earthMat);
earth.position.set(0, -earthRadius, 0);
earth.frustumCulled = false;
scene.add(earth);

const sun = new THREE.DirectionalLight(0xfff3e0, 3.2);
sun.position.set(-2200, 3000, 1600);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -220;
sun.shadow.camera.right = 220;
sun.shadow.camera.top = 220;
sun.shadow.camera.bottom = -220;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 9000;
sun.shadow.bias = -0.0002;
sun.shadow.normalBias = 0.5;
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0xbfd9ff, 0x5b4a36, 0.75);
scene.add(hemi);

const uiStyle = document.createElement('style');
uiStyle.textContent = `
  html, body {
    margin: 0;
    padding: 0;
    height: 100%;
    overflow: hidden;
    background: #05070a;
  }
  canvas {
    display: block;
  }
  #hud {
    position: fixed;
    left: 14px;
    top: 12px;
    z-index: 10;
    pointer-events: none;
    color: #f4f4f4;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 13px;
    line-height: 1.35;
    text-shadow: 0 1px 2px rgba(0,0,0,0.9);
    background: rgba(4, 8, 12, 0.38);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 8px;
    padding: 10px 12px;
    backdrop-filter: blur(4px);
  }
  #hud .title {
    color: #ffd98a;
    font-weight: 700;
    letter-spacing: 0.08em;
    font-size: 12px;
    margin-bottom: 5px;
  }
  #hud .data {
    opacity: 0.92;
  }
  .speed-buttons {
    display: flex;
    gap: 5px;
    margin-top: 8px;
    pointer-events: auto;
  }
  .speed-buttons button {
    appearance: none;
    border: 1px solid rgba(255,255,255,0.28);
    background: rgba(255,255,255,0.08);
    color: #f4f4f4;
    border-radius: 5px;
    padding: 4px 7px;
    font: inherit;
    font-size: 12px;
    cursor: pointer;
  }
  .speed-buttons button:hover {
    background: rgba(255,255,255,0.16);
  }
  .speed-buttons button.active {
    background: #f0c060;
    color: #1a1205;
    border-color: #f0c060;
  }
`;
document.head.appendChild(uiStyle);

const hud = document.createElement('div');
hud.id = 'hud';
document.body.appendChild(hud);

const titleEl = document.createElement('div');
titleEl.className = 'title';
titleEl.textContent = 'FALCON 9 • LAUNCH';
hud.appendChild(titleEl);

const missionEl = document.createElement('div');
missionEl.className = 'data';
hud.appendChild(missionEl);

const speedBar = document.createElement('div');
speedBar.className = 'speed-buttons';
hud.appendChild(speedBar);

const speedOptions = [1, 10, 30];
const speedButtons: HTMLButtonElement[] = [];

for (let i = 0; i < speedOptions.length; i++) {
  const s = speedOptions[i]!;
  const b = document.createElement('button');
  b.textContent = `${s}×`;
  b.addEventListener('click', () => {
    viewerSpeed = s;
    updateSpeedButtons();
  });
  speedBar.appendChild(b);
  speedButtons.push(b);
}

function updateSpeedButtons(): void {
  const cur = currentSpeed();
  for (let i = 0; i < speedButtons.length; i++) {
    speedButtons[i]!.classList.toggle('active', speedOptions[i]! === cur);
  }
}

window.addEventListener('keydown', (e: KeyboardEvent) => {
  if (e.key === '1' || e.key === '2' || e.key === '3') {
    const idx = Number(e.key) - 1;
    viewerSpeed = speedOptions[idx]!;
    updateSpeedButtons();
  }
});

function formatTime(t: number): string {
  const m = Math.floor(t / 60);
  const s = t - m * 60;
  return `${m.toString().padStart(2, '0')}:${s.toFixed(1).padStart(4, '0')}`;
}

function updateHud(state: FlightState): void {
  missionEl.innerHTML = `T+ ${formatTime(state.t)}<br>ALT ${(state.alt / 1000).toFixed(2)} km<br>VEL ${state.vel.toFixed(0)} m/s<br>SPD ${state.speed}×`;
}

function updateRocketVisual(elapsed: number): void {
  rocketGroup.position.set(sim.x, padTop + sim.alt, sim.z);
  rocketGroup.rotation.z = -sim.pitch;

  const density = Math.exp(-Math.max(0, sim.alt) / 8000);
  const plumeLen = 1.0 + 2.0 * (1.0 - density);
  const plumeWidth = 1.0 + 1.5 * (1.0 - density);
  flameGroup.scale.set(plumeWidth, plumeLen, plumeWidth);

  const flicker = 0.85 + 0.1 * Math.sin(elapsed * 37.0) + 0.05 * Math.sin(elapsed * 71.0 + 1.3);
  for (let i = 0; i < flameMats.length; i++) {
    flameMats[i]!.opacity = flameBase[i]! * flicker;
  }

  for (let i = 0; i < diamonds.length; i++) {
    const d = diamonds[i]!;
    const s = 1.0 + 0.15 * Math.sin(elapsed * 25.0 + i * 1.7);
    d.scale.set(s, 1.0 + 0.25 * Math.sin(elapsed * 31.0 + i), s);
    d.position.y = -4.0 - i * 5.0 - 0.3 * Math.sin(elapsed * 20.0 + i);
  }

  flameLight.intensity = 9000 * flicker * (1.0 - Math.min(0.85, sim.alt / 180000));
}

function updateCamera(dt: number): void {
  const axis = new THREE.Vector3(Math.sin(sim.pitch), Math.cos(sim.pitch), 0);
  const rocketBase = new THREE.Vector3(sim.x, padTop + sim.alt, sim.z);
  const rocketCenter = rocketBase.clone().addScaledVector(axis, 35.0);

  let desiredPos: THREE.Vector3;
  if (sim.alt < 88) {
    desiredPos = initialCamPos.clone();
  } else {
    desiredPos = rocketBase.clone().add(chaseOffset);
  }

  const posAlpha = 1.0 - Math.exp(-dt * (sim.alt < 88 ? 6.0 : 10.0));
  camera.position.lerp(desiredPos, posAlpha);

  if (sim.alt >= 88 && camera.position.distanceTo(rocketBase) > 115) {
    camera.position.copy(desiredPos);
  }

  if (camera.position.y < 3.0) camera.position.y = 3.0;

  const lookAlpha = 1.0 - Math.exp(-dt * 8.0);
  camLook.lerp(rocketCenter, lookAlpha);

  if (sim.alt >= 88 && camLook.distanceTo(rocketCenter) > 150) {
    camLook.copy(rocketCenter);
  }

  camera.lookAt(camLook);
}

function updateSky(): void {
  sky.position.copy(camera.position);
  stars.position.copy(camera.position);
  skyUniforms.uAltitude.value = sim.alt;
  starMat.opacity = 0.95 * smoothstep(70000, 100000, sim.alt);
  fog.density = 0.000028 * (1.0 - smoothstep(0, 100000, sim.alt));
  localSurface.visible = sim.alt < 45000;
}

const rocketApi = {
  reset(): void {
    sim.t = 0;
    sim.alt = 0;
    sim.x = 0;
    sim.z = 0;
    sim.vx = 0;
    sim.vy = 0;
    sim.pitch = 0;
    sim.acc = computeAcc();
    trail.length = 0;
    viewerSpeed = null;
    smokeEmitAcc = 0;
    smokeSpawnIndex = 0;
    clearSmoke();
    camera.position.copy(initialCamPos);
    camLook.copy(initialCamLook);
    camera.lookAt(camLook);
    updateSpeedButtons();
  },
  step(dt: number): void {
    advanceSim(dt);
  },
  state(): FlightState {
    return getState();
  },
  trail,
  paused: false
};

win.__scene = scene;
win.__camera = camera;
win.__renderer = renderer;
win.__rocket = rocketApi;
win.__ready = false;

function onResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  const pixelRatio = Math.min(window.devicePixelRatio, 2);

  camera.aspect = w / h;
  camera.updateProjectionMatrix();

  renderer.setPixelRatio(pixelRatio);
  renderer.setSize(w, h);

  composer.setPixelRatio(pixelRatio);
  composer.setSize(w, h);

  smokeMat.uniforms.uPixelRatio.value = pixelRatio;
}

window.addEventListener('resize', onResize);

const clock = new THREE.Clock();
let elapsed = 0;
let firstFrame = true;

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 1 / 30);
  elapsed += dt;

  if (!rocketApi.paused) {
    rocketApi.step(dt * currentSpeed());
  }

  const state = rocketApi.state();

  updateRocketVisual(elapsed);
  updateSmoke(dt);
  updateTrailVisual(elapsed);
  updateCamera(dt);
  updateSky();
  updateHud(state);
  updateSpeedButtons();

  composer.render();

  if (firstFrame) {
    win.__ready = true;
    firstFrame = false;
  }
});
```