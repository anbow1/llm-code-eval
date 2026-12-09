```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const G0 = 9.81;
const EARTH_RADIUS = 6_371_000;
const M0 = 550_000;
const DRY_MASS = 220_000;
const BURN_TIME = 200;
const PAD_TOP = 2.4;
const ROCKET_RADIUS = 1.85;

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

interface RocketAPI {
  reset(): void;
  step(dt: number): void;
  state(): RocketState;
  trail: TrailPoint[];
  paused: boolean;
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
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#000';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x000000);

const camera = new THREE.PerspectiveCamera(
  55,
  window.innerWidth / window.innerHeight,
  0.1,
  20_000_000,
);

const padCamPos = new THREE.Vector3(58, 10, 82);
const padLook = new THREE.Vector3(0, PAD_TOP + 32, 0);
const lookTarget = padLook.clone();
const chaseOffset = new THREE.Vector3(42, 18, 62);

camera.position.copy(padCamPos);
camera.lookAt(padLook);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

function makeRandom(seed: number): () => number {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const rand = makeRandom(0x51f15e);

function createGroundTexture(): THREE.CanvasTexture {
  const size = 1024;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d')!;
  const img = ctx.createImageData(size, size);

  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const i = (y * size + x) * 4;
      const n = rand();
      const patch = 0.5 + 0.5 * Math.sin(x * 0.018 + Math.sin(y * 0.011) * 2.0);
      const r = 42 + n * 34 + patch * 12;
      const g = 62 + n * 54 + patch * 16;
      const b = 28 + n * 24 + patch * 6;
      img.data[i] = r;
      img.data[i + 1] = g;
      img.data[i + 2] = b;
      img.data[i + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);

  for (let i = 0; i < 3200; i++) {
    const x = rand() * size;
    const y = rand() * size;
    const r = 0.5 + rand() * 3.2;
    const light = rand() > 0.55;
    ctx.fillStyle = light
      ? `rgba(120, 140, 70, ${0.12 + rand() * 0.2})`
      : `rgba(30, 48, 22, ${0.1 + rand() * 0.25})`;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(60, 60);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function createConcreteTexture(): THREE.CanvasTexture {
  const size = 512;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d')!;
  const img = ctx.createImageData(size, size);

  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const i = (y * size + x) * 4;
      const n = rand();
      const v = 132 + n * 42;
      img.data[i] = v;
      img.data[i + 1] = v - 2;
      img.data[i + 2] = v - 8;
      img.data[i + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);

  ctx.strokeStyle = 'rgba(55, 55, 52, 0.35)';
  ctx.lineWidth = 1.2;
  for (let i = 0; i < 45; i++) {
    ctx.beginPath();
    let x = rand() * size;
    let y = rand() * size;
    ctx.moveTo(x, y);
    for (let j = 0; j < 5; j++) {
      x += (rand() - 0.5) * 60;
      y += (rand() - 0.5) * 60;
      ctx.lineTo(x, y);
    }
    ctx.stroke();
  }

  for (let i = 0; i < 120; i++) {
    ctx.fillStyle = `rgba(70, 70, 66, ${0.02 + rand() * 0.06})`;
    ctx.beginPath();
    ctx.arc(rand() * size, rand() * size, 2 + rand() * 18, 0, Math.PI * 2);
    ctx.fill();
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(4, 4);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function createSoftCircleTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 128;
  canvas.height = 128;
  const ctx = canvas.getContext('2d')!;
  const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(0.32, 'rgba(255,255,255,0.72)');
  g.addColorStop(0.7, 'rgba(255,255,255,0.2)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 128, 128);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function createMarkingTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 1024;
  const ctx = canvas.getContext('2d')!;
  ctx.clearRect(0, 0, 512, 1024);

  const fx = 58;
  const fy = 62;
  const fw = 396;
  const fh = 208;
  for (let i = 0; i < 13; i++) {
    ctx.fillStyle = i % 2 === 0 ? '#b22234' : '#ffffff';
    ctx.fillRect(fx, fy + (i * fh) / 13, fw, fh / 13 + 1);
  }
  ctx.fillStyle = '#3c3b6e';
  ctx.fillRect(fx, fy, fw * 0.4, (fh * 7) / 13);
  ctx.fillStyle = '#ffffff';
  for (let row = 0; row < 5; row++) {
    for (let col = 0; col < 6; col++) {
      const sx = fx + 10 + col * 24 + (row % 2) * 8;
      const sy = fy + 8 + row * 20;
      ctx.beginPath();
      ctx.arc(sx, sy, 2.2, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  ctx.fillStyle = '#1a1a1a';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = 'bold 92px Arial, sans-serif';
  ctx.fillText('FALCON', 256, 430);
  ctx.fillText('9', 256, 535);
  ctx.font = 'bold 34px Arial, sans-serif';
  ctx.fillText('SPACEX', 256, 625);
  ctx.font = 'bold 24px Arial, sans-serif';
  ctx.fillText('USA', 256, 690);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

const sunDir = new THREE.Vector3(-0.45, 0.72, 0.35).normalize();

const skyUniforms = {
  uAltitude: { value: 0 },
  uSunDir: { value: sunDir.clone() },
  uTime: { value: 0 },
};

const skyMaterial = new THREE.ShaderMaterial({
  uniforms: skyUniforms,
  vertexShader: `
    varying vec3 vDir;
    void main() {
      vDir = normalize(position);
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    uniform float uAltitude;
    uniform vec3 uSunDir;
    uniform float uTime;
    varying vec3 vDir;

    void main() {
      vec3 dir = normalize(vDir);
      float h = clamp(dir.y, -1.0, 1.0);
      float altKm = uAltitude * 0.001;
      float atm = exp(-altKm / 22.0);

      vec3 zenith = vec3(0.055, 0.27, 0.68);
      vec3 horizon = vec3(0.64, 0.79, 0.91);
      float grad = pow(1.0 - max(h, 0.0), 3.2);
      vec3 col = mix(zenith, horizon, grad);

      float sun = max(dot(dir, normalize(uSunDir)), 0.0);
      col += vec3(1.0, 0.76, 0.46) * pow(sun, 420.0) * 2.2;
      col += vec3(1.0, 0.86, 0.68) * pow(sun, 9.0) * 0.16;
      col = mix(col, vec3(0.73, 0.83, 0.91), smoothstep(0.18, -0.05, h) * 0.55);

      col *= atm;
      gl_FragColor = vec4(col, 1.0);
    }
  `,
  side: THREE.BackSide,
  depthWrite: false,
  depthTest: false,
  fog: false,
});

const skyMesh = new THREE.Mesh(new THREE.SphereGeometry(8_000_000, 32, 16), skyMaterial);
skyMesh.frustumCulled = false;
skyMesh.renderOrder = -1000;
scene.add(skyMesh);

const starCount = 2800;
const starPositions = new Float32Array(starCount * 3);
const starColors = new Float32Array(starCount * 3);
for (let i = 0; i < starCount; i++) {
  const u = rand() * 2 - 1;
  const theta = rand() * Math.PI * 2;
  const r = 7_000_000;
  const s = Math.sqrt(Math.max(0, 1 - u * u));
  starPositions[i * 3] = r * s * Math.cos(theta);
  starPositions[i * 3 + 1] = r * u;
  starPositions[i * 3 + 2] = r * s * Math.sin(theta);
  const b = 0.45 + rand() * 0.55;
  starColors[i * 3] = b;
  starColors[i * 3 + 1] = b;
  starColors[i * 3 + 2] = Math.min(1, b * (0.9 + rand() * 0.2));
}
const starGeometry = new THREE.BufferGeometry();
starGeometry.setAttribute('position', new THREE.BufferAttribute(starPositions, 3));
starGeometry.setAttribute('color', new THREE.BufferAttribute(starColors, 3));
const starMaterial = new THREE.PointsMaterial({
  size: 2.3,
  sizeAttenuation: false,
  transparent: true,
  opacity: 0,
  depthWrite: false,
  vertexColors: true,
  fog: false,
});
const starField = new THREE.Points(starGeometry, starMaterial);
starField.frustumCulled = false;
starField.renderOrder = -900;
scene.add(starField);

const earthGeometry = new THREE.SphereGeometry(EARTH_RADIUS, 128, 64);
const earthPositions = earthGeometry.getAttribute('position');
const earthColors = new Float32Array(earthPositions.count * 3);
const earthColor = new THREE.Color();
for (let i = 0; i < earthPositions.count; i++) {
  const nx = earthPositions.getX(i) / EARTH_RADIUS;
  const ny = earthPositions.getY(i) / EARTH_RADIUS;
  const nz = earthPositions.getZ(i) / EARTH_RADIUS;
  const n =
    Math.sin(nx * 18.0 + nz * 11.0) * 0.5 +
    Math.sin(nx * 37.0 - nz * 23.0) * 0.25 +
    Math.sin((nx + nz) * 61.0 + ny * 9.0) * 0.125;
  if (n > 0.06) {
    earthColor.setRGB(
      0.12 + Math.max(0, n) * 0.12,
      0.22 + Math.max(0, n) * 0.18,
      0.08 + Math.max(0, n) * 0.06,
    );
  } else {
    earthColor.setRGB(0.015, 0.09, 0.22);
  }
  earthColors[i * 3] = earthColor.r;
  earthColors[i * 3 + 1] = earthColor.g;
  earthColors[i * 3 + 2] = earthColor.b;
}
earthGeometry.setAttribute('color', new THREE.BufferAttribute(earthColors, 3));
const earthMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 1,
  metalness: 0,
});
const earth = new THREE.Mesh(earthGeometry, earthMaterial);
earth.position.y = -EARTH_RADIUS;
scene.add(earth);

const fog = new THREE.FogExp2(0xb9d4e8, 0.00009);
scene.fog = fog;

const hemi = new THREE.HemisphereLight(0xbfd8ff, 0x4a5a3a, 0.78);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff1d6, 3.2);
sun.position.copy(sunDir).multiplyScalar(1200);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -150;
sun.shadow.camera.right = 150;
sun.shadow.camera.top = 150;
sun.shadow.camera.bottom = -150;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 3000;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.02;
sun.shadow.camera.updateProjectionMatrix();
scene.add(sun);
scene.add(sun.target);

const groundTexture = createGroundTexture();
const groundMaterial = new THREE.MeshStandardMaterial({
  map: groundTexture,
  roughness: 1,
  metalness: 0,
});
const ground = new THREE.Mesh(new THREE.PlaneGeometry(40_000, 40_000), groundMaterial);
ground.rotation.x = -Math.PI / 2;
ground.position.y = 0;
ground.receiveShadow = true;
scene.add(ground);

const oceanMaterial = new THREE.MeshStandardMaterial({
  color: 0x1d5f8a,
  roughness: 0.28,
  metalness: 0.15,
});
const ocean = new THREE.Mesh(new THREE.PlaneGeometry(40_000, 20_000), oceanMaterial);
ocean.rotation.x = -Math.PI / 2;
ocean.position.set(0, 0.04, -10_250);
scene.add(ocean);

const shallowMaterial = new THREE.MeshStandardMaterial({
  color: 0x3f8fb0,
  roughness: 0.4,
  metalness: 0.05,
});
const shallow = new THREE.Mesh(new THREE.PlaneGeometry(40_000, 300), shallowMaterial);
shallow.rotation.x = -Math.PI / 2;
shallow.position.set(0, 0.045, -400);
scene.add(shallow);

const beachMaterial = new THREE.MeshStandardMaterial({
  color: 0xc2b280,
  roughness: 1,
  metalness: 0,
});
const beach = new THREE.Mesh(new THREE.PlaneGeometry(40_000, 80), beachMaterial);
beach.rotation.x = -Math.PI / 2;
beach.position.set(0, 0.05, -210);
scene.add(beach);

const roadMaterial = new THREE.MeshStandardMaterial({
  color: 0x353535,
  roughness: 0.92,
  metalness: 0.02,
});
function addRoad(x: number, z: number, w: number, d: number, rot = 0): void {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.08, d), roadMaterial);
  m.position.set(x, 0.08, z);
  m.rotation.y = rot;
  m.receiveShadow = true;
  scene.add(m);
}
addRoad(0, 180, 3200, 8);
addRoad(180, 0, 8, 3200);
addRoad(-220, 0, 8, 2600);
addRoad(0, -140, 2200, 7, 0.18);

const buildingMaterials = [
  new THREE.MeshStandardMaterial({ color: 0xb9b6aa, roughness: 0.9 }),
  new THREE.MeshStandardMaterial({ color: 0x8f969b, roughness: 0.85 }),
  new THREE.MeshStandardMaterial({ color: 0xd0c9b8, roughness: 0.92 }),
  new THREE.MeshStandardMaterial({ color: 0x6f7a80, roughness: 0.8 }),
];
for (let i = 0; i < 26; i++) {
  const angle = rand() * Math.PI * 2;
  const radius = 260 + rand() * 1350;
  const x = Math.cos(angle) * radius;
  const z = Math.sin(angle) * radius;
  if (z < -180) continue;
  const w = 10 + rand() * 34;
  const h = 4 + rand() * 13;
  const d = 10 + rand() * 34;
  const mat = buildingMaterials[Math.floor(rand() * buildingMaterials.length)];
  const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  b.position.set(x, h / 2, z);
  b.rotation.y = rand() * Math.PI;
  b.castShadow = true;
  b.receiveShadow = true;
  scene.add(b);
}

const bushGeometry = new THREE.IcosahedronGeometry(1, 0);
const bushMaterial = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  roughness: 1,
  metalness: 0,
});
const bushCount = 900;
const bushes = new THREE.InstancedMesh(bushGeometry, bushMaterial, bushCount);
bushes.castShadow = false;
bushes.receiveShadow = true;
const dummy = new THREE.Object3D();
const bushColor = new THREE.Color();
let placedBushes = 0;
for (let attempt = 0; attempt < 5000 && placedBushes < bushCount; attempt++) {
  const angle = rand() * Math.PI * 2;
  const radius = 85 + rand() * 3100;
  const x = Math.cos(angle) * radius;
  const z = Math.sin(angle) * radius;
  if (z < -180) continue;
  const s = 0.8 + rand() * 3.8;
  dummy.position.set(x, s * 0.45, z);
  dummy.scale.set(s, s * 0.68, s);
  dummy.rotation.y = rand() * Math.PI;
  dummy.updateMatrix();
  bushes.setMatrixAt(placedBushes, dummy.matrix);
  bushColor.setHSL(0.21 + rand() * 0.08, 0.34 + rand() * 0.26, 0.16 + rand() * 0.16);
  bushes.setColorAt(placedBushes, bushColor);
  placedBushes++;
}
bushes.count = placedBushes;
bushes.instanceMatrix.needsUpdate = true;
if (bushes.instanceColor) bushes.instanceColor.needsUpdate = true;
scene.add(bushes);

const concreteTexture = createConcreteTexture();
const concreteMaterial = new THREE.MeshStandardMaterial({
  map: concreteTexture,
  roughness: 0.95,
  metalness: 0.02,
});
const darkMetalMaterial = new THREE.MeshStandardMaterial({
  color: 0x2e3033,
  metalness: 0.72,
  roughness: 0.4,
});
const trenchMaterial = new THREE.MeshStandardMaterial({
  color: 0x111214,
  roughness: 0.98,
  metalness: 0.05,
});

function addBox(
  w: number,
  h: number,
  d: number,
  x: number,
  y: number,
  z: number,
  mat: THREE.Material,
): THREE.Mesh {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  scene.add(m);
  return m;
}

addBox(29, 2, 70, -20.5, 1, 0, concreteMaterial);
addBox(29, 2, 70, 20.5, 1, 0, concreteMaterial);
addBox(12, 2, 10, 0, 1, 30, concreteMaterial);
addBox(12, 2, 10, 0, 1, -30, concreteMaterial);
addBox(12, 0.2, 50, 0, 0.15, 0, trenchMaterial);

for (const sx of [-1, 1]) {
  for (const sz of [-1, 1]) {
    addBox(1.6, 0.45, 1.6, sx * 2.7, 2.2, sz * 2.7, darkMetalMaterial);
  }
}

const towerMaterial = new THREE.MeshStandardMaterial({
  color: 0x9aa0a6,
  metalness: 0.66,
  roughness: 0.44,
});

function addBeam(
  group: THREE.Group,
  a: THREE.Vector3,
  b: THREE.Vector3,
  thickness: number,
  mat: THREE.Material,
): void {
  const dir = new THREE.Vector3().subVectors(b, a);
  const len = dir.length();
  if (len < 1e-4) return;
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(thickness, len, thickness), mat);
  mesh.position.copy(a).add(b).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  group.add(mesh);
}

const tower = new THREE.Group();
tower.position.set(-12, 0, 0);
const towerWidth = 7;
const towerHeight = 82;
const towerCorners = [
  new THREE.Vector3(-towerWidth / 2, 0, -towerWidth / 2),
  new THREE.Vector3(towerWidth / 2, 0, -towerWidth / 2),
  new THREE.Vector3(towerWidth / 2, 0, towerWidth / 2),
  new THREE.Vector3(-towerWidth / 2, 0, towerWidth / 2),
];

for (let i = 0; i < 4; i++) {
  const a = towerCorners[i].clone();
  const b = towerCorners[i].clone();
  b.y = towerHeight;
  addBeam(tower, a, b, 0.45, towerMaterial);
}

for (let y = 0; y <= towerHeight; y += 8) {
  for (let i = 0; i < 4; i++) {
    const a = towerCorners[i].clone();
    a.y = y;
    const b = towerCorners[(i + 1) % 4].clone();
    b.y = y;
    addBeam(tower, a, b, 0.24, towerMaterial);
  }
  if (y + 8 <= towerHeight) {
    for (let i = 0; i < 4; i++) {
      const a = towerCorners[i].clone();
      a.y = y;
      const b = towerCorners[(i + 1) % 4].clone();
      b.y = y + 8;
      if ((i + y / 8) % 2 === 0) {
        addBeam(tower, a, b, 0.16, towerMaterial);
      } else {
        const a2 = towerCorners[(i + 1) % 4].clone();
        a2.y = y;
        const b2 = towerCorners[i].clone();
        b2.y = y + 8;
        addBeam(tower, a2, b2, 0.16, towerMaterial);
      }
    }
  }
}

for (const y of [18, 38, 58]) {
  const arm = new THREE.Mesh(new THREE.BoxGeometry(7, 0.7, 1.4), towerMaterial);
  arm.position.set(6.8, y, 0);
  arm.castShadow = true;
  arm.receiveShadow = true;
  tower.add(arm);
}

const topPlatform = new THREE.Mesh(new THREE.BoxGeometry(8, 0.5, 8), towerMaterial);
topPlatform.position.y = towerHeight;
topPlatform.castShadow = true;
tower.add(topPlatform);
scene.add(tower);

function createMast(x: number, z: number, height: number): void {
  const group = new THREE.Group();
  group.position.set(x, 0, z);
  const levels = Math.ceil(height / 10);
  const baseHalf = 3.2;
  const topHalf = 0.45;

  for (let l = 0; l <= levels; l++) {
    const y = Math.min(height, l * 10);
    const hw = THREE.MathUtils.lerp(baseHalf, topHalf, y / height);
    const corners = [
      new THREE.Vector3(-hw, y, -hw),
      new THREE.Vector3(hw, y, -hw),
      new THREE.Vector3(hw, y, hw),
      new THREE.Vector3(-hw, y, hw),
    ];
    for (let i = 0; i < 4; i++) {
      addBeam(group, corners[i], corners[(i + 1) % 4], 0.16, towerMaterial);
    }
    if (l < levels) {
      const y2 = Math.min(height, (l + 1) * 10);
      const hw2 = THREE.MathUtils.lerp(baseHalf, topHalf, y2 / height);
      const next = [
        new THREE.Vector3(-hw2, y2, -hw2),
        new THREE.Vector3(hw2, y2, -hw2),
        new THREE.Vector3(hw2, y2, hw2),
        new THREE.Vector3(-hw2, y2, hw2),
      ];
      for (let i = 0; i < 4; i++) {
        addBeam(group, corners[i], next[i], 0.14, towerMaterial);
        if (i % 2 === 0) {
          addBeam(group, corners[i], next[(i + 1) % 4], 0.1, towerMaterial);
        } else {
          addBeam(group, corners[(i + 1) % 4], next[i], 0.1, towerMaterial);
        }
      }
    }
  }
  scene.add(group);

  const wireMaterial = new THREE.LineBasicMaterial({
    color: 0x555555,
    transparent: true,
    opacity: 0.35,
  });
  const wireGeometry = new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(x, height, z),
    new THREE.Vector3(x + 34, 0, z + 24),
  ]);
  scene.add(new THREE.Line(wireGeometry, wireMaterial));
}

createMast(-72, -62, 122);
createMast(72, -62, 122);
createMast(0, 92, 122);

const rocketGroup = new THREE.Group();
rocketGroup.position.set(0, PAD_TOP, 0);
scene.add(rocketGroup);

const whiteMaterial = new THREE.MeshStandardMaterial({
  color: 0xf4f4f2,
  roughness: 0.42,
  metalness: 0.05,
});
const darkMaterial = new THREE.MeshStandardMaterial({
  color: 0x24262a,
  roughness: 0.55,
  metalness: 0.25,
});
const nozzleMaterial = new THREE.MeshStandardMaterial({
  color: 0x2b2b2e,
  metalness: 0.85,
  roughness: 0.35,
  side: THREE.DoubleSide,
});

function addRocketMesh(
  geometry: THREE.BufferGeometry,
  material: THREE.Material,
  y: number,
): THREE.Mesh {
  const mesh = new THREE.Mesh(geometry, material);
  mesh.position.y = y;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  rocketGroup.add(mesh);
  return mesh;
}

addRocketMesh(new THREE.CylinderGeometry(ROCKET_RADIUS, ROCKET_RADIUS, 4, 32), darkMaterial, 3.8);
addRocketMesh(new THREE.CylinderGeometry(ROCKET_RADIUS, ROCKET_RADIUS, 45, 32), whiteMaterial, 28.3);
addRocketMesh(new THREE.CylinderGeometry(ROCKET_RADIUS, ROCKET_RADIUS, 5, 32), darkMaterial, 53.3);
addRocketMesh(new THREE.CylinderGeometry(ROCKET_RADIUS, ROCKET_RADIUS, 9, 32), whiteMaterial, 60.3);

const ringGeometry = new THREE.CylinderGeometry(1.92, 1.92, 0.35, 32);
addRocketMesh(ringGeometry, darkMaterial, 50.8);
addRocketMesh(ringGeometry, darkMaterial, 55.8);

const nozzleGeometry = new THREE.CylinderGeometry(0.26, 0.46, 1.6, 12, 1, true);
for (let i = 0; i < 9; i++) {
  const nozzle = new THREE.Mesh(nozzleGeometry, nozzleMaterial);
  if (i < 8) {
    const angle = (i / 8) * Math.PI * 2;
    nozzle.position.set(Math.cos(angle) * 1.05, 0.8, Math.sin(angle) * 1.05);
  } else {
    nozzle.position.set(0, 0.8, 0);
  }
  nozzle.castShadow = true;
  nozzle.receiveShadow = true;
  rocketGroup.add(nozzle);
}

const fairingPoints = [
  new THREE.Vector2(0, 0),
  new THREE.Vector2(ROCKET_RADIUS, 0),
  new THREE.Vector2(ROCKET_RADIUS, 2.4),
  new THREE.Vector2(1.7, 3.4),
  new THREE.Vector2(1.25, 4.4),
  new THREE.Vector2(0.55, 5.1),
  new THREE.Vector2(0, 5.25),
];
const fairing = new THREE.Mesh(new THREE.LatheGeometry(fairingPoints, 32), whiteMaterial);
fairing.position.y = 64.75;
fairing.castShadow = true;
fairing.receiveShadow = true;
rocketGroup.add(fairing);

const markingTexture = createMarkingTexture();
const markingMaterial = new THREE.MeshStandardMaterial({
  map: markingTexture,
  transparent: true,
  alphaTest: 0.05,
  roughness: 0.5,
  metalness: 0,
  depthWrite: false,
  polygonOffset: true,
  polygonOffsetFactor: -2,
});
const markingGeometry = new THREE.PlaneGeometry(2.8, 7.5);
const markingFront = new THREE.Mesh(markingGeometry, markingMaterial);
markingFront.position.set(0, 33, ROCKET_RADIUS + 0.012);
rocketGroup.add(markingFront);
const markingBack = new THREE.Mesh(markingGeometry, markingMaterial);
markingBack.position.set(0, 33, -ROCKET_RADIUS - 0.012);
markingBack.rotation.y = Math.PI;
rocketGroup.add(markingBack);

const plumeVertexShader = `
  varying vec2 vUv;
  varying float vY;
  void main() {
    vUv = uv;
    vY = position.y + 0.5;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;

const plumeFragmentShader = `
  uniform float uTime;
  uniform float uIntensity;
  uniform vec3 uColorA;
  uniform vec3 uColorB;
  varying vec2 vUv;
  varying float vY;

  void main() {
    float y = clamp(vY, 0.0, 1.0);
    float bands = 0.5 + 0.5 * sin(y * 55.0 - uTime * 18.0);
    float diamonds = smoothstep(0.55, 1.0, bands) * smoothstep(0.08, 0.35, y) * (1.0 - y);
    vec3 col = mix(uColorB, uColorA, pow(y, 1.4));
    col += vec3(1.0, 0.92, 0.65) * diamonds * 0.9;
    float alpha = (0.18 + 0.82 * y) * (0.65 + 0.35 * bands) * uIntensity;
    gl_FragColor = vec4(col * uIntensity * 2.0, alpha);
  }
`;

const outerPlumeMaterial = new THREE.ShaderMaterial({
  uniforms: {
    uTime: { value: 0 },
    uIntensity: { value: 1 },
    uColorA: { value: new THREE.Color(0xfff3c4) },
    uColorB: { value: new THREE.Color(0xff5a12) },
  },
  vertexShader: plumeVertexShader,
  fragmentShader: plumeFragmentShader,
  transparent: true,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
  side: THREE.DoubleSide,
  toneMapped: false,
});

const corePlumeMaterial = new THREE.ShaderMaterial({
  uniforms: {
    uTime: { value: 0 },
    uIntensity: { value: 1 },
    uColorA: { value: new THREE.Color(0xffffff) },
    uColorB: { value: new THREE.Color(0xffd36a) },
  },
  vertexShader: plumeVertexShader,
  fragmentShader: plumeFragmentShader,
  transparent: true,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
  side: THREE.DoubleSide,
  toneMapped: false,
});

const plumeGroup = new THREE.Group();
rocketGroup.add(plumeGroup);

const plumeGeometry = new THREE.CylinderGeometry(0.35, 1.0, 1, 16, 1, true);
const outerPlume = new THREE.Mesh(plumeGeometry, outerPlumeMaterial);
outerPlume.renderOrder = 3;
plumeGroup.add(outerPlume);
const corePlume = new THREE.Mesh(plumeGeometry, corePlumeMaterial);
corePlume.renderOrder = 4;
plumeGroup.add(corePlume);

const plumeLight = new THREE.PointLight(0xffa64d, 0, 520, 2);
plumeLight.position.set(0, -2, 0);
rocketGroup.add(plumeLight);

const SMOKE_COUNT = 700;
const smokePositions = new Float32Array(SMOKE_COUNT * 3);
const smokeVelocities = new Float32Array(SMOKE_COUNT * 3);
const smokeLife = new Float32Array(SMOKE_COUNT);
const smokeMaxLife = new Float32Array(SMOKE_COUNT);
const smokeSize = new Float32Array(SMOKE_COUNT);
const smokeAlpha = new Float32Array(SMOKE_COUNT);
const smokeSeed = new Float32Array(SMOKE_COUNT);

for (let i = 0; i < SMOKE_COUNT; i++) {
  smokePositions[i * 3 + 1] = -1000;
  smokeSeed[i] = rand();
}

const smokeGeometry = new THREE.BufferGeometry();
smokeGeometry.setAttribute(
  'position',
  new THREE.BufferAttribute(smokePositions, 3).setUsage(THREE.DynamicDrawUsage),
);
smokeGeometry.setAttribute(
  'aSize',
  new THREE.BufferAttribute(smokeSize, 1).setUsage(THREE.DynamicDrawUsage),
);
smokeGeometry.setAttribute(
  'aAlpha',
  new THREE.BufferAttribute(smokeAlpha, 1).setUsage(THREE.DynamicDrawUsage),
);
smokeGeometry.setAttribute('aSeed', new THREE.BufferAttribute(smokeSeed, 1));

const smokeMaterial = new THREE.ShaderMaterial({
  uniforms: {
    uScale: {
      value:
        window.innerHeight /
        (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov * 0.5))),
    },
  },
  vertexShader: `
    uniform float uScale;
    attribute float aSize;
    attribute float aAlpha;
    attribute float aSeed;
    varying float vAlpha;
    varying float vSeed;

    void main() {
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      gl_PointSize = clamp(aSize * uScale / max(1.0, -mv.z), 1.0, 320.0);
      gl_Position = projectionMatrix * mv;
      vAlpha = aAlpha;
      vSeed = aSeed;
    }
  `,
  fragmentShader: `
    varying float vAlpha;
    varying float vSeed;

    void main() {
      vec2 p = gl_PointCoord - 0.5;
      float d = length(p);
      if (d > 0.5) discard;
      float soft = smoothstep(0.5, 0.02, d);
      float n = 0.75 + 0.25 * sin((p.x * 17.0 + p.y * 13.0) + vSeed * 20.0);
      gl_FragColor = vec4(vec3(0.93, 0.94, 0.96), soft * vAlpha * n);
    }
  `,
  transparent: true,
  depthWrite: false,
  blending: THREE.NormalBlending,
});

