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
const MAX_TRAIL = 100_000;
const MAX_SMOKE = 700;

function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return function (): number {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const rand = mulberry32(1337);

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';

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
renderer.toneMappingExposure = 1.08;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xb9d5e8, 0.000025);

const camera = new THREE.PerspectiveCamera(
  55,
  window.innerWidth / window.innerHeight,
  0.5,
  50_000_000,
);
camera.position.set(78, 9, 98);
camera.lookAt(0, 25, 0);

const sunDir = new THREE.Vector3(0.45, 0.72, 0.35).normalize();

const sunLight = new THREE.DirectionalLight(0xfff2dd, 3.2);
sunLight.position.copy(sunDir).multiplyScalar(500);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.left = -170;
sunLight.shadow.camera.right = 170;
sunLight.shadow.camera.top = 170;
sunLight.shadow.camera.bottom = -170;
sunLight.shadow.camera.near = 1;
sunLight.shadow.camera.far = 1200;
sunLight.shadow.bias = -0.0005;
sunLight.shadow.normalBias = 0.02;
sunLight.shadow.camera.updateProjectionMatrix();
scene.add(sunLight);
scene.add(sunLight.target);

const hemi = new THREE.HemisphereLight(0xbcd8ff, 0x4a5a35, 0.9);
scene.add(hemi);

let simTime = 0;
let simX = 0;
let simY = 0;
let simVX = 0;
let simVY = 0;
let viewerChoice: number | null = null;

const trail: { x: number; y: number; z: number }[] = [];
const contrailAges: number[] = [];

function makeGroundTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 256;
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = '#4f6b3a';
  ctx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 9000; i++) {
    const x = rand() * 256;
    const y = rand() * 256;
    const r = 35 + Math.floor(rand() * 45);
    const g = 60 + Math.floor(rand() * 70);
    const b = 25 + Math.floor(rand() * 35);
    ctx.fillStyle = `rgba(${r},${g},${b},${0.25 + rand() * 0.5})`;
    ctx.fillRect(x, y, 1 + rand() * 2.5, 1 + rand() * 2.5);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(40, 30);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function makeConcreteTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 256;
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = '#9a9a94';
  ctx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 6500; i++) {
    const v = 110 + Math.floor(rand() * 90);
    ctx.fillStyle = `rgba(${v},${v},${v - 5},${0.18 + rand() * 0.35})`;
    ctx.fillRect(rand() * 256, rand() * 256, 1 + rand() * 2, 1 + rand() * 2);
  }
  ctx.strokeStyle = 'rgba(45,45,45,0.22)';
  ctx.lineWidth = 1;
  for (let i = 0; i < 8; i++) {
    ctx.beginPath();
    ctx.moveTo(rand() * 256, 0);
    ctx.lineTo(rand() * 256, 256);
    ctx.stroke();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(4, 4);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function makeVegetationTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 64;
  c.height = 64;
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = '#3f5a2a';
  ctx.fillRect(0, 0, 64, 64);
  for (let i = 0; i < 1400; i++) {
    const r = 20 + Math.floor(rand() * 35);
    const g = 45 + Math.floor(rand() * 85);
    const b = 20 + Math.floor(rand() * 30);
    ctx.fillStyle = `rgba(${r},${g},${b},${0.35 + rand() * 0.5})`;
    ctx.fillRect(rand() * 64, rand() * 64, 1 + rand() * 2, 1 + rand() * 2);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function makeRocketTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 1024;
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = '#f4f4f0';
  ctx.fillRect(0, 0, 512, 1024);

  ctx.strokeStyle = 'rgba(0,0,0,0.07)';
  ctx.lineWidth = 2;
  for (let x = 0; x <= 512; x += 64) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, 1024);
    ctx.stroke();
  }

  const fx = 42;
  const fy = 82;
  const fw = 180;
  const fh = 100;
  for (let i = 0; i < 13; i++) {
    ctx.fillStyle = i % 2 === 0 ? '#b22234' : '#ffffff';
    ctx.fillRect(fx, fy + (i * fh) / 13, fw, fh / 13 + 1);
  }
  ctx.fillStyle = '#3c3b6e';
  ctx.fillRect(fx, fy, fw * 0.42, (fh * 7) / 13);
  ctx.fillStyle = '#ffffff';
  for (let i = 0; i < 22; i++) {
    const sx = fx + 8 + rand() * (fw * 0.42 - 16);
    const sy = fy + 6 + rand() * ((fh * 7) / 13 - 12);
    ctx.fillRect(sx, sy, 2, 2);
  }

  ctx.save();
  ctx.translate(315, 760);
  ctx.rotate(-Math.PI / 2);
  ctx.fillStyle = '#111111';
  ctx.font = 'bold 64px sans-serif';
  ctx.fillText('FALCON 9', 0, 0);
  ctx.restore();

  ctx.save();
  ctx.translate(405, 330);
  ctx.rotate(-Math.PI / 2);
  ctx.fillStyle = '#222222';
  ctx.font = 'bold 34px sans-serif';
  ctx.fillText('SPACEX', 0, 0);
  ctx.restore();

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  depthWrite: false,
  uniforms: {
    sunDirection: { value: sunDir.clone() },
    altitude: { value: 0 },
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
    uniform vec3 sunDirection;
    uniform float altitude;
    void main() {
      vec3 dir = normalize(vWorldPosition - cameraPosition);
      float h = dir.y;
      float altFactor = smoothstep(0.0, 100000.0, altitude);
      vec3 zenith = mix(vec3(0.10, 0.34, 0.82), vec3(0.0, 0.0, 0.0), altFactor);
      vec3 horizon = mix(vec3(0.76, 0.85, 0.92), vec3(0.01, 0.015, 0.03), altFactor);
      float grad = pow(clamp(1.0 - max(h, 0.0), 0.0, 1.0), 2.2);
      vec3 col = mix(zenith, horizon, grad);
      if (h < 0.0) {
        col = mix(col, vec3(0.12, 0.16, 0.20), clamp(-h * 2.5, 0.0, 1.0));
      }
      float sun = max(dot(dir, normalize(sunDirection)), 0.0);
      col += vec3(1.0, 0.82, 0.55) * pow(sun, 900.0) * 4.0;
      col += vec3(1.0, 0.65, 0.35) * pow(sun, 10.0) * 0.18 * (1.0 - altFactor);
      gl_FragColor = vec4(col, 1.0);
    }
  `,
});

const sky = new THREE.Mesh(new THREE.SphereGeometry(30_000_000, 32, 16), skyMat);
sky.frustumCulled = false;
sky.renderOrder = -10;
scene.add(sky);

const starCount = 3200;
const starPositions = new Float32Array(starCount * 3);
for (let i = 0; i < starCount; i++) {
  const u = rand() * 2 - 1;
  const theta = rand() * Math.PI * 2;
  const r = Math.sqrt(Math.max(0, 1 - u * u));
  const radius = 25_000_000;
  starPositions[i * 3] = Math.cos(theta) * r * radius;
  starPositions[i * 3 + 1] = u * radius;
  starPositions[i * 3 + 2] = Math.sin(theta) * r * radius;
}
const starGeo = new THREE.BufferGeometry();
starGeo.setAttribute('position', new THREE.BufferAttribute(starPositions, 3));
const starMat = new THREE.PointsMaterial({
  color: 0xffffff,
  size: 1.5,
  sizeAttenuation: false,
  transparent: true,
  opacity: 0,
  depthWrite: false,
  fog: false,
  blending: THREE.AdditiveBlending,
  toneMapped: false,
});
const stars = new THREE.Points(starGeo, starMat);
stars.frustumCulled = false;
stars.renderOrder = -5;
scene.add(stars);

const earthGeo = new THREE.SphereGeometry(EARTH_R, 128, 64);
const epos = earthGeo.getAttribute('position') as THREE.BufferAttribute;
const ecol = new Float32Array(epos.count * 3);
const oceanColor = new THREE.Color(0x1f5f8b);
const landColor = new THREE.Color(0x4f6b3a);
const sandColor = new THREE.Color(0x8a7a55);
const tmpColor = new THREE.Color();
for (let i = 0; i < epos.count; i++) {
  const nx = epos.getX(i) / EARTH_R;
  const ny = epos.getY(i) / EARTH_R;
  const nz = epos.getZ(i) / EARTH_R;
  const n =
    Math.sin(nx * 9.0 + Math.sin(nz * 7.0) * 2.0) +
    Math.cos(ny * 11.0 + nz * 5.0) +
    Math.sin((nx + nz) * 13.0);
  if (n > 0.55) {
    tmpColor.copy(sandColor).lerp(landColor, Math.min(1, (n - 0.55) * 1.6));
  } else {
    tmpColor.copy(oceanColor);
  }
  ecol[i * 3] = tmpColor.r;
  ecol[i * 3 + 1] = tmpColor.g;
  ecol[i * 3 + 2] = tmpColor.b;
}
earthGeo.setAttribute('color', new THREE.BufferAttribute(ecol, 3));
const earthMat = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 1,
  metalness: 0,
});
const earth = new THREE.Mesh(earthGeo, earthMat);
earth.position.set(0, -EARTH_R, 0);
scene.add(earth);

const groundTex = makeGroundTexture();
const landMat = new THREE.MeshStandardMaterial({
  map: groundTex,
  color: 0xffffff,
  roughness: 1,
  metalness: 0,
});
const land = new THREE.Mesh(new THREE.PlaneGeometry(30_000, 20_000), landMat);
land.rotation.x = -Math.PI / 2;
land.position.set(0, 0, 9200);
land.receiveShadow = true;
scene.add(land);

const oceanMat = new THREE.MeshStandardMaterial({
  color: 0x2a6f8f,
  roughness: 0.24,
  metalness: 0.12,
});
const ocean = new THREE.Mesh(new THREE.PlaneGeometry(60_000, 40_000), oceanMat);
ocean.rotation.x = -Math.PI / 2;
ocean.position.set(0, -0.2, -20_800);
scene.add(ocean);

const roadMat = new THREE.MeshStandardMaterial({
  color: 0x2b2b2b,
  roughness: 0.95,
  metalness: 0,
});
const road1 = new THREE.Mesh(new THREE.PlaneGeometry(20_000, 14), roadMat);
road1.rotation.x = -Math.PI / 2;
road1.position.set(0, 0.06, 300);
road1.receiveShadow = true;
scene.add(road1);
const road2 = new THREE.Mesh(new THREE.PlaneGeometry(14, 20_000), roadMat);
road2.rotation.x = -Math.PI / 2;
road2.position.set(500, 0.06, 5000);
road2.receiveShadow = true;
scene.add(road2);

const buildingMats = [0x9a8f7a, 0x7d8790, 0xb0a58e].map(
  (c) =>
    new THREE.MeshStandardMaterial({
      color: c,
      roughness: 0.9,
      metalness: 0,
    }),
);
for (let i = 0; i < 34; i++) {
  const w = 8 + rand() * 30;
  const h = 4 + rand() * 14;
  const d = 8 + rand() * 30;
  const mesh = new THREE.Mesh(
    new THREE.BoxGeometry(w, h, d),
    buildingMats[i % buildingMats.length],
  );
  const x = (rand() - 0.5) * 5000;
  const z = 500 + rand() * 5000;
  mesh.position.set(x, h / 2, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  scene.add(mesh);
}

const vegGeo = new THREE.IcosahedronGeometry(1, 0);
const vegMat = new THREE.MeshStandardMaterial({
  map: makeVegetationTexture(),
  color: 0xffffff,
  roughness: 1,
  metalness: 0,
});
const veg = new THREE.InstancedMesh(vegGeo, vegMat, 700);
veg.instanceMatrix.setUsage(THREE.StaticDrawUsage);
const dummy = new THREE.Object3D();
const vegColor = new THREE.Color();
for (let i = 0; i < 700; i++) {
  let x = 0;
  let z = 0;
  let tries = 0;
  do {
    x = (rand() - 0.5) * 14_000;
    z = -600 + rand() * 12_000;
    tries++;
  } while (tries < 30 && x * x + z * z < 160 * 160);
  const sx = 2 + rand() * 6;
  const sy = 1.5 + rand() * 5;
  const sz = 2 + rand() * 6;
  dummy.position.set(x, sy * 0.5, z);
  dummy.scale.set(sx, sy, sz);
  dummy.rotation.set(0, rand() * Math.PI * 2, 0);
  dummy.updateMatrix();
  veg.setMatrixAt(i, dummy.matrix);
  vegColor.setHSL(0.24 + rand() * 0.08, 0.35 + rand() * 0.2, 0.22 + rand() * 0.15);
  veg.setColorAt(i, vegColor);
}
veg.instanceMatrix.needsUpdate = true;
if (veg.instanceColor) veg.instanceColor.needsUpdate = true;
veg.receiveShadow = true;
scene.add(veg);

const concreteTex = makeConcreteTexture();
const padMat = new THREE.MeshStandardMaterial({
  map: concreteTex,
  color: 0xdddddd,
  roughness: 0.9,
  metalness: 0,
});
const pad = new THREE.Mesh(new THREE.BoxGeometry(90, 1, 90), padMat);
pad.position.y = 0;
pad.receiveShadow = true;
pad.castShadow = true;
scene.add(pad);

const trenchMat = new THREE.MeshStandardMaterial({
  color: 0x0b0b0b,
  roughness: 1,
  metalness: 0,
});
const trench = new THREE.Mesh(new THREE.BoxGeometry(14, 0.25, 80), trenchMat);
trench.position.set(0, 0.55, 0);
scene.add(trench);

const mountMat = new THREE.MeshStandardMaterial({
  color: 0x3a3d42,
  roughness: 0.5,
  metalness: 0.7,
});
const mount = new THREE.Mesh(new THREE.CylinderGeometry(6, 7, 1.5, 16), mountMat);
mount.position.y = 1.25;
mount.castShadow = true;
mount.receiveShadow = true;
scene.add(mount);

const towerMat = new THREE.MeshStandardMaterial({
  color: 0x8b9096,
  roughness: 0.55,
  metalness: 0.65,
});
const beamGeo = new THREE.CylinderGeometry(1, 1, 1, 6);
const upVec = new THREE.Vector3(0, 1, 0);

function addBeam(
  parent: THREE.Object3D,
  a: THREE.Vector3,
  b: THREE.Vector3,
  radius: number,
  mat: THREE.Material,
  castShadow: boolean,
): void {
  const dir = new THREE.Vector3().subVectors(b, a);
  const len = dir.length();
  if (len < 0.001) return;
  const mesh = new THREE.Mesh(beamGeo, mat);
  mesh.position.copy(a).add(b).multiplyScalar(0.5);
  mesh.scale.set(radius, len, radius);
  mesh.quaternion.setFromUnitVectors(upVec, dir.normalize());
  mesh.castShadow = castShadow;
  mesh.receiveShadow = true;
  parent.add(mesh);
}

const tower = new THREE.Group();
tower.position.set(-16, 0, 0);
scene.add(tower);
const towerHeight = 88;
const towerLevels = 11;
const towerHalf = 3.5;
let prevCorners: THREE.Vector3[] | null = null;
for (let l = 0; l <= towerLevels; l++) {
  const y = (l / towerLevels) * towerHeight;
  const corners = [
    new THREE.Vector3(-towerHalf, y, -towerHalf),
    new THREE.Vector3(towerHalf, y, -towerHalf),
    new THREE.Vector3(towerHalf, y, towerHalf),
    new THREE.Vector3(-towerHalf, y, towerHalf),
  ];
  for (let i = 0; i < 4; i++) {
    addBeam(tower, corners[i], corners[(i + 1) % 4], 0.18, towerMat, true);
  }
  if (prevCorners) {
    for (let i = 0; i < 4; i++) {
      addBeam(tower, prevCorners[i], corners[i], 0.22, towerMat, true);
      addBeam(tower, prevCorners[i], corners[(i + 1) % 4], 0.12, towerMat, true);
    }
  }
  prevCorners = corners;
}
for (let l = 3; l < towerLevels; l += 3) {
  const platform = new THREE.Mesh(new THREE.BoxGeometry(9, 0.4, 9), towerMat);
  platform.position.y = (l / towerLevels) * towerHeight;
  platform.castShadow = true;
  platform.receiveShadow = true;
  tower.add(platform);
}
const arm = new THREE.Mesh(new THREE.BoxGeometry(14, 1.2, 2.5), towerMat);
arm.position.set(7, 52, 0);
arm.castShadow = true;
arm.receiveShadow = true;
tower.add(arm);

function createLightningMast(x: number, z: number, height: number): void {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  scene.add(g);
  const levels = 9;
  const baseHalf = 4.5;
  let prev: THREE.Vector3[] | null = null;
  for (let l = 0; l <= levels; l++) {
    const t = l / levels;
    const y = t * height;
    const half = baseHalf * (1 - t) + 0.35 * t;
    const corners = [
      new THREE.Vector3(-half, y, -half),
      new THREE.Vector3(half, y, -half),
      new THREE.Vector3(half, y, half),
      new THREE.Vector3(-half, y, half),
    ];
    for (let i = 0; i < 4; i++) {
      addBeam(g, corners[i], corners[(i + 1) % 4], 0.12, towerMat, false);
    }
    if (prev) {
      for (let i = 0; i < 4; i++) {
        addBeam(g, prev[i], corners[i], 0.14, towerMat, false);
        addBeam(g, prev[i], corners[(i + 1) % 4], 0.08, towerMat, false);
      }
    }
    prev = corners;
  }
  const beacon = new THREE.Mesh(
    new THREE.SphereGeometry(0.8, 8, 8),
    new THREE.MeshBasicMaterial({ color: 0xff2200 }),
  );
  beacon.position.y = height + 1;
  g.add(beacon);
}
createLightningMast(-130, -90, 140);
createLightningMast(130, -90, 140);
createLightningMast(0, 150, 150);

const rocketGroup = new THREE.Group();
rocketGroup.position.set(0, 2, 0);
scene.add(rocketGroup);

const rocketTex = makeRocketTexture();
const bodyMat = new THREE.MeshStandardMaterial({
  map: rocketTex,
  roughness: 0.42,
  metalness: 0.12,
});
const darkMat = new THREE.MeshStandardMaterial({
  color: 0x1b1d20,
  roughness: 0.55,
  metalness: 0.55,
});
const metalMat = new THREE.MeshStandardMaterial({
  color: 0x3a3d42,
  roughness: 0.35,
  metalness: 0.8,
  side: THREE.DoubleSide,
});

const firstStage = new THREE.Mesh(
  new THREE.CylinderGeometry(1.85, 1.85, 41, 32, 1, false),
  bodyMat,
);
firstStage.position.y = 23.5;
firstStage.castShadow = true;
firstStage.receiveShadow = true;
rocketGroup.add(firstStage);

const engineSection = new THREE.Mesh(
  new THREE.CylinderGeometry(1.85, 1.7, 3, 32, 1, false),
  darkMat,
);
engineSection.position.y = 1.5;
engineSection.castShadow = true;
engineSection.receiveShadow = true;
rocketGroup.add(engineSection);

const interstage = new THREE.Mesh(
  new THREE.CylinderGeometry(1.86, 1.86, 3, 32, 1, false),
  darkMat,
);
interstage.position.y = 45.5;
interstage.castShadow = true;
interstage.receiveShadow = true;
rocketGroup.add(interstage);

const secondStage = new THREE.Mesh(
  new THREE.CylinderGeometry(1.85, 1.85, 10, 32, 1, false),
  bodyMat,
);
secondStage.position.y = 52.5;
secondStage.castShadow = true;
secondStage.receiveShadow = true;
rocketGroup.add(secondStage);

const fairingPts = [
  new THREE.Vector2(1.85, 0),
  new THREE.Vector2(1.85, 2),
  new THREE.Vector2(1.75, 4.5),
  new THREE.Vector2(1.45, 7),
  new THREE.Vector2(0.95, 9.5),
  new THREE.Vector2(0.45, 11.5),
  new THREE.Vector2(0, 13),
];
const fairing = new THREE.Mesh(new THREE.LatheGeometry(fairingPts, 32), bodyMat);
fairing.position.y = 57;
fairing.castShadow = true;
fairing.receiveShadow = true;
rocketGroup.add(fairing);

const nozzleGeo = new THREE.CylinderGeometry(0.28, 0.55, 1.2, 12, 1, true);
for (let i = 0; i < 9; i++) {
  let x = 0;
  let z = 0;
  if (i > 0) {
    const a = ((i - 1) / 8) * Math.PI * 2;
    x = Math.cos(a) * 1.05;
    z = Math.sin(a) * 1.05;
  }
  const n = new THREE.Mesh(nozzleGeo, metalMat);
  n.position.set(x, 0.6, z);
  n.castShadow = true;
  rocketGroup.add(n);
}

const raceway = new THREE.Mesh(new THREE.BoxGeometry(0.25, 38, 0.35), darkMat);
raceway.position.set(1.8, 24, 0);
rocketGroup.add(raceway);

const plumeGroup = new THREE.Group();
rocketGroup.add(plumeGroup);

const coreMat = new THREE.MeshBasicMaterial({
  color: new THREE.Color(5.0, 3.8, 1.2),
  transparent: true,
  opacity: 0.95,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  side: THREE.DoubleSide,
  toneMapped: false,
});
const corePlume = new THREE.Mesh(new THREE.ConeGeometry(1.15, 1, 16, 1, true), coreMat);
corePlume.position.y = -0.5;
plumeGroup.add(corePlume);

const outerMat = new THREE.MeshBasicMaterial({
  color: new THREE.Color(3.2, 1.2, 0.18),
  transparent: true,
  opacity: 0.55,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  side: THREE.DoubleSide,
  toneMapped: false,
});
const outerPlume = new THREE.Mesh(new THREE.ConeGeometry(2.4, 1, 20, 1, true), outerMat);
outerPlume.position.y = -0.5;
plumeGroup.add(outerPlume);

const diamondMat = new THREE.MeshBasicMaterial({
  color: new THREE.Color(3.0, 2.6, 1.8),
  transparent: true,
  opacity: 0.8,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  toneMapped: false,
});
const diamondGeo = new THREE.OctahedronGeometry(0.55, 0);
for (let i = 0; i < 6; i++) {
  const d = new THREE.Mesh(diamondGeo, diamondMat);
  d.position.y = -0.18 - i * 0.13;
  d.scale.setScalar(1 - i * 0.08);
  plumeGroup.add(d);
}

const plumeLight = new THREE.PointLight(0xffb060, 5000, 500, 2);
plumeLight.position.y = -2;
rocketGroup.add(plumeLight);

const smokePositions = new Float32Array(MAX_SMOKE * 3);
const smokeSizes = new Float32Array(MAX_SMOKE);
const smokeAlphas = new Float32Array(MAX_SMOKE);
const smokeColors = new Float32Array(MAX_SMOKE * 3);
const smokeVel = new Float32Array(MAX_SMOKE * 3);
const smokeLife = new Float32Array(MAX_SMOKE);
const smokeMaxLife = new Float32Array(MAX_SMOKE);
const smokeBaseSize = new Float32Array(MAX_SMOKE);
const smokeGrowth = new Float32Array(MAX_SMOKE);

const smokeGeo = new THREE.BufferGeometry();
smokeGeo.setAttribute(
  'position',
  new THREE.BufferAttribute(smokePositions, 3).setUsage(THREE.DynamicDrawUsage),
);
smokeGeo.setAttribute(
  'size',
  new THREE.BufferAttribute(smokeSizes, 1).setUsage(THREE.DynamicDrawUsage),
);
smokeGeo.setAttribute(
  'alpha',
  new THREE.BufferAttribute(smokeAlphas, 1).setUsage(THREE.DynamicDrawUsage),
);
smokeGeo.setAttribute(
  'pcolor',
  new THREE.BufferAttribute(smokeColors, 3).setUsage(THREE.DynamicDrawUsage),
);

const smokeMat = new THREE.ShaderMaterial({
  transparent: true,
  depthWrite: false,
  blending: THREE.NormalBlending,
  vertexShader: `
    attribute float size;
    attribute float alpha;
    attribute vec3 pcolor;
    varying float vAlpha;
    varying vec3 vColor;
    void main() {
      vAlpha = alpha;
      vColor = pcolor;
      vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
      gl_PointSize = clamp(size * (420.0 / max(1.0, -mvPosition.z)), 1.0, 700.0);
      gl_Position = projectionMatrix * mvPosition;
    }
  `,
  fragmentShader: `
    varying float vAlpha;
    varying vec3 vColor;
    void main() {
      vec2 c = gl_PointCoord - vec2(0.5);
      float d = length(c);
      float a = smoothstep(0.5, 0.02, d) * vAlpha;
      if (a < 0.005) discard;
      gl_FragColor = vec4(vColor, a);
    }
  `,
});

const smoke = new THREE.Points(smokeGeo, smokeMat);
smoke.frustumCulled = false;
scene.add(smoke);

let smokeCursor = 0;
let smokeAccumulator = 0;

function resetSmoke(): void {
  smokeLife.fill(0);
  smokeAlphas.fill(0);
  smokeAccumulator = 0;
  smokeCursor = 0;
  for (let i = 0; i < MAX_SMOKE; i++) {
    smokePositions[i * 3 + 1] = -1000;
  }
  (smokeGeo.getAttribute('position') as THREE.BufferAttribute).needsUpdate = true;
  (smokeGeo.getAttribute('size') as THREE.BufferAttribute).needsUpdate = true;
  (smokeGeo.getAttribute('alpha') as THREE.BufferAttribute).needsUpdate = true;
  (smokeGeo.getAttribute('pcolor') as THREE.BufferAttribute).needsUpdate = true;
}

function spawnSmoke(count: number): void {
  for (let n = 0; n < count; n++) {
    let idx = -1;
    for (let k = 0; k < MAX_SMOKE; k++) {
      const i = (smokeCursor + k) % MAX_SMOKE;
      if (smokeLife[i] <= 0) {
        idx = i;
        smokeCursor = (i + 1) % MAX_SMOKE;
        break;
      }
    }
    if (idx < 0) {
      idx = smokeCursor;
      smokeCursor = (smokeCursor + 1) % MAX_SMOKE;
    }
    const i = idx;
    const side = Math.random() < 0.5 ? -1 : 1;
    smokePositions[i * 3] = (Math.random() - 0.5) * 10;
    smokePositions[i * 3 + 1] = 1.0 + Math.random() * 2.0;
    smokePositions[i * 3 + 2] = (Math.random() - 0.5) * 10;
    smokeVel[i * 3] = side * (8 + Math.random() * 22);
    smokeVel[i * 3 + 1] = 1.0 + Math.random() * 4.0;
    smokeVel[i * 3 + 2] = (Math.random() - 0.5) * 18;
    const life = 9 + Math.random() * 12;
    smokeLife[i] = life;
    smokeMaxLife[i] = life;
    smokeBaseSize[i] = 7 + Math.random() * 12;
    smokeGrowth[i] = 2.5 + Math.random() * 5.0;
    smokeSizes[i] = smokeBaseSize[i];
    smokeAlphas[i] = 0;
    const shade = 0.82 + Math.random() * 0.18;
    smokeColors[i * 3] = shade;
    smokeColors[i * 3 + 1] = shade;
    smokeColors[i * 3 + 2] = shade;
  }
}

const trailPositions = new Float32Array(MAX_TRAIL * 3);
const trailGeo = new THREE.BufferGeometry();
trailGeo.setAttribute(
  'position',
  new THREE.BufferAttribute(trailPositions, 3).setUsage(THREE.DynamicDrawUsage),
);
trailGeo.setDrawRange(0, 0);
const trailMat = new THREE.LineBasicMaterial({
  color: 0xffffff,
  transparent: true,
  opacity: 0.65,
  depthWrite: false,
});
const trailLine = new THREE.Line(trailGeo, trailMat);
trailLine.frustumCulled = false;
trailLine.renderOrder = 1;
scene.add(trailLine);

function pitchAt(t: number): number {
  if (t <= 10) return 0;
  if (t >= 150) return 0.5;
  const u = (t - 10) / 140;
  const s = u * u * (3 - 2 * u);
  return 0.5 * s;
}

function massAt(t: number): number {
  if (t >= BURN_TIME) return DRY_MASS;
  const f = Math.max(0, Math.min(1, t / BURN_TIME));
  return M0 + (DRY_MASS - M0) * f;
}

function thrustAt(t: number, mass: number): number {
  if (t >= BURN_TIME) return 0;
  const nominal = 1.3 * M0 * G0;
  const cap = 3 * mass * G0;
  return Math.min(nominal, cap);
}

function gravityAt(alt: number): number {
  const h = Math.max(0, alt);
  return G0 * Math.pow(EARTH_R / (EARTH_R + h), 2);
}

function verticalAccel(t: number, alt: number, mass: number): number {
  const thrust = thrustAt(t, mass);
  const pitch = pitchAt(t);
  return (thrust * Math.cos(pitch)) / mass - gravityAt(alt);
}

function getSpeed(): number {
  if (viewerChoice !== null) return viewerChoice;
  return simTime < 10 ? 1 : 10;
}

function setViewerSpeed(v: number): void {
  viewerChoice = v;
}

const rocket = {
  reset(): void {
    simTime = 0;
    simX = 0;
    simY = 0;
    simVX = 0;
    simVY = 0;
    viewerChoice = null;
    trail.length = 0;
    contrailAges.length = 0;
    resetSmoke();
  },
  step(dt: number): void {
    if (!Number.isFinite(dt) || dt <= 0) return;
    let remaining = dt;
    while (remaining > 1e-9) {
      const sub = Math.min(remaining, 0.02);
      const tMid = simTime + sub * 0.5;
      const pitch = pitchAt(tMid);
      const mass = massAt(tMid);
      const thrust = thrustAt(tMid, mass);
      const g = gravityAt(simY);
      const ax = (thrust * Math.sin(pitch)) / mass;
      const ay = (thrust * Math.cos(pitch)) / mass - g;
      simVX += ax * sub;
      simVY += ay * sub;
      simX += simVX * sub;
      simY += simVY * sub;
      if (simY < 0) {
        simY = 0;
        if (simVY < 0) simVY = 0;
      }
      simTime += sub;
      remaining -= sub;
    }
    if (trail.length >= MAX_TRAIL) {
      trail.shift();
      contrailAges.shift();
    }
    trail.push({ x: simX, y: simY + 2.0, z: 0 });
    contrailAges.push(0);
  },
  state(): {
    t: number;
    alt: number;
    vel: number;
    acc: number;
    pitch: number;
    speed: number;
  } {
    const mass = massAt(simTime);
    return {
      t: simTime,
      alt: simY,
      vel: simVY,
      acc: verticalAccel(simTime, simY, mass),
      pitch: pitchAt(simTime),
      speed: getSpeed(),
    };
  },
  trail,
  paused: false,
};

(window as any).__rocket = rocket;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

const ui = document.createElement('div');
ui.style.cssText =
  'position:fixed;left:12px;top:12px;z-index:10;color:#fff;font:12px/1.4 monospace;background:rgba(0,0,0,0.45);padding:10px 12px;border-radius:8px;text-shadow:0 1px 2px #000;backdrop-filter:blur(4px);';
const infoText = document.createElement('div');
infoText.textContent = 'T+ 0.0 s';
const controls = document.createElement('div');
controls.style.marginTop = '8px';
const speedValues = [1, 10, 30];
for (const v of speedValues) {
  const b = document.createElement('button');
  b.type = 'button';
  b.textContent = `x${v}`;
  b.style.cssText =
    'background:#1b2a3a;color:#fff;border:1px solid #6f8aa3;border-radius:5px;padding:4px 8px;margin-right:6px;cursor:pointer;font:12px monospace;';
  b.addEventListener('click', () => setViewerSpeed(v));
  controls.appendChild(b);
}
ui.appendChild(infoText);
ui.appendChild(controls);
document.body.appendChild(ui);

window.addEventListener('keydown', (event: KeyboardEvent) => {
  if (event.key === '1') setViewerSpeed(1);
  else if (event.key === '2') setViewerSpeed(10);
  else if (event.key === '3') setViewerSpeed(30);
});

function updateSmoke(dt: number): void {
  if (dt > 0) {
    smokeAccumulator += dt * 110;
    if (simTime < 28 && simY < 60) {
      const count = Math.floor(smokeAccumulator);
      if (count > 0) {
        spawnSmoke(Math.min(count, 80));
        smokeAccumulator -= count;
      }
    } else {
      smokeAccumulator = 0;
    }
  }

  for (let i = 0; i < MAX_SMOKE; i++) {
    if (smokeLife[i] > 0) {
      smokeLife[i] -= dt;
      const age = smokeMaxLife[i] - smokeLife[i];
      const drag = Math.max(0, 1 - 0.18 * dt);
      smokeVel[i * 3] *= drag;
      smokeVel[i * 3 + 2] *= drag;
      smokeVel[i * 3 + 1] += 2.2 * dt;
      smokePositions[i * 3] += smokeVel[i * 3] * dt;
      smokePositions[i * 3 + 1] += smokeVel[i * 3 + 1] * dt;
      smokePositions[i * 3 + 2] += smokeVel[i * 3 + 2] * dt;
      if (smokePositions[i * 3 + 1] < 1.2) {
        smokePositions[i * 3 + 1] = 1.2;
        smokeVel[i * 3 + 1] = Math.abs(smokeVel[i * 3 + 1]) * 0.25;
      }
      smokeSizes[i] = smokeBaseSize[i] + smokeGrowth[i] * age;
      const lifeFrac = Math.max(0, smokeLife[i] / smokeMaxLife[i]);
      smokeAlphas[i] = Math.min(1, lifeFrac * 1.4) * 0.55;
      if (smokeLife[i] <= 0) {
        smokeAlphas[i] = 0;
        smokePositions[i * 3 + 1] = -1000;
      }
    } else {
      smokeAlphas[i] = 0;
    }
  }

  (smokeGeo.getAttribute('position') as THREE.BufferAttribute).needsUpdate = true;
  (smokeGeo.getAttribute('size') as THREE.BufferAttribute).needsUpdate = true;
  (smokeGeo.getAttribute('alpha') as THREE.BufferAttribute).needsUpdate = true;
  (smokeGeo.getAttribute('pcolor') as THREE.BufferAttribute).needsUpdate = true;
}

function updateContrail(dt: number): void {
  for (let i = 0; i < contrailAges.length; i++) {
    contrailAges[i] += dt;
  }
  const attr = trailGeo.getAttribute('position') as THREE.BufferAttribute;
  const arr = attr.array as Float32Array;
  const n = Math.min(trail.length, MAX_TRAIL);
  for (let i = 0; i < n; i++) {
    const p = trail[i];
    const age = contrailAges[i] ?? 0;
    arr[i * 3] = p.x + age * 1.4;
    arr[i * 3 + 1] = p.y + age * 0.08;
    arr[i * 3 + 2] = p.z + age * 0.9;
  }
  attr.needsUpdate = true;
  trailGeo.setDrawRange(0, n);
}

function updateRocketVisuals(elapsed: number): void {
  const s = rocket.state();
  rocketGroup.position.set(simX, s.alt + 2.0, 0);
  rocketGroup.rotation.z = -s.pitch;
  const thrustOn = simTime < BURN_TIME;
  plumeGroup.visible = thrustOn;
  if (thrustOn) {
    const air = 1 - Math.exp(-s.alt / 12_000);
    const flicker =
      0.88 +
      0.08 * Math.sin(elapsed * 47.0) +
      0.04 * Math.sin(elapsed * 91.0 + 1.7);
    const len = (24 + 105 * air) * flicker;
    const wid =
      (1.0 + 2.4 * air) * (0.96 + 0.04 * Math.sin(elapsed * 33.0));
    plumeGroup.scale.set(wid, len, wid);
    plumeLight.intensity = 5000 * (0.8 + 0.35 * flicker);
  } else {
    plumeLight.intensity = 0;
  }
}

const padCamPos = new THREE.Vector3(78, 9, 98);
const chaseOffset = new THREE.Vector3(-55, 22, 75);
const chaseLookOffset = new THREE.Vector3(0, 8, 0);
const camTarget = new THREE.Vector3(0, 25, 0);
const desiredPos = new THREE.Vector3();
const desiredTarget = new THREE.Vector3();
const rocketWorld = new THREE.Vector3();
let camInit = false;

function updateCamera(dt: number): void {
  const s = rocket.state();
  rocketWorld.set(simX, s.alt + 2.0, 0);
  if (s.alt < 95) {
    desiredPos.copy(padCamPos);
    desiredTarget.set(simX * 0.25, Math.min(120, 20 + s.alt * 0.9), 0);
  } else {
    desiredPos.copy(rocketWorld).add(chaseOffset);
    desiredTarget.copy(rocketWorld).add(chaseLookOffset);
  }
  if (!camInit) {
    camera.position.copy(desiredPos);
    camTarget.copy(desiredTarget);
    camInit = true;
  } else {
    const f = 1 - Math.exp(-2.8 * dt);
    camera.position.lerp(desiredPos, f);
    camTarget.lerp(desiredTarget, f);
  }
  camera.lookAt(camTarget);
}

const hazeColor = new THREE.Color(0xb9d5e8);
const spaceColor = new THREE.Color(0x000000);

function updateEnvironment(alt: number): void {
  sky.position.copy(camera.position);
  stars.position.copy(camera.position);
  skyMat.uniforms.altitude.value = alt;
  starMat.opacity = THREE.MathUtils.smoothstep(alt, 70_000, 100_000);
  const fog = scene.fog as THREE.FogExp2;
  fog.density = 0.000025 * Math.exp(-alt / 18_000) + 0.0000004;
  const f = THREE.MathUtils.smoothstep(alt, 0, 100_000);
  fog.color.copy(hazeColor).lerp(spaceColor, f);
}

function updateOverlay(): void {
  const s = rocket.state();
  const vel = Math.hypot(simVX, simVY);
  infoText.textContent = `T+ ${s.t.toFixed(1)} s   ALT ${(s.alt / 1000).toFixed(2)} km   VEL ${vel.toFixed(0)} m/s   SPEED x${s.speed}`;
}

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloomPass = new UnrealBloomPass(
  new THREE.Vector2(window.innerWidth, window.innerHeight),
  0.9,
  0.6,
  0.85,
);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());
composer.setSize(window.innerWidth, window.innerHeight);

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);
});

const clock = new THREE.Clock();
let firstFrame = true;

renderer.setAnimationLoop(() => {
  const delta = Math.min(clock.getDelta(), 1 / 30);
  const speed = getSpeed();

  if (!rocket.paused) {
    const simDt = delta * speed;
    rocket.step(simDt);
    updateSmoke(simDt);
    updateContrail(simDt);
  } else {
    updateSmoke(0);
    updateContrail(0);
  }

  const s = rocket.state();
  updateRocketVisuals(clock.elapsedTime);
  updateCamera(delta);
  updateEnvironment(s.alt);
  updateOverlay();
  composer.render();

  if (firstFrame) {
    (window as any).__ready = true;
    firstFrame = false;
  }
});
```