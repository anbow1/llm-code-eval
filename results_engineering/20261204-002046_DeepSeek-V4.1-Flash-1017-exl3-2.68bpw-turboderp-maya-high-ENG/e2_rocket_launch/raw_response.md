```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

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
  velH: number;
  velocity: number;
  downrange: number;
}

interface RocketSim {
  reset(): void;
  step(dt: number): void;
  state(): RocketState;
  trail: TrailPoint[];
  paused: boolean;
}

const g0 = 9.81;
const R_EARTH = 6_371_000;
const M0 = 550_000;
const M_DRY = 220_000;
const BURN_TIME = 200;
const T0 = 1.3 * M0 * g0;
const PAD_TOP = 1.0;

let simT = 0;
let simAlt = 0;
let simVY = 0;
let simVX = 0;
let simX = 0;
let simAcc = 0;
let simPitch = 0;

let viewerSpeed: number | null = null;
let pausedFlag = false;
let snapCamera = false;

const rocketTrail: TrailPoint[] = [];
const rocketTrailTimes: number[] = [];

function massAt(t: number): number {
  if (t <= 0) return M0;
  if (t >= BURN_TIME) return M_DRY;
  return M0 + (M_DRY - M0) * (t / BURN_TIME);
}

function thrustAt(t: number, m: number): number {
  if (t >= BURN_TIME || t < 0) return 0;
  return Math.min(T0, 3 * m * g0);
}

function pitchAt(t: number): number {
  if (t <= 10) return 0;
  if (t >= 150) return 0.5;
  const u = (t - 10) / 140;
  return 0.5 * u * u * (3 - 2 * u);
}

function gravityAt(h: number): number {
  const r = R_EARTH / (R_EARTH + Math.max(0, h));
  return g0 * r * r;
}

function currentPlaybackSpeed(): number {
  if (viewerSpeed !== null) return viewerSpeed;
  return simT < 10 ? 1 : 10;
}

function getState(): RocketState {
  const velocity = Math.hypot(simVY, simVX);
  return {
    t: simT,
    alt: simAlt,
    vel: simVY,
    acc: simAcc,
    pitch: simPitch,
    speed: currentPlaybackSpeed(),
    velH: simVX,
    velocity,
    downrange: simX,
  };
}

function resetSim(): void {
  simT = 0;
  simAlt = 0;
  simVY = 0;
  simVX = 0;
  simX = 0;
  simAcc = 0;
  simPitch = 0;
  viewerSpeed = null;
  rocketTrail.length = 0;
  rocketTrailTimes.length = 0;
  snapCamera = true;
}

function stepSim(dt: number): void {
  if (!Number.isFinite(dt) || dt <= 0) {
    const cx = simX + Math.sin(simPitch) * 35;
    const cy = PAD_TOP + simAlt + Math.cos(simPitch) * 35;
    rocketTrail.push({ x: cx, y: cy, z: 0 });
    rocketTrailTimes.push(simT);
    return;
  }

  let remaining = Math.min(dt, 1_000_000);
  let guard = 0;

  while (remaining > 1e-7 && guard < 200_000) {
    const h = Math.min(0.02, remaining);
    const tm = simT + h * 0.5;
    const m = massAt(tm);
    const thrust = thrustAt(tm, m);
    const p = pitchAt(tm);
    const gl = gravityAt(simAlt);

    const aV = (thrust / m) * Math.cos(p) - gl;
    const aH = (thrust / m) * Math.sin(p);

    simVY += aV * h;
    simVX += aH * h;
    simAlt += simVY * h;
    simX += simVX * h;

    if (simAlt < 0) {
      simAlt = 0;
      if (simVY < 0) simVY = 0;
    }

    simT += h;
    simAcc = aV;
    simPitch = pitchAt(simT);
    remaining -= h;
    guard++;
  }

  const cx = simX + Math.sin(simPitch) * 35;
  const cy = PAD_TOP + simAlt + Math.cos(simPitch) * 35;
  rocketTrail.push({ x: cx, y: cy, z: 0 });
  rocketTrailTimes.push(simT);
}

const rocketSim: RocketSim = {
  reset: resetSim,
  step: stepSim,
  state: getState,
  trail: rocketTrail,
  get paused(): boolean {
    return pausedFlag;
  },
  set paused(v: boolean) {
    pausedFlag = v;
  },
};

(window as any).__rocket = rocketSim;

function makeCanvasTexture(
  w: number,
  h: number,
  draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void
): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas is not available');
  draw(ctx, w, h);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.anisotropy = 4;
  return tex;
}

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - edge0) / (edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#000';

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  logarithmicDepthBuffer: true,
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const groundFogColor = new THREE.Color(0xcfe0ea);
const spaceFogColor = new THREE.Color(0x000000);
scene.fog = new THREE.FogExp2(groundFogColor.getHex(), 0.00011);

const camera = new THREE.PerspectiveCamera(
  50,
  window.innerWidth / window.innerHeight,
  1,
  30_000_000
);
camera.position.set(38, 5, 62);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

const sunDir = new THREE.Vector3(0.45, 0.62, 0.3).normalize();

const sun = new THREE.DirectionalLight(0xfff4e6, 3.2);
sun.position.copy(sunDir).multiplyScalar(900);
sun.target.position.set(0, 0, 0);
scene.add(sun.target);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
const shadowCam = sun.shadow.camera as THREE.OrthographicCamera;
shadowCam.left = -300;
shadowCam.right = 300;
shadowCam.top = 300;
shadowCam.bottom = -300;
shadowCam.near = 1;
shadowCam.far = 1500;
scene.add(sun);

const hemi = new THREE.HemisphereLight(0xbfd8ff, 0x3a4a2a, 0.7);
scene.add(hemi);

const skyUniforms = {
  uSunDir: { value: sunDir.clone() },
  uAlt: { value: 0 },
};

const skyMat = new THREE.ShaderMaterial({
  uniforms: skyUniforms,
  side: THREE.BackSide,
  depthWrite: false,
  vertexShader: `
    varying vec3 vDir;
    void main() {
      vDir = normalize(position);
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    uniform vec3 uSunDir;
    uniform float uAlt;
    varying vec3 vDir;
    void main() {
      vec3 dir = normalize(vDir);
      float altF = clamp(uAlt / 100000.0, 0.0, 1.0);
      float y = dir.y;

      vec3 horizon = vec3(0.70, 0.82, 0.92);
      vec3 zenith = vec3(0.10, 0.32, 0.68);
      vec3 ground = vec3(0.80, 0.84, 0.80);

      float up = clamp(y, 0.0, 1.0);
      vec3 col = mix(horizon, zenith, pow(up, 0.45));
      col = mix(ground, col, smoothstep(-0.25, 0.02, y));

      float spaceMix = smoothstep(0.0, 1.0, altF);
      col = mix(col, vec3(0.0), spaceMix);

      float sun = max(dot(dir, normalize(uSunDir)), 0.0);
      col += vec3(1.0, 0.85, 0.65) * pow(sun, 600.0) * (1.0 - spaceMix * 0.85);
      col += vec3(1.0, 0.72, 0.45) * pow(sun, 8.0) * 0.05 * (1.0 - spaceMix);

      gl_FragColor = vec4(col, 1.0);
    }
  `,
});

const sky = new THREE.Mesh(
  new THREE.SphereGeometry(12_000_000, 32, 16),
  skyMat
);
sky.renderOrder = -1000;
scene.add(sky);

const starCount = 2500;
const starPositions = new Float32Array(starCount * 3);
for (let i = 0; i < starCount; i++) {
  const u = Math.random() * 2 - 1;
  const theta = Math.random() * Math.PI * 2;
  const r = Math.sqrt(1 - u * u);
  const radius = 9_000_000;
  starPositions[i * 3] = Math.cos(theta) * r * radius;
  starPositions[i * 3 + 1] = u * radius;
  starPositions[i * 3 + 2] = Math.sin(theta) * r * radius;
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
  fog: false,
});
const stars = new THREE.Points(starGeo, starMat);
scene.add(stars);

const earthTex = makeCanvasTexture(2048, 1024, (ctx, w, h) => {
  const grad = ctx.createLinearGradient(0, 0, 0, h);
  grad.addColorStop(0, '#092a4a');
  grad.addColorStop(0.45, '#17688b');
  grad.addColorStop(1, '#092a4a');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, w, h);

  for (let i = 0; i < 42; i++) {
    const x = Math.random() * w;
    const y = h * 0.12 + Math.random() * h * 0.76;
    const rx = 25 + Math.random() * 190;
    const ry = 18 + Math.random() * 100;
    const r = 35 + Math.random() * 70;
    const g = 70 + Math.random() * 90;
    const b = 35 + Math.random() * 45;
    ctx.fillStyle = `rgba(${r | 0}, ${g | 0}, ${b | 0}, 0.82)`;
    ctx.beginPath();
    ctx.ellipse(x, y, rx, ry, Math.random() * Math.PI, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.globalAlpha = 0.22;
  for (let i = 0; i < 240; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    const rx = 20 + Math.random() * 120;
    const ry = 8 + Math.random() * 35;
    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.ellipse(x, y, rx, ry, Math.random() * Math.PI, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.globalAlpha = 1;
});
earthTex.wrapS = THREE.RepeatWrapping;
earthTex.wrapT = THREE.ClampToEdgeWrapping;

const earthMat = new THREE.MeshStandardMaterial({
  map: earthTex,
  roughness: 1,
  metalness: 0,
});
const earth = new THREE.Mesh(
  new THREE.SphereGeometry(R_EARTH, 64, 32),
  earthMat
);
earth.position.y = -R_EARTH;
earth.castShadow = false;
earth.receiveShadow = false;
earth.visible = false;
scene.add(earth);

const groundTex = makeCanvasTexture(512, 512, (ctx, w, h) => {
  ctx.fillStyle = '#3e5b2e';
  ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 9000; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    const r = 40 + Math.random() * 60;
    const g = 70 + Math.random() * 90;
    const b = 30 + Math.random() * 40;
    ctx.fillStyle = `rgb(${r | 0},${g | 0},${b | 0})`;
    ctx.fillRect(x, y, 1 + Math.random() * 2, 1 + Math.random() * 2);
  }
  for (let i = 0; i < 260; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    const r = 18 + Math.random() * 38;
    ctx.fillStyle = `rgba(${35 + Math.random() * 30 | 0}, ${
      55 + Math.random() * 45 | 0
    }, ${25 + Math.random() * 25 | 0}, 0.55)`;
    ctx.beginPath();
    ctx.ellipse(x, y, r, r * 0.55, 0, 0, Math.PI * 2);
    ctx.fill();
  }
});
groundTex.repeat.set(110, 110);

const oceanTex = makeCanvasTexture(512, 512, (ctx, w, h) => {
  ctx.fillStyle = '#123a52';
  ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 600; i++) {
    const y = Math.random() * h;
    ctx.strokeStyle = `rgba(${70 + Math.random() * 80 | 0}, ${
      120 + Math.random() * 80 | 0
    }, ${150 + Math.random() * 60 | 0}, 0.25)`;
    ctx.lineWidth = 1 + Math.random() * 3;
    ctx.beginPath();
    ctx.moveTo(Math.random() * w, y);
    ctx.lineTo(Math.random() * w, y + (Math.random() - 0.5) * 8);
    ctx.stroke();
  }
});
oceanTex.repeat.set(160, 160);

const localGroundGroup = new THREE.Group();
scene.add(localGroundGroup);

const landMat = new THREE.MeshStandardMaterial({
  map: groundTex,
  color: 0xffffff,
  roughness: 1,
  metalness: 0,
});
const land = new THREE.Mesh(new THREE.PlaneGeometry(30_000, 30_000), landMat);
land.rotation.x = -Math.PI / 2;
land.position.set(0, 0, 13_000);
land.receiveShadow = true;
localGroundGroup.add(land);

const oceanMat = new THREE.MeshStandardMaterial({
  map: oceanTex,
  color: 0x1a4b63,
  roughness: 0.24,
  metalness: 0.12,
});
const ocean = new THREE.Mesh(new THREE.PlaneGeometry(120_000, 120_000), oceanMat);
ocean.rotation.x = -Math.PI / 2;
ocean.position.set(0, -1.5, 0);
localGroundGroup.add(ocean);

const padTex = makeCanvasTexture(512, 512, (ctx, w, h) => {
  ctx.fillStyle = '#8b8d88';
  ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 8000; i++) {
    const x = Math.random() * w;
    const y = Math.random() * h;
    const v = 90 + Math.random() * 80;
    ctx.fillStyle = `rgba(${v | 0},${v | 0},${v | 0},${
      0.08 + Math.random() * 0.22
    })`;
    ctx.fillRect(x, y, 1 + Math.random() * 3, 1 + Math.random() * 3);
  }
  ctx.strokeStyle = 'rgba(50,50,48,0.28)';
  ctx.lineWidth = 1;
  for (let i = 0; i < 18; i++) {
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
});
padTex.repeat.set(8, 8);

const padMat = new THREE.MeshStandardMaterial({
  map: padTex,
  color: 0xffffff,
  roughness: 0.9,
  metalness: 0.02,
});
const pad = new THREE.Mesh(new THREE.BoxGeometry(140, 2, 140), padMat);
pad.position.y = 0;
pad.receiveShadow = true;
pad.castShadow = true;
localGroundGroup.add(pad);

const trench = new THREE.Mesh(
  new THREE.BoxGeometry(60, 1.2, 16),
  new THREE.MeshStandardMaterial({ color: 0x080808, roughness: 1 })
);
trench.position.y = 0.35;
trench.receiveShadow = true;
localGroundGroup.add(trench);

const trenchGlowMat = new THREE.MeshBasicMaterial({
  color: 0xffaa33,
  transparent: true,
  opacity: 0,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
});
const trenchGlow = new THREE.Mesh(new THREE.PlaneGeometry(56, 12), trenchGlowMat);
trenchGlow.rotation.x = -Math.PI / 2;
trenchGlow.position.y = 0.96;
localGroundGroup.add(trenchGlow);

const mountMat = new THREE.MeshStandardMaterial({
  color: 0x2d3033,
  roughness: 0.55,
  metalness: 0.7,
});
const mount = new THREE.Mesh(new THREE.BoxGeometry(8, 0.8, 8), mountMat);
mount.position.y = 0.6;
mount.castShadow = true;
mount.receiveShadow = true;
localGroundGroup.add(mount);

const towerMat = new THREE.MeshStandardMaterial({
  color: 0x3b3f44,
  roughness: 0.65,
  metalness: 0.55,
});
const mastMat = new THREE.MeshStandardMaterial({
  color: 0x4a4d50,
  roughness: 0.7,
  metalness: 0.45,
});

function addStrut(
  parent: THREE.Object3D,
  a: THREE.Vector3,
  b: THREE.Vector3,
  radius: number,
  mat: THREE.Material
): void {
  const dir = b.clone().sub(a);
  const len = dir.length();
  if (len < 1e-5) return;
  const geo = new THREE.CylinderGeometry(radius, radius, len, 6);
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.copy(a).add(b).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(
    new THREE.Vector3(0, 1, 0),
    dir.normalize()
  );
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
}

function buildLatticeTower(
  width: number,
  height: number,
  levelStep: number,
  radius: number,
  mat: THREE.Material
): THREE.Group {
  const g = new THREE.Group();
  const hw = width / 2;
  const corners = [
    new THREE.Vector3(-hw, 0, -hw),
    new THREE.Vector3(hw, 0, -hw),
    new THREE.Vector3(hw, 0, hw),
    new THREE.Vector3(-hw, 0, hw),
  ];

  for (const c of corners) {
    addStrut(g, c.clone(), c.clone().setY(height), radius, mat);
  }

  for (let y = 0; y <= height; y += levelStep) {
    const yNext = Math.min(y + levelStep, height);
    for (let i = 0; i < 4; i++) {
      const a = corners[i].clone().setY(y);
      const b = corners[(i + 1) % 4].clone().setY(y);
      addStrut(g, a, b, radius * 0.8, mat);
      if (yNext > y) {
        const c = corners[(i + 1) % 4].clone().setY(yNext);
        addStrut(g, a, c, radius * 0.72, mat);
      }
    }
  }

  return g;
}

const tower = buildLatticeTower(8, 85, 5, 0.22, towerMat);
tower.position.set(-14, PAD_TOP, 0);
localGroundGroup.add(tower);

addStrut(
  localGroundGroup,
  new THREE.Vector3(-10, 56, 0),
  new THREE.Vector3(-2.2, 56, 0),
  0.3,
  towerMat
);

const mastPositions: [number, number][] = [
  [80, 60],
  [-80, 60],
  [80, -70],
  [-80, -70],
];
for (const [mx, mz] of mastPositions) {
  const mast = buildLatticeTower(3, 100, 10, 0.12, mastMat);
  mast.position.set(mx, 0, mz);
  const beacon = new THREE.Mesh(
    new THREE.SphereGeometry(0.8, 8, 8),
    new THREE.MeshBasicMaterial({ color: 0xff2200 })
  );
  beacon.position.y = 100;
  mast.add(beacon);
  localGroundGroup.add(mast);
}

const roadMat = new THREE.MeshStandardMaterial({
  color: 0x242526,
  roughness: 1,
  metalness: 0,
});
const road1 = new THREE.Mesh(new THREE.PlaneGeometry(6000, 12), roadMat);
road1.rotation.x = -Math.PI / 2;
road1.position.set(0, 0.04, 620);
road1.receiveShadow = true;
localGroundGroup.add(road1);

const road2 = new THREE.Mesh(new THREE.PlaneGeometry(12, 6000), roadMat);
road2.rotation.x = -Math.PI / 2;
road2.position.set(920, 0.04, 2500);
road2.receiveShadow = true;
localGroundGroup.add(road2);

const buildingSpots: [number, number, number, number, number][] = [
  [420, 900, 34, 22, 9],
  [-650, 1200, 46, 28, 12],
  [980, 1700, 28, 30, 7],
  [-1200, 2100, 55, 22, 11],
  [1500, 2700, 40, 34, 8],
  [-1900, 3000, 60, 35, 14],
  [2400, 3800, 50, 40, 10],
  [-2600, 4200, 65, 38, 12],
  [600, 3300, 30, 24, 6],
  [-450, 2600, 38, 20, 8],
];

for (const [bx, bz, bw, bd, bh] of buildingSpots) {
  const bMat = new THREE.MeshStandardMaterial({
    color: new THREE.Color().setHSL(0.08, 0.02, 0.42 + Math.random() * 0.2),
    roughness: 0.8,
    metalness: 0.15,
  });
  const building = new THREE.Mesh(new THREE.BoxGeometry(bw, bh, bd), bMat);
  building.position.set(bx, bh / 2, bz);
  building.castShadow = true;
  building.receiveShadow = true;
  localGroundGroup.add(building);
}

const bushGeo = new THREE.DodecahedronGeometry(1.5, 0);
const bushMat = new THREE.MeshStandardMaterial({
  color: 0x385b29,
  roughness: 1,
  metalness: 0,
});
const bushCount = 260;
const bushes = new THREE.InstancedMesh(bushGeo, bushMat, bushCount);
const dummy = new THREE.Object3D();
for (let i = 0; i < bushCount; i++) {
  let x = 0;
  let z = 0;
  do {
    x = (Math.random() - 0.5) * 9000;
    z = -1500 + Math.random() * 7500;
  } while (Math.hypot(x, z) < 130);
  const s = 0.45 + Math.random() * 1.4;
  dummy.position.set(x, 0.45 * s, z);
  dummy.scale.set(s, s * 0.65, s);
  dummy.rotation.y = Math.random() * Math.PI * 2;
  dummy.updateMatrix();
  bushes.setMatrixAt(i, dummy.matrix);
}
bushes.instanceMatrix.needsUpdate = true;
bushes.receiveShadow = true;
localGroundGroup.add(bushes);

const rocketGroup = new THREE.Group();
rocketGroup.position.set(0, PAD_TOP, 0);
scene.add(rocketGroup);

const whiteMat = new THREE.MeshStandardMaterial({
  color: 0xf3f2ee,
  roughness: 0.38,
  metalness: 0.05,
});
const fairingMat = new THREE.MeshStandardMaterial({
  color: 0xf8f8f4,
  roughness: 0.3,
  metalness: 0.05,
});
const darkMat = new THREE.MeshStandardMaterial({
  color: 0x1b1e21,
  roughness: 0.55,
  metalness: 0.45,
});
const metalMat = new THREE.MeshStandardMaterial({
  color: 0x5a5e62,
  roughness: 0.4,
  metalness: 0.8,
});
const nozzleMat = new THREE.MeshStandardMaterial({
  color: 0x25272a,
  roughness: 0.42,
  metalness: 0.85,
});

function addRocketMesh(
  geo: THREE.BufferGeometry,
  mat: THREE.Material,
  y: number
): THREE.Mesh {
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.y = y;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  rocketGroup.add(mesh);
  return mesh;
}

addRocketMesh(new THREE.CylinderGeometry(1.85, 1.85, 3.5, 32), darkMat, 1.75);
addRocketMesh(new THREE.CylinderGeometry(1.85, 1.85, 38.5, 32), whiteMat, 22.75);
addRocketMesh(new THREE.CylinderGeometry(1.85, 1.85, 6, 32), darkMat, 45);
addRocketMesh(new THREE.CylinderGeometry(1.85, 1.85, 14, 32), whiteMat, 55);
addRocketMesh(new THREE.CylinderGeometry(1.85, 1.85, 4, 32), fairingMat, 64);
addRocketMesh(new THREE.ConeGeometry(1.85, 4, 32), fairingMat, 68);

const nozzleGeo = new THREE.CylinderGeometry(0.18, 0.45, 1.2, 12, 1, true);
const nozzlePositions: [number, number][] = [[0, 0]];
for (let i = 0; i < 8; i++) {
  const a = (i / 8) * Math.PI * 2;
  nozzlePositions.push([Math.cos(a) * 1.05, Math.sin(a) * 1.05]);
}
for (const [nx, nz] of nozzlePositions) {
  const nozzle = new THREE.Mesh(nozzleGeo, nozzleMat);
  nozzle.position.set(nx, 0.6, nz);
  nozzle.castShadow = true;
  rocketGroup.add(nozzle);
}

const decalTex = makeCanvasTexture(512, 1024, (ctx, w, h) => {
  ctx.clearRect(0, 0, w, h);

  const fx = 48;
  const fy = 92;
  const fw = 220;
  const fh = 130;
  for (let i = 0; i < 13; i++) {
    ctx.fillStyle = i % 2 === 0 ? '#b22234' : '#ffffff';
    ctx.fillRect(fx, fy + (i * fh) / 13, fw, fh / 13);
  }
  ctx.fillStyle = '#3c3b6e';
  ctx.fillRect(fx, fy, fw * 0.42, fh * 0.54);
  ctx.fillStyle = '#ffffff';
  for (let i = 0; i < 5; i++) {
    for (let j = 0; j < 4; j++) {
      ctx.beginPath();
      ctx.arc(fx + 12 + i * 18, fy + 10 + j * 16, 3, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  ctx.fillStyle = '#111111';
  ctx.font = 'bold 86px sans-serif';
  ctx.fillText('FALCON', 42, 760);
  ctx.font = 'bold 58px sans-serif';
  ctx.fillText('9', 390, 760);
  ctx.font = 'bold 34px sans-serif';
  ctx.fillText('REUSABLE', 48, 850);
});
const decalMat = new THREE.MeshStandardMaterial({
  map: decalTex,
  transparent: true,
  alphaTest: 0.02,
  roughness: 0.5,
  metalness: 0.05,
  depthWrite: false,
  polygonOffset: true,
  polygonOffsetFactor: -1,
  polygonOffsetUnits: -1,
});

const decalFront = new THREE.Mesh(new THREE.PlaneGeometry(3.3, 7), decalMat);
decalFront.position.set(0, 25, 1.86);
rocketGroup.add(decalFront);

const decalBack = new THREE.Mesh(new THREE.PlaneGeometry(3.3, 7), decalMat);
decalBack.position.set(0, 25, -1.86);
decalBack.rotation.y = Math.PI;
rocketGroup.add(decalBack);

const plumeUniforms = {
  uTime: { value: 0 },
  uIntensity: { value: 1 },
};

const plumeMat = new THREE.ShaderMaterial({
  uniforms: plumeUniforms,
  transparent: true,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  side: THREE.DoubleSide,
  vertexShader: `
    varying vec3 vLocal;
    void main() {
      vLocal = position;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    uniform float uTime;
    uniform float uIntensity;
    varying vec3 vLocal;
    void main() {
      float t = clamp(vLocal.y + 0.5, 0.0, 1.0);
      float a = smoothstep(0.0, 0.78, t);
      float flick = 0.82 + 0.18 * sin(uTime * 37.0 + vLocal.x * 15.0 + vLocal.z * 11.0);
      vec3 col = mix(vec3(1.0, 0.22, 0.025), vec3(1.0, 0.93, 0.62), pow(t, 2.0));
      gl_FragColor = vec4(col * flick * uIntensity, a * 0.92);
    }
  `,
});

const plume = new THREE.Mesh(
  new THREE.CylinderGeometry(0.35, 2.6, 1, 24, 1, true),
  plumeMat
);
plume.renderOrder = 2;
rocketGroup.add(plume);

const innerPlume = new THREE.Mesh(
  new THREE.CylinderGeometry(0.16, 0.95, 1, 16, 1, true),
  new THREE.ShaderMaterial({
    uniforms: plumeUniforms,
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    side: THREE.DoubleSide,
    vertexShader: `
      varying vec3 vLocal;
      void main() {
        vLocal = position;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      uniform float uTime;
      uniform float uIntensity;
      varying vec3 vLocal;
      void main() {
        float t = clamp(vLocal.y + 0.5, 0.0, 1.0);
        float a = smoothstep(0.0, 0.72, t);
        float flick = 0.8 + 0.2 * sin(uTime * 53.0 + vLocal.x * 20.0);
        vec3 col = mix(vec3(1.0, 0.45, 0.08), vec3(1.0, 1.0, 0.9), pow(t, 1.5));
        gl_FragColor = vec4(col * flick * uIntensity * 1.4, a);
      }
    `,
  })
);
innerPlume.renderOrder = 3;
rocketGroup.add(innerPlume);

const machMat = new THREE.MeshBasicMaterial({
  color: 0xfff0c0,
  transparent: true,
  opacity: 0.85,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
});
const machDiamonds: THREE.Mesh[] = [];
for (let i = 0; i < 4; i++) {
  const md = new THREE.Mesh(new THREE.SphereGeometry(1, 8, 8), machMat);
  md.visible = false;
  rocketGroup.add(md);
  machDiamonds.push(md);
}

const flameLight = new THREE.PointLight(0xffaa66, 0, 600, 2);
flameLight.position.y = -2;
rocketGroup.add(flameLight);

interface Puff {
  pos: THREE.Vector3;
  vel: THREE.Vector3;
  age: number;
  life: number;
  size: number;
  tint: THREE.Color;
}

const MAX_PUFFS = 900;
let puffs: Puff[] = [];
let smokeAccumulator = 0;

const smokePos = new Float32Array(MAX_PUFFS * 3);
const smokeSize = new Float32Array(MAX_PUFFS);
const smokeAlpha = new Float32Array(MAX_PUFFS);
const smokeTint = new Float32Array(MAX_PUFFS * 3);

const smokeGeo = new THREE.BufferGeometry();
smokeGeo.setAttribute('position', new THREE.BufferAttribute(smokePos, 3));
smokeGeo.setAttribute('aSize', new THREE.BufferAttribute(smokeSize, 1));
smokeGeo.setAttribute('aAlpha', new THREE.BufferAttribute(smokeAlpha, 1));
smokeGeo.setAttribute('aTint', new THREE.BufferAttribute(smokeTint, 3));
smokeGeo.setDrawRange(0, 0);

const smokeMat = new THREE.ShaderMaterial({
  uniforms: {
    uPixelScale: { value: 1 },
  },
  transparent: true,
  depthWrite: false,
  depthTest: true,
  blending: THREE.NormalBlending,
  vertexShader: `
    uniform float uPixelScale;
    attribute float aSize;
    attribute float aAlpha;
    attribute vec3 aTint;
    varying float vAlpha;
    varying vec3 vTint;
    void main() {
      vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
      gl_Position = projectionMatrix * mvPosition;
      gl_PointSize = clamp(aSize * uPixelScale / max(1.0, -mvPosition.z), 1.0, 1400.0);
      vAlpha = aAlpha;
      vTint = aTint;
    }
  `,
  fragmentShader: `
    varying float vAlpha;
    varying vec3 vTint;
    void main() {
      vec2 p = gl_PointCoord - vec2(0.5);
      float d = length(p);
      if (d > 0.5) discard;
      float a = pow(max(0.0, 1.0 - d * 2.0), 2.2);
      a *= 0.86 + 0.14 * sin((gl_PointCoord.x + gl_PointCoord.y) * 21.0);
      gl_FragColor = vec4(vTint, a * vAlpha);
    }
  `,
});

const smokePoints = new THREE.Points(smokeGeo, smokeMat);
smokePoints.frustumCulled = false;
scene.add(smokePoints);

function updatePixelScale(): void {
  const scale =
    window.innerHeight /
    (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov) * 0.5));
  smokeMat.uniforms.uPixelScale.value = scale;
}
updatePixelScale();

function emitSmoke(dt: number, s: RocketState): void {
  if (s.t >= BURN_TIME || s.alt > 600) return;

  const speedFactor = Math.min(4, Math.max(1, currentPlaybackSpeed()));
  smokeAccumulator += dt * 110 * speedFactor;

  while (smokeAccumulator >= 1) {
    smokeAccumulator -= 1;
    if (puffs.length >= MAX_PUFFS) {
      smokeAccumulator = 0;
      break;
    }

    const side = Math.random() < 0.5 ? -1 : 1;
    const pos = new THREE.Vector3(
      side * (26 + Math.random() * 18),
      1.2 + Math.random() * 5,
      (Math.random() - 0.5) * 12
    );
    const vel = new THREE.Vector3(
      side * (4 + Math.random() * 16),
      0.5 + Math.random() * 2.5,
      (Math.random() - 0.5) * 5
    );
    const warm = Math.random() * 0.22;
    const tint = new THREE.Color().setRGB(
      0.93 + warm * 0.05,
      0.91 - warm * 0.08,
      0.89 - warm * 0.16
    );

    puffs.push({
      pos,
      vel,
      age: 0,
      life: 9 + Math.random() * 12,
      size: 9 + Math.random() * 18,
      tint,
    });
  }
}

function updateSmoke(dt: number): void {
  for (let i = puffs.length - 1; i >= 0; i--) {
    const p = puffs[i];
    p.age += dt;
    if (p.age >= p.life) {
      puffs.splice(i, 1);
      continue;
    }
    p.pos.addScaledVector(p.vel, dt);
    p.vel.y += 1.15 * dt;
    p.vel.x *= Math.exp(-0.35 * dt);
    p.vel.z *= Math.exp(-0.35 * dt);
    p.vel.y *= Math.exp(-0.1 * dt);
  }

  const count = Math.min(puffs.length, MAX_PUFFS);
  for (let i = 0; i < count; i++) {
    const p = puffs[i];
    const lifeF = p.age / p.life;
    const alpha = Math.pow(Math.max(0, 1 - lifeF), 1.6) * 0.55;
    const size = p.size * (1 + lifeF * 2);
    smokePos[i * 3] = p.pos.x;
    smokePos[i * 3 + 1] = p.pos.y;
    smokePos[i * 3 + 2] = p.pos.z;
    smokeSize[i] = size;
    smokeAlpha[i] = alpha;
    smokeTint[i * 3] = p.tint.r;
    smokeTint[i * 3 + 1] = p.tint.g;
    smokeTint[i * 3 + 2] = p.tint.b;
  }

  smokeGeo.setDrawRange(0, count);
  (smokeGeo.attributes.position as THREE.BufferAttribute).needsUpdate = true;
  (smokeGeo.attributes.aSize as THREE.BufferAttribute).needsUpdate = true;
  (smokeGeo.attributes.aAlpha as THREE.BufferAttribute).needsUpdate = true;
  (smokeGeo.attributes.aTint as THREE.BufferAttribute).needsUpdate = true;
}

const maxTrailPoints = 40_000;
const trailPositions = new Float32Array(maxTrailPoints * 3);
const trailGeo = new THREE.BufferGeometry();
trailGeo.setAttribute('position', new THREE.BufferAttribute(trailPositions, 3));
trailGeo.setDrawRange(0, 0);
const trailMat = new THREE.LineBasicMaterial({
  color: 0xffffff,
  transparent: true,
  opacity: 0.58,
  depthWrite: false,
});
const trailLine = new THREE.Line(trailGeo, trailMat);
trailLine.frustumCulled = false;
scene.add(trailLine);

function updateTrailLine(): void {
  const n = Math.min(rocketTrail.length, maxTrailPoints);
  const start = rocketTrail.length - n;
  const now = simT;

  for (let i = 0; i < n; i++) {
    const p = rocketTrail[start + i];
    const pt = rocketTrailTimes[start + i] ?? now;
    const age = Math.max(0, now - pt);
    const drift = Math.min(age * 0.45, 1500);
    trailPositions[i * 3] = p.x + drift;
    trailPositions[i * 3 + 1] = p.y;
    trailPositions[i * 3 + 2] = p.z + drift * 0.3;
  }

  trailGeo.setDrawRange(0, n);
  (trailGeo.attributes.position as THREE.BufferAttribute).needsUpdate = true;
}

const lowCamPos = new THREE.Vector3(38, 5, 62);
const chaseOffset = new THREE.Vector3(55, 18, 55);
const smoothTarget = new THREE.Vector3();
let cameraInitialized = false;

function updateCamera(dt: number, s: RocketState): void {
  const rocketCenter = new THREE.Vector3(
    s.downrange + Math.sin(s.pitch) * 35,
    PAD_TOP + s.alt + Math.cos(s.pitch) * 35,
    0
  );
  const chasePos = rocketCenter.clone().add(chaseOffset);
  const blend = smoothstep(90, 180, s.alt);
  const desiredPos = lowCamPos.clone().lerp(chasePos, blend);

  if (snapCamera || !cameraInitialized) {
    camera.position.copy(desiredPos);
    smoothTarget.copy(rocketCenter);
    snapCamera = false;
    cameraInitialized = true;
  } else {
    const posLerp = 1 - Math.exp(-3.5 * dt);
    const tarLerp = 1 - Math.exp(-4.5 * dt);
    camera.position.lerp(desiredPos, posLerp);
    smoothTarget.lerp(rocketCenter, tarLerp);
  }

  camera.lookAt(smoothTarget);
}

function updatePlume(s: RocketState, dt: number, elapsed: number): void {
  const burning = s.t >= 0 && s.t < BURN_TIME;
  const m = massAt(s.t);
  const thrust = thrustAt(s.t, m);
  const throttle = thrust / T0;

  const air = 1 + Math.max(0, s.alt) / 25_000;
  const length = 34 * Math.min(air, 8);
  const width = 1 + Math.min(air - 1, 9) * 0.38;

  plume.visible = burning;
  innerPlume.visible = burning;

  plume.scale.set(Math.max(0.2, width), length, Math.max(0.2, width));
  plume.position.y = -0.5 * length;

  const innerWidth = Math.max(0.1, width * 0.4);
  const innerLength = length * 0.7;
  innerPlume.scale.set(innerWidth, innerLength, innerWidth);
  innerPlume.position.y = -0.5 * innerLength;

  plumeUniforms.uTime.value = elapsed * 10;
  plumeUniforms.uIntensity.value = 0.6 + throttle * 0.7;

  for (let i = 0; i < machDiamonds.length; i++) {
    const md = machDiamonds[i];
    const f = 0.16 + i * 0.17;
    md.position.y = -length * f;
    const flick = 0.75 + 0.25 * Math.sin(elapsed * 20 + i * 3.1);
    md.scale.setScalar(Math.max(0.1, width * 0.22 * flick));
    md.visible = burning && length > 8;
  }

  const flick =
    0.7 +
    0.3 *
      Math.sin(elapsed * 31 + Math.sin(elapsed * 7) * 2);
  flameLight.intensity = burning ? 1100 * flick : 0;

  trenchGlowMat.opacity = burning && s.alt < 120 ? 0.85 * flick : 0;
  trenchGlow.visible = trenchGlowMat.opacity > 0.01;
}

function updateEnvironment(s: RocketState): void {
  const alt = s.alt;
  const altF = smoothstep(0, 100_000, alt);

  skyUniforms.uAlt.value = alt;
  sky.position.copy(camera.position);
  stars.position.copy(camera.position);
  starMat.opacity = smoothstep(70_000, 100_000, alt);

  const fog = scene.fog as THREE.FogExp2;
  fog.color.copy(groundFogColor).lerp(spaceFogColor, altF);
  fog.density = 0.00011 * (1 - smoothstep(0, 25_000, alt));

  const localVisible = alt < 15_000;
  localGroundGroup.visible = localVisible;
  earth.visible = !localVisible;
}

const overlay = document.createElement('div');
overlay.style.position = 'absolute';
overlay.style.left = '14px';
overlay.style.top = '12px';
overlay.style.color = '#ffffff';
overlay.style.font =
  '13px/1.5 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
overlay.style.textShadow = '0 1px 3px rgba(0,0,0,0.85)';
overlay.style.whiteSpace = 'pre';
overlay.style.pointerEvents = 'none';
document.body.appendChild(overlay);

const controls = document.createElement('div');
controls.style.position = 'absolute';
controls.style.left = '14px';
controls.style.bottom = '14px';
controls.style.display = 'flex';
controls.style.gap = '8px';
document.body.appendChild(controls);

const speeds = [1, 10, 30];
const speedButtons: HTMLButtonElement[] = [];

for (const sp of speeds) {
  const btn = document.createElement('button');
  btn.textContent = `x${sp}`;
  btn.style.padding = '6px 10px';
  btn.style.border = '1px solid rgba(255,255,255,0.5)';
  btn.style.borderRadius = '3px';
  btn.style.background = 'rgba(0,0,0,0.35)';
  btn.style.color = '#ffffff';
  btn.style.font =
    '12px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
  btn.style.cursor = 'pointer';
  btn.addEventListener('click', () => {
    viewerSpeed = sp;
  });
  controls.appendChild(btn);
  speedButtons.push(btn);
}

window.addEventListener('keydown', (e: KeyboardEvent) => {
  if (e.key === '1') viewerSpeed = 1;
  else if (e.key === '2') viewerSpeed = 10;
  else if (e.key === '3') viewerSpeed = 30;
  else if (e.key === ' ') {
    pausedFlag = !pausedFlag;
    e.preventDefault();
  }
});

function updateOverlay(s: RocketState): void {
  const tStr = s.t.toFixed(1);
  const altKm = (s.alt / 1000).toFixed(2);
  const vel = s.velocity.toFixed(0);

  overlay.textContent =
    `T+ ${tStr} s\n` +
    `ALT ${altKm} km\n` +
    `VEL ${vel} m/s\n` +
    `SPEED x${s.speed}${pausedFlag ? '  PAUSED' : ''}`;

  for (let i = 0; i < speedButtons.length; i++) {
    const active = Math.abs(s.speed - speeds[i]) < 0.5;
    speedButtons[i].style.background = active
      ? 'rgba(255,255,255,0.85)'
      : 'rgba(0,0,0,0.35)';
    speedButtons[i].style.color = active ? '#111111' : '#ffffff';
  }
}

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));

const bloom = new UnrealBloomPass(
  new THREE.Vector2(window.innerWidth, window.innerHeight),
  0.8,
  0.55,
  0.72
);
composer.addPass(bloom);
composer.addPass(new OutputPass());

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);
  updatePixelScale();
});

const clock = new THREE.Clock();
let elapsed = 0;
let ready = false;

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 1 / 30);
  elapsed += dt;

  if (!rocketSim.paused) {
    stepSim(dt * currentPlaybackSpeed());
  }

  const s = getState();

  rocketGroup.position.x = s.downrange;
  rocketGroup.position.y = PAD_TOP + s.alt;
  rocketGroup.rotation.z = -s.pitch;

  updatePlume(s, dt, elapsed);

  if (!rocketSim.paused) {
    emitSmoke(dt, s);
  }
  updateSmoke(dt);
  updateTrailLine();
  updateCamera(dt, s);
  updateEnvironment(s);
  updateOverlay(s);

  composer.render();

  if (!ready) {
    (window as any).__ready = true;
    ready = true;
  }
});
```