const smokePoints = new THREE.Points(smokeGeometry, smokeMaterial);
smokePoints.frustumCulled = false;
scene.add(smokePoints);

let smokeCursor = 0;

function clearSmoke(): void {
  for (let i = 0; i < SMOKE_COUNT; i++) {
    smokeLife[i] = 0;
    smokeAlpha[i] = 0;
    smokePositions[i * 3] = 0;
    smokePositions[i * 3 + 1] = -1000;
    smokePositions[i * 3 + 2] = 0;
  }
  smokeAccum = 0;
  const posAttr = smokeGeometry.getAttribute('position') as THREE.BufferAttribute;
  const alphaAttr = smokeGeometry.getAttribute('aAlpha') as THREE.BufferAttribute;
  posAttr.needsUpdate = true;
  alphaAttr.needsUpdate = true;
}

function spawnSmokeParticle(): void {
  const i = smokeCursor;
  smokeCursor = (smokeCursor + 1) % SMOKE_COUNT;
  const side = rand() < 0.5 ? -1 : 1;
  smokePositions[i * 3] = side * (6 + rand() * 5);
  smokePositions[i * 3 + 1] = PAD_TOP + 0.5 + rand() * 2.0;
  smokePositions[i * 3 + 2] = (rand() - 0.5) * 40;
  smokeVelocities[i * 3] = side * (8 + rand() * 18);
  smokeVelocities[i * 3 + 1] = 1 + rand() * 4;
  smokeVelocities[i * 3 + 2] = (rand() - 0.5) * 10;
  smokeLife[i] = 5 + rand() * 7;
  smokeMaxLife[i] = smokeLife[i];
  smokeSize[i] = 8 + rand() * 14;
  smokeAlpha[i] = 0.5;
  smokeSeed[i] = rand();
}

