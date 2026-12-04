```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const G0 = 9.81;
const R_EARTH = 6_371_000;
const M0 = 550_000;
const DRY_MASS = 220_000;
const BURN_TIME = 200;
const BASE_THRUST = 1.3 * M0 * G0;
const PAD_BASE_Y = 2.5;
const MAX_SMOKE = 900;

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
  x: number;
  vx: number;
  totalSpeed: number;
}

interface RocketSim {
  reset(): void;
  step(dt: number): void;
  state(): RocketState;
  trail: TrailPoint[];
  paused: boolean;
}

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
  opacity0: number;
  r: number;
  g: number;
  b: number;
}

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x05080d);

const camera = new THREE.PerspectiveCamera(
  55,
  window.innerWidth / window.innerHeight,
  0.1,
  20_000_000
);
camera.position.set(35, 8, 75);

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  logarithmicDepthBuffer: true,
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#000';
document.body.appendChild(renderer.domElement);

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloomPass = new UnrealBloomPass(
  new THREE.Vector2(window.innerWidth, window.innerHeight),
  0.85,
  0.55,
  0.72
);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

function makeConcreteTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 512;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');

  ctx.fillStyle = '#a9a8a1';
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  for (let i = 0; i < 18_000; i++) {
    const g = 120 + Math.floor(Math.random() * 75);
    ctx.fillStyle = `rgba(${g},${g},${g - 4},${0.08 + Math.random() * 0.16})`;
    const x = Math.random() * canvas.width;
    const y = Math.random() * canvas.height;
    const r = 0.5 + Math.random() * 2.5;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.strokeStyle = 'rgba(60,58,52,0.35)';
  ctx.lineWidth = 1;
  for (let i = 0; i < 24; i++) {
    ctx.beginPath();
    let x = Math.random() * canvas.width;
    let y = Math.random() * canvas.height;
    ctx.moveTo(x, y);
    for (let j = 0; j < 4; j++) {
      x += (Math.random() - 0.5) * 70;
      y += (Math.random() - 0.5) * 70;
      ctx.lineTo(x, y);
    }
    ctx.stroke();
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function makeGroundTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 512;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');

  ctx.fillStyle = '#4a5f39';
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  for (let i = 0; i < 26_000; i++) {
    const green = 45 + Math.floor(Math.random() * 55);
    const red = 35 + Math.floor(Math.random() * 45);
    const blue = 25 + Math.floor(Math.random() * 30);
    ctx.fillStyle = `rgba(${red},${green},${blue},${0.08 + Math.random() * 0.22})`;
    const x = Math.random() * canvas.width;
    const y = Math.random() * canvas.height;
    const r = 0.7 + Math.random() * 4.5;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }

  for (let i = 0; i < 900; i++) {
    const x = Math.random() * canvas.width;
    const y = Math.random() * canvas.height;
    ctx.fillStyle = `rgba(115,105,62,${0.04 + Math.random() * 0.12})`;
    ctx.beginPath();
    ctx.ellipse(x, y, 2 + Math.random() * 8, 1 + Math.random() * 4, Math.random() * Math.PI, 0, Math.PI * 2);
    ctx.fill();
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(38, 38);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function makeEarthTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 512;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');

  const ocean = ctx.createLinearGradient(0, 0, 0, canvas.height);
  ocean.addColorStop(0, '#1d5e86');
  ocean.addColorStop(0.55, '#174b73');
  ocean.addColorStop(1, '#12365c');
  ctx.fillStyle = ocean;
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  ctx.fillStyle = '#48623c';
  ctx.beginPath();
  ctx.ellipse(512, 72, 390, 145, 0, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = '#5a7445';
  ctx.beginPath();
  ctx.ellipse(650, 95, 190, 95, 0.15, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = '#3f5d39';
  ctx.beginPath();
  ctx.ellipse(300, 120, 130, 70, -0.25, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = 'rgba(235,240,245,0.32)';
  for (let i = 0; i < 34; i++) {
    const x = Math.random() * canvas.width;
    const y = 40 + Math.random() * 330;
    ctx.beginPath();
    ctx.ellipse(x, y, 20 + Math.random() * 70, 5 + Math.random() * 18, Math.random() * Math.PI, 0, Math.PI * 2);
    ctx.fill();
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function makeRocketTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 2048;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');

  ctx.fillStyle = '#f2f2ef';
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  const flagX = 52;
  const flagY = 250;
  const flagW = 170;
  const flagH = 105;

  ctx.fillStyle = '#ffffff';
  ctx.fillRect(flagX, flagY, flagW, flagH);

  const stripeH = flagH / 13;
  ctx.fillStyle = '#b3262f';
  for (let i = 0; i < 13; i += 2) {
    ctx.fillRect(flagX, flagY + i * stripeH, flagW, stripeH);
  }

  ctx.fillStyle = '#1c2e5a';
  ctx.fillRect(flagX, flagY, flagW * 0.42, flagH * 0.54);

  ctx.fillStyle = '#ffffff';
  for (let row = 0; row < 5; row++) {
    for (let col = 0; col < 6; col++) {
      const x = flagX + 9 + col * 11 + (row % 2) * 5;
      const y = flagY + 9 + row * 9;
      ctx.beginPath();
      ctx.arc(x, y, 1.7, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  ctx.fillStyle = '#171717';
  ctx.font = 'bold 82px sans-serif';
  ctx.textAlign = 'center';
  ctx.fillText('SPACEX', canvas.width / 2, 640);

  ctx.font = 'bold 58px sans-serif';
  ctx.fillText('FALCON 9', canvas.width / 2, 760);

  ctx.font = 'bold 36px sans-serif';
  ctx.fillStyle = '#333333';
  ctx.fillText('REUSABLE LAUNCH VEHICLE', canvas.width / 2, 860);

  ctx.fillStyle = 'rgba(20,20,20,0.18)';
  ctx.fillRect(0, 1040, canvas.width, 3);
  ctx.fillRect(0, 1540, canvas.width, 3);

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.ClampToEdgeWrapping;
  tex.wrapT = THREE.ClampToEdgeWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

const concreteTex = makeConcreteTexture();
const groundTex = makeGroundTexture();
const earthTex = makeEarthTexture();
const rocketTex = makeRocketTexture();

const sunDir = new THREE.Vector3(0.42, 0.73, 0.54).normalize();

const skyGeo = new THREE.SphereGeometry(400_000, 32, 20);
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  depthWrite: false,
  depthTest: false,
  uniforms: {
    uAltitude: { value: 0 },
    uSunDir: { value: sunDir.clone() },
  },
  vertexShader: `
    varying vec3 vWorldPosition;
    void main() {
      vec4 worldPosition = modelMatrix * vec4(position, 1.0);
      vWorldPosition = worldPosition.xyz;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    varying vec3 vWorldPosition;
    uniform float uAltitude;
    uniform vec3 uSunDir;

    void main() {
      vec3 dir = normalize(vWorldPosition - cameraPosition);
      float h = clamp(dir.y, -0.25, 1.0);
      float altN = smoothstep(0.0, 100000.0, uAltitude);

      vec3 zenithGround = vec3(0.08, 0.25, 0.64);
      vec3 zenithSpace = vec3(0.0, 0.0, 0.012);
      vec3 horizonGround = vec3(0.70, 0.82, 0.94);
      vec3 horizonSpace = vec3(0.015, 0.04, 0.10);

      vec3 zenith = mix(zenithGround, zenithSpace, altN);
      vec3 horizon = mix(horizonGround, horizonSpace, altN);

      float grad = pow(clamp(h, 0.0, 1.0), 0.42);
      vec3 col = mix(horizon, zenith, grad);

      float sun = max(dot(dir, normalize(uSunDir)), 0.0);
      col += vec3(1.0, 0.83, 0.52) * pow(sun, 70.0) * (1.0 - altN * 0.72) * 0.9;
      col += vec3(1.0, 0.92, 0.72) * pow(sun, 8.0) * (1.0 - altN) * 0.16;

      float haze = exp(-abs(h) * 13.0) * (1.0 - altN * 0.65);
      col = mix(col, vec3(0.77, 0.86, 0.96), haze * 0.33);

      gl_FragColor = vec4(col, 1.0);
    }
  `,
});
const sky = new THREE.Mesh(skyGeo, skyMat);
sky.renderOrder = -1000;
sky.frustumCulled = false;
scene.add(sky);

const starsGeo = new THREE.BufferGeometry();
const starCount = 2600;
const starPositions = new Float32Array(starCount * 3);
for (let i = 0; i < starCount; i++) {
  const theta = Math.random() * Math.PI * 2;
  const phi = Math.acos(2 * Math.random() - 1);
  const radius = 300_000;
  starPositions[i * 3] = radius * Math.sin(phi) * Math.cos(theta);
  starPositions[i * 3 + 1] = radius * Math.cos(phi);
  starPositions[i * 3 + 2] = radius * Math.sin(phi) * Math.sin(theta);
}
starsGeo.setAttribute('position', new THREE.BufferAttribute(starPositions, 3));
const starsMat = new THREE.PointsMaterial({
  color: 0xffffff,
  size: 1.8,
  sizeAttenuation: false,
  transparent: true,
  opacity: 0,
  depthWrite: false,
  depthTest: true,
});
const stars = new THREE.Points(starsGeo, starsMat);
stars.renderOrder = -800;
stars.frustumCulled = false;
scene.add(stars);

const earthMat = new THREE.MeshStandardMaterial({
  map: earthTex,
  roughness: 1,
  metalness: 0,
});
const earthGeo = new THREE.SphereGeometry(R_EARTH, 128, 64);
const earth = new THREE.Mesh(earthGeo, earthMat);
earth.position.set(0, -R_EARTH - 2, 0);
earth.rotation.y = -0.4;
earth.renderOrder = -900;
earth.castShadow = false;
earth.receiveShadow = false;
scene.add(earth);

const fog = new THREE.FogExp2(0xb8cede, 0.00007);
scene.fog = fog;

const hemi = new THREE.HemisphereLight(0xbfd8ff, 0x34402a, 0.65);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff4df, 3.2);
sun.position.copy(sunDir).multiplyScalar(1000);
sun.target.position.set(0, 35, 0);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -140;
sun.shadow.camera.right = 140;
sun.shadow.camera.top = 140;
sun.shadow.camera.bottom = -140;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 2200;
sun.shadow.bias = -0.00025;
scene.add(sun);
scene.add(sun.target);

const localGroup = new THREE.Group();
scene.add(localGroup);

const oceanMat = new THREE.MeshStandardMaterial({
  color: 0x154d72,
  roughness: 0.34,
  metalness: 0.08,
});
const ocean = new THREE.Mesh(new THREE.PlaneGeometry(30_000, 30_000), oceanMat);
ocean.rotation.x = -Math.PI / 2;
ocean.position.set(0, -0.15, -5000);
ocean.receiveShadow = true;
localGroup.add(ocean);

const groundMat = new THREE.MeshStandardMaterial({
  map: groundTex,
  color: 0x9fae88,
  roughness: 0.98,
  metalness: 0,
});
const ground = new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000), groundMat);
ground.rotation.x = -Math.PI / 2;
ground.position.set(0, 0.02, 2500);
ground.receiveShadow = true;
localGroup.add(ground);

const roadMat = new THREE.MeshStandardMaterial({
  color: 0x2c2d2e,
  roughness: 0.95,
  metalness: 0,
});
const road1 = new THREE.Mesh(new THREE.PlaneGeometry(12, 650), roadMat);
road1.rotation.x = -Math.PI / 2;
road1.position.set(0, 0.05, 350);
road1.receiveShadow = true;
localGroup.add(road1);

const road2 = new THREE.Mesh(new THREE.PlaneGeometry(850, 10), roadMat);
road2.rotation.x = -Math.PI / 2;
road2.position.set(250, 0.05, 130);
road2.receiveShadow = true;
localGroup.add(road2);

const padMat = new THREE.MeshStandardMaterial({
  map: concreteTex,
  color: 0xc8c7bd,
  roughness: 0.9,
  metalness: 0,
});
const pad = new THREE.Mesh(new THREE.BoxGeometry(40, 1.5, 30), padMat);
pad.position.set(0, 0.75, 0);
pad.castShadow = true;
pad.receiveShadow = true;
localGroup.add(pad);

const trenchMat = new THREE.MeshStandardMaterial({
  color: 0x101010,
  roughness: 1,
});
const trench = new THREE.Mesh(new THREE.BoxGeometry(10, 0.15, 22), trenchMat);
trench.position.set(0, 1.53, 0);
trench.receiveShadow = true;
localGroup.add(trench);

const trenchLipMat = new THREE.MeshStandardMaterial({
  map: concreteTex,
  color: 0xaaa99f,
  roughness: 0.92,
});
for (const x of [-6.6, 6.6]) {
  const lip = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.8, 22), trenchLipMat);
  lip.position.set(x, 1.85, 0);
  lip.castShadow = true;
  lip.receiveShadow = true;
  localGroup.add(lip);
}

const launchMountMat = new THREE.MeshStandardMaterial({
  color: 0x66686b,
  roughness: 0.45,
  metalness: 0.75,
});
const mountCorners: Array<[number, number]> = [
  [-2.2, -2.2],
  [2.2, -2.2],
  [-2.2, 2.2],
  [2.2, 2.2],
];
for (const [x, z] of mountCorners) {
  const leg = new THREE.Mesh(new THREE.BoxGeometry(0.55, 1.0, 0.55), launchMountMat);
  leg.position.set(x, 2.0, z);
  leg.castShadow = true;
  leg.receiveShadow = true;
  localGroup.add(leg);
}

function addBeam(
  group: THREE.Group,
  a: THREE.Vector3,
  b: THREE.Vector3,
  radius: number,
  material: THREE.Material
): void {
  const delta = b.clone().sub(a);
  const length = delta.length();
  if (length < 0.0001) return;
  const geo = new THREE.CylinderGeometry(radius, radius, length, 6, 1);
  const mesh = new THREE.Mesh(geo, material);
  mesh.position.copy(a).add(b).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), delta.normalize());
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  group.add(mesh);
}

function addLattice(
  group: THREE.Group,
  cx: number,
  cz: number,
  width: number,
  depth: number,
  height: number,
  step: number,
  material: THREE.Material
): void {
  const hw = width / 2;
  const hd = depth / 2;
  const corners: THREE.Vector3[] = [
    new THREE.Vector3(cx - hw, 0, cz - hd),
    new THREE.Vector3(cx + hw, 0, cz - hd),
    new THREE.Vector3(cx - hw, 0, cz + hd),
    new THREE.Vector3(cx + hw, 0, cz + hd),
  ];

  for (const c of corners) {
    addBeam(group, c.clone(), new THREE.Vector3(c.x, height, c.z), 0.12, material);
  }

  let y = 0;
  while (y < height - 0.001) {
    const y0 = y;
    const y1 = Math.min(y + step, height);
    const level0 = corners.map((c) => new THREE.Vector3(c.x, y0, c.z));
    const level1 = corners.map((c) => new THREE.Vector3(c.x, y1, c.z));

    for (let i = 0; i < 4; i++) {
      addBeam(group, level0[i], level0[(i + 1) % 4], 0.08, material);
      addBeam(group, level0[i], level1[(i + 1) % 4], 0.07, material);
      addBeam(group, level0[(i + 1) % 4], level1[i], 0.07, material);
    }
    y += step;
  }

  const top = corners.map((c) => new THREE.Vector3(c.x, height, c.z));
  for (let i = 0; i < 4; i++) {
    addBeam(group, top[i], top[(i + 1) % 4], 0.1, material);
  }
}

const towerMat = new THREE.MeshStandardMaterial({
  color: 0x85888b,
  roughness: 0.48,
  metalness: 0.72,
});
const towerGroup = new THREE.Group();
localGroup.add(towerGroup);
addLattice(towerGroup, -10, 0, 6, 6, 85, 10, towerMat);
addBeam(
  towerGroup,
  new THREE.Vector3(-10, 40, 0),
  new THREE.Vector3(-2.2, 40, 0),
  0.14,
  towerMat
);
addBeam(
  towerGroup,
  new THREE.Vector3(-10, 60, 0),
  new THREE.Vector3(-2.2, 60, 0),
  0.14,
  towerMat
);

const mastMat = new THREE.MeshStandardMaterial({
  color: 0x777b7e,
  roughness: 0.52,
  metalness: 0.68,
});
const mastPositions: Array<[number, number]> = [
  [-45, -42],
  [45, -42],
  [-45, 42],
  [45, 42],
];
for (const [x, z] of mastPositions) {
  addLattice(localGroup, x, z, 3, 3, 100, 14, mastMat);
}

const buildingMat = new THREE.MeshStandardMaterial({
  color: 0xb7b9b5,
  roughness: 0.82,
  metalness: 0.03,
});
const roofMat = new THREE.MeshStandardMaterial({
  color: 0x70746f,
  roughness: 0.9,
  metalness: 0.1,
});

for (let i = 0; i < 28; i++) {
  const angle = Math.random() * Math.PI * 2;
  const dist = 85 + Math.random() * 520;
  const bx = Math.cos(angle) * dist;
  const bz = Math.sin(angle) * dist;
  if (Math.abs(bx) < 38 && Math.abs(bz) < 32) continue;

  const w = 8 + Math.random() * 22;
  const h = 3.5 + Math.random() * 9;
  const d = 8 + Math.random() * 20;

  const body = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), buildingMat);
  body.position.set(bx, h / 2 + 0.05, bz);
  body.castShadow = true;
  body.receiveShadow = true;
  localGroup.add(body);

  const roof = new THREE.Mesh(new THREE.BoxGeometry(w * 1.02, 0.35, d * 1.02), roofMat);
  roof.position.set(bx, h + 0.23, bz);
  roof.castShadow = true;
  roof.receiveShadow = true;
  localGroup.add(roof);
}

const bushGeo = new THREE.IcosahedronGeometry(1, 0);
const bushMat = new THREE.MeshStandardMaterial({
  color: 0x4c6a3d,
  roughness: 1,
  metalness: 0,
});
const bushCount = 760;
const bushes = new THREE.InstancedMesh(bushGeo, bushMat, bushCount);
const bushDummy = new THREE.Object3D();
let bushIndex = 0;
while (bushIndex < bushCount) {
  const x = (Math.random() - 0.5) * 4200;
  const z = -470 + Math.random() * 5900;
  if (Math.hypot(x, z) < 75) continue;

  const scale = 0.7 + Math.random() * 2.7;
  bushDummy.position.set(x, 0.25 + Math.random() * 0.55, z);
  bushDummy.scale.set(scale, scale * (0.45 + Math.random() * 0.35), scale);
  bushDummy.rotation.y = Math.random() * Math.PI * 2;
  bushDummy.updateMatrix();
  bushes.setMatrixAt(bushIndex, bushDummy.matrix);

  const color = new THREE.Color().setHSL(
    0.23 + Math.random() * 0.09,
    0.28 + Math.random() * 0.24,
    0.22 + Math.random() * 0.18
  );
  bushes.setColorAt(bushIndex, color);
  bushIndex++;
}
bushes.instanceMatrix.needsUpdate = true;
if (bushes.instanceColor) bushes.instanceColor.needsUpdate = true;
bushes.castShadow = false;
bushes.receiveShadow = true;
localGroup.add(bushes);

const rocketWhite = new THREE.MeshPhysicalMaterial({
  map: rocketTex,
  color: 0xffffff,
  roughness: 0.34,
  metalness: 0.02,
  clearcoat: 0.75,
  clearcoatRoughness: 0.22,
});
const rocketWhitePlain = new THREE.MeshPhysicalMaterial({
  color: 0xf5f5f2,
  roughness: 0.34,
  metalness: 0.02,
  clearcoat: 0.7,
  clearcoatRoughness: 0.24,
});
const rocketDark = new THREE.MeshStandardMaterial({
  color: 0x17191b,
  roughness: 0.72,
  metalness: 0.24,
});
const rocketMetal = new THREE.MeshStandardMaterial({
  color: 0x5d6064,
  roughness: 0.42,
  metalness: 0.82,
});
const nozzleMat = new THREE.MeshStandardMaterial({
  color: 0x3d4043,
  roughness: 0.32,
  metalness: 0.92,
  side: THREE.DoubleSide,
});

const rocketGroup = new THREE.Group();
rocketGroup.position.set(0, PAD_BASE_Y, 0);
scene.add(rocketGroup);

function rocketMesh(mesh: THREE.Mesh): void {
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  rocketGroup.add(mesh);
}

const engineSection = new THREE.Mesh(
  new THREE.CylinderGeometry(1.85, 1.85, 7, 32, 1),
  rocketDark
);
engineSection.position.y = 4.7;
rocketMesh(engineSection);

const nozzlePositions: Array<[number, number]> = [[0, 0]];
for (let i = 0; i < 8; i++) {
  const a = (i / 8) * Math.PI * 2;
  nozzlePositions.push([Math.cos(a) * 1.05, Math.sin(a) * 1.05]);
}
for (const [x, z] of nozzlePositions) {
  const nozzle = new THREE.Mesh(
    new THREE.CylinderGeometry(0.31, 0.54, 1.4, 16, 1, true),
    nozzleMat
  );
  nozzle.position.set(x, 0.7, z);
  rocketMesh(nozzle);
}

const firstStage = new THREE.Mesh(
  new THREE.CylinderGeometry(1.85, 1.85, 42, 48, 1),
  rocketWhite
);
firstStage.position.y = 29.2;
rocketMesh(firstStage);

const raceway = new THREE.Mesh(
  new THREE.BoxGeometry(0.13, 42, 0.13),
  rocketDark
);
raceway.position.set(1.74, 29.2, 0);
rocketMesh(raceway);

for (let i = 0; i < 4; i++) {
  const angle = (i / 4) * Math.PI * 2;
  const fin = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.18, 1.4), rocketMetal);
  fin.position.set(Math.cos(angle) * 1.9, 48.1, Math.sin(angle) * 1.9);
  fin.rotation.y = angle;
  rocketMesh(fin);
}

const interstage = new THREE.Mesh(
  new THREE.CylinderGeometry(1.86, 1.86, 4, 40, 1),
  rocketDark
);
interstage.position.y = 52.2;
rocketMesh(interstage);

const secondStage = new THREE.Mesh(
  new THREE.CylinderGeometry(1.85, 1.85, 9, 40, 1),
  rocketWhitePlain
);
secondStage.position.y = 58.7;
rocketMesh(secondStage);

const fairingBase = new THREE.Mesh(
  new THREE.CylinderGeometry(1.87, 1.87, 0.45, 40, 1),
  rocketDark
);
fairingBase.position.y = 63.38;
rocketMesh(fairingBase);

const fairingPoints: THREE.Vector2[] = [
  new THREE.Vector2(1.85, 0),
  new THREE.Vector2(1.80, 1.2),
  new THREE.Vector2(1.56, 3.0),
  new THREE.Vector2(1.12, 5.0),
  new THREE.Vector2(0.58, 6.25),
  new THREE.Vector2(0, 7),
];
const fairingGeo = new THREE.LatheGeometry(fairingPoints, 48);
const fairing = new THREE.Mesh(fairingGeo, rocketWhitePlain);
fairing.position.y = 63.2;
rocketMesh(fairing);

const plumeGeo = new THREE.CylinderGeometry(1.25, 6.6, 30, 32, 8, true);
plumeGeo.translate(0, -15, 0);
const plumeMat = new THREE.ShaderMaterial({
  uniforms: {
    uTime: { value: 0 },
    uThrottle: { value: 1 },
    uAltitude: { value: 0 },
  },
  transparent: true,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
  side: THREE.DoubleSide,
  vertexShader: `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    varying vec2 vUv;
    uniform float uTime;
    uniform float uThrottle;
    uniform float uAltitude;

    void main() {
      float v = clamp(vUv.y, 0.0, 1.0);
      float core = smoothstep(0.36, 1.0, v);
      float flicker = 0.78 + 0.22 * sin(uTime * 48.0 + v * 19.0)
                    + 0.08 * sin(uTime * 113.0 + v * 41.0);

      vec3 hot = vec3(1.0, 0.96, 0.78);
      vec3 mid = vec3(1.0, 0.46, 0.08);
      vec3 cool = vec3(0.72, 0.12, 0.015);

      vec3 col = mix(cool, mid, smoothstep(0.0, 0.52, v));
      col = mix(col, hot, pow(v, 2.7));

      float diamonds = pow(max(0.0, sin(v * 54.0 - uTime * 27.0)), 9.0);
      diamonds *= smoothstep(0.96, 0.55, v) * 0.8;
      col += vec3(1.0, 0.92, 0.72) * diamonds;

      float altitudeGlow = 1.0 + min(uAltitude / 100000.0, 1.0) * 0.55;
      col *= altitudeGlow * 2.15;

      float alpha = smoothstep(0.0, 0.18, v);
      alpha *= 0.34 + 0.66 * core;
      alpha *= flicker * uThrottle;
      gl_FragColor = vec4(col, alpha);
    }
  `,
});
const plume = new THREE.Mesh(plumeGeo, plumeMat);
plume.position.y = -0.15;
plume.renderOrder = 4;
rocketGroup.add(plume);

const glowMat = new THREE.MeshBasicMaterial({
  color: 0xfff5bb,
  transparent: true,
  opacity: 0.92,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
});
const glow = new THREE.Mesh(new THREE.SphereGeometry(2.15, 20, 12), glowMat);
glow.position.y = 0.25;
glow.renderOrder = 5;
rocketGroup.add(glow);

const plumeLight = new THREE.PointLight(0xffa23c, 1800, 320, 2);
plumeLight.position.set(0, 0.45, 0);
plumeLight.castShadow = false;
rocketGroup.add(plumeLight);

let chosenSpeed: number | null = null;
const trail: TrailPoint[] = [];
const trailTimes: number[] = [];

let simT = 0;
let simAlt = 0;
let simX = 0;
let simVx = 0;
let simVy = 0;
let simAcc = BASE_THRUST / M0 - G0;

function pitchAt(t: number): number {
  if (t <= 10) return 0;
  return Math.min(0.5, 0.5 * (t - 10) / 140);
}

function pushTrail(): void {
  trail.push({
    x: simX,
    y: PAD_BASE_Y + simAlt,
    z: 0,
  });
  trailTimes.push(simT);
}

function integrate(h: number): void {
  const midT = simT + h * 0.5;
  const pitch = pitchAt(midT);

  const mass = midT < BURN_TIME
    ? M0 - (M0 - DRY_MASS) * (midT / BURN_TIME)
    : DRY_MASS;

  const baseThrust = midT < BURN_TIME ? BASE_THRUST : 0;
  const thrust = Math.min(baseThrust, 3 * mass * G0);
  const g = G0 * Math.pow(R_EARTH / (R_EARTH + Math.max(0, simAlt)), 2);

  const ax = (thrust * Math.sin(pitch)) / mass;
  const ay = (thrust * Math.cos(pitch)) / mass - g;

  simVx += ax * h;
  simVy += ay * h;
  simX += simVx * h;
  simAlt += simVy * h;
  simT += h;

  if (simAlt < 0) {
    simAlt = 0;
    if (simVy < 0) simVy = 0;
  }

  simAcc = ay;
}

const rocketSim: RocketSim = {
  trail,
  paused: false,

  reset(): void {
    simT = 0;
    simAlt = 0;
    simX = 0;
    simVx = 0;
    simVy = 0;
    simAcc = BASE_THRUST / M0 - G0;
    trail.length = 0;
    trailTimes.length = 0;
    chosenSpeed = null;
    updateSpeedButtons();
  },

  step(dt: number): void {
    if (dt <= 0) {
      if (dt === 0) pushTrail();
      return;
    }

    let remaining = dt;
    while (remaining > 0) {
      const h = Math.min(0.02, remaining);
      integrate(h);
      remaining -= h;
    }

    pushTrail();
  },

  state(): RocketState {
    const playbackSpeed = chosenSpeed !== null
      ? chosenSpeed
      : (simT < 10 ? 1 : 10);

    return {
      t: simT,
      alt: simAlt,
      vel: simVy,
      acc: simAcc,
      pitch: pitchAt(simT),
      speed: playbackSpeed,
      x: simX,
      vx: simVx,
      totalSpeed: Math.sqrt(simVx * simVx + simVy * simVy),
    };
  },
};

(window as any).__rocket = rocketSim;

let trailCapacity = 1024;
let trailPositions = new Float32Array(trailCapacity * 3);
const trailGeo = new THREE.BufferGeometry();
let trailPosAttr = new THREE.BufferAttribute(trailPositions, 3);
trailGeo.setAttribute('position', trailPosAttr);

const trailLineMat = new THREE.LineBasicMaterial({
  color: 0xffffff,
  transparent: true,
  opacity: 0.42,
  depthWrite: false,
});
const trailPointsMat = new THREE.PointsMaterial({
  color: 0xffffff,
  size: 2.6,
  sizeAttenuation: false,
  transparent: true,
  opacity: 0.44,
  depthWrite: false,
});

const trailLine = new THREE.Line(trailGeo, trailLineMat);
trailLine.frustumCulled = false;
trailLine.renderOrder = 6;
scene.add(trailLine);

const trailPoints = new THREE.Points(trailGeo, trailPointsMat);
trailPoints.frustumCulled = false;
trailPoints.renderOrder = 7;
scene.add(trailPoints);

function updateTrailGeometry(): void {
  const s = rocketSim.state();
  const n = trail.length;

  if (n > trailCapacity) {
    trailCapacity = Math.max(trailCapacity * 2, n);
    trailPositions = new Float32Array(trailCapacity * 3);
    trailPosAttr = new THREE.BufferAttribute(trailPositions, 3);
    trailGeo.setAttribute('position', trailPosAttr);
  }

  for (let i = 0; i < n; i++) {
    const p = trail[i];
    const age = Math.max(0, s.t - (trailTimes[i] ?? s.t));
    trailPositions[i * 3] = p.x + 0.35 * age;
    trailPositions[i * 3 + 1] = p.y + 0.05 * age;
    trailPositions[i * 3 + 2] = p.z + 0.15 * age;
  }

  trailPosAttr.needsUpdate = true;
  trailGeo.setDrawRange(0, n);
}

const smokePositions = new Float32Array(MAX_SMOKE * 3);
const smokeSizes = new Float32Array(MAX_SMOKE);
const smokeAlphas = new Float32Array(MAX_SMOKE);
const smokeColors = new Float32Array(MAX_SMOKE * 3);

const smokeGeo = new THREE.BufferGeometry();
const smokePosAttr = new THREE.BufferAttribute(smokePositions, 3);
const smokeSizeAttr = new THREE.BufferAttribute(smokeSizes, 1);
const smokeAlphaAttr = new THREE.BufferAttribute(smokeAlphas, 1);
const smokeColorAttr = new THREE.BufferAttribute(smokeColors, 3);
smokeGeo.setAttribute('position', smokePosAttr);
smokeGeo.setAttribute('size', smokeSizeAttr);
smokeGeo.setAttribute('alpha', smokeAlphaAttr);
smokeGeo.setAttribute('color', smokeColorAttr);

const smokePixelScale = window.innerHeight * 0.5 / Math.tan(THREE.MathUtils.degToRad(camera.fov * 0.5));
const smokeMat = new THREE.ShaderMaterial({
  uniforms: {
    uPixelScale: { value: smokePixelScale },
  },
  transparent: true,
  depthWrite: false,
  blending: THREE.NormalBlending,
  vertexShader: `
    attribute float size;
    attribute float alpha;
    attribute vec3 color;
    uniform float uPixelScale;
    varying float vAlpha;
    varying vec3 vColor;

    void main() {
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      gl_Position = projectionMatrix * mv;
      gl_PointSize = clamp(size * uPixelScale / max(1.0, -mv.z), 1.0, 512.0);
      vAlpha = alpha;
      vColor = color;
    }
  `,
  fragmentShader: `
    varying float vAlpha;
    varying vec3 vColor;

    void main() {
      vec2 uv = gl_PointCoord - vec2(0.5);
      float d = length(uv) * 2.0;
      float a = smoothstep(1.0, 0.08, d);
      a = pow(a, 1.65) * vAlpha;
      if (a < 0.003) discard;
      gl_FragColor = vec4(vColor, a);
    }
  `,
});
const smoke = new THREE.Points(smokeGeo, smokeMat);
smoke.frustumCulled = false;
smoke.renderOrder = 9;
scene.add(smoke);

const smokeParticles: SmokeParticle[] = [];
for (let i = 0; i < MAX_SMOKE; i++) {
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
    opacity0: 0,
    r: 1,
    g: 1,
    b: 1,
  });
}

let smokeCursor = 0;
let smokeSpawnAcc = 0;

function spawnSmoke(): void {
  const p = smokeParticles[smokeCursor];
  smokeCursor = (smokeCursor + 1) % MAX_SMOKE;

  const side = Math.random() < 0.5 ? -1 : 1;
  const shade = 0.78 + Math.random() * 0.18;

  p.active = true;
  p.x = side * (4 + Math.random() * 10) + (Math.random() - 0.5) * 4;
  p.y = 1.0 + Math.random() * 1.8;
  p.z = (Math.random() - 0.5) * 20;
  p.vx = side * (4 + Math.random() * 16);
  p.vy = 0.8 + Math.random() * 4.2;
  p.vz = (Math.random() - 0.5) * 12;
  p.age = 0;
  p.life = 4 + Math.random() * 9;
  p.size0 = 4 + Math.random() * 7;
  p.size1 = 25 + Math.random() * 40;
  p.opacity0 = 0.1 + Math.random() * 0.12;
  p.r = shade;
  p.g = shade;
  p.b = shade * (0.98 + Math.random() * 0.02);
}

function updateSmoke(dt: number, s: RocketState): void {
  const cdt = Math.min(dt, 0.1);

  if (cdt > 0 && s.t < 35 && s.alt < 1500) {
    const rate = s.t < 10 ? 50 : s.t < 22 ? 28 : 10;
    smokeSpawnAcc += cdt * rate;
    while (smokeSpawnAcc >= 1) {
      spawnSmoke();
      smokeSpawnAcc -= 1;
    }
  }

  for (let i = 0; i < MAX_SMOKE; i++) {
    const p = smokeParticles[i];

    if (p.active) {
      p.age += cdt;
      if (p.age >= p.life) {
        p.active = false;
      } else {
        const drag = Math.exp(-cdt * 0.7);
        p.vx *= drag;
        p.vz *= drag;
        p.vy += cdt * (3 + 6 * (p.age / p.life));
        p.x += p.vx * cdt;
        p.y += p.vy * cdt;
        p.z += p.vz * cdt;
        p.y = Math.max(0.3, p.y);

        const f = p.age / p.life;
        const size = THREE.MathUtils.lerp(p.size0, p.size1, Math.sqrt(f));
        const alpha = p.opacity0 * Math.min(1, p.age * 4) * (1 - f);

        smokePositions[i * 3] = p.x;
        smokePositions[i * 3 + 1] = p.y;
        smokePositions[i * 3 + 2] = p.z;
        smokeSizes[i] = size;
        smokeAlphas[i] = alpha;
        smokeColors[i * 3] = p.r;
        smokeColors[i * 3 + 1] = p.g;
        smokeColors[i * 3 + 2] = p.b;
        continue;
      }
    }

    smokeSizes[i] = 0;
    smokeAlphas[i] = 0;
  }

  smokePosAttr.needsUpdate = true;
  smokeSizeAttr.needsUpdate = true;
  smokeAlphaAttr.needsUpdate = true;
  smokeColorAttr.needsUpdate = true;
}

const style = document.createElement('style');
style.textContent = `
  html, body {
    margin: 0;
    height: 100%;
    overflow: hidden;
    background: #000;
  }
  canvas { display: block; }
  #hud {
    position: fixed;
    left: 14px;
    top: 14px;
    padding: 10px 12px;
    background: rgba(3, 9, 16, 0.58);
    border: 1px solid rgba(255,255,255,0.15);
    border-radius: 8px;
    color: #eaf4ff;
    font: 12px/1.45 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    text-shadow: 0 1px 2px #000;
    pointer-events: none;
    white-space: pre;
    letter-spacing: 0.02em;
  }
  #speedPanel {
    position: fixed;
    right: 14px;
    top: 14px;
    display: flex;
    gap: 8px;
    align-items: center;
    font: 12px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  }
  #speedPanel button {
    background: rgba(3, 9, 16, 0.6);
    color: #eaf4ff;
    border: 1px solid rgba(255,255,255,0.2);
    border-radius: 6px;
    padding: 7px 11px;
    cursor: pointer;
    font: inherit;
  }
  #speedPanel button.active {
    background: rgba(235, 245, 255, 0.9);
    color: #06101c;
    border-color: rgba(255,255,255,0.95);
  }
