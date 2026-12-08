```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';

/* =====================================================================
   PHYSICS — 1 unit = 1 metre
   ===================================================================== */

const G0 = 9.81;
const R_EARTH = 6_371_000;
const M0 = 550_000;
const M_DRY = 220_000;
const BURN_TIME = 200;
const T_LIFTOFF = 1.3 * M0 * G0;
const PAD_TOP = 2;

interface TrailPoint {
  x: number;
  y: number;
  z: number;
}

interface RocketState {
  t: number;
  alt: number;
  vel: number;
  acc: number;
  pitch: number;
  speed: number;
}

interface RocketSim {
  trail: TrailPoint[];
  paused: boolean;
  reset(): void;
  step(dt: number): void;
  state(): RocketState;
}

const trail: TrailPoint[] = [];
let tSim = 0;
let alt = 0;
let velV = 0;
let velH = 0;
let horiz = 0;
let lastAcc = 0;
let userSpeed: number | null = null;
let paused = false;

function massAt(t: number): number {
  if (t >= BURN_TIME) return M_DRY;
  return M0 - (M0 - M_DRY) * (t / BURN_TIME);
}

function thrustAt(t: number, m: number): number {
  if (t >= BURN_TIME) return 0;
  return Math.min(T_LIFTOFF, 3 * m * G0);
}

function pitchAt(t: number): number {
  if (t <= 10) return 0;
  const u = Math.min((t - 10) / 140, 1);
  return 0.5 * u;
}

function speedNow(): number {
  if (userSpeed !== null) return userSpeed;
  return tSim < 10 ? 1 : 10;
}

function gravityAt(h: number): number {
  const r = R_EARTH / (R_EARTH + Math.max(h, 0));
  return G0 * r * r;
}

const rocketSim: RocketSim = {
  trail,
  get paused(): boolean {
    return paused;
  },
  set paused(v: boolean) {
    paused = v;
  },
  reset(): void {
    tSim = 0;
    alt = 0;
    velV = 0;
    velH = 0;
    horiz = 0;
    lastAcc = T_LIFTOFF / M0 - G0;
    trail.length = 0;
    userSpeed = null;
  },
  step(dt: number): void {
    let remaining = dt;
    while (remaining > 1e-9) {
      const sub = Math.min(remaining, 0.02);
      const m = massAt(tSim);
      const T = thrustAt(tSim, m);
      const p = pitchAt(tSim);
      const av = (T * Math.cos(p)) / m - gravityAt(alt);
      const ah = (T * Math.sin(p)) / m;

      velV += av * sub;
      velH += ah * sub;
      alt += velV * sub;
      horiz += velH * sub;

      if (alt < 0) {
        alt = 0;
        if (velV < 0) velV = 0;
      }

      tSim += sub;
      lastAcc = av;
      remaining -= sub;
    }
    trail.push({ x: horiz, y: PAD_TOP + alt, z: 0 });
  },
  state(): RocketState {
    return {
      t: tSim,
      alt,
      vel: velV,
      acc: lastAcc,
      pitch: pitchAt(tSim),
      speed: speedNow(),
    };
  },
};

(window as any).__rocket = rocketSim;

/* =====================================================================
   RENDERER / SCENE
   ===================================================================== */

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xb8cedd, 0.00045);

const camera = new THREE.PerspectiveCamera(
  55,
  window.innerWidth / window.innerHeight,
  0.5,
  900_000,
);

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance',
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloomPass = new UnrealBloomPass(
  new THREE.Vector2(window.innerWidth, window.innerHeight),
  0.75,
  0.65,
  0.88,
);
composer.addPass(bloomPass);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

/* =====================================================================
   PROCEDURAL TEXTURES
   ===================================================================== */

function makeCanvas(w: number, h: number): {
  canvas: HTMLCanvasElement;
  ctx: CanvasRenderingContext2D;
} {
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas context unavailable');
  return { canvas, ctx };
}

function makeGroundTexture(): THREE.CanvasTexture {
  const { canvas, ctx } = makeCanvas(512, 512);
  ctx.fillStyle = '#4c5a36';
  ctx.fillRect(0, 0, 512, 512);

  for (let i = 0; i < 6500; i++) {
    const x = Math.random() * 512;
    const y = Math.random() * 512;
    const r = 1 + Math.random() * 7;
    const rr = Math.floor(30 + Math.random() * 55);
    const gg = Math.floor(45 + Math.random() * 65);
    const bb = Math.floor(20 + Math.random() * 35);
    ctx.fillStyle = `rgba(${rr},${gg},${bb},${0.15 + Math.random() * 0.45})`;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }

  for (let i = 0; i < 40; i++) {
    const x = Math.random() * 512;
    const y = Math.random() * 512;
    ctx.fillStyle = `rgba(${Math.floor(100 + Math.random() * 40)},${Math.floor(
      90 + Math.random() * 40,
    )},${Math.floor(55 + Math.random() * 30)},0.22)`;
    ctx.beginPath();
    ctx.ellipse(x, y, 20 + Math.random() * 50, 8 + Math.random() * 20, Math.random() * Math.PI, 0, Math.PI * 2);
    ctx.fill();
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(70, 70);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function makeConcreteTexture(): THREE.CanvasTexture {
  const { canvas, ctx } = makeCanvas(512, 512);
  ctx.fillStyle = '#a9aaa5';
  ctx.fillRect(0, 0, 512, 512);

  for (let i = 0; i < 5000; i++) {
    const x = Math.random() * 512;
    const y = Math.random() * 512;
    const r = 1 + Math.random() * 4;
    const g = Math.floor(110 + Math.random() * 80);
    ctx.fillStyle = `rgba(${g},${g},${g - 4},${0.15 + Math.random() * 0.35})`;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.strokeStyle = 'rgba(65,65,60,0.35)';
  ctx.lineWidth = 1.2;
  for (let i = 0; i < 18; i++) {
    let x = Math.random() * 512;
    let y = Math.random() * 512;
    ctx.beginPath();
    ctx.moveTo(x, y);
    for (let s = 0; s < 5; s++) {
      x += (Math.random() - 0.5) * 90;
      y += (Math.random() - 0.5) * 90;
      ctx.lineTo(x, y);
    }
    ctx.stroke();
  }

  for (let y = 0; y < 512; y += 128) {
    ctx.strokeStyle = 'rgba(70,70,70,0.28)';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(512, y);
    ctx.stroke();
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(8, 8);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function makeRocketTexture(): THREE.CanvasTexture {
  const { canvas, ctx } = makeCanvas(1024, 512);
  ctx.fillStyle = '#f4f3ee';
  ctx.fillRect(0, 0, 1024, 512);

  ctx.strokeStyle = 'rgba(140,140,135,0.25)';
  ctx.lineWidth = 2;
  for (let x = 0; x <= 1024; x += 128) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, 512);
    ctx.stroke();
  }

  const drawFlag = (fx: number, fy: number): void => {
    const fw = 150;
    const fh = 84;
    ctx.fillStyle = '#b22234';
    ctx.fillRect(fx, fy, fw, fh);
    ctx.fillStyle = '#ffffff';
    for (let i = 1; i < 13; i += 2) {
      ctx.fillRect(fx, fy + (i * fh) / 13, fw, fh / 13);
    }
    ctx.fillStyle = '#3c3b6e';
    ctx.fillRect(fx, fy, fw * 0.42, fh * 0.54);
    ctx.fillStyle = '#ffffff';
    for (let i = 0; i < 9; i++) {
      ctx.beginPath();
      ctx.arc(fx + 8 + (i % 5) * 12, fy + 10 + Math.floor(i / 5) * 12, 1.5, 0, Math.PI * 2);
      ctx.fill();
    }
  };

  drawFlag(70, 58);
  drawFlag(620, 58);

  ctx.fillStyle = '#2c3036';
  ctx.font = 'bold 72px sans-serif';
  ctx.fillText('FALCON', 280, 250);
  ctx.font = 'bold 96px sans-serif';
  ctx.fillText('9', 280, 360);
  ctx.font = '24px sans-serif';
  ctx.fillText('SPACEX', 280, 410);

  ctx.fillStyle = '#3a3e45';
  ctx.font = 'bold 60px sans-serif';
  ctx.fillText('FALCON', 790, 250);
  ctx.font = 'bold 84px sans-serif';
  ctx.fillText('9', 790, 355);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function makeSmokeTexture(): THREE.CanvasTexture {
  const { canvas, ctx } = makeCanvas(256, 256);
  ctx.clearRect(0, 0, 256, 256);

  for (let i = 0; i < 14; i++) {
    const cx = 128 + (Math.random() - 0.5) * 110;
    const cy = 128 + (Math.random() - 0.5) * 110;
    const r = 38 + Math.random() * 75;
    const g = ctx.createRadialGradient(cx, cy, 0, cx, cy, r);
    g.addColorStop(0, 'rgba(255,255,255,0.72)');
    g.addColorStop(0.45, 'rgba(255,255,255,0.32)');
    g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.fill();
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeStarTexture(): THREE.CanvasTexture {
  const { canvas, ctx } = makeCanvas(64, 64);
  ctx.clearRect(0, 0, 64, 64);
  const g = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(0.25, 'rgba(255,255,255,0.85)');
  g.addColorStop(0.6, 'rgba(255,255,255,0.18)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 64, 64);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeGlowTexture(): THREE.CanvasTexture {
  const { canvas, ctx } = makeCanvas(128, 128);
  ctx.clearRect(0, 0, 128, 128);
  const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, 'rgba(255,255,240,1)');
  g.addColorStop(0.18, 'rgba(255,240,180,0.95)');
  g.addColorStop(0.45, 'rgba(255,165,55,0.45)');
  g.addColorStop(0.75, 'rgba(255,95,15,0.12)');
  g.addColorStop(1, 'rgba(255,70,10,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 128, 128);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeFlameTexture(): THREE.CanvasTexture {
  const { canvas, ctx } = makeCanvas(128, 512);
  const g = ctx.createLinearGradient(0, 0, 0, 512);
  g.addColorStop(0, 'rgba(255,255,240,1)');
  g.addColorStop(0.12, 'rgba(255,245,175,0.98)');
  g.addColorStop(0.3, 'rgba(255,185,65,0.78)');
  g.addColorStop(0.55, 'rgba(255,110,25,0.42)');
  g.addColorStop(0.8, 'rgba(255,65,8,0.18)');
  g.addColorStop(1, 'rgba(255,45,5,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 128, 512);

  ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 26; i++) {
    const x = Math.random() * 128;
    const y = Math.random() * 512;
    const h = 30 + Math.random() * 120;
    const gg = ctx.createLinearGradient(x, y, x, y + h);
    gg.addColorStop(0, 'rgba(255,255,220,0.18)');
    gg.addColorStop(1, 'rgba(255,120,20,0)');
    ctx.fillStyle = gg;
    ctx.fillRect(x - 2, y, 4, h);
  }
  ctx.globalCompositeOperation = 'source-over';

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

/* =====================================================================
   LIGHTS
   ===================================================================== */

const sunDir = new THREE.Vector3(0.45, 0.3, -0.85).normalize();

const sunLight = new THREE.DirectionalLight(0xfff2df, 3.2);
sunLight.position.copy(sunDir).multiplyScalar(1500);
sunLight.target.position.set(0, 30, 0);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.near = 10;
sunLight.shadow.camera.far = 4000;
sunLight.shadow.camera.left = -250;
sunLight.shadow.camera.right = 250;
sunLight.shadow.camera.top = 250;
sunLight.shadow.camera.bottom = -250;
sunLight.shadow.bias = -0.0005;
sunLight.shadow.camera.updateProjectionMatrix();
scene.add(sunLight);
scene.add(sunLight.target);

const hemisphere = new THREE.HemisphereLight(0x9bc6e6, 0x3c4a34, 0.38);
scene.add(hemisphere);

/* =====================================================================
   SKY + STARS
   ===================================================================== */

const skyGeometry = new THREE.SphereGeometry(250_000, 32, 16);
const skyMaterial = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  depthWrite: false,
  uniforms: {
    uSunDir: { value: sunDir.clone() },
    uAlt: { value: 0 },
  },
  vertexShader: `
    varying vec3 vDir;
    void main() {
      vDir = position;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    uniform vec3 uSunDir;
    uniform float uAlt;
    varying vec3 vDir;

    void main() {
      vec3 d = normalize(vDir);
      float y = clamp(d.y, -1.0, 1.0);
      float t = pow(clamp(y, 0.0, 1.0), 0.5);

      vec3 horizon = vec3(0.82, 0.90, 0.96);
      vec3 zenith = vec3(0.16, 0.42, 0.78);
      vec3 col = mix(horizon, zenith, t);

      float below = smoothstep(0.0, -0.4, y);
      col = mix(col, vec3(0.48, 0.55, 0.60), below);

      vec3 sd = normalize(uSunDir);
      float s = max(dot(d, sd), 0.0);
      col += vec3(1.0, 0.72, 0.42) * pow(s, 900.0) * 4.0;
      col += vec3(1.0, 0.68, 0.36) * pow(s, 14.0) * 0.28;

      float space = smoothstep(20000.0, 100000.0, uAlt);
      col = mix(col, vec3(0.003, 0.005, 0.010), space);

      gl_FragColor = vec4(col, 1.0);
    }
  `,
});
const sky = new THREE.Mesh(skyGeometry, skyMaterial);
sky.frustumCulled = false;
sky.renderOrder = -10;
scene.add(sky);

const STAR_COUNT = 1400;
const starPositions = new Float32Array(STAR_COUNT * 3);
for (let i = 0; i < STAR_COUNT; i++) {
  const theta = Math.random() * Math.PI * 2;
  const cosPhi = Math.random() * 2 - 1;
  const sinPhi = Math.sqrt(1 - cosPhi * cosPhi);
  const r = 500_000;
  starPositions[i * 3] = Math.cos(theta) * sinPhi * r;
  starPositions[i * 3 + 1] = cosPhi * r;
  starPositions[i * 3 + 2] = Math.sin(theta) * sinPhi * r;
}
const starGeometry = new THREE.BufferGeometry();
starGeometry.setAttribute('position', new THREE.BufferAttribute(starPositions, 3));
const starMaterial = new THREE.PointsMaterial({
  color: 0xffffff,
  size: 2.4,
  sizeAttenuation: false,
  transparent: true,
  opacity: 0,
  depthWrite: false,
  map: makeStarTexture(),
  alphaTest: 0.02,
  fog: false,
});
const stars = new THREE.Points(starGeometry, starMaterial);
stars.frustumCulled = false;
scene.add(stars);

/* =====================================================================
   GROUND, OCEAN, COAST, ROADS, BUILDINGS, VEGETATION
   ===================================================================== */

const landTexture = makeGroundTexture();
const landMaterial = new THREE.MeshStandardMaterial({
  map: landTexture,
  roughness: 0.98,
  metalness: 0,
});
const land = new THREE.Mesh(new THREE.PlaneGeometry(6000, 2400), landMaterial);
land.rotation.x = -Math.PI / 2;
land.position.set(0, 0, 0);
land.receiveShadow = true;
scene.add(land);

const beachMaterial = new THREE.MeshStandardMaterial({
  color: 0xc7b68f,
  roughness: 1,
});
const beach = new THREE.Mesh(new THREE.PlaneGeometry(6000, 70), beachMaterial);
beach.rotation.x = -Math.PI / 2;
beach.position.set(0, 0.02, -1180);
beach.receiveShadow = true;
scene.add(beach);

const oceanMaterial = new THREE.MeshStandardMaterial({
  color: 0x1b4b69,
  roughness: 0.2,
  metalness: 0.55,
});
const ocean = new THREE.Mesh(new THREE.PlaneGeometry(200000, 200000), oceanMaterial);
ocean.rotation.x = -Math.PI / 2;
ocean.position.set(0, -0.4, -100000);
ocean.receiveShadow = true;
scene.add(ocean);

const roadMaterial = new THREE.MeshStandardMaterial({
  color: 0x353638,
  roughness: 0.95,
});
const roadA = new THREE.Mesh(new THREE.PlaneGeometry(6000, 18), roadMaterial);
roadA.rotation.x = -Math.PI / 2;
roadA.position.set(0, 0.08, 220);
roadA.receiveShadow = true;
scene.add(roadA);

const roadB = new THREE.Mesh(new THREE.PlaneGeometry(16, 260), roadMaterial);
roadB.rotation.x = -Math.PI / 2;
roadB.position.set(-170, 0.08, 100);
roadB.receiveShadow = true;
scene.add(roadB);

const buildingMaterial = new THREE.MeshStandardMaterial({
  color: 0xc9c6bc,
  roughness: 0.82,
});
const roofMaterial = new THREE.MeshStandardMaterial({
  color: 0x818385,
  roughness: 0.7,
});

function addBox(
  parent: THREE.Object3D,
  w: number,
  h: number,
  d: number,
  x: number,
  y: number,
  z: number,
  mat: THREE.Material,
  shadow = true,
): THREE.Mesh {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  mesh.position.set(x, y, z);
  mesh.castShadow = shadow;
  mesh.receiveShadow = shadow;
  parent.add(mesh);
  return mesh;
}

const buildingSpecs: Array<[number, number, number, number]> = [
  [180, 330, 60, 12],
  [-260, 440, 80, 10],
  [340, -520, 70, 9],
  [-190, -390, 55, 8],
  [520, 190, 90, 15],
  [-430, 610, 75, 11],
  [60, 760, 120, 18],
  [-620, -260, 90, 13],
];

for (const [x, z, w, h] of buildingSpecs) {
  const depth = w * 0.7;
  addBox(scene, w, h, depth, x, h / 2, z, buildingMaterial);
  addBox(scene, w + 1, 0.7, depth + 1, x, h + 0.35, z, roofMaterial);
}

const bushGeometry = new THREE.IcosahedronGeometry(1.8, 1);
const bushMaterial = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  roughness: 0.95,
  metalness: 0,
});
const bushCount = 450;
const bushes = new THREE.InstancedMesh(bushGeometry, bushMaterial, bushCount);
const dummy = new THREE.Object3D();
const bushColor = new THREE.Color();

for (let i = 0; i < bushCount; i++) {
  let x = 0;
  let z = 0;
  do {
    x = (Math.random() - 0.5) * 4800;
    z = -1100 + Math.random() * 2200;
  } while (Math.hypot(x, z) < 145);

  const s = 0.6 + Math.random() * 2.4;
  dummy.position.set(x, s * 0.45, z);
  dummy.scale.set(s, s * 0.55, s);
  dummy.rotation.y = Math.random() * Math.PI;
  dummy.updateMatrix();
  bushes.setMatrixAt(i, dummy.matrix);

  bushColor.setHSL(0.23 + Math.random() * 0.1, 0.4, 0.16 + Math.random() * 0.14);
  bushes.setColorAt(i, bushColor);
}
bushes.instanceMatrix.needsUpdate = true;
if (bushes.instanceColor) bushes.instanceColor.needsUpdate = true;
bushes.receiveShadow = true;
scene.add(bushes);

/* =====================================================================
   LAUNCH PAD + TOWERS
   ===================================================================== */

const padGroup = new THREE.Group();
scene.add(padGroup);

const concreteMaterial = new THREE.MeshStandardMaterial({
  map: makeConcreteTexture(),
  roughness: 0.95,
  metalness: 0,
});

const slab = new THREE.Mesh(new THREE.BoxGeometry(120, 2, 120), concreteMaterial);
slab.position.set(0, 1, 0);
slab.castShadow = true;
slab.receiveShadow = true;
padGroup.add(slab);

const trenchMaterial = new THREE.MeshStandardMaterial({
  color: 0x28282b,
  roughness: 0.9,
});
const trench = new THREE.Mesh(new THREE.BoxGeometry(20, 0.5, 120), trenchMaterial);
trench.position.set(0, 2.0, 0);
trench.receiveShadow = true;
padGroup.add(trench);

addBox(padGroup, 22, 4, 10, 0, 4, 57, trenchMaterial);
addBox(padGroup, 22, 4, 10, 0, 4, -57, trenchMaterial);

const clampMaterial = new THREE.MeshStandardMaterial({
  color: 0x3b3f45,
  roughness: 0.45,
  metalness: 0.75,
});
for (const cx of [-2.4, 2.4]) {
  for (const cz of [-2.4, 2.4]) {
    addBox(padGroup, 1.2, 2.4, 1.2, cx, 3.2, cz, clampMaterial);
  }
}

function buildLattice(height: number, width: number, mat: THREE.Material): THREE.Group {
  const g = new THREE.Group();
  const half = width / 2;
  const levels = Math.max(2, Math.round(height / 7));
  const dy = height / levels;

  for (const x of [-half, half]) {
    for (const z of [-half, half]) {
      addBox(g, 0.5, height, 0.5, x, height / 2, z, mat);
    }
  }

  for (let i = 1; i <= levels; i++) {
    const y = i * dy;
    addBox(g, width, 0.22, 0.22, 0, y, -half, mat, false);
    addBox(g, width, 0.22, 0.22, 0, y, half, mat, false);
    addBox(g, 0.22, 0.22, width, -half, y, 0, mat, false);
    addBox(g, 0.22, 0.22, width, half, y, 0, mat, false);
  }

  const len = Math.hypot(width, dy);
  const ang = Math.atan2(dy, width);
  for (let i = 0; i < levels; i++) {
    const y = (i + 0.5) * dy;
    const a = addBox(g, len, 0.18, 0.18, 0, y, -half, mat, false);
    a.rotation.z = i % 2 === 0 ? ang : -ang;
    const b = addBox(g, len, 0.18, 0.18, 0, y, half, mat, false);
    b.rotation.z = i % 2 === 0 ? -ang : ang;
  }

  return g;
}

const towerMaterial = new THREE.MeshStandardMaterial({
  color: 0x8c9097,
  roughness: 0.55,
  metalness: 0.55,
});

const tower = buildLattice(80, 5, towerMaterial);
tower.position.set(11, PAD_TOP, 0);
scene.add(tower);

addBox(tower, 6, 5, 6, 0, 79, 0, towerMaterial);
addBox(scene, 11, 1.4, 1.2, 5.5, 46, 0, towerMaterial);

const mastPositions: Array<[number, number]> = [
  [82, -52],
  [-92, 25],
  [38, -96],
];
for (const [x, z] of mastPositions) {
  const mast = buildLattice(100, 3, towerMaterial);
  mast.position.set(x, 0, z);
  scene.add(mast);
}

/* =====================================================================
   ROCKET
   ===================================================================== */

const rocketGroup = new THREE.Group();
rocketGroup.position.set(0, PAD_TOP, 0);
scene.add(rocketGroup);

const whiteMaterial = new THREE.MeshStandardMaterial({
  color: 0xf3f2ed,
  roughness: 0.48,
  metalness: 0.05,
});
const bodyMaterial = new THREE.MeshStandardMaterial({
  map: makeRocketTexture(),
  roughness: 0.42,
  metalness: 0.08,
});
const darkMaterial = new THREE.MeshStandardMaterial({
  color: 0x2b2e33,
  roughness: 0.5,
  metalness: 0.55,
});
const metalMaterial = new THREE.MeshStandardMaterial({
  color: 0x6a6d73,
  roughness: 0.3,
  metalness: 0.9,
  emissive: 0x3a1a08,
  emissiveIntensity: 0,
});

function addCylinder(
  parent: THREE.Object3D,
  radius: number,
  height: number,
  y: number,
  mat: THREE.Material,
): THREE.Mesh {
  const mesh = new THREE.Mesh(
    new THREE.CylinderGeometry(radius, radius, height, 40, 1, false),
    mat,
  );
  mesh.position.y = y;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
  return mesh;
}

// Nine engine bells
for (let ix = -1; ix <= 1; ix++) {
  for (let iz = -1; iz <= 1; iz++) {
    const nozzle = new THREE.Mesh(
      new THREE.CylinderGeometry(0.28, 0.58, 1.6, 20, 1, true),
      metalMaterial,
    );
    nozzle.position.set(ix * 1.05, 0.8, iz * 1.05);
    nozzle.castShadow = true;
    rocketGroup.add(nozzle);
  }
}

addCylinder(rocketGroup, 1.85, 4.4, 3.8, metalMaterial); // engine bay
addCylinder(rocketGroup, 1.85, 38, 25, bodyMaterial);   // first stage
addCylinder(rocketGroup, 1.85, 4, 46, darkMaterial);    // interstage
addCylinder(rocketGroup, 1.85, 8, 52, whiteMaterial);   // second stage
addCylinder(rocketGroup, 1.85, 6, 59, whiteMaterial);   // fairing barrel

const nose = new THREE.Mesh(
  new THREE.ConeGeometry(1.85, 8, 40),
  whiteMaterial,
);
nose.position.y = 66;
nose.castShadow = true;
nose.receiveShadow = true;
rocketGroup.add(nose);

addBox(rocketGroup, 0.22, 38, 0.7, 1.92, 25, 0, whiteMaterial);

/* Flame / plume */
const flameTexture = makeFlameTexture();
const plumeGroup = new THREE.Group();
plumeGroup.position.y = 0.2;
rocketGroup.add(plumeGroup);

const outerFlameMaterial = new THREE.MeshBasicMaterial({
  map: flameTexture,
  transparent: true,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  side: THREE.DoubleSide,
  opacity: 0.9,
});
const outerFlame = new THREE.Mesh(
  new THREE.CylinderGeometry(1.6, 3.4, 30, 24, 1, true),
  outerFlameMaterial,
);
outerFlame.position.y = -15;
plumeGroup.add(outerFlame);

const innerFlameMaterial = new THREE.MeshBasicMaterial({
  map: flameTexture,
  transparent: true,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  side: THREE.DoubleSide,
  opacity: 0.95,
  color: 0xffffff,
});
const innerFlame = new THREE.Mesh(
  new THREE.CylinderGeometry(0.8, 1.9, 12, 20, 1, true),
  innerFlameMaterial,
);
innerFlame.position.y = -6;
plumeGroup.add(innerFlame);

const diamondMaterial = new THREE.MeshBasicMaterial({
  color: 0xfff6cf,
  transparent: true,
  opacity: 0.82,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
});
for (const y of [-4, -7, -11, -16]) {
  const diamond = new THREE.Mesh(new THREE.SphereGeometry(1.05, 12, 8), diamondMaterial);
  diamond.position.y = y;
  diamond.scale.set(1, 0.55, 1);
  plumeGroup.add(diamond);
}

const glowSpriteMaterial = new THREE.SpriteMaterial({
  map: makeGlowTexture(),
  color: 0xffd9a0,
  transparent: true,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  opacity: 0.9,
});
const glowSprite = new THREE.Sprite(glowSpriteMaterial);
glowSprite.position.y = -2.5;
glowSprite.scale.set(28, 28, 1);
rocketGroup.add(glowSprite);

const flameLight = new THREE.PointLight(0xffa855, 0, 900, 2);
flameLight.position.set(0, -6, 0);
rocketGroup.add(flameLight);

/* =====================================================================
   SMOKE / STEAM PARTICLES
   ===================================================================== */

const SMOKE_COUNT = 1100;
const smokePositions = new Float32Array(SMOKE_COUNT * 3);
const smokeSizes = new Float32Array(SMOKE_COUNT);
const smokeAlphas = new Float32Array(SMOKE_COUNT);

interface SmokeParticle {
  life: number;
  maxLife: number;
  vx: number;
  vy: number;
  vz: number;
  baseSize: number;
}

const smokeParticles: SmokeParticle[] = [];
for (let i = 0; i < SMOKE_COUNT; i++) {
  smokeParticles.push({
    life: 0,
    maxLife: 1,
    vx: 0,
    vy: 0,
    vz: 0,
    baseSize: 0,
  });
}

const smokeGeometry = new THREE.BufferGeometry();
const smokePosAttr = new THREE.BufferAttribute(smokePositions, 3);
const smokeSizeAttr = new THREE.BufferAttribute(smokeSizes, 1);
const smokeAlphaAttr = new THREE.BufferAttribute(smokeAlphas, 1);
smokeGeometry.setAttribute('position', smokePosAttr);
smokeGeometry.setAttribute('aSize', smokeSizeAttr);
smokeGeometry.setAttribute('aAlpha', smokeAlphaAttr);

const smokeMaterial = new THREE.ShaderMaterial({
  uniforms: {
    uMap: { value: makeSmokeTexture() },
    uColor: { value: new THREE.Color(0xd9dfe5) },
  },
  transparent: true,
  depthWrite: false,
  vertexShader: `
    attribute float aSize;
    attribute float aAlpha;
    varying float vAlpha;

    void main() {
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      gl_PointSize = clamp(aSize * 700.0 / max(-mv.z, 1.0), 1.0, 512.0);
      gl_Position = projectionMatrix * mv;
      vAlpha = aAlpha;
    }
  `,
  fragmentShader: `
    uniform sampler2D uMap;
    uniform vec3 uColor;
    varying float vAlpha;

    void main() {
      vec4 tex = texture2D(uMap, gl_PointCoord);
      float a = tex.a * vAlpha;
      if (a < 0.004) discard;
      gl_FragColor = vec4(uColor, a);
    }
  `,
});

const smokePoints = new THREE.Points(smokeGeometry, smokeMaterial);
smokePoints.frustumCulled = false;
smokePoints.renderOrder = 5;
scene.add(smokePoints);

let smokeCursor = 0;
let smokeAccumulator = 0;

function spawnSmoke(): void {
  let index = -1;
  for (let i = 0; i < SMOKE_COUNT; i++) {
    const j = (smokeCursor + i) % SMOKE_COUNT;
    if (smokeParticles[j].life <= 0) {
      index = j;
      smokeCursor = (j + 1) % SMOKE_COUNT;
      break;
    }
  }
  if (index < 0) return;

  const p = smokeParticles[index];
  const side = Math.random() < 0.5 ? -1 : 1;

  if (Math.random() < 0.72) {
    // Flame-trench exhaust rolling sideways
    smokePositions[index * 3] = (Math.random() - 0.5) * 22;
    smokePositions[index * 3 + 1] = 3.5;
    smokePositions[index * 3 + 2] = side * (52 + Math.random() * 10);
    p.vx = (Math.random() - 0.5) * 12;
    p.vy = 4 + Math.random() * 11;
    p.vz = side * (18 + Math.random() * 32);
    p.baseSize = 5 + Math.random() * 10;
    p.maxLife = 7 + Math.random() * 8;
  } else {
    // Steam around the rocket base
    smokePositions[index * 3] = (Math.random() - 0.5) * 16;
    smokePositions[index * 3 + 1] = 3 + Math.random() * 4;
    smokePositions[index * 3 + 2] = (Math.random() - 0.5) * 16;
    p.vx = (Math.random() - 0.5) * 16;
    p.vy = 7 + Math.random() * 15;
    p.vz = (Math.random() - 0.5) * 16;
    p.baseSize = 3 + Math.random() * 6;
    p.maxLife = 5 + Math.random() * 7;
  }

  p.life = 0.0001;
}

function updateSmoke(dt: number): void {
  const stepDt = Math.min(dt, 0.1);

  for (let i = 0; i < SMOKE_COUNT; i++) {
    const p = smokeParticles[i];
    if (p.life <= 0) {
      smokeSizes[i] = 0;
      smokeAlphas[i] = 0;
      continue;
    }

    p.life += stepDt;
    if (p.life >= p.maxLife) {
      p.life = 0;
      smokeSizes[i] = 0;
      smokeAlphas[i] = 0;
      continue;
    }

    const drag = Math.exp(-0.75 * stepDt);
    p.vx *= drag;
    p.vz *= drag;
    p.vy += 2.2 * stepDt;
    p.vy *= Math.exp(-0.25 * stepDt);

    smokePositions[i * 3] += p.vx * stepDt;
    smokePositions[i * 3 + 1] += p.vy * stepDt;
    smokePositions[i * 3 + 2] += p.vz * stepDt;

    if (smokePositions[i * 3 + 1] < 2) smokePositions[i * 3 + 1] = 2;

    const f = p.life / p.maxLife;
    smokeSizes[i] = p.baseSize * (0.6 + 2.8 * f);
    const fadeIn = Math.min(1, p.life / 0.25);
    const fadeOut = Math.min(1, (p.maxLife - p.life) / (p.maxLife * 0.45));
    smokeAlphas[i] = 0.42 * fadeIn * fadeOut;
  }

  smokePosAttr.needsUpdate = true;
  smokeSizeAttr.needsUpdate = true;
  smokeAlphaAttr.needsUpdate = true;
}

/* =====================================================================
   CONTRAIL
   ===================================================================== */

const MAX_TRAIL_POINTS = 20_000;
const trailPositions = new Float32Array(MAX_TRAIL_POINTS * 3);
const trailGeometry = new THREE.BufferGeometry();
const trailPosAttr = new THREE.BufferAttribute(trailPositions, 3);
trailGeometry.setAttribute('position', trailPosAttr);
const trailMaterial = new THREE.LineBasicMaterial({
  color: 0xf2f5ff,
  transparent: true,
  opacity: 0.55,
  depthWrite: false,
});
const trailLine = new THREE.Line(trailGeometry, trailMaterial);
trailLine.frustumCulled = false;
scene.add(trailLine);

function updateTrail(): void {
  const pts = rocketSim.trail;
  const count = pts.length;
  if (count === 0) {
    trailGeometry.setDrawRange(0, 0);
    return;
  }

  const stride = Math.max(1, Math.ceil(count / MAX_TRAIL_POINTS));
  let written = 0;
  for (let i = 0; i < count; i += stride) {
    const p = pts[i];
    trailPositions[written * 3] = p.x;
    trailPositions[written * 3 + 1] = p.y;
    trailPositions[written * 3 + 2] = p.z;
    written++;
  }

  const last = pts[count - 1];
  trailPositions[written * 3] = last.x;
  trailPositions[written * 3 + 1] = last.y;
  trailPositions[written * 3 + 2] = last.z;
  written++;

  trailGeometry.setDrawRange(0, written);
  trailPosAttr.needsUpdate = true;
}

/* =====================================================================
   CAMERA STATE
   ===================================================================== */

const padCameraPos = new THREE.Vector3(-68, 8, 96);
const padCameraTarget = new THREE.Vector3(0, 38, 0);
const chaseOffset = new THREE.Vector3(-46, 20, 74);

const cameraPosition = new THREE.Vector3().copy(padCameraPos);
const cameraTarget = new THREE.Vector3().copy(padCameraTarget);
let chaseBlend = 0;

camera.position.copy(cameraPosition);
camera.lookAt(cameraTarget);

/* =====================================================================
   OVERLAY / CONTROLS
   ===================================================================== */

const hud = document.createElement('div');
hud.style.position = 'fixed';
hud.style.left = '14px';
hud.style.top = '14px';
hud.style.padding = '10px 13px';
hud.style.background = 'rgba(4,10,18,0.55)';
hud.style.color = '#d8e8f7';
hud.style.font = '13px/1.55 ui-monospace, SFMono-Regular, Menlo, monospace';
hud.style.borderRadius = '8px';
hud.style.pointerEvents = 'none';
hud.style.whiteSpace = 'pre';
hud.style.textShadow = '0 1px 2px rgba(0,0,0,0.8)';
hud.style.backdropFilter = 'blur(4px)';
document.body.appendChild(hud);

const controls = document.createElement('div');
controls.style.position = 'fixed';
controls.style.left = '14px';
controls.style.bottom = '14px';
controls.style.display = 'flex';
controls.style.gap = '8px';
controls.style.pointerEvents = 'auto';
document.body.appendChild(controls);

const speedButtons: HTMLButtonElement[] = [];
for (const v of [1, 10, 30]) {
  const button = document.createElement('button');
  button.textContent = `x${v}`;
  button.style.padding = '6px 12px';
  button.style.borderRadius = '6px';
  button.style.border = '1px solid rgba(210,230,255,0.5)';
  button.style.background = 'rgba(10,22,38,0.7)';
  button.style.color = '#d8e8f7';
  button.style.font = '12px ui-monospace, monospace';
  button.style.cursor = 'pointer';
  button.addEventListener('click', () => {
    userSpeed = v;
  });
  controls.appendChild(button);
  speedButtons.push(button);
}

window.addEventListener('keydown', (event: KeyboardEvent) => {
  if (event.key === '1') {
    userSpeed = 1;
  } else if (event.key === '2') {
    userSpeed = 10;
  } else if (event.key === '3') {
    userSpeed = 30;
  } else if (event.key === 'p' || event.key === ' ') {
    rocketSim.paused = !rocketSim.paused;
    event.preventDefault();
  }
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);
});

/* =====================================================================
   ANIMATION LOOP
   ===================================================================== */

const clock = new THREE.Clock();
let readySet = false;

function updateHud(): void {
  const s = rocketSim.state();
  const speed = s.speed;
  hud.textContent =
    `T+ ${s.t.toFixed(1)} s\n` +
    `ALT ${(s.alt / 1000).toFixed(2)} km\n` +
    `VEL ${s.vel.toFixed(0)} m/s\n` +
    `SPEED x${speed}` +
    (rocketSim.paused ? '\nPAUSED' : '');

  for (let i = 0; i < speedButtons.length; i++) {
    speedButtons[i].style.opacity = speed === [1, 10, 30][i] ? '1' : '0.55';
  }
}

rocketSim.reset();

renderer.setAnimationLoop(() => {
  const dtRaw = clock.getDelta();
  const time = clock.elapsedTime;
  const dt = Math.min(dtRaw, 1 / 30);

  if (!rocketSim.paused) {
    rocketSim.step(dt * rocketSim.state().speed);
  }

  const s = rocketSim.state();
  const burning = s.t < BURN_TIME;

  // Rocket body follows the integrated physics.
  rocketGroup.position.set(horiz, PAD_TOP + s.alt, 0);
  rocketGroup.rotation.z = -s.pitch;

  // Plume
  const altitudeFactor = Math.min(s.alt / 60_000, 1);
  const plumeLength = burning ? 0.45 + altitudeFactor * 5.5 : 0;
  const plumeWidth = burning ? 1 + altitudeFactor * 1.8 : 0;

  const flicker =
    0.78 +
    0.16 * Math.sin(time * 37.0) +
    0.06 * Math.sin(time * 83.0 + 1.3);

  plumeGroup.visible = burning;
  plumeGroup.scale.set(plumeWidth, plumeLength, plumeWidth);
  outerFlameMaterial.opacity = burning ? 0.82 * flicker : 0;
  innerFlameMaterial.opacity = burning ? 0.96 * flicker : 0;
  diamondMaterial.opacity = burning ? 0.75 * flicker : 0;
  glowSpriteMaterial.opacity = burning ? 0.9 * flicker : 0;
  glowSprite.scale.setScalar(26 + 7 * flicker);
  metalMaterial.emissiveIntensity = burning ? 0.45 : 0;
  flameLight.intensity = burning ? 230_000 * flicker : 0;

  // Steam / smoke billowing from the flame trench.
  if (burning && s.alt < 650 && s.t < 60) {
    smokeAccumulator += dtRaw * 110;
    while (smokeAccumulator >= 1) {
      spawnSmoke();
      smokeAccumulator -= 1;
    }
  }
  updateSmoke(dtRaw);

  // Contrail.
  updateTrail();

  // Camera: low pad camera for liftoff, then a chase camera within ~100 m.
  const centerX = rocketGroup.position.x + Math.sin(s.pitch) * 35;
  const centerY = rocketGroup.position.y + Math.cos(s.pitch) * 35;
  const centerZ = 0;

  const targetBlend = s.alt > 90 ? 1 : 0;
  chaseBlend += (targetBlend - chaseBlend) * (1 - Math.exp(-3.0 * dtRaw));

  const padCam = padCameraPos;
  const chaseCamX = centerX + chaseOffset.x;
  const chaseCamY = centerY + chaseOffset.y;
  const chaseCamZ = centerZ + chaseOffset.z;

  const desiredX = padCam.x + (chaseCamX - padCam.x) * chaseBlend;
  const desiredY = padCam.y + (chaseCamY - padCam.y) * chaseBlend;
  const desiredZ = padCam.z + (chaseCamZ - padCam.z) * chaseBlend;

  cameraPosition.set(desiredX, desiredY, desiredZ);

  const desiredTargetX = padCameraTarget.x + (centerX - padCameraTarget.x) * chaseBlend;
  const desiredTargetY = padCameraTarget.y + (centerY - padCameraTarget.y) * chaseBlend;
  const desiredTargetZ = padCameraTarget.z + (centerZ - padCameraTarget.z) * chaseBlend;

  const targetLerp = 1 - Math.exp(-12.0 * dtRaw);
  cameraTarget.lerp(new THREE.Vector3(desiredTargetX, desiredTargetY, desiredTargetZ), targetLerp);

  camera.position.copy(cameraPosition);
  camera.lookAt(cameraTarget);

  // Sky is centered on the camera; its colour is driven by rocket altitude.
  sky.position.copy(camera.position);
  skyMaterial.uniforms.uAlt.value = s.alt;

  // Stars appear above roughly 70 km and are clear above 100 km.
  starMaterial.opacity = Math.min(
    1,
    Math.max(0, THREE.MathUtils.smoothstep(s.alt, 50_000, 100_000)),
  );

  // Aerial perspective fades away as the air thins.
  if (scene.fog instanceof THREE.FogExp2) {
    scene.fog.density = 0.00045 * Math.max(0, 1 - s.alt / 30_000);
  }

  updateHud();
  composer.render();

  if (!readySet) {
    readySet = true;
    (window as any).__ready = true;
  }
});
```