function updateSmoke(dt: number): void {
  if (dt > 0) {
    const thrust = getThrust(simTime, getMass(simTime));
    if (thrust > 0 && altitude < 3000) {
      smokeAccum += dt * 140;
      while (smokeAccum >= 1) {
        spawnSmokeParticle();
        smokeAccum -= 1;
      }
    }
  }

  for (let i = 0; i < SMOKE_COUNT; i++) {
    if (smokeLife[i] > 0) {
      smokeLife[i] -= dt;
      const age = 1 - Math.max(0, smokeLife[i]) / smokeMaxLife[i];
      smokePositions[i * 3] += smokeVelocities[i * 3] * dt;
      smokePositions[i * 3 + 1] += smokeVelocities[i * 3 + 1] * dt;
      smokePositions[i * 3 + 2] += smokeVelocities[i * 3 + 2] * dt;
      smokeVelocities[i * 3 + 1] += (0.5 + age * 2.0) * dt;
      smokeVelocities[i * 3] *= Math.max(0, 1 - 0.35 * dt);
      smokeVelocities[i * 3 + 2] *= Math.max(0, 1 - 0.35 * dt);
      smokeSize[i] += dt * 2.2;
      smokeAlpha[i] =
        Math.max(0, 1 - age) *
        0.55 *
        (0.7 + 0.3 * Math.sin(age * 20 + smokeSeed[i] * 10));
      if (smokeLife[i] <= 0) smokeAlpha[i] = 0;
    } else {
      smokeAlpha[i] = 0;
    }
  }

  const posAttr = smokeGeometry.getAttribute('position') as THREE.BufferAttribute;
  const sizeAttr = smokeGeometry.getAttribute('aSize') as THREE.BufferAttribute;
  const alphaAttr = smokeGeometry.getAttribute('aAlpha') as THREE.BufferAttribute;
  posAttr.needsUpdate = true;
  sizeAttr.needsUpdate = true;
  alphaAttr.needsUpdate = true;
}