`;
document.head.appendChild(style);

const hud = document.createElement('div');
hud.id = 'hud';
document.body.appendChild(hud);

const speedPanel = document.createElement('div');
speedPanel.id = 'speedPanel';
document.body.appendChild(speedPanel);

const speedButtons: HTMLButtonElement[] = [];

function updateSpeedButtons(): void {
  for (const button of speedButtons) {
    const value = Number(button.dataset.speed ?? '0');
    button.classList.toggle('active', chosenSpeed === value);
  }
}

function setViewerSpeed(speed: number): void {
  chosenSpeed = speed;
  updateSpeedButtons();
}

for (const speed of [1, 10, 30]) {
  const button = document.createElement('button');
  button.textContent = `x${speed}`;
  button.dataset.speed = String(speed);
  button.addEventListener('click', () => setViewerSpeed(speed));
  speedPanel.appendChild(button);
  speedButtons.push(button);
}

window.addEventListener('keydown', (event: KeyboardEvent) => {
  if (event.key === '1') {
    setViewerSpeed(1);
  } else if (event.key === '2') {
    setViewerSpeed(10);
  } else if (event.key === '3') {
    setViewerSpeed(30);
  } else if (event.key.toLowerCase() === 'r') {
    rocketSim.reset();
  } else if (event.key.toLowerCase() === 'p') {
    rocketSim.paused = !rocketSim.paused;
  }
});

function updateOverlay(s: RocketState): void {
  const minutes = Math.floor(s.t / 60);
  const seconds = s.t - minutes * 60;
  const timeStr = `${minutes.toString().padStart(2, '0')}:${seconds.toFixed(1).padStart(4, '0')}`;
  const pausedStr = rocketSim.paused ? '  PAUSED' : '';

  hud.textContent =
    `T+ ${timeStr}${pausedStr}\n` +
    `ALT ${(s.alt / 1000).toFixed(2)} km\n` +
    `VEL ${s.totalSpeed.toFixed(0)} m/s\n` +
    `PITCH ${s.pitch.toFixed(3)} rad\n` +
    `SPEED x${s.speed}`;
}

function updateVisuals(simDt: number): void {
  const s = rocketSim.state();

  rocketGroup.position.set(s.x, PAD_BASE_Y + s.alt, 0);
  rocketGroup.rotation.z = -s.pitch;

  const center = new THREE.Vector3(
    s.x + 35 * Math.sin(s.pitch),
    PAD_BASE_Y + s.alt + 35 * Math.cos(s.pitch),
    0
  );

  const launchPos = new THREE.Vector3(35, 8, 75);
  const chasePos = center.clone().add(new THREE.Vector3(50, 25, 60));
  const blend = THREE.MathUtils.smoothstep(s.alt, 60, 95);
  const desired = launchPos.clone().lerp(chasePos, blend);
  camera.position.copy(desired);
  camera.lookAt(center);

  sky.position.copy(camera.position);
  skyMat.uniforms.uAltitude.value = s.alt;

  stars.position.copy(camera.position);
  starsMat.opacity = THREE.MathUtils.smoothstep(s.alt, 70_000, 100_000);

  localGroup.visible = s.alt < 30_000;
  fog.density = 0.00007 * Math.exp(-s.alt / 12_000);

  const burning = s.t < BURN_TIME;
  plume.visible = burning;
  glow.visible = burning;

  if (burning) {
    const altKm = s.alt / 1000;
    const widthScale = 0.85 + Math.min(altKm * 0.025, 2.2);
    const lengthScale = 0.55 + Math.min(altKm * 0.075, 4.5);

    plume.scale.set(widthScale, lengthScale, widthScale);

    const flicker =
      0.72 +
      0.24 * Math.sin(s.t * 31.0) * Math.sin(s.t * 17.0) +
      0.08 * Math.sin(s.t * 73.0);

    plumeMat.uniforms.uTime.value = s.t;
    plumeMat.uniforms.uThrottle.value = 1;
    plumeMat.uniforms.uAltitude.value = s.alt;

    glow.scale.setScalar(0.9 + flicker * 0.22);
    glowMat.opacity = 0.65 + flicker * 0.3;

    plumeLight.intensity =
      1900 * Math.max(0.15, flicker) * (1 - Math.min(s.alt / 450_000, 0.82));
  } else {
    plumeLight.intensity = 0;
    glowMat.opacity = 0;
  }

  updateTrailGeometry();
  updateSmoke(simDt, s);
  updateOverlay(s);
}

rocketSim.reset();

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();

  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);

  smokeMat.uniforms.uPixelScale.value =
    window.innerHeight * 0.5 / Math.tan(THREE.MathUtils.degToRad(camera.fov * 0.5));
});

const clock = new THREE.Clock();
let firstFrame = true;

renderer.setAnimationLoop(() => {
  const delta = clock.getDelta();
  const cappedDelta = Math.min(delta, 1 / 30);
  const playbackSpeed = rocketSim.state().speed;
  const simDt = rocketSim.paused ? 0 : cappedDelta * playbackSpeed;

  if (!rocketSim.paused) {
    rocketSim.step(cappedDelta * playbackSpeed);
  }

  updateVisuals(simDt);
  composer.render();

  if (firstFrame) {
    (window as any).__ready = true;
    firstFrame = false;
  }
});
```