const softCircleTexture = createSoftCircleTexture();
const MAX_PUFFS = 6000;
const puffPositions = new Float32Array(MAX_PUFFS * 3);
const puffGeometry = new THREE.BufferGeometry();
puffGeometry.setAttribute(
  'position',
  new THREE.BufferAttribute(puffPositions, 3).setUsage(THREE.DynamicDrawUsage),
);
puffGeometry.setDrawRange(0, 0);
const puffMaterial = new THREE.PointsMaterial({
  map: softCircleTexture,
  color: 0xffffff,
  size: 7,
  sizeAttenuation: true,
  transparent: true,
  opacity: 0.15,
  depthWrite: false,
  blending: THREE.NormalBlending,
  fog: false,
});
const puffPoints = new THREE.Points(puffGeometry, puffMaterial);
puffPoints.frustumCulled = false;
scene.add(puffPoints);

let trailCapacity = 4096;
let trailPositions = new Float32Array(trailCapacity * 3);
let trailAttr = new THREE.BufferAttribute(trailPositions, 3);
trailAttr.setUsage(THREE.DynamicDrawUsage);
const trailGeometry = new THREE.BufferGeometry();
trailGeometry.setAttribute('position', trailAttr);
trailGeometry.setDrawRange(0, 0);
const trailMaterial = new THREE.LineBasicMaterial({
  color: 0xffffff,
  transparent: true,
  opacity: 0.5,
  depthWrite: false,
  fog: false,
});
const trailLine = new THREE.Line(trailGeometry, trailMaterial);
trailLine.frustumCulled = false;
scene.add(trailLine);

function ensureTrailCapacity(n: number): void {
  if (n <= trailCapacity) return;
  const newCapacity = Math.max(n, trailCapacity * 2);
  const newPositions = new Float32Array(newCapacity * 3);
  newPositions.set(trailPositions.subarray(0, trail.length * 3));
  trailPositions = newPositions;
  trailCapacity = newCapacity;
  trailAttr = new THREE.BufferAttribute(trailPositions, 3);
  trailAttr.setUsage(THREE.DynamicDrawUsage);
  trailGeometry.setAttribute('position', trailAttr);
}

function updateTrailVisuals(force: boolean): void {
  if (force || trail.length !== lastTrailCount) {
    ensureTrailCapacity(trail.length);
    for (let i = 0; i < trail.length; i++) {
      const p = trail[i];
      trailPositions[i * 3] = p.x;
      trailPositions[i * 3 + 1] = p.y;
      trailPositions[i * 3 + 2] = p.z;
    }
    trailAttr.needsUpdate = true;
    trailGeometry.setDrawRange(0, trail.length);
    lastTrailCount = trail.length;
  }

  const stride = Math.max(1, Math.ceil(trail.length / MAX_PUFFS));
  let count = 0;
  for (let i = 0; i < trail.length && count < MAX_PUFFS; i += stride) {
    const p = trail[i];
    puffPositions[count * 3] = p.x + Math.sin(elapsed * 0.08 + i * 0.6) * 0.8;
    puffPositions[count * 3 + 1] =
      p.y + Math.cos(elapsed * 0.06 + i * 0.4) * 0.4;
    puffPositions[count * 3 + 2] =
      p.z + Math.cos(elapsed * 0.07 + i * 0.5) * 0.8;
    count++;
  }
  puffGeometry.setDrawRange(0, count);
  (puffGeometry.getAttribute('position') as THREE.BufferAttribute).needsUpdate = true;

  puffMaterial.opacity =
    0.08 + 0.18 * THREE.MathUtils.smoothstep(altitude, 2000, 30000);
  trailMaterial.opacity =
    0.15 + 0.5 * THREE.MathUtils.smoothstep(altitude, 1000, 20000);
}

let simTime = 0;
let altitude = 0;
let xPos = 0;
let vx = 0;
let vy = 0;
let pitch = 0;
let netAcc = 0.3 * G0;
let viewerSpeed: number | null = null;
let lastTrailCount = -1;
let smokeAccum = 0;
let elapsed = 0;

const trail: TrailPoint[] = [];

function getMass(t: number): number {
  if (t >= BURN_TIME) return DRY_MASS;
  return M0 + (DRY_MASS - M0) * (t / BURN_TIME);
}

function getThrust(t: number, mass: number): number {
  if (t >= BURN_TIME) return 0;
  const nominal = 1.3 * M0 * G0;
  const limit = 3 * mass * G0;
  return Math.min(nominal, limit);
}

function getPitch(t: number): number {
  if (t <= 10) return 0;
  const u = THREE.MathUtils.clamp((t - 10) / 140, 0, 1);
  return 0.5 * (u * u * (3 - 2 * u));
}

function currentSpeed(): number {
  return viewerSpeed !== null ? viewerSpeed : simTime < 10 ? 1 : 10;
}

function getState(): RocketState {
  return {
    t: simTime,
    alt: altitude,
    vel: vy,
    acc: netAcc,
    pitch,
    speed: Math.hypot(vx, vy),
  };
}

function integrate(h: number): void {
  const mass = getMass(simTime);
  const thrust = getThrust(simTime, mass);
  const p = getPitch(simTime);
  const g =
    G0 *
    Math.pow(EARTH_RADIUS / (EARTH_RADIUS + Math.max(0, altitude)), 2);
  const aThrust = thrust / mass;
  const ax = aThrust * Math.sin(p);
  const ay = aThrust * Math.cos(p) - g;

  vx += ax * h;
  vy += ay * h;
  xPos += vx * h;
  altitude += vy * h;

  if (altitude < 0) {
    altitude = 0;
    if (vy < 0) vy = 0;
  }

  netAcc = ay;
  pitch = p;
  simTime += h;
}

function step(dt: number): void {
  if (!Number.isFinite(dt) || dt <= 0) return;
  let remaining = dt;
  while (remaining > 1e-9) {
    const h = Math.min(0.02, remaining);
    integrate(h);
    remaining -= h;
  }
  const s = getState();
  trail.push({ x: xPos, y: PAD_TOP + s.alt, z: 0 });
}

function reset(): void {
  simTime = 0;
  altitude = 0;
  xPos = 0;
  vx = 0;
  vy = 0;
  pitch = 0;
  netAcc = 0.3 * G0;
  viewerSpeed = null;
  trail.length = 0;
  lastTrailCount = -1;
  clearSmoke();
  rocketGroup.position.set(0, PAD_TOP, 0);
  rocketGroup.rotation.z = 0;
  camera.position.copy(padCamPos);
  lookTarget.copy(padLook);
}

const rocket: RocketAPI = {
  paused: false,
  trail,
  reset,
  step,
  state: getState,
};

(window as any).__rocket = rocket;

const ui = document.createElement('div');
ui.style.cssText =
  'position:fixed;left:12px;top:12px;padding:10px 12px;background:rgba(0,0,0,0.58);color:#fff;font:12px/1.45 monospace;border-radius:7px;z-index:10;pointer-events:none;box-shadow:0 4px 18px rgba(0,0,0,0.35);';
const infoEl = document.createElement('div');
infoEl.style.whiteSpace = 'pre';
ui.appendChild(infoEl);

const buttonRow = document.createElement('div');
buttonRow.style.cssText =
  'display:flex;gap:6px;margin-top:8px;pointer-events:auto;';
const speedButtons: HTMLButtonElement[] = [];
for (const speed of [1, 10, 30]) {
  const b = document.createElement('button');
  b.textContent = `x${speed}`;
  b.dataset.speed = String(speed);
  b.style.cssText =
    'border:0;border-radius:4px;padding:5px 9px;font:12px monospace;cursor:pointer;background:rgba(255,255,255,0.15);color:#fff;';
  b.addEventListener('click', () => setSpeed(speed));
  buttonRow.appendChild(b);
  speedButtons.push(b);
}
ui.appendChild(buttonRow);
document.body.appendChild(ui);

function updateSpeedButtons(): void {
  const cur = currentSpeed();
  for (const b of speedButtons) {
    const v = Number(b.dataset.speed);
    const active = v === cur;
    b.style.background = active
      ? 'rgba(255,180,80,0.9)'
      : 'rgba(255,255,255,0.15)';
    b.style.color = active ? '#111' : '#fff';
  }
}

function setSpeed(v: number): void {
  viewerSpeed = v;
  updateSpeedButtons();
}

window.addEventListener('keydown', (e) => {
  if (e.key === '1') setSpeed(1);
  else if (e.key === '2') setSpeed(10);
  else if (e.key === '3') setSpeed(30);
});

updateSpeedButtons();

const composer = new EffectComposer(renderer);
composer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
composer.setSize(window.innerWidth, window.innerHeight);
composer.addPass(new RenderPass(scene, camera));
const bloomPass = new UnrealBloomPass(
  new THREE.Vector2(window.innerWidth, window.innerHeight),
  0.9,
  0.5,
  0.85,
);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());

function onResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
  bloomPass.resolution.set(w, h);
  smokeMaterial.uniforms.uScale.value =
    h / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov * 0.5)));
}

window.addEventListener('resize', onResize);

let lastTime = performance.now();
let ready = false;
let uiAccum = 0;

function animate(): void {
  const now = performance.now();
  const delta = Math.min((now - lastTime) / 1000, 1 / 30);
  lastTime = now;
  elapsed += delta;

  if (!rocket.paused) {
    rocket.step(delta * currentSpeed());
  }

  const st = getState();
  rocketGroup.position.set(xPos, PAD_TOP + st.alt, 0);
  rocketGroup.rotation.z = -st.pitch;

  const mass = getMass(st.t);
  const thrust = getThrust(st.t, mass);
  const burning = thrust > 0;
  const altKm = st.alt / 1000;
  const plumeLength = 18 + Math.min(altKm, 120) * 1.15;
  const plumeWidth = 1.0 + Math.min(altKm, 120) * 0.028;

  outerPlume.scale.set(plumeWidth, plumeLength, plumeWidth);
  outerPlume.position.y = -plumeLength * 0.5;
  corePlume.scale.set(plumeWidth * 0.45, plumeLength * 0.72, plumeWidth * 0.45);
  corePlume.position.y = -plumeLength * 0.72 * 0.5;
  plumeGroup.visible = burning;

  const flicker =
    0.82 +
    0.12 * Math.sin(elapsed * 47.0) +
    0.06 * Math.sin(elapsed * 93.0);
  outerPlumeMaterial.uniforms.uTime.value = elapsed;
  outerPlumeMaterial.uniforms.uIntensity.value = burning ? 1.2 * flicker : 0;
  corePlumeMaterial.uniforms.uTime.value = elapsed;
  corePlumeMaterial.uniforms.uIntensity.value = burning ? 1.45 * flicker : 0;
  plumeLight.intensity = burning ? 18000 * flicker : 0;

  updateSmoke(
    rocket.paused ? 0 : Math.min(delta * Math.min(currentSpeed(), 5), 0.1),
  );
  updateTrailVisuals(false);

  const rocketPos = new THREE.Vector3(xPos, PAD_TOP + st.alt, 0);
  const chase = THREE.MathUtils.smoothstep(st.alt, 70, 130);
  const desiredPos = padCamPos
    .clone()
    .lerp(rocketPos.clone().add(chaseOffset), chase);
  const desiredLook = padLook
    .clone()
    .lerp(rocketPos.clone().add(new THREE.Vector3(0, 32, 0)), chase);

  if (chase > 0.999) {
    camera.position.copy(desiredPos);
    lookTarget.copy(desiredLook);
  } else {
    const k = 1 - Math.exp(-delta * 4.5);
    camera.position.lerp(desiredPos, k);
    lookTarget.lerp(desiredLook, k);
  }
  camera.lookAt(lookTarget);

  skyMesh.position.copy(camera.position);
  starField.position.copy(camera.position);
  skyUniforms.uAltitude.value = st.alt;
  skyUniforms.uTime.value = elapsed;
  starMaterial.opacity = THREE.MathUtils.smoothstep(st.alt / 1000, 70, 100);
  fog.density = 0.00009 * Math.exp(-(st.alt / 1000) / 18.0);

  uiAccum += delta;
  if (uiAccum > 0.1) {
    const speed = currentSpeed();
    infoEl.textContent = `T+ ${st.t.toFixed(1)} s
ALT ${(st.alt / 1000).toFixed(2)} km
VEL ${st.speed.toFixed(0)} m/s
SPD x${speed}${rocket.paused ? '  PAUSED' : ''}`;
    updateSpeedButtons();
    uiAccum = 0;
  }

  composer.render();

  if (!ready) {
    (window as any).__ready = true;
    ready = true;
  }
}

renderer.setAnimationLoop(animate);
```